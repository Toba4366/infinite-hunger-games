# Experiment 6D results: target-KL and the lesson learning-rate schedule, crossed, on the fresh seeds S2

Stage grade: **confirmatory** for the two main effects on the registered outcomes (eight fresh seeds, S2 = 23 to 30,
one code version); the interaction is **exploratory** by registration (designs/EXP6D_STATS_REVIEW.md 8, 10 item 3).
Section 1 is the pre-registered analysis, run by a script frozen before the last cell finished; section 2 is
exploratory and labelled so; section 3 is the validation record; section 5 is a proposal; section 6 is accounting.
Written 2026-12-14 after the 32nd cell finished at 15:29 and the frozen script ran.

Inputs: the frozen script [scripts/exp6d/analysis.py](scripts/exp6d/analysis.py) (sha256 7bf02887...fdbb2, frozen
2026-12-14 14:23 while `d_both_s30` was running; RESEARCH_DECISIONS.md 2026-12-14), outputs `runs.csv`,
`cells.csv`, `contrasts.csv`, `summary.md` and two figures; the plan [../designs/EXP6_DESIGN.md](../designs/EXP6_DESIGN.md)
2.4 and 1.7, [../designs/EXP6D_STATS_REVIEW.md](../designs/EXP6D_STATS_REVIEW.md) sections 1, 6, 7 and 10, and
[../designs/EXP6_DE_PLAN.md](../designs/EXP6_DE_PLAN.md) 2 and 3.4; the frozen manifest
`experiments/manifests/exp6d_interaction.yaml` (sha256 f22724c3...); the operations log [EXP6D_LOG.md](EXP6D_LOG.md);
the 32 run folders under `results/` (`results.csv`, `runs/ppo*/learning.json`, `promotions/promotions.csv`).

**In one paragraph.** The lesson learning-rate schedule (the rate restarts at 1e-3 at each promotion and decays by
`exp(-0.005 x iterations in the lesson)`) raised solo wins by **4.81 of 75** averaged over both KL levels (95 percent
interval +3.19 to +6.43; Holm p < 0.001) and brought the win criterion **1,455 iterations sooner** on the restricted
mean (interval +1,188 to +1,723). All 16 schedule runs met the criterion, against 3 of 16 without it. By the frozen
categories the efficiency gain is **category 1, practically meaningful at the lower bound**; the competence gain is
**category 4b, inconclusive on size**: a real improvement is shown, but its interval straddles the 5-win margin and
the point estimate sits 0.19 below it. The 4.81 is an average over the two KL levels; the simple effects,
exploratory, are +3.38 against the plain control (d_sched - d_control) and +6.25 with KL on (d_both - d_kl), so the
schedule's gain over the plain learner alone is clearly under the margin. Under the confirmation rule of EXP6_DE_PLAN.md 3.4 (a win difference of at
least 5) **no arm is confirmed by rule 3.4**, and 6E's base falls to the plain control unless the owner decides otherwise (section
5.3). "Confirmed" here always means confirmed by rule 3.4, the 6E-base rule; it is not a FINDINGS grade. Target-KL at 0.0145 had no detectable average effect on wins (-1.44, interval -3.06 to +0.18; category 5, equivalence within the margin,
**for the average over the two schedule levels only**; it is not an equivalence claim for KL without the schedule) but this average hides a pattern that is exploratory only: KL **alone** lowered wins
(8.6 to 5.75 mean; 3 of 8 runs reached beat 23 against 8 of 8 controls), while KL **with** the schedule changed
nothing (12.0 against 12.0). The interaction estimate is +2.88 wins (interval -0.36 to +6.11, Holm p 0.158),
inconclusive as registered; the paired robustness check disagrees (p 0.015) and the page reports both.

## 1. The pre-registered result

### 1.1 The cells

Four arms at each of eight seeds, one run a cell, 64 learning games an iteration, cap 3,150 iterations, 0.12.2.
`d_control` is cold PPO with the base settings only (constant rate 1e-3, no target-KL, no lesson schedule; entropy
bonus 0.001, retention games 5, discount 0.995, shared by all four arms); `d_kl` adds `target_kl 0.0145` (A\*, k_mild
from 6A);
`d_sched` adds the lesson schedule (`lr_schedule lesson`, `lr_lesson_decay 0.005`, S\* = decay_fast from 6C);
`d_both` adds both (RESEARCH_DECISIONS.md 2026-12-12).

Solo wins of 75 against 23 voting brains, by seed:

| Seed | d_control | d_kl | d_sched | d_both |
| --- | --- | --- | --- | --- |
| 23 | 9 | 9 | 15 | 14 |
| 24 | 12 | 9 | 13 | 14 |
| 25 | 10 | 1 | 13 | 10 |
| 26 | 6 | 0 | 11 | 7 |
| 27 | 6 | 4 | 9 | 13 |
| 28 | 5 | 7 | 8 | 10 |
| 29 | 6 | 7 | 10 | 14 |
| 30 | 15 | 9 | 17 | 14 |

| Arm | Mean wins (sd) | Pooled of 600 (Wilson 95%) | Criterion met | Restricted mean criterion time | Entered beat 23 | Population mean (sd), p against 0.25 | Training hours |
| --- | --- | --- | --- | --- | --- | --- | --- |
| d_control | 8.62 (3.54) | 69 (0.092 to 0.143) | 2 of 8 | 2,970 | 8 of 8 | 0.260 (0.064), 0.671 | 13.46 |
| d_kl | 5.75 (3.65) | 46 (0.058 to 0.101) | 1 of 8 | 3,080 | 3 of 8 | 0.167 (0.044), 0.001 | 12.71 |
| d_sched | 12.00 (3.07) | 96 (0.133 to 0.191) | 8 of 8 | 1,406 | 8 of 8 | 0.268 (0.067), 0.462 | 6.62 |
| d_both | 12.00 (2.67) | 96 (0.133 to 0.191) | 8 of 8 | 1,734 | 8 of 8 | 0.218 (0.035), 0.037 | 8.29 |

Solo chance is 1/24, about 3.1 wins of 75. The pooled counts and their Fisher tests against the control (d_kl 0.031,
d_sched and d_both 0.029) are a panel-level description, not a test: all 32 champions play the same 75 games
(review 6.1). Training hours are `train_seconds` from `results.csv`; the log's wall hours, which include the
tournaments, are 13.57, 12.80, 6.71 and 8.39. "Entered beat 23" counts a run that reached beat 23 or the generalise lesson after it, forced or not.

![Wins by seed](figures/exp6d_wins_by_seed.png)

### 1.2 Primary outcome, competence: solo wins of 75

The registered test is the two-way ANOVA with seed as a block (21 residual df) and Holm over three contrasts. The
interaction is the difference of differences, (B - S) - (K - C), in wins (review 1.2). Residual sd 2.20, well below
the planning sd of 3.56; the seed block mattered at S2 (seed F 5.75, p < 0.001, variance component 5.77), unlike at
S1 (review 1.4).

| Contrast | Estimate | 95% interval | p | Holm p | Category (review 7, margin 5) |
| --- | --- | --- | --- | --- | --- |
| Target-KL main effect | -1.44 | -3.06 to +0.18 | 0.079 | 0.158 | 5, equivalence (negligible effect), average over the two schedule levels only |
| Schedule main effect | **+4.81** | +3.19 to +6.43 | < 0.001 | < 0.001 | **4b, inconclusive on size** |
| Interaction (exploratory) | +2.88 | -0.36 to +6.11 | 0.079 | 0.158 | 4a, inconclusive |

Robustness checks (review 1.3 to 1.5), reported beside the verdict and never replacing it:

| Contrast | Paired p (7 df) | Paired interval | Welch p | Permutation p | Unblocked p (28 df) |
| --- | --- | --- | --- | --- | --- |
| Target-KL | 0.260 | -4.21 to +1.34 | 0.327 | 0.300 | 0.223 |
| Schedule | < 0.001 | +3.65 to +5.97 | < 0.001 | < 0.001 | < 0.001 |
| Interaction | **0.015** | +0.76 to +4.99 | | 0.300 | 0.223 |

Three things a reader must know about these numbers.

- **The KL and interaction rows are scaled copies of each other in this data set.** Because d_sched and d_both both
  average exactly 12.00, the KL main effect equals (K - C)/2 and the interaction equals -(K - C); the interaction is exactly
  twice KL's estimate in size with twice its standard error, so their t statistics have the same size and their p
  values coincide. This does not hold for the criterion time, where d_both and d_sched differ. This is arithmetic, not a script fault.
- **The interaction checks disagree.** The registered blocked test gives p 0.079 (Holm 0.158); the paired per-seed
  form, which uses only the interaction's own spread across seeds, gives 0.015. Review 1.3 fixed beforehand that a
  disagreement is reported, not resolved by picking one; the verdict follows the registered test.
- **The permutation check is weaker than planned when one lever is strong.** It reassigns all four labels within a
  seed, which is exchangeable only if no arm differs from any other. With a schedule effect near 5 wins in the data,
  the permuted KL and interaction contrasts pick up schedule differences, so their permutation p values (0.300) are
  conservative. The review stated the exchangeability condition but not its consequence when one lever is strong; the consequence
  is recorded here and in section 4.

The 90 percent interval for target-KL (TOST at 0.05, review 7 row 5) is -2.78 to -0.10, also inside the margin;
it is reported beside the verdict and is not the verdict.

**Simple effects (exploratory, not in the registered family).** Each pairwise difference with the blocked residual
(21 df) and the paired per-seed spread:

| Difference | Estimate | 95% interval (blocked) | Paired se | Paired p (7 df) |
| --- | --- | --- | --- | --- |
| d_sched - d_control (schedule, KL off) | +3.38 | +1.08 to +5.67 | 0.56 | < 0.001 |
| d_both - d_kl (schedule, KL on) | +6.25 | +3.96 to +8.54 | 0.75 | < 0.001 |
| d_kl - d_control (KL, schedule off) | -2.88 | -5.17 to -0.58 | 1.37 | 0.074 |
| d_both - d_sched (KL, schedule on) | 0.00 | -2.29 to +2.29 | 1.13 | 1.000 |

The schedule's main effect of 4.81 is lifted by the d_kl arm it rescues; against the plain control its gain is 3.4
wins. KL without the schedule does not exclude a harm of 5 wins (lower bound -5.17).

Category 5 for target-KL was expected to be reachable only for |E| < 2.4 at the planning sd (review 7); at the
observed residual sd of 2.20 the half-width is 1.62, so the band opened. The equivalence statement is about the
**average** of KL's effect over the two schedule levels, and section 2.1 shows that average combines a drop without
the schedule and none with it.

### 1.3 Primary outcome, efficiency: samples to the win criterion

Registered: the same blocked ANOVA on the restricted mean criterion time, min(iterations to criterion, 3,150), runs
at the cap entered at 3,150 and flagged; sign reversed so positive means sooner; margin 250 iterations (review 10
item 5). Residual sd 364 iterations.

| Contrast | Estimate (iterations sooner) | 95% interval | Holm p | Category (margin 250) |
| --- | --- | --- | --- | --- |
| Target-KL main effect | -219 | -487 to +48 | 0.206 | 4c, no meaningful improvement; harm not excluded |
| Schedule main effect | **+1,455** | +1,188 to +1,723 | < 0.001 | **1, practically meaningful (at the lower bound)** |
| Interaction (exploratory) | -217 | -753 to +318 | 0.409 | 4a, inconclusive |

Checks beside it: the main-effect log-rank stratified by the other factor gives schedule chi-square 30.7 (p < 0.001)
and KL 2.84 (p 0.092); the restricted mean differences with bootstrap intervals over runs are schedule -1,455
(-1,708 to -1,169) and KL +219 (-352 to +784). Both agree with the registered verdicts.

![Kaplan-Meier, time to the criterion](figures/exp6d_criterion_km.png)

The ladder climb (first iteration on beat 23, censored at 3,150; review 6.2): schedule log-rank chi-square 19.8
(p < 0.001), restricted mean 1,152 iterations sooner (-1,571 to -709); KL log-rank 6.39 (p 0.011), 450 later
(-112 to +1,010). KL's ladder effect comes from d_kl alone, where five of eight runs never reached beat 23.

### 1.4 Secondary outcomes: population rate and wall clock

Population rate (six copies in a 24-tribute field, chance **0.25**; ERRATUM_POPULATION_CHANCE.md). Observed: d_control
0.260 and d_sched 0.268 are above the line, d_kl 0.167 and d_both 0.218 below it; no arm's mean is statistically above
it. Statistically, by a one-sample t over each arm's eight runs (review 6.3 names it a reference, not a test of a
lever): d_kl is below the line (p 0.001, Holm-adjusted over the four arms 0.004); d_both's unadjusted p of 0.037
does not survive the adjustment (0.111), so it is observed below, not statistically below; d_control (0.671 unadjusted, 0.924
after Holm) and d_sched (0.462 unadjusted, 0.924 after Holm) are consistent with the line. The highest single run is d_control_s29 at 0.387. (Corrected
2026-12-21: the first version called both d_kl and d_both "below" the line without separating observed from
statistically supported, or adjusting for four arms.)

Wall clock (one code version, review 6.5): training hours per arm 13.46, 12.71, 6.62, 8.29. The schedule arms took
about half the time because their runs stopped on the criterion; seconds per iteration are not compared here.

### 1.5 The rules applied

- **Design 1.7 verdicts.** Schedule: inconclusive (category 4b: Holm p < 0.05 and L > 0, but E = 4.81 < 5 <= U).
  Target-KL: fails as a lever (category 5; the interval excludes +5). Interaction: inconclusive, exploratory.
- **Confirmation rule, EXP6_DE_PLAN.md 3.4** (this "confirmed" is the 6E-base rule's word, not the FINDINGS grade). An arm is confirmed when its main effect shows a win difference of at
  least 5 at Holm p < 0.05 with the criterion time not worse. `d_sched`'s schedule main effect is +4.81: **not
  confirmed**. `d_kl` is not confirmed; `d_both` needs both, so it is not confirmed. **No 6D arm is confirmed.**
- **The rule's reading of "at least 5".** The point estimate is the quantity the rule names; it is 4.81. Rounding
  it to 5 or reading the upper bound instead would change a frozen rule after the data, which the charter forbids
  without the owner (section 5.3).

## 2. Mechanism (exploratory)

Every number in this section comes from the run folders read after the analysis, not from the frozen script, and
none is a test of the levers. Scratch outputs: `exp6d/writeup/mechanism.csv`.

### 2.1 Why KL alone hurt and KL with the schedule did not

The KL monitor stops an update's passes early once the policy has moved by more than the target (0.0145).

| Arm | Mean per-iteration KL (mean of per-run means) | Share of updates stopped early | Mean passes of 4 |
| --- | --- | --- | --- |
| d_kl | 0.0159 (0.0137 to 0.0199 over runs) | 0.45 (0.33 to 0.55) | 3.19 |
| d_both | 0.0077 (0.0050 to 0.0103) | 0.10 (0.06 to 0.13) | 3.83 |

At the constant rate, the target bound in almost half of all updates, cutting the passes by about a fifth. Under the
schedule, the decaying rate already kept the policy's movement near half the target, so the monitor rarely fired and
d_both trained almost like d_sched. This is consistent with the observed pattern (a KL drop without the schedule, none
with it), and it is the over-damping alternative the design named for the interaction, seen in one cell rather than
as interference between the two levers. It is a description of eight runs an arm, not a demonstration of cause.

### 2.2 Forced promotions

Forced promotions over the eight runs of each arm (from EXP6D_LOG.md; `promotions.csv` records them as exit `patience`, and its counts per arm agree):
d_control 10 in 6 runs (beat 1 four, beat 3 two, beat 23 two, beat 7 one, hunt 1 passive one); d_kl 12 in 7 runs
(beat 1 five, hunt 1 passive five, beat 3 one, survive the rules one); d_sched 1 in 1 run (hunt 1 passive); d_both 6
in 4 runs (hunt 1 passive four, beat 1 two). The schedule arms were almost never forced through a beat lesson.

### 2.3 The learning rate under the schedule

The lowest rate a schedule run reached was between 7e-6 and 3e-4 across both schedule arms (mean of run minima
1.3e-4 for d_sched, 9e-5 for d_both); the final rate depended on how
long the last lesson ran, from 3.2e-5 (d_sched_s24) to 9.8e-4 (d_sched_s29). The schedule has no floor; 6C proposed
one as a separate lever.

### 2.4 The window against the batch, H-083 (exploratory secondary, computed after the analysis)

Review 6.4's secondary, computed on 2026-12-21 with the 6A frozen script's definitions (`scripts/exp6a/stage_analysis.py`:
the gap at each confirmation-batch row is the validation window's judged value minus the batch's share; a share as
recorded on the survival lessons, wins over games elsewhere), by a scratch script that copies that logic and leaves
the frozen script untouched (scratch `exp6d/h083/`). Median gap per lesson (median over runs of per-run medians; runs
in brackets):

| Lesson | d_control | d_kl | d_sched | d_both |
| --- | --- | --- | --- | --- |
| survive | 0.152 (8) | 0.247 (8) | 0.135 (8) | 0.163 (8) |
| survive the rules | 0.042 (8) | 0.182 (8) | 0.047 (8) | 0.059 (8) |
| hunt 1 passive | 0.167 (7) | 0.173 (3) | 0.149 (7) | 0.148 (4) |
| hunt 1 aggressive | -0.003 (8) | -0.031 (8) | 0.028 (8) | 0.040 (8) |
| beat 1 | 0.183 (8) | 0.263 (8) | 0.179 (8) | 0.208 (8) |
| beat 3 | 0.225 (8) | 0.254 (6) | 0.212 (8) | 0.125 (8) |
| beat 7 | 0.167 (8) | 0.179 (4) | 0.092 (8) | 0.033 (8) |
| beat 11 | 0.133 (8) | 0.100 (3) | 0.154 (8) | 0.058 (8) |
| beat 23 | 0.188 (8) | 0.183 (3) | 0.258 (8) | 0.200 (8) |
| pooled over run-lessons | 0.156 (71) | 0.217 (51) | 0.133 (71) | 0.125 (68) |

The window over-reads the fresh batch on the beat lessons in every arm: all 32 runs have a positive per-run beat gap,
and 136 of 144 beat run-lessons a positive median gap. Main effects over runs (16 against 16, Mann-Whitney, two-sided,
uncorrected): the per-run beat gap is lower with the schedule by one way of taking the per-run median (0.175 against
0.217, p 0.027) and not by the other (median over all beat rows, p 0.11); with target-KL it is higher by both (p 0.29
and 0.034), and KL runs have the lowest best beat-1 batch share (p 0.027); merit exits are more with the schedule (9.0
against 6.5, p 0.001) and fewer with KL (7.5 against 9.0, p 0.089). d_kl's figures for beat 7 to 23 rest on three or
four runs, and many run-lessons have fewer than three batches. Both levers move the policy less per update and the gap
persists, which is what H-083's selection mechanism (a running maximum of six-game means over-reads a noisy batch)
predicts; consistent with it, not a test of it.

### 2.5 Resampling review (post hoc, no verdict changed)

An independent review of the frozen script's permutation and bootstrap (2026-12-21; scratch `exp6d/resampling/`).
The frozen permutation reassigns all four labels within a seed, which tests that no arm differs from any other and is
conservative for KL and the interaction when the schedule effect is large; its Monte Carlo error at 10,000 draws is
about 0.005 at p 0.30. Permuting only the tested label within each seed-and-other-factor pair (65,536 arrangements,
exact) gives KL p 0.165 on wins, 0.108 on criterion time and 0.048 on the ladder climb; the schedule's p is below
0.001 throughout. An exact sign-flip of the eight per-seed interaction contrasts gives 0.031 on wins, in line with the
paired 0.015 and against the registered 0.079 (the disagreement section 1.2 already reports; the verdict follows the
registered test), and 0.49 and 0.66 on criterion time and climb. The bootstrap over runs ignores the seed blocking and
the other factor; here its intervals are too wide (KL criterion time sd 289 against the blocked 129 iterations)
because the seeds share a large positive variance (seed block F 5.75 on wins; the criterion-time block was not tabulated on this page). That direction is not general: with small or
negative within-seed covariance, ignoring the blocking can make intervals too narrow (wording corrected 2026-12-21 at
the owner's review). Seed-cluster bootstrap with studentised intervals and paired-t intervals give KL criterion time about -450
to +15 and the schedule about +1,150 to +1,900 iterations sooner; percentile and BCa intervals on eight clusters are too
narrow. The registered categories are unchanged. For later stages: exact within-pair permutation for main effects,
exact sign-flip for interactions, seed-cluster bootstrap with studentised or paired-t intervals, no bootstrap over runs
in a blocked design.

## 3. Validation record

- **Code.** 31 run folders record commit 5b1bcf0 (`v0.12.2-2-g5b1bcf0`); `d_control_s23` launched on 44ad934 with a
  dirty tree and finished on 5b1bcf0. `git diff --stat 44ad934 5b1bcf0 -- hunger_games experiments tests
  pyproject.toml` is empty, so all 32 runs used the same committed code. No software change entered the stage.
- **The two dirty flags (verified 2026-12-21).** The run folders' `code.describe` comes from `git describe --dirty`,
  which ignores untracked files; it reads clean for 31 runs and `-dirty` only for `d_control_s23`, whose modified
  tracked files at launch were the docs committed ten minutes later as 5b1bcf0 (docs only, 16 files under
  `docs/research/program/`). The orchestrator's ledger flag comes from `git status --porcelain`, which counts
  untracked files: it is false for `d_control_s24` and true for the other 31 cells, because from `d_control_s25` on
  the untracked progress log `analyses/EXP6D_LOG.md` sat in the working tree. Neither flag reflects a code change.
  Behavioural check: `d_control_s23`'s command, cut to 40 iterations, rerun on the current code (2026-12-21, scratch
  output) reproduced all 27 recorded learning columns exactly at every one of the 40 iterations (the two timing
  columns and `memory_mb` excluded), so the dirty launch ran the committed code.
- **Orchestration.** One launch at 2026-12-12 21:57, finished 2026-12-14 15:29; 32 of 32 done, no failure, stall or
  retry; the progress watchdog (900 s) never fired.
- **The analysis script.** Frozen before the last cell; checked on synthetic data only (contrasts against an ordinary
  least-squares fit with seed dummies, identical to four decimals; the log-rank against scipy.stats.logrank,
  identical). It refuses to run on an incomplete table.
- **Monitoring.** Descriptive arm means were reported in the session as cells finished; no test was run before the
  last cell.
- **Logging.** One log row (d_kl_s27) was filled by hand after a helper fault, from the orchestrator's stamps and the
  run folder; recorded in RESEARCH_DECISIONS.md 2026-12-14.

## 4. Limitations

- **Eight seeds.** The schedule's competence interval (+3.19 to +6.43) cannot separate "just under 5" from "just over
  5"; that is exactly what category 4b says.
- **One margin for every lesson.** The 5-win margin was set for the whole design; 4.81 against 5 is a near miss under a
  rule written before any data, and the page reports it as the rule reads.
- **The control.** S2's control met the criterion in 2 of 8 runs, as S1's did in 2 of 5; the efficiency contrast leans
  on six censored controls and seven censored d_kl runs, which the log-rank handles as censoring.
- **The permutation check** is conservative for KL and the interaction when the schedule effect is large (1.2).
- **The H-083 window-to-batch gap** was computed after the analysis (section 2.4), descriptive and uncorrected.
- **Population rates**: only d_kl is statistically below 0.25 after adjusting over the four arms; these are one-sample
  references over eight runs, not tests of a lever.

## 5. What changes, and what is proposed (nothing below is applied by this page)

### 5.1 Hypotheses touched

- RQ-057 (do target-KL early stopping and learning-rate schedules improve sample efficiency or stability for cold
  PPO): for the lesson schedule, **efficiency improved** (category 1) and **competence improved, size against the
  margin inconclusive** (category 4b); for target-KL 0.0145, no average effect within the margin on wins, and an
  exploratory drop without the schedule.
- RQ-075 (are the schedule and the KL stop complementary, redundant or antagonistic): inconclusive as registered;
  the exploratory pattern of section 2.1 looks like redundancy under the schedule and harm without it.
- RQ-048 (what the batch size buys) is 6E's question; 6D does not touch it.
- EXP6_DESIGN-H1 (each lever's main effect at least 5 wins): not shown for either lever; the schedule's 4.81 is
  category 4b.
- EXP6_DESIGN-H2 (additivity): neither shown nor refuted; by review 8 it is refutable only by an interference of about
  8 wins, and the estimate is +2.88.
- H-101 (a positive interaction): +2.88, inconclusive and exploratory; status stays untested.
- H-100 (the lesson-reset schedule) and H-080 (target-KL) are touched in the directions above.
- HYPOTHESES.yaml and EXPERIMENT_REGISTRY.yaml (no EXP-6D entry yet) are updated when this page is integrated, not by
  the page itself.

### 5.2 Proposed FINDINGS entry (F-082)

"Under the 64-game cold-PPO curriculum on 0.12.2 at eight fresh seeds, a learning rate that restarts at each promotion
and decays within the lesson (decay 0.005) reached the win criterion 1,455 iterations sooner on the restricted mean
(95 percent interval 1,188 to 1,723; 16 of 16 runs against 3 of 16) and raised solo wins by 4.81 of 75 (interval 3.19
to 6.43), averaged over target-KL on and off. Grade: **supported** for efficiency (one experiment with an adequate design:
eight fresh seeds, blocked, pre-registered; consistent in direction with 6C's exploratory efficiency lead at S1, decay
0.005, about 1,070 iterations sooner, and for whole-budget decay with 6B's; "confirmed" would need replication in a
further experiment); competence improvement **supported in direction only** (the main effect; against the plain control alone the
gain is 3.4 wins, exploratory), size relative to the 5-win margin **inconclusive**. Graded under the rubric's rule
that the confirmatory claim is the pre-registered main-effect test only. Target-KL 0.0145 had no average effect within the margin; its drop without the schedule is
exploratory."

### 5.3 Consequence for 6E (for the owner)

EXP6_DE_PLAN.md 3.4 says 6E's base is 6D's confirmed configuration, else the plain control. By the rule as frozen,
6E runs on **d_control** (eight new 128-game cells against the eight 64-game d_control cells, reused). The lead does
not change the rule. Two options are recorded for the owner:

1. **Apply the rule as frozen**: 6E on d_control. The question 6E answers (does a larger batch help the plain
   learner) stays clean, at the cost of running it on the configuration 6D found slower and weaker.
   The reviewer's simple effect strengthens this option's case: against the plain control the schedule added 3.4
   wins (exploratory), well under the margin; its large gain is on efficiency.
2. **Run 6E on d_sched**, labelled as an owner's decision taken after 6D's data: the schedule's efficiency gain is
   category 1 and its competence gain is significant, only the 5-win size is not shown. This changes a frozen rule
   after results, which the charter routes to the owner.

### 5.4 Follow-ups, listed and not added anywhere

- The H-083 window-to-batch gap on the 32 runs.
- A within-factor permutation (relabel only the factor under test) for future 2x2 stages.
- Target-KL with a higher target, or relative to the current rate, if KL is pursued at all.

## 6. Machine-hours

**41.46 h** by the ledger's `hours_used` (`results/exp6d_interaction.ledger.json`), against the manifest's 128 h cap
and the review's 52 h projection; training seconds sum to 41.08 h, the rest is tournaments and overhead. Against the
296 h authorisation: pilot 0.64, 6A 22.33, 6B 12.43, 6C 14.51, 6D 41.46, **91.37 h** in all; **204.6 h** remain. 7D's
2.0 h ran under its own 4 h authorisation and is not in this total.

## Files

Frozen outputs (scratch `exp6d/final/`): `runs.csv`, `cells.csv`, `contrasts.csv`, `summary.md`, `km_criterion.png`
and `wins_by_seed.png` (copied to `figures/exp6d_criterion_km.png` and `figures/exp6d_wins_by_seed.png`).
Exploratory (scratch `exp6d/writeup/`): `mechanism.csv`, `mechanism.txt`.

## Review

2026-12-14, an independent statistical reviewer and a fact and terminology cross-check, both read-only, neither
given the lead's conclusions beyond the page. **Verdicts: accurate after fixes (statistics); one factual error and
four terminology issues (cross-check). All fixes applied.**

- **Recomputed from the raw run folders with the reviewer's own code** (not the frozen script): the per-seed wins,
  cell means and sds, pooled counts, Wilson intervals and Fisher p (0.031, 0.029, 0.029), criterion counts and
  restricted means, beat-23 entries, population means and p against 0.25, training hours; the blocked ANOVA
  (residual sd 2.20, seed F 5.75) and all six contrasts with intervals, p and Holm; paired, Welch and unblocked p;
  the stratified log-rank statistics and the restricted mean differences; the mechanism table and forced counts. All
  agree. The bootstrap intervals and the permutation p were not rerun; the permutation test's conservative direction
  was reasoned through.
- **Categories and the rule.** Every category follows review section 7; "no arm confirmed by rule 3.4, 6E on
  d_control" is the correct mechanical reading, and reading the pairwise d_sched - d_control instead gives 3.4, lower
  still.
- **Fixed after review.** The d_control description (it carries no k_mild setting; k_mild is the d_kl lever); the
  simple effects added (exploratory), showing the 4.81 main effect is lifted by the d_kl arm; the KL category 5
  qualified as an average over the schedule levels; the 90 percent TOST interval added; "replicating 6B and 6C"
  replaced by "consistent in direction with 6C's exploratory lead"; "confirmed" disambiguated from the FINDINGS
  grade; the hypotheses EXP6_DESIGN-H1, H2, H-101, H-100 and H-080 named; the rate minima corrected to 7e-6 to 3e-4;
  the KL column labelled as a mean of per-run means; the hours column's source stated beside the log's wall hours;
  the permutation sentence reworded (the review stated the exchangeability condition, not its consequence).
