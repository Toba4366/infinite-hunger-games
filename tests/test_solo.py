"""Tests for the 0.10.0 measurement changes: one learner per game, the lesson on every row, the solo tournament."""

# The JSON round trip of a learning row.
import json

# Arrays, for the NaN check on the results table.
import numpy as np

# Reading a learning row back the way the analysis scripts do.
import pandas as pd

# The simulation settings and the small network the tests train.
from hunger_games.config import NeuralConfig, SimulationConfig

# The comparison, its two module-level helpers and the variant record.
from hunger_games.research.comparison import (
    ComparisonConfig,
    MethodComparison,
    Variant,
    progress_line,
    summarise_tournament,
)

# The policy-gradient and imitation settings.
from hunger_games.training import ImitationConfig, RLConfig

# The curriculum, the event log, the unified record and the memory reading.
from hunger_games.training.common import Curriculum, CurriculumConfig, EventLog, IterationStats, memory_mb

# The genetic algorithm's settings.
from hunger_games.training.genetic import TrainingConfig

# The imitation trainer itself.
from hunger_games.training.imitation import ImitationTrainer

# NEAT's trainer settings.
from hunger_games.training.neat import NeatTrainerConfig

# The REINFORCE trainer.
from hunger_games.training.reinforce import ReinforceTrainer

# A small, fast arena: one day, a 40-by-40 map, an 8-unit hidden layer.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def test_one_learner_per_game_is_the_default_everywhere():
    """Every trainer and the tournament default to one learner copy; the batch keeps 24 trajectories per update."""
    # The two gradient-free trainers and the two others all play one learner per game.
    assert RLConfig().learners_per_game == 1 and TrainingConfig().learners_per_game == 1
    # NEAT and imitation too.
    assert NeatTrainerConfig().learners_per_game == 1 and ImitationConfig().learners_per_game == 1
    # Twenty-four games of one learner where 0.9.0 played four games of six copies: the same trajectories per update.
    assert RLConfig().episodes_per_epoch == 24
    # Six validation games, so a win rate is not a coin flip.
    assert RLConfig().validation_games == 6 and TrainingConfig().validation_games == 6
    # The tournament is the solo benchmark; the population tournament keeps the old six-copy measure beside it.
    assert ComparisonConfig().tournament_learners == 1 and ComparisonConfig().population_tournament_learners == 6


def test_learning_rows_carry_the_lesson_and_its_judgement():
    """One epoch on a curriculum writes the lesson name, the judged metric with its bar, kills and memory to the row."""
    # The combat lessons, whose first lesson is survive, judged on the survival share.
    stages = Curriculum(CurriculumConfig.lessons(combat=True)).stages
    # A fresh curriculum over those stages.
    curriculum = Curriculum(CurriculumConfig(stages=tuple(stages)))
    # One short epoch: one game, no validation, no recording.
    rl = RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False, seed=0)
    # The trainer on the tiny arena.
    trainer = ReinforceTrainer(TINY, rl, curriculum=curriculum)
    # One iteration.
    trainer.step()
    # The row it wrote.
    row = trainer.learning_history[-1]
    # It names the lesson and what the lesson is judged on.
    assert row.lesson == "survive" and row.judged_metric == "survival"
    # The judged value is a share, and the bar is the lesson's own threshold.
    assert row.judged is not None and 0.0 <= row.judged <= 1.0 and row.judged_bar == stages[0].threshold
    # Kills are counts, and the memory reading is a positive number of megabytes.
    assert row.kills >= 0.0 and row.copy_kills >= 0.0 and row.memory_mb > 0.0
    # The flattened row keeps them under their own names.
    flat = row.to_row()
    # Three of the new columns.
    assert flat["lesson"] == "survive" and flat["judged_metric"] == "survival" and "memory_mb" in flat


def test_to_row_writes_a_nan_extra_as_null():
    """A NaN extra (PPO's `kl` before its first update) is None in the row, so json writes `null`, not `NaN`."""
    # A bare record with one NaN extra and one ordinary one.
    stats = IterationStats(0, [], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, extra={"kl": float("nan"), "epochs": 0})
    row = stats.to_row()
    # The NaN became None; the integer kept its value.
    assert row["extra_kl"] is None and row["extra_epochs"] == 0
    # json writes the standard token, and pandas reads it back as missing (`pd.isna`; an all-null column is object dtype).
    text = json.dumps([row])
    assert "NaN" not in text and '"extra_kl": null' in text
    assert pd.isna(pd.DataFrame(json.loads(text))["extra_kl"].iloc[0])


def test_progress_line_names_the_lesson_and_the_judgement():
    """The printed line reads the lesson, the judged metric against its bar, kills and the copy share, and memory."""
    # A hand-built row on the first hunting lesson.
    stats = IterationStats(
        iteration=7,
        scores=[1.0],
        mean_score=1.0,
        best_score=1.0,
        entropy=0.5,
        mean_length=288.0,
        win_rate=0.0,
        val_score=0.0,
        seconds=2.5,
        cumulative_seconds=10.0,
        val_win_rate=0.5,
        stage=2,
        opponents=1,
        lesson="hunt 1 passive",
        kills=0.25,
        copy_kills=0.0,
        judged_metric="hunt_rate",
        judged=0.4,
        judged_bar=0.5,
        memory_mb=512.0,
    )
    # The line for a 576-tick game.
    line = progress_line(stats, 576)
    # It opens with the lesson and the judgement.
    assert line.startswith("iteration 7: hunt 1 passive (1 opponents, judged hunt_rate 0.40 / 0.50)")
    # Half the game survived, a quarter of a kill with none on copies, and the memory at the end.
    assert "survival share 0.50" in line and "kills 0.25 (0.00 on copies)" in line and line.endswith("512 MB")
    # A row without a curriculum: no lesson, no judgement.
    bare = IterationStats(
        iteration=1,
        scores=[],
        mean_score=0.0,
        best_score=0.0,
        entropy=0.0,
        mean_length=0.0,
        win_rate=0.0,
        val_score=0.0,
        seconds=1.0,
        cumulative_seconds=1.0,
    )
    # The line falls back to the stage number.
    assert "stage 0 (23 opponents)," in progress_line(bare, 576)


def test_tournament_summary_separates_opponent_kills():
    """The summary averages returns, survival and kills over copies, wins over games, and keeps opponent kills apart."""
    # Two games: in the first the one copy killed two tributes, one of them another copy; in the second nothing.
    results = [
        {
            "learner_won": True,
            "outcomes": {0: {"return": 2.0, "survival": 300, "won": 1, "kills": 2, "opponent_kills": 1}},
        },
        {
            "learner_won": False,
            "outcomes": {0: {"return": -1.0, "survival": 100, "won": 0, "kills": 0, "opponent_kills": 0}},
        },
    ]
    # The summary.
    summary = summarise_tournament(results)
    # Two games, one won, survival averaged over the two copies' outcomes.
    assert summary["games"] == 2 and summary["win_rate"] == 0.5 and summary["mean_survival"] == 200.0
    # Kills average to one per copy, opponent kills to a half, and the score to a half.
    assert summary["mean_kills"] == 1.0 and summary["mean_opponent_kills"] == 0.5 and summary["mean_score"] == 0.5


def test_event_log_keeps_every_event_unless_capped():
    """The default log keeps all events (0.9.0 lost early growth events to a cap of 500); a cap still trims."""
    # The unbounded default.
    log = EventLog()
    # Seven hundred events, more than the old cap.
    for i in range(700):
        log.add("info", f"event {i}")
    # All kept, the first still first.
    assert len(log.events) == 700 and log.events[0].endswith("event 0")
    # A capped log.
    capped = EventLog(capacity=10)
    # Thirty events into a log of ten.
    for i in range(30):
        capped.add("info", f"event {i}")
    # Only the newest ten survive.
    assert len(capped.events) == 10 and capped.events[-1].endswith("event 29")
    # Memory is a positive number of megabytes.
    assert memory_mb() > 0.0


def test_comparison_runs_the_solo_and_population_tournaments(tmp_path):
    """The solo tournament is the headline; the population tournament writes its own columns and plot."""
    # Two cheap variants on the tiny arena: the imitation teacher and a warm REINFORCE from it.
    variants = [
        Variant("imitation", "imitation", ImitationConfig(demonstration_games=1, epochs=1, validation_games=1)),
        Variant(
            "reinforce_warm",
            "reinforce",
            RLConfig(epochs=1, episodes_per_epoch=1, validation_games=1, record_showcase=False),
            warm_from="imitation",
        ),
    ]
    # One solo copy in the benchmark, two copies in the population tournament, two games each.
    comparison = MethodComparison(
        TINY,
        ComparisonConfig(
            name="solo",
            iterations=1,
            tournament_games=2,
            tournament_learners=1,
            population_tournament_learners=2,
            results_dir=tmp_path,
        ),
        variants,
    )
    # Train, fight, write.
    folder = comparison.run()
    # The results table.
    table = comparison.table()
    # Both tournaments ran for both champions.
    assert set(comparison.tournament) == {"imitation", "reinforce_warm"} == set(comparison.population_tournament)
    # The new columns are present and filled.
    for column in ("tournament_opponent_kills", "population_win_rate", "population_kills", "population_opponent_kills"):
        assert column in table.columns and not np.isnan(table[column]).any()
    # The population win-rate chart was drawn.
    assert (folder / "plots" / "population_win_rate.png").exists()
    # The report names both tournaments.
    report = (folder / "report.md").read_text()
    # One copy in the benchmark, two in the population tournament.
    assert "1 learner copy per game" in report and "Population tournament (2 copies per game" in report
    # The summary keeps the population numbers too.
    assert '"population_tournament"' in (folder / "summary.json").read_text()


def test_imitation_validates_on_six_solo_games_by_default():
    """The imitation trainer's defaults match the others: one learner, six validation games."""
    # Build without running.
    trainer = ImitationTrainer(TINY, ImitationConfig(demonstration_games=1, epochs=1, seed=0))
    # The defaults.
    assert trainer.imitation.learners_per_game == 1 and trainer.imitation.validation_games == 6
    # One learner on the roster sits in slot 0.
    assert trainer._learner_ids() == [0]
