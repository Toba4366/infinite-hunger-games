# Experiment 6F stage 2: results

Status: accepted by the owner on 2026-12-26 after independent statistical review (approved after nine required
changes) and a fact cross-check. Section 8's proposals are applied: F-084a and F-084b in FINDINGS.md, EXP-6F-S2 in
EXPERIMENT_REGISTRY.yaml.

## Where each number comes from

- Plan: `designs/EXP6F_STAGE2_FROZEN_PLAN.md` (frozen 2026-12-26, commit f045663). Manifest
  `experiments/manifests/exp6f_stage2.yaml`, sha256 db645275...e668370. Analysis script
  `analyses/scripts/exp6f_stage2/analysis.py`, sha256 a150936f...d4634c, run once with the registered command:
  `--require-ledger --corrections results/exp6f_analysis/sleep_adjust.csv results/exp6f_sleep_stage2.csv --verified f_s64_s45`.
- Outputs (git-ignored): `results/exp6f_stage2_analysis/` (summary.md, runs.csv, contrasts.csv, determinism.csv,
  exploratory.csv) and `results/exp6f_sleep_stage2.csv`. Run log: `analyses/EXP6F_LOG.md`, section "Stage 2".
- Ratios on the original scale below are exp of the script's log estimates, S128g over the comparison arm; above 1
  means S128g used more.

## In one paragraph

Doubling the lesson learning-rate decay at 128 games per update (S128g, decay 0.010, which matches S64's decay per
training game) gave no detectable difference from plain 128 games (S128, decay 0.005) on the primary outcome. The
ratio of restricted geometric means of learner interactions to the win criterion, at the horizon tau_3 = 4.75e7, is
1.04 (unadjusted 95% interval 0.72 to 1.52, Holm p 1.00, inconclusive). Mean solo wins differ by -0.75 of 75
(unadjusted interval -4.3 to 2.8, inside the 5-win margin, so category 5 equivalence; not robust to the Bonferroni
width). Against 64 games (S64), in the secondary family, S128g used 1.71 times the interactions (unadjusted 1.38 to
2.12, Holm p 0.002, harm beyond the 25 percent threshold established, 8 of 8 seeds) and 1.54 times the hours at
tau_4 = 1.72 h (unadjusted 1.22 to 1.95, Holm p 0.010, harm detected but not established beyond the threshold). The
decay clock alone therefore does not explain the gap between 128 and 64 games; a partial contribution is not
excluded, and the mechanism is not identified. Inconclusive on S128g against S128 is not evidence that the two are
the same. Eight training runs an arm, the seed as the unit.

## 1. What ran, and the checks that gate the reading

- Twelve runs, 00:30:24 to 17:28:41 on 2026-12-26, one at a time, none failed, stalled or retried: eight S128g
  (seeds 39 to 46) and four S128 reference reruns (seeds 42, 39, 40, 44 in run order). 16.95 machine-hours on the
  ledger, 16.97 h elapsed, against a ceiling of 33.
- The S128 and S64 comparison arms are stage 1's runs at the same seeds (`f_s128_*`, `f_s64_*`), not new runs.
- **Determinism (stop rule):** all four reference reruns match stage 1 exactly on O1, O2 and O3, so the stage 1
  controls are reproducible on this machine and code and the contrasts are confirmatory as registered.

| Seed | Iterations, stage 1 and rerun | Hours, stage 1 | Hours, rerun | Ratio |
| --- | --- | --- | --- | --- |
| 39 | 1,141 | 1.711 | 1.573 | 0.919 |
| 44 | 2,372 | 2.530 | 2.684 | 1.061 |
| 40 | 646 | 0.575 | 0.595 | 1.035 |
| 42 | 990 | 1.114 | 1.048 | 0.940 |

  Median hours ratio 0.987 (four pairs): machine drift between the stages not detected (four pairs, ratios 0.92 to 1.06). The reference reruns are
  timing and reproducibility checks, not replications, and enter no contrast.
- **Sleep:** no stage 2 run flagged (largest gap 1.4 s); the power log has no sleep entry during the stage, so the
  power-log check on the reference cells, which the drift ratio requires, passes. The one
  applied correction is stage 1's registered f_s64_s45 (deviation 1).
- **Censoring:** every run in all four arms reached the criterion. At the fixed stage 1 horizons some runs sit at the
  cap on O3 and O4: 3 of 16 runs in the primary contrasts (2 S128g, 1 S128) and 2 of 16 in the secondary (2 S128g,
  0 S64), as registered. O3 and O4 ratios are therefore ratios of restricted geometric means at those horizons.
- **Method:** paired t on the 8 seed differences (7 df), the seed as the block; normality is not checked beyond the
  exact sign-flip and bootstrap-t checks. Intervals are unadjusted unless labelled Bonferroni.

## 2. Descriptive results (eight seeds an arm)

| Arm | Criterion reached | Solo wins of 75, mean | Iterations to criterion, mean | Interactions, geometric mean (capped) | Hours, geometric mean (capped) |
| --- | --- | --- | --- | --- | --- |
| S128g (128 games, decay 0.010) | 8 of 8 | 9.88 | 1,219 | 3.50e7 | 1.27 |
| S128 (stage 1) | 8 of 8 | 10.62 | 1,160 | 3.35e7 | 1.24 |
| S64 (stage 1) | 8 of 8 | 8.50 | 1,255 | 2.04e7 | 0.82 |

## 3. Primary family: S128g minus S128 (Holm over four)

| Outcome | Estimate | 95% interval (unadjusted) | Holm p | Category | Reading |
| --- | --- | --- | --- | --- | --- |
| O1 solo wins | -0.75 wins | -4.32 to 2.82 | 1.000 | 5 | equivalent to within 5 wins |
| O2 iterations | 59 more | 642 fewer to 760 more | 1.000 | 4a | inconclusive |
| O3 interactions (primary) | ratio 1.04 | 0.72 to 1.52 | 1.000 | 4a | inconclusive |
| O4 hours | ratio 1.02 | 0.67 to 1.57 | 1.000 | 4a | inconclusive |

- Seeds favouring S128g: 3 (O1), 4 (O2), 4 (O3), 5 (O4) of 8. Exact sign-flip p 0.72, 0.81, 0.80, 0.91.
- The O3 interval spans both a 28 percent saving and a 52 percent cost, so it neither establishes an effect nor rules
  out one as large as the 25 percent margin in either direction. The per-seed differences are large and of both
  signs (log differences from -0.84 to 0.52).
- O1 equivalence (category 5): the whole unadjusted interval lies inside the registered 5-win margin. It is a
  statement about the mean paired difference; the seed differences range from -9 to +4 wins. It rests on the
  unadjusted interval: the Bonferroni interval (-5.78 to 4.28) crosses the -5 margin, so the equivalence is not
  robust to multiplicity.

## 4. Secondary family: S128g minus S64 (Holm over its own four; does not drive the reading)

| Outcome | Estimate | 95% interval (unadjusted) | Holm p | Category | Reading |
| --- | --- | --- | --- | --- | --- |
| O1 solo wins | +1.38 wins | -3.52 to 6.27 | 1.000 | 4a | inconclusive |
| O2 iterations | 36 fewer | 284 more to 356 fewer | 1.000 | 4a | inconclusive |
| O3 interactions | ratio 1.71 | 1.38 to 2.12 | 0.002 | 3 | harm, beyond the 25 percent threshold |
| O4 hours | ratio 1.54 | 1.22 to 1.95 | 0.010 | 3 | harm established; not established beyond threshold |

- O3: S128g used more interactions than S64 at all 8 seeds (exact sign-flip p 0.0078, the smallest attainable).
  O4: 7 of 8 seeds.
- Exploratory, not tested: the O2 difference is inconclusive (284 more to 356 fewer iterations), which is not
  equivalence. If the two arms took the same number of updates, an update at 128 games would cost about twice the
  interactions of one at 64, a ratio near 2. The observed ratios are 1.71 (interactions) and 1.54 (hours). The gap
  is consistent with an update costing about twice the interactions, but this was not tested.

## 5. Sensitivity analyses (registered; no verdicts)

- Sensitivity horizons (tau_3 4.79615e7, tau_4 1.8195 h): every estimate moves in the third digit; no reading would
  change (primary O3 ratio 1.045, 0.72 to 1.52; secondary O3 1.72, 1.38 to 2.13).
- Drift-adjusted O4 (stage 1 hours scaled by 0.987): primary ratio 1.04 (0.67 to 1.59), secondary 1.56 (1.24 to 1.98).
  Applying the S128 drift ratio to S64 is an assumption.
- Bonferroni-width intervals (alpha/8 a tail) and seed-resampling bootstrap-t intervals agree in direction with the
  paired-t intervals in the main tables except one: the bootstrap-t interval for the secondary O3 contrast runs from -0.68 to
  +0.64 on the log scale and so includes zero, although all 8 seed differences are negative (its sensitivity-horizon
  counterpart, -0.69 to +0.48, does the same). This is consistent with a known weakness
  of the bootstrap-t with 8 blocks (five of the eight differences lie between -0.63 and -0.69): resamples that repeat a few nearly equal differences have a tiny standard error
  and give extreme t values. The registered reading uses the paired t; the exact sign-flip test (p 0.0078) supports it.

## 6. Exploratory descriptives (unadjusted, no verdicts)

- Where S128g spent its extra iterations (seed-set dependent: the four-seed S128 reference reruns averaged 484 here):
  hunt 1 passive took a mean 543 iterations against 361 (S128) and 310 (S64);
  the later combat lessons (beat 3, beat 7, generalise) were shorter than S128's. Totals end up close.
- Learning rate at promotion (mean of per-run medians) 5.7e-4 for S128g against 7.9e-4 (S128) and 6.3e-4 (S64); per training game
  3.3e-6 against 4.7e-6 and 9.4e-6. Matching decay per game does not match the step size per game, because S64 takes
  twice as many steps per game.
- Forced promotions: mean 0.38 a run (S128g), 0.25 (S128), 0 (S64).

## 7. Interpretation and limits

- The registered question was whether S128's extra cost against S64 comes from the decay clock (decay counted per
  update, so 128 games decays half as fast per game). S128g matched the decay per training game. Against S128 it
  produced no detectable change, but the interval (ratio 0.72 to 1.52) still allows a saving of up to 28 percent.
  For the decay clock to account for the whole S128-to-S64 gap (stage 1 ratio about 1.64), S128g would need a ratio
  near 0.61, below the interval. So the decay clock does not by itself explain the gap; a partial contribution is
  not excluded; the mechanism is not identified.
- Matching decay per game did not match the step size per game: S128g's learning rate per training game (3.3e-6)
  fell below S128's (4.7e-6) and far below S64's (9.4e-6), because S64 takes twice as many steps per game. S128g
  against S64 also confounds update frequency, evaluation cadence, curriculum patience counted in iterations, and
  policy lag. No contrast tested any of these, so attributing the S128g-to-S64 gap to a single factor is
  unsupported.
- Larger batches are not shown to be harmful in general: one environment, one learner, one curriculum, 8 seeds, the
  lesson schedule on. The secondary contrast compares S128g with stage 1 runs that were not concurrent; the
  reference reruns found no drift, but they cover S128 only.
- Detected harm and harm beyond the threshold are kept apart: against S64, O3 harm is established beyond 25 percent;
  O4 harm is detected but its lower bound (1.22) is under 1.25.
- The primary contrast is inconclusive with wide intervals; with 8 seeds and this spread, an effect the size of the
  margin could be missed.
- Whether S64 remains the working configuration is the owner's decision; nothing here argues for changing it.
- **Confirmation criteria (registered).** (a) O3 non-zero at Holm: no. (b) O3 estimate at least the margin while
  inconclusive: no (0.043 on the log scale against 0.223). (c) O1 non-zero at Holm: no. So the condition to recommend
  a fresh-seed confirmation does not hold. The no-recommendation condition (O3 category 5, or an estimate under half
  the margin with the interval inside the margin) does not hold either, because the interval is wide. The plan then
  asks for a judgement with reasons. **Judgement: do not run a fresh-seed confirmation of S128g against S128 now.**
  Reasons: the point estimate is near zero (ratio 1.04) and 4 of 8 seeds go each way, so more seeds of the same
  contrast would mostly narrow an interval around no effect; the open question is the mechanism of the batch gap,
  which this contrast cannot isolate, and the separate evaluation-cadence and patience experiment the owner already
  asked for (RESEARCH_DECISIONS.md, 2026-12-25, item 9) is the better use of the reserve. The decision is the owner's.

## 8. Registry changes (applied 2026-12-26)

### Proposed F-084 (two claims, graded separately)

**F-084a.** On the stage 1 seed set (39 to 46; S128g new, the S128 arm from stage 1), doubling the lesson
learning-rate decay at 128 games per update, which matches 64's decay per training game, produced no detectable
change against 128 games at the standard decay: ratio of restricted geometric means of interactions to the
criterion at tau_3 = 4.75e7, 1.04 (unadjusted 95% interval 0.72 to 1.52, Holm p 1.00, inconclusive). Mean solo wins
-0.75 of 75 (unadjusted -4.3 to 2.8, category 5 equivalence on the unadjusted interval only). Grade: unsupported for
any effect claim on O2 to O4 (inconclusive is not equivalence); the O1 equivalence at most preliminary. Eight runs an
arm, the seed as the unit, paired t.

**F-084b.** In the same experiment's secondary family, 128 games with decay 0.010 used 1.71 times the interactions of
64 games with decay 0.005 (restricted geometric means at tau_3 = 4.75e7; unadjusted 1.38 to 2.12, Holm p 0.002, harm
beyond 25 percent established, 8 of 8 seeds) and 1.54 times the hours (at tau_4 = 1.72 h; unadjusted 1.22 to 1.95,
Holm p 0.010, harm detected, not established beyond 25 percent). Grade: preliminary, not supported: a secondary
family, arms that differ in several confounded ways, and comparison runs from stage 1 that were not concurrent.
Scope for both: lesson schedule, voting opponents, version 0.12.3, this machine.

### Proposed EXPERIMENT_REGISTRY changes for EXP-6F

Stage 2 status complete; 12 of 12 runs; 16.95 machine-hours on the ledger, 16.97 elapsed machine-hours; determinism 4 of 4; drift ratio
0.987; findings F-084a and F-084b; neither confirmation condition holds; judgement against a fresh-seed confirmation now, the decision the owner's (section 7).

## Files

- `results/exp6f_stage2_analysis/` and `results/exp6f_sleep_stage2.csv` (git-ignored outputs).
- `analyses/EXP6F_LOG.md` (stage 2 section), `designs/EXP6F_STAGE2_FROZEN_PLAN.md`, `analyses/EXP6F_RESULTS.md`
  (stage 1).
