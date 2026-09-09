"""Tests for the retention panel, the trainers' promotion hooks, and the retention analysis script."""

# Learning rows on disk.
import json

# The experiments folder is not a package; import the script by path.
import sys

# Paths.
from pathlib import Path

# Arrays.
import numpy as np

# Where the script lives.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))

# The script under test.
import analyze_retention as retention_script  # noqa: E402

# A brain to make a spec from, and the settings.
from hunger_games.brain.neural import NeuralBrain  # noqa: E402
from hunger_games.config import NeuralConfig, SimulationConfig  # noqa: E402

# Lessons and the trainer.
from hunger_games.training.common import Curriculum, CurriculumConfig, LearnerSpec, Stage  # noqa: E402
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig  # noqa: E402
from hunger_games.training.retention import retention_panel  # noqa: E402

# A tiny, fast simulation.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))
# Two lessons that promote at once (a bar no score can miss), so a two-epoch run promotes twice.
STAGES = (
    Stage("first", 0, {"gamemaker_enabled": False}, metric="score", threshold=-1e9),
    Stage("second", 1, metric="score", threshold=-1e9),
    Stage("third", 2, metric="score", threshold=-1e9),
)


def test_panel_reports_every_passed_lesson_with_its_metric_and_bar():
    """One row per lesson, carrying the judged value, the metric name, the bar and the three measures."""
    # A random policy.
    spec = LearnerSpec("neural", NeuralBrain(config=TINY.neural, rng=np.random.default_rng(0)).genome(), TINY.neural)
    # Two lessons, one game each.
    rows = retention_panel(TINY, STAGES[:2], spec, learners=2, games=1, seed=5)
    assert list(rows) == ["first", "second"]
    # Each row is complete and in range.
    for row in rows.values():
        assert row["metric"] == "score" and row["threshold"] == -1e9 and row["games"] == 1
        assert 0.0 <= row["survival"] <= 1.0 and 0.0 <= row["win_rate"] <= 1.0 and row["kills"] >= 0.0
        assert row["judged"] == row["win_rate"]


def test_trainer_measures_retention_after_each_promotion():
    """With retention_games on, every promotion stores a panel of the lessons passed so far in the record's extras."""
    # A short run that promotes every epoch.
    rl = RLConfig(
        epochs=2,
        episodes_per_epoch=1,
        learners_per_game=2,
        validation_games=0,
        retention_games=1,
        record_showcase=False,
    )
    trainer = ReinforceTrainer(TINY, rl, curriculum=Curriculum(CurriculumConfig(stages=STAGES, window=1)))
    trainer.run()
    # First promotion: the first lesson passed; second promotion: the first two.
    panels = [s.extra["retention"] for s in trainer.learning_history]
    assert list(panels[0]) == ["first"] and list(panels[1]) == ["first", "second"]
    # The event log said what happened.
    assert any("retention" in line for line in trainer.events.events)
    # Off by default: no panel.
    plain = ReinforceTrainer(
        TINY,
        RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False),
        curriculum=Curriculum(CurriculumConfig(stages=STAGES, window=1)),
    )
    plain.run()
    assert "retention" not in plain.learning_history[-1].extra


def test_analysis_builds_the_matrix_and_flags_forgetting(tmp_path: Path):
    """The script turns learning rows into a promotion-by-lesson matrix and outlines cells below the bar."""
    # Two promotions: the first lesson holds, then slips below its bar.
    rows = [
        {"iteration": 0},
        {"iteration": 3, "extra_retention": {"a": {"judged": 0.8, "threshold": 0.6, "metric": "survival"}}},
        {
            "iteration": 9,
            "extra_retention": {
                "a": {"judged": 0.4, "threshold": 0.6, "metric": "survival"},
                "b": {"judged": 0.7, "threshold": 0.5, "metric": "win_rate"},
            },
        },
    ]
    folder = tmp_path / "runs" / "v_1"
    folder.mkdir(parents=True)
    (folder / "learning.json").write_text(json.dumps(rows))
    # The matrix.
    values, forgotten = retention_script.matrix(retention_script.retention_rows(rows))
    assert list(values.columns) == ["a", "b"] and list(values.index) == [3, 9]
    assert np.isnan(values.loc[3, "b"]) and forgotten.loc[9, "a"] is True and forgotten.loc[3, "a"] is False
    # The end-to-end run writes the report and the heatmap.
    target = retention_script.analyze(tmp_path)
    assert (target / "retention.md").exists() and (target / "v_1.png").exists()
    assert "Forgotten" in (target / "retention.md").read_text()


def test_panel_replays_hunt_and_loot_lessons_on_their_own_rates():
    """A lesson judged on hunt_rate or loot_rate is retested on that rate, which also appears in its row."""
    # A random policy.
    spec = LearnerSpec("neural", NeuralBrain(config=TINY.neural, rng=np.random.default_rng(0)).genome(), TINY.neural)
    # A hunting lesson and a recover lesson, one opponent and none, judged on the two game-level rates.
    stages = (
        Stage("hunt", 1, {"gamemaker_enabled": False}, metric="hunt_rate", threshold=0.5),
        Stage("recover", 0, {"gamemaker_enabled": False, "sponsors_enabled": True}, metric="loot_rate", threshold=0.5),
    )
    # Two games each.
    rows = retention_panel(TINY, stages, spec, learners=2, games=2, seed=3)
    # Both rows came back, judged on their own rate, with the rate in range and present in the row.
    assert list(rows) == ["hunt", "recover"]
    assert rows["hunt"]["metric"] == "hunt_rate" and rows["hunt"]["judged"] == rows["hunt"]["hunt_rate"]
    assert rows["recover"]["metric"] == "loot_rate" and rows["recover"]["judged"] == rows["recover"]["loot_rate"]
    for row in rows.values():
        assert 0.0 <= row["hunt_rate"] <= 1.0 and 0.0 <= row["loot_rate"] <= 1.0
