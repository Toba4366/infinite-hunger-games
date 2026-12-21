"""Tests for PPO's target-KL early stopping and the learning-rate schedules (0.12.0), both off by default."""

# Genome fingerprints.
import hashlib

# For the cosine and exp in the expected rates.
import math

# numpy for the fake batch.
import numpy as np

# The expected error.
import pytest

# The menu size, for the fake actions.
from hunger_games.brain.neural import MENU_SIZE

# The game settings.
from hunger_games.config import NeuralConfig, SimulationConfig

# The vector size, for the fake states.
from hunger_games.perception import VECTOR_SIZE

# The two trainers and the schedule function under test.
from hunger_games.training.ppo import PPOConfig, PPOTrainer
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, scheduled_learning_rate

# A small arena with a small policy, so the fixtures build in milliseconds.
CONFIG = SimulationConfig(seed=0, width=40, height=40, neural=NeuralConfig(hidden_layers=(8,)))
# The same arena shortened to one day, for the epochs that play a real game.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))
# SHA-256 of the policy genome after `_update` on `fake_episodes()`, computed on the code before this change.
PPO_UPDATE_HASH = "dd0b6f10cc7774944c9af7a698dfaf8d5cdbc9aba163456407081a07420fcab4"
# The same for one REINFORCE epoch and one PPO epoch on `TINY`, seed 0, one episode, no validation games.
REINFORCE_EPOCH_HASH = "1c5be87df2552eea2a118904b4489dcc7c26278e028249887f152d8292b6fbfb"
PPO_EPOCH_HASH = "25d953f3d6e22bc65ccbf6f7395fc80c8f4c45d7e0caef9e506ec419db9ca5d2"


def genome_hash(trainer) -> str:
    """The SHA-256 of the policy's weights, byte for byte."""
    # The genome is a float64 array; its raw bytes fingerprint every bit.
    return hashlib.sha256(trainer.policy.genome().tobytes()).hexdigest()


def fake_episodes() -> list[dict]:
    """Three seeded trajectories of 40 to 42 random states, actions and rewards, as `_collect` would return them."""
    # One generator, so the batch is the same every run.
    rng = np.random.default_rng(0)
    # The episodes.
    episodes = []
    for extra in range(3):
        # Slightly different lengths, so the stacking is exercised.
        n = 40 + extra
        # One learner (id 0) per episode; no masks, so the update tiles an all-true row.
        episodes.append(
            {
                "vectors": {0: rng.normal(size=(n, VECTOR_SIZE))},
                "indices": {0: rng.integers(MENU_SIZE, size=n)},
                "rewards": {0: rng.normal(size=n)},
            }
        )
    return episodes


def test_default_ppo_update_reproduces_the_stored_genome_hash():
    """With `target_kl` None the update is bit-identical to the code before the option existed."""
    # A default PPO config apart from a minibatch small enough to make several steps per pass.
    trainer = PPOTrainer(CONFIG, PPOConfig(seed=0, minibatch_size=32))
    trainer._update(fake_episodes())
    # The weights are the ones the untouched code produced.
    assert genome_hash(trainer) == PPO_UPDATE_HASH
    # The record says no KL was measured, every pass ran, nothing stopped early.
    assert math.isnan(trainer.update_extras["kl"])
    assert trainer.update_extras == {"kl": trainer.update_extras["kl"], "update_epochs": 4, "early_stopped": False}


def test_constant_schedule_leaves_one_epoch_bit_identical():
    """A whole epoch (a real game, the update, the record) matches the stored hashes for both trainers."""
    # The default schedule, one tiny game, no validation.
    rl = RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False, seed=0)
    trainer = ReinforceTrainer(TINY, rl)
    trainer.step_epoch()
    # Same weights as before schedules existed.
    assert genome_hash(trainer) == REINFORCE_EPOCH_HASH
    # The optimisers were never touched: they still hold the configured rates.
    assert trainer.policy_optimizer.learning_rate == rl.learning_rate
    assert trainer.value_optimizer.learning_rate == rl.value_learning_rate
    # The record carries the rate that was used.
    assert trainer.learning_history[-1].extra["learning_rate"] == rl.learning_rate
    # And PPO, which inherits the epoch step.
    ppo = PPOTrainer(TINY, PPOConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False, seed=0))
    ppo.step_epoch()
    assert genome_hash(ppo) == PPO_EPOCH_HASH


def test_schedule_formulas_at_a_few_epochs():
    """Linear, cosine and lesson rates equal the formulas; the horizon defaults to `epochs` and clamps at 1."""
    # Linear from 1e-3 down to 1e-4 over ten epochs.
    linear = RLConfig(learning_rate=1e-3, lr_schedule="linear", lr_min=1e-4, lr_horizon=10)
    assert scheduled_learning_rate(linear, 0) == pytest.approx(1e-3)
    assert scheduled_learning_rate(linear, 5) == pytest.approx(1e-4 + 9e-4 * 0.5)
    assert scheduled_learning_rate(linear, 10) == pytest.approx(1e-4)
    # Past the horizon the progress is clamped at 1, so the rate stays on the floor.
    assert scheduled_learning_rate(linear, 50) == pytest.approx(1e-4)
    # Cosine over the same horizon: the midpoint is the same as linear's, the ends are flatter.
    cosine = RLConfig(learning_rate=1e-3, lr_schedule="cosine", lr_min=1e-4, lr_horizon=10)
    assert scheduled_learning_rate(cosine, 0) == pytest.approx(1e-3)
    assert scheduled_learning_rate(cosine, 5) == pytest.approx(1e-4 + 0.5 * 9e-4 * (1 + math.cos(math.pi / 2)))
    assert scheduled_learning_rate(cosine, 2) == pytest.approx(1e-4 + 0.5 * 9e-4 * (1 + math.cos(math.pi * 0.2)))
    assert scheduled_learning_rate(cosine, 10) == pytest.approx(1e-4)
    # No horizon given: the run's epoch count is the horizon.
    assert scheduled_learning_rate(RLConfig(epochs=20, lr_schedule="linear"), 10) == pytest.approx(5e-4)
    # Lesson: exp decay in the epochs since the promotion, which is the epoch itself without one.
    lesson = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=0.1)
    assert scheduled_learning_rate(lesson, 3) == pytest.approx(1e-3 * math.exp(-0.3))
    # A promotion at epoch 5 means epoch 7 is two epochs into the lesson.
    assert scheduled_learning_rate(lesson, 7, promotion_epoch=5) == pytest.approx(1e-3 * math.exp(-0.2))
    # Constant is the configured rate, whatever the epoch.
    assert scheduled_learning_rate(RLConfig(), 1234) == RLConfig().learning_rate


def test_lesson_decay_matched_per_game_doubles_with_the_batch():
    """At twice the games per update, twice the decay per iteration gives the same rate after the same games.

    This documents the arithmetic of the formula: the lesson schedule decays per iteration, so the decay per training
    game is d / G, and matching 64 games at d 0.005 needs d 0.010 at 128 games, not 0.0025 (the value first proposed
    for the S128g cell, withdrawn 2026-12-21 after the owner's check). That the trainer's clock counts iterations
    rather than games is checked by the next test.
    """
    # The 6D schedule at 64 games, and the two candidates at 128 games.
    reference = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=0.005)
    matched = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=0.010)
    withdrawn = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=0.0025)
    # Compare at whole multiples of 128 games into a lesson, where both batch sizes finish an iteration together.
    for games in (128, 1_280, 25_600):
        # The rate at 64 games after `games` training games, that is games / 64 iterations into the lesson.
        rate_64 = scheduled_learning_rate(reference, games // 64)
        # The matched value lands on exactly the same rate after the same games.
        assert scheduled_learning_rate(matched, games // 128) == pytest.approx(rate_64)
        # The withdrawn value decays a quarter as fast per game: its log-rate is a quarter of the reference's.
        assert math.log(scheduled_learning_rate(withdrawn, games // 128) / 1e-3) == pytest.approx(
            math.log(rate_64 / 1e-3) / 4
        )
    # The lesson schedule has no floor: `lr_min` belongs to linear and cosine and does not stop the decay.
    floored = RLConfig(learning_rate=1e-3, lr_schedule="lesson", lr_lesson_decay=0.005, lr_min=5e-4)
    assert scheduled_learning_rate(floored, 1_000) == pytest.approx(1e-3 * math.exp(-5.0))


def test_lesson_clock_counts_iterations_not_games():
    """Two trainers at 1 and 2 games per update record the same rate at the same iteration.

    A clock that counted games would give the 2-game trainer twice the decay by its second iteration.
    """
    # One recorded rate per trainer, at its second iteration (t = 1 since the start, no promotion).
    rates = []
    for games in (1, 2):
        # A lesson schedule with a visible decay, tiny games, no validation, no curriculum.
        rl = RLConfig(
            epochs=2,
            episodes_per_epoch=games,
            validation_games=0,
            record_showcase=False,
            seed=0,
            lr_schedule="lesson",
            lr_lesson_decay=0.5,
        )
        trainer = ReinforceTrainer(TINY, rl)
        # Two real iterations: the first at t = 0, the second at t = 1.
        trainer.step_epoch()
        trainer.step_epoch()
        # The rate the second iteration trained at, as the record logged it.
        rates.append(trainer.learning_history[-1].extra["learning_rate"])
    # Both decayed by exactly one iteration's factor, whatever the games per update.
    assert rates[0] == pytest.approx(1e-3 * math.exp(-0.5))
    assert rates[1] == pytest.approx(rates[0])


def test_scheduled_epoch_sets_both_optimisers_by_the_same_factor():
    """A linear schedule halves both Adam rates at the halfway epoch, and the record logs the policy rate."""
    # Linear to a floor of 0, one tiny game.
    rl = RLConfig(
        epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False, seed=0, lr_schedule="linear"
    )
    trainer = ReinforceTrainer(TINY, rl)
    # Pretend ten epochs of a twenty-epoch horizon have passed.
    trainer.rl.epochs = 20
    trainer.epoch = 10
    trainer.step_epoch()
    # Halfway along: half the policy rate, and half the value rate.
    assert trainer.policy_optimizer.learning_rate == pytest.approx(rl.learning_rate / 2)
    assert trainer.value_optimizer.learning_rate == pytest.approx(rl.value_learning_rate / 2)
    # The record says so.
    assert trainer.learning_history[-1].extra["learning_rate"] == pytest.approx(rl.learning_rate / 2)


class FakeStage:
    """A stand-in for a curriculum Stage: the record reads only its name."""

    # The name.
    name = "fake"


class PromotingCurriculum:
    """The few attributes `_record_iteration` reads from a curriculum, with `observe` always promoting."""

    # A stage counter and the fields the record copies.
    stage = 0
    # Opponents in the stage.
    opponents = 3
    # What the lesson was judged on.
    last_judged = ("win_rate", 1.0, 0.5)
    # No confirmation batch owed, no forced promotion.
    pending_confirmation = False
    last_promotion_forced = False

    # The lesson's name, all the record needs (the real attribute is a Stage).
    stage_spec = FakeStage()

    def observe(self, *_args) -> bool:
        """Promote on every observation."""
        # Next stage.
        self.stage += 1
        return True

    def describe(self) -> str:
        """The event text."""
        # A label.
        return "fake lesson"


def test_promotion_resets_the_lesson_clock():
    """After a promotion at epoch 7 the lesson schedule's t starts again from 0 at epoch 7."""
    # A lesson schedule with a visible decay.
    rl = RLConfig(seed=0, lr_schedule="lesson", lr_lesson_decay=0.5, validation_games=0)
    trainer = ReinforceTrainer(TINY, rl)
    # The fake stands in after construction (the constructor sizes a real curriculum's config).
    trainer.curriculum = PromotingCurriculum()
    # Seven epochs have passed without a promotion: t is 7.
    trainer.epoch = 7
    assert scheduled_learning_rate(rl, trainer.epoch, trainer._promotion_epoch) == pytest.approx(
        rl.learning_rate * math.exp(-3.5)
    )
    # The record of epoch 6 promotes (step_epoch increments `epoch` before recording, so it is already 7).
    trainer._record_iteration([1.0], 0.5, 10.0, 1.0, 0.0, 0.1, {}, {}, None, val_win_rate=1.0)
    assert trainer._promotion_epoch == 7
    # Epoch 7 trains at the full rate again; epoch 9 at two epochs of decay.
    assert scheduled_learning_rate(rl, 7, trainer._promotion_epoch) == pytest.approx(rl.learning_rate)
    assert scheduled_learning_rate(rl, 9, trainer._promotion_epoch) == pytest.approx(rl.learning_rate * math.exp(-1.0))


def test_target_kl_stops_early_and_logs_the_extras():
    """A huge step on a tiny target stops after the first pass, and the epoch record carries kl and the counts."""
    # A step size 500 times the default blows the policy past any sensible KL in one pass.
    rl = PPOConfig(seed=0, minibatch_size=32, learning_rate=0.5, target_kl=1e-6, update_epochs=4)
    trainer = PPOTrainer(CONFIG, rl)
    trainer._update(fake_episodes())
    # Stopped after the first of four passes, with the KL that did it.
    assert trainer.update_extras["early_stopped"] is True
    assert trainer.update_extras["update_epochs"] == 1
    assert trainer.update_extras["kl"] > 1e-6
    # The same through a real epoch: the three fields land in the iteration's extras.
    ppo = PPOTrainer(
        TINY,
        PPOConfig(
            epochs=1,
            episodes_per_epoch=1,
            validation_games=0,
            record_showcase=False,
            seed=0,
            learning_rate=0.5,
            target_kl=1e-6,
        ),
    )
    ppo.step_epoch()
    # Read them back from the learning row.
    extra = ppo.learning_history[-1].extra
    assert extra["early_stopped"] is True and extra["update_epochs"] == 1 and extra["kl"] > 1e-6
    # A target nothing reaches: every pass runs, the KL is measured and small, nothing stopped.
    loose = PPOTrainer(CONFIG, PPOConfig(seed=0, minibatch_size=32, target_kl=10.0))
    loose._update(fake_episodes())
    assert loose.update_extras == {"kl": loose.update_extras["kl"], "update_epochs": 4, "early_stopped": False}
    # The k3 estimator is never negative.
    assert 0.0 <= loose.update_extras["kl"] < 10.0


def test_invalid_schedule_name_raises():
    """A misspelt schedule fails at construction, for both config classes."""
    # A typo.
    with pytest.raises(ValueError):
        RLConfig(lr_schedule="linaer")
    # A schedule the project does not have.
    with pytest.raises(ValueError):
        PPOConfig(lr_schedule="step")
