# `test_instrumentation.py`

**Source:** [tests/test_instrumentation.py](../../tests/test_instrumentation.py)
**Tests:** [../training/reinforce.md](../training/reinforce.md) (`RLConfig.instrument`, `_clip`, `_note_gradient`, `_finish_diagnostics`, `explained_variance`), [../training/ppo.md](../training/ppo.md) (the diagnostics in `_update`)
**Plan it implements:** [INSTRUMENTATION_PLAN.md](../research/program/designs/INSTRUMENTATION_PLAN.md)

## Purpose

The trainers can record extra numbers about every update (gradient lengths, clip fraction, KL, entropy, step sizes) when `RLConfig.instrument` is `"basic"` or `"full"`. A measurement is only useful if taking it does not alter what it measures. These tests show that recording changes nothing about training, that the default records nothing, that saved checkpoints are the same, and that the recorded numbers are the right arithmetic.

## Concepts you need

**Bit-identical.** Two runs are bit-identical when every float in the networks, the optimiser memory and the random generator's state has the same bytes. One extra random draw, or a sum done in a different order, would break this, so it is a strict test of "reading only".

**Pre-change hashes.** `PPO_UPDATE_HASH` and `PPO_EPOCH_HASH` are imported from `tests/test_ppo_options.py`. They were computed before diagnostics existed, so passing them at `"off"` compares the new code with the old code.

## Walkthrough

### Helpers
`run(level, epochs, **overrides)` trains a short seeded PPO run on the one-day arena. `plain_rows` returns the learning rows without clock fields (`seconds`, `cumulative_seconds`, `memory_mb`) and without `extra_diag_*`. `state_of` gathers everything training can change: both networks, the champion, Adam's first and second moments, the random generator state and the entropies per iteration.

### Tests
- `test_default_is_off_and_rows_carry_no_diagnostics`: the default is `"off"` and a row has no diagnostic column.
- `test_unknown_level_is_rejected`: a misspelt level raises `ValueError`.
- `test_off_reproduces_the_pre_change_hashes`: the old genome hashes still come out at `"off"`.
- `test_diagnostics_do_not_change_training` (three variants: plain, with `target_kl`, with the lesson schedule): `off`, `basic` and `full` end with equal state and equal rows. The `target_kl` variant makes the existing KL path and the new per-pass KL meet.
- `test_reinforce_diagnostics_do_not_change_training`: the same for REINFORCE.
- `test_columns_by_level`: the columns each level adds, one KL per completed pass, ranges of the shares.
- `test_rates_recorded_are_the_applied_rates`: logged rates equal the lesson schedule's output for both optimisers.
- `test_gradient_logging_arithmetic_and_clip_share`: hand-built gradients of length 5 and 10 are logged as such; `_clip` returns what it always returned; unnamed calls and level `"off"` log nothing.
- `test_clip_fraction_and_kl_against_a_hand_computed_update`: with a learning rate of 0 the policy never moves, so clip fraction and KL are 0; with a huge rate both are positive.
- `test_explained_variance`: 1 for a perfect critic, 0 for the mean, NaN for a constant target.
- `test_step_ratio_matches_the_genome_difference`: the recorded step norm equals the genome difference.
- `test_saved_policy_is_identical_with_diagnostics_on_or_off`: the policy and champion files hold the same bytes at `"off"` and `"full"`, contain no diagnostic key, and a reloaded policy gives the same logits.
- `test_overhead_report`: skipped unless `HG_OVERHEAD=1` (`HG_OVERHEAD_REPS` sets the repetitions, default 5). It times four iterations per level, interleaved, prints median and range, and asserts only that `"full"` is under twice `"off"`.

## How to run it

```bash
nice -n 10 python -m pytest tests/test_instrumentation.py -q
HG_OVERHEAD=1 nice -n 10 python -m pytest tests/test_instrumentation.py -s -k overhead
```

## Gotchas

- The overhead run uses the one-day arena where games are cheap, so the update is a larger share of an iteration than in a real run; the relative overhead there is an upper estimate.
- The equivalence tests run on one worker. They do not cover the multi-process pool, whose episode order is fixed by the existing golden tests and which the diagnostics do not touch (they run only in the parent process).
