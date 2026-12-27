# Diagnostics extension plan (experiment 6G)

## Choice: a new level, not a flag

`RLConfig.instrument` gains a fourth value, `"mechanism"`, a superset of `"full"`. A level was chosen over a separate
flag because the three existing levels already form one ordered ladder (each adds to the one before), because every
existing check of the form `instrument != "off"` stays true for the new level without edits, and because a single
string in `config.json` states what a run recorded. The three older levels are untouched: their code paths gain no
branch that runs for them, so their rows are byte-identical. Nothing draws from any RNG and no computation order changes.

## Columns added (all `extra_diag_*`, scalar)

| Column | Meaning |
| --- | --- |
| `ratio_mean, ratio_sd, ratio_min, ratio_max, ratio_q01/05/50/95/99` | pi_new/pi_old over every minibatch row of every pass of the update (pooled; mixes pass 1, near 1, with later drift) |
| `ratio_end_mean/sd/min/max/q01/05/50/95/99`, `ratio_end_ess_fraction` | the same over the whole batch at the final weights; use these to compare end-of-update drift across arms |
| `ess_fraction`, `ess_fraction_last_pass` | Kish effective sample size of those ratios over n, pooled and for the last pass |
| `grad_cosine_prev_policy/value` | cosine between this update's summed pre-clip gradient and the previous update's (NaN for the first, or after the network grew) |
| `round_step_cosine_policy/value` | only with `updates_per_iteration` > 1: cosine between round 1 and round 2 weight displacements |
| `adam_steps_policy/value` | cumulative Adam steps taken by the run so far (TD-086) |
| `minibatch_passes_policy/value` | optimiser steps (minibatches) in this update (TD-086) |

With two rounds the plain names hold the last round and `_r1`, `_r2` hold each round (existing merge rule).

## Proof obligations

1. Golden and arena-equivalence tests unchanged; fingerprint tests in `tests/test_updates_per_iteration.py` unchanged.
2. `tests/test_mechanism_diagnostics.py`: state and rows at `"mechanism"` equal `"full"` except the added columns.
3. Each quantity against an independent plain-numpy hand computation; a mutation check on one formula.
4. Overhead against `"full"`, interleaved repetitions.

Every column this plan adds (ratio, `ratio_end`, ESS, cosine and counter columns) is an exploratory diagnostic, never a confirmatory outcome. In one-update arms `grad_cosine_prev_*` compares across iterations.
With two rounds the plain and `_r2` values compare within an iteration and `_r1` across iterations.
`round_step_cosine_*` compares Adam weight displacements, and momentum carries over between rounds.

## Overhead measurement (obligation 4)

`"mechanism"` against `"full"`, n = 9 interleaved pairs, 3 iterations each after one warm-up, 24 games per update on
the tiny test arena. Paired mechanism/full ratio: wall median 0.91 (range 0.51 to 1.41; medians 1.59 s against
1.60 s), CPU median 0.83 (range 0.66 to 1.46). No overhead was detectable, but the machine's load average was about
90 to 140, so an overhead of tens of percent would be hidden. The measurement predates the end-of-update columns
(one more forward pass per update). **A re-measure on a quiet machine is due before the 6G freeze.**

**Unequal overhead across 6G arms.** The cost is not the same in every arm: flattening and summing gradients grows with the
number of minibatches (E2, E8 and the 128-game arms), the end-of-update forward pass grows with batch size, and U2g pays it
twice per iteration. The time outcome O4 could therefore favour lighter arms for a reason unrelated to learning. Before
the 6G freeze the overhead is re-measured on a quiet machine for each arm's configuration (interleaved, the same seeds, at
least 5 repeats per arm). If the overhead differs between arms by more than 2 percent of iteration time, O4 is reported as
confounded and a separate timing benchmark at the default level supplies the efficiency comparison. The rule is in the
6G design (EXP6G_MECHANISM_DESIGN.md, section 8, "Diagnostic overhead by arm"), which also records the switch of every 6G
run, arms and references alike, to the `mechanism` level.
