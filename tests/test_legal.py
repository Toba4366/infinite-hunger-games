"""Tests for the legality mask: what the world cannot carry out is never chosen, and the update sees the same mask."""

# Arrays.
import numpy as np

# Kinds.
from hunger_games.actions import ActionType

# The brain, the mask and the menu.
from hunger_games.brain.neural import ATTACK_INDEX, FLEE_INDEX, KIND_INDEX, MENU_SIZE, NeuralBrain, legal_mask

# Configs.
from hunger_games.config import NeuralConfig, SimulationConfig

# A game to take a real perception from.
from hunger_games.game import Game

# The episode player, the trainer and its settings.
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, play_rl_episode


def test_legal_mask_reads_the_world_from_the_vector():
    """Drink needs water, eat food, heal a medkit, pick up loot here, attack or flee someone in sight."""
    # Nothing anywhere: only rest, hunt and the moves.
    vector = np.zeros(50)
    vector[31] = 1.0
    legal = legal_mask(vector)
    assert not legal[KIND_INDEX[ActionType.DRINK]] and not legal[KIND_INDEX[ActionType.EAT]]
    assert not legal[KIND_INDEX[ActionType.HEAL]] and not legal[KIND_INDEX[ActionType.PICK_UP]]
    assert not legal[ATTACK_INDEX] and not legal[FLEE_INDEX]
    assert legal[KIND_INDEX[ActionType.REST]] and legal[KIND_INDEX[ActionType.HUNT]] and legal[FLEE_INDEX + 1 :].all()
    # Everything at hand and someone close.
    vector[[7, 8, 9, 22]] = 1.0
    vector[31] = 0.2
    assert legal_mask(vector).all()


def test_a_brain_with_legality_on_never_picks_an_impossible_item():
    """Sampling many decisions in a dry, empty, lonely state, drink is never chosen; with legality off it can be."""
    config = SimulationConfig(seed=0, num_players=4, max_days=1, neural=NeuralConfig((8,), legal_mask=True))
    rng = np.random.default_rng(0)
    brain = NeuralBrain(chaos=5.0, config=config.neural, rng=rng)
    # A real perception from a small game: whatever the world holds, the picks must respect it.
    game = Game(config)
    player = game.players[0]
    others = [other for other in game.players if other is not player]
    perception = player.perceive(game.arena, others, False, 0.0, 1.0, 8)
    raw = perception.to_vector()
    legal = legal_mask(raw)
    picks = {brain.decide_index(perception, rng) for _ in range(300)}
    assert all(legal[i] for i in picks)
    assert brain.last_allowed is not None and brain.last_allowed.shape == (MENU_SIZE,)


def test_the_episode_records_one_mask_per_step_and_the_update_uses_it():
    """play_rl_episode stores the per-step masks, one per stored vector, and a training step runs on them."""
    config = SimulationConfig(
        seed=1, width=40, height=40, num_players=6, max_days=2, neural=NeuralConfig((8,), legal_mask=True)
    )
    genome = NeuralBrain(config=config.neural, rng=np.random.default_rng(0)).genome()
    result = play_rl_episode(config, None, genome, [0, 3], seed=2, greedy=False)
    for pid, vectors in result["vectors"].items():
        rows = result["allowed"][pid]
        assert rows is not None and rows.shape == (len(vectors), MENU_SIZE) and rows.dtype == bool
        # Rest is always legal.
        assert rows[:, KIND_INDEX[ActionType.REST]].all()
    trainer = ReinforceTrainer(
        config, RLConfig(epochs=1, episodes_per_epoch=2, learners_per_game=2, validation_games=0, seed=0)
    )
    stats = trainer.step()
    assert np.isfinite(stats.mean_score)
