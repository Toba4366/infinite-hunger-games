"""Tests for experiments/tournament_from_champions.py: the criterion judge and the rebuilt results files."""

# Files.
import json

# Import the script by path.
import sys

# The champion's architecture.
from dataclasses import asdict

# Paths.
from pathlib import Path

# Arrays.
import numpy as np

# Reading the empty cells of the rebuilt table.
import pandas as pd

# Where the scripts live.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))

# The scripts.
import analyze_comparison as analysis
import tournament_from_champions as rebuild

# A brain and settings.
from hunger_games.brain.neural import NeuralBrain
from hunger_games.config import NeuralConfig, SimulationConfig

# The live comparison, whose results table the rebuilt one must match column for column.
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant


def _rows(stages: list[int], wins: list[float]) -> list[dict]:
    """Learning rows with the fields the judge reads."""
    return [
        {
            "iteration": i,
            "stage": s,
            "val_win_rate": w,
            "cumulative_seconds": 10.0 * (i + 1),
            "mean_score": 0.0,
            "val_score": 0.0,
        }
        for i, (s, w) in enumerate(zip(stages, wins, strict=True))
    ]


def test_criterion_needs_a_full_window_at_the_final_stage():
    """Wins earned on the promotion window do not count; the window must sit entirely on the last stage."""
    # Promoted at the third row: the two wins before it were played at stage 0.
    rows = _rows([0, 0, 1, 1, 1, 1], [1.0, 1.0, 0.0, 0.5, 1.0, 0.5])
    assert rebuild.criterion(rows, 0.5, 2, last_stage=1) == (5, 50.0)
    # Never at the final stage: never met.
    assert rebuild.criterion(rows, 0.5, 2, last_stage=2) == (None, None)
    # No criterion: nothing to meet.
    assert rebuild.criterion(rows, None, 2, last_stage=1) == (None, None)


def test_final_stage_follows_every_lesson_curriculum_kind():
    """Each lessons_* name resolves to the last index of the curriculum the comparison builds under that name."""
    # The curriculum builder, to compute the expected last index the same way.
    from hunger_games.training.common import Curriculum, CurriculumConfig

    # Without a curriculum there is no final stage; the opponent ladder ends at 4.
    assert rebuild.final_stage(False) is None and rebuild.final_stage("opponents") == 4
    # Each lesson kind, against the curriculum built with the same flags.
    kinds = {
        "lessons": {},
        "lessons_masked": {"masked": True},
        "lessons_combat": {"combat": True},
        "lessons_full": {"masked": True, "combat": True},
        "lessons_fine": {"masked": True, "combat": True, "fine": True},
    }
    for name, flags in kinds.items():
        assert rebuild.final_stage(name) == len(Curriculum(CurriculumConfig.lessons(**flags)).stages) - 1
    # The fine curriculum has more lessons than the full one (hydrate, feed and recover replace survive).
    assert rebuild.final_stage("lessons_fine") > rebuild.final_stage("lessons_full")


def test_rebuild_writes_the_comparison_shape_the_analysis_reads(tmp_path: Path):
    """A run folder with one final champion and one first-budget champion gets results.csv and summary.json."""
    # The run's config: a tiny game, two tournament games.
    base = SimulationConfig(seed=0, width=40, height=40, num_players=6, max_days=1, neural=NeuralConfig((8,)))
    setup = {
        "base_config": base.to_dict(),
        "comparison": {
            "seed": 0,
            "tournament_games": 2,
            "tournament_learners": 2,
            "until_win_rate": 0.5,
            "win_window": 2,
        },
        "variants": [
            {"name": "done", "method": "reinforce", "curriculum": False},
            {"name": "cut", "method": "ppo", "curriculum": False},
        ],
    }
    (tmp_path / "config.json").write_text(json.dumps(setup))
    # Two champions: one under runs (with a first-budget snapshot), one only under runs_first_budget.
    genome = NeuralBrain(config=base.neural, rng=np.random.default_rng(0)).genome().tolist()
    champion = json.dumps({"brain_name": "neural", "neural": asdict(base.neural), "genome": genome})
    for folder, rows in (("runs/done_1", 4), ("runs_first_budget/done_0", 2), ("runs_first_budget/cut_0", 2)):
        (tmp_path / folder).mkdir(parents=True)
        (tmp_path / folder / "champion.json").write_text(champion)
        (tmp_path / folder / "learning.json").write_text(json.dumps(_rows([0] * rows, [0.0] * rows)))
    # The comparison's verdict (since 0.12.1) for the final champion only; `cut` stands for an older run without one.
    (tmp_path / "runs/done_1/verdict.json").write_text(json.dumps({"failed_lessons": ["hunt"], "stalled": 3}))
    # Rebuild.
    results = rebuild.rebuild(tmp_path, workers=1)
    table, tournament, learning = analysis.load_run(tmp_path)
    # Both variants, with the extension count; the provenance lives in summary.json, not in the table.
    by_name = {row["variant"]: row for row in table.to_dict(orient="records")}
    assert by_name["done"]["extended_iterations"] == 2 and by_name["cut"]["extended_iterations"] == 0
    # The verdict's lessons and stall reach the row; a folder without a verdict keeps the builder's empty defaults,
    # which the CSV holds as empty cells and pandas reads back as NaN (the same as a live run's file).
    assert by_name["done"]["failed_lessons"] == "hunt" and by_name["done"]["stopped_on_final_lesson"] == 3
    assert pd.isna(by_name["cut"]["failed_lessons"]) and pd.isna(by_name["cut"]["stopped_on_final_lesson"])
    summary = json.loads((tmp_path / "summary.json").read_text())
    assert summary["champion_from"] == {"done": "runs", "cut": "runs_first_budget"}
    # Exactly the columns a live comparison writes, in the same order, so a rebuilt folder matches a fresh one.
    fresh = MethodComparison(base, ComparisonConfig(), [Variant("done", "reinforce")]).table()
    assert list(table.columns) == list(fresh.columns)
    # Tournament numbers for both, two games each.
    assert tournament["done"]["games"] == 2 and 0.0 <= tournament["cut"]["win_rate"] <= 1.0
    assert results.exists() and (tmp_path / "REBUILT.md").exists() and len(learning["done"]) == 4
