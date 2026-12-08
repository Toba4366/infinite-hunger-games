"""Tests for brain/grow.py (Net2WiderNet, Net2DeeperNet) and growth on promotion in the policy-gradient trainer."""

# Arrays.
import numpy as np

# Pytest, for the expected errors.
import pytest

# The growth functions, the network and its optimiser.
from hunger_games.brain.grow import deepen, deepen_adam, widen, widen_adam
from hunger_games.brain.mlp import MLP, Adam

# Settings, lessons and the trainer.
from hunger_games.config import NeuralConfig, SimulationConfig
from hunger_games.training.common import Curriculum, CurriculumConfig, Stage
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig


def _network(activation: str = "tanh") -> tuple[MLP, np.ndarray]:
    """A small random network and a batch of inputs to probe it with."""
    # Five inputs, two hidden layers, three outputs.
    rng = np.random.default_rng(0)
    network = MLP([5, 4, 6, 3], activation, rng=rng)
    return network, rng.normal(size=(20, 5))


def test_widen_preserves_the_function_exactly_without_noise():
    """Widening a hidden layer with noise 0 leaves every output unchanged and grows the recorded shape."""
    network, x = _network()
    before = network.forward(x)
    # Three more units in the first hidden layer.
    mapping = widen(network, 0, 3, np.random.default_rng(1), noise=0.0)
    # The originals come first in the map, then copies of old units.
    assert list(mapping[:4]) == [0, 1, 2, 3] and all(0 <= m < 4 for m in mapping[4:])
    # Same function, bigger network.
    assert np.allclose(network.forward(x), before)
    assert (
        network.layer_sizes == [5, 7, 6, 3]
        and network.weights[0].shape == (5, 7)
        and network.weights[1].shape == (7, 6)
    )
    # The genome round-trips at the new size.
    assert network.parameter_count == 5 * 7 + 7 + 7 * 6 + 6 + 6 * 3 + 3


def test_widen_with_noise_stays_close_and_breaks_symmetry():
    """The default noise changes the outputs only slightly, and the copies are no longer identical to their originals."""
    network, x = _network()
    before = network.forward(x)
    mapping = widen(network, 1, 2, np.random.default_rng(2))
    # Close.
    assert np.allclose(network.forward(x), before, atol=1e-2)
    # Different incoming weights for a copy and its original.
    copy, original = 6, int(mapping[6])
    assert not np.array_equal(network.weights[1][:, copy], network.weights[1][:, original])


def test_widen_adam_grows_the_moments_and_the_next_step_runs():
    """Adam's moments take the widened shapes and an update after growth applies without error."""
    network, x = _network()
    optimizer = Adam(network, 1e-3)
    # A first step so the moments are non-zero.
    outputs, cache = network.forward_cached(x)
    optimizer.step(network.backward(cache, np.ones_like(outputs)))
    # Grow.
    mapping = widen(network, 0, 2, np.random.default_rng(3))
    widen_adam(optimizer, 0, mapping)
    # Shapes match the network.
    for (m_w, m_b), w, b in zip(optimizer.m, network.weights, network.biases, strict=True):
        assert m_w.shape == w.shape and m_b.shape == b.shape
    for (v_w, v_b), w, b in zip(optimizer.v, network.weights, network.biases, strict=True):
        assert v_w.shape == w.shape and v_b.shape == b.shape
    # Another step.
    outputs, cache = network.forward_cached(x)
    optimizer.step(network.backward(cache, np.ones_like(outputs)))


def test_widen_refuses_the_output_layer_and_nothing_to_add():
    """Only hidden layers can be widened, and by a positive count."""
    network, _ = _network()
    with pytest.raises(ValueError):
        widen(network, 2, 1, np.random.default_rng(0))
    with pytest.raises(ValueError):
        widen(network, 0, 0, np.random.default_rng(0))


def test_deepen_is_exact_under_relu_and_refused_under_tanh():
    """An identity layer keeps a ReLU network's outputs; under tanh the request is refused with the reason."""
    network, x = _network("relu")
    before = network.forward(x)
    optimizer = Adam(network)
    deepen(network, 0)
    deepen_adam(optimizer, 0, 4)
    assert np.allclose(network.forward(x), before) and network.layer_sizes == [5, 4, 4, 6, 3]
    assert len(optimizer.m) == len(network.weights)
    # tanh(a) is not a.
    tanh_network, _ = _network("tanh")
    with pytest.raises(ValueError, match="relu"):
        deepen(tanh_network, 0)


def test_trainer_grows_on_promotion_and_keeps_the_champion_shape():
    """With grow_on_promotion on, a promotion widens the policy; the champion recorded before still loads."""
    # A tiny game and a curriculum that promotes every epoch.
    config = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8, 4)))
    stages = (
        Stage("a", 0, metric="score", threshold=-1e9),
        Stage("b", 0, metric="score", threshold=-1e9),
        Stage("c", 0),
    )
    rl = RLConfig(
        epochs=2,
        episodes_per_epoch=1,
        learners_per_game=2,
        validation_games=0,
        grow_on_promotion=2,
        record_showcase=False,
    )
    trainer = ReinforceTrainer(config, rl, curriculum=Curriculum(CurriculumConfig(stages=stages, window=1)))
    trainer.run()
    # Two promotions: two growths of two units per layer.
    assert trainer.policy.layer_sizes[1:-1] == [12, 8]
    assert trainer.config.neural.hidden_layers == (12, 8) and trainer._stage_base.neural.hidden_layers == (12, 8)
    # The champion was recorded at some earlier shape and its spec says which, so it loads.
    spec = trainer.champion_spec()
    assert len(spec.genome) == trainer.champion_brain().parameter_count
    assert spec.neural.hidden_layers in ((8, 4), (10, 6))
    # The event log recorded the growth.
    assert any("widened" in line for line in trainer.events.events)


def test_growth_on_plateau_records_a_small_kl():
    """With `grow_patience`, a stalled learner is widened; the morph's KL on the panel is tiny, and it is recorded."""
    from hunger_games.config import NeuralConfig, SimulationConfig
    from hunger_games.training.reinforce import ReinforceTrainer, RLConfig

    config = SimulationConfig(seed=0, width=40, height=40, num_players=6, max_days=1, neural=NeuralConfig((8,)))
    settings = RLConfig(
        episodes_per_epoch=2, validation_games=1, learners_per_game=2, grow_on_promotion=2, grow_patience=1
    )
    trainer = ReinforceTrainer(config, settings)
    # The first step sets the best; the plateau clock then reaches the patience on the second step.
    trainer.step()
    trainer.step()
    stats = trainer.step()
    assert tuple(trainer.policy.layer_sizes[1:-1]) >= (10,)
    assert any("plateau" in event for event in trainer.events.events)
    # `to_row` writes the NaN placeholder (no growth that iteration) as None, so skip None rows; a value that is
    # present is a real, finite KL by construction.
    kls = [
        row["extra_morph_kl"]
        for row in (s.to_row() for s in trainer.learning_history)
        if row["extra_morph_kl"] is not None
    ]
    assert kls and all(0.0 <= kl < 1e-2 for kl in kls)
    assert stats.extra["hidden_layers"].startswith("(")
