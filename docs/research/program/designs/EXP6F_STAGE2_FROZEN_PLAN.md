# Experiment 6F stage 2: the frozen plan

Authorised by the owner on 2026-12-25 (RESEARCH_DECISIONS.md). This page states the plan in plain words. The manifest
and the analysis script are the exact record; the design it extends is EXP6F_DESIGN.md.

- Manifest: `experiments/manifests/exp6f_stage2.yaml`, sha256: db6452754c9f24d43c03d5c5d6a1f041caf493f9ea7f13365278191b1e668370
- Analysis script: `docs/research/program/analyses/scripts/exp6f_stage2/analysis.py`, sha256: a150936ff023de49e8efbcb0cb80717c83a50dd3f50e2f6166624ac9e7d4634c
- Sleep tooling: `docs/research/program/analyses/scripts/exp6f_stage2/sleep_adjust_stage2.py`, sha256: 2baeb9d40c355952f556d5bfdee76b9a35523057587a9597ca560f1c3dd0fd10
- Tests: `tests/test_exp6f_stage2_analysis.py`, sha256: 6341859b6e57ccb3b66dbf8b01cdcf9ee66139943047e2bd76d3d88a386ff007
- Frozen stage 1 dependencies, unchanged: `analyses/scripts/exp6f/analysis.py` sha256 cb516d2ede2ad75221bec5adb37b5e51d72fcbf1bd64116d6f2517b8891c78d5; `analyses/scripts/exp6f/sleep_adjust.py` sha256 96607c58d45db0a423fb42895e7a7e34c100ab7ee073be934d6d065420a95f25.
- Source provenance: the simulator and trainer code are those of commit a06797a (version 0.12.3); `git diff a06797a -- hunger_games experiments/orchestrate.py pyproject.toml` is empty at freeze. Each run folder records the commit it ran from. This plan's own hash is recorded in `RESEARCH_DECISIONS.md` and the stage 2 log, since a file cannot contain its own hash.
- Code under test: 0.12.3, unchanged since stage 1.

## What is run

Twelve cells, one at a time. Each is a cold PPO learner on the combat lessons, 150 + 3,000 iterations, until-win 0.5,
window 5, lesson patience 1000, entropy 0.001, retention 5, discount 0.995, six workers: the stage 1 `f_s128` settings.

- `g_s128g_s39` to `g_s128g_s46` (S128g): 128 training games per update, lesson schedule, decay 0.010 (the S128 decay
  is 0.005). Eight seeds, 39 to 46, the stage 1 seed set S4.
- `g_ref128_s*`: four stage 1 S128 cells rerun with the identical `f_s128` configuration (decay 0.005), for timing
  calibration, machine drift and a determinism check. They are not independent replications and never enter a contrast.

## Reference selection and order

Two reference seeds come from the early stage 1 blocks (45, 43, 44, 39) and two from the late blocks (46, 41, 40, 42).
The run order of all twelve cells comes from the same generator.

```python
rng = numpy.random.default_rng(20261225)
early = [45, 43, 44, 39]
late = [46, 41, 40, 42]
ref = list(rng.choice(early, 2, replace=False)) + list(rng.choice(late, 2, replace=False))
cells = [("g_s128g", s) for s in range(39, 47)] + [("g_ref128", s) for s in ref]
order = rng.permutation(len(cells))
```

Drawn reference seeds: 39 and 44 (early), 40 and 42 (late). Run order: g_ref128_s42, g_ref128_s39, g_s128g_s43,
g_s128g_s39, g_ref128_s40, g_s128g_s44, g_s128g_s46, g_s128g_s40, g_ref128_s44, g_s128g_s45, g_s128g_s42, g_s128g_s41.

## Outcomes, horizons, censoring

O1 solo tournament wins of 75; O2 iterations (PPO updates) to the criterion; O3 environment interactions (learner
decisions) to the criterion; O4 hours to the criterion. Every run is read with the stage 1 functions, so the
definitions are the stage 1 ones. Runs that never reach the criterion are censored at the cap.

Stage 2 does its own capping, not the frozen `add_capped` (which is `min(value, tau)`): every run that did not reach the
criterion takes tau as its capped value with event 0, so a run that stops early without reaching the criterion cannot
look fast. Stage 1 values are unchanged by this rule because their censored totals are at least tau; the script asserts
it and refuses otherwise. The sensitivity horizons stay on stage 1's formula, `min(value, tau)`.

Horizons are fixed in advance at stage 1's primary values and are not recomputed: tau_2 = 2650 iterations,
tau_3 = 4.75209e7 interactions, tau_4 = 1.7205 h. Sensitivity horizons (stage 1's): tau_3 = 4.79615e7, tau_4 = 1.8195 h.
O3 and O4 are analysed as the log of the capped value (the log of a restricted geometric-mean ratio); O1 and O2 on the
raw scale, O2 capped at tau_2.

O4 sleep rule: the owner's 2026-12-22 rule applies to any stage 2 cell whose wall clock minus monotonic clock is over
60 s after a power-log check. The script takes the same correction tables as the stage 1 wrapper and also accepts
stage 1's `f_s64_s45` correction, so the S64 O4 value matches the stage 1 primary. With `--require-ledger` the script
refuses unless `f_s64_s45` is among the applied corrections; a run without it is labelled non-registered (first line of
`summary.md`, and a column in `contrasts.csv`). The stage 2 correction table is made by
`analyses/scripts/exp6f_stage2/sleep_adjust_stage2.py` (the frozen rule with the stage 2 ledger as input; covers the
`g_s128g_*` and `g_ref128_*` cells).

The registered analysis command (the tables come from `sleep_adjust.py` on the stage 1 ledger and
`sleep_adjust_stage2.py` on the stage 2 ledger; the verified list names only cells whose power-log check passed, and
must include `f_s64_s45`):

```bash
python3 -I docs/research/program/analyses/scripts/exp6f_stage2/analysis.py --results results --out results/exp6f_stage2_analysis \
  --require-ledger --corrections results/exp6f_analysis/sleep_adjust.csv results/exp6f_sleep_stage2.csv \
  --verified f_s64_s45 [other verified cells]
```

`results/exp6f_analysis/sleep_adjust.csv` is the stage 1 table already produced by the frozen `sleep_adjust.py`
(32 rows; only f_s64_s45 flagged). `results/exp6f_sleep_stage2.csv` is the output of
`python3 -I docs/research/program/analyses/scripts/exp6f_stage2/sleep_adjust_stage2.py --results results
--ledger results/exp6f_stage2.ledger.json --out results/exp6f_sleep_stage2.csv` after the last cell. The
`--verified` list is fixed and recorded in the stage 2 log before the analysis runs: `f_s64_s45`, plus any stage 2
cell whose wall-minus-monotonic gap exceeds 60 s and whose power-log check has passed.

## Contrasts and methods

Sign: positive favours S128g (more wins, fewer iterations, interactions or hours).

- Primary family (confirmatory): S128g minus S128 on O1 to O4, Holm over these 4 tests, alpha 0.05. O3 (sample
  efficiency, the penalty the intervention targets) is the primary outcome named in the write-up; it has no extra
  weight in the correction.
- Secondary family (confirmatory, secondary): S128g minus S64 on O1 to O4, Holm over its own 4 tests. It does not
  drive the stage-level reading.
- Exploratory (no verdicts, unadjusted): per-lesson durations, forced promotions, rate at promotion, rate per
  interaction, S128g against the four reference reruns.

Per contrast: paired over the 8 seeds (the seed is the block; the unit is a training run); difference per seed;
paired-t 95% interval with 7 df, unadjusted and labelled so; raw p and Holm p. Additional and labelled: a Bonferroni
interval (alpha/4, t with 7 df); the exact per-seed sign-flip p (smallest attainable 2/256 = 0.0078, below the first
Holm step 0.0125 for 4 tests); a seed-resampling bootstrap-t interval. The stage 1 S128 and S64 runs at the same seeds
are the comparison data; they are not independent evidence for these contrasts and are not pooled.

Drift: the median ratio of reference-rerun hours to their stage 1 hours is reported. O4 primary uses unadjusted hours;
a drift-adjusted O4 sensitivity scales the stage 1 S128 and S64 O4 values by that ratio. Applying the S128 ratio to
S64 is an assumption (the heading says so). The power-log check must pass on the reference cells before either ratio is
relied on.

## Families, error control and categories

Eight tests are labelled confirmatory: 4 primary, 4 secondary. Holm controls the familywise error within each family
only, so error across all 8 is not controlled at 0.05. Only the primary family drives the stage-level reading.

Margins: O1 5 wins, O2 250 iterations, O3 and O4 log 1.25. A category is assigned from the estimate `e`, the unadjusted
95% interval `[lo, hi]`, the Holm p `p_h` and the margin `m`, exactly as `category` in the frozen stage 1 script:

| Category | Rule | Meaning |
| --- | --- | --- |
| 1 practically meaningful improvement | `p_h < 0.05`, `lo > 0`, `e >= m`; sub-label "(meaningful at the lower bound)" when `lo >= m` | benefit |
| 2 improvement smaller than the threshold, and equivalent to within the margin | `p_h < 0.05`, `lo > 0`, `e < m`, `hi < m` | benefit, equivalence |
| 4b inconclusive on size | `p_h < 0.05`, `lo > 0`, `e < m`, `hi >= m` | inconclusive |
| 3 harm | `p_h < 0.05`, `hi < 0`; sub-label "(harm of at least the threshold)" when `hi <= -m`, "(and equivalent to within the margin)" when `-m < lo` | harm |
| 4a inconclusive | interval holds zero and `hi >= m`; or the interval excludes zero but Holm fails (with "(within the margin)" when `-m < lo` and `hi < m`) | inconclusive |
| 4c no meaningful improvement; harm not excluded | interval holds zero, `hi < m`, `lo <= -m` | inconclusive |
| 5 equivalence (negligible effect) | interval holds zero and lies inside `(-m, m)` | equivalence |

A contrast with no variation or no event is "not estimable", never category 5. 4a with the interval inside the margin is
inconclusive, not equivalence. Readings: non-zero established (category 1, 2, 3); beyond threshold established (only
through the sub-labels "meaningful at the lower bound" or "harm of at least the threshold"); equivalence only through
category 2, category 5 or the sub-label "(and equivalent to within the margin)"; inconclusive (4a, 4b, 4c); unsupported
(not estimable). At 8 seeds equivalence is not expected to be reachable on O2 to O4. Inconclusive is not equivalence.

## Determinism check

The reruns should equal stage 1 exactly on iterations, O1, O2 and O3, as the calibration rerun did. A mismatch on O1,
O2 or O3 in any reference pair stops the lead and goes to the owner. The stage 1 S128 and S64 controls are then no
longer verified reproducible, and the contrasts are not read as confirmatory until the owner decides. The script still
writes its outputs, but puts a banner on the first line of `summary.md`, adds a `determinism_ok` column to
`contrasts.csv` and prints the determinism section first. The drift ratio is computed only from pairs that match
exactly; if none match, the drift-adjusted O4 is skipped and the summary says so.

Reconciliation with EXP6F_STAGE2_DESIGN.md: its recommendation on the reruns (section 8, "Recommendation on the
reruns") says a mismatch is a finding to stop on. This plan adds the consequences above, and the frozen plan governs.

## Prospective criteria for recommending a fresh-seed confirmation

Seeds would be registered then; the owner approves. Recommend one if any holds: (a) the primary O3 contrast is non-zero
at Holm (category 1 or 3); (b) the primary O3 estimate is at least the margin in either direction while the interval is
inconclusive; (c) the primary O1 contrast is non-zero at Holm. Not recommended if primary O3 is category 5, or its
estimate is under half the margin and its interval excludes the margin in both directions. Otherwise a judgement,
stated with reasons. Precedence: recommend a confirmation if (a), (b) or (c) holds; any conflict with a
not-recommended condition is reported to the owner. The script computes the quantities; it does not decide.

## Budget ceiling and escalation

`max_hours` 33 elapsed machine-hours (the owner's ceiling); the dry-run estimate is 2.6 h a cell, 12 x 2.6 = 31.2 machine-hours; `max_hours_per_cell` 12;
`progress_timeout` 900 s; one cell at a time; one automatic retry; at least 5 GB free disk. If the elapsed hours
approach the ceiling, the lead stops and asks the owner rather than extending it.

## What stage 2 cannot isolate

- The matching is of decay per training game, not per environment interaction: games at 128 per update were 18 to 21
  percent longer in two early lessons.
- S128g against S128 changes only the decay magnitude at 128 games.
- Evaluation cadence, curriculum patience in games, update frequency and policy lag are unchanged by S128g and are
  confounded in S128g against S64. Attributing S128g against S64 to a single factor is unsupported.
