# Experiment 6B results: learning-rate schedules over the whole budget for cold PPO

Stage grade: **screening** (five seeds, S1). Section 1 is the pre-registered analysis of a screening stage, run by the
frozen script exactly as planned; it is the stage's confirmatory statement and nothing in it is reported as a
confirmed lever. Sections 2 and 3 are **exploratory** and are labelled so paragraph by paragraph. Written 2026-12-11
after the tenth schedule cell finished at 22:40.

Inputs: the frozen script [scripts/exp6a/stage_analysis.py](scripts/exp6a/stage_analysis.py) (commit a66e7b3, written
for 6A before any treatment outcome was analysed and not edited since; its [README](scripts/exp6a/README.md) explains
every column) run on the complete stage at 22:45 with `--arms linear,cosine`, outputs `cells.csv`, `by_lesson.csv`,
`contrasts.csv`, `summary.md`; the plan [../designs/EXP6_DESIGN.md](../designs/EXP6_DESIGN.md) sections 1.2 to 1.7 and
2.2; the additions of [../designs/EXP6_STATS_REVIEW.md](../designs/EXP6_STATS_REVIEW.md) section 5 (the rows the
script implements); the decision categories of [../designs/EXP6D_STATS_REVIEW.md](../designs/EXP6D_STATS_REVIEW.md)
section 7, which 6B keeps only as a labelled secondary reading because its manifest and script were frozen with the
6A rules; the control reuse [../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md); the operations log
[EXP6B_LOG.md](EXP6B_LOG.md); the raw `learning.json` and `promotions/promotions.csv` of the fifteen run folders under
`results/`. The exploratory tables of section 2 come from a scratch script (`schedule_analysis.py`, kept with the
stage's scratch files under `exp6b/writeup/`, read-only over `results/`); every number in section 1 is the frozen
script's. The KL columns of `by_lesson.csv` are empty for every 6B run because no 6B arm carried a KL monitor
(`target_kl` is unset in every cell), so no KL figure appears on this page.

**In one paragraph.** Neither schedule separated from the constant rate on the primary competence outcome at five
seeds, and both separated on the pre-registered ladder secondary. `linear` (1e-3 to 1e-4 over 3,150 iterations) won
2.6 more solo games of 75 than the control (95 percent interval -1.75 to +6.95; Holm-adjusted Welch p 0.371);
`cosine` won 1.0 more (-4.2 to +6.2; Holm p 0.669). Every one of the ten schedule runs met the win criterion, at
1,568 to 2,405 iterations, against two of five controls; the restricted mean time to the criterion was 847 (linear)
and 835 (cosine) iterations sooner (bootstrap intervals -1,340 to -266 and -1,310 to -255; log-rank p 0.0197 for
each). The success rule needs both a win difference of at least 5 at Holm p below 0.05 and a criterion time not
worse, so both verdicts are **inconclusive**, not success. At five seeds the stage was built to detect a difference
of about 7 wins (a planning figure at the control's sd of 3.56; section 1.5), so a gain of 1 to 3 wins is neither
shown nor excluded. No schedule run ever reached its floor: the runs stopped at rates between 2.4e-4 and 5.5e-4,
every late lesson (beat 7, beat 23) was entered at 3.6e-4 to 7.2e-4 and passed by merit at 2.9e-4 to 7.1e-4, and
entropy followed the lesson, not the rate. By the registered selection rule `linear` (10.8 mean wins) is
6B's nominee for S\* against 6C's best.

## 1. The pre-registered result (confirmatory analysis of a screening stage)

### 1.1 The cells

Fifteen runs: five controls (four archived 0.11.1 `batch64` cells at seeds 16, 19, 20 and 21, plus `control_s22` on
0.12.1; section 4) and ten treatment cells on 0.12.1. Every run is 150 + 3,000 iterations of cold PPO at 64 games per
update on the combat lessons, capped at 3,150 and stopping early on the criterion, then a 75-game solo tournament
against 23 voting brains and a 75-game six-copy population tournament on the common panel (game seeds 50000 to
50074 for every run). The treatment arms set `lr_schedule` to `linear` or `cosine` with `lr_min` 1e-4 and `lr_horizon`
3150, so that the rate would reach a tenth of its starting value at the cap; the value step decays by the same
factor (`hunger_games/training/reinforce.py`, `scheduled_learning_rate`).

| Arm | Seed | Iterations | Criterion met (iteration) | Forced lessons | Final lesson | Entered beat 23 | Merit exits | Solo wins of 75 | Population rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 16 | 3,150 | no | beat 7 | beat 23 | 2,362 | 7 | 11 | 0.280 |
| control | 19 | 3,150 | no | beat 1, beat 7 | beat 23 | 2,566 | 6 | 9 | 0.200 |
| control | 20 | 1,808 | yes (1,808) | beat 3 | generalise | 1,710 | 8 | 5 | 0.240 |
| control | 21 | 2,836 | yes (2,836) | beat 23 | generalise | 1,745 | 8 | 12 | 0.280 |
| control | 22 | 3,150 | no | beat 7 | beat 23 | 2,566 | 7 | 4 | 0.213 |
| linear | 16 | 1,880 | yes (1,880) | none | generalise | 1,865 | 9 | 10 | 0.267 |
| linear | 19 | 2,326 | yes (2,326) | beat 1 | generalise | 1,693 | 8 | 13 | 0.227 |
| linear | 20 | 2,405 | yes (2,405) | none | generalise | 1,612 | 9 | 11 | 0.160 |
| linear | 21 | 1,570 | yes (1,570) | none | generalise | 1,529 | 9 | 10 | 0.253 |
| linear | 22 | 1,679 | yes (1,679) | none | generalise | 1,364 | 9 | 10 | 0.187 |
| cosine | 16 | 2,233 | yes (2,233) | hunt 1 passive | generalise | 2,014 | 8 | 13 | 0.187 |
| cosine | 19 | 2,123 | yes (2,123) | beat 1 | generalise | 1,741 | 8 | 12 | 0.267 |
| cosine | 20 | 2,336 | yes (2,336) | beat 1 | generalise | 1,872 | 8 | 6 | 0.240 |
| cosine | 21 | 1,568 | yes (1,568) | hunt 1 passive | generalise | 1,489 | 8 | 10 | 0.267 |
| cosine | 22 | 1,661 | yes (1,661) | none | generalise | 1,216 | 9 | 5 | 0.267 |

Arm means of solo wins: control 8.2 (sd 3.56), linear 10.8 (sd 1.30), cosine 9.2 (sd 3.56); n = 5 each. "Forced"
means the 1,000-iteration patience promoted the learner without a passed confirmation batch; "merit exits" counts
lessons left by a passed batch (a run has ten lessons at most). Every schedule run finished on `generalise`, the
lesson after beat 23, which is where the criterion is judged.

![solo wins by seed](figures/exp6b_wins_by_seed.png)

### 1.2 Primary outcome, competence: solo wins of 75

The pre-registered test is Welch's t per arm against the control, Holm over the two arms. The paired-by-seed display
(paired t, exact sign-flip, bootstrap over the five pairs) is shown beside it and is not a test (STATS_REVIEW row 3);
with five pairs the sign-flip p cannot go below 2/32 = 0.0625.

| | linear | cosine |
| --- | --- | --- |
| Control wins by seed 16, 19, 20, 21, 22 | 11, 9, 5, 12, 4 | 11, 9, 5, 12, 4 |
| Arm wins by seed | 10, 13, 11, 10, 10 | 13, 12, 6, 10, 5 |
| Paired differences by seed | -1, +4, +6, -2, +6 | +2, +3, +1, -2, +1 |
| Mean difference, arm minus control (n 5 v 5) | **+2.6** | **+1.0** |
| 95 percent t-interval of the difference | -1.75 to +6.95 | -4.20 to +6.20 |
| Hedges' g | +0.88 | +0.25 |
| Welch's t, two-sided p | 0.185 | 0.669 |
| Welch p, Holm over the two arms | **0.371** | **0.669** |
| Mann-Whitney exact p (check) | 0.421 | 0.548 |
| Paired t p / sign-flip p | 0.205 / 0.250 | 0.298 / 0.375 |
| Paired bootstrap 95 percent interval (10,000 over the five pairs) | -0.4 to +5.6 | -0.6 to +2.2 |
| Pooled 375-game rate, arm (Wilson 95 percent) | 0.144 (0.112 to 0.183) | 0.123 (0.093 to 0.160) |
| Pooled rate, control | 0.109 | 0.109 |
| Fisher's exact on the pooled counts (descriptive) | 0.187 | 0.649 |

Both intervals cover zero and +5, so under the design's item 5 each arm is "no evidence" either way; under the
6D categories (EXP6D_STATS_REVIEW section 7, a secondary reading here) both are category 4a, inconclusive. The
linear arm's interval is narrower than 6A's because its five runs scored 10 to 13 (sd 1.30), and Welch's t uses the
sample standard deviations; the paired bootstrap reaches 5.6 on the upper side. The pooled rates are a panel-level
description ("on these 75 games"), not a second test; the run is the unit (design 1.5, overdispersion).

### 1.3 Primary outcome, efficiency: samples to the win criterion

The censoring pattern is the reverse of 6A's: zero of ten schedule runs reached the cap without the criterion,
against three of five controls. The design (1.6) placed the within-stage criterion time among the exploratory
outcomes because five against five yields too few events for a log-rank test; here the arms contribute five events
each and the control two, and the statistic is reported as the design asked, with the Kaplan-Meier curves and the
restricted mean.

| | linear | cosine |
| --- | --- | --- |
| Runs meeting the criterion, arm / control | 5 of 5 / 2 of 5 | 5 of 5 / 2 of 5 |
| Iterations at the criterion | 1,880; 2,326; 2,405; 1,570; 1,679 | 2,233; 2,123; 2,336; 1,568; 1,661 |
| Restricted mean iterations to the criterion at 3,150, arm / control | 1,972 / 2,819 | 1,984 / 2,819 |
| Difference (negative is sooner), bootstrap 95 percent over runs | **-847** (-1,340 to -266) | **-835** (-1,310 to -255) |
| Log-rank p | 0.0197 | 0.0197 |
| Fisher one-sided p (arm meets it more often) | 0.083 | 0.083 |
| In training games (x 64) and steps (x about 4,700 a game) | -54,200 games, about -2.5 x 10^8 steps | -53,400 games, about -2.5 x 10^8 steps |

![Kaplan-Meier of the criterion time](figures/exp6b_criterion_km.png)

Both arms reached the criterion sooner on the point estimate and both bootstrap intervals exclude zero. The two
log-rank p values are identical because the ten schedule event times fall in the same places relative to the
control's two events and three censorings; the statistic is carried by the controls' censoring (three of five never
met the criterion), not by a difference among runs that did (section 5, item 3). Fisher's exact on 5 of 5 against 2
of 5 cannot reach 0.05 (STATS_REVIEW row 7).

Powered efficiency proxy, the ladder climb (iterations to enter beat 23; every run in every arm entered it; Welch's
t, Holm over the arms) and the proposed merit-exit count (Mann-Whitney; STATS_REVIEW row 8, not pre-registered):

| | linear | cosine |
| --- | --- | --- |
| Entered beat 23, runs | 5 of 5 | 5 of 5 |
| Mean iterations to enter beat 23, arm minus control (2,190) | **-577** (1,613) | **-523** (1,666) |
| Welch p / Holm | 0.037 / 0.073 | 0.063 / 0.073 |
| Merit exits per run, arm minus control (means 8.8, 8.2 against 7.2) | **+1.6**, Mann-Whitney p 0.016 | +1.0, p 0.095 |

The ladder climb is the outcome the design powered (five seeds detect about 871 iterations, STATS_REVIEW 1.2); the
observed differences of 523 to 577 are below that and do not reach the Holm level.

### 1.4 Secondary outcomes: population rate and wall clock

| | linear | cosine |
| --- | --- | --- |
| Population rate, arm mean minus control mean (0.219, 0.245 against 0.243) | -0.024, Mann-Whitney p 0.421 | +0.003, p 1.00 |
| Hours, seed-22 pair only (arm cell minus `control_s22` 2.38 h) | -1.27 h (1.12 h) | -1.24 h (1.15 h) |
| Hours to the criterion, seed-22 pair (the control did not meet it) | 1.12 h | 1.15 h |
| Hours, arm mean over five cells (descriptive; no control mean exists, condition 1) | 1.25 h (0.91 to 1.73) | 1.16 h over four cells (0.79 to 1.39), `cosine_s16` excluded |

Wall clock is compared against `control_s22` only (section 4); the archived controls' hours are blanked in
`cells.csv`. `cosine_s16`'s training clock of 4.80 h is **perturbed and excluded**: the laptop lid was closed from
14:06 to 17:34 on 2026-12-11 and the machine slept for about 3.5 h in the middle of the run (EXP6B_LOG.md, the
sleep incident). Its `learning.json` shows the sleep exactly: sixteen rows between iterations 1,924 and 1,979, all
on beat 3, carry 117 to 1,077 seconds each and sum to 3.31 h; the other 2,217 rows sum to 1.35 h, and the ledger's
monotonic clock, which does not advance in sleep, recorded 1.40 h. Its iterations, games and tournament are
unaffected. The frozen script's hours contrast uses the seed-22 pair alone, so no figure in `contrasts.csv` touches
it. Because every arm plays 64 games an update and the update is a fraction of a percent of an iteration, hours
track iterations and the lesson reached, not the lever (design 1.3; section 2.6 below).

### 1.5 The verdict rule applied

Design 1.7, with the reading recorded in RESEARCH_DECISIONS.md 2026-12-08: an arm **beats the control** when the
Holm-adjusted Welch p is below 0.05, the win difference is at least +5 and the restricted mean criterion time is not
worse; it **fails** when the 95 percent interval of the win difference lies wholly below +5; anything else is
**inconclusive**.

| Arm | Win difference | Interval | Holm p | Restricted mean difference | Verdict |
| --- | --- | --- | --- | --- | --- |
| linear | +2.6 | -1.75 to +6.95 (upper bound above +5) | 0.371 | -847 (not worse) | **inconclusive** |
| cosine | +1.0 | -4.20 to +6.20 (upper bound above +5) | 0.669 | -835 (not worse) | **inconclusive** |

Plainly: the primary competence outcome does not separate either schedule from the constant rate at five seeds,
while the efficiency outcome does, in the schedules' favour, on every run. The rule requires both, so neither arm
is a success. The stage was sized to rank levers, not to confirm one: at the control's sd of 3.56 it detects about 7
wins (7.2 at alpha 0.05, 8.3 at the Holm level; STATS_REVIEW 1.2), and an observed difference of 0 to 6 wins is
inconclusive by construction (row 5). Both figures are prospective, computed from the control's sd before the arms
were seen, and they are the right ones to quote for what the stage could find; a "power" recomputed from the
observed sds and the observed difference is a function of the p value and is not quoted. The row 5 band is
conditional on an observed pooled sd of 3.56, which the cosine arm matched exactly (sd 3.56) and the linear arm did
not (sd 1.30, Welch df 5.1): at the linear arm's observed sds the smallest difference significant at the Holm level
would have been about 5.3 wins rather than 6.2, so its inconclusive band was about 0 to 5. Its +2.6 sits inside
either band and the verdict does not change. The data are consistent with a small gain in competence, with none, and
(for cosine) with a small loss; they are not consistent with the schedules reaching the criterion later.

Variance re-estimate (design rule 4): control solo-win sd 3.56 over five runs; pooled within-arm residual sd 3.01
over fifteen runs (12 df). Both are under the 4.0 that would escalate 6D's seed count.

Dependence (STATS_REVIEW 2.1, row 15): the control arm of 6A, 6B and 6C is one set of five runs, so the three stages'
primary contrasts are correlated about 0.5 through it. A low control draw raises all six treatment contrasts together.
The control's five values are shown beside each arm's five above; the control's 8.2 is a touch below the design's
planning mean of 9.25 because `control_s22` scored 4, and the same draw gave 6A's `k_mild` its +1.8.

## 2. The schedule mechanism (exploratory)

Every statement in this section is descriptive, made after the outcomes were seen, over ten treatment runs and five
controls. The recorded `extra_learning_rate` equals the formula of `scheduled_learning_rate` at every lesson entry
(largest absolute difference 0.0 over the ninety-nine entries), and it is continuous across the extension boundary at
iteration 150 (the pilot's check 4, F-077, holds in every full-length run).

### 2.1 The learning rate at each promotion and at the criterion

The design's extra check (2.2): a run that stops on the criterion never visits the low end of its schedule, so the
schedule's effective shape depends on the outcome. Every schedule run stopped early, so **no run reached the 1e-4
floor**. The rate at the last update was 4.6e-4, 3.4e-4, 3.1e-4, 5.5e-4, 5.2e-4 for linear (seeds 16, 19, 20, 21, 22)
and 2.8e-4, 3.2e-4, 2.4e-4, 5.5e-4, 5.1e-4 for cosine; the lowest rate any run trained at was 2.4e-4
(`cosine_s20`, iteration 2,335). The realised levers were therefore "1e-3 decaying to 3.1e-4 to 5.5e-4" and "1e-3
decaying to 2.4e-4 to 5.5e-4", a third to a half of the top rate, not a tenth.

The two shapes differ in when they decay. Linear falls to 0.9e-3 by iteration 350; cosine holds above 0.9e-3 until
about iteration 680 and crosses the linear line at the midpoint (1,575, both at 5.5e-4), after which it is the lower
of the two. The criterion iterations (1,568 to 2,405) straddle that crossing, which is why the cosine runs ended at
slightly lower rates than the linear runs that stopped at the same iteration.

Learning rate (x 1e-4) at the entry of each lesson, per run (`lr_entry_wide.csv`):

| Arm | Seed | hunt 1 passive | beat 1 | beat 3 | beat 7 | beat 11 | beat 23 | generalise | At the criterion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linear | 16 | 9.70 | 8.52 | 6.02 | 5.94 | 4.69 | 4.67 | 4.66 | 4.63 |
| linear | 19 | 9.64 | 8.58 | 5.72 | 5.20 | 5.18 | 5.16 | 3.67 | 3.36 |
| linear | 20 | 9.73 | 8.75 | 6.70 | 5.48 | 5.44 | 5.39 | 5.07 | 3.13 |
| linear | 21 | 9.36 | 8.27 | 7.75 | 7.03 | 5.65 | 5.63 | 5.59 | 5.52 |
| linear | 22 | 9.68 | 8.95 | 7.01 | 6.36 | 6.12 | 6.10 | 5.46 | 5.21 |
| cosine | 16 | 9.95 | 7.34 | 3.99 | 3.64 | 3.62 | 3.59 | 2.93 | 2.76 |
| cosine | 19 | 9.86 | 9.28 | 5.51 | 5.22 | 4.82 | 4.76 | 3.20 | 3.17 |
| cosine | 20 | 9.98 | 9.55 | 6.05 | 5.25 | 4.26 | 4.19 | 4.14 | 2.41 |
| cosine | 21 | 9.93 | 7.20 | 6.20 | 6.10 | 6.01 | 5.89 | 5.82 | 5.54 |
| cosine | 22 | 9.91 | 9.37 | 9.03 | 7.19 | 7.11 | 7.08 | 5.23 | 5.12 |

![learning rate per iteration with promotions](figures/exp6b_lr_schedule.png)

Reading: the first three lessons were entered at 0.93e-3 or above in every run, that is, at the control's rate to within
7 percent, and left at 8.3e-4 or above except in the two cosine runs forced through hunt 1 passive, which left it at
7.4e-4 (seed 16) and 7.2e-4 (seed 21). Beat 1 was entered at 7.2e-4 to 9.6e-4. The decay only becomes material from beat
3 onward (4.0e-4 to 9.0e-4 at entry), and the late lessons beat 7 to beat 23 were entered at 3.6e-4 to 7.2e-4. So the
schedules' early ladder is the control's ladder, and whatever they changed, they changed on beat 3 and later.

### 2.2 Were the lessons passed at lower rates passed with fewer confirmation attempts?

Confirmation attempts (60-game batches triggered when the validation window crosses the bar) per run and lesson, from
`promotions.csv`; the median over the five runs of each arm, with the Mann-Whitney p of each arm against the control
over runs (`attempts_mw.csv`):

| Lesson | Control, median attempts (durations, median iterations) | linear (durations) | MW p | cosine (durations) | MW p |
| --- | --- | --- | --- | --- | --- |
| survive | 9 (112) | 8 (107) | 0.40 | 15 (137) | 0.92 |
| hunt 1 passive | 12 (421) | 14 (365) | 0.42 | 6 (344) | 0.25 |
| beat 1 | 19 (499) | 42 (718) | 0.42 | 37 (767) | 0.42 |
| beat 3 | 7 (201) | 10 (227) | 0.92 | 5 (83) | 0.55 |
| beat 7 | 52 (1,000) | 9 (84) | 0.21 | 2 (20) | 0.036 |
| beat 11 | 2 (31) | 1 (6) | 0.007 | 1 (15) | 0.007 |
| beat 23 | 17 (584) | 4 (115) | 0.14 | 10 (170) | 0.40 |
| Total per run | 116 (116, 153, 60, 99, 160) | 85 (144, 99, 83, 84, 85) | 0.35 | 73 (72, 151, 95, 46, 73) | 0.22 |

The answer is yes for the late lessons and no as a property of the rate. On beat 7 and beat 23, entered at 3.6e-4 to
7.2e-4, the schedule runs used a median of 2 to 10 attempts against the controls' 52 and 17, but the controls' counts
are the counts of runs that sat on those lessons for 584 to 1,000 iterations triggering batch after batch (three
controls were forced through beat 7 after 52 to 63 failed attempts; one through beat 23 after 27). Attempts follow
time on the lesson. On beat 1, entered at 7.2e-4 to 9.6e-4, the schedule runs took **more** attempts (medians 42 and
37 against 19) and longer (718 and 767 iterations against 499). Within the schedule arms, the lessons exited by merit
show no monotone relation between the rate at exit and the attempts it took: median 6 attempts above 8e-4 (37
run-lessons), 6 between 6e-4 and 8e-4 (16), 1 between 4e-4 and 6e-4 (25), 10 below 4e-4 (7); the bands are different
lessons (the top band is the survival and hunt lessons, the bottom band is mostly beat 23), so the comparison is
lesson against lesson, not rate against rate. Attempts per 100 iterations on the four hard lessons (beat 1, beat 3,
beat 7, beat 23) were higher in the schedule arms (5.8 linear, 5.4 cosine, 3.5 control; each the median over the
arm's twenty run-lessons, not over its five runs, so the unit is a run-lesson and no test is made), that is, their
windows crossed the bar more often per iteration spent; the confounding with lesson length is the same.

### 2.3 The forced-lesson pattern

Forced promotions (patience exits) per lesson, summed over the five ledgers of each arm; every run of every arm
entered every lesson through beat 23, and all ten schedule runs reached `generalise` against two controls
(`forced_by_lesson.csv`):

| Arm | hunt 1 passive | beat 1 | beat 3 | beat 7 | beat 23 | Total forced | Merit exits, mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| control | 0 | 1 | 1 | 3 | 1 | 6 | 7.2 |
| linear | 0 | 1 (seed 19) | 0 | 0 | 0 | 1 | 8.8 |
| cosine | 2 (seeds 16, 21) | 2 (seeds 19, 20) | 0 | 0 | 0 | 4 | 8.2 |

The controls' forced promotions are on the late lessons (beat 7 three times, beat 23 once); the schedule arms' are
all on the early ones, entered at rates of 8.6e-4 to 9.9e-4: the cosine arm's two hunt 1 passive stalls began
at iterations 147 and 181 at a rate of 9.9e-4, so the decay cannot have caused them. On beat 1 the counts are 1, 1, 2
of 5 (control, linear, cosine) and seed 19 was forced through it in all three arms. The design's alternative (a),
"the late small steps starve the learner on beat 23 so the criterion comes later or never", did not occur: beat 7
and beat 23 were passed by merit in 10 of 10 schedule runs, entered at rates of 3.6e-4 to 7.2e-4 and passed at
2.9e-4 to 7.1e-4 (the rate at the last update on the lesson), in 5 to 486 and 5 to 523 iterations, where the
controls at 1e-3 passed beat 7 by merit in 2 of 5 and beat 23 in 1 of 5 (three more, seeds 16, 19 and 22, were
still on beat 23 at the cap, and seed 21 was forced through it).

![ladder](figures/exp6b_ladder.png)

The ladder figure shows the shape: the three arms are interleaved up to beat 3 and the schedule runs then climb
beat 7, beat 11 and beat 23 in a few hundred iterations where three controls stall for the patience. Median
iterations to enter each lesson over the five runs: beat 1 at 601 (control), 497 (linear), 573 (cosine); beat 3 at
1,274, 1,154, 1,453; beat 7 at 1,542, 1,420, 1,631; beat 23 at 2,362, 1,612, 1,741.

### 2.4 Entropy against the control

H1's mechanism was that the late small steps stop the policy being knocked off a good region by one bad batch; if so a
decaying rate should hold entropy up where the constant rate sharpens. It did not, at these rates. Entropy
(nats, mean over the updates of a lesson, median over the runs that spent at least 20 updates there), each arm against
the control by Mann-Whitney over runs (`entropy_by_lesson.csv`); and the 50-update mean entropy at matched iterations,
which every run reached (`entropy_matched.csv`):

| Lesson | Entropy: control / linear / cosine | MW p (linear, cosine) |
| --- | --- | --- |
| survive | 1.83 / 1.91 / 1.83 | 1.00, 0.84 |
| hunt 1 passive | 1.07 / 1.10 / 1.05 | 0.42, 0.69 |
| beat 1 | 0.67 / 0.67 / 0.62 | 0.84, 0.22 |
| beat 3 | 0.73 / 0.74 / 0.66 | 0.42, 0.42 |
| beat 7 | 0.81 / 0.78 (3 runs) / 0.75 (3) | 0.39, 0.57 |
| beat 23 | 0.85 / 0.85 (3) / 0.80 (3) | 1.00, 0.39 |

| Iteration | Mean entropy, control / linear / cosine (sd) | MW p (linear, cosine) |
| --- | --- | --- |
| 250 | 1.16 / 1.20 / 1.31 (0.17, 0.15, 0.18) | 0.84, 0.31 |
| 500 | 0.83 / 0.89 / 0.88 (0.09, 0.13, 0.12) | 0.69, 0.31 |
| 1,000 | 0.69 / 0.66 / 0.65 (0.06, 0.06, 0.07) | 0.55, 0.22 |
| 1,500 | 0.73 / 0.73 / 0.69 (0.04, 0.10, 0.11) | 1.00, 0.42 |

Final entropy at the last update: control 0.81 to 0.87 at the cap or the criterion; linear 0.78 to 0.84; cosine 0.73 to
0.88. The slope of entropy over iterations 1,000 to 1,500 is slightly positive in every arm (+0.12, +0.20, +0.07 nats
per 1,000 iterations; p 0.69 and 0.84 against the control). Entropy in these runs is set by the lesson: it falls from
2.7 to about 0.65 by beat 1 in every arm and rises to about 0.8 on the large fields, and the schedule runs sit on the
controls' curves within 0.1 nats at every lesson and at iterations 500, 1,000 and 1,500; the one wider gap is iteration
250, where the cosine arm's mean was 0.15 nats above the control's (1.31 against 1.16, p 0.31). The schedule's
stabilising mechanism, if it exists, is not visible in entropy at rates above 2.4e-4.

![entropy](figures/exp6b_entropy.png)

### 2.5 Seconds per iteration by lesson

The code paths are identical across arms (the schedule is one multiplication per update), so any per-iteration
difference is the lesson's field size and the machine's week. Median seconds per iteration per lesson, the median
over each arm's five runs, against `control_s22` only (the archived controls ran 0.11.1 code on a shared machine at
4 to 10 s an iteration, 29 s on `batch64_s16`'s beat 7, and are not a wall-clock control; CONTROL_REUSE section 5):

| Lesson | `control_s22` | linear (five runs) | cosine (five runs) |
| --- | --- | --- | --- |
| survive | 2.38 | 2.10 | 2.15 |
| hunt 1 passive | 1.24 | 1.10 | 1.18 |
| beat 1 | 1.37 | 1.29 | 1.17 |
| beat 3 | 1.79 | 1.74 | 1.54 |
| beat 7 | 2.55 | 2.50 | 2.42 |
| beat 11 | 3.24 | 3.33 | 3.15 |
| beat 23 | 5.11 | 4.92 | 4.61 |
| generalise | (not reached) | 4.49 | 4.20 |

The schedule runs were 2 to 12 percent faster per iteration on every lesson but beat 11; `control_s22` shared the
CPU with parallel agents until 01:00 on its first night ([EXP6A_LOG.md](EXP6A_LOG.md)), which is the likelier cause
than anything in the arms. The cost rises fourfold from hunt 1 passive to beat 23 because the field grows from 1 to
23 opponents, so a run's hours depend on how long it spends on the late lessons: the schedule runs' whole-run median
seconds per iteration were 1.27 to 1.90 against `control_s22`'s 2.38, not because any iteration was cheaper but
because they spent 115 to 523 iterations on beat 23 where the control spent 584. `cosine_s16`'s beat 3 median
excluding the sixteen sleep rows is 1.88 s, the same as its siblings.

### 2.6 The schedule against the curriculum: does the decay reach the late lessons at a rate that still learns?

The mandate's interaction question. The rate at beat 23 entry per run, the iterations spent there and the exit
(`criterion_lr.csv`):

| Arm | Seed | Entered beat 23 | Rate at entry (x 1e-4) | Iterations on beat 23 | Exit | Attempts | Rate at the criterion (x 1e-4) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| control | 16 | 2,362 | 10 | 788 | still there at the cap | 17 | - |
| control | 19 | 2,566 | 10 | 584 | still there at the cap | 20 | - |
| control | 20 | 1,710 | 10 | 60 | merit | 1 | 10 |
| control | 21 | 1,745 | 10 | 1,000 | patience | 27 | 10 |
| control | 22 | 2,566 | 10 | 584 | still there at the cap | 14 | - |
| linear | 16 | 1,865 | 4.67 | 5 | merit | 1 | 4.63 |
| linear | 19 | 1,693 | 5.16 | 523 | merit | 16 | 3.36 |
| linear | 20 | 1,612 | 5.39 | 115 | merit | 4 | 3.13 |
| linear | 21 | 1,529 | 5.63 | 16 | merit | 1 | 5.52 |
| linear | 22 | 1,364 | 6.10 | 224 | merit | 7 | 5.21 |
| cosine | 16 | 2,014 | 3.59 | 170 | merit | 10 | 2.76 |
| cosine | 19 | 1,741 | 4.76 | 372 | merit | 29 | 3.17 |
| cosine | 20 | 1,872 | 4.19 | 10 | merit | 1 | 2.41 |
| cosine | 21 | 1,489 | 5.89 | 15 | merit | 1 | 5.54 |
| cosine | 22 | 1,216 | 7.08 | 420 | merit | 11 | 5.12 |

At entry to beat 23 the schedule runs were training at 3.6e-4 to 7.1e-4, and all ten passed it by merit, in 5 to 523
iterations; the slowest (`cosine_s19`, 372 iterations, 29 attempts; `linear_s19`, 523 and 16) are the two runs that
had also been forced through beat 1. The lowest rate at which a lesson was passed in the stage is 2.4e-4
(`cosine_s20`'s criterion batch on `generalise`). The constant-rate controls passed beat 23 by merit once in five
and sat on it for 584 to 1,000 iterations in the other four. Whether the schedule runs passed beat 23 quickly
*because* they arrived at a lower rate, or because they arrived earlier and with more merit exits behind them
(section 2.3), cannot be separated in this design: rate and iteration are one variable within a run. What the stage
does say is that a third to a half of the top rate is not too low for the 23-opponent lesson, which answers the
design's starvation alternative for this horizon. Below 2.4e-4 nothing was observed, so the question for a schedule
on a longer horizon, or for the lesson schedule of 6C whose rate falls to a tenth within a lesson, is open.

The design's H2, that cosine beats linear because it spends longer near the top rate while the early lessons are
learned, is not supported descriptively: cosine did hold 0.99e-3 through hunt 1 passive where linear had fallen to
0.94e-3, and it was forced through more early lessons (4 against 1), entered beat 23 later (1,666 against 1,613 mean)
and won fewer solo games (9.2 against 10.8; paired by seed +3, -1, -5, 0, -5). No test between the two arms is
pre-registered and none is made.

## 3. The window against the batch, H-083 (exploratory secondary, registered during 6A)

STATS_REVIEW row 12: at every confirmation-batch row, the validation window's judged value minus the batch's share
(the batch's `wins` is already a share on survive and survive the rules and is divided by `games` elsewhere); median
per run and lesson, from the frozen `by_lesson.csv`; Mann-Whitney over runs per lesson, each arm against the control
(`gap_by_lesson.csv`).

| Lesson | Gap, control (runs) | linear (runs), MW p | cosine (runs), MW p |
| --- | --- | --- | --- |
| survive | 0.128 (5) | 0.125 (5), 0.84 | 0.107 (5), 0.42 |
| survive the rules | 0.041 (5) | 0.035 (5), 0.55 | 0.045 (5), 1.00 |
| hunt 1 passive | 0.151 (5) | 0.142 (5), 0.92 | 0.100 (3), 0.39 |
| hunt 1 aggressive | -0.033 (5) | -0.016 (5), 1.00 | -0.045 (5), 0.55 |
| beat 1 | 0.200 (5) | 0.183 (5), 0.83 | 0.200 (5), 0.92 |
| beat 3 | 0.283 (5) | 0.242 (5), 0.21 | 0.200 (5), 0.22 |
| beat 7 | 0.225 (5) | 0.133 (5), 0.30 | 0.150 (5), 0.83 |
| beat 11 | 0.167 (5) | 0.117 (5), 0.40 | 0.117 (5), 0.67 |
| beat 23 | 0.225 (5) | 0.183 (5), 0.094 | 0.183 (5), 0.14 |
| all lessons pooled, median | 0.153 (45 run-lessons) | 0.133 (45) | 0.117 (43) |

![window against batch](figures/exp6b_window_batch_gap.png)

The gap the retrospective found (the window over-reads the fresh batch on every lesson but hunt 1 aggressive) is
present in all three arms, is not removed by a decaying rate, and is nowhere different from the control at p below
0.09. The schedule arms' gaps are slightly smaller on the late lessons (0.12 to 0.18 against 0.17 to 0.23), which is
what fewer failed batches per lesson looks like in a median (section 2.2), not a change in the window's behaviour.
This is 15 more runs consistent with H-083's mechanism and no test of it.

Row 13 (H-084, proposed; pooled with 6A and 6C before anything is read from it): over the fifteen 6B runs, Spearman
of solo wins with `skill_at_exit` on beat 1 is 0.11 (p 0.70) and on beat 3 -0.10 (p 0.71). 6A's fifteen runs gave
0.52 and 0.39; the 6B slice does not repeat it, and the schedule arms' `skill_at_exit` on beat 23 is 0.233 to 0.267 in
every run (the bar is 0.233), which leaves little to correlate. The pooled figure waits for 6C.

## 4. The control reuse, the replay, and the versions

Condition 3 of [../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md), stated as required: the control
arm is four 0.11.1 runs plus one 0.12.1 run; the reproduction evidence is one seed, 300 of 3,150 iterations, learning
rows and confirmation batches on the first three lessons, equal on 25 keys (F-077); the tournament replay of
condition 2; the control's outcomes were known when the arms were frozen (the manifest, hash `fa365e70...`, was
registered 2026-12-07 with the four archived cells' wins on record; the levels, `lr_min` 1e-4 and `lr_horizon` 3150,
came from the release report's recommendation and the design, not from the control's outcomes).

- **Condition 1, wall clock.** No hours figure on this page compares an arm with the archived cells. Hours are given
  against `control_s22` only (section 1.4), the archived controls' hours are blank in `cells.csv`, and `cosine_s16`'s
  clock is excluded as perturbed.
- **Condition 2, replay.** Discharged once for the three screening stages, 2026-12-08 22:05, after 6A's last cell
  ([EXP6A_RESULTS.md](EXP6A_RESULTS.md) section 4): all four archived champions' solo and population tournaments
  replayed through the 0.12.1 path match the archived values exactly. The controls are the same four folders here, so
  nothing is re-run.
- **Condition 5.** The archived rows carry no `extra_learning_rate`, `extra_kl`, `extra_update_epochs` or
  `extra_early_stopped`; the control's rate is 1e-3 by configuration and is written as such in section 2's tables, never
  read from a column.
- **Version.** Every new cell ran on release 0.12.1 (`git describe` v0.12.1-3 for `control_s22`, v0.12.1-15 to
  v0.12.1-23 for the ten schedule cells). The eleven `config.json` `code.commit` fields record eight distinct commits at
  launch (`control_s22` 02d787b; linear 563928f, 683c5fa three times, c77af51; cosine f4d2d63, dc5496f, 8cf2fbc, e192be9
  twice) and the `complete.json` files six distinct HEAD commits at finish (`control_s22` 5989356; linear 683c5fa three
  times, c77af51 twice; cosine dc5496f, 8cf2fbc, e192be9 three times), because program documents were committed while
  the stage ran. `git diff --stat 02d787b..e192be9 -- hunger_games experiments` is empty, and outside `docs/` the twenty
  commits in that range touch only `CHANGELOG.md` and `README.md`, so the committed code was the same for all eleven
  cells. Four launches carry a `-dirty` suffix in `config.json` (`linear_s20`, `linear_s21`, `cosine_s19`, `cosine_s22`)
  and the ledger's `dirty` flag is true for those four and for `cosine_s20`, whose `config.json` describe is clean; the
  two are sampled a second apart (the orchestrator before it spawns the runner, the runner at start), and neither can
  say what the uncommitted changes to tracked files were. That every commit before and after them is docs-only is
  consistent with the program documents being edited, not proof.
- **Two launches.** The stage ran in two sessions on the same frozen manifest: 2026-12-08 22:28 to 2026-12-09 04:48 (the
  five linear cells, then the runner refused `cosine_s19` with under 5 GB free and the queue halted), and 2026-12-11
  13:09 to 22:40 (the five cosine cells, `cosine_s16` first as the rerun of the pilot collision). The manifest's hash
  was unchanged across the resume; the orchestrator treated the refusal as not run (EXP6B_LOG.md).
- **The manifest's question ids.** The frozen manifest names `questions: [RQ-048, RQ-026]`. RQ-026 is the dense shaping
  question (`RewardConfig.approach`), which this stage does not bear on; the schedule question is RQ-057, whose
  registered hypothesis for this lever is H-100. TECHNICAL_DEBT.yaml TD-074 (2026-12-08) already records the mismatch
  for the 6A to 6C manifests, whose ids were copied from the pilot manifest and cannot be edited while the stages run
  (frozen by hash), and assigns the correct ids to the registry entries. The registry has no EXP-6B entry at the time of
  writing; when the lead adds one it should serve RQ-057 and RQ-048 and record the manifest's id as written, as EXP-6A
  does.

## 5. Limitations

1. **Five seeds.** The detectable difference is about 7 wins of 75 (STATS_REVIEW 1.2, a planning figure at the
   control's sd; section 1.5 gives the linear arm's narrower observed band). "Inconclusive" for both arms is the
   design's label for +2.6 and +1.0 at this n; the linear arm's interval reaches +6.95 and the cosine arm's -4.2.
2. **Shared controls.** The same five control runs serve 6A and 6C; the stages' primary contrasts are correlated
   about 0.5 and are not independent replications, and no family-wise claim is made across them (section 1.5,
   dependence). 6A's `k_mild` (+1.8) and 6B's two arms (+2.6, +1.0) all sit on the same control draw of 8.2.
3. **The ladder secondary's censoring.** Zero of ten schedule runs were censored against three of five controls, so
   the log-rank p of 0.0197 and the restricted-mean difference of about -840 are carried by the controls' failures to
   meet the criterion inside the cap; with two control events the comparison of times among runs that did meet it
   is 10 against 2. The design placed this outcome among the exploratory ones within a stage for this reason, and
   the result is the kind of lead the design says to carry forward, not a confirmed speedup (section 6.4).
4. **Incidents.** `cosine_s16` was suspended for about 3.5 h by clamshell sleep (its clock is excluded); the stage
   was halted for 56 h by a full disk between the sixth and seventh cells, so the two arms ran on different days with
   different concurrent load; `cosine_s16` is a rerun after the orchestrator skipped it at launch because the pilot's
   300-iteration folder matched its name (the pilot folders were moved to `results/exp6_pilot/` unchanged; TD-075).
   None of these touches an iteration, a game or a tournament: the runs are deterministic in their seeds.
5. **The realised lever is not the registered one.** `lr_min` 1e-4 was never reached; the arms as run are "decay to
   a third or a half of the top rate". A result about the floor, in either direction, is not available from this
   stage.
6. **Exploratory sections** (2 and 3) were written after the outcomes were seen, test many lessons and arms, and carry
   no correction; a p below 0.05 there (beat 7 attempts, beat 11 attempts, merit exits) is a lead for a pre-registered
   test, not a result. The beat 11 p of 0.007 compares 1 attempt against 2 on a lesson every run passes at once.
7. **Four control cells are 0.11.1 runs**, under the conditions above; the wall-clock and schedule columns of those
   runs do not exist.

## 6. What changes, and what is proposed (nothing below is applied by this page)

### 6.1 Registered hypotheses touched by 6B

| Id | Statement (short) | Current status | Proposed status after 6B |
| --- | --- | --- | --- |
| H-100 (RQ-057) | A learning-rate schedule (cosine decay, or a reset at lesson promotion) improves sample efficiency or stability for cold PPO | untested | **the whole-budget-decay half: not supported on the competence primary at screening grade** (+2.6 and +1.0 wins, Holm p 0.37 and 0.67); **supported as an exploratory lead on sample efficiency** (10 of 10 runs met the criterion against 2 of 5, about 840 iterations sooner on the restricted mean, log-rank p 0.02, driven by the controls' censoring); stability (entropy) unchanged. The lesson-reset half stays untested until 6C. Propose splitting the entry so each schedule carries its own status, as H-080 was split |
| H-101 (RQ-075) | a schedule and a target-KL stop are complementary (6D's interaction term positive) | untested | unchanged; 6D's question. 6B adds that the schedule's realised rates stayed above 2.4e-4 and that entropy did not move, which bears on the "schedule governs the step late in training" premise only descriptively |
| H-083 (RQ-053) | the window-to-batch gap is a running-maximum effect and persists under rotation | proposed | unchanged; section 3 adds fifteen runs in which the gap persists in every arm and is not changed by the rate (exploratory, consistent, not a test) |
| H-084 (RQ-047) | `skill_at_exit` predicts wins better than the exit type | proposed | unchanged; the 6B slice gives 0.11 and -0.10 against 6A's 0.52 and 0.39; pooled with 6C per the design |
| H-080 (RQ-057) | target-KL early stopping | not_supported | unchanged |

The design's own H1 (a decaying rate reaches the criterion at a similar time but yields a stronger champion) and H2
(cosine beats linear) are stated in EXP6_DESIGN.md 2.2 and were not entered in HYPOTHESES.yaml as separate ids.
Proposed, if they are entered: H1 **reversed in form**: the criterion came sooner (every run, about 840 iterations)
and the champion was not detectably stronger (+2.6 and +1.0 inside intervals covering zero); H2 not supported
(cosine 9.2 against linear 10.8, more forced early lessons, later beat 23). Of the design's alternatives, (a), the
late small steps starve beat 23, did not occur (section 2.6); (b), no difference because the clip and gradient
clipping already bound the step, holds for the tournament and not for the ladder.

### 6.2 Proposed FINDINGS entry

To be added by the lead after the cross-check, under domain B, as the next id:

> ### F-079 Whole-budget learning-rate decay (linear or cosine to 1e-4 over 3,150 iterations) did not improve the 64-game cold PPO champion at five seeds; every schedule run met the win criterion, about 840 iterations sooner than the controls' restricted mean
> - Type: measurement. Grade: supported as a screening null on the primary (one experiment, five training seeds per
>   arm, pre-registered analysis; it bounds the competence effect above by about +6 to +7 wins and does not show it is
>   zero); the ladder-climb secondary favours both schedules and is exploratory (the restricted-mean interval excludes
>   zero, but the log-rank is carried by three censored controls and the design placed the within-stage criterion time
>   among the exploratory outcomes).
> - Experiment 6B (`experiments/manifests/exp6b_lr_schedule.yaml`, hash fa365e70..., release 0.12.1; ledger
>   `results/exp6b_lr_schedule.ledger.json`); folders `results/linear_s{16,19,20,21,22}_*`,
>   `results/cosine_s{16,19,20,21,22}_*`, `results/control_s22_20261207_233152` and the archived
>   `results/batch64_s{16,19,20,21}_*`; analysis `docs/research/program/analyses/scripts/exp6a/stage_analysis.py`
>   (a66e7b3, `--arms linear,cosine`) and `analyses/EXP6B_RESULTS.md`.
> - Numbers: solo wins of 75, control 11, 9, 5, 12, 4 (mean 8.2, sd 3.56); linear 10, 13, 11, 10, 10 (10.8), difference
>   +2.6, 95 percent interval -1.75 to +6.95, Holm-adjusted Welch p 0.37, verdict "inconclusive"; cosine 13, 12, 6, 10, 5
>   (9.2), +1.0, -4.2 to +6.2, Holm p 0.67, "inconclusive". Criterion met: 2 of 5 controls, 5 of 5 in each arm, at
>   1,570 to 2,405 (linear) and 1,568 to 2,336 (cosine) iterations; restricted mean iterations to the criterion at
>   3,150: 2,819 control, 1,972 linear (-847, bootstrap -1,340 to -266), 1,984 cosine (-835, -1,310 to -255); log-rank
>   p 0.0197 each. Iterations to enter beat 23: -577 (linear, Welch p 0.037) and -523 (cosine, 0.063), Holm 0.073.
>   Merit exits 8.8 and 8.2 against 7.2. Population rate 0.219 and 0.245 against 0.243. No run reached the 1e-4 floor:
>   rates at the criterion 3.1e-4 to 5.5e-4 (linear) and 2.4e-4 to 5.5e-4 (cosine); beat 7 and beat 23 were passed by
>   merit in 10 of 10 schedule runs, entered at 3.6e-4 to 7.2e-4 and passed at 2.9e-4 to 7.1e-4, against the
>   controls' 2 of 5 and 1 of 5 at 1e-3; forced promotions 1 (linear) and 4 (cosine), all on hunt 1 passive and
>   beat 1 at entry rates of 8.6e-4 to 9.9e-4, against the controls' 6; entropy within 0.1 nats of the control at
>   every lesson and at matched iterations 500 to 1,500 (cosine 0.15 nats above at iteration 250, p 0.31).
> - Scope: cold PPO, 64 games per update, the combat lessons under the 0.11.1 rules, seeds 16 to 22, 3,150 iterations,
>   `lr_horizon` tied to the cap. The realised schedules decayed to a third or a half of the top rate, not a tenth.
> - Limitations: five seeds detect about 7 wins (planning figure at sd 3.56; the linear arm's observed sds put its
>   own decision boundary near 5.3); the control arm is shared with 6A and 6C (contrasts correlated 0.5);
>   four controls are archived 0.11.1 runs replayed through 0.12.1 for the tournaments; the efficiency result rests on
>   10 events against 2 with three controls censored; `cosine_s16`'s wall clock includes 3.5 h of sleep and is excluded.
> - Reading: lowering the step over the budget did not produce a detectably stronger champion, and it did not starve
>   the late lessons; what it did, in every run, was pass beat 7 and beat 23 by merit where three of five constant-rate
>   controls were forced or stalled. Whether that is the rate or the earlier arrival cannot be separated here. The
>   speedup is the campaign's first efficiency lead and is a candidate confirmatory outcome for a later design, not a
>   confirmed lever.
> - Bears on: RQ-057, RQ-048; H-100 (whole-budget half), H-083 (consistent, exploratory), H-101 (6D's premise).

### 6.3 Consequence for 6D's selection rule

[../designs/EXP6_DE_PLAN.md](../designs/EXP6_DE_PLAN.md) section 1: S\* is the better of 6B's best and 6C's best by
mean solo wins over S1 (tie-broken by the lower restricted mean criterion time), provided the winner's statistic is
strictly above the control's 8.2. 6B's inputs are linear 10.8 and cosine 9.2; linear is 6B's best on both the
statistic and the tie-break (1,972 against 1,984). **By the registered rule `linear` is 6B's nominee for S\*** and
is carried to the decision point against 6C's best; if 6C's best is below 10.8, S\* is `linear`, and 6D's schedule
factor is `lr_schedule=linear, lr_min=1e-4, lr_horizon=3150` on S2 with a fresh control. The rule picks on the point
estimate, as the design wrote it and as [EXP6A_RESULTS.md](EXP6A_RESULTS.md) section 6.3 records for A\* (k_mild at
10.0); under the null some arm of a two-arm stage passes the 8.2 proviso with probability 0.67 (STATS_REVIEW row 14).
The verdict "inconclusive" and the nomination are different statements: the first is about what five seeds can
show, the second is the pre-registered way of choosing what eight fresh seeds will test. The decision is made once,
after 6C, by the lead, and written to RESEARCH_DECISIONS.md before any S2 cell. One note for that entry: a 6D cell
inherits `lr_horizon` 3150, so a schedule run that stops on the criterion in 6D will again never reach the floor;
the lever being confirmed is the decay as realised here, and the entry should say so.

### 6.4 Follow-ups, listed and not added anywhere

- **The schedule-and-target-KL interaction is 6D's question** (H-101; EXP6_DE_PLAN.md). 6B's contribution is the
  premise check: the schedule's step late in training was 2.4e-4 to 7e-4, and the stop in 6A bit on 35 to 59 percent
  of updates; whether the two over-damp (design 2.4's alternative) or add is for the 2 x 2.
- **The ladder speedup as a confirmatory outcome.** Ten of ten schedule runs met the criterion where the campaign's
  cold PPO controls meet it in two of five; if that holds on S2 it is an efficiency result worth a pre-registered
  test of its own (time to the criterion with a fresh control, powered for the event rate seen here rather than the
  control's 50 percent). Nothing is scheduled by this page; the place is the decision entry for 6D, which measures
  the restricted mean criterion time of every arm anyway.
- **The floor is untested.** A schedule whose floor the runs actually reach (a shorter horizon, or a horizon tied
  to the expected criterion time rather than the cap) is a different lever from the one run here; the design's own
  limitation ("a schedule tied to the cap is a schedule tied to this experiment's budget") stands and is now
  concrete.
- **6C's lesson schedule** falls to a tenth of the rate within 460 iterations of a promotion at decay 0.005, which
  visits rates this stage never did; section 2.6's "a third to a half is not too low for beat 23" is the comparison
  point for its write-up.

## 7. Machine-hours

Ten schedule cells, **12.43 h** by the ledger's `hours_used` (`results/exp6b_lr_schedule.ledger.json`), which sums
each cell's training clock: linear 0.94, 1.58, 1.75, 0.93, 1.13 h (6.32 h; seeds 16, 19, 20, 21, 22) and cosine 1.40,
1.41, 1.34, 0.80, 1.16 h (6.10 h). `cosine_s16`'s 1.40 h is the ledger's monotonic clock, which stopped during the
3.5 h sleep; its `train_seconds` wall clock is 4.80 h and is flagged in `cells.csv` and excluded from every
wall-clock figure on this page. The eleventh cell of the stage, `control_s22`, was run and costed under 6A (2.40 h
whole-cell in 6A's 22.33 h) and is not in this ledger. The manifest estimated 4.5 h a cell, 49.5 h for eleven; the
orchestrator printed 40.5 h for the nine it queued at launch (`control_s22` done, `cosine_s16` wrongly skipped); plan
A ([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) 3.1) carried 6B at 40 h cap and 35 h expected. The stage used 31
percent of the printed estimate and of the cap. The cells were cheap because every schedule run stopped on the
criterion at 1,568 to 2,405 iterations instead of running to 3,150. Wall clock of the stage: 2026-12-08 22:28 to
2026-12-09 04:48 and 2026-12-11 13:09 to 22:40, with no failure, stall or retry (the disk refusal was not a cell
attempt). Against the 296 h authorisation: pilot 0.64, 6A 22.33, 6B 12.43, 35.40 h in all (COMPUTE_BUDGET.md 6.3).

## Files

Frozen outputs (scratch `exp6b/final/`): `cells.csv`, `by_lesson.csv`, `contrasts.csv`, `summary.md`,
`wins_by_seed.png` (copied to `figures/exp6b_wins_by_seed.png`). Exploratory tables (scratch `exp6b/writeup/`):
`lesson_lr.csv`, `criterion_lr.csv`, `lr_entry_wide.csv`, `entry_wide.csv`, `attempts_by_lesson.csv`,
`attempts_mw.csv`, `forced_by_lesson.csv`, `entropy_by_lesson.csv`, `entropy_matched.csv`, `seconds_by_lesson.csv`,
`gap_by_lesson.csv`, `analysis_output.txt`, produced by `schedule_analysis.py`. Figures:
`figures/exp6b_wins_by_seed.png`, `exp6b_criterion_km.png`, `exp6b_lr_schedule.png`, `exp6b_ladder.png`,
`exp6b_entropy.png`, `exp6b_window_batch_gap.png`.

## Review (2026-12-11, independent reviewer and fact cross-check)

**Verdict: the pre-registered section stands.** Every number in section 1 was recomputed from `cells.csv`,
`contrasts.csv` and `by_lesson.csv` in the frozen output folder and, independently, from the fifteen run folders
(`results.csv`, `promotions/promotions.csv`, `runs/*/learning.json`) with scipy: Welch's t and its interval, Holm,
Hedges' g, Mann-Whitney, paired t and sign-flip, the pooled rates with Wilson and Fisher, the Kaplan-Meier restricted
means, the log-rank, the one-sided Fisher on the criterion counts, the ladder Welch and Holm, the merit-exit and
population Mann-Whitney, the seed-22 hours, the pooled residual sd of 3.01 and the design's 7.2 and 8.3 detectable
wins by exact noncentral t. All agree. The verdicts are quoted as the script wrote them, `inconclusive` for both arms,
and the rule applied is the one of EXP6_DESIGN.md 1.7 with the fail reading of EXP6A_FAIL_RULE.md (`win_ci_hi < 5`):
both upper bounds exceed +5, so neither arm fails and neither meets the success rule. The 6D-category reading (4a) is
correct. The recorded `extra_learning_rate` equals `scheduled_learning_rate` at `epoch = iteration` to 2e-19 in every
schedule run. `cosine_s16`'s sixteen rows between iterations 1,924 and 1,979 (beat 3, 117 to 1,077 s) sum to 3.31 h and
the other 2,217 rows to 1.35 h; its ledger entry is 1.40 h. The 6B ledger sums to 12.425 h (linear 6.32, cosine 6.10)
and `control_s22`'s 8,631 s (2.40 h) sit in the 6A ledger; 0.64 + 22.33 + 12.43 = 35.40 h. `git diff --stat 02d787b
e192be9 -- hunger_games experiments` is empty; the twenty commits in the range touch only `docs/`, `CHANGELOG.md` and
`README.md`; the eight launch commits, the four `-dirty` describes and the five ledger `dirty` flags are as stated.
HYPOTHESES.yaml: H-100 untested (RQ-057), H-101 untested (RQ-075), H-083 and H-084 proposed, H-080 not_supported; the
F-079 grade wording follows F-078's "supported as a screening null" and FINDINGS.md's grade vocabulary. The S\* reading
of EXP6_DE_PLAN.md section 1 (linear 10.8 above 8.2, tie-break 1,972 against 1,984) and row 14's 0.67 are correct.
Sections 2 and 3 were recomputed table by table (entry and criterion rates, attempts medians and Mann-Whitney p,
forced counts, entry medians, entropy by lesson and at matched iterations with a trailing 50-update window, seconds per
iteration medians, the H-083 gaps and the H-084 Spearman) and agree except where fixed below.

**Fixes applied (high: wrong number or reading).**
- Section 4, versions: the `complete.json` HEADs are six distinct commits, not seven; the list had counted 683c5fa
  twice.
- Section 2.3: three controls (seeds 16, 19, 22) were still on beat 23 at the cap and one (seed 21) was forced
  through it; the page said "two more were still on beat 23".
- Sections 2.4 and 6.2: "within 0.1 nats at every lesson and matched iteration" failed at iteration 250, where the
  cosine arm was 0.15 nats above the control (1.31 against 1.16, p 0.31); the claim is now stated with that exception.
- Sections 1.4 and 6.2: the cosine arm's population mean is 0.245 (92 of 375), not 0.246.
- Section 2.1: the two cosine runs forced through hunt 1 passive left it at 7.4e-4 (seed 16) and 7.2e-4 (seed 21),
  not both at 7.2e-4.

**Fixes applied (medium: overstated certainty or missing caveat).**
- Summary, 2.3 and 6.2: "passed by merit at 3.6e-4 to 7.2e-4" were the rates at entry to beat 7 and beat 23; the
  rate at the last update on those lessons ran from 2.9e-4 (`cosine_s16`, beat 23) to 7.1e-4. Both are now given.
- Summary, 1.5, 5.1 and 6.2, the analyst's first flagged item: the "about 7 wins" figure is the prospective
  detectable difference at the control's sd of 3.56 and is the right one to quote; a power recomputed from the
  observed sds is not quoted. Row 5's "0 to 6 inconclusive by construction" is conditional on an observed pooled sd of
  3.56, which cosine matched and linear (sd 1.30, Welch df 5.1) did not; at linear's observed sds the Holm boundary
  was about 5.3 wins, so its band was about 0 to 5. The verdict is unchanged by either reading.
- Section 2.2: the attempts-per-100-iterations medians are over each arm's twenty run-lessons, not over runs; the unit
  is now stated and no test is claimed.
- Section 4, the analyst's second flagged item: TD-074 (2026-12-08) already records the manifest's question ids as
  copied from the pilot manifest and assigns the correct ids to the registry entries; the bullet now cites it.

**Noted, not changed (low).**
- Section 2.5 quotes "29 s on `batch64_s16`'s beat 7" from `by_lesson.csv`, whose `seconds_per_iter` is a mean; the
  median over that lesson's rows is 6.9 s. The archived machine's figures are means and the rest of the section is
  medians.
- Section 1.3, "Fisher's exact on 5 of 5 against 2 of 5 cannot reach 0.05": it is the observed table's p (0.083) that
  does not; a 5 of 5 against 0 of 5 table would.
- The `seconds` column of `cosine_s16`'s learning rows sums to 4.65 h against `train_seconds` 4.80 h; the 0.15 h
  outside the per-iteration rows is set-up and tournament time and does not affect the page's figures.
