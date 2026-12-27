# `test_updates_per_iteration.py`

**Source:** [tests/test_updates_per_iteration.py](../../tests/test_updates_per_iteration.py)
**Tests:** [../training/reinforce.md](../training/reinforce.md) (`RLConfig.updates_per_iteration`, `step_epoch`, `merge_round_extras`, `merge_round_diagnostics`), [../research/comparison.md](../research/comparison.md) (`lesson_window`, `_make_curriculum`), [../experiments/run_comparison.md](../experiments/run_comparison.md) (`--lesson-window`)
**Design it implements:** `docs/research/program/designs/EXP6G_MECHANISM_DESIGN.md`, section 9, options P1 and P2

## Purpose

Experiment 6G needs an iteration that takes several updates before one validation look, and a configurable lesson window. Both must leave every existing run unchanged. These tests prove the defaults are the old code bit for bit and that, with 2 rounds, the recorded row covers both rounds instead of only the last.

## Concepts you need

**Fingerprint.** A short hash of a run's learning rows (without the clock fields), both networks and the random generator state. `PRE_CHANGE_FINGERPRINTS` holds three, captured on commit 78e897d before the option existed: a PPO run with the lesson schedule, a PPO run with basic diagnostics and a target KL, and a REINFORCE run. Equal fingerprints mean no value and no random draw moved.

**Spy.** The tests wrap `_collect`, `_update` and the curriculum's `observe` to note what passes through them (the seeds, the learning rate at each update, the number of curriculum looks) while leaving behaviour alone.

## Walkthrough

- `test_default_and_explicit_one_reproduce_the_pre_change_run` (design tests a and e): the default and an explicit 1 match the stored fingerprints.
- `test_bad_round_counts_are_rejected`: 0, -1, 1.5, "2", `True` and `None` raise `ValueError` on `RLConfig` and `PPOConfig`.
- `test_two_rounds_play_double_the_games_with_one_rate_and_one_look` (b and c): with 2, six games are played in two batches with disjoint seeds, the first batch uses the seeds a one-round run draws, `epoch` rises once, both updates use the one scheduled learning rate, the curriculum looks once, and the genome differs from the one-round run.
- `test_two_round_row_merges_both_rounds` (d): scores, win rate, return, `game_ticks`, `learner_decisions`, telemetry action counts and PPO's `update_epochs` (8, not 4) cover both rounds.
- `test_merge_helpers_by_hand`: the merge rules on small dictionaries.
- `test_diagnostics_keep_both_rounds`: with instrumentation on, the plain column is the last round and `_r1` and `_r2` columns exist; one round writes no suffix.
- `test_the_option_is_recorded_in_config_json`: a real tiny comparison writes `updates_per_iteration` into `config.json`.
- `test_lesson_window_default_leaves_every_curriculum_unchanged`: for each of the six curriculum kinds the window is 5 by default, and `lesson_window=8` sets 8.
- `test_lesson_window_rejects_bad_values` and `test_lesson_window_flag_reaches_the_config`: bad values raise, and the flag parses.

## How to extend

To fingerprint a new setup, run it on the pre-change commit and on the new one with the same script and store the hash in `PRE_CHANGE_FINGERPRINTS`.

## Gotchas

- Mutation check: replacing the merged `episodes` with only the last round's makes `test_two_round_row_merges_both_rounds` fail; that is the guard against a naive loop.
- The tiny arena's games have equal length, so the tests compare seeds, not tick counts, to show the rounds differ.
