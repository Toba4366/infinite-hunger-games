"""Tests for checkpoint, suspend and resume (TD-080): byte-identical resumption, safe files, and the orchestrator's thermal path."""

# Holding a lock for the length of a block.
import contextlib

# Reading the rows back as text.
import json

# Replacing os.replace to simulate a crash during a write.
import os

# Timestamps in folder names.
import re

# The real runner and the lock holder run in their own processes.
import signal
import subprocess

# The fake runner is run with this interpreter.
import sys

# Waiting for a checkpoint to appear.
import time

# Turning a config back into the dictionary a run folder records.
from dataclasses import asdict

# Paths.
from pathlib import Path

# numpy for byte comparisons.
import numpy as np

# Reading results.csv.
import pandas as pd

# Parametrising and expecting errors.
import pytest

# The small arena and the settings of the PPO runs under test.
from hunger_games.config import NeuralConfig, SimulationConfig

# The run folder lock.
from hunger_games.research.artifacts import RunFolderLockedError, folder_is_locked, lock_run_folder

# The comparison that wraps trainers, and the curriculum settings.
from hunger_games.research.comparison import METHODS, ComparisonConfig, MethodComparison, Variant

# Naming run folders.
from hunger_games.research.experiments import make_run_dir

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
import run_comparison

# The 6G analysis script, loaded from its path by its own test file.
import test_exp6g_analysis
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
    read_checkpoint(path, HASH)
    monkeypatch.setattr(checkpoint, "trainer_code_hash", lambda: "edited")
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
    # A direct run is refused in the same way, by the checkpoint and by config.json.
    with pytest.raises(CheckpointError, match="code_hash"):
        run._check_code_change()
    run.allow_code_change = True
    run._check_code_change()
    assert "--checkpoint-allow-code-change" in (run.run_dir / "code_changes.jsonl").read_text()


def tree(folder: Path) -> dict:
    """`snapshot` without the lock note, which every runner writes before it can judge anything."""
    return {name: data for name, data in snapshot(folder).items() if name.name != ".run.lock"}


@pytest.mark.parametrize(
    ("latest_harm", "previous_harm"), [("damaged", "missing"), ("damaged", "damaged"), ("missing", "damaged"),
                                       ("missing", "missing"), ("intact", "none")],
)  # fmt: skip
def test_a_requested_recovery_with_nothing_to_recover_from_fails_and_writes_nothing(
    tmp_path, latest_harm, previous_harm
):
    """`--resume-from previous` with the previous gone or damaged raises; not one byte of the folder changes."""
    again, latest = suspended(tmp_path)
    if latest_harm == "intact":
        # Nothing to recover: the previous one is not needed, so the sound latest is used.
        Path(f"{latest}.prev").unlink()
        again.resume_previous = True
        assert again._usable_checkpoint(again.variants[0]) == latest
        return
    for path, harm in ((latest, latest_harm), (Path(f"{latest}.prev"), previous_harm)):
        path.write_bytes(b"damaged") if harm == "damaged" else path.unlink()
    # A config.json as the suspended run left it, which a refused resume must not rewrite.
    (again.run_dir / "config.json").write_text("{}")
    before = tree(again.run_dir)
    again.resume_previous = True
    with pytest.raises(CheckpointError):
        again.run(resume_from=again.run_dir)
    assert tree(again.run_dir) == before


def test_a_variant_that_started_and_has_no_checkpoint_is_never_restarted_in_its_folder(tmp_path):
    """Killed before its first checkpoint: a direct resume is refused; a fresh start is a new folder."""
    first = comparison(tmp_path, "cut")

    def kill(_name, _done, _stats):
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        first.train_all(kill)
    again = comparison(tmp_path, "scratch")
    before = tree(first.run_dir)
    with pytest.raises(CheckpointError, match="earlier progress.*ppo.started"):
        again.run(resume_from=first.run_dir)
    assert tree(first.run_dir) == before


# Columns and keys that are wall-clock or memory measurements, different between any two runs of the same code.
MEASURED = {*TIMING, "train_seconds", "finished_at"}


def unmeasured(value):
    """A JSON value without the measured keys, at any depth."""
    # A dictionary loses the measured keys and is cleaned inside.
    if isinstance(value, dict):
        return {key: unmeasured(item) for key, item in value.items() if key not in MEASURED}
    # A list is cleaned element by element; anything else is kept.
    return [unmeasured(item) for item in value] if isinstance(value, list) else value


def outputs(folder: Path) -> dict:
    """Every final output of a run as comparable bytes, keyed by its path with the timestamps removed.

    Champion files and everything without a clock in it are compared raw. JSON and CSV files lose the measured
    fields first. The plots, the LaTeX table and report.md draw or print those measurements and are left out, as
    are config.json (its own folder and clock) and the bookkeeping only a resumed run has.
    """
    # The result: path without timestamps -> content.
    found = {}
    # Every file of the run folder, in a fixed order.
    for path in sorted(folder.rglob("*")):
        # Variant folders carry the time they were saved; drop it so two runs' names match.
        name = re.sub(r"_\d{8}_\d{6}", "", path.relative_to(folder).as_posix())
        # Plots, checkpoints and the copies an interrupted attempt left are not results.
        skip = name.split("/")[0] in ("plots", "checkpoints", "superseded") or "/plots/" in name
        # Nor are directories, pictures, printed reports, event records of the resume or the lock.
        if skip or not path.is_file() or path.suffix in (".png", ".tex", ".md", ".jsonl", ".lock"):
            continue
        # These two hold the run's folder name and finish time.
        if path.name in ("config.json", "complete.json"):
            continue
        # JSON: drop the measured keys, then write it one way.
        if path.suffix == ".json":
            found[name] = json.dumps(unmeasured(json.loads(path.read_text())), sort_keys=True)
        # CSV: drop the measured columns.
        elif path.suffix == ".csv":
            table = pd.read_csv(path)
            found[name] = table.drop(columns=[c for c in table if c in MEASURED]).to_csv(index=False)
        else:
            # events.txt opens each line with the seconds trained so far, another clock.
            found[name] = re.sub(rb"(?m)^\[ *[\d.]+s\] ", b"", path.read_bytes())
    # Ready to compare.
    return found


@pytest.mark.parametrize(
    ("method", "updates", "instrument"),
    [("ppo", 1, "basic"), ("ppo", 2, "mechanism"), ("reinforce", 1, "basic"), ("reinforce", 2, "mechanism")],
)
def test_the_final_evaluation_outputs_are_identical_after_a_suspend_and_resume(tmp_path, method, updates, instrument):
    """Tournament, results.csv, summary.json, champion and saved runs of a resumed run equal the uninterrupted ones."""

    def make(results: Path) -> MethodComparison:
        trainer_class, config_class = METHODS[method]
        settings = config_class(
            episodes_per_epoch=2, validation_games=2, updates_per_iteration=updates, instrument=instrument
        )
        config = ComparisonConfig(
            name="final",
            iterations=2,
            extended_iterations=2,
            tournament_games=3,
            win_window=50,
            until_win_rate=0.5,
            results_dir=str(results),
        )
        return MethodComparison(TINY, config, [Variant(method, method, settings=settings)])

    reference = make(tmp_path / "ref").run()
    flag = tmp_path / "flag"
    first = make(tmp_path / "cut")
    first.suspend_file = flag
    with pytest.raises(SuspendRequestedError):
        first.run(lambda _name, what: flag.write_text("1"))
    flag.unlink()
    make(tmp_path / "cut").run(resume_from=first.run_dir)
    expected, got = outputs(reference), outputs(first.run_dir)
    assert {"results.csv", "summary.json"} <= set(expected)
    assert any(name.endswith("champion.json") for name in expected)
    assert got.keys() == expected.keys()
    assert [name for name in expected if got[name] != expected[name]] == []


def test_only_executed_python_is_in_the_trainer_hash(tmp_path, monkeypatch):
    """A docs or test edit refuses nothing, even with a new commit; a trainer edit refuses a registered resume."""
    files = {
        name: tmp_path / "repo" / name
        for name in ("hunger_games/training/ppo.py", "docs/a.md", "CHANGELOG.md", "tests/test_a.py")
    }
    for path in files.values():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("one")
    monkeypatch.setattr(checkpoint, "REPO", tmp_path / "repo")
    monkeypatch.setenv(checkpoint.MANIFEST_ENV, "aaa")
    # The manifest-launched cell also executes the orchestrator.
    (tmp_path / "repo" / "experiments").mkdir()
    (tmp_path / "repo" / "experiments" / "orchestrate.py").write_text("one")
    checkpoint.trainer_code_hash.cache_clear()
    try:
        path = tmp_path / "v.ckpt"
        write_checkpoint(path, make_trainer(), HASH)
        for name in ("docs/a.md", "CHANGELOG.md", "tests/test_a.py"):
            files[name].write_text("two")
        monkeypatch.setattr(checkpoint, "current_commit", lambda: "docsonly")
        checkpoint.trainer_code_hash.cache_clear()
        read_checkpoint(path, HASH)
        files["hunger_games/training/ppo.py"].write_text("two")
        checkpoint.trainer_code_hash.cache_clear()
        with pytest.raises(CheckpointError, match="trainer_code_hash"):
            read_checkpoint(path, HASH)
        # A direct run whose edit is not committed is refused as well, unless the flag says so.
        monkeypatch.undo()
        monkeypatch.setattr(checkpoint, "REPO", tmp_path / "repo")
        monkeypatch.delenv(checkpoint.MANIFEST_ENV, raising=False)
        direct = tmp_path / "d.ckpt"
        write_checkpoint(direct, make_trainer(), HASH)
        files["hunger_games/training/ppo.py"].write_text("three")
        checkpoint.trainer_code_hash.cache_clear()
        with pytest.raises(CheckpointError, match="trainer_code_hash"):
            read_checkpoint(direct, HASH)
        # The flag lets it load.
        read_checkpoint(direct, HASH, allow_code_change=True)
    finally:
        monkeypatch.undo()
        checkpoint.trainer_code_hash.cache_clear()


# A cell that leaves an unfinished folder and crashes until FAKE_MODE is "pass"; it records a restart it was told of.
CRASHING_RUNNER = """
import datetime, os, pathlib, sys
args = sys.argv[1:]
name = args[args.index("--name") + 1]
results = pathlib.Path(args[args.index("--results") + 1])
folder = results / f"{name}_{datetime.datetime.now():%Y%m%d_%H%M%S_}"[:-1]
while folder.exists():
    folder = results / f"{name}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
folder.mkdir(parents=True)
# The markers a started (and a saved) variant leaves, without any checkpoint file.
for marker in os.environ.get("FAKE_MARKERS", "").split():
    (folder / "checkpoints").mkdir(exist_ok=True)
    (folder / "checkpoints" / f"ppo.{marker}").touch()
record = os.environ.get("HG_FRESH_RESTART")
if record:
    (folder / "fresh_restart.jsonl").write_text(record + "\\n")
if os.environ.get("FAKE_MODE") != "pass":
    sys.exit("boom")
(folder / "results.csv").write_text("variant\\n")
(folder / "summary.json").write_text("{}")
"""


@pytest.mark.parametrize("retry", ["", "\nretry: {{failed: true}}"])
def test_a_restart_from_scratch_needs_the_manifest_or_the_flag(tmp_path, monkeypatch, retry):
    """Absent retry field: a rerun refuses. `retry.failed` authorises one restart. The flag authorises any."""
    fake = tmp_path / "fake.py"
    fake.write_text(CRASHING_RUNNER)
    path = _write(tmp_path, HEAT.format(budget=FAST) + retry.format())
    results = tmp_path / "results"
    argv = [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]
    monkeypatch.setattr(orchestrate, "read_state", lambda: "nominal")

    def cell() -> dict:
        return json.loads((results / "heat.ledger.json").read_text())["cells"]["ok_s0"]

    allowed = 2 if retry else 1
    for _ in range(2):
        assert orchestrate.main(argv) == 1
    assert cell()["attempts"] == allowed and cell()["classification"] == "refused"
    assert "--allow-fresh-restart" in cell()["error"]
    monkeypatch.setenv("FAKE_MODE", "pass")
    assert orchestrate.main([*argv, "--allow-fresh-restart"]) == 0
    records = cell()["fresh_restarts"]
    assert [r["authorised_by"] for r in records] == ["retry.failed", "--allow-fresh-restart"][2 - allowed :]
    last = records[-1]
    assert last["attempt"] == allowed + 1 == cell()["attempts"] and last["reason"].startswith("failed: boom")
    assert last["new_folder"] != last["old_folder"] and Path(last["old_folder"]).is_dir()
    written = json.loads((Path(last["new_folder"]) / "fresh_restart.jsonl").read_text())
    assert written == {key: value for key, value in last.items() if key != "new_folder"}


def test_the_runner_writes_the_restart_record_into_a_folder_of_its_own(tmp_path, monkeypatch):
    """The real comparison: the record lands in the new folder, whose name differs even within the same second."""
    old = make_run_dir(tmp_path, "ckpt")
    record = json.dumps({"old_folder": str(old), "reason": "failed: boom", "authorised_by": "retry.failed"})
    monkeypatch.setenv(checkpoint.FRESH_RESTART_ENV, record)
    run = comparison(tmp_path, "unused")
    run.run_dir = None
    monkeypatch.setattr(MethodComparison, "_run_locked", lambda self, *_: self.run_dir)
    new = run.run()
    assert new != old and (new / "fresh_restart.jsonl").read_text() == record + "\n"


def test_the_code_change_flag_is_recorded_in_the_run_folder(tmp_path, monkeypatch):
    """Without the flag an edited trainer refuses a direct resume; with it the run goes on and says so in its folder."""
    # A run suspended under the current code, with periodic checkpoints.
    again, _latest = suspended(tmp_path)
    # The trainer code "changes": both the module that writes checkpoints and the one that writes config.json see it.
    monkeypatch.setattr(checkpoint, "trainer_code_hash", lambda: "edited")
    monkeypatch.setattr("hunger_games.research.comparison.trainer_code_hash", lambda: "edited")
    # Refused, and nothing is recorded.
    with pytest.raises(CheckpointError, match="trainer_code_hash"):
        again.run(resume_from=again.run_dir)
    assert not (again.run_dir / "code_changes.jsonl").exists()
    # With the flag the resume runs to the end.
    again.allow_code_change = True
    again.run(resume_from=again.run_dir)
    # One record, naming that the flag was used.
    record = json.loads((again.run_dir / "code_changes.jsonl").read_text())
    assert "--checkpoint-allow-code-change" in record["note"]


def heat(tmp_path: Path, monkeypatch, extra: str = "") -> tuple[list[str], Path]:
    """The one-cell queue with the crashing runner: its command-line words and its results folder."""
    # The fake cell and the manifest.
    fake = tmp_path / "fake.py"
    fake.write_text(CRASHING_RUNNER)
    path = _write(tmp_path, HEAT.format(budget=FAST) + extra)
    # A machine that is always cool.
    monkeypatch.setattr(orchestrate, "read_state", lambda: "nominal")
    results = tmp_path / "results"
    return [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"], results


def heat_cell(results: Path) -> dict:
    """The ledger entry of the one cell."""
    return json.loads((results / "heat.ledger.json").read_text())["cells"]["ok_s0"]


@pytest.mark.parametrize("lost", [True, False])
def test_a_lost_checkpoint_is_not_retried_by_policy(tmp_path, monkeypatch, lost):
    """`retry.failed` restarts a cell that never checkpointed, and refuses one whose saved checkpoint is gone."""
    argv, results = heat(tmp_path, monkeypatch, "\nretry: {failed: true}")
    # The crashing cell leaves the markers a real variant would.
    monkeypatch.setenv("FAKE_MARKERS", "started saved" if lost else "started")
    assert orchestrate.main(argv) == 1
    if lost:
        # One attempt only, and the refusal names the checkpoint that is gone.
        assert heat_cell(results)["attempts"] == 1 and heat_cell(results)["classification"] == "refused"
        assert "checkpoint lost" in heat_cell(results)["error"] and "ppo.ckpt" in heat_cell(results)["error"]
        # The person's decision starts it again, and the record says what was lost.
        monkeypatch.setenv("FAKE_MODE", "pass")
        assert orchestrate.main([*argv, "--allow-fresh-restart"]) == 0
        record = heat_cell(results)["fresh_restarts"][-1]
        assert record["authorised_by"] == "--allow-fresh-restart" and "checkpoint lost" in record["reason"]
    else:
        # The policy's one restart happened, and was recorded.
        assert heat_cell(results)["attempts"] == 2
        assert heat_cell(results)["fresh_restarts"][0]["authorised_by"] == "retry.failed"


def test_the_flag_never_overrides_a_thermal_resume(tmp_path, monkeypatch):
    """A thermally stopped cell without a checkpoint keeps its folder, finished variants and all, despite the flag."""
    argv, results = heat(tmp_path, monkeypatch)
    # A folder and a ledger as a terminated multi-variant cell leaves them.
    folder = results / "ok_s0_20200101_000000"
    folder.mkdir(parents=True)
    entry = {"attempts": 1, "history": [], "classification": "thermal_terminated", "folder": str(folder)}
    (results / "heat.ledger.json").write_text(json.dumps({"cells": {"ok_s0": entry}}))
    monkeypatch.setenv("FAKE_MODE", "pass")
    orchestrate.main([*argv, "--allow-fresh-restart"])
    command = heat_cell(results)["command"]
    assert command[command.index("--resume") + 1] == str(folder)
    assert "fresh_restarts" not in heat_cell(results)


def test_a_completed_cell_whose_folder_was_removed_needs_a_decision(tmp_path, monkeypatch):
    """No rerun on the retry policy alone; with the flag it reruns and is recorded as a fresh restart."""
    argv, results = heat(tmp_path, monkeypatch, "\nretry: {failed: true, stalled: true}")
    monkeypatch.setenv("FAKE_MODE", "pass")
    assert orchestrate.main(argv) == 0
    # The finished folder is moved out of the results.
    done = orchestrate.find_folder(results, "ok_s0")
    done.rename(tmp_path / done.name)
    assert orchestrate.main(argv) == 1
    assert heat_cell(results)["attempts"] == 1 and "not authorised" in heat_cell(results)["error"]
    assert orchestrate.main([*argv, "--allow-fresh-restart"]) == 0
    record = heat_cell(results)["fresh_restarts"][-1]
    assert record["old_folder"] == str(done) and record["reason"].startswith("completed")


def test_an_abandoned_folder_is_never_resumed(tmp_path, monkeypatch):
    """A folder a fresh restart replaced keeps its checkpoint on disk and is not picked up again."""
    argv, results = heat(tmp_path, monkeypatch)
    old = leave_a_checkpoint(tmp_path)
    entry = {"attempts": 2, "history": [], "classification": "failed", "fresh_restarts": [{"old_folder": str(old)}]}
    (results / "heat.ledger.json").write_text(json.dumps({"cells": {"ok_s0": entry}}))
    monkeypatch.setenv("FAKE_MODE", "pass")
    orchestrate.main(argv)
    assert "--resume" not in (heat_cell(results).get("command") or [])


# The real runner's disk check: it says why and exits before making any folder.
FULL_DISK_RUNNER = """
import sys
sys.exit("only 1.0 GB free on the disk holding 'results'; this run needs 5 GB")
"""


def thermally_stopped(results: Path, folder: Path, **extra) -> None:
    """Write the ledger a thermal termination leaves, naming `folder` as the cell's run folder."""
    # One attempt, ended by the thermal action.
    history = [{"classification": "thermal_terminated", "error": "no checkpoint exit"}]
    entry = {"attempts": 1, "history": history, "classification": "thermal_terminated", "folder": str(folder)}
    # The ledger file the orchestrator reads on its next invocation.
    (results / "heat.ledger.json").write_text(json.dumps({"cells": {"ok_s0": entry | extra}}))


@pytest.mark.parametrize("progress", ["runs/ppo_20200101_000000/learning.json", "checkpoints/ppo.saved"])
def test_a_disk_refusal_after_a_thermal_stop_never_starts_afresh_unasked(tmp_path, monkeypatch, progress):
    """Thermal stop, refused resume for lack of disk, rerun: the folder holds progress, so nothing restarts."""
    argv, results = heat(tmp_path, monkeypatch, "\nretry: {failed: true, stalled: true}")
    # A folder with progress and no checkpoint file.
    folder = results / "ok_s0_20200101_000000"
    (folder / progress).parent.mkdir(parents=True)
    (folder / progress).write_text("[]")
    thermally_stopped(results, folder)
    # The resume meets a full disk.
    (tmp_path / "fake.py").write_text(FULL_DISK_RUNNER)
    orchestrate.main(argv)
    assert heat_cell(results)["classification"] == "refused" and "--resume" in heat_cell(results)["command"]
    # Space is freed; the rerun must not quietly begin again in a new folder.
    (tmp_path / "fake.py").write_text(CRASHING_RUNNER)
    monkeypatch.setenv("FAKE_MODE", "pass")
    assert orchestrate.main(argv) == 1
    assert heat_cell(results)["attempts"] == 2 and "not authorised" in heat_cell(results)["error"]
    assert [p for p in results.glob("ok_s0_*") if p.is_dir()] == [folder]


def test_a_thermal_resume_never_picks_an_abandoned_folder(tmp_path, monkeypatch):
    """The replacement was stopped before it made a folder: the folder it replaced is not resumed."""
    argv, results = heat(tmp_path, monkeypatch)
    old = results / "ok_s0_20200101_000000"
    old.mkdir(parents=True)
    # The ledger says `old` was already replaced by a fresh restart.
    thermally_stopped(results, old, fresh_restarts=[{"old_folder": str(old)}])
    monkeypatch.setenv("FAKE_MODE", "pass")
    orchestrate.main(argv)
    assert "--resume" not in (heat_cell(results).get("command") or [])


def cap_run(tmp_path: Path, name: str, cap: int | None) -> MethodComparison:
    """The two-plus-three iteration comparison with the scientific cap set."""
    # The same run as the resume tests use.
    run = comparison(tmp_path, name)
    # The cap under test; set before training, so it enters the settings hash.
    run.comparison.max_interactions = cap
    return run


@pytest.mark.parametrize("stop_at", [2, 4])
def test_the_scientific_cap_stops_at_the_same_iteration_with_and_without_a_resume(tmp_path, monkeypatch, stop_at):
    """A cap crossed at iteration 2 (end of the first budget) or 4 (extension); a suspend before it changes nothing."""
    # An uncapped run shows how many learner interactions each iteration has.
    plain = cap_run(tmp_path, "plain", None)
    plain.train_all()
    decisions = [row["extra_learner_decisions"] for row in plain.learning["ppo"]]
    # A run without a cap writes the verdict it always wrote.
    assert "capped" not in json.loads(next(plain.run_dir.glob("runs/ppo_*/verdict.json")).read_text())
    # One interaction more than the earlier iterations hold, so iteration `stop_at` is the first at or past the cap.
    cap = sum(decisions[: stop_at - 1]) + 1
    # The capped run that is never interrupted.
    reference = cap_run(tmp_path, "ref", cap)
    reference.train_all()
    assert reference.capped == {"ppo": stop_at} and len(reference.learning["ppo"]) == stop_at
    # The same run suspended one iteration before the cap, then continued by a new object.
    flag = tmp_path / "ppo.suspend"
    first = cap_run(tmp_path, "cut", cap)
    first.suspend_file = flag
    with pytest.raises(SuspendRequestedError):
        first.train_all(
            lambda _n, done, what: flag.write_text("1") if done == stop_at - 1 and not isinstance(what, str) else None
        )
    flag.unlink()
    second = cap_run(tmp_path, "scratch", cap)
    second.run_dir = first.run_dir
    second.train_all()
    # Same stopping iteration and the same rows.
    assert second.capped == reference.capped
    assert strip(second.learning["ppo"]) == strip(reference.learning["ppo"])
    # The folder says so, and the 6G analysis reads it as scientific censoring.
    verdict = json.loads(next(second.run_dir.glob("runs/ppo_*/verdict.json")).read_text())
    assert verdict["capped"] == stop_at and verdict["stalled"] is None and verdict["criterion"] == [None, None]
    monkeypatch.setattr(test_exp6g_analysis.A, "CAP_INTERACTIONS", cap)
    assert test_exp6g_analysis.A.stop_category(str(second.run_dir), "cell") == "scientific censoring"
    # A restored (already finished) variant keeps the mark.
    third = cap_run(tmp_path, "again", cap)
    third.run_dir = second.run_dir
    third._restore_variants({"ppo": {"rate": 0.5}})
    assert third.capped == reference.capped


def test_an_unset_cap_leaves_the_checkpoint_settings_hash_as_it_was(tmp_path):
    """Checkpoints written before the option existed still match; a set cap changes the hash."""
    run = comparison(tmp_path, "hash")
    # The settings as they were before the field existed.
    before = asdict(run.comparison)
    del before["max_interactions"]
    variants = [{**asdict(v), "settings": asdict(v.settings)} for v in run.variants]
    assert run._hash_settings() == checkpoint.config_hash(TINY.to_dict(), before, variants)
    run.comparison.max_interactions = 5
    assert run._hash_settings() != checkpoint.config_hash(TINY.to_dict(), before, variants)


def test_the_cap_is_off_by_default_and_refused_where_it_could_never_bind(tmp_path):
    """No cap unless asked; a non-positive cap and a method that counts no interactions are errors."""
    assert ComparisonConfig().max_interactions is None
    with pytest.raises(ValueError, match="positive"):
        MethodComparison(TINY, ComparisonConfig(max_interactions=0), [Variant("ppo", "ppo")])
    with pytest.raises(ValueError, match="reinforce and ppo"):
        MethodComparison(TINY, ComparisonConfig(max_interactions=5), [Variant("genetic", "genetic")])
    # The flag reaches the config.
    parser = run_comparison.build_parser()
    assert run_comparison.comparison_config(parser.parse_args([])).max_interactions is None
    assert run_comparison.comparison_config(parser.parse_args(["--max-interactions", "7"])).max_interactions == 7
    # A folder recorded before the option existed still resumes without it.
    old = {"base_config": TINY.to_dict(), "comparison": asdict(ComparisonConfig()), "variants": []}
    del old["comparison"]["max_interactions"]
    (tmp_path / "config.json").write_text(json.dumps(old, default=str))
    assert run_comparison.resume_differences(tmp_path, TINY, ComparisonConfig(), []) == []


# A record as numerics() writes it, with eight BLAS threads and an OpenMP pool that must not count.
EIGHT = {"threads_effective": [["blas", 8], ["openmp", 2]]}


def _start(monkeypatch, tmp_path, flags, record):
    """Run the runner's main with a faked numerics record; "started" means it reached the comparison."""

    # Stands in for the comparison, so no test here trains anything.
    def reached(*args):
        raise SystemExit("started")

    # The comparison is replaced.
    monkeypatch.setattr(run_comparison, "MethodComparison", reached)
    # So is the environment record the check reads.
    monkeypatch.setattr(checkpoint, "numerics", record)
    # The command line of the run.
    monkeypatch.setattr(sys, "argv", ["run_comparison.py", "--methods", "ppo", "--results", str(tmp_path), *flags])
    with pytest.raises(SystemExit) as stop:
        run_comparison.main()
    # Both outcomes end the program; the message tells them apart.
    return str(stop.value)


def test_required_blas_threads_that_match_let_the_run_start(monkeypatch, tmp_path):
    """The declared count equals the effective BLAS count: the run goes on."""
    # A fake record with eight BLAS threads.
    assert _start(monkeypatch, tmp_path, ["--require-blas-threads", "8"], lambda: EIGHT) == "started"


@pytest.mark.parametrize("effective", [[["blas", 4]], [["blas", 8], ["blas", 1]], [], "not observable"])
def test_required_blas_threads_that_differ_refuse_before_training(monkeypatch, tmp_path, effective):
    """Another count, a second library that disagrees, or nothing observable: refused before the comparison."""
    # The record with this case's counts, run with eight required.
    record = {"threads_effective": effective}
    said = _start(monkeypatch, tmp_path, ["--require-blas-threads", "8"], lambda: record)
    # Refused with the registered words.
    assert said.startswith(checkpoint.THREAD_REFUSAL)


def test_the_thread_check_is_off_by_default(monkeypatch, tmp_path):
    """Without the flag the record is never read."""

    # Reading it would be the check running.
    def unread():
        raise AssertionError("numerics read without --require-blas-threads")

    # No flag, so the run simply starts.
    assert _start(monkeypatch, tmp_path, [], unread) == "started"
