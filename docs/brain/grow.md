# `grow.py`

**Source:** [hunger_games/brain/grow.py](../../hunger_games/brain/grow.py)
**Depends on:** `numpy`; [mlp.md](mlp.md) (`MLP`, `Adam`)
**Used by:** [../training/reinforce.md](../training/reinforce.md) (`_grow_for_next_lesson`, at a promotion or on a plateau when `grow_on_promotion` is set); tested by [../tests/test_grow.md](../tests/test_grow.md)

## Purpose

A network that has learned to survive alone may need more capacity to learn to fight, and a network that starts big learns the first lesson slowly. This module lets a trained network grow between lessons without forgetting anything: after a growth step it computes exactly the same function as before, so the curriculum progress it has earned is kept, and it has spare units to train on the next lesson. The idea is Net2Net (Chen, Goodfellow and Shlens, 2016), which the growing-network brief chose for the policy-gradient learners; NEAT grows its own graphs by a different route ([neat.md](neat.md)).

## Concepts you need

**Function preservation.** A change to a network is function preserving when every input still produces the same output afterwards. Growth that preserves the function is safe to do in the middle of training: nothing the network knew is lost.

**Net2WiderNet.** To add units to a hidden layer, copy existing units. A copy gets the same incoming weights and bias as the unit it copies, so it computes the same activation. The next layer used to receive one activation from that unit, weighted by one outgoing weight; now it receives it twice, so the outgoing weight is split among the original and its copies (halved for one copy, a third each for two). The sum arriving at the next layer is unchanged.

**Symmetry breaking.** Two identical units receive identical gradients and stay identical forever, so the copy adds no capacity. A little random noise on the copies' incoming weights lets them drift apart during training. With the noise at zero the function is preserved exactly; with the default noise it is preserved up to that noise.

**Net2DeeperNet.** To add a layer, insert one that computes the identity: an identity weight matrix and a zero bias. That is only exact when the activation leaves its input alone, which ReLU does for the non-negative values a hidden layer already produces. Under tanh, tanh(a) is not a, so an inserted tanh layer changes the function; this module refuses rather than pretend.

**Adam's moments.** The optimiser keeps a running mean and a running mean square of every weight's gradient. When a layer grows, those arrays must grow the same way or the first update after growth would mix moments belonging to other weights. The mean is shared out like the weights (a copy takes the original's share); the mean square is shared out by the square of the share, because it is a mean of squared values.

## Walkthrough

### `widen(network, layer, extra, rng, noise=1e-3) -> np.ndarray`

Adds `extra` units to hidden layer `layer` (0 is the first hidden layer). Hidden layer `layer` is produced by `weights[layer]` and consumed by `weights[layer + 1]`, so both matrices change. The function builds a `mapping` with one entry per unit of the widened layer: the originals in order, then a random old unit for each new one. Incoming weights and biases copy the mapped columns; the outgoing rows are divided by how many units now share each old unit; the copies' incoming weights get the noise. `layer_sizes` is updated so the network reports its new shape. It returns the mapping, which `widen_adam` needs. A layer index that is not a hidden layer, or `extra` of zero or less, raises `ValueError`: growing by nothing is a mistake in the caller, not a no-op.

### `widen_adam(optimizer, layer, mapping)`

Grows the optimiser's first and second moments for the same layer with the same mapping: incoming moments copied by column, outgoing moments shared by the count (first moment) and by its square (second moment). The bias moments of the next layer are untouched, because that layer's width did not change.

### `deepen(network, after_layer)`

Inserts an identity layer after hidden layer `after_layer`: an identity matrix of the layer's width and a zero bias, and a new entry in `layer_sizes`. Refuses with `ValueError` unless the network's activation is ReLU (see the concept above), and unless `after_layer` is a hidden layer.

### `deepen_adam(optimizer, after_layer, width)`

Inserts zero moments for the layer `deepen` added, so the optimiser's lists line up with the network's again.

## How to use it / experiment

The trainer does this for you: set `grow_on_promotion` (units per hidden layer at every promotion) and, for growth when learning stalls, `grow_patience` (iterations without a validation improvement), both on the REINFORCE and PPO settings. The experiment 4 launcher starts cold learners at a single hidden layer of 16 and grows by 8 at each promotion and after 300 stalled iterations, against fixed learners at (64, 32), to ask whether growing beats starting big. Each growth event is logged with the KL divergence between the policy before and after on a panel of recent states, which should be tiny; a large value means the morph changed the policy, which this module is designed to prevent.

By hand:

```python
from hunger_games.brain.grow import widen, widen_adam
mapping = widen(network, 0, 8, rng)        # first hidden layer, eight more units
widen_adam(optimizer, 0, mapping)          # keep Adam in step
```

## Gotchas

- **The copies are chosen at random**, so two growth events with different seeds give different networks. The random generator is the trainer's, so a run is still reproducible from its seed.
- **Only hidden layers can be widened.** The output layer is the menu of 16 and never changes.
- **`deepen` is ReLU only** on purpose; the project's default activation is tanh, so deepening is available to an experiment that switches activations, not to the defaults.
- **The champion keeps its shape.** A champion saved before a growth event has fewer weights than the current network; the trainer records `best_neural` (the shape at the time) beside it so the champion loads and plays correctly.
