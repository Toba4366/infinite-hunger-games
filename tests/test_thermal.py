"""Tests for the thermal reader (hunger_games/research/thermal.py) and the orchestrator's cooldown and thermal gate."""

# Hashing a frozen manifest's file.
import hashlib

# The ledger is JSON.
import json

# File times are set by hand.
import os

# Finds caffeinate, which exists only on macOS.
import shutil

# A stand-in orphaned runner.
import subprocess

# The fake runner is run with this interpreter.
import sys

# Wall-clock and monotonic times.
import time

# The fake Foundation module.
import types

# Paths.
from pathlib import Path

# Checks whether the caffeinate process is gone.
import psutil

# pytest.raises, parametrize and monkeypatch.
import pytest

# The loader and the reader under test.
from hunger_games.research import manifest as mf
from hunger_games.research import thermal

# The repository root, and the scripts and test helpers that live in folders which are not packages.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "experiments"))
sys.path.insert(0, str(ROOT / "tests"))
# The orchestrator, and the fake runner and manifest writer the orchestrator tests already have.
import orchestrate
from test_orchestrator import FAKE_RUNNER, _write

# A manifest with BUDGET filled in by each test; ok cells finish in 0.3 s, chatty ones run for three seconds.
TEMPLATE = """
name: heat
base: {{methods: ppo, iterations: 1}}
seeds: [{seeds}]
groups:
  {group}: {{}}
budget: {{{budget}}}
metadata: {{status: exploratory}}
"""


def _sequence(*states: str):
    """A fake reader that returns the given states in order, then the last one for ever."""
    # A mutable list so each call consumes one entry.
    remaining = list(states)

    def reader() -> str:
        """The next state, or the last one once the list is used up."""
        # Keep the final entry so a long run never runs dry.
        return remaining.pop(0) if len(remaining) > 1 else remaining[0]

    return reader


def _run(tmp_path: Path, monkeypatch, reader, budget: str, group: str = "ok", seeds: str = "0"):
    """Run a one-group manifest with the fake reader injected; return the exit code, the ledger and the status text."""
    # The fake runner script and the manifest.
    fake = tmp_path / "fake.py"
    fake.write_text(FAKE_RUNNER)
    path = _write(tmp_path, TEMPLATE.format(seeds=seeds, group=group, budget=budget))
    results = tmp_path / "results"
    # The orchestrator looks the reader up when it is built, so patching the module name is enough.
    monkeypatch.setattr(orchestrate, "read_state", reader)
    code = orchestrate.main([str(path), "--results", str(results), "--runner", f"{sys.executable} {fake}"])
    ledger = json.loads((results / "heat.ledger.json").read_text())
    return code, ledger, (results / "heat.status.md").read_text()


def _run_in(tmp_path: Path, monkeypatch, budget: str, state: str = "nominal"):
    """Like `_run` but keeps the results folder the test prepared; the gate reads `state` (nominal unless given)."""
    return _run(tmp_path, monkeypatch, _sequence(state), budget)


@pytest.mark.parametrize(
    ("text", "state"),
    [
        (
            "Note: No thermal warning level has been recorded\nNote: No performance warning level has been recorded\n",
            "nominal",
        ),
        ("CPU_Scheduler_Limit = 100\nCPU_Available_CPUs = 8\nCPU_Speed_Limit = 100\n", "nominal"),
        ("CPU_Scheduler_Limit = 100\nCPU_Available_CPUs = 8\nCPU_Speed_Limit = 70\n", "serious"),
        ("Thermal warning level: 1\n", "fair"),
        ("something else entirely\n", "unavailable"),
        ("CPU_Speed_Limit = abc\n", "unavailable"),
    ],
)
def test_pmset_text_maps_to_a_state(text, state):
    """The coarse reader recognises the no-warning notes, a speed limit, a warning level, and gives up on the rest."""
    # The parser is pure text in, name out.
    assert thermal.parse_pmset(text) == state


def test_reader_order_severity_and_fallback(monkeypatch):
    """Severity orders the states, pyobjc wins when it works, and pmset answers when it does not."""
    # Coolest to hottest, with anything else below nominal.
    assert [thermal.severity(s) for s in ("nominal", "fair", "serious", "critical", "unavailable")] == [0, 1, 2, 3, -1]
    # pyobjc answered: pmset is never asked.
    monkeypatch.setattr(thermal, "read_pyobjc", lambda: "fair")
    monkeypatch.setattr(thermal, "read_pmset", lambda: pytest.fail("pmset should not be called"))
    assert thermal.read_state() == "fair"
    # pyobjc unavailable: pmset decides.
    monkeypatch.setattr(thermal, "read_pyobjc", lambda: "unavailable")
    monkeypatch.setattr(thermal, "read_pmset", lambda: "serious")
    assert thermal.read_state() == "serious"
    # The real reader returns a name from the known set whatever the machine is doing.
    monkeypatch.undo()
    assert thermal.read_state() in (*thermal.STATES, thermal.UNAVAILABLE)


def test_a_missing_pmset_is_unavailable(monkeypatch):
    """A machine without pmset (or one that hangs) gives "unavailable", never an exception."""

    # Pretend the command does not exist.
    def missing(*_args, **_kwargs):
        """The error subprocess raises for a command that is not installed."""
        raise FileNotFoundError("pmset")

    monkeypatch.setattr(thermal.subprocess, "run", missing)
    assert thermal.read_pmset() == "unavailable"


def test_the_cooldown_separates_cells_and_is_recorded(tmp_path, monkeypatch):
    """Two cells with a 1 s cooldown: the second waits about a second, the first does not, the totals add up."""
    code, ledger, status = _run(
        tmp_path, monkeypatch, _sequence("nominal"), "cooldown_seconds: 1, thermal_recheck_seconds: 0.1", seeds="0, 1"
    )
    assert code == 0
    first, second = ledger["cells"]["ok_s0"], ledger["cells"]["ok_s1"]
    # The first cell had nothing before it; the second waited out the cooldown (at least 0.9 s, allowing clock grain).
    assert first["thermal"]["cooldown_seconds"] == 0
    assert 0.9 <= second["thermal"]["cooldown_seconds"] < 3
    # The same record is kept with the attempt, and the run totals match.
    assert second["history"][0]["thermal"]["cooldown_seconds"] == second["thermal"]["cooldown_seconds"]
    assert ledger["thermal"]["cooldown_seconds"] == pytest.approx(second["thermal"]["cooldown_seconds"])
    # The status report states the time.
    assert "Thermal: cooldown 1 s" in status


def test_fair_and_serious_hold_until_two_nominal_readings(tmp_path, monkeypatch, capsys):
    """serious, fair, then two nominal readings: one hold, three rechecks, and the progress watchdog stays quiet."""
    reader = _sequence("serious", "fair", "nominal", "nominal")
    budget = "cooldown_seconds: 0, thermal_recheck_seconds: 0.4, thermal_sample_seconds: null, progress_timeout: 1"
    code, ledger, _status = _run(tmp_path, monkeypatch, reader, budget)
    # The cell completed: a 1.2 s hold before the cell never counts as log silence (the cell had not started).
    assert code == 0 and ledger["cells"]["ok_s0"]["classification"] == "completed"
    cell = ledger["cells"]["ok_s0"]["thermal"]
    assert cell["holds"] == 1 and 1.0 <= cell["hold_seconds"] < 3
    assert ledger["thermal"]["samples"] == {"serious": 1, "fair": 1, "nominal": 2}
    assert ledger["thermal"]["max_state"] == "serious"
    # The run log narrates the hold.
    out = capsys.readouterr().out
    assert "holding new launches" in out and "0 of 2 good readings" in out and "the hold is over" in out
    assert "thermal: cooldown 0 s after every cell" in out


def test_one_nominal_reading_between_hot_ones_does_not_release_the_hold(tmp_path, monkeypatch):
    """A single good reading is not a stable return: nominal, hot, nominal, nominal needs the last two."""
    reader = _sequence("serious", "nominal", "serious", "nominal", "nominal")
    budget = "cooldown_seconds: 0, thermal_recheck_seconds: 0.2, thermal_sample_seconds: null"
    code, ledger, _status = _run(tmp_path, monkeypatch, reader, budget)
    assert code == 0
    # Five readings were taken before the cell started: the hold lasted four rechecks.
    assert ledger["thermal"]["samples"] == {"serious": 2, "nominal": 3}
    assert ledger["cells"]["ok_s0"]["thermal"]["hold_seconds"] >= 0.7


def test_unavailable_falls_back_to_the_fixed_cooldown(tmp_path, monkeypatch, capsys):
    """When the thermal state cannot be read, the cell runs, the log says so, and no hold is recorded."""
    # A 0.2 s stand-in for the 210 s minimum, which a first cell with no history now waits.
    monkeypatch.setattr(orchestrate, "CONSERVATIVE_COOLDOWN_SECONDS", 0.2)
    code, ledger, _status = _run(
        tmp_path,
        monkeypatch,
        _sequence("unavailable"),
        "cooldown_seconds: 0, thermal_sample_seconds: 0.1",
        group="chatty",
    )
    assert code == 0
    cell = ledger["cells"]["chatty_s0"]["thermal"]
    assert cell["holds"] == 0 and cell["max_state"] is None and cell["samples"]["unavailable"] >= 1
    assert "the fixed cooldown is the only protection" in capsys.readouterr().out


def test_unavailable_extends_a_short_cooldown_to_the_conservative_one(tmp_path, monkeypatch, capsys):
    """Owner's policy: with no thermal reading, a short manifest cooldown is stretched to the conservative minimum."""
    # A 1 s stand-in for the 210 s minimum keeps the test fast.
    monkeypatch.setattr(orchestrate, "CONSERVATIVE_COOLDOWN_SECONDS", 1.0)
    budget = "cooldown_seconds: 0.1, thermal_recheck_seconds: 0.05, thermal_sample_seconds: null"
    code, ledger, _status = _run(tmp_path, monkeypatch, _sequence("unavailable"), budget, seeds="0, 1")
    assert code == 0
    # With no history the first cell also waits the whole minimum; the second waits it after the first cell's end.
    first, second = ledger["cells"]["ok_s0"]["thermal"], ledger["cells"]["ok_s1"]["thermal"]
    assert 0.85 <= first["cooldown_seconds"] < 3 and first["holds"] == 0
    assert 0.85 <= second["cooldown_seconds"] < 3 and second["holds"] == 0
    assert "cooldown extended by" in capsys.readouterr().out


def test_no_history_and_no_reading_waits_the_conservative_cooldown_before_the_first_cell(tmp_path, monkeypatch):
    """Owner's rule (2026-12-28): with no ledger history and no thermal reading, the first cell does not start at once."""
    # A 1 s stand-in for the 210 s minimum.
    monkeypatch.setattr(orchestrate, "CONSERVATIVE_COOLDOWN_SECONDS", 1.0)
    budget = "cooldown_seconds: 0, thermal_recheck_seconds: 0.05, thermal_sample_seconds: null"
    code, ledger, _status = _run(tmp_path, monkeypatch, _sequence("unavailable"), budget)
    assert code == 0
    # The only cell waited the whole minimum, recorded as cooldown.
    assert 0.85 <= ledger["cells"]["ok_s0"]["thermal"]["cooldown_seconds"] < 3


def test_a_readable_nominal_state_keeps_the_short_cooldown(tmp_path, monkeypatch):
    """With a nominal reading the manifest's short cooldown stands; the conservative minimum is not applied."""
    # The same 1 s stand-in: if it were applied wrongly, the second cell would wait about a second.
    monkeypatch.setattr(orchestrate, "CONSERVATIVE_COOLDOWN_SECONDS", 1.0)
    budget = "cooldown_seconds: 0.1, thermal_recheck_seconds: 0.05, thermal_sample_seconds: null"
    code, ledger, _status = _run(tmp_path, monkeypatch, _sequence("nominal"), budget, seeds="0, 1")
    assert code == 0
    # Only the short cooldown was waited.
    assert ledger["cells"]["ok_s1"]["thermal"]["cooldown_seconds"] < 0.5


def test_crossing_the_escalation_line_alerts_once_and_the_queue_continues(tmp_path, monkeypatch, capsys):
    """budget.escalate_hours is an alert, not a limit: both cells run, and the alert is recorded once."""
    # A line far below one tiny cell's cost, and a max_hours far above it.
    budget = "cooldown_seconds: 0, thermal_sample_seconds: null, max_hours: 10, enforce_max_hours: true, escalate_hours: 0.000000001"
    code, ledger, status = _run(tmp_path, monkeypatch, _sequence("nominal"), budget, seeds="0, 1")
    # Nothing was refused: both cells completed.
    assert code == 0 and all(c["classification"] == "completed" for c in ledger["cells"].values())
    # One escalation, recorded with its time and in the alert history.
    assert ledger["thermal"]["escalated"]
    assert sum("escalation:" in a for a in ledger["thermal"]["alerts"]) == 1
    # Said on the console when it happened (the final report repeats the banner).
    assert f"{ledger['thermal']['escalated']} escalation:" in capsys.readouterr().out


@pytest.mark.skipif(shutil.which("caffeinate") is None, reason="caffeinate exists only on macOS")
def test_the_queue_holds_a_sleep_assertion_and_releases_it(tmp_path, monkeypatch, capsys):
    """With prevent_sleep (the default) caffeinate runs during the queue, is reported, and is gone afterwards."""
    code, ledger, status = _run(tmp_path, monkeypatch, _sequence("nominal"), "cooldown_seconds: 0")
    assert code == 0
    out = capsys.readouterr().out
    # Started once and named by pid.
    assert "sleep prevention on: caffeinate pid" in out
    pid = int(out.split("caffeinate pid ")[1].split()[0])
    # Terminated with the queue (give the signal a moment to land).
    time.sleep(0.5)
    assert not psutil.pid_exists(pid) or psutil.Process(pid).status() == psutil.STATUS_ZOMBIE
    # The report keeps sleep time and restarts apart from cooldowns and holds.
    assert "Sleep or forward clock jumps 0 s (0 event(s))" in status and "0 restart(s)" in status


def test_prevent_sleep_false_starts_no_caffeinate_and_a_dead_one_is_restarted(tmp_path, monkeypatch, capsys):
    """Switched off, nothing starts; switched on, a caffeinate that died is restarted and counted."""
    # Off: no caffeinate line at all.
    code, _ledger, _status = _run(
        tmp_path, monkeypatch, _sequence("nominal"), "cooldown_seconds: 0, prevent_sleep: false"
    )
    assert code == 0 and "sleep prevention on" not in capsys.readouterr().out
    # On, with a stand-in for caffeinate that exits at once: keep_awake notices and restarts it.
    path = _write(tmp_path, TEMPLATE.format(seeds="0", group="ok", budget="cooldown_seconds: 0"))
    orch = orchestrate.Orchestrator(mf.load_manifest(path), tmp_path / "r2", "true", 1, None)
    monkeypatch.setattr(orchestrate.shutil, "which", lambda name: "/usr/bin/true")
    real_popen = orchestrate.subprocess.Popen
    # Every start runs `true` instead, which exits immediately like a dead assertion.
    monkeypatch.setattr(orchestrate.subprocess, "Popen", lambda cmd, **kw: real_popen(["true"], **kw))
    orch.keep_awake()
    orch.caffeinate.wait()
    # Past the 10 s restart limit.
    orch.next_awake_check = 0.0
    orch.keep_awake()
    assert orch.totals["caffeinate_restarts"] == 1 and "restarted" in orch.totals["alerts"][-1]


def test_the_assertion_and_the_power_source_are_verified_with_pmset(tmp_path, monkeypatch):
    """verify_awake() reads pmset: our caffeinate's pid listed and mains power pass; otherwise an alert is raised."""
    path = _write(tmp_path, TEMPLATE.format(seeds="0", group="ok", budget="cooldown_seconds: 0"))
    orch = orchestrate.Orchestrator(mf.load_manifest(path), tmp_path / "r4", "true", 1, None)
    orch.results.mkdir(parents=True)
    # A stand-in caffeinate with a known pid.
    orch.caffeinate = types.SimpleNamespace(pid=4242, poll=lambda: None)
    outputs = {"assertions": "pid 4242(caffeinate): PreventUserIdleSystemSleep", "batt": "Now drawing from 'AC Power'"}

    def fake(cmd, **kw):
        """Each pmset query returns the prepared text for its last argument."""
        return types.SimpleNamespace(stdout=outputs[cmd[-1]])

    monkeypatch.setattr(orchestrate.subprocess, "run", fake)
    orch.verify_awake()
    assert orch.totals["awake_checked"]["assertion_held"] and orch.totals["awake_checked"]["ac_power"]
    assert not orch.totals["alerts"]
    # On battery and without our assertion: both flags false and one alert.
    outputs.update(assertions="pid 1(powerd): PreventUserIdleSystemSleep", batt="Now drawing from 'Battery Power'")
    orch.verify_awake()
    checked = orch.totals["awake_checked"]
    assert (
        not checked["assertion_held"]
        and not checked["ac_power"]
        and "sleep prevention check" in orch.totals["alerts"][-1]
    )


def test_a_sleep_between_loop_passes_is_counted_as_sleep(tmp_path, monkeypatch):
    """A jump of the wall clock against the monotonic clock over 2 s is downtime by sleep."""
    path = _write(tmp_path, TEMPLATE.format(seeds="0", group="ok", budget="cooldown_seconds: 0"))
    orch = orchestrate.Orchestrator(mf.load_manifest(path), tmp_path / "r3", "true", 1, None)
    # Pretend 30 s of wall-clock time passed while the monotonic clock stood still.
    orch.clock_offset -= 30.0
    orch.note_sleep()
    assert orch.totals["sleeps"] == 1 and orch.totals["sleep_seconds"] == pytest.approx(30.0, abs=0.5)
    # A small jitter is not counted.
    orch.note_sleep()
    assert orch.totals["sleeps"] == 1


def test_samples_during_a_cell_are_counted_and_critical_never_kills_it(tmp_path, monkeypatch, capsys):
    """Sampling every 0.2 s of a 3 s cell records the states, flags critical, and leaves the run alone."""
    reader = _sequence("nominal", "fair", "serious", "critical", "nominal")
    code, ledger, status = _run(
        tmp_path, monkeypatch, reader, "cooldown_seconds: 0, thermal_sample_seconds: 0.2", "chatty"
    )
    entry = ledger["cells"]["chatty_s0"]
    # Completed, not killed.
    assert code == 0 and entry["classification"] == "completed"
    # The cell saw all four states, in its own counts and in the run totals; max is critical.
    for state in ("fair", "serious", "critical"):
        assert entry["thermal"]["samples"][state] >= 1
    assert entry["thermal"]["max_state"] == "critical" and ledger["thermal"]["max_state"] == "critical"
    # The banner for the lead is in the ledger, the status file and the log.
    assert "critical while chatty_s0 runs" in ledger["thermal"]["alert"]
    assert "**Thermal alert**" in status
    assert "the run was left alone" in capsys.readouterr().out


def test_a_hold_past_the_limit_pauses_the_queue_with_a_banner(tmp_path, monkeypatch):
    """Serious for longer than the limit: nothing starts, the exit code is 4, the status file says why."""
    budget = "cooldown_seconds: 0, thermal_recheck_seconds: 0.1, thermal_hold_limit_seconds: 0.5"
    code, ledger, status = _run(tmp_path, monkeypatch, _sequence("serious"), budget, seeds="0, 1")
    assert code == orchestrate.EXIT_THERMAL == 4
    # No cell was started; the pause reason and the hold time are recorded.
    assert ledger["cells"] == {}
    assert "thermal hold lasted" in ledger["thermal"]["paused"] and ledger["thermal"]["hold_seconds"] >= 0.5
    assert "**QUEUE PAUSED FOR HEAT**" in status
    # A rerun on a cooled machine resumes the queue and clears the pause.
    monkeypatch.setattr(orchestrate, "read_state", _sequence("nominal"))
    fake = tmp_path / "fake.py"
    argv = [str(tmp_path / "m.yaml"), "--results", str(tmp_path / "results"), "--runner", f"{sys.executable} {fake}"]
    assert orchestrate.main(argv) == 0
    assert json.loads((tmp_path / "results" / "heat.ledger.json").read_text())["thermal"]["paused"] is None


def test_the_gate_can_be_switched_off_and_never_reads_the_state(tmp_path, monkeypatch):
    """thermal_gate false keeps the cooldown but never calls the reader."""

    def forbidden() -> str:
        """A reader that fails the test when called."""
        pytest.fail("the reader was called with thermal_gate false")

    code, ledger, _status = _run(tmp_path, monkeypatch, forbidden, "cooldown_seconds: 0, thermal_gate: false")
    assert code == 0 and ledger["thermal"]["samples"] == {}


def test_an_old_ledger_without_thermal_keys_still_loads(tmp_path, monkeypatch):
    """A ledger written before this feature (no thermal fields) is read, extended and reported without error."""
    results = tmp_path / "results"
    results.mkdir()
    old = {"cells": {"ok_s0": {"attempts": 1, "history": [{"seconds": 1.0}], "classification": "completed"}}}
    (results / "heat.ledger.json").write_text(json.dumps(old))
    path = _write(tmp_path, TEMPLATE.format(seeds="0", group="ok", budget="cooldown_seconds: 0"))
    assert orchestrate.main([str(path), "--status", "--results", str(results)]) == 0
    assert "Thermal: cooldown 0 s" in (results / "heat.status.md").read_text()


@pytest.mark.parametrize("name", ["exp6f_stage1.yaml", "exp6f_stage2.yaml"])
def test_frozen_manifests_load_with_defaults_and_keep_their_bytes(name):
    """The frozen 6F manifests take the new defaults without being edited: their file hash is the file's own."""
    path = ROOT / "experiments" / "manifests" / name
    loaded = mf.load_manifest(path)
    # A missing key takes the default, and the recorded fingerprint is the sha256 of the unchanged file text.
    assert loaded.budget["cooldown_seconds"] == 210 and loaded.budget["thermal_gate"] is True
    assert loaded.sha256 == hashlib.sha256(path.read_bytes()).hexdigest()
    assert "cooldown" not in path.read_text()


@pytest.mark.parametrize(
    "budget",
    [
        "cooldown_seconds: -1",
        "cooldown_seconds: yes",
        "thermal_gate: 1",
        "thermal_recheck_seconds: 0",
        "thermal_sample_seconds: -5",
        "thermal_hold_limit_seconds: null",
    ],
)
def test_bad_thermal_settings_are_rejected(tmp_path, budget):
    """Negative, boolean-as-number, zero-interval and null-limit settings stop the load."""
    path = _write(tmp_path, TEMPLATE.format(seeds="0", group="ok", budget=budget))
    with pytest.raises(mf.ManifestError):
        mf.load_manifest(path)


def test_a_reader_that_raises_is_unavailable_not_fatal(monkeypatch):
    """A pyobjc that fails inside the call, a pmset that raises, or a reader that raises all end as "unavailable"."""

    # A fake Foundation whose processInfo call raises, as a broken pyobjc would (built from a dict so the Apple
    # camel-case name needs no function definition).
    def fails():
        """The call that fails."""
        raise AttributeError("no thermalState")

    broken = types.SimpleNamespace(NSProcessInfo=types.SimpleNamespace(**{"processInfo": fails}))
    monkeypatch.setitem(sys.modules, "Foundation", broken)
    assert thermal.read_pyobjc() == "unavailable"
    # pmset's parser raising is caught too.
    monkeypatch.setattr(thermal, "parse_pmset", lambda _text: 1 / 0)
    assert thermal.read_pmset() == "unavailable"
    # The top-level reader never raises, even when a sub-reader does.
    monkeypatch.setattr(thermal, "read_pyobjc", lambda: 1 / 0)
    assert thermal.read_state() == "unavailable"


def test_a_restart_pays_the_rest_of_the_cooldown_and_a_stale_alert_is_cleared(tmp_path, monkeypatch, capsys):
    """A ledger whose last cell ended just now makes the first launch wait; an old alert is not shown again."""
    results = tmp_path / "results"
    results.mkdir()
    # The previous invocation's cell ended one second ago, with a critical alert on record and a 2 s cooldown.
    old = {
        "cells": {},
        "thermal": {
            "cooldown_seconds": 0.0,
            "hold_seconds": 0.0,
            "holds": 0,
            "samples": {},
            "max_state": "critical",
            "alert": "old critical",
            "last_end_epoch": time.time() - 1,
        },
    }
    (results / "heat.ledger.json").write_text(json.dumps(old))
    code, ledger, status = _run_in(tmp_path, monkeypatch, "cooldown_seconds: 2, thermal_gate: false")
    assert code == 0
    # About one second remained, and the first cell's record says it waited.
    waited = ledger["cells"]["ok_s0"]["thermal"]["cooldown_seconds"]
    assert 0.5 <= waited <= 1.6 and "cooldown after the last cell remain" in capsys.readouterr().out
    # The stale banner is gone from the report; the old ledger had no alert history, so none is carried over.
    assert ledger["thermal"]["alert"] is None and "Thermal alert" not in status
    assert ledger["thermal"]["alerts"] == []


# A ledger left by an orchestrator that died while "gone_s0" ran; the saved end belongs to an older cell.
def _crashed(tmp_path: Path, **entry) -> Path:
    """Write that ledger (extra fields go into the dead cell's entry) and return the results folder."""
    results = tmp_path / "results"
    results.mkdir()
    cell = {"attempts": 1, "history": [], "start": "2026-01-01T00:00:00", "end": None, **entry}
    totals = {"cooldown_seconds": 0.0, "hold_seconds": 0.0, "holds": 0, "samples": {}, "max_state": None}
    # The older end is long paid, so without the crash evidence nothing would be owed.
    ledger = {"cells": {"gone_s0": cell}, "thermal": {**totals, "last_end_epoch": time.time() - 1000}}
    (results / "heat.ledger.json").write_text(json.dumps(ledger))
    return results


@pytest.mark.parametrize("has_log", [True, False])
@pytest.mark.parametrize(("state", "cooldown"), [("unavailable", 0.1), ("nominal", 1.5)])
def test_a_restart_after_a_crash_cools_from_the_dead_cells_last_sign(tmp_path, monkeypatch, state, cooldown, has_log):
    """The log's last write (or now, without a log) is the end: 1.5 s is owed with or without a thermal reading."""
    # A 1.5 s stand-in for the 210 s minimum.
    monkeypatch.setattr(orchestrate, "CONSERVATIVE_COOLDOWN_SECONDS", 1.5)
    results = _crashed(tmp_path)
    if has_log:
        # Written just now, as by a cell that was running a moment ago.
        (results / "gone_s0.log").write_text("iteration 1")
    budget = f"cooldown_seconds: {cooldown}, thermal_recheck_seconds: 0.05"
    code, ledger, _status = _run_in(tmp_path, monkeypatch, budget, state)
    assert code == 0
    # Most of 1.5 s was still owed, and never more than the whole.
    assert 1.0 <= ledger["cells"]["ok_s0"]["thermal"]["cooldown_seconds"] <= 1.6


def test_a_dead_cells_old_log_owes_nothing_even_after_it_was_marked_ended(tmp_path, monkeypatch):
    """A later restart still reads the log: written long ago, it owes nothing and the older end is not replaced."""
    results = _crashed(tmp_path, end="2026-01-01T00:00:00", classification="interrupted")
    log = results / "gone_s0.log"
    log.write_text("iteration 1")
    os.utime(log, (time.time() - 500,) * 2)
    code, ledger, _status = _run_in(tmp_path, monkeypatch, "cooldown_seconds: 2, thermal_gate: false")
    assert code == 0 and ledger["cells"]["ok_s0"]["thermal"]["cooldown_seconds"] == 0


def test_a_live_orphan_holds_the_other_cells_until_it_ends_and_cools(tmp_path, monkeypatch):
    """Nothing starts beside a runner that outlived its orchestrator; the cooldown is owed from its end."""
    command = [sys.executable, "-c", "import time; time.sleep(1.5)"]
    orphan = subprocess.Popen(command)
    _crashed(tmp_path, pid=orphan.pid, command=command)
    started = time.monotonic()
    code, ledger, _status = _run_in(tmp_path, monkeypatch, "cooldown_seconds: 1, thermal_gate: false")
    orphan.wait()
    # About 1.5 s of orphan and then 1 s of cooldown passed before the next cell could start and finish.
    assert code == 0 and ledger["cells"]["ok_s0"]["classification"] == "completed"
    assert time.monotonic() - started >= 2.4
