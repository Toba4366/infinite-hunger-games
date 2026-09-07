"""Tests for per-lesson input and action masks: what a masked brain sees, what it may choose, and the masked lessons."""

# Arrays for the masks and the perception vector.
import numpy as np

# The two network brains that honour masks.
from hunger_games.brain.neat import InnovationTracker, NeatBrain, NeatConfig, NeatGenome
from hunger_games.brain.neural import ATTACK_INDEX, MASK_NEUTRAL, MENU_SIZE, NeuralBrain

# The configs the masks live in.
from hunger_games.config import NeuralConfig, SimulationConfig

# A game to take a real perception from.
from hunger_games.game import Game

# The perception vector size and the perception type.
from hunger_games.perception import VECTOR_SIZE, Perception

# The lessons with masks on.
from hunger_games.training.common import Curriculum, CurriculumConfig


def _perception() -> Perception:
    """A real perception from a small game, with the needs and a weapon set so many inputs are non-zero."""
    # A tiny game and its first tribute.
    game = Game(SimulationConfig(seed=0, width=30, height=30, max_days=1))
    player = game.players[0]
    # Everyone else is a potential threat in view.
    others = [other for other in game.players if other is not player]
    perception = player.perceive(game.arena, others, False, 0.0, 1.0, 8)
    # Non-zero needs and a weapon, so masking has something to hide.
    perception.thirst = 0.5
    perception.hunger = 0.5
    perception.health = 0.5
    perception.weapon_quality = 0.7
    return perception


def test_neural_brain_hides_masked_inputs_and_never_picks_masked_actions():
    """Masked inputs are zero in what the brain sees; masked actions are never chosen, greedy or sampled."""
    # A brain with a fixed seed.
    rng = np.random.default_rng(0)
    brain = NeuralBrain(chaos=1.0, config=NeuralConfig(), rng=rng)
    # Keep only the first three inputs.
    keep = np.zeros(VECTOR_SIZE)
    keep[:3] = 1.0
    # Allow only rest and the moves (never attack).
    allowed = np.zeros(MENU_SIZE, dtype=bool)
    allowed[0] = True
    allowed[8:] = True
    brain.set_masks(keep, allowed)
    # What the brain sees: the first three inputs pass through, the rest read as "nothing there" (the neutral values).
    seen = brain.see(_perception())
    assert seen[:3].any() and np.allclose(seen[3:], MASK_NEUTRAL[3:])
    # Sampled decisions over many draws never pick a forbidden item.
    picks = {brain.decide_index(_perception(), rng) for _ in range(200)}
    assert picks and all(allowed[i] for i in picks) and ATTACK_INDEX not in picks
    # Greedy decisions too.
    brain.chaos = 0.0
    assert allowed[brain.decide_index(_perception(), rng)]
    # Clearing the masks restores the full view.
    brain.set_masks(None, None)
    assert brain.see(_perception())[5] != 0.0


def test_neat_brain_honours_masks():
    """A NEAT brain with an action mask never picks a forbidden item."""
    # A minimal NEAT genome wired input to output.
    rng = np.random.default_rng(1)
    genome = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, NeatConfig(), InnovationTracker())
    brain = NeatBrain(genome, chaos=1.0)
    # Only drink allowed.
    allowed = np.zeros(MENU_SIZE, dtype=bool)
    allowed[1] = True
    brain.set_masks(None, allowed)
    # Every draw is drink.
    assert {brain.decide_index(_perception(), rng) for _ in range(50)} == {1}


def test_masks_round_trip_through_the_config():
    """Masks survive to_dict / from_dict as tuples, and None stays None."""
    # A config with masks.
    config = SimulationConfig(neural=NeuralConfig(input_mask=(0, 1, 2), action_mask=(0, 8)))
    back = SimulationConfig.from_dict(config.to_dict())
    assert back.neural.input_mask == (0, 1, 2) and back.neural.action_mask == (0, 8)
    # And without.
    assert SimulationConfig.from_dict(SimulationConfig().to_dict()).neural.input_mask is None


def test_masked_lessons_unmask_as_the_curriculum_advances():
    """The survive lesson hides threats and forbids attack; the beat lessons unmask them; generalise sees everything."""
    # The masked lessons.
    stages = Curriculum(CurriculumConfig.lessons(masked=True)).stages
    survive, rules, beat_one, generalise = stages[0], stages[1], stages[2], stages[-1]
    # Survive: needs and water visible, threat inputs hidden, attack forbidden, drink and moves allowed.
    assert 0 in survive.overrides["neural.input_mask"] and 13 in survive.overrides["neural.input_mask"]
    assert 29 not in survive.overrides["neural.input_mask"] and 35 not in survive.overrides["neural.input_mask"]
    assert ATTACK_INDEX not in survive.overrides["neural.action_mask"]
    assert 1 in survive.overrides["neural.action_mask"] and 8 in survive.overrides["neural.action_mask"]
    # Survive the rules adds the circle inputs.
    assert 35 in rules.overrides["neural.input_mask"]
    # Beat 1 adds threats and attack.
    assert 29 in beat_one.overrides["neural.input_mask"] and ATTACK_INDEX in beat_one.overrides["neural.action_mask"]
    # Generalise has no masks: the whole network.
    assert "neural.input_mask" not in generalise.overrides
    # Without `masked`, no lesson carries a mask.
    assert all("neural.input_mask" not in s.overrides for s in Curriculum(CurriculumConfig.lessons()).stages)
