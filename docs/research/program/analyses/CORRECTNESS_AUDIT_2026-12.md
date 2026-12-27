# Correctness audit, 2026-12: optimiser, imitation legal mask, orthogonal initialiser

## Purpose

To check, as a condition of scientific validity, that the optimiser arithmetic is right, to measure what the unmasked
imitation loss does (TD-083), and to confirm that no recorded run used the orthogonal initialiser that was fixed in
commit 07ac5d8. No training code was changed.

## 1. Optimiser

Method: `tests/test_optimizer_reference.py` compares `Adam`, `_clip` and `scheduled_learning_rate` with hand
arithmetic and with PyTorch 2.5.1. Result: 27 of 27 tests pass, none marked as an expected failure.

- Adam adds epsilon after the square root (the paper's Algorithm 1 and PyTorch). Moments and step count agree with
  `torch.optim.Adam` over 1 to 3 steps; weights and bias agree over 50 steps.
- Global-norm clipping divides by `norm + 1e-12`; PyTorch divides by `norm + 1e-6`. The relative difference is about
  `1e-6 / norm` and is treated as harmless.
- The constant, linear, cosine and lesson schedules give the documented values.
- State: loading a genome leaves `m`, `v`, `t` as they were; a warm start builds a fresh Adam (`t = 0`); `deepcopy`
  copies state and network; widening keeps `t`. Moments are not reset at a lesson promotion (already TD-082).

## 2. Imitation and the legal-action mask (TD-083), exploratory

What the code does: the imitation loss and accuracy use a softmax over the whole menu. At play time the legality mask
is applied only when `neural.legal_mask` is on (or a brain is told to), and it is off by default.

Method: default arena, seeds 1, 2 and 3, 12 voting-teacher games, 30 epochs, 38,816 to 41,890 training and 9,704 to
10,473 held-out decisions. A second student was trained from the same initial weights with the mask inside the loss
(its batch order differs). Every held-out state had at least one illegal action.

| Measure (held-out, range over 3 seeds) | Unmasked loss (current) | Masked loss |
| --- | --- | --- |
| Probability on illegal actions, no mask | 0.0026 to 0.0041 | 0.45 to 0.51 |
| Top choice is illegal, no mask | 0.05 to 0.21 percent | 47 to 55 percent |
| Accuracy, no mask | 0.81 | 0.39 to 0.45 |
| Accuracy, mask on | 0.81 | 0.81 |

Teacher labels were illegal in 0.02 to 0.04 percent of training decisions. On seed 1 only, six greedy games without a
mask gave mean survival of 158 ticks (unmasked loss) and 134 (masked loss), with no wins for either; too small to rank
them.

Reading (exploratory, 3 seeds): the teacher rarely picks an illegal action, which is a likely reason the unmasked loss
leaves little probability on them. In these 3 seeds the masked-loss student matched accuracy with the mask on, and put
0.45 to 0.51 of its probability on illegal actions without it. The effect on game results was not established.

The measurement script is not committed; the table was produced by a one-off script during the audit, and its output is
summarised here.

## 3. Which recorded results involve imitation

`results/` holds 109 comparison configs with an imitation variant and 182 warm-started variants; `docs/results/` holds
102 and 161 (copies of the same experiments are counted in both). Families include the reward ablations, damage, kill,
placement, Pareto, schedule and frontier grids, the Gamemaker grid, growth, sizes, initializers and the full-methods and
lessons-methods runs. Findings that rest partly on imitation or warm starts include F-001, F-002, F-004, F-005, F-007,
F-008, F-011, F-015, F-021, F-028, F-047, F-049 to F-055, F-062, F-063, F-067 and F-073. This list comes from a keyword
search of `FINDINGS.md` and is not a claim-by-claim review.

`neural.legal_mask` is true only in the `legal_on_*` runs (F-059, F-060), which are cold PPO with no imitation. So in
every config scanned, imitation and its warm starts were trained and played without the mask. Because these runs trained
and played without the mask, we expect no recorded finding to be biased by the unmasked loss; this was not tested or
reviewed claim by claim. The size of any effect on play was not measured beyond the table above, so its
direction is not determined.

## 4. Orthogonal initialiser

Method: every `*.json` file with "config" in its name was parsed and every `initializer` value collected.

| Path | Files | xavier_uniform | he_uniform | zeros | orthogonal |
| --- | --- | --- | --- | --- | --- |
| `results/` (local, not committed) | 1,485 | 1,480 | 3 | 2 | 0 |
| `docs/results/` | 159 | 159 | 0 | 0 | 0 |

A text search of `results/` found no "orthogonal". `experiments/manifests/` sets no initializer key, so those runs take
the default, `xavier_uniform`.

## Recommendations

1. Leave the imitation loss as it is for current work.
2. If a future experiment warm-starts a `legal_mask` run, consider a masked-loss option then, off by default, with its
   own review, since it changes a scientific baseline.
3. Keep the reference tests in the suite.
