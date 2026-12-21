# `test_step_counts.py`

**Source:** [tests/test_step_counts.py](../../tests/test_step_counts.py)
**Tests:** [../training/reinforce.md](../training/reinforce.md) (`play_rl_episode`'s `game_ticks` and `learner_decisions`, and the `game_ticks`, `learner_decisions` and `validation_game_ticks` extras that `ReinforceTrainer.step_epoch` records)

## Purpose

Release 0.12.3 records two step counts per iteration, so a run can be read against environment steps and against
learner interactions as well as against updates, games and wall clock. The owner asked for both indices for
experiment 6F (2026-12-21). These tests check that the counts mean what their names say and that the iteration's
record sums them.

## Concepts you need

**Environment steps and learner interactions.** One tick of a game is one environment step: the simulator moves every
living tribute once. A training game runs to its end even after every learner copy has died, so a game's ticks
(`game_ticks`) are at least the longest learner survival. A learner interaction is one decision by a learner copy,
which is also one training row (`learner_decisions`). Wall clock depends on the environment steps, because the
machine simulates every tick. The learning signal depends on the interactions.

**Recording only.** The counts draw no random numbers and change no arithmetic. The stored genome hashes in
[test_ppo_options.md](test_ppo_options.md) still pass, which shows a default run is bit-identical to before.

**Running it.** `python -m pytest tests/test_step_counts.py -q`. Under a second: six one-day games on a tiny arena.

## Walkthrough

### `test_episode_counts_game_ticks_and_every_learner_decision()`

A fixed random genome plays one sampled game with learner copies in slots 0 and 2. The game's `game_ticks` is at
least the larger of the two copies' `survival`. `learner_decisions` equals the total length of the copies' `indices`
(one entry per decision), and it is positive.

### `test_record_sums_the_counts_over_the_iteration()`

A `ReinforceTrainer` with three training games and two validation games runs one `step_epoch`. The record's extras
hold `game_ticks`, `learner_decisions` and `validation_game_ticks`, each a positive `int`. `game_ticks` is at most
three games' worth of `ticks_per_game`.

## Extending it

A new episode producer (another trainer's collector) should return the same two keys. A test here that plays one game
through it and checks the same two inequalities is enough.

## Gotchas

`learner_decisions` counts training rows. With several learner copies in a game it is their sum, not one learner's
survival. `extra_game_ticks` covers training games only. Validation games are in `extra_validation_game_ticks`, and
confirmation batches are not counted per iteration.
