"""Tests for experiments/benchmark_tick.py: a tiny A/A run, the paired statistic and the cooldown."""

# Reading the report.
import json

# The experiments folder is not a package; import the script by path.
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
import benchmark_tick as bench

# The thermal reader the cooldown uses, replaced in one test.
from hunger_games.research import thermal


def test_tiny_a_a_run_writes_a_complete_report(tmp_path):
    """Two rounds on a 30 by 30 arena with no cooldown: paired samples on the same seeds, no verdict yet."""
    out = tmp_path / "report.json"
    options = "--rounds 2 --games 1 --size 30 --players 4 --max-days 1 --cooldown 0"
    assert bench.main([*options.split(), "--out", str(out)]) == 0
    report = json.loads(out.read_text())
    # The same tree twice, so the same games: equal seeds and tick counts.
    assert report["a_a"] and report["tick_mismatches"] == 0
    assert [[s["seed"] for s in row] for row in report["samples"]["a"]] == [[100], [101]]
    assert report["ratio"] > 0 and report["upper95"] > 0 and report["passed"] is None
    assert len(report["thermal_state_at_round_start"]) == 2
    assert report["trees"]["b"]["environment"].startswith("hg-env-1.0+")


def test_paired_ratio_finds_a_known_slowdown():
    """Tree B exactly 3 percent slower on every seed gives 1.03 for the ratio and the bound, which fails the gate."""
    rows_a = [[{"run_s": 1.0 + r, "ticks": 10}] * 2 for r in range(20)]
    rows_b = [[{"run_s": (1.0 + r) * 1.03, "ticks": 10}] * 2 for r in range(20)]
    result = bench.paired_ratio(rows_a, rows_b)
    assert abs(result["ratio"] - 1.03) < 1e-9 and abs(result["upper95"] - 1.03) < 1e-9
    assert result["upper95"] >= bench.GATE


def test_tick_mismatches_fail_and_dirty_trees_get_no_verdict(tmp_path, monkeypatch):
    """Twenty faked rounds: equal ticks on a dirty tree give no verdict unless allowed; unequal ticks always fail."""
    # No real processes, git or thermal reads.
    ticks = {"a": 10, "b": 10}
    monkeypatch.setattr(
        bench,
        "run_tree",
        lambda tree, seeds, *_: {"samples": [{"run_s": 1.0, "ticks": ticks[Path(tree).name]}], "environment": None},
    )
    monkeypatch.setattr(bench, "git_commit", lambda tree: "abc")
    monkeypatch.setattr(bench, "git_dirty", lambda tree: True)
    monkeypatch.setattr(bench, "cool_down", lambda seconds: {})
    out = tmp_path / "report.json"
    options = ["--tree-a", str(tmp_path / "a"), "--tree-b", str(tmp_path / "b"), "--games", "1", "--out", str(out)]

    def run(*extra):
        bench.main([*options, *extra])
        return json.loads(out.read_text())

    assert run()["passed"] is None
    allowed = run("--allow-dirty")
    assert allowed["passed"] is True and "--allow-dirty" in allowed["verdict"] and allowed["trees"]["a"]["dirty"]
    ticks["b"] = 11
    failed = run("--allow-dirty")
    assert failed["passed"] is False and failed["tick_mismatches"] == 20


def test_cooldown_waits_then_polls_until_below_serious(monkeypatch):
    """The fixed wait happens first, then the loop sleeps while the state is serious and stops when it clears."""
    states = iter(["serious", "serious", "nominal"])
    monkeypatch.setattr(thermal, "read_state", lambda: next(states))
    sleeps = []
    result = bench.cool_down(210.0, sleep=sleeps.append)
    assert sleeps[0] == 210.0 and len(sleeps) == 3
    assert result["state_after"] == "nominal" and result["extra_thermal_wait_seconds"] == 20.0


def test_a_short_cooldown_is_topped_up_to_210_s_when_the_state_cannot_be_read(monkeypatch):
    """Owner's policy: a 30 s cooldown with no thermal reading waits the other 180 s; with a reading it does not."""
    # No reading: 30 s, then the 180 s top-up.
    monkeypatch.setattr(thermal, "read_state", lambda: thermal.UNAVAILABLE)
    sleeps = []
    result = bench.cool_down(30.0, sleep=sleeps.append)
    assert sleeps == [30.0, 180.0] and result["extra_thermal_wait_seconds"] == 180.0
    # A nominal reading: only the 30 s.
    monkeypatch.setattr(thermal, "read_state", lambda: "nominal")
    sleeps = []
    bench.cool_down(30.0, sleep=sleeps.append)
    assert sleeps == [30.0]
