"""Tests for the experiment manifests (hunger_games/research/manifest.py) and the orchestrator (experiments/orchestrate.py)."""

# Start times of a dead attempt.
import datetime

# The ledger is JSON.
import json

# Process-group checks: the stalled fake's group must be gone.
import os

# Loop variables in the launcher are expanded by hand.
import re

# Removing a run folder so a cell runs again.
import shutil

# The real Popen, for the test that dies inside it.
import subprocess

# The experiments and tests folders are not packages; import their scripts by folder.
import sys

# Waiting for a killed process group to disappear.
import time

# Paths.
from pathlib import Path

# pytest.raises and parametrize.
import pytest

# The loader under test.
from hunger_games.research import manifest as mf

# The repository root.
ROOT = Path(__file__).resolve().parent.parent
# The scripts under test.
sys.path.insert(0, str(ROOT / "experiments"))
sys.path.insert(0, str(ROOT / "tests"))
# The orchestrator, and the launcher parser the lint test already has.
import orchestrate

# The 6G analysis script, loaded from its path by its own test file.
from test_exp6g_analysis import A
from test_runner_flags import _invocations

# A manifest the loader tests share: a control and a treatment at two seeds, the treatment overriding fields.
SMALL = """
name: small
base:
  methods: ppo
  curriculum: lessons_combat
  iterations: 10
  cold_set: {episodes_per_epoch: 16, entropy_bonus: 0.001}
  warm_set: {retention_games: 5}
  config: {reward.discount: 0.995}
  flags: --until-win 0.5
seeds: [1, 2]
groups:
  control:
    role: control
    estimated_hours: 1.5
  treatment:
    role: treatment
    cold_set: {episodes_per_epoch: 64}
    warm_set: null
    flags: --pairs
    depends_on: [control]
    estimated_hours: 2
budget: {max_hours: 10}
metadata: {status: pilot}
"""

# A stand-in for run_comparison.py: it reads --name and --results, makes the run folder, then behaves by its name.
# ok_* writes results after a short sleep; flaky_* leaves a child behind, fails its first attempt and succeeds the
# second; stall_* starts a child and sleeps, silent, past any watchdog; chatty_* prints a line every 0.2 s for three
# seconds and then completes; late_* writes its results and then sleeps silently, so the watchdog kills a cell whose
# folder is already complete; refuse_* prints the runner's disk-refusal message and exits 1 the first time, then
# raises with a short traceback.
FAKE_RUNNER = """
import datetime, pathlib, subprocess, sys, time
# The two flags the fake reads.
args = sys.argv[1:]
name = args[args.index("--name") + 1]
results = pathlib.Path(args[args.index("--results") + 1])
# The run folder, named like make_run_dir names it.
folder = results / f"{name}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
folder.mkdir(parents=True, exist_ok=True)
# A stalling cell: a child in the same process group, then a sleep the watchdog must cut short.
if name.startswith("stall"):
    subprocess.Popen(["sleep", "60"])
    time.sleep(60)
# A flaky cell: a child that outlives the crash and a traceback the first time, results the second.
if name.startswith("flaky") and not (results / f"{name}.tried").exists():
    (results / f"{name}.tried").write_text("1")
    subprocess.Popen(["sleep", "60"])
    raise RuntimeError("boom")
# A chatty slow cell: fifteen progress lines over three seconds, which a progress watchdog must not mistake for a stall.
if name.startswith("chatty"):
    for _ in range(15):
        print("tick", flush=True)
        time.sleep(0.2)
# A late cell: its results are already on disk when it falls silent, so a watchdog kill must still count it complete.
if name.startswith("late"):
    (folder / "results.csv").write_text("variant\\n")
    (folder / "summary.json").write_text("{}")
    time.sleep(60)
# A refusing cell: the disk message the first time, a traceback shorter than the tail window the second.
if name.startswith("refuse"):
    if not (results / f"{name}.tried").exists():
        (results / f"{name}.tried").write_text("1")
        print("refused: 1.0 GB free on the disk holding results", flush=True)
        sys.exit(1)
    raise RuntimeError("boom")
# A completed cell: the two files a finished comparison has.
time.sleep(0.3)
(folder / "results.csv").write_text("variant\\n")
(folder / "summary.json").write_text("{}")
"""

# The queue test's manifest: three independent cells and one that depends on the stalling one.
QUEUE = """
name: queue
base: {methods: ppo, iterations: 1}
seeds: [0]
groups:
  ok: {}
  flaky: {}
  stall: {}
  after_stall: {depends_on: [stall]}
budget: {max_concurrent: 2, max_hours_per_cell: 0.0003, cooldown_seconds: 0, thermal_gate: false}
retry: {failed: true, stalled: false}
metadata: {status: STATUS}
"""

# The progress watchdog test's manifest: a silent cell, a chatty one and a late one, a one-second silence limit, and a budget of
# 0.36 s of wall clock that the run is bound to overrun, so the report's warning line can be checked.
WATCH = """
name: watch
base: {methods: ppo, iterations: 1}
seeds: [0]
groups:
  stall: {}
  chatty: {}
  late: {}
budget: {max_hours: 0.0001, max_concurrent: 3, progress_timeout: 1, cooldown_seconds: 0, thermal_gate: false}
metadata: {status: exploratory}
"""

# The log offset test's manifest: one cell that is refused on its first attempt and fails on its second.
REFUSE = """
name: refuse
base: {methods: ppo, iterations: 1}
seeds: [0]
groups:
  refuse: {}
budget: {cooldown_seconds: 0, thermal_gate: false}
metadata: {status: exploratory}
"""

# The hooks test's manifest: one quick cell, one hook of each kind (each leaves one line in the analysis log). The
# after_cell hook is CHECK, a script that exits 7 unless {run} arrived as exactly one argument naming a folder.
ONE = """
name: one
base: {methods: ppo, iterations: 1}
seeds: [0]
groups:
  ok: {}
budget: {max_hours: 0.001, cooldown_seconds: 0, thermal_gate: false}
analysis:
  after_cell: ["CHECK {run}"]
  after_manifest: ["echo manifest {results}"]
metadata: {status: pilot}
"""

# The after_cell hook's script: one argument, and it is a folder, or exit 7.
CHECK_HOOK = "import os, sys\nsys.exit(0 if len(sys.argv) == 2 and os.path.isdir(sys.argv[1]) else 7)\n"


def _write(tmp_path: Path, text: str, name: str = "m.yaml") -> Path:
    """Write a manifest text to a file and return its path."""
    # One file.
    path = tmp_path / name
    path.write_text(text)
    return path


def _assert_group_gone(pid: int) -> None:
    """The process group `pid` must disappear within five seconds (ESRCH, or EPERM for a group of zombies on macOS)."""
    # Allow a moment for the reaping.
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        try:
            os.killpg(pid, 0)
            time.sleep(0.1)
        except (ProcessLookupError, PermissionError):
            break
    # Gone.
    with pytest.raises((ProcessLookupError, PermissionError)):
        os.killpg(pid, 0)


def _pairs(words: list[str]) -> list[tuple[str, str | None]]:
    """A command's words as (flag, value) pairs, sorted, so two commands compare modulo flag order."""
    # Each flag with the word after it when that word is a value.
    pairs = []
    for i, word in enumerate(words):
        # A flag; its value is the next word unless that is another flag.
        if word.startswith("--"):
            value = words[i + 1] if i + 1 < len(words) and not words[i + 1].startswith("--") else None
            pairs.append((word, value))
    # Sorted, so order does not matter.
    return sorted(pairs, key=str)


def test_loader_expands_groups_by_seeds_and_inherits_with_overrides(tmp_path):
    """Two groups at two seeds give four cells; the treatment's overrides merge, drop and append as documented."""
    loaded = mf.load_manifest(_write(tmp_path, SMALL))
    # Four cells, the control's first because the treatment depends on it.
    assert [c.name for c in loaded.cells] == ["control_s1", "control_s2", "treatment_s1", "treatment_s2"]
    by_name = {c.name: c for c in loaded.cells}
    # The control inherits base as written, in the loader's fixed flag order.
    control = by_name["control_s1"].args
    assert control == [
        "--methods", "ppo", "--curriculum", "lessons_combat", "--iterations", "10",
        "--cold-set", "episodes_per_epoch=16", "--cold-set", "entropy_bonus=0.001",
        "--warm-set", "retention_games=5", "--config", "reward.discount=0.995",
        "--until-win", "0.5", "--seed", "1", "--name", "control_s1",
    ]  # fmt: skip
    # The treatment: the batch size overridden, the other cold setting kept, the warm side dropped, --pairs appended.
    treatment = by_name["treatment_s2"].args
    assert "--cold-set" in treatment and "episodes_per_epoch=64" in treatment and "entropy_bonus=0.001" in treatment
    assert "--warm-set" not in treatment
    assert treatment[-5:] == ["--pairs", "--seed", "2", "--name", "treatment_s2"]
    # Roles and estimates come from the groups.
    assert by_name["control_s1"].role == "control" and by_name["treatment_s1"].role == "treatment"
    assert by_name["control_s1"].estimated_hours == 1.5 and by_name["treatment_s1"].estimated_hours == 2.0
    # The group dependency is expanded to the control's cells.
    assert by_name["treatment_s1"].depends_on == ["control_s1", "control_s2"]
    # The budget keeps its defaults where the file said nothing; the status and retry policy are read.
    assert loaded.budget == {
        "max_hours": 10,
        "max_concurrent": 1,
        "max_hours_per_cell": None,
        "min_free_gb": None,
        "progress_timeout": 900,
        "cooldown_seconds": 210,
        "thermal_gate": True,
        "thermal_recheck_seconds": 30,
        "thermal_sample_seconds": 60,
        "thermal_hold_limit_seconds": 1800,
        "thermal_critical_action": "flag",
        "thermal_suspend_grace_seconds": 300,
        "thread_env": None,
        # The default: warn only.
        "enforce_max_hours": False,
        # No escalation line, and the sleep assertion on (the owner's standing requirement).
        "escalate_hours": None,
        "prevent_sleep": True,
    }
    assert loaded.status == "pilot" and loaded.retry == {"failed": False, "stalled": False}
    # The cost model: 10 iterations at 4.41 s.
    assert mf.estimate_hours(by_name["control_s1"], 4.41) == pytest.approx(44.1 / 3600)


def test_loader_rejects_unknown_keys_cycles_missing_seeds_and_settings_a_method_lacks(tmp_path):
    """Every validation the format promises stops the load with a message naming the problem."""
    # An unknown key at the top level.
    with pytest.raises(mf.ManifestError, match="unknown key"):
        mf.load_manifest(_write(tmp_path, SMALL + "\nnonsense: 1\n"))
    # An unknown key in a group (a typo of seeds).
    with pytest.raises(mf.ManifestError, match="group control: unknown key"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("role: control", "role: control\n    seedz: [3]")))
    # A cycle: the control depending on the treatment that depends on it.
    with pytest.raises(mf.ManifestError, match="cycle"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("role: control", "role: control\n    depends_on: [treatment]")))
    # A group with no seeds and no cells.
    with pytest.raises(mf.ManifestError, match="missing seeds"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("seeds: [1, 2]", "")))
    # A cold setting PPO does not have.
    with pytest.raises(mf.ManifestError, match="has a setting called 'nonsense'"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("entropy_bonus: 0.001", "nonsense: 1")))
    # A setting prefixed with a method not being run.
    with pytest.raises(mf.ManifestError, match="not one of the methods"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("entropy_bonus: 0.001", "reinforce.learning_rate: 1")))
    # A cell whose name is another's plus `_...`: their results folders would match the same pattern.
    with pytest.raises(mf.ManifestError, match="would mix"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("  treatment:", "  control_s1:")))
    # A status the format does not know.
    with pytest.raises(mf.ManifestError, match="metadata.status"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("status: pilot", "status: final")))
    # A progress timeout that is not a positive number of seconds.
    with pytest.raises(mf.ManifestError, match="progress_timeout"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("budget: {max_hours: 10}", "budget: {progress_timeout: -5}")))
    # A boolean progress timeout: YAML's `yes` is True, which is also the integer 1, and must not become a one-second limit.
    with pytest.raises(mf.ManifestError, match="progress_timeout"):
        mf.load_manifest(_write(tmp_path, SMALL.replace("budget: {max_hours: 10}", "budget: {progress_timeout: yes}")))
    # A retry value that is a string: "no" is truthy, so it would retry; the loader refuses anything but true or false.
    with pytest.raises(mf.ManifestError, match="retry values"):
        mf.load_manifest(_write(tmp_path, SMALL + "\nretry: {failed: 'no'}\n"))
    # A hook template with a placeholder that is not run, cell or results.
    with pytest.raises(mf.ManifestError, match="bad placeholder"):
        mf.load_manifest(_write(tmp_path, SMALL + "\nanalysis: {after_cell: ['echo {bogus}']}\n"))


def test_experiment5b_manifest_expands_to_the_launchers_nineteen_commands():
    """Every cell of experiments/manifests/experiment5b.yaml is one of run_experiment5b.sh's calls, flag for flag."""
    # The launcher's calls with the script's variables substituted; loop variables are expanded here.
    launcher: dict[str, list[tuple]] = {}
    for words in _invocations(ROOT / "experiments" / "run_experiment5b.sh"):
        # The shell redirection is not a flag.
        words = [w for w in words if w != "2>&1"]
        # The loop variable in this call, if any, and its values from the script's defaults.
        loops = {"seed": ["16", "19", "20", "21"], "rate": ["0.55", "0.60", "0.67", "0.73", "0.80"]}
        variable = next((v for v in loops if any(re.search(r"\$\{?" + v + r"\}?", w) for w in words)), None)
        # One command per value of the loop variable (one command when there is none).
        for value in loops[variable] if variable else [None]:
            expanded = [re.sub(r"\$\{?" + variable + r"\}?", value, w) for w in words] if variable else words
            launcher[expanded[expanded.index("--name") + 1]] = _pairs(expanded)
    # Nineteen calls, one per cell.
    assert len(launcher) == 19
    # The manifest's cells, compared by name.
    loaded = mf.load_manifest(ROOT / "experiments" / "manifests" / "experiment5b.yaml")
    assert sorted(c.name for c in loaded.cells) == sorted(launcher)
    # Each cell's flags equal the launcher's, modulo order.
    for cell in loaded.cells:
        assert _pairs(cell.args) == launcher[cell.name], cell.name


@pytest.mark.parametrize("path", sorted((ROOT / "experiments" / "manifests").glob("*.yaml")), ids=lambda p: p.name)
def test_every_shipped_manifest_loads(path: Path):
    """The manifests in experiments/manifests/ pass every check the loader makes."""
    # Loading is the check; a manifest has at least one cell.
    assert mf.load_manifest(path).cells


def test_dry_run_of_the_pilot_prints_four_cells_under_two_hours(tmp_path, capsys):
    """exp6_pilot.yaml dry-runs to four arms and an estimate under its two-hour budget; the cost model refuses."""
    # The shipped pilot manifest.
    pilot = str(ROOT / "experiments" / "manifests" / "exp6_pilot.yaml")
    assert orchestrate.main([pilot, "--dry-run", "--results", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    # The four arms and their commands.
    for name in ("control_s16", "klmonitor_s16", "cosine_s16", "lesson_s16"):
        assert f" {name} [" in out and f"--name {name}" in out
    # The levers reach the cold side.
    assert (
        "--cold-set target_kl=10.0" in out
        and "--cold-set lr_schedule=cosine --cold-set lr_min=1e-4 --cold-set lr_horizon=300" in out
    )
    # The total, under two hours.
    total = float(re.search(r"Estimated total ([\d.]+) h", out).group(1))
    assert 0 < total < 2.0
    # The cost model at the default field's 4.41 s per iteration (1.5 h for 4 x 300 iterations) fits the budget;
    # at 7 s per iteration (a loaded machine) the four arms are 2.3 h and the budget refuses them.
    assert orchestrate.main([pilot, "--dry-run", "--results", str(tmp_path), "--seconds-per-iteration", "4.41"]) == 0
    with pytest.raises(SystemExit, match="exceeds budget"):
        orchestrate.main([pilot, "--dry-run", "--results", str(tmp_path), "--seconds-per-iteration", "7"])
    # Zero cells at once would launch nothing forever; it is refused rather than read as "use the manifest's".
    with pytest.raises(SystemExit, match="max-concurrent"):
        orchestrate.main([pilot, "--dry-run", "--results", str(tmp_path), "--max-concurrent", "0"])
    # Nothing ran and nothing was recorded.
    assert not (tmp_path / "exp6_pilot.ledger.json").exists()


def test_queue_completes_retries_stalls_blocks_and_resumes(tmp_path, capsys):
    """A fake runner exercises every path of the queue in a few seconds."""
    # The fake runner and the manifest.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    path = _write(tmp_path, QUEUE.replace("STATUS", "exploratory"))
    results = tmp_path / "results"
    argv = [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]
    # Run: ok completes, flaky fails then passes, stall is terminated, after_stall is blocked; exit code 1.
    started = time.monotonic()
    assert orchestrate.main(argv) == 1
    assert time.monotonic() - started < 30
    # The ledger's verdicts.
    ledger = json.loads((results / "queue.ledger.json").read_text())
    cells = ledger["cells"]
    assert cells["ok_s0"]["classification"] == "completed" and cells["ok_s0"]["attempts"] == 1
    # The flaky cell: one failed attempt with its error line, then a completed one.
    assert cells["flaky_s0"]["classification"] == "completed" and cells["flaky_s0"]["attempts"] == 2
    assert cells["flaky_s0"]["history"][0]["classification"] == "failed"
    assert "boom" in cells["flaky_s0"]["history"][0]["error"]
    # The stalled cell was terminated and not retried; its dependent never ran.
    assert cells["stall_s0"]["classification"] == "stalled" and cells["stall_s0"]["attempts"] == 1
    assert cells["after_stall_s0"]["classification"] == "blocked"
    # The stalled fake's process group (it and its sleep child) is gone, and so is the group of the flaky cell's
    # first attempt, whose sleep child outlived the crash (its pid is in the attempt's history).
    _assert_group_gone(cells["stall_s0"]["pid"])
    _assert_group_gone(cells["flaky_s0"]["history"][0]["pid"])
    # Provenance, outputs and checksums were recorded.
    assert cells["ok_s0"]["commit"] and cells["ok_s0"]["hardware"]["cpus"] >= 1
    assert set(cells["ok_s0"]["checksums"]) == {"results.csv", "summary.json"}
    # The log and the status report exist and the report counts right.
    assert (results / "ok_s0.log").exists() and (results / "queue.status.md").exists()
    assert "**Done** 2 of 4" in (results / "queue.status.md").read_text()
    # Resume: the complete cells are skipped (their attempts unchanged), the stalled one is left out by --skip.
    capsys.readouterr()
    assert orchestrate.main([*argv, "--skip", "stall"]) == 1
    out = capsys.readouterr().out
    assert "skip ok_s0: complete" in out and "skip flaky_s0: complete" in out
    # Nothing was re-run.
    cells = json.loads((results / "queue.ledger.json").read_text())["cells"]
    assert cells["ok_s0"]["attempts"] == 1 and cells["flaky_s0"]["attempts"] == 2
    # --status reports without running.
    assert orchestrate.main([str(path), "--status", "--results", str(results)]) == 0
    assert "| ok_s0 | ok |" in capsys.readouterr().out


def test_progress_watchdog_kills_a_silent_cell_and_spares_a_chatty_one(tmp_path, monkeypatch):
    """A cell silent past progress_timeout is signalled, terminated and classed stalled; one that keeps writing is not."""
    # The fake runner and the manifest.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    path = _write(tmp_path, WATCH)
    results = tmp_path / "results"
    # The silence check runs once a minute in production; five times a second here.
    monkeypatch.setattr(orchestrate, "PROGRESS_POLL_SECONDS", 0.2)
    started = time.monotonic()
    assert orchestrate.main([str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]) == 1
    assert time.monotonic() - started < 30
    cells = json.loads((results / "watch.ledger.json").read_text())["cells"]
    # The silent cell: stalled after one attempt, the silence as its reason (not the wall-clock text), its group gone.
    assert cells["stall_s0"]["classification"] == "stalled" and cells["stall_s0"]["attempts"] == 1
    assert cells["stall_s0"]["error"] == "no log output for 1 s"
    _assert_group_gone(cells["stall_s0"]["pid"])
    # The chatty cell ran three times the timeout, writing all the while, and completed.
    assert cells["chatty_s0"]["classification"] == "completed"
    assert (results / "chatty_s0.log").read_text().count("tick") == 15
    # The late cell fell silent with its results already written: the kill happened, but the folder is complete, so
    # the class is completed, with no error and no second attempt, and nothing of its group survives.
    assert cells["late_s0"]["classification"] == "completed" and cells["late_s0"]["attempts"] == 1
    assert cells["late_s0"]["error"] is None
    _assert_group_gone(cells["late_s0"]["pid"])
    # The budget is recorded with the timeout, and the run overran max_hours, so the report warns.
    ledger = json.loads((results / "watch.ledger.json").read_text())
    assert ledger["budget"]["progress_timeout"] == 1 and ledger["budget"]["hours_used"] > 0.0001
    assert "**Warning**: hours used" in (results / "watch.status.md").read_text()


def test_an_attempt_is_classified_from_its_own_log_text_only(tmp_path):
    """After a disk refusal, a rerun whose short failure sits below the old refusal in the log is failed, not refused."""
    # The fake runner and the one-cell manifest.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    path = _write(tmp_path, REFUSE)
    results = tmp_path / "results"
    argv = [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]
    # The first attempt prints the runner's refusal message: refused, and the queue stops with exit code 3.
    assert orchestrate.main(argv) == 3
    assert json.loads((results / "refuse.ledger.json").read_text())["cells"]["refuse_s0"]["classification"] == "refused"
    # The rerun's attempt raises; the refusal text is still in the log, within 4,000 bytes of the end, above it.
    assert orchestrate.main(argv) == 1
    entry = json.loads((results / "refuse.ledger.json").read_text())["cells"]["refuse_s0"]
    assert entry["attempts"] == 2 and entry["classification"] == "failed" and "boom" in entry["error"]
    assert orchestrate.DISK_REFUSAL in (results / "refuse_s0.log").read_text()


# Two quick cells under a budget far shorter than one of them.
BUDGET = """
name: money
base: {methods: ppo, iterations: 1}
seeds: [0]
groups:
  ok: {}
  second: {}
budget: {max_hours: MAX, enforce_max_hours: ENFORCE, cooldown_seconds: 0, thermal_gate: false}
metadata: {status: exploratory}
"""


@pytest.mark.parametrize(
    # Cases: generous and enforced; spent and enforced; spent and not enforced.
    ("limit", "enforce", "status", "done"),
    [("1", "true", 0, 2), ("0.00001", "true", 3, 1), ("0.00001", "false", 0, 2)],
)
def test_an_enforced_budget_refuses_only_new_cells(tmp_path, limit, enforce, status, done):
    """Below the budget all launch; past it the next is refused and the running one finished; unenforced only warns."""
    # The fake runner's quick cell takes 0.3 s, far past the 0.036 s budget, and is never killed for it.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    # This case's budget written into the manifest; exit code 3 below is a stopped queue.
    path = _write(tmp_path, BUDGET.replace("MAX", limit).replace("ENFORCE", enforce))
    results = tmp_path / "results"
    assert orchestrate.main([str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]) == status
    ledger = json.loads((results / "money.ledger.json").read_text())
    # How many cells ran to the end.
    assert [c["classification"] for c in ledger["cells"].values()].count("completed") == done
    # The refusal is in the ledger exactly when the queue stopped on it.
    assert [r["cell"] for r in ledger.get("budget_refusals", [])] == (["second_s0"] if status == 3 else [])


def test_an_enforced_budget_also_holds_back_a_retry(tmp_path):
    """The owed retry is a new launch: refused once the budget is spent, and the cell keeps its failed state."""
    # A runner that always fails, almost no budget, and the one-retry policy.
    fake = tmp_path / "fake.py"
    fake.write_text("raise SystemExit('boom')")
    text = BUDGET.replace("MAX", "0.000001").replace("ENFORCE", "true") + "retry: {policy: once_from_scratch}\n"
    results = tmp_path / "results"
    argv = [str(_write(tmp_path, text)), "--results", str(results), "--runner", f"{sys.executable} {fake}"]
    assert orchestrate.main(argv) == 3
    ledger = json.loads((results / "money.ledger.json").read_text())
    # The first cell ran once, failed, and was not retried.
    cell = ledger["cells"]["ok_s0"]
    assert cell["attempts"] == 1 and cell["classification"] == "failed"
    # The refusal names whichever launch came next.
    assert ledger["budget_refusals"][0]["cell"] in ("ok_s0", "second_s0")


def test_a_dead_attempt_counts_its_hours_from_its_log(tmp_path):
    """An attempt whose orchestrator died is charged from start to its log's last write, with no history item."""
    # The results folder as the dead invocation left it.
    results = tmp_path / "results"
    results.mkdir()
    # An attempt started two hours ago, never ended.
    start = datetime.datetime.now() - datetime.timedelta(hours=2)
    # Its ledger entry: counted, with no history item.
    entry = {"attempts": 1, "history": [], "start": start.isoformat(), "end": None}
    # Written where the orchestrator will read it.
    (results / "money.ledger.json").write_text(json.dumps({"cells": {"ok_s0": entry}}))
    # Its log was last written one hour after the start.
    log = results / "ok_s0.log"
    log.write_text("iteration 1")
    os.utime(log, (start.timestamp() + 3600,) * 2)
    # Half an hour of budget: the lost hour alone spends it.
    path = _write(tmp_path, BUDGET.replace("MAX", "0.5").replace("ENFORCE", "true"))
    # So nothing may start.
    assert orchestrate.main([str(path), "--results", str(results), "--runner", "false"]) == 3
    # One hour charged, and still no history item for the analysis to misread.
    ledger = json.loads((results / "money.ledger.json").read_text())
    assert ledger["cells"]["ok_s0"]["lost_seconds"] == pytest.approx(3600, abs=1)
    assert ledger["cells"]["ok_s0"]["history"] == []
    # The refusal is in the status file too.
    assert "**Budget refusals**" in (results / "money.status.md").read_text()


def test_frozen_manifests_do_not_enforce_their_budget():
    """The frozen 6F manifests keep the warning alone."""
    # Both frozen stages load, as shipped, with the switch off.
    for name in ("exp6f_stage1", "exp6f_stage2"):
        assert (
            mf.load_manifest(ROOT / "experiments" / "manifests" / f"{name}.yaml").budget["enforce_max_hours"] is False
        )


def test_a_thread_refusal_is_classified_refused_and_stops_the_queue(tmp_path):
    """A runner that refuses its thread count would do so in every cell, so the queue stops at the first."""
    # A fake runner that only prints the refusal.
    fake = tmp_path / "fake.py"
    fake.write_text(f"raise SystemExit('{orchestrate.THREAD_REFUSAL}: 8 required')")
    results = tmp_path / "results"
    argv = [str(_write(tmp_path, REFUSE)), "--results", str(results), "--runner", f"{sys.executable} {fake}"]
    # Exit code 3 is the stopped queue.
    assert orchestrate.main(argv) == 3
    # Classed as refused, not failed.
    assert json.loads((results / "refuse.ledger.json").read_text())["cells"]["refuse_s0"]["classification"] == "refused"


def test_a_confirmatory_manifest_that_changed_after_its_ledger_is_refused(tmp_path):
    """Once a confirmatory manifest has a ledger, editing the file is refused; a pilot's edit is recorded instead."""
    # The fake runner and a confirmatory manifest, run on its one quick cell.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    text = QUEUE.replace("STATUS", "confirmatory")
    path = _write(tmp_path, text)
    results = tmp_path / "results"
    argv = [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}", "--only", "ok"]
    assert orchestrate.main(argv) == 0
    # The ledger recorded the file's sha256.
    recorded = json.loads((results / "queue.ledger.json").read_text())["manifest"]["sha256"]
    assert recorded == mf.file_sha256(path)
    # A change to the file, however small, is refused.
    path.write_text(text + "\n# edited\n")
    with pytest.raises(SystemExit, match="confirmatory"):
        orchestrate.main(argv)
    # The same edit on a pilot is run and the old fingerprint kept in the ledger.
    path.write_text(text.replace("confirmatory", "pilot") + "\n# edited\n")
    assert orchestrate.main(argv) == 0
    assert json.loads((results / "queue.ledger.json").read_text())["manifest_changed_from"] == recorded


def test_find_folder_needs_the_whole_remainder_to_be_a_stamp(tmp_path):
    """A folder `control_long_<stamp>` belongs to the cell `control_long`, never to a cell named `control`."""
    # Only the longer name's complete folder exists in a shared results folder.
    folder = tmp_path / "control_long_20250101_120000"
    folder.mkdir()
    for name in orchestrate.RESULT_FILES:
        (folder / name).write_text("")
    # The shorter name finds nothing and is not complete; the longer finds its folder.
    assert orchestrate.find_folder(tmp_path, "control") is None
    assert not orchestrate.is_complete(orchestrate.find_folder(tmp_path, "control"))
    assert orchestrate.find_folder(tmp_path, "control_long") == folder


def test_hooks_run_once_the_lock_is_held_and_an_edited_pilot_records_its_new_config(tmp_path, capsys):
    """after_manifest hooks fire once, a live lock refuses, a stale one is renamed, an edited pilot records its args."""
    # The fake runner, the hook's check script, and the one-cell manifest with both hooks.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    check = tmp_path / "check.py"
    check.write_text(CHECK_HOOK)
    text = ONE.replace("CHECK", f"{sys.executable} {check}")
    path = _write(tmp_path, text)
    # The results folder has a space in its path, as the repository's own does: `{run}` must reach the hook whole.
    results = tmp_path / "with space" / "results"
    argv = [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]
    # A lock naming a live process (this one) refuses the run and leaves the lock alone.
    results.mkdir(parents=True)
    lock = results / "one.lock"
    lock.write_text(str(os.getpid()))
    with pytest.raises(SystemExit, match="is running one"):
        orchestrate.main(argv)
    # A lock whose content is not a pid (a truncated write) counts as stale and is taken over.
    lock.write_text("not a pid")
    # The first run: the cell completes, each hook leaves one header line, the lock is released.
    assert orchestrate.main(argv) == 0
    # The stale lock was renamed aside with its content, never deleted.
    aside = list(results.glob("one.lock.stale.*"))
    assert len(aside) == 1 and aside[0].read_text() == "not a pid"
    analysis_log = results / "one.analysis.log"
    assert analysis_log.read_text().count("===") == 2 and not lock.exists()
    ledger = json.loads((results / "one.ledger.json").read_text())
    assert ledger["analysis"][0]["exit_code"] == 0 and ledger["cells"]["ok_s0"]["analysis"][0]["exit_code"] == 0
    # A rerun of the finished manifest skips the cell and repeats no hook; its estimate no longer counts.
    capsys.readouterr()
    assert orchestrate.main(argv) == 0
    assert "Estimated total 0.00 h to run" in capsys.readouterr().out
    assert analysis_log.read_text().count("===") == 2
    # The pilot is edited (two iterations) and its folder removed, so the cell runs again with the new command.
    path.write_text(text.replace("iterations: 1", "iterations: 2"))
    shutil.rmtree(orchestrate.find_folder(results, "ok_s0"))
    # Rerunning a completed cell is a fresh restart, which the person has to ask for.
    assert orchestrate.main([*argv, "--allow-fresh-restart"]) == 0
    entry = json.loads((results / "one.ledger.json").read_text())["cells"]["ok_s0"]
    assert entry["attempts"] == 2 and entry["config"]["iterations"] == 2
    assert entry["command"][entry["command"].index("--iterations") + 1] == "2"
    assert entry["args"] == entry["command"][len(argv[-1].split()) : -2]
    # The cell hook ran for the new folder; the manifest hook did not run again.
    assert analysis_log.read_text().count("===") == 3


# ---- retry.policy once_from_scratch (experiment 6G, design section 8a) ------------------------------------------

# A cell whose n-th attempt does the n-th word of FAKE_SCRIPT (the last word repeats).
ONCE_RUNNER = """
import datetime, json, os, pathlib, signal, sys, time
args = sys.argv[1:]
name = args[args.index("--name") + 1]
results = pathlib.Path(args[args.index("--results") + 1])
# Which attempt this is.
counter = results / f"{name}.n"
number = int(counter.read_text()) if counter.exists() else 0
counter.write_text(str(number + 1))
script = os.environ["FAKE_SCRIPT"].split()
mode = script[min(number, len(script) - 1)]
# An implementation failure before any folder exists.
if mode == "nofolder":
    sys.exit("boom")
# The folder: the resumed one, or a new one of its own.
if "--resume" in args:
    folder = pathlib.Path(args[args.index("--resume") + 1])
else:
    folder = results / f"{name}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    while folder.exists():
        time.sleep(0.1)
        folder = results / f"{name}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    folder.mkdir(parents=True)
# What the real runner writes when the orchestrator says this is a restart.
if record := os.environ.get("HG_FRESH_RESTART"):
    (folder / "fresh_restart.jsonl").write_text(record + "\\n")
# A failure that leaves a folder and no checkpoint.
if mode == "bare":
    sys.exit("boom")
(folder / "checkpoints").mkdir(exist_ok=True)
(folder / "checkpoints" / "ppo.ckpt").write_text("x")
if mode == "fail":
    sys.exit("boom")
# A kill signal from outside.
if mode == "kill":
    os.kill(os.getpid(), signal.SIGKILL)
# The user's Ctrl-C reaches the orchestrator, which is this process's parent.
if mode == "interrupt":
    os.kill(os.getppid(), signal.SIGINT)
    time.sleep(60)
# Silent past the wall-clock limit.
if mode in ("hang", "die"):
    time.sleep(60)
# Heat: ask for it, wait for the suspend request, then exit as the real runner does ("deaf" never answers).
if mode in ("suspend", "deaf"):
    flag = pathlib.Path(args[args.index("--suspend-file") + 1])
    (results / "hot").write_text("x")
    while not flag.exists():
        time.sleep(0.05)
    (results / "hot").unlink()
    if mode == "deaf":
        time.sleep(60)
    sys.exit(75)
# A finished run: "cap" and "stall" differ only in what the verdict says.
run = folder / "runs" / "ppo_20200101_000000"
run.mkdir(parents=True)
(run / "learning.json").write_text(json.dumps([{"extra_learner_decisions": 100 if mode == "cap" else 1}]))
verdict = {"stalled": 1 if mode == "stall" else None}
if mode == "cap":
    verdict["capped"] = 1
(run / "verdict.json").write_text(json.dumps(verdict))
(folder / "results.csv").write_text("variant\\n")
(folder / "summary.json").write_text("{}")
"""

# One cell under the new policy; the budget's extra keys are filled in by each test.
ONCE = """
name: once
base: {{methods: ppo, iterations: 1}}
seeds: [0]
groups:
  ok: {{}}
budget: {{cooldown_seconds: 0, thermal_sample_seconds: 0.1, thermal_recheck_seconds: 0.05,
         thermal_critical_action: suspend, thermal_suspend_grace_seconds: 0.5, max_hours_per_cell: 0.001}}
retry: {{policy: once_from_scratch, thermal_resume_validated: true}}
metadata: {{status: exploratory}}
"""


def once_queue(tmp_path: Path, monkeypatch, script: str):
    """The one-cell queue under the new policy: a function that runs it once and returns (exit code, ledger entry)."""
    fake = tmp_path / "fake.py"
    fake.write_text(ONCE_RUNNER)
    path = _write(tmp_path, ONCE.format())
    results = tmp_path / "results"
    monkeypatch.setenv("FAKE_SCRIPT", script)
    # The machine is hot only while the fake cell says so.
    monkeypatch.setattr(orchestrate, "read_state", lambda: "critical" if (results / "hot").exists() else "nominal")
    argv = [str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"]

    def run(*extra: str) -> tuple[int, dict]:
        # Ctrl-C leaves through SystemExit(130).
        try:
            code = orchestrate.main([*argv, *extra])
        except SystemExit as stop:
            code = stop.code
        return code, json.loads((results / "once.ledger.json").read_text())["cells"]["ok_s0"]

    return run, results


def analysed(results: Path, entry: dict) -> dict:
    """The 6G analysis script's own reading of the cell (it raises on a ledger it cannot explain)."""
    folder = entry.get("folder") if entry["classification"] == "completed" else None
    return A.cell_state("ok_s0", entry, folder, [])


@pytest.mark.parametrize(
    ("mode", "reason"),
    [("ok", None), ("cap", "scientific censoring"), ("stall", "algorithmic stop (stall rule)")],
)
def test_once_policy_never_retries_a_finished_run(tmp_path, monkeypatch, mode, reason):
    """Criterion met, scientific cap and the trainer's stall rule are all results: one attempt, no interruption."""
    run, results = once_queue(tmp_path, monkeypatch, mode)
    for _ in range(2):
        code, entry = run()
        assert code == 0 and entry["attempts"] == 1 and entry["classification"] == "completed"
    assert A.interruptions(entry) == [] and not analysed(results, entry)["missing"]
    # The finished folder tells the two ways of missing the criterion apart.
    if reason:
        monkeypatch.setattr(A, "CAP_INTERACTIONS", 100)
        assert A.stop_category(entry["folder"], "ok_s0") == reason


@pytest.mark.parametrize(
    ("mode", "category"),
    [
        ("interrupt", "operational"),
        ("kill", "operational"),
        ("hang", "operational"),
        ("die", "operational"),
        ("fail", "implementation"),
        ("nofolder", "implementation"),
    ],
)
def test_once_policy_retries_a_failure_once_from_scratch(tmp_path, monkeypatch, mode, category):
    """Every operational and implementation failure gets one recorded retry in a new folder, without --resume."""
    run, results = once_queue(tmp_path, monkeypatch, f"{mode} ok")
    if mode == "die":
        # The orchestrator dies mid-cell: the ledger keeps a start and no end, and no history item.
        def die(self):
            running = next(iter(self.running.values()))
            # Wait for the runner's folder, so the death is in mid-run.
            while not list(results.glob("ok_s0_*/checkpoints/ppo.ckpt")):
                time.sleep(0.05)
            orchestrate.terminate_group(running["proc"])
            raise KeyboardInterrupt

        with monkeypatch.context() as patch:
            patch.setattr(orchestrate.Orchestrator, "poll", die)
            with pytest.raises(KeyboardInterrupt):
                run()
    code, entry = run()
    # A user's interrupt ends the invocation, so the retry is the next one.
    if mode == "interrupt":
        assert code == 130
        code, entry = run()
    assert code == 0 and entry["classification"] == "completed" and entry["attempts"] == 2
    assert "--resume" not in entry["command"]
    assert A.interruptions(entry) == [category] and not analysed(results, entry)["resumed"]
    # The restart is in the ledger and in the new folder.
    record = entry["fresh_restarts"][-1]
    assert record["authorised_by"] == "retry.policy once_from_scratch" and record["attempt"] == 2
    written = json.loads((Path(entry["folder"]) / "fresh_restart.jsonl").read_text())
    assert written["old_folder"] == record["old_folder"] != entry["folder"]


@pytest.mark.parametrize("script", ["kill kill", "fail fail", "nofolder nofolder"])
def test_once_policy_records_missing_after_the_retry_and_never_runs_it_again(tmp_path, monkeypatch, script):
    """Two failures, with or without folders: the cell is missing, on reruns and under --allow-fresh-restart too."""
    run, results = once_queue(tmp_path, monkeypatch, f"{script} ok")
    for extra in ([], [], ["--allow-fresh-restart"]):
        code, entry = run(*extra)
        assert code == 1 and entry["attempts"] == 2 and entry["classification"] == "missing"
    assert analysed(results, entry)["missing"]
    assert "**Missing**" in (results / "once.status.md").read_text()


@pytest.mark.parametrize(
    ("script", "classes", "resumed"),
    [
        ("suspend ok", ["thermal_suspended", "completed"], True),
        ("suspend fail ok", ["thermal_suspended", "failed", "completed"], False),
        ("deaf ok", ["thermal_terminated", "completed"], False),
        ("fail suspend ok", ["failed", "thermal_suspended", "completed"], True),
    ],
)
def test_once_policy_thermal_stops_keep_the_retry_and_only_a_suspension_resumes(
    tmp_path, monkeypatch, script, classes, resumed
):
    """A suspension resumes its folder; a later failure still has its retry; a termination starts again."""
    run, results = once_queue(tmp_path, monkeypatch, script)
    code, entry = run()
    assert code == orchestrate.EXIT_THERMAL
    code, entry = run()
    assert code == 0 and [item["classification"] for item in entry["history"]] == classes
    assert ("--resume" in entry["command"]) is resumed
    named = {"failed": "implementation", "thermal_suspended": "thermal", "thermal_terminated": "thermal"}
    assert A.interruptions(entry) == [named[c] for c in classes[:-1]]
    assert analysed(results, entry)["resumed"] is resumed
    # A resume after a failure is accepted only on the retry's own folder, started after that failure.
    if resumed and "failed" in classes and classes[0] == "failed":
        record = entry["fresh_restarts"][-1]
        for wrong in ({"new_folder": record["old_folder"]}, {"attempt": 1}):
            with pytest.raises(SystemExit, match="must start from scratch"):
                analysed(results, {**entry, "fresh_restarts": [{**record, **wrong}]})


def test_once_policy_accepts_a_run_that_finished_after_its_orchestrator_died(tmp_path, monkeypatch):
    """A complete folder with no history item is recorded as completed, so the analysis does not refuse it."""
    run, results = once_queue(tmp_path, monkeypatch, "ok")
    run()
    # Rewrite the ledger as a death just before `finish` would have left it.
    ledger = json.loads((results / "once.ledger.json").read_text())
    ledger["cells"]["ok_s0"].update(history=[], end=None, classification=None)
    (results / "once.ledger.json").write_text(json.dumps(ledger))
    code, entry = run()
    assert code == 0 and entry["classification"] == "completed" and A.interruptions(entry) == []


@pytest.mark.parametrize(
    ("old", "new", "message"),
    [
        ("policy: once_from_scratch", "policy: twice", "must be once_from_scratch"),
        ("policy: once_from_scratch", "policy: once_from_scratch, failed: true", "failed"),
        ("thermal_resume_validated: true", "thermal_resume_validated: false", "needs retry.thermal_resume_validated"),
        ("thermal_resume_validated: true", "thermal_resume_validated: 'yes'", "true or false"),
    ],
)
def test_the_once_policy_is_validated(tmp_path, old, new, message):
    """One policy name, not mixed with the old switches, and no suspend action without validated resume."""
    with pytest.raises(mf.ManifestError, match=message):
        mf.load_manifest(_write(tmp_path, ONCE.format().replace(old, new)))


def test_a_manifest_can_set_the_scientific_cap(tmp_path):
    """The `max_interactions` field becomes the runner's flag."""
    text = ONCE.format().replace("iterations: 1}", "iterations: 1, max_interactions: 95000000}")
    args = mf.load_manifest(_write(tmp_path, text)).cells[0].args
    assert args[args.index("--max-interactions") + 1] == "95000000"


@pytest.mark.parametrize("retried", [False, True])
@pytest.mark.parametrize("where", ["provenance", "Popen"])
@pytest.mark.parametrize("retry", ["once", "old"])
def test_a_death_while_starting_is_never_a_silent_restart(tmp_path, monkeypatch, retry, where, retried):
    """Power failing around the launch: a started attempt is in the ledger, and what follows is recorded or refused."""
    if retry == "old":
        # The same cell under the two per-class switches.
        text = ONCE.replace("policy: once_from_scratch, thermal_resume_validated: true", "failed: true")
        monkeypatch.setattr(sys.modules[__name__], "ONCE", text)
    run, results = once_queue(tmp_path, monkeypatch, "bare ok" if retried else "ok")
    real_popen = subprocess.Popen
    real_provenance = orchestrate.provenance
    starts = []

    def die(*args, **kwargs):
        # git runs through Popen too: only the fake cell's launch counts.
        if where == "Popen" and "--name" not in args[0]:
            return real_popen(*args, **kwargs)
        starts.append(1)
        # The first start goes through when the death is to hit the retry.
        if len(starts) == (2 if retried else 1):
            raise KeyboardInterrupt
        return (real_popen if where == "Popen" else real_provenance)(*args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(*((orchestrate.subprocess, "Popen") if where == "Popen" else (orchestrate, "provenance")), die)
        with pytest.raises(KeyboardInterrupt):
            run()
    code, entry = run()
    records = entry.get("fresh_restarts", [])
    if where == "provenance":
        # Nothing was saved and nothing started, so the next launch is the one that was due.
        assert code == 0 and entry["attempts"] == 1 + retried and len(records) == int(retried)
    elif retry == "once" and not retried:
        # The dead first attempt used the retry, and the restart says so.
        assert code == 0 and entry["attempts"] == 2 and records[0]["authorised_by"] == "retry.policy once_from_scratch"
        assert records[0]["old_folder"] == "" and A.interruptions(entry) == ["operational"]
    elif retry == "once":
        # A failure and a dead retry: missing, and never run a second time.
        assert code == 1 and entry["classification"] == "missing" and entry["attempts"] == 2
    else:
        # Without the policy a person decides, and a second rerun does not slip past the refusal.
        for status, cell in ((code, entry), run()):
            assert status == 1 and cell["classification"] == "refused" and cell["attempts"] == 1 + retried
        code, entry = run("--allow-fresh-restart")
        assert code == 0 and entry["fresh_restarts"][-1]["authorised_by"] == "--allow-fresh-restart"
        assert entry["fresh_restarts"][-1]["reason"] == "interrupted: orchestrator died"


def test_once_policy_a_lost_suspension_checkpoint_needs_a_person(tmp_path, monkeypatch):
    """A suspended attempt with nothing to resume is refused; the flag restarts it, recorded and free."""
    run, results = once_queue(tmp_path, monkeypatch, "suspend ok")
    assert run()[0] == orchestrate.EXIT_THERMAL
    # The checkpoint disappears.
    next(results.glob("ok_s0_*/checkpoints/ppo.ckpt")).unlink()
    for _ in range(2):
        code, entry = run()
        assert code == 1 and entry["classification"] == "refused" and entry["attempts"] == 1
        assert "checkpoint lost" in entry["error"]
    code, entry = run("--allow-fresh-restart")
    assert code == 0 and "--resume" not in entry["command"]
    assert entry["fresh_restarts"][-1]["authorised_by"] == "--allow-fresh-restart"
    assert A.interruptions(entry) == ["thermal"]
