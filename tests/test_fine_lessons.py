"""Tests for masks by name, the hydrate and feed lessons, and normalised entropy on the policy-gradient record."""

# Pytest, for the expected error.
import pytest

# The menu and the perception names the masks are written in.
from hunger_games.brain.neural import ATTACK_INDEX, MENU_NAMES
from hunger_games.config import NeuralConfig, SimulationConfig
from hunger_games.perception import VECTOR_NAMES

# The curriculum and the helpers.
from hunger_games.training.common import Curriculum, CurriculumConfig, actions_named, inputs_named
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig


def test_names_resolve_to_indices_and_typos_fail():
    """A mask written in words is the same indices as the vector, and a wrong name raises."""
    assert inputs_named("thirst", "water distance") == (
        VECTOR_NAMES.index("thirst"),
        VECTOR_NAMES.index("water distance"),
    )
    assert actions_named("attack") == (ATTACK_INDEX,)
    with pytest.raises(ValueError):
        inputs_named("thrist")


def test_fine_lessons_split_survive_into_hydrate_and_feed():
    """With `fine`, hydrate (hunger off, drink only) and feed (hunger on, eat and hunt) replace survive."""
    stages = Curriculum(CurriculumConfig.lessons(masked=True, combat=True, fine=True)).stages
    names = [s.name for s in stages]
    assert names[:6] == ["hydrate", "feed", "recover", "survive the rules", "hunt 1 passive", "hunt 1 aggressive"]
    hydrate, feed = stages[0], stages[1]
    # Hydrate: hunger cannot kill; water visible, grass hidden; drink allowed, eat not.
    assert hydrate.overrides["hunger_days"] == 1000.0
    assert VECTOR_NAMES.index("water distance") in hydrate.overrides["neural.input_mask"]
    assert VECTOR_NAMES.index("grass distance") not in hydrate.overrides["neural.input_mask"]
    assert MENU_NAMES.index("drink") in hydrate.overrides["neural.action_mask"]
    assert MENU_NAMES.index("eat") not in hydrate.overrides["neural.action_mask"]
    # Feed: hunger back (no override), grass visible, eat and hunt allowed.
    assert "hunger_days" not in feed.overrides
    assert VECTOR_NAMES.index("grass distance") in feed.overrides["neural.input_mask"]
    assert {MENU_NAMES.index("eat"), MENU_NAMES.index("hunt")} <= set(feed.overrides["neural.action_mask"])
    # Without `fine`, survive is back and there is no hydrate.
    assert "hydrate" not in [s.name for s in Curriculum(CurriculumConfig.lessons(masked=True)).stages]


def test_normalised_entropy_is_recorded_between_zero_and_one():
    """A masked lesson's record carries entropy divided by the log of the allowed menu size."""
    config = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))
    rl = RLConfig(epochs=1, episodes_per_epoch=1, learners_per_game=2, validation_games=0, record_showcase=False)
    trainer = ReinforceTrainer(config, rl, curriculum=Curriculum(CurriculumConfig.lessons(masked=True, fine=True)))
    trainer.run()
    value = trainer.learning_history[-1].extra["normalised_entropy"]
    assert 0.0 <= value <= 1.0 + 1e-9
    # The first lesson allows rest, drink and the eight moves: ten items.
    assert trainer.config.neural.action_mask is not None and len(trainer.config.neural.action_mask) == 10
