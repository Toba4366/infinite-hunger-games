"""Tests for the experiment manifests (hunger_games/research/manifest.py) and the orchestrator (experiments/orchestrate.py)."""

# The ledger is JSON.
import json

# Process-group checks: the stalled fake's group must be gone.
import os

# Loop variables in the launcher are expanded by hand.
import re

# Removing a run folder so a cell runs again.
import shutil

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
