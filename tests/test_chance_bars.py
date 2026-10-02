"""Tests for the chance-based win bars: `win_bar`, the lessons' bars by learner count, and the comparison's criterion."""

# Reading config.json.
import json

# The repo root on the path, so the rebuild script imports.
import sys
from pathlib import Path

# Reading the rebuilt results.
import pandas as pd

# The simulation settings.
from hunger_games.config import NeuralConfig, SimulationConfig

# The experiments folder is not a package; import the rebuild script by path.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
from tournament_from_champions import rebuild  # noqa: E402 - after the path insert

# The comparison and its variant record.
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

# The REINFORCE settings.
from hunger_games.training import RLConfig

# The bar, the curriculum and its settings.
from hunger_games.training.common import Curriculum, CurriculumConfig, win_bar

# A small, fast arena.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def test_win_bar_is_the_threshold_capped_at_a_multiple_of_chance():
    """One learner: 0.5 against one or three opponents, a quarter against seven, 2 / 24 against 23; six copies: higher."""
    # One learner, twice chance, up the ladder.
    assert [round(win_bar(0.5, n), 3) for n in (1, 3, 7, 11, 23)] == [0.5, 0.5, 0.25, 0.167, 0.083]
    # Six copies win by luck more often, so their bars stay at 0.5 until the full field.
    assert [round(win_bar(0.5, n, 6), 3) for n in (1, 3, 7, 11, 23)] == [0.5, 0.5, 0.5, 0.5, 0.414]
    # No cap, a non-positive multiple, or nobody to beat: the threshold as written.
    assert win_bar(0.5, 23, 1, None) == 0.5 and win_bar(0.5, 23, 1, 0.0) == 0.5 and win_bar(0.5, 0) == 0.5
    # A stricter multiple.
    assert round(win_bar(0.5, 23, 1, 3.0), 3) == 0.125


def test_lessons_and_the_ladder_take_the_chance_bars_from_the_learner_count():
    """The beat-N lessons' bars follow the learner count; survival and hunting bars are untouched."""
    # One learner on the combat lessons.
    one = Curriculum(CurriculumConfig.lessons(combat=True))
    bars = {stage.name: round(stage.threshold, 3) for stage in one.stages}
    assert bars["beat 1"] == 0.5 and bars["beat 7"] == 0.25 and bars["beat 23"] == 0.083 and bars["generalise"] == 0.083
    assert bars["survive"] == 0.6 and bars["hunt 1 passive"] == 0.5
    # Six copies.
    six = CurriculumConfig.lessons(combat=True)
    six.learners = 6
    assert round(Curriculum(six).stages[-1].threshold, 3) == 0.414
    # The opponent ladder, and the cap switched off.
    assert round(Curriculum(CurriculumConfig()).stages[-1].threshold, 3) == 0.083
    assert Curriculum(CurriculumConfig(chance_multiple=None)).stages[-1].threshold == 0.5


def test_comparison_holds_each_variant_to_its_own_bar(tmp_path):
    """The comparison records the bar per variant (2 / 24 for one learner on the ladder) and reports it."""
    # One cheap REINFORCE variant on the ladder, one iteration, no extension.
    variants = [
        Variant(
            "reinforce",
            "reinforce",
            RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False),
            curriculum=True,
        )
    ]
    comparison = MethodComparison(
        TINY,
        ComparisonConfig(
            name="bars",
            iterations=1,
            until_win_rate=0.5,
            win_window=1,
            tournament_games=1,
            population_tournament_learners=0,
            results_dir=tmp_path,
        ),
        variants,
    )
    comparison.run()
    # One learner against 23 at the top of the ladder: 2 / 24.
    assert round(comparison.win_bars["reinforce"], 3) == 0.083 and comparison.learners["reinforce"] == 1
    # The table, the report and config.json carry it.
    assert round(comparison.table()["win_bar"].iloc[0], 3) == 0.083
    assert "8.3%" in (comparison.run_dir / "report.md").read_text()
    assert round(json.loads((comparison.run_dir / "config.json").read_text())["win_bars"]["reinforce"], 3) == 0.083
    # The rebuild script judges the rows against the same bar and writes the column.
    rebuilt = pd.read_csv(rebuild(comparison.run_dir, games=1))
    assert round(float(rebuilt["win_bar"].iloc[0]), 3) == 0.083
    assert bool(rebuilt["reached_criterion"].iloc[0]) == bool(comparison.table()["reached_criterion"].iloc[0])
    # Without the cap the bar is the stated share.
    plain = MethodComparison(
        TINY,
        ComparisonConfig(name="plain", iterations=1, chance_multiple=None, tournament_games=1, results_dir=tmp_path),
        [Variant("r", "reinforce", RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0), curriculum=True)],
    )
    plain._build(plain.variants[0])
    assert plain.win_bars["r"] == 0.5
