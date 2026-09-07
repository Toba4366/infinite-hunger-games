# `test_masks.py`

**Source:** [tests/test_masks.py](../../tests/test_masks.py)
**Tests:** [../brain/neural.md](../brain/neural.md) (`NeuralBrain.set_masks`, `see`, `decide_index`), [../brain/neat.md](../brain/neat.md) (`NeatBrain.set_masks`), [../config.md](../config.md) (`NeuralConfig.input_mask`, `action_mask`, `SimulationConfig.from_dict`), [../training/common.md](../training/common.md) (`CurriculumConfig.lessons(masked=True)`), with [../game.md](../game.md) (`Game`) and [../player.md](../player.md) (`Player.perceive`) to build a real perception

## Purpose

The masked lesson curriculum hides inputs and forbids actions per lesson. If a mask leaked (an input still visible, a forbidden action still chosen, a mask lost on the way through `to_dict` and `from_dict`), the feature curriculum would silently be the plain one. These tests pin down what a masked brain sees, what it may choose, the round trip through the config, and the shape of the masked lessons.

## Concepts you need

**Keep and allowed vectors.** An input mask becomes a 0/1 vector over the 50 perception values; an action mask becomes a bool vector over the 16 menu items. Masked inputs take the value the perception uses for "nothing there" (`MASK_NEUTRAL`); forbidden items get a logit of `-1e9`, which the softmax turns into probability zero.

**A real perception.** `Perception` has no defaults, so the tests take one from the first tribute of a tiny game and set its needs and weapon so many inputs are non-zero.

**Running it.** `python -m pytest tests/test_masks.py -q`. A couple of seconds.

## Walkthrough

### `test_neural_brain_hides_masked_inputs_and_never_picks_masked_actions()`

A `NeuralBrain` at chaos 1 with a keep vector over the first three inputs and an allowed vector over rest and the moves. `see` returns a vector whose entries beyond the first three equal `MASK_NEUTRAL`; 200 sampled decisions never pick a forbidden item (in particular not attack); a greedy decision is allowed too; clearing the masks restores the full view.

### `test_neat_brain_honours_masks()`

A minimal NEAT genome with only "drink" allowed picks drink fifty times out of fifty.

### `test_masks_round_trip_through_the_config()`

Masks come back from `from_dict` as tuples, and `None` stays `None`.

### `test_masked_lessons_unmask_as_the_curriculum_advances()`

In `lessons(masked=True)`: survive shows thirst and the water direction but not the threat or circle inputs and forbids attack while allowing drink and a move; survive the rules adds the circle; beat 1 adds threats and attack; generalise carries no mask. Without `masked`, no lesson carries one.

## Gotchas

- **Validation games are masked too**, because the masks live on the stage config; only the tournament (base config) sees the whole network.
- **The value network is not masked.** It sees the recorded (already masked) vectors, so it learns on what the policy saw.
