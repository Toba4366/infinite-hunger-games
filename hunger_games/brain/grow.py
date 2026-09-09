"""brain/grow.py - making a trained network bigger without changing what it computes.

Net2Net (Chen, Goodfellow and Shlens 2016) grows a network in two function-preserving ways. Net2WiderNet adds
units to a layer by copying existing ones: each new unit copies the incoming weights and bias of a randomly
chosen old unit, and the old unit's outgoing weights are shared out equally among itself and its copies, so
the next layer receives exactly the sum it received before. Net2DeeperNet inserts a layer that computes the
identity. Both give the network more capacity while its behaviour, and so its curriculum progress, is kept.

The policy-gradient trainers call `widen` when the curriculum promotes the learner (see `grow_on_promotion` in
training/reinforce.py): the network that passed "survive" grows before it starts on "beat 1". Adam keeps a
running mean and variance per weight, so those are grown the same way (`widen_adam`) or the first update after
growth would be wrong.
"""

# Arrays.
import numpy as np

# The network and its optimiser.
from hunger_games.brain.mlp import MLP, Adam


def widen(network: MLP, layer: int, extra: int, rng: np.random.Generator, noise: float = 1e-3) -> np.ndarray:
    """Add `extra` units to hidden layer `layer` (0 is the first hidden layer); returns the copy map.

    The map has one entry per unit of the widened layer: the index of the old unit it is (or copies). The first
    `width` entries are 0..width-1 (the originals); the rest are random old units. With `noise` 0 the network
    computes exactly the same function afterwards; a small noise on the copies' incoming weights lets copies
    drift apart during training instead of staying identical forever (Net2Net's recommendation).
    """
    # Hidden layer `layer` is produced by weights[layer] and consumed by weights[layer + 1].
    if not 0 <= layer < len(network.weights) - 1:
        raise ValueError(
            f"layer {layer} is not a hidden layer of a network with {len(network.weights)} weight matrices"
        )
    # Nothing to add is a mistake, not a no-op.
    if extra <= 0:
        raise ValueError(f"extra must be positive, got {extra}")
    # The current width.
    width = network.weights[layer].shape[1]
    # Which old unit each unit of the new layer is: the originals, then random copies.
    mapping = np.concatenate([np.arange(width), rng.integers(0, width, size=extra)])
    # How many units share each old unit's outgoing weights (itself plus its copies).
    counts = np.bincount(mapping, minlength=width)
    # Incoming weights and biases: copy the chosen columns.
    incoming = network.weights[layer][:, mapping].copy()
    bias = network.biases[layer][mapping].copy()
    # Outgoing weights: each old unit's row, shared equally among its replicas, so the next layer's sums are unchanged.
    outgoing = network.weights[layer + 1][mapping, :] / counts[mapping][:, None]
    # A little noise on the copies' incoming weights, so they can specialise.
    incoming[:, width:] += rng.normal(0.0, noise, size=(incoming.shape[0], extra))
    # Install.
    network.weights[layer] = incoming
    network.biases[layer] = bias
    network.weights[layer + 1] = outgoing
    # The recorded shape.
    network.layer_sizes[layer + 1] = width + extra
    # The map, for the optimiser.
    return mapping


def widen_adam(optimizer: Adam, layer: int, mapping: np.ndarray) -> None:
    """Grow Adam's running moments to match a layer widened with `mapping`.

    The incoming moments are copied like the weights. The outgoing first moment (a mean gradient) is shared out
    like the weights; the second moment is a mean squared gradient, so it is shared out by the square.
    """
    # How many units share each old unit (the map always lists every original, so the counts cover the old width).
    counts = np.bincount(mapping)
    # The shares.
    share = counts[mapping][:, None].astype(float)
    # First moment.
    m_in_w, m_in_b = optimizer.m[layer]
    m_out_w, m_out_b = optimizer.m[layer + 1]
    optimizer.m[layer] = (m_in_w[:, mapping].copy(), m_in_b[mapping].copy())
    optimizer.m[layer + 1] = (m_out_w[mapping, :] / share, m_out_b)
    # Second moment.
    v_in_w, v_in_b = optimizer.v[layer]
    v_out_w, v_out_b = optimizer.v[layer + 1]
    optimizer.v[layer] = (v_in_w[:, mapping].copy(), v_in_b[mapping].copy())
    optimizer.v[layer + 1] = (v_out_w[mapping, :] / share**2, v_out_b)


def deepen(network: MLP, after_layer: int) -> None:
    """Insert an identity layer after hidden layer `after_layer` (Net2DeeperNet).

    Only exact under ReLU: the inserted layer computes relu(I a + 0) = a because a hidden activation is already
    non-negative. Under tanh or the others the identity is not preserved (tanh(a) is not a), so the request is
    refused rather than quietly changing the network.
    """
    # Only ReLU keeps the function.
    if network.activation_name != "relu":
        raise ValueError(
            f"deepen preserves the function only under relu; this network uses {network.activation_name!r}"
        )
    # A hidden layer index.
    if not 0 <= after_layer < len(network.weights) - 1:
        raise ValueError(f"after_layer {after_layer} is not a hidden layer")
    # The width of that layer.
    width = network.weights[after_layer].shape[1]
    # Identity weights, zero bias, inserted after it.
    network.weights.insert(after_layer + 1, np.eye(width))
    network.biases.insert(after_layer + 1, np.zeros(width))
    # The recorded shape.
    network.layer_sizes.insert(after_layer + 2, width)


def deepen_adam(optimizer: Adam, after_layer: int, width: int) -> None:
    """Insert zero moments for a layer added with `deepen`."""
    # Fresh moments for the new identity layer.
    optimizer.m.insert(after_layer + 1, (np.zeros((width, width)), np.zeros(width)))
    optimizer.v.insert(after_layer + 1, (np.zeros((width, width)), np.zeros(width)))
