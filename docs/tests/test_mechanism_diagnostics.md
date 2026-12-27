# tests/test_mechanism_diagnostics.py

## Purpose

Proves the `"mechanism"` diagnostic level (`RLConfig.instrument`) does two things: it observes without changing training, and the numbers it records are right. It adds PPO importance-ratio summaries, effective sample size, gradient and step cosines and optimiser-step counters for experiment 6G. See [../training/reinforce.md](../training/reinforce.md) and [../training/ppo.md](../training/ppo.md).

## Concepts

- **Importance ratio**: `pi_new(a|s) / pi_old(a|s)`, the quantity PPO clips.
- **Effective sample size (Kish)**: `(sum w)^2 / (n * sum w^2)` for weights `w`; 1 means equal weights.
- **Cosine**: `a.b / (|a||b|)`, the angle between two directions; 1 same, 0 unrelated, -1 opposite.

## Walkthrough

- `numpy_softmax`: a softmax written in the test so it does not borrow the code under test.
- `test_mechanism_observes_without_perturbing`: a three-epoch seeded run at `full` and at `mechanism`; networks, Adam memory, random stream and plain rows are equal, the `mechanism` row has exactly the columns in `NEW_COLUMNS` more, and every column `full` wrote has the same value.
- `test_older_levels_gain_no_columns`: off, basic and full carry none of the new columns.
- `test_ratio_summary_and_ess_match_a_hand_computation`: one minibatch per pass, so the weights at the start of each pass (snapshotted by a spy on the policy optimiser's `step`) rebuild every pass's ratios in plain numpy; mean, sd, min, max, five quantiles and both effective sample sizes must match. Pass 1 must be exactly 1. The `ratio_end` columns are checked the same way against the final weights.
- `capture_updates`: a spy on `_update` and `_clip` that logs each update's pre-clip gradients and weights before and after.
- `test_successive_gradient_cosine_and_counters_by_hand`: the cosine of summed gradients of consecutive updates equals a manual dot product; Adam steps equal the number of `_clip` calls and the optimiser's own `t`.
- `test_round_cosine_between_two_rounds_by_hand`: with two rounds, the displacement cosine and the round-2 gradient cosine match manual values.
- `test_cosine_edge_cases`: NaN without a predecessor, with different sizes or with a zero vector; plus +1 and -1.

## Gotchas

- Ratios are those the minibatches saw while the policy moved (pooled over passes), not an end-of-update whole-batch ratio; the `diag_ratio_end_*` columns are that.
- Run with `MPLBACKEND=Agg`; the file plays a few short real games, so it takes a minute or two.
