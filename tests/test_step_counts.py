"""Tests for the environment-step and learner-interaction counts recorded per iteration (0.12.3)."""

# Arrays for the genome.
import numpy as np

# The brain whose genome the learner plays.
from hunger_games.brain.neural import NeuralBrain

# The game settings.
from hunger_games.config import NeuralConfig, SimulationConfig

# The episode player and the trainer whose record carries the counts.
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, play_rl_episode

# A small arena, a small policy and one day, so a game takes milliseconds.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def test_episode_counts_game_ticks_and_every_learner_decision():
    """A game's ticks cover every learner's survival, and the decisions equal the training rows."""
    # A fixed random policy for two learner copies.
    genome = NeuralBrain(config=TINY.neural, rng=np.random.default_rng(0)).genome()
    result = play_rl_episode(TINY, None, genome, [0, 2], seed=5, greedy=False)
    # The game lasted at least as long as any learner survived (it runs on after they die).
    assert result["game_ticks"] >= max(o["survival"] for o in result["outcomes"].values())
    # One decision per training row, over both copies.
    assert result["learner_decisions"] == sum(len(v) for v in result["indices"].values())
    # And at least one decision was made.
    assert result["learner_decisions"] > 0


def test_record_sums_the_counts_over_the_iteration():
    """The iteration's extras hold the summed training ticks, decisions and validation ticks."""
    # Three training games and two validation games.
    rl = RLConfig(epochs=1, episodes_per_epoch=3, validation_games=2, record_showcase=False, seed=0)
    trainer = ReinforceTrainer(TINY, rl)
    trainer.step_epoch()
    extra = trainer.learning_history[-1].extra
    # Each count is a positive whole number.
    for key in ("game_ticks", "learner_decisions", "validation_game_ticks"):
        assert isinstance(extra[key], int) and extra[key] > 0
    # Three games of at most `ticks_per_game` ticks each.
    assert extra["game_ticks"] <= 3 * TINY.ticks_per_game
