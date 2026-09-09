"""Tests for experiments/pick_discount.py: the horizon table and the choice of discount."""

# The experiments folder is not a package; import the script by path.
import sys

# Paths and fake run folders.
from pathlib import Path

# Tables.
import pandas as pd

# The script under test.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
import pick_discount  # noqa: E402


def _run(results: Path, name: str, rows: list[tuple[str, float]]) -> None:
    """A fake horizon run folder with a results table of (variant, tournament win rate) rows."""
    # The folder.
    folder = results / name
    folder.mkdir(parents=True)
    # The table with the two columns the picker reads.
    pd.DataFrame({"variant": [v for v, _ in rows], "tournament_win_rate": [w for _, w in rows]}).to_csv(
        folder / "results.csv", index=False
    )


def test_horizon_table_reads_cold_learners_and_skips_lambda_runs(tmp_path):
    """Each horizon folder gives one row with the cold mean; lambda crossings and tableless folders are skipped."""
    # Two seeds of 0.99, one of 0.995 (with an imitation row that must not count), a lambda run and an empty folder.
    _run(tmp_path, "horizon_g0.99_s0_20260910_000000", [("reinforce_cold", 0.1), ("ppo_cold", 0.3)])
    _run(tmp_path, "horizon_g0.99_s1_20260910_000001", [("reinforce_cold", 0.2), ("ppo_cold", 0.2)])
    _run(tmp_path, "horizon_g0.995_s0_20260910_000002", [("imitation", 0.9), ("reinforce", 0.3), ("ppo", 0.1)])
    _run(tmp_path, "horizon_g0.995_lam0.98_s0_20260910_000003", [("ppo_cold", 1.0)])
    (tmp_path / "horizon_g0.98_20260910_000004").mkdir()
    # The table.
    table = pick_discount.horizon_table(tmp_path)
    # Three rows: the lambda run and the empty folder are not among them.
    assert len(table) == 3 and set(table["discount"]) == {0.99, 0.995}
    # The 0.995 row's win rate is the cold mean, without imitation.
    assert abs(float(table[table["discount"] == 0.995]["win_rate"].iloc[0]) - 0.2) < 1e-9
    # Seeds were parsed.
    assert sorted(table[table["discount"] == 0.99]["seed"]) == [0, 1]


def test_pick_prefers_the_best_mean_then_the_shorter_horizon_then_the_fallback():
    """The highest mean over seeds wins; a tie goes to the smaller discount; an empty table gives the fallback."""
    # 0.99 averages 0.2 over two seeds, 0.995 scores 0.2 once: a tie, so the smaller discount wins.
    table = pd.DataFrame(
        {"folder": ["a", "b", "c"], "discount": [0.99, 0.99, 0.995], "seed": [0, 1, 0], "win_rate": [0.1, 0.3, 0.2]}
    )
    assert pick_discount.pick(table, 0.98) == 0.99
    # A clear winner.
    table.loc[2, "win_rate"] = 0.5
    assert pick_discount.pick(table, 0.98) == 0.995
    # Nothing ran.
    assert pick_discount.pick(table.iloc[0:0], 0.98) == 0.98
