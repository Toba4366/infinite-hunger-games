# `test_lr_decay_clock.py`

**Source:** [tests/test_lr_decay_clock.py](../../tests/test_lr_decay_clock.py)
**Tests:** [../training/reinforce.md](../training/reinforce.md) (`scheduled_learning_rate`, `RLConfig.lr_lesson_decay`)
**Design it supports:** [EXP6F_STAGE2_DESIGN.md](../research/program/designs/EXP6F_STAGE2_DESIGN.md) and
[LR_DECAY_PER_GAME.md](../research/program/designs/LR_DECAY_PER_GAME.md)

## Purpose

Experiment 6F's possible stage 2 adds a cell, S128g, that runs 128 games per update with a lesson-schedule decay of
0.010 instead of 0.005. The claim behind that number is arithmetic: the schedule counts PPO updates, so doubling the
games per update means doubling the decay per update to keep the same decay per training game. These tests check the
arithmetic against the real `scheduled_learning_rate` function. They do not train anything and start no process pool.
`tests/test_ppo_options.py` already pins the formula, the reset at promotion, the per-game matching at a few game
counts and (with two real one- and two-game trainers) that the clock counts iterations. This file adds the checks that
the design page quotes: half-lives, the ratio per step, the sawtooth, the forced-promotion rate and the limit of
per-game matching.

## Concepts you need

**The lesson schedule.** The policy learning rate at iteration `k` is `learning_rate * exp(-d * (k - k_p))`, where `d`
is `lr_lesson_decay` and `k_p` is the iteration at which the current lesson began. An iteration is one PPO update over
`episodes_per_epoch` training games. All four passes and all minibatches inside an iteration use the same rate.

**Half-life.** The time for the rate to fall to half: `ln 2 / d` iterations. Multiplied by the games per update it is a
number of training games.

**Decay per game and per interaction.** The decay constant per iteration is `d`; per training game it is `d / G`; per
learner decision it is `d / (G * L)`, with `L` the decisions per game. `L` changes with the lesson and the learner's
skill, so matching per game does not match per interaction exactly.

**Promotion.** Every promotion, earned or forced by the lesson patience, sets `k_p` to the current iteration, so the
rate returns to `learning_rate`.

## Walkthrough

### `lesson(decay, games)`
Helper that builds an `RLConfig` on the lesson schedule at the base rate 1e-3 with the given decay and games per update.

### `test_rate_at_promotion_is_the_base_rate()`
For S64, S128 and S128g the rate at `t = 0` equals 1e-3, both without a promotion and with one at iteration 300.

### `test_each_iteration_multiplies_the_rate_by_exp_minus_d(decay)`
For d 0.005 and 0.010, the ratio of the rates at `t + 1` and `t` is `exp(-d)` at `t` = 0, 1, 50, 500 and 999. The decay
is geometric.

### `test_half_life_in_updates_games_and_interactions(decay, games)`
Ten half-lives (rounded to an iteration) leave about 1/1024 of the base rate. The half-life is 138.6 iterations at
d 0.005 and 69.3 at d 0.010. In games it is 8,872 (S64), 17,745 (S128) and 8,872 (S128g).

### `test_rate_ignores_the_games_per_update()`
Configs at 64 and 128 games with the same decay give bit-identical rates at the same iteration. This pins that the
function sees iterations only. (The trainer passing its iteration counter, not a games counter, is tested in
`test_ppo_options.py`.)

### `test_s128g_matches_s64_per_game_at_every_matched_game_count()`
At game counts from 0 to 128,000 in steps of 3,200, S128g after `games / 128` iterations equals S64 after
`games / 64`.

### `test_s128_is_slower_per_game_than_s64_by_a_factor_of_two_in_the_exponent()`
At 25,600 games the log-rate ratio is -2.0 for S64 and -1.0 for S128.

### `test_matching_per_game_does_not_match_per_interaction_when_games_differ_in_length()`
With equal decisions per game, `d / (G * L)` is equal for S128g and S64. With stage 1's passive-hunt lesson lengths
(about 215 decisions per game at 64 games, 261 at 128) S128g decays less than 83 percent as fast per decision (the test asserts the bound). The
lengths are copied from stage 1 `learning.json` records, so they are data quoted in a test, not computed by it.

### `test_promotion_resets_the_clock_for_the_decay_matched_cell()`
A sawtooth with promotions at 100 and 180; and the rate depends only on the epochs since the last promotion.

### `test_forced_promotion_after_the_patience_leaves_the_rate_at_exp_minus_ten()`
At `t = 1,000` S128g is at `exp(-10)` of the base, S64 and S128 at `exp(-5)`. After 64,000 games S128g is at S64's rate
at that game count.

## What these tests do not cover

They pin the schedule function only. The trainer wiring (the epoch increment at reinforce.py line 1032, the promotion reset at 689, the rate set once per iteration at 966 and shared by every pass and minibatch at ppo.py 114 to 119, the formula at 166) rests on code reading, not on these tests; the one trainer-level test is `test_lesson_clock_counts_iterations_not_games` in `tests/test_ppo_options.py`. No promotion-reset wiring test was added: it would need a curriculum and a real trainer.

## How to run

`python -m pytest tests/test_lr_decay_clock.py -q`. Under a second; no simulation.

## Gotchas

- These tests pin the formula and its units. They do not show that the trainer feeds the schedule the right epoch; the
  trainer-level test is `test_lesson_clock_counts_iterations_not_games` in `tests/test_ppo_options.py`.
- Equal decay per game is not equal decay per interaction; the interaction test documents the size of that gap from one
  lesson, not a general bound.
- The lesson schedule has no floor (`lr_min` is ignored); a lesson running to its patience reaches very small rates.
