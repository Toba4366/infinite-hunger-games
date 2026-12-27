"""Tests for checkpoint, suspend and resume (TD-080): byte-identical resumption, safe files, and the orchestrator's thermal path."""

# Holding a lock for the length of a block.
import contextlib

# Reading the rows back as text.
import json

# Replacing os.replace to simulate a crash during a write.
import os

# The real runner and the lock holder run in their own processes.
import signal
import subprocess

# The fake runner is run with this interpreter.
import sys

# Waiting for a checkpoint to appear.
import time

# Paths.
from pathlib import Path

# numpy for byte comparisons.
import numpy as np

# Parametrising and expecting errors.
import pytest

# The small arena and the settings of the PPO runs under test.
from hunger_games.config import NeuralConfig, SimulationConfig

# The run folder lock.
from hunger_games.research.artifacts import RunFolderLockedError, folder_is_locked, lock_run_folder

# The comparison that wraps trainers, and the curriculum settings.
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

# The manifest loader's own checks.
from hunger_games.research.manifest import ManifestError, load_manifest

# The module under test.
from hunger_games.training import checkpoint
from hunger_games.training.checkpoint import (
    CheckpointError,
    SuspendRequestedError,
    read_checkpoint,
    restore_trainer,
    write_checkpoint,
)
from hunger_games.training.common import Curriculum, CurriculumConfig
from hunger_games.training.ppo import PPOConfig, PPOTrainer

# The orchestrator and the helpers the orchestrator tests already have (folders that are not packages).
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))
sys.path.insert(0, str(ROOT / "tests"))
import orchestrate
from test_orchestrator import _write

# A small arena, one day long, with a small policy, so an iteration takes a fraction of a second.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))
# Iterations in the whole run, and the settings hash the tests use.
TOTAL = 8
HASH = "settings-hash"
# Row fields that are wall-clock measurements: two runs of identical code differ in them, so they are not compared.
TIMING = ("seconds", "cumulative_seconds", "memory_mb")


def make_trainer(updates: int = 1) -> PPOTrainer:
    """A PPO trainer on a three-lesson curriculum that promotes by patience every three iterations, and grows on promotion."""
    # Promotion by patience (no confirmation batch), so promotions happen at iterations 3 and 6 whatever the games do.
    curriculum = Curriculum(
        CurriculumConfig(opponents=(1, 2, 3), window=2, max_iterations_per_stage=3, alpha=None, confirmation_games=0)
    )
    settings = PPOConfig(
        epochs=TOTAL,
        episodes_per_epoch=2,
        validation_games=2,
        update_epochs=2,
        minibatch_size=64,
        seed=0,
        record_showcase=False,
        updates_per_iteration=updates,
        # Growth on promotion exercises the widened network and the Adam moments that follow it; the lesson schedule
        # exercises the promotion-epoch clock.
        grow_on_promotion=2,
        # A plateau rule, so the stagnation counter `_since_best` changes what the run does.
        grow_patience=2,
        lr_schedule="lesson",
        lr_lesson_decay=0.05,
    )
    return PPOTrainer(TINY, settings, curriculum=curriculum)


# The state groups the owner's gate names, each as the trainer attributes that hold it (the curriculum object holds
# the lesson, window, patience counters, promotion records and failed lessons; Adam holds m, v, t and the rate).
COMPONENTS = {
    "rng": ("rng",),
    "optimiser": ("policy_optimizer", "value_optimizer"),
    "networks": ("policy", "value"),
    "curriculum": ("curriculum",),
    "scheduler": ("_promotion_epoch",),
    "counters": ("epoch", "_confirmations", "best_mean_score"),
    "champion_and_validation": ("best_genome", "best_key", "best_val_return", "best_neural", "history"),
    "stagnation": ("_since_best",),
    "rows_and_events": ("learning_history", "events", "update_extras", "diag_extras", "_last_states", "config"),
}


def same(a, b) -> bool:
    """Deep equality that compares arrays bit for bit, generators by state, objects by their attributes, NaN with NaN."""
    # Arrays: same shape, dtype and every bit.
    if isinstance(a, np.ndarray) or isinstance(b, np.ndarray):
        return (
            isinstance(a, np.ndarray)
            and isinstance(b, np.ndarray)
            and a.dtype == b.dtype
            and a.tobytes() == b.tobytes()
        )
    # A random generator is its bit-generator state.
    if isinstance(a, np.random.Generator):
        return isinstance(b, np.random.Generator) and same(a.bit_generator.state, b.bit_generator.state)
    # Containers, element by element.
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return type(a) is type(b) and len(a) == len(b) and all(same(x, y) for x, y in zip(a, b, strict=True))
    # Floats: NaN equals NaN here (a row's first KL is NaN).
    if isinstance(a, float) and isinstance(b, float):
        return a == b or (a != a and b != b)
    # Objects (dataclasses, networks, optimisers, the curriculum): their attribute dictionaries.
    if hasattr(a, "__dict__") and not isinstance(a, type):
        return type(a) is type(b) and same(vars(a), vars(b))
    return bool(a == b)


def component(trainer, name: str) -> dict:
    """The attributes of one state group (an attribute a trainer does not have yet is recorded as absent)."""
    return {attr: getattr(trainer, attr, "<absent>") for attr in COMPONENTS[name]}


def rows_text(trainer) -> str:
    """The learning rows as JSON text without the wall-clock fields."""
    # Every row, minus the timing columns.
    rows = [{k: v for k, v in s.to_row().items() if k not in TIMING} for s in trainer.learning_history]
    return json.dumps(rows, sort_keys=True)


def fingerprint(trainer) -> dict:
    """Everything a run ends with, as bytes: the rows, both genomes, both Adam states and the champion."""
    return {
        "rows": rows_text(trainer),
        "policy": trainer.policy.genome().tobytes(),
        "value": trainer.value.genome().tobytes(),
        "policy_adam": [a.tobytes() for pair in trainer.policy_optimizer.m + trainer.policy_optimizer.v for a in pair]
        + [trainer.policy_optimizer.t],
        "value_adam": [a.tobytes() for pair in trainer.value_optimizer.m + trainer.value_optimizer.v for a in pair]
        + [trainer.value_optimizer.t],
        "champion": np.asarray(trainer.champion).tobytes(),
        "rng": json.dumps(trainer.rng.bit_generator.state, default=str),
    }


@pytest.fixture(scope="module")
def uninterrupted() -> dict:
    """The fingerprint of a run that was never stopped (computed once for every k)."""
    trainer = make_trainer()
    for _ in range(TOTAL):
        trainer.step()
    # The run must really cross promotions, or the test would not test them.
    assert [s.stage for s in trainer.learning_history][:7] == [0, 0, 0, 1, 1, 1, 2]
    return fingerprint(trainer)


def interrupted(tmp_path: Path, k: int) -> dict:
    """Train k iterations, checkpoint to disk, rebuild a trainer from the file and finish the run."""
    first = make_trainer()
    for _ in range(k):
        first.step()
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, first, HASH, {"note": "kept"})
    # A new object that has never seen the first one's memory: only the file connects them.
    second = make_trainer()
    state, meta = read_checkpoint(path, HASH)
    assert meta == {"note": "kept"}
    restore_trainer(second, state)
    for _ in range(TOTAL - k):
        second.step()
    return fingerprint(second)


# k = 1 (early), 2 (one before the first promotion), 3 (the promotion has just happened), 5 and 6 (around the second).
@pytest.mark.parametrize("k", [1, 2, 3, 5, 6])
def test_resume_is_byte_identical_to_an_uninterrupted_run(tmp_path, uninterrupted, k):
    """Rows, both genomes, both Adam states, the champion and the generator state all match to the byte."""
    assert interrupted(tmp_path, k) == uninterrupted


def resumed_at(tmp_path: Path, k: int) -> tuple[PPOTrainer, PPOTrainer]:
    """The trainer after k iterations, and a new trainer restored from its checkpoint file."""
    before = make_trainer()
    for _ in range(k):
        before.step()
    write_checkpoint(tmp_path / "v.ckpt", before, HASH)
    after = make_trainer()
    restore_trainer(after, read_checkpoint(tmp_path / "v.ckpt", HASH)[0])
    return before, after


@pytest.mark.parametrize("name", sorted(COMPONENTS))
def test_each_state_component_equals_what_it_was_before_the_checkpoint(tmp_path, name):
    """After a resume past a promotion, every state group the gate names is equal to its value at the checkpoint."""
    before, after = resumed_at(tmp_path, 4)
    assert same(component(before, name), component(after, name))
    # The scheduler has no state of its own: its output for the next epoch must match too.
    assert same(next_rate(before), next_rate(after))


def next_rate(trainer) -> float:
    """The learning rate the schedule will give the next epoch (a pure function of the saved counters)."""
    from hunger_games.training.reinforce import scheduled_learning_rate

    return scheduled_learning_rate(trainer.rl, trainer.epoch, trainer._promotion_epoch)


def settingless(trainer) -> dict:
    """A trainer's attributes without the caller's settings and the clock (which is re-anchored on load)."""
    return {key: value for key, value in vars(trainer).items() if key not in ("rl", "scenario", "_started")}


def test_the_whole_attribute_dictionary_is_equal_after_a_resume(tmp_path):
    """The catch-all: every attribute except the caller's settings (and the re-anchored clock) is equal."""
    before, after = resumed_at(tmp_path, 4)
    assert same(settingless(before), settingless(after))
    # Every group the gate names is part of that dictionary, so the lists above cannot drift from the trainer.
    assert all(attr in vars(before) or attr.startswith("_last") for attrs in COMPONENTS.values() for attr in attrs)


def test_no_other_random_source_exists_in_the_package():
    """The gate covers every generator: the package uses numpy Generators only (no `random`, no torch)."""
    import re

    pattern = re.compile(r"^\s*(import random|from random|import torch|from torch)", re.MULTILINE)
    offenders = [str(p) for p in (ROOT / "hunger_games").rglob("*.py") if pattern.search(p.read_text())]
    assert offenders == []


def differs(tmp_path: Path, k: int, uninterrupted: dict) -> bool:
    """Whether a resume at k with the current checkpoint rules gives another run than the uninterrupted one."""
    try:
        return interrupted(tmp_path, k) != uninterrupted
    except Exception:
        # A resumed run that crashes has also not reproduced the uninterrupted one.
        return True


@pytest.mark.parametrize("name", sorted(COMPONENTS))
def test_dropping_any_component_is_caught(tmp_path, uninterrupted, monkeypatch, name):
    """The mutation guard: leaving one state group out of the checkpoint fails the component test and the identity test."""
    # Treat the group's attributes as unsaved, so a resumed trainer keeps its fresh-built values for them.
    monkeypatch.setattr(checkpoint, "SETTINGS_ATTRIBUTES", ("rl", "scenario", *COMPONENTS[name]))
    before, after = resumed_at(tmp_path, 4)
    assert not same(component(before, name), component(after, name)), (
        f"dropping {name} was not seen by the component test"
    )
    # And the run it produces is no longer the uninterrupted one at some interruption point (a counter such as the
    # plateau clock only matters where it is non-zero), or it fails outright (a network of the wrong shape).
    assert any(differs(tmp_path, k, uninterrupted) for k in (2, 4, 5)), (
        f"dropping {name} did not change the resumed run"
    )


def test_a_failed_write_leaves_the_previous_checkpoint_whole(tmp_path, monkeypatch):
    """A crash at the rename (the last step of the write) leaves the old file readable and no temporary file behind."""
    trainer = make_trainer()
    trainer.step()
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, trainer, HASH)
    before = path.read_bytes()
    trainer.step()

    replace = os.replace

    def explode(source, target):
        # Only the step that would put the new file in place fails; keeping the previous one has already happened.
        if str(target).endswith(".ckpt"):
            raise OSError("simulated crash during the rename")
        replace(source, target)

    monkeypatch.setattr(os, "replace", explode)
    with pytest.raises(OSError):
        write_checkpoint(path, trainer, HASH)
    monkeypatch.undo()
    # The old checkpoint is untouched and still valid; the temporary file was removed.
    assert path.read_bytes() == before
    read_checkpoint(path, HASH)
    assert sorted(p.name for p in tmp_path.iterdir()) == ["v.ckpt", "v.ckpt.prev"]


def test_damaged_files_are_refused_before_anything_is_loaded(tmp_path):
    """A truncated file, a flipped byte and a foreign file are all CheckpointErrors."""
    trainer = make_trainer()
    trainer.step()
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, trainer, HASH)
    good = path.read_bytes()
    # Truncated.
    path.write_bytes(good[: len(good) // 2])
    with pytest.raises(CheckpointError, match="damaged|truncated"):
        read_checkpoint(path, HASH)
    # One byte flipped in the body.
    flipped = bytearray(good)
    flipped[-10] ^= 0xFF
    path.write_bytes(bytes(flipped))
    with pytest.raises(CheckpointError, match="SHA-256"):
        read_checkpoint(path, HASH)
    # Not a checkpoint at all.
    path.write_bytes(b"hello")
    with pytest.raises(CheckpointError, match="magic"):
        read_checkpoint(path, HASH)


def test_schema_settings_and_code_mismatches_are_refused(tmp_path, monkeypatch):
    """A different schema, settings hash or commit refuses to load; the code override allows only the commit."""
    trainer = make_trainer()
    trainer.step()
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, trainer, HASH)
    # Other settings.
    with pytest.raises(CheckpointError, match="config hash"):
        read_checkpoint(path, "other-settings")
    # Other code: refused, unless the caller says the result is a new experiment.
    monkeypatch.setattr(checkpoint, "current_commit", lambda: "deadbee")
    with pytest.raises(CheckpointError, match="commit"):
        read_checkpoint(path, HASH)
    read_checkpoint(path, HASH, allow_code_change=True)
    monkeypatch.undo()
    # Another schema: the header is rewritten, the body left alone, and the reader stops at the header.
    data = path.read_bytes()
    head, rest = data[len(checkpoint.MAGIC) :].split(b"\n", 1)
    header = json.loads(head)
    header["schema"] = checkpoint.SCHEMA_VERSION + 1
    path.write_bytes(checkpoint.MAGIC + json.dumps(header).encode() + b"\n" + rest)
    with pytest.raises(CheckpointError, match="schema"):
        read_checkpoint(path, HASH)


def strip(rows: list[dict]) -> list[dict]:
    """Learning rows without their wall-clock columns."""
    return [{key: value for key, value in row.items() if key not in TIMING} for row in rows]


def comparison(tmp_path: Path, name: str, updates: int = 1) -> MethodComparison:
    """A one-variant PPO comparison with a first budget of 2 iterations and an extension of 3, no criterion reachable."""
    settings = PPOConfig(
        episodes_per_epoch=2, validation_games=2, update_epochs=2, minibatch_size=64, updates_per_iteration=updates
    )
    config = ComparisonConfig(
        name="ckpt",
        iterations=2,
        extended_iterations=3,
        # A window longer than the run, so the win criterion can never be met and the extension always happens.
        win_window=50,
        until_win_rate=0.5,
        results_dir=str(tmp_path),
        seed=0,
    )
    run = MethodComparison(TINY, config, [Variant("ppo", "ppo", settings=settings)])
    run.run_dir = tmp_path / name
    run.run_dir.mkdir()
    return run


@pytest.mark.parametrize("k", [1, 2, 3, 4])
def test_the_comparison_resumes_across_the_first_budget_and_the_extension(tmp_path, k):
    """A suspend at iteration k (k = 1 first budget, 2 its last, 3 and 4 in the extension) changes nothing afterwards."""
    # The reference: never interrupted.
    reference = comparison(tmp_path, "ref")
    reference.train_all()
    # The interrupted run: the flag file appears while iteration k reports, so the boundary after it suspends.
    flag = tmp_path / "ppo.suspend"
    first = comparison(tmp_path, "cut")
    first.suspend_file = flag
    with pytest.raises(SuspendRequestedError):
        first.train_all(
            lambda name, done, stats: flag.write_text("1") if done == k and not isinstance(stats, str) else None
        )
    assert (first.run_dir / "checkpoints" / "ppo.ckpt").exists()
    # The orchestrator would now wait for nominal and rerun the cell: a new object, the same folder, no flag.
    flag.unlink()
    second = comparison(tmp_path, "scratch")
    second.run_dir = first.run_dir
    second.train_all()
    # Same rows (minus the clocks), same champion, same extension length; the checkpoint is gone once finished.
    assert strip(second.learning["ppo"]) == strip(reference.learning["ppo"])
    assert second.champions["ppo"].genome.tobytes() == reference.champions["ppo"].genome.tobytes()
    assert second.extended == reference.extended
    assert not (first.run_dir / "checkpoints" / "ppo.ckpt").exists()


def test_two_updates_per_iteration_never_checkpoint_between_rounds(tmp_path, monkeypatch):
    """A suspend asked for during the first round of an iteration waits for the iteration to end, then resumes exactly."""
    reference = comparison(tmp_path, "ref", updates=2)
    reference.train_all()
    flag = tmp_path / "ppo.suspend"
    calls = []
    update = PPOTrainer._update

    def flagging_update(trainer, episodes):
        """Create the flag file during the third update: round 1 of iteration 2."""
        calls.append(1)
        if len(calls) == 3:
            flag.write_text("1")
        return update(trainer, episodes)

    monkeypatch.setattr(PPOTrainer, "_update", flagging_update)
    first = comparison(tmp_path, "cut", updates=2)
    first.suspend_file = flag
    with pytest.raises(SuspendRequestedError):
        first.train_all()
    monkeypatch.undo()
    # Both rounds of iteration 2 ran before the checkpoint.
    assert len(calls) == 4
    flag.unlink()
    second = comparison(tmp_path, "scratch", updates=2)
    second.run_dir = first.run_dir
    second.train_all()
    assert strip(second.learning["ppo"]) == strip(reference.learning["ppo"])
    assert second.champions["ppo"].genome.tobytes() == reference.champions["ppo"].genome.tobytes()


def test_a_trainer_with_two_updates_per_iteration_resumes_byte_identically(tmp_path):
    """The trainer-level identity with two rounds, across a promotion."""
    reference = make_trainer(2)
    for _ in range(5):
        reference.step()
    first = make_trainer(2)
    for _ in range(3):
        first.step()
    write_checkpoint(tmp_path / "v.ckpt", first, HASH)
    second = make_trainer(2)
    restore_trainer(second, read_checkpoint(tmp_path / "v.ckpt", HASH)[0])
    for _ in range(2):
        second.step()
    assert fingerprint(second) == fingerprint(reference)


def test_different_numerical_libraries_are_recorded_and_warned_about(tmp_path, monkeypatch):
    """The header names numpy and BLAS; a resume on others warns and still loads."""
    trainer = make_trainer()
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, trainer, HASH)
    header = json.loads(path.read_bytes()[len(checkpoint.MAGIC) :].split(b"\n", 1)[0])
    assert header["numpy"] == np.__version__ and header["blas"]
    real = checkpoint.numerics
    monkeypatch.setattr(checkpoint, "numerics", lambda: {**real(), "numpy": "0.0"})
    with pytest.warns(UserWarning, match="numpy"):
        read_checkpoint(path, HASH)


# The fake cell: it ticks for two seconds, and on seeing its flag file it leaves a partial folder and exits 75, as the
# real runner does after writing a checkpoint. Given --resume it records that and completes. FAKE_MODE changes it:
# "ignore" never honours the flag, "crash" exits 1 on seeing it, "refuse" refuses to resume, "locked" exits as a
# runner that found its folder locked.
SUSPENDING_RUNNER = """
import datetime, os, pathlib, sys, time
mode = os.environ.get("FAKE_MODE", "")
args = sys.argv[1:]
name = args[args.index("--name") + 1]
results = pathlib.Path(args[args.index("--results") + 1])
(results / f"{name}.env").write_text(repr({k: v for k, v in os.environ.items() if k.endswith("_THREADS")}))
flag = pathlib.Path(args[args.index("--suspend-file") + 1]) if "--suspend-file" in args else None
if "--resume" in args:
    folder = pathlib.Path(args[args.index("--resume") + 1])
    (results / f"{name}.resumed").write_text("yes")
    if mode == "locked":
        print("run folder in use by another process: x")
        sys.exit(77)
    if "--resume-from" in args:
        (folder / "recovery.jsonl").write_text('{"used": "ppo.ckpt.prev"}\\n')
    if mode == "refuse":
        sys.exit("resume refused: written by commit abc")
else:
    folder = results / f"{name}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    folder.mkdir(parents=True, exist_ok=True)
for _ in range(200 if mode == "ignore" else 20):
    print("tick", flush=True)
    if flag is not None and flag.exists() and mode != "ignore":
        if mode == "crash":
            sys.exit("boom")
        (folder / "checkpoint.txt").write_text("saved")
        sys.exit(75)
    time.sleep(0.1)
(folder / "results.csv").write_text("variant\\n")
(folder / "summary.json").write_text("{}")
"""

# One cell; the budget is filled in by each test.
HEAT = """
name: heat
base: {{methods: ppo, iterations: 1}}
seeds: [0]
groups:
  ok: {{}}
budget: {{{budget}}}
metadata: {{status: exploratory}}
"""
# Fast thermal pacing: no cooldown, a sample every 0.1 s, a quick recheck and a short hold limit.
FAST = "cooldown_seconds: 0, thermal_sample_seconds: 0.1, thermal_recheck_seconds: 0.1, thermal_hold_limit_seconds: 1"


def orchestrate_once(tmp_path: Path, monkeypatch, states: list[str], budget: str):
    """Run the one-cell queue with a fake thermal reader that returns `states` in order, then the last one forever."""
    fake = tmp_path / "fake.py"
    fake.write_text(SUSPENDING_RUNNER)
    path = _write(tmp_path, HEAT.format(budget=budget))
    remaining = list(states)
    monkeypatch.setattr(orchestrate, "read_state", lambda: remaining.pop(0) if len(remaining) > 1 else remaining[0])
    results = tmp_path / "results"
    code = orchestrate.main([str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"])
    ledger = json.loads((results / "heat.ledger.json").read_text())
    return code, ledger, results


def test_critical_with_suspend_checkpoints_the_cell_and_resumes_it_only_when_nominal(tmp_path, monkeypatch):
    """Suspend on critical gives its own class and exit code; a hot machine keeps it held; nominal resumes it."""
    budget = f"{FAST}, thermal_critical_action: suspend"
    # 1. The gate reads nominal, the first sample while the cell runs reads critical: it is asked to suspend.
    code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal", "critical"], budget)
    cell = ledger["cells"]["ok_s0"]
    assert code == orchestrate.EXIT_THERMAL
    # A class of its own: not completed, failed, stalled, interrupted, refused or blocked.
    assert cell["classification"] == "thermal_suspended" == cell["history"][0]["classification"]
    assert cell["thermal"]["interruption"]["state"] == "critical"
    assert "--suspend-file" in cell["command"]
    assert (
        "ok_s0" in (results / "heat.status.md").read_text()
        and "Thermal interruptions" in (results / "heat.status.md").read_text()
    )
    # 2. Rerun while the machine stays serious: the gate holds, the cell is not launched again.
    code, ledger, _ = orchestrate_once(tmp_path, monkeypatch, ["serious"], budget)
    assert code == orchestrate.EXIT_THERMAL and ledger["cells"]["ok_s0"]["attempts"] == 1
    # 3. Rerun when nominal: the cell is launched with --resume on its unfinished folder and completes.
    code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal"], budget)
    cell = ledger["cells"]["ok_s0"]
    assert code == 0 and cell["classification"] == "completed" and cell["attempts"] == 2
    assert "--resume" in cell["command"] and (results / "ok_s0.resumed").exists()
    assert [h["classification"] for h in cell["history"]] == ["thermal_suspended", "completed"]


def test_the_default_action_still_only_flags_a_critical_state(tmp_path, monkeypatch):
    """With thermal_critical_action left at "flag" a critical reading leaves the cell alone and passes no suspend flag."""
    code, ledger, _ = orchestrate_once(tmp_path, monkeypatch, ["nominal", "critical"], FAST)
    cell = ledger["cells"]["ok_s0"]
    assert code == 0 and cell["classification"] == "completed"
    assert "--suspend-file" not in cell["command"]
    assert cell["thermal"]["max_state"] == "critical"


@pytest.mark.parametrize(
    ("mode", "expected"),
    [("", "thermal_suspended"), ("ignore", "thermal_terminated"), ("crash", "failed")],
)
def test_a_suspend_that_ends_each_way_has_its_own_class(tmp_path, monkeypatch, mode, expected):
    """Exit 75, a grace expiry and any other exit; the thermal classes are never retried, whatever the retry policy."""
    monkeypatch.setenv("FAKE_MODE", mode)
    # The retry policy is on for the thermal classes to prove they ignore it (off for the crash, which is a failure).
    retry = "" if mode == "crash" else "\nretry: {{failed: true, stalled: true}}"
    monkeypatch.setattr(sys.modules[__name__], "HEAT", HEAT + retry)
    budget = f"{FAST}, thermal_critical_action: suspend, thermal_suspend_grace_seconds: 0.5"
    code, ledger, _ = orchestrate_once(tmp_path, monkeypatch, ["nominal", "critical"], budget)
    cell = ledger["cells"]["ok_s0"]
    assert code == orchestrate.EXIT_THERMAL
    assert cell["classification"] == expected and cell["attempts"] == 1


def leave_a_checkpoint(tmp_path: Path) -> Path:
    """An unfinished run folder holding a checkpoint, as a crashed or interrupted attempt leaves behind."""
    folder = tmp_path / "results" / "ok_s0_20200101_000000"
    (folder / "checkpoints").mkdir(parents=True)
    (folder / "checkpoints" / "ppo.ckpt").write_text("x")
    return folder


def test_a_checkpoint_left_by_a_crash_is_resumed_whatever_the_action(tmp_path, monkeypatch):
    """No thermal class in the ledger and the default "flag" action: the checkpoint alone makes the rerun resume."""
    folder = leave_a_checkpoint(tmp_path)
    code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal"], FAST)
    command = ledger["cells"]["ok_s0"]["command"]
    assert code == 0 and command[command.index("--resume") + 1] == str(folder)
    assert [p for p in results.glob("ok_s0_*") if p.is_dir()] == [folder]


def test_a_refused_resume_marks_the_cell_refused_and_never_starts_fresh(tmp_path, monkeypatch):
    """The reason is recorded, and every rerun tries the same folder again."""
    folder = leave_a_checkpoint(tmp_path)
    monkeypatch.setenv("FAKE_MODE", "refuse")
    for attempt in (1, 2):
        code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal"], FAST)
        cell = ledger["cells"]["ok_s0"]
        assert code == 1 and cell["classification"] == "refused" and cell["attempts"] == attempt
        assert cell["error"] == "resume refused: written by commit abc"
        assert [p for p in results.glob("ok_s0_*") if p.is_dir()] == [folder]


@pytest.mark.parametrize("extra", ["thermal_gate: false", "thermal_sample_seconds: null"])
def test_suspend_that_could_never_act_is_rejected(tmp_path, extra):
    """Without the gate or sampling no reading is taken during a cell, so the manifest is refused."""
    path = _write(tmp_path, HEAT.format(budget=f"thermal_critical_action: suspend, {extra}"))
    with pytest.raises(ManifestError, match="suspend needs"):
        load_manifest(path)


def test_a_runner_that_finds_the_lock_taken_is_busy_not_failed_and_not_retried(tmp_path, monkeypatch):
    """Exit 77 is its own class: one attempt even with retries on, its own report line, no fresh folder."""
    folder = leave_a_checkpoint(tmp_path)
    monkeypatch.setenv("FAKE_MODE", "locked")
    monkeypatch.setattr(sys.modules[__name__], "HEAT", HEAT + "\nretry: {{failed: true, stalled: true}}")
    code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal"], FAST)
    cell = ledger["cells"]["ok_s0"]
    assert code == 1 and cell["classification"] == "busy" and cell["attempts"] == 1
    assert "**Busy**" in (results / "heat.status.md").read_text()
    assert [p for p in results.glob("ok_s0_*") if p.is_dir()] == [folder]


@pytest.mark.parametrize("with_checkpoint", [True, False])
def test_a_rerun_beside_a_live_orphan_starts_nothing(tmp_path, monkeypatch, with_checkpoint):
    """With the folder's lock held, with or without a checkpoint, no runner starts and no second folder appears."""
    folder = leave_a_checkpoint(tmp_path)
    if not with_checkpoint:
        (folder / "checkpoints" / "ppo.ckpt").unlink()
    with holding(folder):
        before = snapshot(folder)
        code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal"], FAST)
        cell = ledger["cells"]["ok_s0"]
        assert code == 1 and cell["classification"] == "busy" and cell["attempts"] == 0
        assert snapshot(folder) == before and not (results / "ok_s0.env").exists()
        assert [p for p in results.glob("ok_s0_*") if p.is_dir()] == [folder]


def test_recovery_asked_of_the_orchestrator_is_passed_on_and_kept_in_the_ledger(tmp_path, monkeypatch):
    """`--resume-from previous` reaches the runner, and what the run folder recorded is copied to the ledger."""
    leave_a_checkpoint(tmp_path)
    fake = tmp_path / "fake.py"
    fake.write_text(SUSPENDING_RUNNER)
    path = _write(tmp_path, HEAT.format(budget=FAST))
    monkeypatch.setattr(orchestrate, "read_state", lambda: "nominal")
    results = tmp_path / "results"
    runner = f"{sys.executable} {fake}"
    assert (
        orchestrate.main([str(path), "--results", str(results), "--runner", runner, "--resume-from", "previous"]) == 0
    )
    cell = json.loads((results / "heat.ledger.json").read_text())["cells"]["ok_s0"]
    assert cell["command"][cell["command"].index("--resume-from") + 1] == "previous"
    assert cell["recovery"] == [{"used": "ppo.ckpt.prev"}]


# A holder of the lock in its own process: it says when it has the lock, then waits to be killed.
HOLDER = """
import sys, time
from hunger_games.research.artifacts import lock_run_folder
with lock_run_folder(sys.argv[1]):
    print("locked", flush=True)
    time.sleep(120)
"""


@contextlib.contextmanager
def holding(folder: Path):
    """Another process holds the folder's lock for the block, then is killed with SIGKILL."""
    holder = subprocess.Popen([sys.executable, "-c", HOLDER, str(folder)], cwd=ROOT, stdout=subprocess.PIPE, text=True)
    try:
        assert holder.stdout.readline().strip() == "locked"
        yield
    finally:
        holder.kill()
        holder.wait()


def snapshot(folder: Path) -> dict:
    """Every file under a folder with its bytes."""
    return {p.relative_to(folder): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def test_a_second_runner_on_a_locked_folder_writes_nothing_and_resumes_once_the_holder_is_killed(tmp_path):
    """The real runner: refused with exit 77 while another process holds the lock, then free after a SIGKILL."""
    base = [sys.executable, "-u", "experiments/run_comparison.py", "--methods", "ppo", "--iterations", "2",
            "--games", "2", "--size", "40", "--days", "1", "--until-win", "-1", "--name", "r",
            "--min-free-gb", "0", "--population-learners", "0", "--results", str(tmp_path)]  # fmt: skip
    # A run suspended at its first iteration leaves a folder with a checkpoint to resume.
    flag = tmp_path / "flag"
    flag.write_text("1")
    first = subprocess.run([*base, "--suspend-file", str(flag)], cwd=ROOT, capture_output=True, text=True)
    assert first.returncode == checkpoint.EXIT_SUSPENDED, first.stderr
    folder = next(tmp_path.glob("r_*"))
    resume = [*base, "--resume", str(folder)]
    with holding(folder):
        before = snapshot(folder)
        second = subprocess.run(resume, cwd=ROOT, capture_output=True, text=True)
        assert second.returncode == checkpoint.EXIT_FOLDER_LOCKED, second.stderr
        assert "run folder in use by another process" in second.stdout
        assert snapshot(folder) == before
    # The lock file is still there, but the kernel released the lock with the process.
    third = subprocess.run(resume, cwd=ROOT, capture_output=True, text=True)
    assert third.returncode == 0, third.stderr
    # The run's config.json names the numerical settings, unset variables included.
    recorded = json.loads((folder / "config.json").read_text())["numerics"]
    assert recorded["blas"] and set(recorded["thread_env"]) == set(checkpoint.THREAD_VARS)
    assert recorded["numpy"] and recorded["scipy"] and recorded["threads_effective"]
    assert (folder / "complete.json").exists()


def test_a_resume_under_other_thread_settings_is_warned_about(tmp_path, monkeypatch):
    """The header holds every thread variable, unset ones included, and a change warns."""
    monkeypatch.delenv("OMP_NUM_THREADS", raising=False)
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, make_trainer(), HASH)
    header = json.loads(path.read_bytes()[len(checkpoint.MAGIC) :].split(b"\n", 1)[0])
    assert header["thread_env"]["OMP_NUM_THREADS"] is None and set(header["thread_env"]) == set(checkpoint.THREAD_VARS)
    monkeypatch.setenv("OMP_NUM_THREADS", "1")
    with pytest.warns(UserWarning, match="thread_env"):
        read_checkpoint(path, HASH)


@pytest.mark.parametrize(
    ("extra", "expected"),
    [("", {"OMP_NUM_THREADS": "3"}), (", thread_env: {OMP_NUM_THREADS: 1, MKL_NUM_THREADS: 2}", None)],
)
def test_thread_env_reaches_the_cell_and_the_ledger_and_absent_changes_nothing(tmp_path, monkeypatch, extra, expected):
    """Without the key the cell inherits the environment; with it the named variables are set on top."""
    for name in checkpoint.THREAD_VARS:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("OMP_NUM_THREADS", "3")
    expected = expected or {"OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "2"}
    code, ledger, results = orchestrate_once(tmp_path, monkeypatch, ["nominal"], FAST + extra)
    assert code == 0
    assert (results / "ok_s0.env").read_text() == repr(expected)
    recorded = ledger["cells"]["ok_s0"]["thread_env"]
    assert recorded == {name: expected.get(name) for name in checkpoint.THREAD_VARS}
    assert ledger["cells"]["ok_s0"]["blas"]


@pytest.mark.parametrize("value", ["{OMP_THREADS: 1}", "{OMP_NUM_THREADS: 0}", "1"])
def test_a_bad_thread_env_is_rejected(tmp_path, value):
    """A misspelt variable or a count that is not positive is refused when the manifest loads."""
    path = _write(tmp_path, HEAT.format(budget=f"thread_env: {value}"))
    with pytest.raises(ManifestError, match="thread_env"):
        load_manifest(path)


def test_every_path_to_a_folder_meets_the_same_lock(tmp_path, monkeypatch):
    """A symlink and a relative path are refused like the real path, and the lock file is never replaced."""
    real = tmp_path / "run"
    real.mkdir()
    (tmp_path / "link").symlink_to(real)
    monkeypatch.chdir(tmp_path)
    with lock_run_folder(real):
        inode = (real / ".run.lock").stat().st_ino
        for other in (tmp_path / "link", Path("run"), Path("link")):
            assert folder_is_locked(other)
            with pytest.raises(RunFolderLockedError), lock_run_folder(other):
                pass
    assert not folder_is_locked(real)
    with lock_run_folder(tmp_path / "link"):
        assert (real / ".run.lock").stat().st_ino == inode


def test_repeated_suspends_match_iteration_by_iteration(tmp_path):
    """Four suspend and resume cycles in one folder: every iteration's learner and row equal the uninterrupted run."""

    def recorder(into: dict, flag: Path | None = None, at: int = 0):
        def on_progress(_name, done, stats):
            if not isinstance(stats, str):
                into[done] = (stats.learner.tobytes(), json.dumps(strip([stats.to_row()])))
                if done == at:
                    flag.write_text("1")

        return on_progress

    expected: dict = {}
    reference = comparison(tmp_path, "ref")
    reference.train_all(recorder(expected))
    got: dict = {}
    flag = tmp_path / "ppo.suspend"
    folder = tmp_path / "cut"
    folder.mkdir()
    for k in (1, 2, 3, 4, 0):
        run = comparison(tmp_path, f"scratch{k}")
        run.run_dir, run.suspend_file = folder, flag
        flag.unlink(missing_ok=True)
        if k:
            with pytest.raises(SuspendRequestedError):
                run.train_all(recorder(got, flag, k))
        else:
            run.train_all(recorder(got))
    assert got == expected and len(expected) == 5
    # One saved folder per stage of the variant: earlier attempts' copies were moved out of the analysed tree.
    for subdir in ("runs", "runs_first_budget"):
        saved = list((folder / subdir).glob("ppo_*"))
        assert len(saved) == 1
        iterations = [row["iteration"] for row in json.loads((saved[0] / "learning.json").read_text())]
        assert iterations == sorted(set(iterations))


def suspended(tmp_path: Path) -> tuple[MethodComparison, Path]:
    """A run folder suspended at iteration 2 with periodic checkpoints, so a latest and a previous one exist."""
    flag = tmp_path / "ppo.suspend"
    first = comparison(tmp_path, "cut")
    first.suspend_file, first.checkpoint_every = flag, 1
    with pytest.raises(SuspendRequestedError):
        first.train_all(lambda _n, done, stats: flag.write_text("1") if done == 2 else None)
    again = comparison(tmp_path, "scratch")
    again.run_dir = first.run_dir
    return again, first.run_dir / "checkpoints" / "ppo.ckpt"


@pytest.mark.parametrize("harm", ["damaged", "missing"])
def test_an_unusable_latest_checkpoint_is_refused_until_recovery_is_asked_for(tmp_path, harm):
    """No silent fallback and no fresh start; with the flag the previous one is used and the recovery is recorded."""
    reference = comparison(tmp_path, "ref")
    reference.train_all()
    again, latest = suspended(tmp_path)
    assert checkpoint.intact(latest) and checkpoint.intact(f"{latest}.prev")
    latest.write_bytes(b"damaged") if harm == "damaged" else latest.unlink()
    with pytest.raises(CheckpointError):
        again.train_all()
    assert not (again.run_dir / "runs").exists() and not (again.run_dir / "recovery.jsonl").exists()
    again.resume_previous = True
    again.train_all()
    record = json.loads((again.run_dir / "recovery.jsonl").read_text())
    assert record["latest"] == harm and record["used"] == "ppo.ckpt.prev"
    assert strip(again.learning["ppo"]) == strip(reference.learning["ppo"])


def test_a_damaged_latest_never_overwrites_a_good_previous_one(tmp_path):
    """The rotation checks the file it is about to keep."""
    trainer = make_trainer()
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, trainer, HASH)
    write_checkpoint(path, trainer, HASH)
    good = Path(f"{path}.prev").read_bytes()
    path.write_bytes(b"damaged")
    write_checkpoint(path, trainer, HASH)
    assert Path(f"{path}.prev").read_bytes() == good and checkpoint.intact(path)


def test_a_registered_run_refuses_another_manifest_or_environment(tmp_path, monkeypatch):
    """Under a manifest a numerical mismatch is an error, not a warning, and so is another manifest hash."""
    monkeypatch.setenv(checkpoint.MANIFEST_ENV, "aaa")
    monkeypatch.delenv("OMP_NUM_THREADS", raising=False)
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, make_trainer(), HASH)
    read_checkpoint(path, HASH)
    monkeypatch.setenv("OMP_NUM_THREADS", "1")
    with pytest.raises(CheckpointError, match="numerical environment"):
        read_checkpoint(path, HASH)
    monkeypatch.delenv("OMP_NUM_THREADS")
    monkeypatch.setenv(checkpoint.MANIFEST_ENV, "bbb")
    with pytest.raises(CheckpointError, match="manifest"):
        read_checkpoint(path, HASH)


def test_a_sigkill_mid_run_resumes_without_repeating_a_row(tmp_path):
    """The real runner is killed between checkpoints, resumed, and matches a run that was never killed."""

    def command(results: Path) -> list[str]:
        return [sys.executable, "-u", "experiments/run_comparison.py", "--methods", "ppo", "--iterations", "8",
                "--games", "2", "--size", "40", "--days", "1", "--until-win", "-1", "--name", "r",
                "--min-free-gb", "0", "--population-learners", "0", "--checkpoint-every", "1",
                "--results", str(results)]  # fmt: skip

    def rows(folder: Path) -> list[dict]:
        saved = list((folder / "runs").glob("ppo_*"))
        assert len(saved) == 1
        return json.loads((saved[0] / "learning.json").read_text())

    reference = subprocess.run(command(tmp_path / "ref"), cwd=ROOT, capture_output=True, text=True)
    assert reference.returncode == 0, reference.stderr
    cut = subprocess.Popen(command(tmp_path / "cut"), cwd=ROOT, stdout=subprocess.DEVNULL, start_new_session=True)
    deadline = time.monotonic() + 120
    while not list((tmp_path / "cut").glob("r_*/checkpoints/ppo.ckpt.prev")):
        assert cut.poll() is None and time.monotonic() < deadline
        time.sleep(0.02)
    os.killpg(cut.pid, signal.SIGKILL)
    cut.wait()
    folder = next((tmp_path / "cut").glob("r_*"))
    assert not (folder / "complete.json").exists()
    resumed = subprocess.run([*command(tmp_path / "cut"), "--resume", str(folder)], cwd=ROOT, capture_output=True)
    assert resumed.returncode == 0, resumed.stderr
    full = next((tmp_path / "ref").glob("r_*"))
    assert [row["iteration"] for row in rows(folder)] == list(range(8))
    assert strip(rows(folder)) == strip(rows(full))


@pytest.mark.parametrize("periodic", [True, False])
def test_a_damaged_only_checkpoint_never_leads_to_a_fresh_start(tmp_path, periodic):
    """No previous one: the failed recovery renames nothing, and every rerun refuses again."""
    again, latest = suspended(tmp_path)
    Path(f"{latest}.prev").unlink()
    latest.write_bytes(b"damaged")
    for recover in (True, False, True):
        again.resume_previous = recover
        with pytest.raises(CheckpointError):
            again.train_all()
    assert latest.read_bytes() == b"damaged" and not (again.run_dir / "runs").exists()


@pytest.mark.parametrize("evidence", ["damaged", "recovery", "rows"])
def test_evidence_of_progress_without_a_checkpoint_is_refused(tmp_path, evidence):
    """A renamed checkpoint, a recovery record or saved learning rows each forbid a start from iteration 1."""
    again, latest = suspended(tmp_path)
    Path(f"{latest}.prev").unlink()
    latest.unlink()
    if evidence == "damaged":
        Path(f"{latest}.damaged").write_bytes(b"x")
    elif evidence == "recovery":
        (again.run_dir / "recovery.jsonl").write_text('{"variant": "ppo"}\n')
    else:
        saved = again.run_dir / "runs_first_budget" / "ppo_20200101_000000"
        saved.mkdir(parents=True)
        (saved / "learning.json").write_text("[]")
    with pytest.raises(CheckpointError, match="earlier progress"):
        again.train_all()


def test_completion_records_the_checkpoints_it_deletes(tmp_path):
    """One line per completed variant, naming the files."""
    again, _latest = suspended(tmp_path)
    (tmp_path / "ppo.suspend").unlink(missing_ok=True)
    again.train_all()
    record = json.loads((again.run_dir / "checkpoint_deletions.jsonl").read_text())
    assert record["deleted"] == ["ppo.ckpt.prev", "ppo.ckpt"] and record["variant"] == "ppo"


def test_a_registered_resume_is_checked_against_config_json_without_a_checkpoint(tmp_path, monkeypatch):
    """Another manifest or thread setting refuses before config.json is overwritten."""
    monkeypatch.delenv("OMP_NUM_THREADS", raising=False)
    monkeypatch.setenv(checkpoint.MANIFEST_ENV, "aaa")
    run = comparison(tmp_path, "registered")
    config = run.run_dir / "config.json"
    config.write_text(json.dumps({"manifest_sha256": "aaa", "numerics": checkpoint.numerics()}))
    before = config.read_bytes()
    run._check_registered_resume()
    monkeypatch.setenv("OMP_NUM_THREADS", "1")
    with pytest.raises(CheckpointError, match="numerical environment"):
        run.run(resume_from=run.run_dir)
    monkeypatch.delenv("OMP_NUM_THREADS")
    monkeypatch.setenv(checkpoint.MANIFEST_ENV, "bbb")
    with pytest.raises(CheckpointError, match="manifest"):
        run.run(resume_from=run.run_dir)
    assert config.read_bytes() == before


def test_a_live_orphan_that_has_no_lock_yet_is_seen_by_its_pid(tmp_path, monkeypatch):
    """An orchestrator died just after starting a runner: the recorded process is still alive, so nothing starts."""
    command = [sys.executable, "-c", "import time; time.sleep(60)", "orphan"]
    orphan = subprocess.Popen(command)
    try:
        results = tmp_path / "results"
        results.mkdir()
        entry = {"pid": orphan.pid, "command": command, "start": "x", "end": None, "attempts": 1, "history": []}
        (results / "heat.ledger.json").write_text(json.dumps({"cells": {"ok_s0": entry}}))
        code, ledger, _ = orchestrate_once(tmp_path, monkeypatch, ["nominal"], FAST)
        cell = ledger["cells"]["ok_s0"]
        assert code == 1 and cell["classification"] == "busy" and cell["attempts"] == 1
    finally:
        orphan.kill()
        orphan.wait()
    # A dead one, or a pid now running something else, is no orphan.
    assert not orchestrate.orphan_alive(entry)
    assert not orchestrate.orphan_alive({"pid": os.getpid(), "command": command})


def test_mechanism_diagnostics_continue_across_a_resume(tmp_path):
    """`_adam_steps` and `_prev_direction` are restored: the step count goes on and the cosine matches."""

    def make():
        trainer = make_trainer()
        trainer.rl.instrument = "mechanism"
        return trainer

    reference = make()
    for _ in range(5):
        reference.step()
    first = make()
    for _ in range(3):
        first.step()
    write_checkpoint(tmp_path / "v.ckpt", first, HASH)
    second = make()
    restore_trainer(second, read_checkpoint(tmp_path / "v.ckpt", HASH)[0])
    assert second._adam_steps == first._adam_steps and second._adam_steps["policy"] > 0
    assert same(second._prev_direction, first._prev_direction) and second._prev_direction["policy"] is not None
    for _ in range(2):
        second.step()
    assert fingerprint(second) == fingerprint(reference)
    steps = [s.extra["diag_adam_steps_policy"] for s in second.learning_history]
    assert steps == sorted(set(steps)) and steps[-1] == second._adam_steps["policy"]


def test_changed_simulation_code_refuses_a_registered_resume(tmp_path, monkeypatch):
    """Same commit, other code_hash: registered refuses, direct warns, the override records the change."""
    monkeypatch.setenv(checkpoint.MANIFEST_ENV, "aaa")
    path = tmp_path / "v.ckpt"
    write_checkpoint(path, make_trainer(), HASH)
    run = comparison(tmp_path, "registered")
    config = run.run_dir / "config.json"
    config.write_text(json.dumps({"manifest_sha256": "aaa", "numerics": checkpoint.numerics(), "code_hash": "before"}))
    with pytest.raises(CheckpointError, match="code_hash"):
        run.run(resume_from=run.run_dir)
    monkeypatch.setattr(checkpoint, "code_hash", lambda: "other")
    with pytest.raises(CheckpointError, match="code_hash"):
        read_checkpoint(path, HASH)
    monkeypatch.delenv(checkpoint.MANIFEST_ENV)
    with pytest.warns(UserWarning, match="code_hash"):
        run._check_code_change()
    run.allow_code_change = True
    run._check_code_change()
    assert "the code changed" in (run.run_dir / "code_changes.jsonl").read_text()
