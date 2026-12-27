# Experiment 6F, stage 1 results: games per update (64, 128) crossed with the learning-rate schedule, on the fresh seeds S4

Status: **independently reviewed 2026-12-25 (PASS WITH FIXES, fixes applied); reviewed by the owner 2026-12-25.** Stage grade: **confirmatory** for the eight registered
comparisons in section 3 (eight fresh seeds, S4 = 39 to 46, one code version 0.12.3, a script frozen before any cell
ran). Everything outside section 3 is exploratory or descriptive and says so. This page does not recommend stage 2 and
does not plan its compute (section 8 is a placeholder).

Note 2026-12-26: the earlier status text read "draft for independent review, written 2026-12-25." It was replaced after the independent review (fixes applied, commit 7e61dbc) and the owner's review of the same day (RESEARCH_DECISIONS.md 2026-12-25).

It follows the owner's instruction of 2026-12-25 (RESEARCH_DECISIONS.md, items 1, 5 and 6): every registered verdict is
kept exactly as the analysis produced it; each comparison is reported with its estimate in units, relative effect,
interval (labelled adjusted or unadjusted), raw and Holm p, threshold, sample, method, precision and evidence class;
and the verification questions about the two early stops, the sleep correction and the thermal record are answered.

## Where each number comes from

Every claim carries a bracketed source tag. The tags are:

| Tag | File |
| --- | --- |
| [C] | `results/exp6f_analysis/an_corrected/` (O4 sleep-corrected; **primary for O4**). Files: `summary.md`, `contrasts.csv`, `cells.csv`, `runs.csv`, `stage2.csv`, `logrank.csv`, `resampling.csv` |
| [F] | `results/exp6f_analysis/an_frozen/` (the frozen script, uncorrected; the **sensitivity analysis** for O4). Same file names |
| [S] | `results/exp6f_analysis/sleep_adjust.csv` (the sleep table) |
| [D] | designs/EXP6F_DESIGN.md (frozen 2026-12-21), with its section number |
| [L] | analyses/EXP6F_LOG.md (the stage log) |
| [G] | `results/exp6f_stage1.ledger.json` and `results/f_<cell>.log` (the ledger and the cell logs) |
| [T] | the trainer code, `hunger_games/training/reinforce.py` and `hunger_games/research/comparison.py` |
| [A] | analyses/scripts/exp6f/analysis.py (frozen) and analysis_o4_sleep.py (the sleep wrapper) |

`results/` is git-ignored, so [C], [F], [S] and [G] are not in the repository; the figures they hold (`figures/`) are
not copied here. A number marked "computed here" is arithmetic done for this page on a value in the files above (for
example `exp(estimate)`); it is not in the analysis output.

## In one paragraph

Doubling the games per update from 64 to 128 did not improve anything the registered family could establish, and it
cost sample efficiency. The one comparison that cleared Holm in the harmful direction is O3, the environment
interactions to the win criterion: the 128-game runs used about **32.7 percent more interactions** on the restricted
geometric mean (ratio exp(0.2832) = 1.327; unadjusted 95 percent interval 1.157 to 1.523; Holm p 0.0027; 32 runs,
eight seeds) [C contrasts.csv]. That establishes a non-zero harm. It does **not** establish a harm beyond the 25 percent
practical threshold, because the interval's lower end (15.7 percent) is below 25 percent. The solo-win estimate for
128 against 64 is +2.625 of 75 (interval +0.61 to +4.64) and is inconclusive after Holm (p 0.080). Neither an
update-efficiency gain (O2, +156 iterations, interval -114 to +426) nor a time effect (O4) is established. The
batch-by-schedule interaction on O3 is also established as non-zero (Holm p 0.030) but its size is unresolved. On O4
the registered interaction is read two ways depending on the clock: category 4a with the sleep-corrected timing
(primary) and 4c with the uncorrected timing (sensitivity); the interaction is unresolved either way, and the section 4
table shows exactly what moved. Inconclusive is not zero: for the O1 interaction, O2 and O4 the intervals cannot rule out
meaningful effects in either direction. The O1 main effect differs: its interval, +0.61 to +4.64, lies inside plus or
minus 5 wins. Criterion attainment was 8 of 8 for both schedule cells and 4 of 8 (C128) and 3 of 8 (C64)
for the constant-rate cells [C cells.csv].

## 1. How to read this page

**The design in two sentences.** Four cells at each of eight seeds, one run per cell, 32 runs: games per update 64 or 128,
crossed with the learning rate held constant at 1e-3 (C64, C128) or restarted at each promotion and decayed within the
lesson with `lr_lesson_decay` 0.005 (S64, S128) [D 1]. A seed fixes the initial weights and the training-game stream,
so the four cells at one seed share their start, and the seed is the block: **the experimental unit is the seed block,
n = 8 seeds, 32 runs** [D 1, 5].

**What the treatment is.** The curriculum rules (patience, the stall rule, the five-iteration window, six validation
games per iteration) are counted in iterations, so at 128 games each spans twice the games. This stage estimates the
**total** effect of the games per update under the existing curriculum rules, not the isolated effect of the rollout
batch size [D 3]. Assignment of cell order was randomised within seed blocks [D 1], so differences between cells are
experimental effects for these conditions; they are not statements about other learning rates, curricula or code.

**The four outcomes and their margins (the practical thresholds)** [D 3]:

| | Outcome | Scale and sign | Margin |
| --- | --- | --- | --- |
| O1 | Solo tournament wins of 75, final champion | wins; positive favours the first-named level | 5 wins |
| O2 | Iterations (PPO updates) to the win criterion | iterations; positive = fewer | 250 iterations |
| O3 | Learner interactions (decisions) to the criterion | log ratio; positive = fewer | log 1.25 = 0.2231 |
| O4 | Hours to the criterion (measured wall clock) | log ratio; positive = fewer | log 1.25 = 0.2231 |

**Restricted values and the restricted geometric-mean ratio.** Some runs never reached the criterion (9 of 32) [C
summary.md]. A run that did not is censored: all that is known is that it needed more than it used. The design
therefore caps every run's O3 (and O4) at a common horizon tau, the smallest total among the censored runs: every run
enters as min(its value, tau). tau_3 = 4.752e7 interactions and tau_4 = 1.7205 h, both set by f_c64_s45, the censored
run with the least use; tau_2 = 2,650 iterations, set by the early-stopped f_c128_s39 (section 6.1) [C summary.md,
runs.csv]. O3 and O4 are then analysed as the **log of the restricted value**. A contrast on that scale is a difference
of mean logs, so `exp(estimate)` is a **ratio of restricted geometric means**: the geometric mean of the capped values
in one group divided by that of the other [D 4]. It is not a ratio of means, not a ratio of medians, and not "how many
times longer a run takes", because capped runs count at tau and tau is not their real need. In this stage the cap
presses hard on the constant-rate side (C128: 8 of 8 runs at tau; C64: 6 of 8 for O3, 7 of 8 for O4; S64 none; S128
one) [C cells.csv], so the constant-side ratios are compressed toward 1 by construction. For the contrasts below,
"128 against 64" is written as the ratio **exp(-estimate)** (128-game restricted geometric mean over 64-game),
because the script's sign makes positive mean fewer.

**Intervals.** The interval in every row of section 3 is the **ordinary unadjusted 95 percent interval** from the
blocked model (21 residual degrees of freedom). Holm adjusts the p values only, not the interval [D 5]. No interval on
this page is multiplicity-adjusted.

**The five kinds of statement, kept apart** (owner's instruction, item 5):

| Statement | What has to be true | Written as |
| --- | --- | --- |
| Non-zero effect established | Holm-adjusted p below 0.05 | "non-zero at Holm" |
| Effect beyond the practical threshold established | the whole interval lies beyond the margin in one direction | "beyond threshold" |
| Equivalence within the margin | the whole interval is inside plus or minus the margin **and** covers zero (registered category 5) | "equivalent" |
| Inconclusive | the interval cannot separate the possibilities that matter | "inconclusive" |
| Unsupported | the evidence is insufficient for the claim as stated; never evidence of no effect | "unsupported" |

The registered category (1, 2, 3, 4a, 4b, 4c, 5) is the script's output and is quoted as produced. The other columns
add the five statements above; they never change the category.

## 2. Descriptive results

### 2.1 Criterion attainment, wins and forced promotions (descriptive, no tests)

| Cell | Runs reaching the criterion | Mean solo wins of 75 (sd, win rate) | Forced promotions per run | Median iterations to criterion (Kaplan-Meier) |
| --- | --- | --- | --- | --- |
| C64 (64 games, constant) | **3 of 8** | 7.75 (2.38; 0.103) | 0.875 (7 in all) | not reached (fewer than half) |
| C128 (128 games, constant) | **4 of 8** | 10.88 (2.17; 0.145) | 0.375 (3 in all) | 2,261 |
| S64 (64 games, schedule) | **8 of 8** | 8.50 (3.55; 0.113) | 0 | 1,316 |
| S128 (128 games, schedule) | **8 of 8** | 10.62 (3.42; 0.142) | 0.25 (2 in all, both f_s128_s44) | 1,033 |

Sources: attainment, wins and forced promotions [C cells.csv, runs.csv]; medians [C cells.csv `O2_km_median`]. Solo
chance is 1 in 24, about 3.1 wins of 75, so every cell is above chance on average. The numbers are cell means over eight
runs; the sd is the spread across seeds. The 9 censored runs are: C64 seeds 41, 42, 43, 45, 46 (all at the 3,150
iteration cap), C128 seeds 42 and 46 (cap) and 39 and 44 (early stop, section 6.1) [C runs.csv].

The 128-game constant cell (C128) reached the criterion more often than C64 (4 against 3) but needed many more
interactions per run; the two simple-effect ratios are in section 5.

### 2.2 Resources used, to the criterion or to the stop (descriptive)

| Cell | Training games per run | Environment steps per run | Interactions to criterion, KM median | Hours to criterion, KM median (sleep-corrected) |
| --- | --- | --- | --- | --- |
| C64 | 184,096 | 5.64e7 | not reached | not reached |
| C128 | 315,376 | 1.039e8 | not reached | not reached |
| S64 | 80,312 | 2.46e7 | 2.19e7 | 0.766 h |
| S128 | 148,480 | 4.56e7 | 3.24e7 | 1.246 h |

Source: [C cells.csv]. These are means over all runs to their stop and medians where more than half the runs reached
the criterion. The frozen (uncorrected) O4 median for S64 is also 0.766 h [F cells.csv], so the correction does not move it.

### 2.3 Population rate (one-sample reference, not a test of a lever)

Mean population rate (six copies in a 24-tribute field; chance 0.25) and the unadjusted one-sample p against 0.25, over
eight runs a cell [C summary.md]: C64 0.180 (p 0.00009), C128 0.290 (p 0.095), S64 0.215 (p 0.151), S128 0.237 (p 0.616).
These are four unadjusted references; only C64 is clearly below the line. They are not part of the confirmatory
family.

## 3. The confirmatory family: eight comparisons, Holm over eight

**Common to all eight rows:** experimental unit = the seed block; n = 8 seeds, 32 runs (4 cells x 8 seeds), no run
missing [C summary.md]; method = two-way analysis of variance on the 2 x 2 cells with seed as a block, 21 residual
degrees of freedom, fitted on the outcome's own scale (O1, O2) or on the log of the restricted value (O3, O4); the
interval is the unadjusted 95 percent interval; the Holm correction is over the eight p values [D 5]. The interaction
is (S128 - C128) - (S64 - C64): the extra effect of 128 games on the schedule side over the constant side.

### 3.1 The numbers

Estimates follow the script's sign: positive = 128 games better (more wins, fewer iterations, fewer interactions,
fewer hours). "Relative effect" is shown only for O3 and O4, as the **restricted geometric-mean ratio** 128-game over
64-game (main effect) or schedule-side ratio over constant-side ratio (interaction), computed here as exp(-estimate)
with its interval [exp(-U), exp(-L)]. A value above 1 means the 128-game runs used more.

| # | Comparison | Estimate (units) | Relative effect, restricted geometric-mean ratio (computed here) | 95% interval, **unadjusted** | Raw p | Holm p | Half-width / margin |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | O1 batch main effect (128 - 64) | +2.625 wins of 75 | not meaningful for a count of wins | +0.606 to +4.644 wins | 0.0133 | 0.0798 | 2.02 / 5 = 0.40 |
| 2 | O1 interaction | -1.000 wins | not meaningful | -5.038 to +3.038 wins | 0.612 | 1.000 | 4.04 / 5 = 0.81 |
| 3 | O2 batch main effect | +156.1 iterations fewer | not meaningful on the iteration scale | -114.1 to +426.2 iterations | 0.243 | 0.729 | 270.2 / 250 = 1.08 |
| 4 | O2 interaction | -122.4 iterations | not meaningful | -662.7 to +418.0 iterations | 0.643 | 1.000 | 540.4 / 250 = 2.16 |
| 5 | O3 batch main effect | -0.2832 log interactions | **1.327** (about 32.7% more) | log -0.4209 to -0.1456; ratio **1.157 to 1.523** | 0.00033 | **0.00266** | 0.138 / 0.2231 = 0.62 |
| 6 | O3 interaction | -0.4229 log interactions | **1.526** (about 52.6% more on the schedule side's ratio) | log -0.6982 to -0.1476; ratio **1.159 to 2.010** | 0.00435 | **0.0305** | 0.275 / 0.2231 = 1.23 |
| 7 | O4 batch main effect, sleep-corrected (primary) | -0.2199 log hours | **1.246** (about 24.6% more) | log -0.3894 to -0.0504; ratio 1.052 to 1.476 | 0.0135 | 0.0798 | 0.170 / 0.2231 = 0.76 |
| 8 | O4 interaction, sleep-corrected (primary) | -0.3802 log hours | **1.463** (about 46.3% more) | log -0.7193 to -0.0412; ratio 1.042 to 2.053 | 0.0297 | 0.1189 | 0.339 / 0.2231 = 1.52 |

Sources: [C contrasts.csv] for estimate, interval, raw p, Holm p and half-width ratio (columns `estimate`, `L`, `U`, `p`,
`p_holm`, `halfwidth_over_margin`); ratios are exp() of those values, computed here. The Holm p values are monotone:
the third smallest raw p (0.0133, row 1) multiplies by 6 to 0.0798 and the next (0.0135, row 7) takes the same value.

### 3.2 The readings

For each row: the reference hypothesis is no effect (zero); the practical threshold is the margin of section 1.

| # | Comparison | Reference / threshold | Registered category [C] | Non-zero at Holm? | Beyond threshold? | Equivalent? | Evidence class | Implication |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | O1 main | zero; +/-5 wins | **4a inconclusive (within the margin)** | No (0.080) | No: the upper end, +4.64, is below 5, so a gain of 5 wins or more is excluded at the unadjusted 95% level | No: the interval excludes zero and Holm is not met, so category 5 does not apply | **Inconclusive** | A small gain of about 0.6 to 4.6 wins is possible; it is not established, and a gain as large as the margin is not supported. |
| 2 | O1 interaction | zero; +/-5 wins | **4c no meaningful improvement; harm not excluded** | No (1.000) | No | No: the lower end, -5.04, is just past -5 | **Unresolved** | Whether the 128-game benefit in wins depends on the schedule is unresolved; a difference of up to 5 wins either way is not excluded. |
| 3 | O2 main | zero; +/-250 iterations | **4a inconclusive** | No (0.729) | No: the upper end, +426, is above 250 and the lower end below zero, so the interval holds both no gain and a gain beyond the margin | No | **Inconclusive** | No update-efficiency gain is established. The interval excludes a harm as large as 250 iterations (L -114) at the unadjusted level. |
| 4 | O2 interaction | zero; +/-250 iterations | **4a inconclusive** | No (1.000) | No | No | **Inconclusive** (unresolved) | Eight seeds cannot resolve an interaction on iterations: the half-width is 2.16 times the margin. |
| 5 | O3 main | zero; log 1.25 | **3 harm** | **Yes (0.0027)** | **No**: the lower end of the ratio, 1.157, is below 1.25 | No | **Non-zero harm established; harm beyond the 25% threshold not established** | Under the tested conditions 128 games per update costs interactions: about 33% more on the restricted geometric mean, plausibly 16% to 52% more. The size is not pinned against 25%. The ratio is compressed toward 1 on the constant side by the cap, so 1.327 is not a ratio of real interaction needs, and it averages over an interaction: unadjusted secondary simple effects are S128/S64 1.640 (1.240 to 2.169) and C128/C64 1.074 (0.946 to 1.221). |
| 6 | O3 interaction | zero; log 1.25 | **3 harm** (read as interference) | **Yes (0.0305)** | **No**: the lower end, 1.159, is below 1.25 | No | **Non-zero interaction established (interference); size beyond 25% not established; precision poor; partly mechanical (share not quantified)** | The 128-game interaction penalty is larger on the schedule side than on the constant side, but the interval (1.16 to 2.01) is wider than the margin, and part of the contrast is mechanical, share not quantified (section 3.3). |
| 7 | O4 main (corrected) | zero; log 1.25 | **4a inconclusive** | No (0.080) | No | No | **Inconclusive** | A rise of about 5% to 48% in the restricted geometric mean of hours is compatible with the data but is not established after Holm. |
| 8 | O4 interaction (corrected) | zero; log 1.25 | **4a inconclusive** | No (0.119) | No | No | **Inconclusive** (unresolved) | The unadjusted interval excludes zero but the family-adjusted p does not; the size is unresolved (half-width 1.52 times the margin). |

"Interval beyond the margin" is [C contrasts.csv `interval_beyond_margin`], False in all eight rows; "non-zero at Holm"
is `nonzero_detected_holm` (True for rows 5 and 6 only). The sub-labels "harm of at least the threshold" and "and
equivalent to within the margin" (EXP6D_STATS_REVIEW.md section 7) apply to neither category 3 row: row 5 has U = -0.146
above -0.2231, and L = -0.421 is below -0.2231 (so it is not equivalent).

**Which comparisons establish which statement, in short.**
- Non-zero effect established at Holm: O3 main effect and O3 interaction.
- Effect beyond the practical threshold established: none of the eight.
- Equivalence within the margin established: none of the eight. (The registered stage 2 stop rule's category 5 for the
  O1 simple effect S128 - S64, section 8, is a different, secondary contrast on a different interval.)
- Inconclusive: O1 main and interaction, O2 main and interaction, O4 main and interaction.
- Unsupported claims: that 128 games raises solo wins by the 5-win margin (the interval's upper end is 4.64), that it
  improves update efficiency or time (O2, O4), and that the O3 harm is at least 25 percent.

### 3.3 The O3 main effect and the O3 interaction in detail

**Main effect.** Estimate -0.2832 on the log scale. exp(0.2832) = **1.327**: the 128-game runs' restricted geometric mean
of interactions is about 32.7 percent higher than the 64-game runs' (computed here). The interval in log units is
-0.4209 to -0.1456; as ratios 1.157 to 1.523, which is 15.7 percent to 52.3 percent more (computed here). The margin is
log 1.25 = 0.2231, a 25 percent increase. The interval's nearer end (-0.1456, a ratio of 1.157) is **0.0775 short** of the
margin on the log scale. Therefore: harm is established (Holm 0.0027 against 0.05); harm of at least 25 percent is not,
because the data are compatible with a harm as small as 16 percent. Two cautions on how firm this is. The design warns that a cell with every run at tau has zero residuals and an
optimistic pooled standard error [D 4]; C128 is 8 of 8 at tau for O3 and O4, so this applies to the main effect too. And the
exact within-pair permutation p, 0.00586, times 8 at the first Holm step is 0.047, just under 0.05. The restricted ratio
is compressed toward 1 on the constant side by the cap, so 1.327 is not a ratio of real interaction needs. The 32.7 percent is an
average over an interaction: unadjusted, secondary simple effects (checked in contrasts.csv) are S128/S64 1.640 (1.240 to
2.169) and C128/C64 1.074 (0.946 to 1.221). Checks that never replace the registered test and agree in
direction [C resampling.csv]: exact within-pair permutation p 0.0059; seed-cluster bootstrap-t interval -0.449 to -0.144
(ratio 1.155 to 1.566, computed here). The sensitivity run without the smallest censored run (tau_3 = 4.796e7) gives
-0.2861, interval -0.4246 to -0.1475, p 0.0003 [C summary.md].

**Interaction.** Estimate -0.4229. exp(0.4229) = **1.526** (computed here): the ratio of the 128-game to the 64-game
restricted geometric mean of interactions is about 53 percent larger on the schedule side than on the constant side
(ratio of ratios). The interval is -0.6982 to -0.1476, as ratios **1.159 to 2.010**. Same check against the margin:
the nearer end is 0.0755 short of log 1.25 (-0.1476 against -0.2231), so a size at or above 25 percent is **not
established**, even though the point estimate (1.526) is well beyond 1.25. Holm p 0.0305 is below 0.05, so a
non-zero interaction is established. Precision: the half-width is 0.275, which is 1.23 times the margin, so this
experiment could not have told a margin-sized interaction from a larger one. Two cautions:
- **Part of this contrast is the horizon.** The constant side has most runs capped at tau (C128 8 of 8, C64 6 of 8),
  and capped runs enter at the same value, so on that side the 128-against-64 difference is compressed toward zero
  (C128 - C64 = -0.0718; interval -0.199 to +0.056; ratio 1.074, 0.946 to 1.221; unadjusted p 0.225) [C contrasts.csv,
  computed here]. The registered design says the constant-side comparison largely compares the share of runs that pass
  within the horizon [D 4]. The schedule side is the one with real variation (S128 - S64 = -0.4947; ratio 1.640, 1.240 to
  2.169). The interaction is partly "the 128-game penalty is visible on the schedule side and masked by censoring on the
  constant side" (the share is not quantified); it is not evidence that the schedule makes 128 games worse in some other sense.
- **The exact checks are weaker than the registered test.** The exact sign-flip p over the eight per-seed interaction
  contrasts is 0.0234 and cannot go below 2/256 = 0.0078 with eight seeds; the bootstrap-t interval is -0.682 to
  -0.179 [C resampling.csv]. These are unadjusted checks and carry no verdict. For comparison only: 0.0234 multiplied
  by a Holm factor of 7 would be 0.164, so the interaction's "established" status leans on the registered blocked model
  and not on the exact check. This is an observation, not a change to the verdict.

### 3.4 The decision rule of the design (section 6), applied as registered

Adopting 128 games per update requires category 1 in favour of 128 on O3 or O4, and O1 and O4 not in category 3 or 4c
[D 6]. O3 is category 3 (harm) and O4 is 4a, so **the rule does not adopt 128**, with the corrected or the frozen O4.
The interaction is category 3 on O3 ("per schedule configuration" rule): the simple effects are reported in section 5
and the main effect is not used for adoption. 64 games stays the default [D 6]. The owner's instruction of 2026-12-25
(item 1) keeps S64 as the preferred configuration for later optimisation, with no claim that 64 is optimal or that
larger batches are ineffective.

## 4. Primary against sensitivity: the sleep correction and exactly what it changed

The first cell, f_s64_s45, was suspended by the operating system for 2,230.5 s while running (the stage log's
deviation 1). By the owner's ruling of 2026-12-22 O4 uses sleep-adjusted time and the recorded time is kept as a
sensitivity analysis [L]. The primary O4 analysis therefore applies one correction, f_s64_s45 O4 1.7971 h to 1.1776 h
(6,469.7 s less 2,230.5 s = 4,239.2 s) [C summary; S]. tau_4 is 1.7205 h in both analyses, so f_s64_s45 moves from
"censored at tau_4" (frozen) to "an event before tau_4" (corrected): S64 O4 events 7 of 8 to 8 of 8, runs at tau 1 to 0
[C and F cells.csv].

**Only O4 quantities differ between the two analyses**, and every difference is in the file diff:

| Quantity | Corrected (primary) | Frozen (sensitivity) | Source |
| --- | --- | --- | --- |
| O4 main effect, estimate (interval) | -0.2199 (-0.3894 to -0.0504) | -0.1962 (-0.3848 to -0.0076) | [C, F contrasts.csv] |
| O4 main effect, ratio (computed here) | 1.246 (1.052 to 1.476) | 1.217 (1.008 to 1.469) | |
| O4 main effect, raw p / Holm p | 0.0135 / 0.0798 | 0.0422 / 0.2110 | |
| O4 main effect, category | **4a inconclusive** | **4a inconclusive** | no change |
| O4 interaction, estimate (interval) | -0.3802 (-0.7193 to -0.0412) | -0.3328 (-0.7101 to +0.0444) | |
| O4 interaction, ratio (computed here) | 1.463 (1.042 to 2.053) | 1.395 (0.957 to 2.034) | |
| O4 interaction, raw p / Holm p | 0.0297 / 0.1189 | 0.0808 / 0.3230 | |
| O4 interaction, half-width / margin | 1.52 | 1.69 | |
| O4 interaction, category | **4a inconclusive** | **4c no meaningful improvement; harm not excluded** | **changes 4c to 4a** |
| Stage-2 stop-a, O4 S128 - S64 estimate (paired-t interval) | -0.4100 (-0.7528 to -0.0672) | -0.3626 (-0.7452 to +0.0199) | [C, F stage2.csv] |
| Stage-2 stop-a, O4 S128 - S64 category (unadjusted p) | **3 harm** | **4c no meaningful improvement; harm not excluded** | **changes 4c to 3** |
| Stage-2 criteria 1 to 4, stop rules | criteria 1, 2, 3, 4 met; none firing | identical | **identical** |

**Why the interaction moved from 4c to 4a.** In the frozen analysis f_s64_s45 sits at tau_4 (it looked slow), which
pulled S64's capped mean up and the interaction estimate toward zero; the interval then covered zero (U = +0.044) with
its lower end past -0.2231, which is category 4c. After the correction the interval's upper end is -0.041, so it
excludes zero, but Holm p 0.119 does not reach 0.05, which is the second clause of category 4a. Neither reading is an
established interaction. Category 4c keeps its registered label ("no meaningful improvement; harm not excluded"); in both analyses the
interaction is read as unresolved. The change of label does not change any decision, because the design's adoption rule fails on O3 already (section 3.4).

**Why stop-a O4 moved from 4c to 3.** The S128 - S64 simple effect is a secondary comparison on an unadjusted paired-t
interval over eight seeds (7 df). With f_s64_s45 corrected, the interval's upper end moves from +0.020 to -0.067 and
the unadjusted p from 0.0599 to 0.0255; the rule reads that as "harm" (category 3). It is a secondary contrast
read for the stage 2 stop rule only; it is not a registered verdict.

**The stage-2 aggregate is identical in both analyses**: criteria 1 to 4 are met and no stop rule fires [C and F
stage2.csv `aggregate`]. Neither classification change moves any stage-2 criterion across its threshold.

**Other O4-only numbers that moved** (descriptive, no verdicts): the O4 schedule main effect (0.4956 to 0.5193), the
O4 simple effects S128 - S64 (-0.3626 to -0.4100) and S64 - C64 (0.662 to 0.7094), the equal-updates O4 estimates, the
sensitivity-horizon O4 estimates, the O4 resampling rows, and the unstratified O4 log-rank on the schedule side:
chi-square 2.049 (p 0.152) frozen against **7.693 (p 0.0055)** corrected [C and F summary.md]. The log-rank crossing 0.05
is descriptive only (the log-rank tests are unstratified within each schedule level and carry no verdict [D 4]), but a
reader comparing the two should know about it. Resampling checks for O4: exact permutation p for the main effect 0.0273
(corrected) against 0.0508 (frozen); for the interaction 0.0391 against 0.0859 [C and F resampling.csv].

O1 to O3 are byte-identical in the two analyses [C and F contrasts.csv, rows for O1 to O3].

## 5. Secondary comparisons (unadjusted, exploratory, no verdicts)

These are **outside the family**, unadjusted, and carry no categories on this page. They are shown with an unadjusted
paired-t 95 percent interval over the eight seeds (7 df) and the unadjusted p [C summary.md]. Ratios for O3 and O4 are
restricted geometric-mean ratios (exp of the negated estimate; computed here). Do not read a "p < 0.05" here as a
finding: with 20 secondary lines the chance of some small p is high.

Schedule main effect (S minus C, positive = schedule better): O1 +0.25 wins (-1.77 to +2.27; p 0.80); O2 +1,189
iterations fewer (919 to 1,459; p 9e-9); O3 +0.560 (0.423 to 0.698; p 3e-8), a restricted geometric-mean ratio of
exp(-0.560) = 0.571, that is, the schedule runs used about 43 percent fewer on that scale; O4 +0.5193 (0.350 to 0.689;
p 3e-6; frozen +0.4956), ratio 0.595.

Simple effects (128 minus 64 within a schedule level, and schedule minus constant within a batch size):

| Contrast | O1 wins | O2 iterations | O3 restricted geometric-mean ratio, first-named level over second (computed here) | O4 restricted geometric-mean ratio, same reading, corrected (frozen) |
| --- | --- | --- | --- | --- |
| C128 - C64 | +3.125 (0.35 to 5.90; p 0.032) | +217 (-215 to +649; p 0.27) | 1.074 (0.946 to 1.221), p 0.225 | 1.030 (0.960 to 1.105), p 0.351 (same) |
| S128 - S64 | +2.125 (-0.65 to +4.90; p 0.113) | +95 (-348 to +538; p 0.63) | **1.640 (1.240 to 2.169)**, p 0.0041 | 1.507 (1.070 to 2.123), p 0.0255 (frozen 1.437, 0.980 to 2.107, p 0.060) |
| S64 - C64 (schedule, 64) | +0.75 (-2.43 to +3.93; p 0.59) | +1,250 (948 to 1,552; p 2e-5) | 0.462 (0.367 to 0.582), p 1e-4 | 0.492 (0.386 to 0.626), p 2e-4 (frozen 0.516, p 0.0015) |
| S128 - C128 (schedule, 128) | -0.25 (-3.93 to +3.43; p 0.88) | +1,128 (671 to 1,584; p 6e-4) | 0.706 (0.573 to 0.869), p 0.0054 | 0.719 (0.530 to 0.976), p 0.038 (same) |

Three things the table shows, all exploratory:
- The 128-game cost in interactions is visible on the schedule side (about 64 percent more on the restricted geometric
  mean) and is small and imprecise on the constant side, where the horizon caps most runs.
- S64 - C64 on O1 is +0.75 wins (-2.43 to +3.93) here. It is the like-for-like counterpart of 6D's target-KL-off
  schedule simple effect of +3.38 wins [D 5]. The comparison with 6D is for the 6D against 6F page, not this one.
- The schedule's efficiency gain (O2, O3, O4) is large in every simple effect on that axis; its competence effect is
  small and imprecise at both batch sizes.

Equal-updates restricted means (mechanical; a 128-game run has used twice the games at equal iterations): O3 batch
-0.5649, O4 batch -0.5237 (corrected; frozen -0.4973) [C summary.md]. They are reported for completeness, labelled
mechanical, and carry no verdict [D 4].

## 6. Verification (owner's item 6)

### 6.1 The two early stops labelled "stall"

**What the analysis printed.** `summary.md` says "stopped early (stall) 2" [C summary.md]. The script counts a run as
stalled when it did not reach the criterion and has fewer than 3,150 rows; the field is `stopped_on_final_lesson`
[A analysis.py line 212]. The trainer's own `stopped_on_final_lesson` column in `results.csv` records the stop
iteration for these two runs, 2650 and 3060 [G results.csv].

**What they are.** The two runs are **f_c128_s44 (stopped at iteration 3,060) and f_c128_s39 (stopped at 2,650)** [C
runs.csv]. The stage log records both as stopped "after two patience windows on the final lesson without the criterion"
[L 2026-12-22 10:56 and 2026-12-23 00:30]. Each cell's own log has exactly one matching line, and no other cell log has
one: `f_c128_s39.log` line 2653 and `f_c128_s44.log` line 3063, both "ppo: stopped: 2 patience windows on the final
lesson without the win criterion" [G, grep of `stopped:` over `f_*.log`]. The run's learning record shows 2,000
iterations on the last lesson, "generalise", the 23-opponent lesson, in each [G learning.json: counted here]. The rule
is `_stalled_on_final_lesson` in the trainer's comparison runner: the final lesson, and at least `stall_windows` times
`lesson_patience` trailing iterations on it (2 x 1,000 = 2,000) [T comparison.py lines 580-583 and 647-662].

**Is this the trainer's scientific stopping rule?** Yes. It is the pre-registered rule, written into the design before
any cell ran: "Training stops at the criterion, at the 3,150-iteration cap, or on the stall rule (2,000 iterations on
the final lesson without the criterion). A run that stops at the cap or on the stall rule is administratively censored at
its stop" [D 1, 4]. It is part of the base settings, `stall_windows` 2, identical in every cell [D 1]. A run that stops
this way is censored data, not a failure: it did not reach the criterion in the allowed time on the final lesson.

**The word is unfortunate.** "Stall" here names a rule about the learner's progress. The design uses "stalled" for a
different thing in section 9: a cell killed for log silence by the watchdog, which is an operational failure and never a
censoring. The two must not be confused, and I propose the erratum in section 10.3 to rename the label in future output.

**Operational failures: none.** The ledger shows 32 cells with classification "completed", each on attempt 1 [G ledger,
counted here]; the orchestrator reported 32 of 32 done, 0 failed [L 2026-12-24 06:40]; the stage log says "No cell
failed, stalled or was rerun" [L]. The progress watchdog (900 s) did not fire; no cell log contains a Traceback or a
NaN [G, grep]. No run was rerun because of an unfavourable outcome [D 9; L].

**What the early stops do to the analysis.** They are two of the 9 censored runs. They set **tau_2** (the iteration
horizon, 2,650, set by f_c128_s39 as the smallest censored iteration total) but not tau_3 or tau_4, which come from
f_c64_s45 [C runs.csv]. A smaller tau_2 caps O2 at 2,650 for all 32 runs; this is the registered rule, and O2 is not a
stage-2 criterion. The rule fired in 2 of the 8 C128 runs and in none of the other 24.

### 6.2 Does the sleep correction reach the descriptive timing metrics?

**No.** The wrapper `analysis_o4_sleep.py` replaces only the O4 field of the verified run; the stage log says so in
terms (the per-step time rates "which for f_s64_s45 still include the sleep" and the curves "stay as the frozen script
computes them") [L 2026-12-22]. What follows is the check against the trainer code, one column at a time.

**The clock.** Every timing in the trainer is `time.time()`, the wall clock, which keeps counting while the machine
sleeps. In `reinforce.py` `step_epoch` sets `self._started = time.time()` on the first iteration, `started = time.time()`
at the start of each, and records `seconds = time.time() - started` and `cumulative_seconds = time.time() -
self._started` [T reinforce.py lines 959-961, 1023-1024]. The comparison runner's `train_seconds` is
`time.time() - started` around the training phase (and `seconds_to_criterion` the same clock at the criterion) [T
comparison.py lines 573 and 669]. `time.monotonic()` appears only in the orchestrator (the ledger's `seconds`, and the
log's "orchestrator hours") and in a pool shutdown wait; **no training-table column uses it**. On macOS the monotonic
clock does not advance during sleep, which is why the ledger already held a sleep-free figure [L 2026-12-21 15:42; T
orchestrate.py lines 418 and 449].

| Column | Clock and where computed | Includes f_s64_s45's 2,230.5 s sleep? | In the primary (corrected) analysis |
| --- | --- | --- | --- |
| `O4` (hours to criterion) | `seconds_to_criterion` from `results.csv` for a run that reached the criterion [A analysis.py line 186] | yes, in the frozen script | **corrected** to 1.1776 h by the wrapper |
| `sec_per_iteration` | `results.csv` `train_seconds` / number of iterations [A line 231] | **yes** (6,469.7 s / 1,316 = 4.916 s) | **not corrected** |
| `sec_per_env_step` | `train_seconds` / environment steps [A line 232] | **yes** (2.233e-4 s per step) | **not corrected** |
| `survive_sec_per_iteration` | mean of the per-iteration `seconds` in `learning.json` over the survive lesson [A line 188, 233] | **no, in this run**: the survive lesson is iterations 1 to 121, before the first sleep (logged 13:58:37, in iteration 151), and no survive iteration took more than 30 s | not corrected, not needed (1.974 s, a normal value) |
| `train_seconds` | `time.time()` span of the training phase [T comparison.py line 669] | **yes** | not corrected (the source of O4 and the two rates above) |
| `cumulative_seconds` in `learning.json` | `time.time()` since the first iteration [T reinforce.py line 1024] | **yes**: the run's last value is 6,128.4 s | not corrected; the wall-clock learning curves use it |
| `cumsec_over_result_seconds` | the last `cumulative_seconds` over the recorded hours [A line 234] | both sides include the sleep, so the ratio (0.9472) is a clock-against-clock check; the stage log calls this by design | left as the frozen script computes it |

Source for the per-column facts: [A analysis.py lines 186, 188, 200, 231-234]; the f_s64_s45 values are in [C runs.csv] and
are identical in [F runs.csv], except `O4` (1.1776 against 1.7971).

**For f_s64_s45 specifically**, the descriptive timing in the corrected analysis still includes the sleep: its
`sec_per_iteration` is 4.916 s and its `sec_per_env_step` 2.233e-4 s, and its `cumulative_seconds` curve runs to 6,128.4
s [C runs.csv; G learning.json]. Illustrative arithmetic, computed here and not in any analysis output: with 2,230.5 s
removed, `sec_per_iteration` would be 4,239.2 / 1,316 = 3.221 s and `sec_per_env_step` 1.463e-4 s. The S64 cell mean of
`sec_per_iteration` (2.656 in the output) would be about 2.444, and of `sec_per_env_step` (1.338e-4) about 1.242e-4.
No confirmatory verdict uses these columns; they appear in the descriptive secondary table and the drift figure only.
The other 31 cells have no suspension larger than 1.3 s (rounding), so only this run is exposed [S; L].

**Proposed erratum line (not applied; the frozen script and outputs are unchanged):** "Erratum 2026-12-25 (6F stage 1):
the descriptive timing columns `sec_per_iteration`, `sec_per_env_step`, `cumsec_over_result_seconds` and the
wall-clock learning curves are computed from the trainer's `time.time()` clock and still include f_s64_s45's 2,230.5 s of
system sleep in both analysis folders; only O4 is sleep-corrected. For that run sec_per_iteration is 4.916 s as
recorded, about 3.221 s without the sleep. No registered verdict reads these columns." Whether to correct them through a
second wrapper, or to leave them labelled, is for the owner.

### 6.3 Is every time and interaction ratio worded as a restricted geometric-mean comparison?

Checked on this page: the O3 and O4 ratios in the in-a-paragraph summary, sections 3.1 to 3.4, 4 and 5 are each given as
"restricted geometric-mean ratio", "ratio of restricted geometric means" or as exp() of a log-restricted contrast, and
section 1 says they are not ratios of means or of medians. The phrase "about 32.7 percent more interactions" is always
attached to the restricted geometric mean. Phrases like "times longer" are not used for the registered ratios.
Not changed by this page: the analysis outputs themselves. `summary.md` says "O3 and O4 estimates are differences in
log restricted value (a log geometric-mean ratio)" [C summary.md], which is correct; and the table headings in the
descriptive secondaries use per-cell means, not ratios. The words in the stage log ("O4, hours to criterion") need no
change. The one place a reader could misread is the equal-updates table, which this page labels mechanical.

## 7. The thermal emergency (a possible performance confound for one cell)

**What was recorded** [L 2026-12-22 "Deviation 1, potential performance confound: thermal emergency"]:
- One of the 15 system sleeps during f_s64_s45 was entered for "Dark Wake Thermal Emergency" at 14:39:35 on 2026-12-21,
  for 199 s.
- The power log has five "Ignored DarkWake thermal emergency signal" entries between 14:44:55 and 14:53:44.
- An earlier thermal-emergency sleep at 12:56:51 (848 s) occurred before launch, near the end of the calibration rerun.
  Its bearing on the calibration timing was not assessed.
- `pmset -g therm` reports no thermal or performance warning level recorded. The lid state was not recorded. The log
  for f_c64_s42 also records no warning from `pmset -g therm`.

**Why it matters.** Heat can lower a processor's clock speed, which slows the run beyond the time asleep. The sleep
correction (subtracting 2,230.5 s) cannot remove that. The check on the 23-opponent lesson counted only iterations
under 30 s: median 6.0 s before the thermal sleep, 3.7 s in the thermal window (14:39:35 to 15:13:02) and 3.6 s after
the wake, so the window was not slower than the period after the wake and no extra slowdown is visible at that
resolution; its caveats are that some iterations under 30 s may still hold a short sleep and that the phases differ in
work per iteration [L]. It is a limited check, not a clearance.

**Which cells it could expose.** Only f_s64_s45 is known to be exposed: the stage log records no sleep inside any other cell
[L; S]. It records no thermal check for the other cells beyond f_c64_s42, so heat elsewhere is unrecorded,
not excluded. The calibration rerun (`cal_d_sched_s28`) is a separate record, not in this analysis. Descriptively, even after the sleep
correction f_s64_s45 is the slowest S64 run per iteration (3.22 s against 1.91 to 2.76 s for the other seven S64 runs)
and the slowest by hours (1.178 h against 0.476 to 1.079 h) [C runs.csv, computed here], but this comparison is confounded by its lesson mix and its 1,316 iterations, and the
check above found no slowdown (the thermal window ran faster than the period before the sleep). It is not evidence of a slowdown.

**What it bears on.** O4 and the timing columns only. O1 is a tournament win count, O2 counts iterations, O3 counts
the learner's decisions; none reads a clock, and the trainer's training is not time-dependent (the cell commands carry no wall-clock
budget option) [G ledger]. A suspension or a slow processor changes how long a
run takes, not what it computes. If f_s64_s45's O4 is inflated by a residual slowdown, S64's restricted mean on log
hours is too high, which shrinks the 128-over-64 O4 ratios toward 1; so a residual confound, if present, would
make the O4 harm estimates conservative in that one cell's direction. That is reasoning, not a measurement: no
sensitivity analysis dropping or rescaling f_s64_s45 was run for this page. It is listed as a possible follow-up for
the O4 reviewer.

## 8. Stage 2 (see the stage 2 design)

**Stage 2 recommendation and compute plan: not written here.** They are in the stage 2 design, written by another lane.
This page records only the registered quantities from stage 1, unchanged:

| Criterion (D 8) | Quantity | Value | Threshold | Met |
| --- | --- | --- | --- | --- |
| 1 | O1 S128 - S64 estimate, interval [-0.646, 4.896] | 2.125 | 5 | no |
| 1 | O3 S128 - S64 estimate, interval [-0.774, -0.215] | -0.4947 | 0.2231 | yes |
| 1 | O4 S128 - S64 estimate, interval [-0.753, -0.067] (frozen [-0.745, +0.020]) | -0.4100 (frozen -0.3626) | 0.2231 | yes (both) |
| 2 | interaction estimate / margin, O1 | -0.20 | 0.5 | no |
| 2 | interaction estimate / margin, O3 | -1.895 | 0.5 | yes |
| 2 | interaction estimate / margin, O4 | -1.704 (frozen -1.492) | 0.5 | yes (both) |
| 3 | median learning rate at promotion, S128 / S64 | 7.69e-4 / 6.02e-4, ratio 1.278 | 1.25 | yes |
| 4 | forced promotions per run, S128 / S64 | 0.25 / 0 | quarter or more (0 in S64 and above 0 in S128 counts as met) | yes |
| 4 | lessons reached, S128 / S64 | 10.0 / 10.0 | 0.25 relative | no |
| 4 | iterations per lesson, S128 / S64 | 108.9 / 122.2 (-10.8%) | 0.25 relative | no |
| report | training games per lesson, ratio S128 / S64 (null 2.0, not a criterion) | 1.783 | outside 1.5 to 2.5 | no |
| stop-a | O1 / O3 / O4 S128 - S64 category (unadjusted p) | 5 equivalence / 3 harm / **3 harm** (frozen 4c) | all three must be category 5 | does not fire |
| stop-b | rate ratio within 0.8 to 1.25 | 1.278 | | does not fire |
| aggregate | criteria met, stop rules firing | 1, 2, 3, 4 met; none firing (identical in both analyses) | | |

Source: [C and F stage2.csv; summary.md]. The registered rule is "recommended if any criterion holds, not recommended
if any stop rule fires" [D 8]. The decision is the owner's and rests on the stage 2 design; the quantities above are
all this page records. The O1 stop-a category 5 is a weak equivalence: the paired-t interval's upper end, 4.896, is
within 0.104 of the margin.

## 9. Limitations

- **Eight seeds.** The half-width on the O3 main effect is 0.62 of the margin, and on the O3 interaction 1.23 times
  the margin; the O4 interaction 1.52 times (corrected). Precision cannot separate a harm just inside from just beyond
  25 percent.
- **The horizon.** 9 of 32 runs are censored, 6 to 8 of 8 on the constant side for O3 and O4. The O3 and O4 contrasts
  on the constant side are largely contrasts of the share of runs that pass within the horizon [D 4]. The restricted
  geometric-mean ratio is not "how much longer a run takes".
- **The curriculum is part of the treatment.** The 128-game cost on O3 is a total effect under rules counted in
  iterations, not the isolated effect of the batch size [D 3]. RQ-082 is the registered follow-up.
- **One machine, one code version, sleep and heat.** O4 is wall clock on a six-worker laptop; the sleep correction
  rests on a verified manual check for one run and the thermal question for that run is not closed (section 7).
- **Alternative readings.** The O4 interaction's category depends on the clock: 4a corrected, 4c frozen; the two
  analyses and the unchanged registered rule are all reported above.
- **Descriptive timing columns still include the sleep** for f_s64_s45 (section 6.2).
- **Not done on this page:** no re-analysis, no change to a frozen file, no correction to any output, no sensitivity
  rerun that drops f_s64_s45, no 6D against 6F comparison, no stage 2 recommendation, no independent review of this
  draft (the standing rule requires one, and a fact and terminology cross-check, before commit).

## 10. Proposed registry changes (nothing below is applied by this page)

### 10.1 Proposed FINDINGS entry (F-083), in the style of F-082

```
### F-083 On eight fresh seeds, 128 games per update used about 33 percent more learner interactions to the win criterion than 64 (restricted geometric mean), harm established but not beyond 25 percent; no competence, update or time effect was established
- Type: intervention effect (experiment 6F stage 1, confirmatory: eight registered comparisons, Holm over eight).
  Split (rule 11) into F-083a (interactions to the criterion), F-083b (the other main effects), F-083c (the
  batch-by-schedule interaction); descriptive and exploratory results follow and carry no grade.
- **F-083a** Grade: **supported** (one pre-registered experiment, adequate design: eight fresh seeds S4, a blocked
  2 x 2 with randomised order, one code version 0.12.3, run-level interval; "confirmed" would need replication).
  Under 64-game against 128-game cold PPO on the lesson curriculum, with the rules counted in iterations, averaged over
  the constant and the lesson learning-rate schedule, the 128-game runs used about 32.7 percent more learner
  interactions to the win criterion on the restricted geometric mean (ratio 1.327, unadjusted 95 percent interval 1.157
  to 1.523; raw p 0.00033, Holm p 0.0027; category 3, harm; 32 runs, 8 seeds). Harm established on the registered blocked model; the exact check is near the Holm line (permutation p 0.00586 x 8 = 0.047). A harm beyond the
  25 percent threshold is not (the interval's lower end, 1.157, is below 1.25). For O3 the horizon caps 14 of the 16 constant-side
  runs, so the ratio is a restricted comparison, not a ratio of times or means. This is a total effect under the current
  curriculum rules, not an isolated batch-size effect (RQ-082). The 1.327 averages over an interaction and is compressed toward 1 on the constant side by
  the cap, so it is not a ratio of real interaction needs; unadjusted secondary simple effects: S128/S64 1.640 (1.240 to 2.169), C128/C64 1.074 (0.946 to 1.221).
- **F-083b** Grade: **unsupported** for each claim as stated (never evidence of no effect). Solo wins +2.625 of 75 for 128
  over 64 (interval +0.61 to +4.64, Holm p 0.080, category 4a): a gain of 5 wins or more is excluded at the unadjusted
  level and a smaller gain is not established. Iterations to the criterion: +156 fewer (-114 to +426, Holm p 0.73, 4a).
  Hours to the criterion, sleep-corrected: restricted geometric-mean ratio 1.246 (1.052 to 1.476), Holm p 0.080, 4a; uncorrected
  1.217 (1.008 to 1.469), Holm p 0.21, 4a. No update-efficiency gain and no time increase is established.
- **F-083c** Grade: **preliminary** (proposed; the reviewer may prefer supported or unsupported). Interactions: the 128-game
  penalty is larger on the schedule side, restricted geometric-mean ratio of ratios 1.526 (1.159 to 2.010), Holm p 0.031,
  category 3 on O3; size not resolved (half-width 1.23 times the margin) and partly mechanical (the constant side is
  censored at the horizon). O1 interaction -1.0 wins (-5.04 to +3.04, 4c) and O2 interaction -122 iterations (4a): not resolved.
  O4 interaction, sleep-corrected (primary): ratio 1.463 (1.042 to 2.053), Holm p 0.119, category 4a; uncorrected
  (sensitivity): 1.395 (0.957 to 2.034), Holm p 0.32, category 4c. Both readings are unresolved. "Not resolved" is never read as
  "the factors act independently".
- Descriptive (no grade): criterion attainment S64 8 of 8, S128 8 of 8, C128 4 of 8, C64 3 of 8; forced promotions per run
  0, 0.25, 0.375, 0.875 (S64, S128, C128, C64); two C128 runs stopped by the final-lesson patience rule, which is a
  registered censoring rule, not a failure; no operational failure in 32 runs.
- Exploratory (no grade): schedule main effect on iterations +1,189 fewer, on the restricted geometric mean of
  interactions 0.571; S128 - S64 on interactions 1.640 (1.240 to 2.169, unadjusted).
- Verification: the sleep correction touches O4 only; descriptive timing columns still include 2,230.5 s of sleep in
  f_s64_s45; a thermal emergency was logged during that run and is a possible, unmeasured confound for its timing, not for
  O1 to O3 (analyses/EXP6F_RESULTS.md sections 6 and 7).
- Consequence: the design's adoption rule (designs/EXP6F_DESIGN.md section 6) does not adopt 128 games per update; 64
  games stays the default and S64 the preferred configuration for later optimisation, with no claim that 64 is optimal.
- Sources: analyses/EXP6F_RESULTS.md, analyses/EXP6F_LOG.md, the frozen script analyses/scripts/exp6f/analysis.py (sha256
  cb516d2e...c78d5), the sleep wrapper analyses/scripts/exp6f/analysis_o4_sleep.py (sha256 f5c94daf...49b24),
  results/exp6f_analysis/an_corrected and an_frozen, results/f_{c64,c128,s64,s128}_s39..s46.
```

### 10.2 Proposed EXPERIMENT_REGISTRY.yaml changes for EXP-6F

```
  cells: 32 of 32
  outcome: "Stage 1 complete 2026-12-24, 32 of 32 cells, no failure or rerun. Criterion met S64 8/8, S128 8/8, C128 4/8, C64 3/8. Confirmatory family (Holm over eight): O3 batch main effect harm established (restricted geometric-mean ratio 1.327, 1.157 to 1.523, Holm p 0.0027) but not beyond the 25 percent threshold; O3 interaction non-zero (Holm p 0.031), size unresolved; O1, O2 and O4 main effects and the O1, O2 and O4 interactions inconclusive. O4 primary is sleep-corrected (f_s64_s45), the frozen uncorrected output is the sensitivity analysis; the O4 interaction reads 4a corrected and 4c uncorrected, stage-2 stop-a O4 S128-S64 reads 3 corrected and 4c uncorrected, the stage-2 aggregate is identical."
  pages: [designs/EXP6F_DESIGN.md, analyses/EXP6F_CALIBRATION.md, designs/EXP6F_FACTORIAL_PROPOSAL.md, designs/LR_DECAY_PER_GAME.md, analyses/EXP6F_LOG.md, analyses/EXP6F_RESULTS.md]
  status: complete (stage 1; stage 2 not authorised)
  findings: [F-083]
```
Also record under `notes`: "Deviation 1 (system sleep during f_s64_s45, ruled 2026-12-22) and a thermal-emergency record
for the same run; two C128 runs stopped by the registered final-lesson patience rule."

### 10.3 Proposed errata (for the owner; none applied)

1. **Timing columns** (section 6.2): the erratum line above.
2. **The label "stall"**: in future analysis output the line "stopped early (stall)" should read "stopped by the
   final-lesson patience rule (a registered censoring rule)", so it is not confused with the operational "stalled"
   classification of the orchestrator [D 9]. The frozen script is not edited; the page names the two runs.
3. **Stage log wording** (analyses/EXP6F_LOG.md): none needed. The stage log is accurate on the two stops and on the sleep.

## Files

Inputs read for this page: designs/EXP6F_DESIGN.md; analyses/EXP6F_LOG.md; the two analysis folders `an_corrected/` and
`an_frozen/` (every file named in the source table); `sleep_adjust.csv`; the ledger and cell logs; the trainer code
(`reinforce.py`, `comparison.py`, `experiments/orchestrate.py`); analyses/scripts/exp6f/analysis.py. Figures are in
`results/exp6f_analysis/an_corrected/figures/` (Kaplan-Meier, learning curves, wins by seed, survive seconds by order) and
are not copied here.
