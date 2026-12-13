# `test_grow.py`

**Source:** [tests/test_grow.py](../../tests/test_grow.py)
**Tests:** [../brain/grow.md](../brain/grow.md) (`deepen`, `deepen_adam`, `widen`, `widen_adam`), [../brain/mlp.md](../brain/mlp.md) (`MLP`, `Adam`), [../training/common.md](../training/common.md) (`Curriculum`, `CurriculumConfig`, `Stage`), [../training/reinforce.md](../training/reinforce.md) (`ReinforceTrainer`, `RLConfig`)

## Purpose

A network that has just learned to survive should not have to relearn everything from scratch when the curriculum hands it a harder lesson; it should keep what it has and gain room for more. `brain/grow.py` implements Net2Net (Chen, Goodfellow and Shlens 2016): two ways to make a trained network bigger that are function-preserving, meaning the grown network computes exactly the same thing as the original the instant after growth. These tests check each growth primitive on its own, in isolation from any trainer, and then check that `ReinforceTrainer` actually calls them at the right moments (on a curriculum promotion, and on a training plateau) without breaking anything else the trainer tracks (its config, its champion, its event log).

## Concepts you need

**Net2WiderNet (`widen`).** Adds units to one hidden layer by copying existing ones. Each new unit copies the incoming weights and bias of a randomly chosen old unit; that old unit's outgoing weights are then shared out equally between itself and its copies, so the next layer receives exactly the same weighted sum as before. `widen` returns a "copy map": one entry per unit of the widened layer, giving the index of the old unit it is, or is a copy of. The first `width` entries of the map are always `0, 1, ..., width-1` (the untouched originals); the rest point at whichever old unit each new copy was drawn from. A little noise on the copies' incoming weights (the default, `1e-3`) lets copies drift apart during training instead of staying permanently identical; `noise=0.0` gives an exactly unchanged function.

**Net2DeeperNet (`deepen`).** Inserts a new layer that computes the identity function. This is only exact under ReLU: a ReLU hidden activation is already non-negative, so `relu(1 * a + 0) = a`. Under `tanh` or any other activation, the identity is not preserved (`tanh(a) != a`), so `deepen` refuses rather than silently changing what the network computes.

**Growing Adam alongside the network.** Adam ([../brain/mlp.md](../brain/mlp.md)) keeps a running mean (`m`) and a running mean-squared gradient (`v`) per parameter. Widening or deepening the network without growing these arrays the same way would leave Adam's moments the wrong shape for the next update. `widen_adam` and `deepen_adam` apply the same copy-and-share-out logic to `m` and `v` as `widen` and `deepen` apply to the weights.

**`grow_on_promotion` and `grow_patience` (`RLConfig`, in [../training/reinforce.md](../training/reinforce.md)).** `grow_on_promotion` is how many units `ReinforceTrainer` adds to every hidden layer, via `widen`, each time the curriculum promotes the learner to a new lesson (`0`: growth is off). `grow_patience` is the trainer's other trigger: when validation has not improved for this many iterations, the trainer widens anyway, on the theory that a stalled learner needs more capacity even between lessons. Either trigger calls the same internal method, `_grow_for_next_lesson`, with `reason="promotion"` or `reason="plateau"`.

**Morph KL.** Right after a growth event, `ReinforceTrainer` compares the policy's action probabilities on a recent panel of states, before and after the morph, with `KL(before || after)`. A small number confirms the morph did what it promised: growth changed the network's *capacity*, not (yet) its *behaviour*. This value is recorded once, in the next iteration's `extra_morph_kl`, then reset to `NaN` until the next growth event.

## Walkthrough

### `test_widen_preserves_the_function_exactly_without_noise()`

A `5 -> 4 -> 6 -> 3` network, widened by 3 units in the first hidden layer with `noise=0.0`. The returned mapping's first four entries are `[0, 1, 2, 3]` (the originals), the rest are valid old-unit indices. `network.forward(x)` is unchanged (`np.allclose`), `layer_sizes` grows to `[5, 7, 6, 3]`, the weight shapes follow, and `parameter_count` matches the new shapes exactly — the genome still round-trips at the grown size.

### `test_widen_with_noise_stays_close_and_breaks_symmetry()`

The same widening with the default noise: the output changes only slightly (`atol=1e-2`), and a copy's incoming weights are no longer identical to its original's — the noise is doing its job of letting copies specialise instead of moving in lockstep forever.

### `test_widen_adam_grows_the_moments_and_the_next_step_runs()`

After one real Adam step (so `m` and `v` are non-zero), the network is widened and `widen_adam` is called with the same mapping. Every layer's `m` and `v` arrays match the network's new weight and bias shapes, and a further forward/backward/Adam step runs without error — the optimiser's state is not just the right shape, it is usable.

### `test_widen_refuses_the_output_layer_and_nothing_to_add()`

`widen` on the output layer (index 2 of a 3-hidden-layer-boundary network) raises `ValueError`, and so does asking to add zero units — a request that would silently be a no-op is treated as a mistake instead.

### `test_deepen_is_exact_under_relu_and_refused_under_tanh()`

Under `relu`, `deepen` followed by `deepen_adam` leaves the forward pass unchanged and adds one layer of the requested width to `layer_sizes`; `optimizer.m` grows to match. Under `tanh`, `deepen` raises `ValueError` whose message names the reason (`match="relu"`).

### `test_trainer_grows_on_promotion_and_keeps_the_champion_shape()`

A curriculum of three stages, each promoting immediately (`threshold=-1e9`, a bar no score can miss), with `grow_on_promotion=2`. After the trainer runs its two epochs, two promotions have each widened every hidden layer by 2 units: `[8, 4]` becomes `[12, 8]`. Both `trainer.config.neural.hidden_layers` and the curriculum's own `_stage_base` config carry the new shape, so the next lesson is built with it. The champion, recorded at an earlier (smaller) shape, still loads: its `LearnerSpec` carries the `hidden_layers` it was recorded at, not the trainer's current one, so `len(spec.genome) == trainer.champion_brain().parameter_count` holds even though the live policy has since grown past it. The event log contains a line with "widened" in it.

### `test_growth_on_plateau_records_a_small_kl()`

With `grow_patience=1`, the first `step()` sets the best validation score seen so far, and the plateau clock reaches the patience on the very next step, triggering a plateau-triggered growth. The policy's hidden layer is at least 10 units wide afterward (up from 8), the event log contains a line with "plateau" in it, and every recorded `extra_morph_kl` is small (the `NaN` placeholders between growth events come out of `to_row` as `None`, so the test skips the `None` rows rather than calling `np.isfinite`), `0.0 <= kl < 1e-2` — the morph barely moved the policy's actual behaviour, exactly as the function-preserving construction promises. `stats.extra["hidden_layers"]` is the shape written as text, starting with `"("`.

## Gotchas

- **`widen` and `deepen` mutate the network in place** (`network.weights[layer] = ...`), so a reference held elsewhere sees the grown network immediately; there is no separate "grown copy" returned.
- **`deepen` only preserves the function under `relu`.** Every network in this project defaults to `tanh`; deepening one of those requires switching the activation first, which is itself not function-preserving, so in practice only `widen` is used automatically by the trainer today.
- **The champion's recorded shape can differ from the live policy's shape.** Growth happens to `trainer.policy` after a promotion; a champion captured before that promotion keeps the smaller `hidden_layers` in its `LearnerSpec`, and loading it correctly depends on that spec, not on `trainer.config`, being consulted.
- **`grow_patience` and `grow_on_promotion` share one knob for the amount grown.** There is no separate "how much to grow on a plateau" setting; both triggers call `_grow_for_next_lesson`, which always widens by `rl.grow_on_promotion` units, so `grow_patience` is inert unless `grow_on_promotion` is also positive.
- **Morph KL is consumed once.** `_take_morph_kl` resets the stored value to `NaN` after reading it, so it is only non-`NaN` in the one iteration record right after a growth event; do not expect it to persist.
