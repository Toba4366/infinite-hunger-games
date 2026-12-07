"""Tests for the golden baseline (experiments/capture_golden.py): seeded games must replay bit for bit.

The ordinary run replays about two dozen games across the matrix and one PPO epoch on one and on two workers,
in about a minute. With HG_GOLDEN_FULL=1 the whole matrix and every PPO record are replayed, which is the release
gate: `HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q`.
"""

# The baseline file.
import json

# The on-demand switch.
import os

# The experiments folder is not a package; import the script by path.
import sys
from pathlib import Path

# Skipping the full gate unless asked.
import pytest

# The script under test.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
import capture_golden as golden  # noqa: E402 - after the path insert

# The baseline captured from the untouched code.
BASELINE = Path(__file__).resolve().parent / "golden" / "baseline.json"


def _baseline() -> dict:
    """The baseline as a dictionary."""
    # Read it fresh in every test, so one test cannot hand another a mutated copy.
    return json.loads(BASELINE.read_text())


def _assert_same(baseline: dict, fresh: dict) -> None:
    """Every field equal, or a failure that names each differing field with its game's configuration and seed."""
    # The script's own comparison, on the JSON round trip of the fresh capture (tuples read back as lists).
    findings = golden.compare(baseline, golden.round_trip(fresh))
    # One line per field: "games[config|learner|seed].field: expected ..., got ...".
    assert not findings, f"{len(findings)} golden fields differ:\n" + "\n".join(findings)


def test_baseline_file_is_small_and_describes_its_matrix():
    """The file stays under 2 MB and its header lists the matrix the games were captured from."""
    # Size.
    assert BASELINE.stat().st_size < 2 * 1024 * 1024
    # Header and sections.
    data = _baseline()
    assert set(data) == {"header", "games", "ppo"}
    # Every matrix row has its game, and the header's matrix is the script's.
    assert [tuple(row) for row in data["header"]["matrix"]] == golden.matrix_rows()
    assert set(data["games"]) == {golden.row_key(*row) for row in golden.matrix_rows()}
    # The policies the learners played with are the ones the script builds now.
    assert data["header"]["xavier_genome"] == golden.digest(golden.xavier_policy())
    for name in golden.CHAMPIONS:
        assert data["header"]["champions"][name]["genome"] == golden.digest(golden.load_champion(name)[0])
    # The three PPO records.
    assert set(data["ppo"]) == {"workers_1", "workers_4", "two_epochs"}


def test_golden_subset_replays_bit_for_bit():
    """About two dozen games across the matrix, and one PPO epoch on one and on two workers, equal the baseline."""
    # The stored baseline.
    baseline = _baseline()
    # The subset's games.
    rows = golden.smoke_rows()
    assert 20 <= len(rows) <= 30
    fresh = {"games": golden.capture_games(rows), "ppo": {"workers_1": golden.capture_ppo(1)}}
    # Only the subset's rows are compared (compare skips rows one side lacks).
    _assert_same(baseline, fresh)
    # Two workers must play the same games as one: compared against the one-worker record, worker count aside.
    two = golden.round_trip(golden.capture_ppo(2))
    two["workers"] = 1
    _assert_same(
        {"games": {}, "ppo": {"workers_1": baseline["ppo"]["workers_1"]}}, {"games": {}, "ppo": {"workers_1": two}}
    )


@pytest.mark.skipif(os.environ.get("HG_GOLDEN_FULL") != "1", reason="the full matrix runs with HG_GOLDEN_FULL=1")
def test_golden_full_matrix_replays_bit_for_bit():
    """Every game of the matrix and every PPO record (1 worker, 4 workers, two epochs) equal the baseline."""
    # The stored baseline.
    baseline = _baseline()
    # Everything the capture script writes, without the header.
    fresh = {"games": golden.capture_games(golden.matrix_rows()), "ppo": golden.ppo_captures(full=True)}
    _assert_same(baseline, fresh)
    # Four workers must equal one, game for game.
    four = dict(fresh["ppo"]["workers_4"])
    four["workers"] = 1
    _assert_same(
        {"games": {}, "ppo": {"workers_1": baseline["ppo"]["workers_1"]}}, {"games": {}, "ppo": {"workers_1": four}}
    )


def test_compare_names_the_field_the_game_and_both_values():
    """A differing field is reported with the row key (config, learner, seed), the field path and both values."""
    # Two captures that differ in one learner action and one winner.
    before = {
        "games": {"beat 1|xavier|16": {"winner": 0, "trajectory": {"actions_head": [1, 2, 3]}}},
        "ppo": {"workers_1": {"policy_genome": "aa"}},
    }
    after = {
        "games": {"beat 1|xavier|16": {"winner": 1, "trajectory": {"actions_head": [1, 9, 3]}}},
        "ppo": {"workers_1": {"policy_genome": "bb"}},
    }
    findings = golden.compare(before, after)
    assert findings == [
        "games[beat 1|xavier|16].trajectory.actions_head[1]: expected 2, got 9",
        "games[beat 1|xavier|16].winner: expected 0, got 1",
        "ppo[workers_1].policy_genome: expected 'aa', got 'bb'",
    ]
    # Equal captures report nothing.
    assert golden.compare(before, json.loads(json.dumps(before))) == []
