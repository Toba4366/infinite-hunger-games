# `test_ppo_options.py`

**Source:** [tests/test_ppo_options.py](../../tests/test_ppo_options.py)
**Tests:** [../training/ppo.md](../training/ppo.md) (`PPOConfig.target_kl`, `PPOTrainer._update`, `_batch_kl`, `update_extras`), [../training/reinforce.md](../training/reinforce.md) (`RLConfig.lr_schedule`, `lr_min`, `lr_horizon`, `lr_lesson_decay`, `__post_init__`, `scheduled_learning_rate`, `ReinforceTrainer.step_epoch`, `_record_iteration`, `_promotion_epoch`)

## Purpose

Release 0.12.0 added two options to the policy-gradient trainers, both off by default: PPO stops its update passes once the policy has drifted past a target KL, and the policy step size can follow a schedule. The release's first rule is that a run with the defaults is bit-identical to the run before. These tests hold that rule with stored fingerprints of the weights, computed on the untouched code before the options were written, and check the options themselves: the schedule formulas at a few epochs, the promotion that restarts the lesson clock, the early stop on a batch built to blow the KL, and the error on a misspelt schedule.

## Concepts you need

**A genome hash.** `trainer.policy.genome()` is every weight and bias as one float64 array; `hashlib.sha256(array.tobytes())` fingerprints every bit of it. Two runs with the same fingerprint took the same arithmetic in the same order. The three constants at the top of the file (`PPO_UPDATE_HASH`, `REINFORCE_EPOCH_HASH`, `PPO_EPOCH_HASH`) were computed by running the same fixtures on the code at the start of the release, before `target_kl` or any schedule field existed. If one of these tests fails after a change, the change altered the numerics of a default run, which the release does not allow unless the task said so.

**The fake batch.** `fake_episodes()` builds three trajectories of 40, 41 and 42 random states (`VECTOR_SIZE` wide), actions and rewards from `numpy.random.default_rng(0)`, in the dictionary shape `_collect` returns. No game is played, so `_update` can be fingerprinted in milliseconds. `CONFIG` is a 40 x 40 arena with an 8-unit hidden layer; `TINY` is the same with `max_days=1`, for the tests that play one real game.

**The k3 estimator.** `mean(exp(log r) - 1 - log r)` with `r` the new-over-old probability ratio of each action taken: zero when nothing moved, positive otherwise, never negative. See [../training/ppo.md](../training/ppo.md).

**Running it.** `python -m pytest tests/test_ppo_options.py -q`. About a second; three one-day games on a tiny arena are the only simulation.

## Walkthrough

### `test_default_ppo_update_reproduces_the_stored_genome_hash()`

A `PPOTrainer` on `CONFIG` with `PPOConfig(seed=0, minibatch_size=32)` (small minibatches, so each pass makes several steps) runs `_update` on the fake batch. The genome hash equals `PPO_UPDATE_HASH`. `update_extras` says `kl` is `NaN`, `update_epochs` is 4 and `early_stopped` is `False`.

### `test_constant_schedule_leaves_one_epoch_bit_identical()`

A `ReinforceTrainer` on `TINY` with one episode, no validation and no showcase runs one `step_epoch`: the hash equals `REINFORCE_EPOCH_HASH`, both Adam optimisers still hold the configured rates (the constant schedule never assigns them), and the record's `extra["learning_rate"]` is the configured rate. The same for a `PPOTrainer`, against `PPO_EPOCH_HASH`.

### `test_schedule_formulas_at_a_few_epochs()`

`scheduled_learning_rate` against the formulas: linear from `1e-3` to `1e-4` over 10 epochs at epochs 0, 5, 10 and 50 (clamped on the floor past the horizon); cosine over the same horizon at 0, 2, 5 and 10; a linear schedule with no horizon reaching half its rate at epoch 10 of 20; lesson decay `0.1` at epoch 3 (`exp(-0.3)`) and at epoch 7 after a promotion at 5 (`exp(-0.2)`); constant at any epoch.

### `test_lesson_decay_matched_per_game_doubles_with_the_batch()`

Added 2026-12-21 for the decay-matched cell S128g (designs/LR_DECAY_PER_GAME.md under docs/research/program). It documents the arithmetic of the lesson schedule: the rate is a function of iterations, so the decay per training game is `d / G` with `G` the games per update. At 128, 1,280 and 25,600 training games into a lesson, `d = 0.010` at 128 games per update gives the same rate as `d = 0.005` at 64, and the withdrawn `d = 0.0025` gives a quarter of the log-decay. It also pins that the `lesson` schedule ignores `lr_min`: at epoch 1,000 with `lr_min = 5e-4` the rate is still `exp(-5)` of the base. The arithmetic part cannot catch a trainer whose clock counted games; the next test does.

### `test_lesson_clock_counts_iterations_not_games()`

Two `ReinforceTrainer`s on `TINY`, at 1 and 2 games per update, with `lr_lesson_decay = 0.5` and no validation, each run two real `step_epoch`s. Both record `exp(-0.5)` of the base rate at the second iteration. A clock that counted games would give the 2-game trainer `exp(-1.0)` there and fail.

### `test_scheduled_epoch_sets_both_optimisers_by_the_same_factor()`

A linear schedule to a floor of 0, with `epochs` set to 20 and `epoch` to 10 before one `step_epoch`: the policy optimiser's rate is half of `learning_rate`, the value optimiser's half of `value_learning_rate`, and the record logs the policy rate.

### `PromotingCurriculum` and `test_promotion_resets_the_lesson_clock()`

`PromotingCurriculum` is a stand-in with the handful of attributes `_record_iteration` reads (`stage`, `opponents`, `last_judged`, `pending_confirmation`, `last_promotion_forced`, `stage_spec.name`, `describe()`) and an `observe` that always promotes. The trainer is built without a curriculum (the constructor sizes a real one's config) and the fake is assigned afterwards. With `epoch` at 7 and no promotion yet the lesson rate is `exp(-3.5)` of the base. One `_record_iteration` promotes and sets `_promotion_epoch` to 7; the rate at epoch 7 is the base again and at epoch 9 it is `exp(-1.0)` of it.

### `test_target_kl_stops_early_and_logs_the_extras()`

`PPOConfig(learning_rate=0.5, target_kl=1e-6, update_epochs=4)`, a step size five hundred times the default, on the fake batch: `early_stopped` is `True`, `update_epochs` is 1, `kl` exceeds the target. The same settings through a real `step_epoch` on `TINY` land the three fields in `learning_history[-1].extra`. A `target_kl` of 10 that nothing reaches runs all four passes, measures a KL in `[0, 10)` and does not stop.

### `test_invalid_schedule_name_raises()`

`RLConfig(lr_schedule="linaer")` and `PPOConfig(lr_schedule="step")` both raise `ValueError` at construction.

## Gotchas

- **The hashes are tied to the fixtures.** Changing `CONFIG`, `TINY`, the fake batch's generator or the trainer settings in these tests changes the hashes, and the new ones would have to be recomputed on code known to match the pre-0.12.0 numerics, not on the current tree.
- **They are also tied to the platform's arithmetic.** numpy's float64 operations are deterministic on one machine; a different BLAS or CPU could in principle round differently. If the suite moves machines and only these tests fail, with every other PPO test passing, compare the genomes to a few decimals before concluding the code changed.
- **`PromotingCurriculum` is not a `Curriculum`.** It satisfies `_record_iteration` and nothing else; `_apply_curriculum` or `_collect` would fail on it, which is why the test calls `_record_iteration` directly rather than `step_epoch`.
- The early-stop test relies on `learning_rate=0.5` moving the policy far in one pass. It does, by orders of magnitude over `1e-6`; a much tighter clip or a much smaller batch would not change that.
