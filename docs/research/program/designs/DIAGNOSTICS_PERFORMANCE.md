# Cost of the `mechanism` diagnostics: findings and plan

Debt item TD-092. Written 2026-12-28 after the owner's decision to investigate the cost in a separate lane. This is an
analysis and a plan. No source code was changed, and nothing here applies to experiment 6G while it runs.

## The problem

`RLConfig.instrument="mechanism"` records, for every PPO update, how far the policy moved and how the gradients
behaved. A "diagnostic" is a number that is written down but never used by the learning itself. Gate 4 of
[EXP6G_MECHANISM_DESIGN.md](EXP6G_MECHANISM_DESIGN.md) measured its cost: 21 to 25% of an off-level iteration, 5
off/mechanism pairs per arm, on a machine that was not quiet.

## What the stored gate 4 runs add

Re-read from the 40 gate 4 runs (`results/gate4/`, git-ignored; 300 paired iterations per arm, all on the first lesson,
`survive`). "Decisions" are learner decisions, which are the rows the update trains on. Iterations within one run are
not independent, so these medians carry no interval.

| Arm | Median decisions per iteration | Median extra seconds per iteration | Extra microseconds per decision |
| --- | --- | --- | --- |
| h_ref64 | 31,149 | 0.345 | 13.1 |
| h_ref128 | 65,462 | 0.719 | 13.1 |
| h_ref128g | 63,549 | 0.738 | 13.7 |
| h_u2g | 69,143 | 0.962 | 14.5 |

The extra time grows with the number of rows. It is close to 13 microseconds per decision in the three one-update arms.
The U2g figure is higher, probably because of its two updates per iteration (so twice the per-update work that does not depend on rows).

## Every extra computation at level `mechanism`

N is the number of rows in one update. M is the number of minibatch steps (four passes times N/256). P is the number of
network weights. All of it runs in the main process. Episode collection and validation do not read `instrument`.

| # | Where | Extra work against `off` | Cost order | What can be done | Information lost if done |
| --- | --- | --- | --- | --- | --- |
| 1 | `_update`, after each of 4 passes | `_batch_kl`: policy forward over all N rows, softmax, log (`diag_kl_by_pass`) | 4 forwards of N | Sample every k-th iteration. It cannot be rebuilt from minibatch numbers. | Sampling: per-pass KL for skipped updates. The 6G KL trigger reads the last entry. |
| 2 | `_update`, end | `_batch_log_ratio` again for `diag_ratio_end_*` | 1 forward of N | Reuse the log ratio of the last pass in row 1. The weights are the same. | None |
| 3 | `_update`, end | Policy forward for `diag_entropy_after` | 1 forward of N | Reuse the same forward's logits. | None |
| 4 | `_update`, end | Value forward for `diag_explained_variance_after` | 1 value forward of N | Keep, or sample. The next iteration has new rows, so nothing can be reused. | Sampling only |
| 5 | `_update`, start | `_batch_entropy(old_logits)` | softmax of N | Already reuses the logits. Could reuse the probabilities too. | None |
| 6 | `_update`, minibatch loop | Clip count, KL sum, `rows_seen` | O(N) per pass | Little to gain | n/a |
| 7 | `_update`, minibatch loop | Keep a reference to each ratio array | memory, 4N numbers | Nothing to gain in time | n/a |
| 8 | `ratio_summary`, `describe_ratios`, `kish_fraction` | Join 4N ratios, mean, sd, min, max, five `np.quantile` calls, two effective sample sizes; then the same on N end ratios | sorting work on 4N and N | One `np.quantile` call with five levels per vector | None |
| 9 | `_note_gradient`, every `_clip` (2M calls) | Per-layer and global gradient lengths; at `mechanism` also a flattened copy of the gradient added to a running sum | O(M P) | Add in place into one buffer; share the squared sums with `_clip` | None, if the sum order is kept |
| 10 | `step_epoch` / `_finish_diagnostics` | Copies of both networks, step norms, Adam second moments, two cosines, `flat_weights` | O(P) once per update | Nothing worth doing | n/a |
| 11 | Before the passes | Join the critic's predictions; explained variance | O(N) | Nothing worth doing | n/a |
| 12 | `merge_round_diagnostics` (U2g only) | Copy every column once per round | trivial | Nothing | n/a |

Rows and files. About 3.1 KB more per learning row (4.0 KB against 0.9 KB; 10.8 KB for U2g, which keeps each round's
columns). The rows stay in memory and `learning.json` is written once, when a variant ends (`runs.save_run`). A
checkpoint is written only on a suspend or when asked for. Neither is inside the per-iteration `seconds` that gate 4
timed. There is no per-iteration JSON or CSV write to buffer.

## Profile

2026-12-28. Seed 43, 20 iterations (all `survive`), the manifest's thread variables and 6 workers, configurations
h_ref64 and h_ref128, `off` and `mechanism`, one run each. Each run was under cProfile plus wall-clock timers around
the sections in the main process. Raw profiles, timers and the driver are in `results/diagperf/` (git-ignored).

Limits. One run per cell, so no interval. The machine was not quiet (load average 2.0 to 4.6 before the runs; the h_ref128 pair was unequal, 4.4 for mechanism against 2.0 for off). cProfile itself also perturbs the timings. The
h_ref64 `off` run was taken about three hours before its partner. A first h_ref64 `mechanism` run is set aside
(`results/diagperf/contaminated/`): another lane's tests ran beside it, the load average reached 127 and iterations took
up to 35 s. Within each pair the 20 learning rows (without clock, memory and `extra_diag_*`) and the champion file were
identical.

Milliseconds per iteration, `mechanism` minus `off` (sections that exist only at `mechanism`, or the added part):

| Where (function) | Row in the list above | h_ref64 | h_ref128 |
| --- | --- | --- | --- |
| Per-pass KL forwards (`_batch_log_ratio`, 4 of its 5 calls) | 1 | 111 | 217 |
| End-ratio forward (`_batch_log_ratio`, the 5th call) | 2 | 28 | 54 |
| Entropy-after forward (`MLP.forward` in `_update`) | 3 | 27 | 48 |
| Value-after forward (`MLP.forward` in `_update`) | 4 | 8 | 22 |
| `_note_gradient` (inside `_clip`) | 9 | 21 | 43 |
| `_batch_entropy`, before and after | 5 | 11 | 21 |
| `ratio_summary` and the end `describe_ratios` | 8 | 10 | 20 |
| `_finish_diagnostics` | 10 | 1 | 1 |
| Sum of the sections | | 217 | 426 |
| Measured `step_epoch` difference | | 296 | 514 |
| Not attributed | | 79 | 88 |

The `step_epoch` differences are 17.1 and 13.6 microseconds per decision, against 13 in gate 4. The sections explain 73%
and 83% of them. The rest sits in code that is identical at both levels (episode collection, the pre-update value
forwards, `backward`), whose timers moved by about 60 ms per iteration in either direction between runs. That is run-to-run
noise or a side effect of the extra work; these runs cannot tell which.

The main result: **about three quarters of the attributed cost is extra full-batch policy forward passes** (rows 1 to 3:
166 and 319 ms). Cosines, weight copies and Adam statistics cost about 1 ms.

## Candidate optimisations, ranked

Ranked by expected saving per unit of risk. Savings are the h_ref64 / h_ref128 section times above, in milliseconds per
iteration. They are upper bounds read from the profile. None has been implemented or timed. An "off iteration" is about
1,530 ms (h_ref64) and 2,690 ms (h_ref128) in the profiled runs.

| Rank | Change | Saves up to | Risk to learning | Risk to information |
| --- | --- | --- | --- | --- |
| 1 | One final-weights policy forward instead of three: keep the last pass's log ratio and logits and use them for `diag_ratio_end_*` and `diag_entropy_after` (rows 2, 3) | 55 / 102 (about 4% of an off iteration) | None expected: reading only, no random draws | None expected: same weights, same rows, same function, so bit-identical; verify |
| 2 | `_note_gradient`: add into a preallocated buffer in place; compute each layer's squared sum once and give it to `_clip` (row 9) | 21 / 43 | Touches `_clip`, which is on the learning path. The clip norm must stay bit-identical. | None if the summation order is kept |
| 3 | A forward pass for inference that does not keep the backpropagation cache, possibly in blocks of rows (rows 1 to 4) | unmeasured | Changes code every policy call uses, unless it is a separate method | Blocks can change the last bits of a matrix product. Then it fails numerical validation. |
| 4 | One `np.quantile` call for the five levels; reuse probabilities for the entropy (rows 5, 8) | under 21 / 41 | None | None expected; verify |
| 5 | Keep the last pass's KL every update; record the earlier passes every k-th update (row 1) | about 83 / 163 at large k | None | Loses the earlier entries of `diag_kl_by_pass` on skipped updates, which the epoch-arm and freshness analyses use |
| 6 | All diagnostic columns every k-th update | most of the cost, at large k | None | See below |

Ranks 1, 2 and 4 keep every column. Together they are at most about 97 / 186 ms, roughly a third of the measured
overhead. The overhead would fall from about 19% to about 12 or 13% of an off iteration in these runs. That would not remove
the O4 problem. Getting far below that needs rank 3 to work, or less information (ranks 5 and 6).

Not recommended: float32 diagnostics, or estimating KL or entropy from the minibatch numbers. Both change what the
column means.

## Sampling less often

Writing the columns only every k-th iteration would divide most of the cost by k. It is ranked last on purpose.

- The 6G KL trigger takes a median over all updates of each reference run. A sample changes that statistic.
- `diag_adam_steps_*` is cumulative. It must still be counted on skipped updates.
- `diag_grad_cosine_prev_*` compares an update with the one before. A sampled run must record the previous update too,
  or the column changes meaning.
- A new setting changes the settings hash and the shape of the rows. It would be a new, registered choice for a later
  experiment, not an optimisation.

## Lessons and training stage: not measured

Everything above is the first lesson. Later lessons have opponents and longer games, and the network and the action mask
change. The diagnostic cost should follow the number of rows, and collection cost per row will differ, so the share of
an iteration may move either way. This is a hypothesis.

To measure it, after 6G stage 1 ends and on a quiet machine:

1. Take late checkpoints from a finished or suspended run that is not part of a running campaign. 6G writes a
   checkpoint only on a suspend, so either keep one on purpose or run a short seed-43 run with `--checkpoint-every`
   and stop it on the lessons of interest.
2. Copy the checkpoint. Run a fixed few iterations from it under the per-section timers, at one fixed level. To compare
   `off` and `mechanism` from the same state, load the trainer state directly; `instrument` is part of the settings
   hash, so the runner's resume refuses the switch.
3. At least 5 pairs per lesson, order alternated, 210 s apart, rows without clock and `extra_diag_*` columns compared.
4. Report extra seconds, extra microseconds per row and the ratio, per lesson.

## Adoption gate

The owner's three requirements of 2026-12-28, for each change separately:

1. **Numerical validation.** With the change and without it, same seed and same thread variables, at `mechanism`, for
   every arm: learning rows (every column except clock and memory, diagnostic columns included), final policy and value
   weights, champion SHA-256, `results.csv` without time columns, and the random generator state are identical. A column
   that cannot be bit-identical (a different summation order) needs its difference stated and accepted before adoption,
   and is not adopted as a "pure" optimisation. Also compare a resumed run with an uninterrupted one.
2. **Independent review** by someone who did not write the change.
3. **Before-and-after performance measurement**: paired runs as in gate 4, at least 5 pairs per arm, quiet machine,
   mean ratio with a 95% interval.

And one rule above these. No change reaches experiment 6G mid-campaign, and no change differs between its arms. 6G's
code is frozen with its hashes. An adopted change applies from the next experiment, to all its arms, and its timing is
not pooled with 6G's.
