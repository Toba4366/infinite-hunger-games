"""Tests for the promotion ledger script (experiments/analyze_promotions.py)."""

# Fake run folders.
import json

# The experiments folder is not a package; import the script by path.
import sys
from pathlib import Path

# Reading the table back.
import pandas as pd

# The script under test.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
import analyze_promotions as promotions  # noqa: E402 - after the path insert


def _row(iteration: int, stage: int, lesson: str, opponents: int, judged: float, bar: float, batch: dict | None):
    """One learning row with the fields the ledger reads."""
    # A passed or failed batch, or none this iteration.
    row = {
        "iteration": iteration,
        "stage": stage,
        "lesson": lesson,
        "opponents": opponents,
        "judged": judged,
        "judged_bar": bar,
        "val_win_rate": judged,
    }
    # The batch, when there is one.
    if batch is not None:
        row["extra_confirmation"] = batch
    # Done.
    return row


def test_lesson_chance_comes_from_the_roster_or_the_lesson():
    """Wins use the roster, the hunting and loot lessons their measured rates, survival none."""
    # One learner against one, three and twenty-three.
    assert promotions.lesson_chance("beat 1", 1, 1) == 0.5 and promotions.lesson_chance("beat 23", 23, 1) == 1 / 24
    # Six copies.
    assert promotions.lesson_chance("beat 23", 23, 6) == 6 / 29
    # The measured rates and the survival lessons.
    assert (
        promotions.lesson_chance("hunt 1 passive", 1, 1) == 0.03 and promotions.lesson_chance("recover", 0, 1) == 0.42
    )
    assert promotions.lesson_chance("survive", 0, 1) is None


def test_ledger_counts_attempts_confirmations_lucky_passes_and_the_exit():
    """Three lessons: one earned after a failed and a passed batch, one forced by the patience, one still trained."""
    # beat 1 for iterations 0 to 9: a failed batch at 4 and a passed one at 9 (the promotion).
    rows = [_row(i, 0, "beat 1", 1, 0.5, 22 / 30, None) for i in range(4)]
    rows.append(
        _row(
            4,
            0,
            "beat 1",
            1,
            0.8,
            22 / 30,
            {"stage": "beat 1", "wins": 30, "games": 60, "needed": 40, "p": 0.5, "passed": False},
        )
    )
    rows += [_row(i, 0, "beat 1", 1, 0.8, 22 / 30, None) for i in range(5, 9)]
    rows.append(
        _row(
            9,
            0,
            "beat 1",
            1,
            0.8,
            22 / 30,
            {"stage": "beat 1", "wins": 45, "games": 60, "needed": 40, "p": 1e-4, "passed": True},
        )
    )
    # beat 3 for iterations 10 to 19: nothing passed, the patience forced it (no batch on the last row).
    rows += [_row(i, 1, "beat 3", 3, 0.2, 14 / 30, None) for i in range(10, 20)]
    # beat 7, still being trained.
    rows += [_row(i, 2, "beat 7", 7, 0.1, 9 / 30, None) for i in range(20, 23)]
    # The ledger.
    entries = promotions.ledger(rows, learners=1)
    assert [entry["lesson"] for entry in entries] == ["beat 1", "beat 3", "beat 7"]
    # beat 1: two attempts, one confirmed, earned, first candidate at 4, the lucky expectation is two chance tails.
    first = entries[0]
    assert (
        first["attempts"] == 2
        and first["confirmed"] == 1
        and first["exit"] == "merit"
        and first["first_candidate"] == 4
    )
    assert first["expected_lucky"] == round(2 * promotions.binomial_tail(60, 0.5, 40), 3) and first["chance"] == 0.5
    assert first["skill_at_exit"] == 0.8 and first["bar"] == round(22 / 30, 3)
    # beat 3: forced, with the skill at exit far below the bar.
    second = entries[1]
    assert second["exit"] == "patience" and second["attempts"] == 0 and second["skill_at_exit"] == 0.2
    # beat 7: still there.
    assert entries[2]["exit"] == "still there" and entries[2]["iterations"] == 3


def test_analyze_writes_the_ledger_and_a_chart_for_a_fake_run(tmp_path):
    """A fake run folder with one curriculum variant gets promotions.csv, promotions.md and a chart."""
    # The run folder, its settings and one variant's rows.
    run = tmp_path / "fake_run"
    (run / "runs" / "ppo_cold_20261003_000000").mkdir(parents=True)
    (run / "config.json").write_text(
        json.dumps({"variants": [{"name": "ppo_cold", "settings": {"learners_per_game": 1}}]})
    )
    rows = [_row(i, 0, "beat 1", 1, 0.8, 22 / 30, None) for i in range(5)]
    rows.append(
        _row(
            5,
            0,
            "beat 1",
            1,
            0.8,
            22 / 30,
            {"stage": "beat 1", "wins": 45, "games": 60, "needed": 40, "p": 1e-4, "passed": True},
        )
    )
    rows += [_row(i, 1, "beat 3", 3, 0.3, 14 / 30, None) for i in range(6, 9)]
    (run / "runs" / "ppo_cold_20261003_000000" / "learning.json").write_text(json.dumps(rows))
    # Analyse.
    target = promotions.analyze(run)
    # The files.
    assert (target / "promotions.md").exists() and (target / "ppo_cold.png").exists()
    table = pd.read_csv(target / "promotions.csv")
    assert list(table["lesson"]) == ["beat 1", "beat 3"] and list(table["exit"]) == ["merit", "still there"]
    # The report names the totals.
    report = (target / "promotions.md").read_text()
    assert "Windows that passed: 1; batches that passed: 1" in report and "expected" in report
