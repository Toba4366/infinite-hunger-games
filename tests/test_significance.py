"""Tests for the significance test behind every win bar: the arithmetic, the curriculum's confirmation batch, the
trainers' confirmation games, the comparison's criterion and the rebuild script's reading of it.
"""

# Reading config.json.
import json

# The repo root on the path, so the rebuild script imports.
import sys
from pathlib import Path

# Arrays and the random generator.
import numpy as np

# The simulation settings.
from hunger_games.config import NeuralConfig, SimulationConfig

# The comparison and its variant record.
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

# The trainers and their settings.
from hunger_games.training import ImitationConfig, NeatTrainerConfig, RLConfig, TrainingConfig
from hunger_games.training.common import (
    Curriculum,
    CurriculumConfig,
    IterationStats,
    binomial_tail,
    luck_chance,
    significant_wins,
)
from hunger_games.training.genetic import GeneticTrainer
from hunger_games.training.imitation import ImitationTrainer
from hunger_games.training.neat import NeatTrainer
from hunger_games.training.reinforce import ReinforceTrainer

# The experiments folder is not a package; import the rebuild script by path.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
from tournament_from_champions import criterion  # noqa: E402 - after the path insert

# A small, fast arena.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def test_significant_wins_is_the_count_luck_would_not_reach():
    """One learner among 23 needs 5 of 30 and 8 of 60 at one percent; against one opponent, 22 of 30."""
    # The chance of winning by luck.
    assert luck_chance(23, 1) == 1 / 24 and luck_chance(23, 6) == 6 / 29 and luck_chance(0, 1) == 1.0
    # The counts at one percent.
    assert significant_wins(30, 1 / 24, 0.01) == 5 and significant_wins(60, 1 / 24, 0.01) == 8
    assert significant_wins(30, 1 / 8, 0.01) == 9 and significant_wins(30, 0.5, 0.01) == 22
    # Too few games for any count to be significant: one more than the games, unreachable by design.
    assert significant_wins(1, 0.5, 0.01) == 2 and significant_wins(3, 0.5, 0.01) == 4
    # The tail probabilities behind them.
    assert binomial_tail(30, 1 / 24, 5) <= 0.01 < binomial_tail(30, 1 / 24, 4)
    assert binomial_tail(10, 0.5, 0) == 1.0 and binomial_tail(10, 0.5, 11) == 0.0


def test_a_learner_at_chance_never_earns_a_promotion():
    """Three hundred iterations of coin-flip windows on beat 1: a few windows pass, every confirmation fails."""
    # The ladder, one learner, six validation games per iteration, the default one-percent level and 60-game batch.
    curriculum = Curriculum(CurriculumConfig(window=5))
    curriculum.config.learners, curriculum.config.games_per_iteration = 1, 6
    rng = np.random.default_rng(0)
    # Windows that passed, promotions earned.
    attempts, promotions = 0, 0
    for _ in range(300):
        # A win rate at chance (one opponent: one game in two).
        if curriculum.observe(0.0, rng.binomial(6, 0.5) / 6):
            promotions += 1
        # The batch, also at chance.
        if curriculum.pending_confirmation:
            attempts += 1
            if curriculum.confirm(int(rng.binomial(60, 0.5)), 60):
                promotions += 1
    # Luck got a few windows through the first test and none through the second.
    assert attempts >= 1 and promotions == 0 and curriculum.stage == 0
    # The judged bar is the window's significant count as a rate: 22 of 30 against one opponent.
    assert curriculum.last_judged[0] == "win_rate" and round(curriculum.last_judged[2], 3) == round(22 / 30, 3)


def test_a_strong_learner_is_promoted_after_the_confirmation_and_the_old_rule_still_exists():
    """A full window of wins owes a batch; a passed batch promotes; alpha None or no batch behave as before."""
    # The ladder with the defaults.
    curriculum = Curriculum(CurriculumConfig(window=5))
    curriculum.config.games_per_iteration = 6
    for _ in range(5):
        assert not curriculum.observe(0.0, 1.0)
    # The window passed: a batch is owed, the window is spent.
    assert curriculum.pending_confirmation and curriculum.recent == []
    # A failed batch stays, a passed one promotes, and both are recorded.
    assert not curriculum.confirm(20, 60) and curriculum.stage == 0 and not curriculum.pending_confirmation
    for _ in range(5):
        curriculum.observe(0.0, 1.0)
    assert curriculum.confirm(55, 60) and curriculum.stage == 1
    # The record of that batch. It was the second attempt on the lesson, so alpha spending (since 0.11.0) judged it
    # at alpha / 6: 42 of 60 rather than the 40 a single test at alpha asks for.
    assert curriculum.last_confirmation == {
        # The lesson.
        "stage": "beat 1",
        # Its metric.
        "metric": "win_rate",
        # The batch's wins and games.
        "wins": 55,
        "games": 60,
        # The count the second attempt needed.
        "needed": 42,
        # The p-value against chance.
        "p": binomial_tail(60, 0.5, 55),
        # The level the second attempt was judged at.
        "alpha": 0.01 / 6,
        # It passed.
        "passed": True,
    }
    # No batch: the window alone promotes.
    direct = Curriculum(CurriculumConfig(window=5, confirmation_games=0))
    direct.config.games_per_iteration = 6
    for _ in range(5):
        promoted = direct.observe(0.0, 1.0)
    assert promoted and direct.stage == 1
    # No significance level: the point bar as written, half the games, promotes on the window.
    plain = Curriculum(CurriculumConfig(window=5, alpha=None))
    for _ in range(5):
        promoted = plain.observe(0.0, 0.6)
    assert promoted and plain.stage == 1 and plain.last_judged[2] == 0.5
    # The patience running out as a window passes still plays the batch; a failed batch promotes as forced.
    both = Curriculum(CurriculumConfig(window=5, max_iterations_per_stage=5))
    both.config.games_per_iteration = 6
    for _ in range(5):
        promoted = both.observe(0.0, 1.0)
    assert not promoted and both.pending_confirmation
    assert both.confirm(10, 60) and both.last_promotion_forced and both.failed == ["beat 1"] and both.stage == 1
    # The patience still forces a promotion on a lesson that is not being passed.
    stuck = Curriculum(CurriculumConfig(window=5, max_iterations_per_stage=3))
    for _ in range(3):
        promoted = stuck.observe(0.0, 0.0)
    assert promoted and stuck.last_promotion_forced and stuck.failed == ["beat 1"]


def test_hunt_and_loot_lessons_are_judged_against_luck_with_their_bar_as_a_floor():
    """The non-win bars are the voting brain's own levels, and the hunting and loot lessons also carry luck rates."""
    # The fine combat lessons, one learner, six games per iteration.
    curriculum = Curriculum(CurriculumConfig.lessons(combat=True, fine=True))
    curriculum.config.games_per_iteration = 6
    by_name = {stage.name: stage for stage in curriculum.stages}
    # The luck rates and the bars as written.
    assert by_name["hunt 1 passive"].chance == 0.03 and by_name["recover"].chance == 0.42
    # The voting brain's own levels: survival 0.93 and 0.95, loot in every game, kills in 0.44 and 0.25 of games.
    assert by_name["hydrate"].threshold == 0.93 and by_name["survive the rules"].threshold == 0.95
    assert by_name["recover"].threshold == 1.0
    assert by_name["hunt 1 passive"].threshold == 0.44 and by_name["hunt 1 aggressive"].threshold == 0.25
    assert by_name["hydrate"].chance is None and curriculum.chance(by_name["hydrate"]) is None
    # Hunting: luck reaches a kill in 0.03 of games, so the floor, the teacher's 0.44 (14 of 30), is the bar.
    assert significant_wins(30, 0.03, 0.01) < 14
    hunt = Curriculum(CurriculumConfig(stages=(by_name["hunt 1 passive"], by_name["beat 1"]), window=5))
    hunt.config.games_per_iteration = 6
    for _ in range(5):
        hunt.observe(0.0, hunts=13 / 30)
    assert not hunt.pending_confirmation and hunt.last_judged == ("hunt_rate", 13 / 30, 14 / 30)
    for _ in range(5):
        hunt.observe(0.0, hunts=14 / 30)
    assert hunt.pending_confirmation
    # Loot: luck reaches 0.42 (significant at 20 of 30), but the teacher loots in every game, so the bar is 30 of 30.
    assert significant_wins(30, 0.42, 0.01) == 20
    loot = Curriculum(CurriculumConfig(stages=(by_name["recover"], by_name["beat 1"]), window=5))
    loot.config.games_per_iteration = 6
    for _ in range(5):
        loot.observe(0.0, loots=29 / 30)
    assert not loot.pending_confirmation and loot.last_judged[2] == 1.0
    for _ in range(5):
        loot.observe(0.0, loots=1.0)
    assert loot.pending_confirmation
    # The confirmation batch is judged the same way: 59 of 60 loot games fail, 60 pass.
    assert not loot.confirm(59, 60) and loot.stage == 0
    for _ in range(5):
        loot.observe(0.0, loots=1.0)
    assert loot.confirm(60, 60) and loot.stage == 1
    # Survival lessons: the window's mean must reach the bar, then the batch's mean must too (since 0.10.3).
    alone = Curriculum(CurriculumConfig(stages=(by_name["hydrate"], by_name["beat 1"]), window=5))
    for _ in range(5):
        promoted = alone.observe(0.0, survival=0.92)
    assert not promoted and not alone.pending_confirmation
    for _ in range(5):
        promoted = alone.observe(0.0, survival=0.95)
    assert not promoted and alone.pending_confirmation
    assert not alone.confirm(0.90, 60) and alone.stage == 0 and alone.last_confirmation["p"] is None
    for _ in range(5):
        alone.observe(0.0, survival=0.95)
    assert alone.confirm(0.93, 60) and alone.stage == 1


def test_a_tribute_alone_plays_the_whole_game_and_loot_counts_successes_only():
    """A one-player game runs to its death or the time limit, and only a real pick-up or heal counts as loot."""
    # Alone, no circle, no gifts: the voting brain lives out the game (its cause of death is None).
    from hunger_games.game import Game
    from hunger_games.resources import ResourceKind

    game = Game(SimulationConfig(seed=16, num_players=1, gamemaker_enabled=False, sponsors_enabled=False))
    result = game.run()
    assert game.tick == game.config.ticks_per_game and result.players[0].days_survived == game.config.max_days
    # Two players still end with the last survivor or the limit, as before.
    pair = Game(SimulationConfig(seed=16, num_players=2, max_days=2))
    pair.run()
    assert pair.tick <= pair.config.ticks_per_game
    # Loot counters: an empty cell gives nothing, a stocked cell counts, a heal without a medkit does not.
    player = game.players[0]
    before = player.pickups
    game.arena.resources.take(player.x, player.y)
    assert player.pick_up(game.arena) is ResourceKind.NONE and player.pickups == before
    game.arena.resources.place(player.x, player.y, ResourceKind.FOOD, 1, 0.5)
    assert player.pick_up(game.arena) is ResourceKind.FOOD and player.pickups == before + 1
    player.medicine = 0
    assert not player.heal() and player.heals == 0
    player.medicine = 1
    assert player.heal() and player.heals == 1


def test_every_trainer_plays_a_confirmation_batch_and_sets_the_curriculum_counts():
    """Each trainer tells its curriculum the learner count and the games per iteration, and can play fresh games."""
    # Every trainer on the ladder, two validation games, one learner.
    ladder = CurriculumConfig(window=5)
    trainers = [
        ReinforceTrainer(
            TINY, RLConfig(epochs=1, episodes_per_epoch=1, validation_games=2), curriculum=Curriculum(ladder)
        ),
        GeneticTrainer(
            TINY, TrainingConfig(population_size=2, generations=1, validation_games=2), curriculum=Curriculum(ladder)
        ),
        NeatTrainer(
            TINY, NeatTrainerConfig(population_size=2, generations=1, validation_games=2), curriculum=Curriculum(ladder)
        ),
    ]
    for trainer in trainers:
        # The counts reached the curriculum.
        assert trainer.curriculum.config.games_per_iteration == 2 and trainer.curriculum.config.learners == 1
        # Three fresh games, zero to three wins; counted on the hunt and loot metrics too.
        wins = trainer.play_confirmation(3, 123)
        assert wins == int(wins) and 0 <= wins <= 3
        assert (
            0 <= trainer.play_confirmation(2, 7, "hunt_rate") <= 2
            and 0 <= trainer.play_confirmation(2, 9, "loot_rate") <= 2
        )
        # On survival the batch scores a mean share of the game.
        assert 0.0 <= trainer.play_confirmation(2, 11, "survival") <= 1.0
    # Without validation games the judged win rate is the training games' mean, so that is the count per iteration.
    training_only = ReinforceTrainer(
        TINY, RLConfig(epochs=1, episodes_per_epoch=4, validation_games=0), curriculum=Curriculum(ladder)
    )
    assert training_only.curriculum.config.games_per_iteration == 4
    # Imitation plays them too (the comparison's criterion asks it to).
    student = ImitationTrainer(TINY, ImitationConfig(demonstration_games=1, epochs=1, validation_games=1))
    assert 0 <= student.play_confirmation(2, 5) <= 2


def _stats(iteration: int, val_win_rate: float = 0.0) -> IterationStats:
    """A learning record with the required numbers zeroed."""
    # Only the iteration and the validation win rate matter here.
    return IterationStats(iteration, [], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, val_win_rate=val_win_rate)


class _FakeTrainer:
    """A trainer that wins a fixed number of confirmation games."""

    def __init__(self, wins: int) -> None:
        """Remember the wins."""
        # How many of any batch it wins.
        self.wins = wins

    def play_confirmation(self, games: int, seed: int) -> int:
        """The fixed count."""
        # Capped at the games.
        return min(self.wins, games)


def test_comparison_requires_significant_window_wins_then_a_confirmed_batch(tmp_path):
    """The criterion's numbers, the window test, one attempt per fresh window, and the report and config.json."""
    # One REINFORCE variant on the ladder: one learner, 6 validation games, window 5 -> 30 games, chance 1 / 24.
    variant = Variant("r", "reinforce", RLConfig(epochs=1, episodes_per_epoch=1, validation_games=6), curriculum=True)
    comparison = MethodComparison(
        TINY,
        ComparisonConfig(name="sig", iterations=1, tournament_games=1, results_dir=tmp_path, margin=0.0),
        [variant],
    )
    comparison._build(variant)
    numbers = comparison.criteria["r"]
    assert numbers["games"] == 30 and numbers["needed"] == 5 and numbers["confirmation_needed"] == 8
    assert round(comparison.win_bars["r"], 3) == round(5 / 30, 3)
    # The window test reads wins back from the mean win rate: 4 of 30 fails, 5 of 30 passes.
    four = [_stats(i, 4 / 30) for i in range(5)]
    five = [_stats(i, 5 / 30) for i in range(5)]
    assert not comparison._window_passes("r", four) and comparison._window_passes("r", five)
    # A batch of 7 wins fails, and no second attempt is made within the same window.
    stats = _stats(10)
    assert not comparison._confirmed(variant, _FakeTrainer(7), stats, 10)
    assert stats.extra["criterion_confirmation"]["passed"] is False and len(comparison.confirmations["r"]) == 1
    assert not comparison._confirmed(variant, _FakeTrainer(60), _stats(12), 12)
    assert len(comparison.confirmations["r"]) == 1
    # A fresh window later: the second attempt is judged at alpha / 6 (alpha spending, since 0.11.0), 9 of 60.
    later = _stats(15)
    # 9 wins pass it.
    assert (
        comparison._confirmed(variant, _FakeTrainer(9), later, 15) and later.extra["criterion_confirmation"]["passed"]
    )
    # The rebuild script reads the passed batch from the rows, and never the window alone.
    rows = [{"stage": 4, "val_win_rate": 1.0, "cumulative_seconds": float(i)} for i in range(1, 6)]
    assert criterion(rows, 5 / 30, 5, 4, confirmed=True) == (None, None)
    rows[3]["extra_criterion_confirmation"] = later.extra["criterion_confirmation"]
    assert criterion(rows, 5 / 30, 5, 4, confirmed=True) == (4, 4.0)
    # A real one-iteration run writes the bar into config.json and explains the test in the report.
    comparison.run()
    assert round(json.loads((comparison.run_dir / "config.json").read_text())["win_bars"]["r"], 3) == round(5 / 30, 3)
    report = (comparison.run_dir / "report.md").read_text()
    assert "5 of 30 window games" in report and "8 of 60 fresh games" in report
    # Without a significance level the point bar is what the table shows.
    plain = MethodComparison(
        TINY,
        ComparisonConfig(name="plain", iterations=1, alpha=None, tournament_games=1, results_dir=tmp_path),
        [variant],
    )
    plain._build(variant)
    assert plain.win_bars["r"] == 0.5 and plain._window_passes("r", five) is False
