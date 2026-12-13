# Experiment 6C results: a learning rate that restarts at each promotion and decays within the lesson, for cold PPO

Stage grade: **screening** (five seeds, S1). Section 1 is the pre-registered analysis of a screening stage, run by the
frozen script exactly as planned; it is the stage's confirmatory statement and nothing in it is reported as a
confirmed lever. Sections 2 and 3 are **exploratory** and are labelled so paragraph by paragraph. Section 4 is an
operations and validation record, section 6 is a proposal, and section 7 is accounting. Written 2026-12-12 after the
tenth cell finished at 13:55 and the frozen script ran at 18:55.

Inputs: the frozen script [scripts/exp6a/stage_analysis.py](scripts/exp6a/stage_analysis.py) (commit a66e7b3, written
for 6A before any treatment outcome was analysed and not edited since; `git log` shows no later commit touching it;
its [README](scripts/exp6a/README.md) explains every column) run on the complete stage with
`--arms decay_fast,decay_slow`, outputs `cells.csv`, `by_lesson.csv`, `contrasts.csv`, `summary.md`; the plan
[../designs/EXP6_DESIGN.md](../designs/EXP6_DESIGN.md) sections 1.2 to 1.7 and 2.3; the additions of
[../designs/EXP6_STATS_REVIEW.md](../designs/EXP6_STATS_REVIEW.md) section 5; the fail reading of
[EXP6A_FAIL_RULE.md](EXP6A_FAIL_RULE.md); the control reuse [../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md);
the operations log [EXP6C_LOG.md](EXP6C_LOG.md); the S\* decision of [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)
2026-12-12; the raw `learning.json` and `promotions/promotions.csv` of the fifteen 6C run folders under `results/`, and,
for the cross-stage comparisons only, the ten 6B and ten 6A treatment folders. The exploratory tables of section 2
come from two scratch scripts (`lesson_analysis.py` and `per_lesson_logrank.py`, kept with the stage's scratch files
under `exp6c/writeup/`, read-only over `results/`); every number in section 1 is the frozen script's. The KL columns of
`by_lesson.csv` are empty for every 6C run because no 6C arm carried a KL monitor (`target_kl` is unset), so no KL
figure appears on this page.

**In one paragraph.** Neither lesson schedule separated from the constant rate on the primary competence outcome at
five seeds. `decay_fast` (the rate restarts at 1e-3 at every promotion and decays by `exp(-0.005 x iterations since
the promotion)`, half-life 139 iterations) won 3.2 more solo games of 75 than the control (95 percent interval -2.16
to +8.56; Holm-adjusted Welch p 0.412); `decay_slow` (decay 0.001, half-life 693) won 1.4 more (-3.86 to +6.66; Holm p
0.556). Every one of the ten runs met the win criterion, against two of five controls; the restricted mean time to
the criterion was about 1,070 iterations sooner for `decay_fast` (bootstrap -1,444 to -540; log-rank p 0.0127) and
about 300 sooner for `decay_slow` (-762 to +270; log-rank p 0.074). The design placed this within-stage criterion time
among the exploratory outcomes, and both statistics lean on the three controls that never met the criterion. The success rule needs a win difference of at least
5 at Holm p below 0.05, so both verdicts are **inconclusive**. At five seeds the stage was built to detect about 7
wins (a prospective planning figure at the control's sd of 3.56), so a gain of 1 to 3 wins is neither shown nor
excluded. Mechanism, exploratory: the rate restarted at exactly 1e-3 at every one of the 90 promotions; within a
lesson `decay_fast` fell to 1e-4 by 460 iterations, so its long lessons ended at 8.1e-5 to 1.2e-4 (beat 1, beat 3) and
its three runs forced through hunt 1 passive spent 539 iterations each below 1e-4, ending at 6.7e-6. No 6C run was
forced through a beat lesson (the controls were forced six times there), but five were forced through hunt 1 passive
(no control was), so the forced promotions moved rather than vanished. The shared outcome with 6B (20 of 20 schedule
runs met the criterion) rests on the same five controls. By the registered selection rule `decay_fast` (11.4 mean
wins) is S\*, recorded in RESEARCH_DECISIONS.md 2026-12-12.

## 1. The pre-registered result (confirmatory analysis of a screening stage)

### 1.1 The cells

Fifteen runs: five controls (four archived 0.11.1 `batch64` cells at seeds 16, 19, 20 and 21, plus `control_s22` on
0.12.1; section 4), the same five that served 6A and 6B, and ten treatment cells on 0.12.1. Every run is 150 + 3,000
iterations of cold PPO at 64 games per update on the combat lessons, capped at 3,150 and stopping early on the
criterion, then a 75-game solo tournament against 23 voting brains and a 75-game six-copy population tournament on the
common panel (game seeds 50000 to 50074 for every run). The treatment arms set `lr_schedule` to `lesson` with
`lr_lesson_decay` 0.005 or 0.001; the rate is `1e-3 x exp(-decay x (iteration - iteration of the last promotion))`, with
no floor (`hunger_games/training/reinforce.py`, `scheduled_learning_rate`).

| Arm | Seed | Iterations | Criterion met (iteration) | Forced lessons | Final lesson | Entered beat 23 | Merit exits | Solo wins of 75 | Population rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control | 16 | 3,150 | no | beat 7 | beat 23 | 2,362 | 7 | 11 | 0.280 |
| control | 19 | 3,150 | no | beat 1, beat 7 | beat 23 | 2,566 | 6 | 9 | 0.200 |
| control | 20 | 1,808 | yes (1,808) | beat 3 | generalise | 1,710 | 8 | 5 | 0.240 |
| control | 21 | 2,836 | yes (2,836) | beat 23 | generalise | 1,745 | 8 | 12 | 0.280 |
| control | 22 | 3,150 | no | beat 7 | beat 23 | 2,566 | 7 | 4 | 0.213 |
| decay_fast | 16 | 1,904 | yes (1,904) | hunt 1 passive | generalise | 1,687 | 8 | 8 | 0.173 |
| decay_fast | 19 | 1,555 | yes (1,555) | hunt 1 passive | generalise | 1,423 | 8 | 7 | 0.200 |
| decay_fast | 20 | 1,806 | yes (1,806) | none | generalise | 1,498 | 9 | 13 | 0.320 |
| decay_fast | 21 | 1,826 | yes (1,826) | hunt 1 passive | generalise | 1,554 | 8 | 16 | 0.280 |
| decay_fast | 22 | 1,636 | yes (1,636) | none | generalise | 1,068 | 9 | 13 | 0.227 |
| decay_slow | 16 | 2,727 | yes (2,727) | hunt 1 passive | generalise | 1,815 | 8 | 8 | 0.400 |
| decay_slow | 19 | 2,850 | yes (2,850) | hunt 1 passive | generalise | 2,290 | 8 | 7 | 0.173 |
| decay_slow | 20 | 2,596 | yes (2,596) | none | generalise | 1,368 | 9 | 8 | 0.253 |
| decay_slow | 21 | 2,376 | yes (2,376) | none | generalise | 2,059 | 9 | 9 | 0.187 |
| decay_slow | 22 | 2,030 | yes (2,030) | none | generalise | 1,138 | 9 | 16 | 0.267 |

Arm means of solo wins: control 8.2 (sd 3.56), decay_fast 11.4 (sd 3.78), decay_slow 9.6 (sd 3.65); n = 5 each.
"Forced" means the 1,000-iteration patience promoted the learner without a passed confirmation batch; "merit exits"
counts lessons left by a passed batch. Every treatment run finished on `generalise`, the lesson after beat 23, where
the criterion is judged.

![solo wins by seed](figures/exp6c_wins_by_seed.png)

### 1.2 Primary outcome, competence: solo wins of 75

The pre-registered test is Welch's t per arm against the control, Holm over the two arms. The paired-by-seed display
(paired t, exact sign-flip, bootstrap over the five pairs) is shown beside it and is not a test (STATS_REVIEW row 3);
with five pairs the sign-flip p cannot go below 2/32 = 0.0625.

| | decay_fast | decay_slow |
| --- | --- | --- |
| Control wins by seed 16, 19, 20, 21, 22 | 11, 9, 5, 12, 4 | 11, 9, 5, 12, 4 |
| Arm wins by seed | 8, 7, 13, 16, 13 | 8, 7, 8, 9, 16 |
| Paired differences by seed | -3, -2, +8, +4, +9 | -3, -2, +3, -3, +12 |
| Mean difference, arm minus control (n 5 v 5) | **+3.2** | **+1.4** |
| 95 percent t-interval of the difference | -2.16 to +8.56 | -3.86 to +6.66 |
| Hedges' g | +0.79 | +0.35 |
| Welch's t, two-sided p | 0.206 | 0.556 |
| Welch p, Holm over the two arms | **0.412** | **0.556** |
| Mann-Whitney exact p (check) | 0.222 | 1.00 |
| Paired t p / sign-flip p | 0.266 / 0.312 | 0.652 / 0.875 |
| Paired bootstrap 95 percent interval (over the five pairs) | -1.0 to +7.6 | -2.8 to +7.2 |
| Pooled 375-game rate, arm (Wilson 95 percent) | 0.152, 57 wins (0.119 to 0.192) | 0.128, 48 wins (0.098 to 0.166) |
| Pooled rate, control | 0.109, 41 wins | 0.109, 41 wins |
| Fisher's exact on the pooled counts (descriptive) | 0.104 | 0.498 |

Both intervals cover zero and +5, so under the design's item 5 each arm is "no evidence" either way; under the 6D
categories (EXP6D_STATS_REVIEW section 7, a secondary reading here, as in 6B) both are category 4a, inconclusive. The
paired differences of both arms are negative at seeds 16 and 19 and positive at 20 and 22, the two seeds where the
control scored 5 and 4; `decay_slow`'s mean is carried by one seed (+12 at seed 22). The pooled rates are a panel-level
description ("on these 75 games"), not a second test; the run is the unit (design 1.5, overdispersion).

### 1.3 Primary outcome, efficiency: samples to the win criterion

Zero of ten treatment runs reached the cap without the criterion, against three of five controls. The design (1.6)
placed the within-stage criterion time among the exploratory outcomes because five against five yields too few events
for a log-rank test; the statistic is reported as the design asked, with the Kaplan-Meier curves and the restricted
mean.

| | decay_fast | decay_slow |
| --- | --- | --- |
| Runs meeting the criterion, arm / control | 5 of 5 / 2 of 5 | 5 of 5 / 2 of 5 |
| Iterations at the criterion | 1,904; 1,555; 1,806; 1,826; 1,636 | 2,727; 2,850; 2,596; 2,376; 2,030 |
| Restricted mean iterations to the criterion at 3,150, arm / control | 1,745 / 2,819 | 2,516 / 2,819 |
| Difference (negative is sooner), bootstrap 95 percent over runs | **-1,073** (-1,444 to -540) | **-303** (-762 to +270) |
| Log-rank p | 0.0127 | 0.074 |
| Fisher one-sided p (arm meets it more often) | 0.083 | 0.083 |
| In training games (x 64) and steps (x about 4,700 a game) | -68,700 games, about -3.2 x 10^8 steps | -19,400 games, about -0.9 x 10^8 steps |

![Kaplan-Meier of the criterion time](figures/exp6c_criterion_km.png)

`decay_fast` reached the criterion sooner on the point estimate and its bootstrap interval excludes zero;
`decay_slow`'s interval covers zero. Both log-rank statistics are carried largely by the controls' censoring (three of
five never met the criterion), not by a difference among runs that did (section 5, item 3). The figure draws 6B's two
arms dashed for reference: `decay_fast`'s five criterion times (1,555 to 1,904) are the earliest set of the campaign,
and `decay_slow`'s (2,030 to 2,850) are the latest of the four schedule arms. Fisher's exact on the observed 5 of 5
against 2 of 5 gives 0.083.

Powered efficiency proxy, the ladder climb (iterations to enter beat 23; every run in every arm entered it; Welch's t,
Holm over the arms) and the proposed merit-exit count (Mann-Whitney; STATS_REVIEW row 8, not pre-registered):

| | decay_fast | decay_slow |
| --- | --- | --- |
| Entered beat 23, runs | 5 of 5 | 5 of 5 |
| Mean iterations to enter beat 23, arm minus control (2,190) | **-744** (1,446) | **-456** (1,734) |
| Welch p / Holm | 0.014 / **0.028** | 0.152 / 0.152 |
| Merit exits per run, arm minus control (means 8.4, 8.6 against 7.2) | +1.2, Mann-Whitney p 0.056 | **+1.4**, p 0.032 |

The ladder climb is the outcome the design powered (five seeds detect about 879 iterations, design 1.6). `decay_fast`'s
-744 is below that figure and is the first ladder difference of the three screening stages to pass the Holm level (6B's
linear and cosine reached Holm 0.073). It is a powered secondary, not the verdict, and it is measured against the same
five controls as every other stage (section 1.5, dependence).

### 1.4 Secondary outcomes: population rate and wall clock

| | decay_fast | decay_slow |
| --- | --- | --- |
| Population rate, arm mean minus control mean (0.240, 0.256 against 0.243) | -0.003, Mann-Whitney p 1.00 | +0.013, p 0.841 |
| Hours, seed-22 pair only (arm cell minus `control_s22` 2.38 h) | -1.04 h (1.34 h) | -0.65 h (1.74 h) |
| Hours to the criterion, seed-22 pair (the control did not meet it) | 1.34 h | 1.74 h |
| Hours, arm mean over five cells (descriptive; no control mean exists, condition 1) | 1.02 h (0.78 to 1.34) | 1.85 h (1.31 to 2.30) |

Wall clock is compared against `control_s22` only (section 4); the archived controls' hours are blanked in
`cells.csv`. No 6C clock is perturbed: the lid stayed open, and the largest single learning row in any treatment run
is 13.2 s (section 4). Because every arm plays 64 games an update and the update is a fraction of a percent of an
iteration, hours track iterations and the lesson reached, not the lever (design 1.3; section 2.6 below).

### 1.5 The verdict rule applied

Design 1.7, with the fail reading of EXP6A_FAIL_RULE.md (`win_ci_hi < 5`): an arm **beats the control** when the
Holm-adjusted Welch p is below 0.05, the win difference is at least +5 and the restricted mean criterion time is not
worse; it **fails** when the 95 percent interval of the win difference lies wholly below +5; anything else is
**inconclusive**.

| Arm | Win difference | Interval | Holm p | Restricted mean difference | Verdict |
| --- | --- | --- | --- | --- | --- |
| decay_fast | +3.2 | -2.16 to +8.56 (upper bound above +5) | 0.412 | -1,073 (not worse) | **inconclusive** |
| decay_slow | +1.4 | -3.86 to +6.66 (upper bound above +5) | 0.556 | -303 (not worse) | **inconclusive** |

Plainly: the primary competence outcome does not separate either lesson schedule from the constant rate at five
seeds, while the efficiency outcome favours `decay_fast` on every run and `decay_slow` less clearly. The rule requires
both, so neither arm is a success. The stage was sized to rank levers, not to confirm one: at the control's sd of 3.56
it detects about 7 wins (7.2 at alpha 0.05, 8.3 at the Holm level; STATS_REVIEW 1.2). That figure is prospective,
computed from the control's sd before the arms were seen, and it is the right one to quote for what the stage could
find; a "power" recomputed from the observed difference is a function of the p value and is not quoted. Here the
arms' observed sds (3.78 and 3.65) are close to the planning sd, so the inconclusive band of STATS_REVIEW row 5 (0 to
about 6 wins) applies roughly as planned. The data are consistent with a gain of a few wins, with none, and with a
small loss. On the criterion time, `decay_fast`'s restricted-mean interval (-1,444 to -540) excludes a later
criterion time; `decay_slow`'s (-762 to +270) does not, so a modest delay for `decay_slow` is not excluded either.

Variance re-estimate (design rule 4): control solo-win sd 3.56 over five runs; pooled within-arm residual sd 3.67 over
fifteen runs (12 df). Both are under the 4.0 that would escalate 6D's seed count.

Dependence (STATS_REVIEW 2.1, row 15): the control arm of 6A, 6B and 6C is one set of five runs, so the stages' primary
contrasts are correlated about 0.50 through it (two contrasts that share one control of equal variance). A low
control draw raises all six treatment contrasts together, and the three stages are not independent replications. The
control's mean of 8.2 is below the design's planning mean of 9.25 because `control_s22` scored 4; both 6C arms' largest
paired differences are at seed 22.

## 2. The lesson-schedule mechanism (exploratory)

Every statement in this section is descriptive, made after the outcomes were seen, over ten treatment runs and five
controls, and carries no correction for the many lessons and arms compared.

### 2.1 How the rate behaved: the restarts and the decay within a lesson

The recorded `extra_learning_rate` equals `1e-3 x exp(-decay x (iteration - entered))`, with `entered` read from
`promotions.csv`, at every one of the 21,306 treatment learning rows (largest absolute difference 0.0). Every lesson,
all 100 run-lessons including the five entered after a forced promotion, began at exactly 1e-3, so the patience
restarts the rate like an earned promotion (design 2.3, alternative (a)'s premise). The restart survived the
extension boundary at iteration 150, where the runner resumes the run: `decay_fast_s21` and `decay_slow_s16` were
promoted at exactly iteration 150 and restarted there, and every other run's rate is continuous across it.

The two levels realised very different levers. `decay_slow` trained at 5e-4 or above for 89 to 100 percent of its
iterations (run medians 7.8e-4 to 8.2e-4, lowest rate in any run 3.7e-4), which is close to the constant rate; 6B's
linear and cosine runs had medians of 6.6e-4 to 8.7e-4. `decay_fast` had run medians of 3.0e-4 to 5.6e-4 and spent
0 to 35 percent of its iterations below 1e-4 (`rate_bands.csv`).

![learning rate per iteration](figures/exp6c_lr_schedule.png)

Learning rate (x 1e-4) at the last update of each lesson, per run (`lr_exit_wide.csv`; every lesson started at 10.0;
"generalise" is the rate at the criterion):

| Arm | Seed | survive | hunt 1 passive | beat 1 | beat 3 | beat 7 | beat 11 | beat 23 | generalise (criterion) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decay_fast | 16 | 5.30 | **0.07** (forced) | 1.16 | 8.96 | 9.05 | 9.80 | 4.07 | 8.39 |
| decay_fast | 19 | 4.92 | **0.07** (forced) | 3.64 | 8.78 | 9.46 | 9.80 | 6.19 | 8.44 |
| decay_fast | 20 | 6.74 | 2.10 | 0.98 | 0.81 | 5.71 | 9.42 | 2.48 | 8.74 |
| decay_fast | 21 | 6.57 | **0.07** (forced) | 3.61 | 9.23 | 4.30 | 9.70 | 2.67 | 9.70 |
| decay_fast | 22 | 7.12 | 2.12 | 2.55 | 6.47 | 2.82 | 7.56 | 2.38 | 2.48 |
| decay_slow | 16 | 8.62 | 3.68 (forced) | 6.25 | 8.89 | 9.61 | 9.82 | 6.02 | 6.69 |
| decay_slow | 19 | 6.98 | 3.68 (forced) | 7.48 | 5.54 | 9.75 | 9.90 | 8.15 | 7.02 |
| decay_slow | 20 | 8.92 | 8.01 | 4.83 | 9.86 | 7.66 | 9.91 | 6.11 | 4.80 |
| decay_slow | 21 | 8.23 | 5.98 | 5.31 | 5.33 | 9.45 | 9.87 | 7.39 | 9.88 |
| decay_slow | 22 | 9.08 | 7.97 | 6.49 | 9.61 | 7.57 | 9.54 | 4.14 | 9.93 |

Reading. A lesson's exit rate is a function of its length alone, so this table is the duration table in another unit.
`decay_fast` reaches 1e-4 at 460 iterations into a lesson; its long lessons therefore ended at 1.16e-4 (`decay_fast_s16`,
beat 1, 431 iterations), 9.8e-5 and 8.1e-5 (`decay_fast_s20`, beat 1 and beat 3, 466 and 503 iterations), and its three
runs forced through hunt 1 passive ended that lesson at 6.7e-6 (`exp(-5)` of the top rate). Six `decay_fast` lessons
were passed by merit below 2.4e-4, the lowest rate any 6B run trained at, two of them below 1e-4 (`decay_fast_s20`'s
beat 1 with 14 confirmation attempts and beat 3 with 31). So 6B's open question, whether a lesson can be passed below
2.4e-4, has an answer: yes, on beat 1 and beat 3, at 8.1e-5 to 1.2e-4. Those were among the longest lessons of their runs,
so a low exit rate here marks a lesson that was already taking long, not a rate that made it easy. `decay_slow`'s
lowest merit exit was at 4.1e-4. Beat 7 and beat 23 were passed by merit in all ten runs, at 2.8e-4 to 9.8e-4 (beat 7)
and 2.4e-4 to 8.2e-4 (beat 23). Because the criterion is judged on `generalise`, which restarts the rate, eight of ten
runs met the criterion at 6.6e-4 or above.

### 2.2 The design's per-lesson analysis: lesson durations, stratified over lessons

Design 2.3 names the per-lesson analysis of section 1.7 item 2 as the primary within this stage, "because the mechanism
is per lesson". The frozen script does not compute it (it reports per-lesson durations in `by_lesson.csv` without a
test), and STATS_REVIEW row 9 and section 3.1 reclassified it as a screening descriptive: the patience censoring is
informative (a learner forced through a lesson enters the next one weaker) and a run contributes up to nine lessons,
so its p value is not read at face value. It is computed here in the scratch script `per_lesson_logrank.py`, after the
outcomes were seen: time on a lesson to its merit exit, censored at the patience or at the end of the run, a
log-rank stratified by lesson, the Peto hazard ratio (above 1 means the arm's lessons ended by merit sooner) with a
bootstrap over runs (2,000 resamples). 6B's arms are computed the same way for reference (`per_lesson_logrank.csv`).

| Lessons | decay_fast: HR (bootstrap 95 percent), p | decay_slow | linear (6B) | cosine (6B) |
| --- | --- | --- | --- | --- |
| All nine lessons | 1.93 (1.25 to 3.67), 0.014 | 1.71 (1.14 to 3.04), 0.050 | 2.49 (1.63 to 4.51), 0.0008 | 1.64 (1.13 to 3.08), 0.069 |
| The hard lessons: beat 1, 3, 7, 23 | **4.15** (1.95 to 14.9), 0.0003 | 2.84 (1.52 to 6.31), 0.006 | 2.22 (1.55 to 3.75), 0.037 | 2.68 (1.68 to 6.75), 0.013 |
| Hunt 1 passive alone | 0.33 (0.04 to 1.79), 0.16 | 0.45 (0.05 to 2.63), 0.28 | 3.06 (0.64 to 22.9), 0.15 | 0.63 (0.13 to 7.73), 0.52 |

Median iterations on each hard lesson, control / decay_fast / decay_slow: beat 1 499 / 274 / 471; beat 3 201 / 27 /
119; beat 7 1,000 / 113 / 58; beat 23 584 / 265 / 493 (`attempts_mw.csv`). On the hard lessons `decay_fast`'s hazard
ratio is the largest of the four schedule arms, which is the direction H1 of design 2.3 predicted (within-lesson
decay shortens the hard lessons). On hunt 1 passive both lesson arms went the other way (section 2.3). Every arm's
interval excludes 1 on the hard lessons, including the 6B arms whose rate on those lessons was a smooth function of
the iteration, so the hard-lesson speedup is a property shared by four different schedules against one control set,
not something only a restart produces (section 2.7).

### 2.3 Forced promotions, and the design's two alternatives

Forced promotions (patience exits) per lesson, summed over the five ledgers of each arm (`forced_by_lesson.csv`):

| Arm | hunt 1 passive | beat 1 | beat 3 | beat 7 | beat 23 | Total forced | Merit exits, mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| control | 0 | 1 | 1 | 3 | 1 | 6 | 7.2 |
| decay_fast | 3 (seeds 16, 19, 21) | 0 | 0 | 0 | 0 | 3 | 8.4 |
| decay_slow | 2 (seeds 16, 19) | 0 | 0 | 0 | 0 | 2 | 8.6 |
| linear (6B) | 0 | 1 | 0 | 0 | 0 | 1 | 8.8 |
| cosine (6B) | 2 (seeds 16, 21) | 2 | 0 | 0 | 0 | 4 | 8.2 |

**H1's second half** (fewer forced promotions) holds on the beat lessons (0 of 10 runs forced there against 6
forcings in 5 controls) and not in total: the forced promotions moved to hunt 1 passive, where no control was forced.

**Alternative (b), the decay starves a long lesson.** On hunt 1 passive (bar 0.467) the three forced `decay_fast` runs
spent iterations 461 to 1,000 of the lesson below 1e-4, ending at 6.7e-6. Their validation records differ:
`decay_fast_s16` and `decay_fast_s19` never produced a confirmation candidate (zero attempts; the validation share
stayed at 0.00 to 0.004 in every 100-iteration block, largest single value 0.016 and 0.031), and this flat record began
in the first 100 iterations, when the rate was still 1e-3 to 6e-4. `decay_fast_s21` climbed steadily (block means 0.03,
0.14, 0.27, 0.35, 0.40, 0.43, 0.46, 0.45, 0.48, 0.48) and triggered 81 confirmation batches, the first at lesson
iteration 490 (rate 8.6e-5), all of which failed. Of the two forced `decay_slow` runs, `decay_slow_s16` stayed flat and
`decay_slow_s19` was still climbing at the patience (0.36 in the last block, rate 3.7e-4 to 4.1e-4). The same lesson
stalled in the same way, with zero attempts and a flat validation share, in `cosine_s16` and `cosine_s21` at rates of
7.2e-4 to 9.9e-4, and across the three screening stages 13 treatment runs were forced through hunt 1 passive (6A 6, 6B
2, 6C 5), 12 of them without a single confirmation attempt, against none of the five controls. So the flat stalls are
common to the 0.12.1 treatment runs and appear at rates where no decay has happened; the decay cannot be shown to
cause them. What the decay could have done is slow the two runs that were climbing (`decay_fast_s21`, `decay_slow_s19`),
which crossed the bar or approached it while training at well under the control's rate; with two runs that is a
possibility, not an observation of starvation. The control at seed 16 needed 646 iterations on hunt 1 passive, at
which point `decay_fast` would have been at 4.0e-5.

**Alternative (a), the restart after a forced promotion throws away a nearly settled policy.** Not observed. In all
five forced runs the next lesson, hunt 1 aggressive, was passed by merit in 5 iterations (the minimum, one attempt),
and beat 1 after it in 203 to 471 iterations (control median 499).

**H2, the restart costs nothing on the short lessons.** Consistent: hunt 1 aggressive took 5 iterations in all ten runs,
as in every control; survive the rules took 5 to 74 (`decay_fast`, median 28) and 5 to 10 (`decay_slow`) against the
controls' 5 to 73 (median 10).

![ladder](figures/exp6c_ladder.png)

Beat 7, where three of five controls were stopped by the patience, was passed by merit in all ten 6C runs, and in all
ten 6B runs. Across the three screening stages, of the 26 treatment runs that entered beat 7 none was forced through
it (25 left by merit, one `k_strong` run was still there at the cap). That includes `decay_slow`, whose rate at the last
update on beat 7 was 7.6e-4 to 9.8e-4, close to the control's 1e-3, and 6A's target-KL arms, which change the step by a
different mechanism. Whatever stopped three controls on beat 7 is therefore not obviously the rate on beat 7 itself;
the comparison rests on the controls' three stalls (section 5, item 2).

### 2.4 Confirmation attempts

Confirmation attempts (60-game batches triggered when the validation window crosses the bar) per run and lesson; the
median over each arm's five runs, with the Mann-Whitney p against the control over runs (`attempts_mw.csv`):

| Lesson | Control, median attempts (median iterations) | decay_fast (iterations) | MW p | decay_slow (iterations) | MW p |
| --- | --- | --- | --- | --- | --- |
| survive | 9 (112) | 7 (85) | 0.30 | 22 (150) | 0.40 |
| hunt 1 passive | 12 (421) | 1 (1,000) | 0.25 | 8 (516) | 0.20 |
| beat 1 | 19 (499) | 14 (274) | 0.75 | 21 (471) | 0.69 |
| beat 3 | 7 (201) | 2 (27) | 0.24 | 6 (119) | 0.92 |
| beat 7 | 52 (1,000) | 4 (113) | 0.095 | 5 (58) | 0.093 |
| beat 11 | 2 (31) | 1 (7) | 0.13 | 1 (14) | 0.041 |
| beat 23 | 17 (584) | 11 (265) | 0.25 | 18 (493) | 0.92 |
| Total per run | 116 (116, 153, 60, 99, 160) | 63 (61, 38, 71, 140, 63) | 0.22 | 110 (67, 151, 94, 155, 110) | 0.84 |

As in 6B, attempts follow time on the lesson: the controls' large counts on beat 7 and beat 23 are runs that sat
there triggering batch after batch. Attempts per 100 iterations on the four hard lessons were 5.5 (`decay_fast`) and
5.2 (`decay_slow`) against 3.5 (control), each the median over the arm's twenty run-lessons (the unit is a run-lesson,
and no test is made); 6B's arms gave 5.8 and 5.4.

### 2.5 Entropy against the control

If small late-lesson steps stop the policy being knocked off a good region, entropy might be expected to differ.
Entropy (nats, mean over the updates of a lesson, median over runs with at least 20 updates there), each arm against
the control by Mann-Whitney over runs (`entropy_by_lesson.csv`), and the 50-update mean at matched iterations
(`entropy_matched.csv`):

| Lesson | Entropy: control / decay_fast / decay_slow | MW p (fast, slow) |
| --- | --- | --- |
| survive | 1.83 / 2.02 / 1.71 | 1.00, 0.31 |
| hunt 1 passive | 1.07 / 1.02 / 0.87 | 1.00, 0.84 |
| beat 1 | 0.67 / 0.69 / 0.62 | 0.55, 0.55 |
| beat 3 | 0.73 / 0.77 (4 runs) / 0.68 (4) | 0.41, 0.29 |
| beat 7 | 0.81 / 0.84 (4) / 0.73 | 0.56, 0.69 |
| beat 23 | 0.85 / 0.90 / 0.84 | **0.032**, 0.55 |

| Iteration | Mean entropy, control / decay_fast / decay_slow (sd) | MW p (fast, slow) |
| --- | --- | --- |
| 250 | 1.16 / 1.10 / 1.18 (0.17, 0.15, 0.07) | 0.69, 0.84 |
| 500 | 0.83 / 0.74 / 0.78 (0.09, 0.15, 0.13) | 0.31, 0.69 |
| 1,000 | 0.69 / 0.85 / 0.68 (0.06, 0.13, 0.17) | 0.056, 0.84 |
| 1,500 | 0.73 / 0.84 / 0.74 (0.04, 0.19, 0.19) | 0.15, 1.00 |

Final entropy at the last update: control 0.81 to 0.87; `decay_fast` 0.85 to 1.00; `decay_slow` 0.82 to 0.89.
`decay_slow` sits on the controls' curves at every lesson, as 6B's arms did. `decay_fast` ran slightly higher on the late
lessons (beat 23 0.90 against 0.85, p 0.032, one of about twenty uncorrected comparisons in this section) and at
iteration 1,000 (0.85 against 0.69, p 0.056); at iteration 1,000 three `decay_fast` runs were still on hunt 1 passive
at a rate near 1e-5, where the controls were on beat 1 or beat 3, so that row compares lessons as well as arms. One
reading, not tested: when the rate falls within a lesson, the policy stops sharpening, and entropy stays near where the
lesson began. The within-lesson change (mean of the last 20 updates minus the first 20, lessons of 100 iterations or
more) was -0.18 nats for `decay_fast`, -0.06 for `decay_slow` and -0.02 for the control (medians over 19, 23 and 22
run-lessons; p 0.76 and 0.97), so the data do not support that reading either.

![entropy](figures/exp6c_entropy.png)

### 2.6 Seconds per iteration by lesson

The code paths are identical across arms (the schedule is one multiplication per update), so any per-iteration
difference is the lesson's field size and the machine's week. Median seconds per iteration per lesson, the median over
each arm's five runs, against `control_s22` only (`seconds_by_lesson.csv`):

| Lesson | `control_s22` | decay_fast (five runs) | decay_slow (five runs) |
| --- | --- | --- | --- |
| survive | 2.38 | 1.87 | 2.06 |
| hunt 1 passive | 1.24 | 1.09 | 1.06 |
| beat 1 | 1.37 | 1.12 | 1.12 |
| beat 3 | 1.79 | 1.56 | 1.56 |
| beat 7 | 2.55 | 2.24 | 2.26 |
| beat 11 | 3.24 | 2.98 | 2.89 |
| beat 23 | 5.11 | 4.57 | 4.57 |
| generalise | (not reached) | 4.19 | 4.19 |

The treatment runs were 8 to 21 percent faster per iteration on every lesson, the same pattern as 6B's arms; the
likelier cause is that `control_s22` shared the CPU with parallel agents until 01:00 on its first night
([EXP6A_LOG.md](EXP6A_LOG.md)). A run's hours depend on how long it spends on the late lessons: `decay_slow`'s cells
cost 1.3 to 2.3 h because they ran 2,030 to 2,850 iterations, not because an iteration cost more.

### 2.7 Against 6B's whole-budget schedules: what the shared outcome does and does not tell

The four schedule arms of 6B and 6C ran on the same seeds and were compared with the same five controls
(`cross_stage.csv`):

| | control | linear (6B) | cosine (6B) | decay_fast (6C) | decay_slow (6C) |
| --- | --- | --- | --- | --- | --- |
| Solo wins by seed 16, 19, 20, 21, 22 | 11, 9, 5, 12, 4 | 10, 13, 11, 10, 10 | 13, 12, 6, 10, 5 | 8, 7, 13, 16, 13 | 8, 7, 8, 9, 16 |
| Mean (sd) | 8.2 (3.56) | 10.8 (1.30) | 9.2 (3.56) | 11.4 (3.78) | 9.6 (3.65) |
| Runs meeting the criterion | 2 of 5 | 5 of 5 | 5 of 5 | 5 of 5 | 5 of 5 |
| Restricted mean iterations to the criterion | 2,819 | 1,972 | 1,984 | 1,745 | 2,516 |
| Mean iterations to enter beat 23 | 2,190 | 1,613 | 1,666 | 1,446 | 1,734 |
| Forced promotions (where) | 6 (beat lessons) | 1 (beat 1) | 4 (hunt 1 passive, beat 1) | 3 (hunt 1 passive) | 2 (hunt 1 passive) |
| Run median learning rate (x 1e-4) | 10 | 6.6 to 7.8 | 7.3 to 8.7 | 3.0 to 5.6 | 7.8 to 8.2 |

All four schedule arms met the criterion at every seed, 20 of 20 runs, against 2 of 5 controls. What that tells: the
efficiency lead of 6B was seen again under two schedules of a different shape (one restarting, one smooth), on the same
seeds, and `decay_fast` produced the earliest criterion times of the four. What it does not tell. (1) It is not four
replications: every arm is compared with the same five controls, so the four contrasts are correlated about 0.50
through them, and three controls that happened to stall on beat 7 and beat 23 would produce exactly this pattern. (2)
It does not show that a lower rate is the cause: `decay_slow` trained at 7.8e-4 to 8.2e-4 for most of its run, near the
control's 1e-3, and still met the criterion in 5 of 5; and 6A's target-KL arms, which did not lower the rate, passed beat
7 by merit in every run that entered it (section 2.3), though they met the criterion in only 2 of 10. (3) Four of the
five controls are 0.11.1 runs, reproduced on 0.12.1 only for 300 iterations on the first three lessons (F-077); a
difference between versions on the late lessons would also shift every treatment arm together. 6D's fresh control on
seeds 23 to 30 is the test that separates these readings. Between the schedule arms no test is pre-registered: paired by
seed, `decay_fast` minus `linear` is -2, -6, +2, +6, +3.

### 2.8 Population rates against the 0.25 line

The six-copy population tournament's chance line is 0.25 (six copies in a 24-tribute field; EXP6D_STATS_REVIEW 6.3).
The arm means were 0.240 (`decay_fast`), 0.256 (`decay_slow`) and 0.243 (control), each consistent with the line
(one-sample t p 0.73, 0.89, 0.68). One run stands out: `decay_slow_s16` won 30 of 75 population games (0.400); the
one-sided exact binomial probability of 30 or more at 0.25 is 0.003. That is one observation among the fifteen runs of
this stage (and the thirty-five of the three screening stages) that were examined, it is stated without a correction,
and none is implied; the same run won 8 of 75 solo games, below the control's mean. The only other 6C runs with a one-sided p below 0.10
in either direction are `decay_fast_s16` and `decay_slow_s19`, each 13 of 75 (P of 13 or fewer 0.077).

## 3. The window against the batch, H-083 (exploratory secondary, registered during 6A)

STATS_REVIEW row 12: at every confirmation-batch row, the validation window's judged value minus the batch's share;
median per run and lesson, from the frozen `by_lesson.csv`; Mann-Whitney over runs per lesson, each arm against the
control (`gap_by_lesson.csv`).

| Lesson | Gap, control (runs) | decay_fast (runs), MW p | decay_slow (runs), MW p |
| --- | --- | --- | --- |
| survive | 0.128 (5) | 0.080 (5), 0.056 | 0.109 (5), 0.42 |
| survive the rules | 0.041 (5) | 0.030 (5), 0.84 | 0.032 (5), 0.31 |
| hunt 1 passive | 0.151 (5) | 0.141 (3), 1.00 | 0.176 (3), 0.57 |
| hunt 1 aggressive | -0.033 (5) | 0.049 (5), 0.55 | 0.015 (5), 0.69 |
| beat 1 | 0.200 (5) | 0.175 (5), 0.42 | 0.200 (5), 0.83 |
| beat 3 | 0.283 (5) | 0.217 (5), 0.094 | 0.167 (5), 0.012 |
| beat 7 | 0.225 (5) | 0.167 (5), 1.00 | 0.167 (5), 0.46 |
| beat 11 | 0.167 (5) | 0.150 (5), 1.00 | 0.133 (5), 0.60 |
| beat 23 | 0.225 (5) | 0.183 (5), 0.34 | 0.192 (5), 0.29 |
| all lessons pooled, median | 0.153 (45 run-lessons) | 0.141 (43) | 0.139 (43) |

![window against batch](figures/exp6c_window_batch_gap.png)

The window over-reads the fresh batch on every beat lesson in both arms, as in the control and in 6A and 6B; the
pooled medians (0.141 and 0.139 against 0.153) are a little smaller, as they were in 6B, which is what fewer failed
batches per lesson looks like in a median. `decay_slow`'s beat 3 (0.167 against 0.283, p 0.012) is one of eighteen
uncorrected comparisons. On hunt 1 aggressive the sign differs from the control's in both arms (+0.05 and +0.02 against
-0.03), each from a single batch per run. Fifteen more runs consistent with H-083's mechanism and no test of it.

Row 13 (H-084, proposed; "pooled with 6A and 6C before anything is read from it"): over the fifteen 6C runs, Spearman
of solo wins with `skill_at_exit` on beat 1 is 0.26 (p 0.35) and on beat 3 0.18 (p 0.52). Pooled over the 35 distinct
runs of the three screening stages (five controls counted once, thirty treatment runs), 0.28 (p 0.11) and 0.23 (p 0.19).
6A's slice (0.52, 0.39) is not repeated by 6B's (0.11, -0.10) or 6C's, and the pooled figure does not reach 0.05.

## 4. The control reuse, the versions, and the lid (validation record)

Condition 3 of [../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md), stated as required: the control
arm is four 0.11.1 runs plus one 0.12.1 run; the reproduction evidence is one seed, 300 of 3,150 iterations, learning
rows and confirmation batches on the first three lessons, equal on 25 keys (F-077); the tournament replay of condition
2; the control's outcomes were known when the arms were frozen (the manifest
`experiments/manifests/exp6c_lesson_reset.yaml`, sha256 `ae177790...`, was registered 2026-12-07 with the four archived
cells' wins on record; the levels 0.005 and 0.001 came from the design's half-life argument, section 2.3, not from the
control's outcomes).

- **Condition 1, wall clock.** No hours figure on this page compares an arm with the archived cells. Hours are given
  against `control_s22` only (section 1.4), and the archived controls' hours are blank in `cells.csv`.
- **Condition 2, replay.** Discharged once for the three screening stages, 2026-12-08 22:05
  ([EXP6A_RESULTS.md](EXP6A_RESULTS.md) section 4); the controls are the same four folders, so nothing is re-run.
- **Condition 5.** The archived rows carry no `extra_learning_rate`; the control's rate is 1e-3 by configuration and is
  written as such in section 2's tables, never read from a column.
- **Version.** Every 6C cell ran on release 0.12.1. The ten `config.json` `code` fields record three launch commits:
  e438e06 (`decay_fast_s16`, v0.12.1-24), 5e2640a (`decay_fast_s19` to `s22` and `decay_slow_s16`, v0.12.1-25) and
  040483c (`decay_slow_s19` to `s22`, v0.12.1-26); the `complete.json` HEADs are 5e2640a for the five `decay_fast` cells
  and 040483c for the five `decay_slow` cells. Seven launches carry a `-dirty` describe (`decay_fast_s20`, `s21`, `s22`;
  `decay_slow_s16`, `s20`, `s21`, `s22`) and the ledger's `dirty` flag agrees on all ten cells. `git diff --stat 02d787b
  040483c -- hunger_games experiments` is empty, and the two commits after the launch commit touch only
  `docs/research/program/analyses/EXP6C_LOG.md` and `docs/research/program/designs/MAINT_NEXT_PLAN.md`, so the committed
  code was the same for all ten cells and for `control_s22`. What the uncommitted changes to tracked files were cannot
  be recovered from the run records; that every commit around them is docs-only is consistent with program documents
  being edited during the stage, not proof.
- **The lid rule held.** The orchestrator ran under caffeinate and the lid stayed open (EXP6C_LOG.md). The learning rows
  confirm it: the largest single row in any 6C treatment run is 13.2 s (against 117 to 1,077 s for each of
  `cosine_s16`'s sixteen sleep rows in 6B), and each run's row seconds sum to within 5 percent of its `train_seconds` (the remainder is set-up and tournament time).
- **One launch, no incident.** 2026-12-11 23:24 to 2026-12-12 13:55, ten cells in sequence, one attempt each, every one
  classified `completed`, no failure, stall, refusal or retry.
- **The manifest's question ids.** The frozen manifest names `questions: [RQ-048, RQ-032]`; the lesson-reset question is
  RQ-057, whose registered hypothesis is H-100. TECHNICAL_DEBT.yaml TD-074 records the mismatch for the 6A to 6C
  manifests; the manifest's `after_manifest` hook runs `check_runs.py` without `--legacy` (TD-069, cosmetic).

## 5. Limitations

1. **Five seeds.** The detectable difference is about 7 wins of 75 (STATS_REVIEW 1.2, a planning figure at the
   control's sd). "Inconclusive" for both arms is the design's label for +3.2 and +1.4 at this n; `decay_fast`'s interval
   reaches +8.56 and `decay_slow`'s -3.86.
2. **Shared controls.** The same five control runs serve 6A, 6B and 6C; the stages' primary contrasts are correlated
   about 0.50, are not independent replications, and no family-wise claim is made across them. Three of the five
   controls stalled on beat 7 and three were still on beat 23 at the cap; every efficiency contrast of the three stages
   leans on those stalls (section 2.7).
3. **The criterion statistic's censoring.** Zero of ten treatment runs were censored against three of five controls,
   so the log-rank p values (0.0127 and 0.074) and the restricted-mean differences rest on 10 events against 2. The design
   placed this outcome among the exploratory ones within a stage for this reason.
4. **The per-lesson analysis** that design 2.3 named as the stage's within-stage primary was not implemented by the
   frozen script and is computed here after the outcomes were seen (section 2.2); its p values treat lessons within a
   run as independent and the patience censoring as uninformative, and neither holds.
5. **The two levels are different levers.** `decay_slow` was close to the constant rate for most of its run, and
   `decay_fast` spent up to 35 percent of a run below 1e-4; the stage does not trace a dose-response, and the lesson
   schedule's effect is defined only under `lessons_combat` with a 1,000-iteration patience (design 2.3).
6. **Exploratory sections** (2 and 3) test many lessons and arms and carry no correction; a p below 0.05 there
   (beat 23 entropy, `decay_slow`'s beat 3 gap, beat 11 attempts, `decay_slow_s16`'s population count) is a lead for a
   pre-registered test, not a result.
7. **Four control cells are 0.11.1 runs**, under the conditions above; their wall-clock and learning-rate columns do
   not exist.

## 6. What changes, and what is proposed (nothing below is applied by this page)

### 6.1 Registered hypotheses touched by 6C

| Id | Statement (short) | Current status | Proposed status after 6C |
| --- | --- | --- | --- |
| H-100 (RQ-057) | A learning-rate schedule (cosine decay, or a reset at lesson promotion) improves sample efficiency or stability for cold PPO | untested | **the lesson-reset half: not supported on the competence primary at screening grade** (+3.2 and +1.4 wins, Holm p 0.41 and 0.56); **an exploratory lead on sample efficiency for decay 0.005** (5 of 5 met the criterion against 2 of 5, about 1,070 iterations sooner on the restricted mean, log-rank p 0.013; ladder climb -744, Holm p 0.028), weaker for decay 0.001 (-303, interval covering zero); stability: entropy not lower (slightly higher on beat 23 for decay 0.005, exploratory). Both halves now carry the same pattern (6B's proposal); the split proposed in EXP6B_RESULTS.md 6.1 applies to both, and both leads go to 6D |
| H-101 (RQ-075) | a schedule and a target-KL stop are complementary | untested | unchanged; 6D tests it with `decay_fast` as S\*. 6C adds that the lesson schedule's rate within a lesson ranges from 1e-3 down to 6.7e-6, so "the schedule governs the step late in training" is true late in a lesson, not late in the run |
| H-083 (RQ-053) | the window-to-batch gap is a running-maximum effect and persists | proposed | unchanged; fifteen more runs in which the gap persists on every beat lesson (exploratory, consistent, not a test) |
| H-084 (RQ-047) | `skill_at_exit` predicts wins better than the exit type | proposed | unchanged; the pooled 35-run Spearman is 0.28 (beat 1, p 0.11) and 0.23 (beat 3, p 0.19), which does not support it at screening n; the lead decides whether this pooled reading, the one the design named, moves it |

The design's own hypotheses for 6C (EXP6_DESIGN.md 2.3) were not entered in HYPOTHESES.yaml as separate ids. Proposed
readings, if they are entered: H1 (within-lesson decay shortens the hard lessons, so fewer promotions are forced)
**consistent on the beat lessons and not in total**: hard-lesson hazard ratio 4.15 and 2.84, no forced beat lesson in 10
runs, but five forced promotions on hunt 1 passive where the controls had none, and the same hard-lesson speedup in 6B's
smooth schedules; H2 (the restart costs nothing on the short lessons) consistent; alternative (a) (the restart after a
forced promotion throws away a settled policy) not observed; alternative (b) (the decay starves a long lesson) not shown
and not excluded: the flat hunt 1 passive stalls also happened at 7e-4 to 1e-3 in other arms, and two runs that were
climbing did so at rates far below the control's.

### 6.2 Proposed FINDINGS entry

To be added by the lead after the cross-check, under domain B, as the next id:

> ### F-080 A learning rate that restarts at each promotion and decays within the lesson (decay 0.005 or 0.001) did not improve the 64-game cold PPO champion at five seeds; every run met the win criterion, and at decay 0.005 about 1,070 iterations sooner than the controls' restricted mean
> - Type: measurement. Grade: supported as a screening null on the primary (one experiment, five training seeds per
>   arm, pre-registered analysis; it bounds the competence effect above by about +7 to +9 wins and does not show it is
>   zero); the criterion-time and ladder-climb secondaries favour decay 0.005 and are exploratory (the restricted-mean
>   interval excludes zero and the ladder passes Holm, but both rest on the same five controls as 6A and 6B, three of
>   them censored, and the design placed the within-stage criterion time among the exploratory outcomes).
> - Experiment 6C (`experiments/manifests/exp6c_lesson_reset.yaml`, sha256 ae177790..., release 0.12.1; ledger
>   `results/exp6c_lesson_reset.ledger.json`); folders `results/decay_fast_s{16,19,20,21,22}_*`,
>   `results/decay_slow_s{16,19,20,21,22}_*`, `results/control_s22_20261207_233152` and the archived
>   `results/batch64_s{16,19,20,21}_*`; analysis `docs/research/program/analyses/scripts/exp6a/stage_analysis.py`
>   (a66e7b3, `--arms decay_fast,decay_slow`) and `analyses/EXP6C_RESULTS.md`.
> - Numbers: solo wins of 75, control 11, 9, 5, 12, 4 (mean 8.2, sd 3.56); decay 0.005 8, 7, 13, 16, 13 (11.4),
>   difference +3.2, 95 percent interval -2.16 to +8.56, Holm-adjusted Welch p 0.41, verdict "inconclusive"; decay 0.001
>   8, 7, 8, 9, 16 (9.6), +1.4, -3.86 to +6.66, Holm p 0.56, "inconclusive". Criterion met: 2 of 5 controls, 5 of 5 in
>   each arm, at 1,555 to 1,904 (0.005) and 2,030 to 2,850 (0.001) iterations; restricted mean iterations to the criterion
>   at 3,150: 2,819 control, 1,745 (-1,073, bootstrap -1,444 to -540; log-rank p 0.013) and 2,516 (-303, -762 to +270;
>   p 0.074). Iterations to enter beat 23: -744 (Welch p 0.014, Holm 0.028) and -456 (0.15). Merit exits 8.4 and 8.6
>   against 7.2. Population rate 0.240 and 0.256 against 0.243. The rate restarted at 1e-3 at every promotion; decay
>   0.005 ended long lessons at 8.1e-5 to 1.2e-4 (beat 1, beat 3) and passed two by merit below 1e-4; its three runs
>   forced through hunt 1 passive ended it at 6.7e-6. No run was forced through a beat lesson (controls: 6); five were
>   forced through hunt 1 passive (controls: 0), as were 6B's and 6A's arms at undecayed rates.
> - Scope: cold PPO, 64 games per update, the combat lessons under the 0.11.1 rules with a 1,000-iteration patience,
>   seeds 16 to 22, 3,150 iterations.
> - Limitations: five seeds detect about 7 wins (planning figure at sd 3.56); the control arm is shared with 6A and 6B
>   (contrasts correlated 0.50); four controls are archived 0.11.1 runs replayed through 0.12.1 for the tournaments; the
>   efficiency result rests on 10 events against 2 with three controls censored; decay 0.001 stayed near the constant
>   rate for most of its run, so the two levels are not a dose series.
> - Reading: restarting and decaying the step within each lesson did not produce a detectably stronger champion. The
>   faster decay gave the earliest criterion times of the campaign's screening arms, and every schedule of 6B and 6C met
>   the criterion at every seed; because all of them are measured against the same five controls, and a near-constant
>   arm shared the pattern, the speedup is a candidate for 6D's fresh control, not a confirmed lever.
> - Bears on: RQ-057, RQ-048; H-100 (lesson-reset half), H-101 (6D), H-083 (consistent, exploratory), H-084 (pooled
>   reading).

### 6.3 Consequence for 6D's selection rule (recorded)

[../designs/EXP6_DE_PLAN.md](../designs/EXP6_DE_PLAN.md) section 1: S\* is the better of 6B's best and 6C's best by mean
solo wins over S1, provided the winner's statistic is strictly above the control's 8.2. 6C's best is `decay_fast` (11.4
against `decay_slow`'s 9.6), 6B's best is `linear` (10.8), so S\* is **`decay_fast`** with no tie-break needed. This is
already recorded in RESEARCH_DECISIONS.md 2026-12-12, with the 6D arms `d_control`, `d_kl` (target_kl 0.0145), `d_sched`
(`lr_schedule=lesson`, `lr_lesson_decay=0.005`) and `d_both`, seeds 23 to 30, 32 cells on 0.12.2, "selection for
investigation, not evidence of efficacy". This page adds nothing to that decision; it notes for 6D's write-up that (1)
the rule picks on a point estimate whose margin over `linear` (0.6 wins; paired -2, -6, +2, +6, +3) is far inside the
noise, and under the null some arm of a stage passes the 8.2 proviso often (STATS_REVIEW row 14); (2) unlike 6B's
schedules, a 6D `d_sched` run that stops on the criterion does reach low rates, inside long lessons, so 6D's lever is
the one realised here; (3) hunt 1 passive is where the 6C runs were forced, so 6D's per-lesson exits on that lesson are
worth reading by arm.

### 6.4 Follow-ups, listed and not added anywhere

- **The hunt 1 passive stall.** Thirteen of thirty treatment runs in 6A to 6C were forced through hunt 1 passive, twelve
  without one confirmation attempt, against none of five controls (four of them 0.11.1 runs). Whether that is the levers,
  the seeds, or a difference between the 0.11.1 and 0.12.1 runs on that lesson is open; 6D's fresh control on 0.12.2
  will show the control's own rate.
- **A floor for the lesson schedule.** `decay_fast` has no floor and reached 6.7e-6; a floor (for example 1e-4) would
  remove the long-lesson tail without changing the short lessons. A different lever, not proposed for 6D.
- **The ladder speedup as a confirmatory outcome**, as 6B proposed: 6D measures the restricted mean criterion time of
  every arm with a fresh control.

## 7. Machine-hours

Ten treatment cells, **14.51 h** by the ledger's `hours_used` (`results/exp6c_lesson_reset.ledger.json`, 14.5103): decay
0.005 0.97, 0.80, 1.03, 1.02, 1.35 h (5.17 h; seeds 16, 19, 20, 21, 22) and decay 0.001 2.10, 1.85, 2.32, 1.32, 1.75 h
(9.34 h). The eleventh cell of the stage, `control_s22`, was run and costed under 6A (2.40 h in 6A's 22.33 h) and is
not in this ledger. The manifest estimated 4.5 h a cell, and the orchestrator printed 45.0 h for ten; plan A
([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) 3.1) carried 6C at a 40 h cap and 35 h expected. The stage used 32 percent
of the printed estimate and 36 percent of the cap, because every run stopped on the criterion at 1,555 to 2,850
iterations instead of running to 3,150. Wall clock of the stage: 2026-12-11 23:24 to 2026-12-12 13:55, one launch, no
failure, stall or retry. Against the 296 h authorisation: pilot 0.64, 6A 22.33, 6B 12.43, 6C 14.51, **49.91 h** in all;
246.1 h remain (COMPUTE_BUDGET.md 6.4).

## Files

Frozen outputs (scratch `exp6c/final/`): `cells.csv`, `by_lesson.csv`, `contrasts.csv`, `summary.md` (its title still
reads "Experiment 6A stage analysis", the frozen script's heading), `wins_by_seed.png` (copied to
`figures/exp6c_wins_by_seed.png`). Exploratory tables (scratch `exp6c/writeup/`): `lesson_lr.csv`, `lr_exit_wide.csv`,
`rate_bands.csv`, `criterion.csv`, `attempts_mw.csv`, `forced_by_lesson.csv`, `entropy_by_lesson.csv`,
`entropy_matched.csv`, `seconds_by_lesson.csv`, `gap_by_lesson.csv`, `cross_stage.csv`, `per_lesson_logrank.csv`,
`analysis_output.txt`, produced by `lesson_analysis.py` and `per_lesson_logrank.py`. Figures:
`figures/exp6c_wins_by_seed.png`, `exp6c_criterion_km.png`, `exp6c_lr_schedule.png`, `exp6c_ladder.png`,
`exp6c_entropy.png`, `exp6c_window_batch_gap.png`.

## Review

2026-12-12, independent reviewer and fact cross-check. **Verdict: accurate after two fixes; ready for the lead.**

What was recomputed, read-only over `results/` and the scratch outputs:

- Every section-1 number against `exp6c/final/contrasts.csv` and `cells.csv`, and those files against each of the
  fifteen run folders' `results.csv` and `promotions/promotions.csv` (wins, iterations, criterion, forced lessons,
  merit exits, beat-23 entry, population rate, final lesson): all agree. An independent scipy recomputation reproduces
  the Welch p values (0.206, 0.556), the intervals (-2.16 to +8.56, -3.86 to +6.66), Holm (0.412, 0.556), the log-rank
  p values (0.0127, 0.074), the ladder Welch and Holm (0.014 / 0.028; 0.152), the control sd 3.56 and the pooled
  residual sd 3.67, the Fisher 0.083, and the detectable differences 7.2 and 8.3 wins.
- The verdicts follow EXP6_DESIGN.md 1.7 with the `win_ci_hi < 5` fail reading: both upper bounds exceed +5, neither
  Holm p is below 0.05, so both are inconclusive, as the script states.
- The learning rate: over all 21,306 treatment learning rows, `extra_learning_rate` equals
  `1e-3 x exp(-decay x (iteration - entered))` with a largest difference of 0.0; all 100 run-lessons start at 1e-3 and
  there are 90 promotions; run medians, the below-1e-4 and above-5e-4 shares, the 539 iterations below 1e-4 on the
  three forced hunt 1 passive lessons, the exit-rate table entries checked, and the two runs promoted at iteration 150
  all reproduce.
- Population: 30 of 75 at 0.25 gives a one-sided exact p of 0.0030; the 13-of-75 lower tails are 0.077; no other 6C
  run is below 0.10 in either tail; the one-sample t p values 0.73, 0.89, 0.68 reproduce.
- Cross-stage counts from the 6A and 6B folders: 13 treatment runs forced through hunt 1 passive, 12 with zero
  confirmation attempts; 26 entered beat 7, none forced, 25 left by merit, one still there. 6B's wins, restricted means
  and beat-23 entry means in section 2.7 reproduce. The H-084 Spearman figures reproduce (6C 0.26 and 0.18; pooled 35
  runs 0.28, p 0.11 and 0.23, p 0.19).
- Versions: `git diff --stat 02d787b HEAD -- hunger_games experiments` and `02d787b 040483c` are both empty; the
  `config.json` commits and describes, the `complete.json` HEADs, the seven dirty launches and the docs-only commits
  5e2640a and 040483c are as stated; `control_s22` ran on 02d787b.
- Hours: the ledger's `hours_used` is 14.5103; the per-cell hours, 5.17 h and 9.34 h, the 2.40 h for `control_s22` in
  6A's 22.33 h, and the 49.91 h total all agree. The largest learning row is 13.2 s and the row sums are 96 to 98
  percent of `train_seconds`.
- Hypothesis ids and their questions (H-100 RQ-057, H-101 RQ-075, H-083 RQ-053, H-084 RQ-047) match HYPOTHESES.yaml.
  F-080's grade wording follows FINDINGS.md's rubric and F-079's accepted form; "+7 to +9" is the two interval upper
  bounds rounded. The S\* statement matches RESEARCH_DECISIONS.md 2026-12-12 and EXP6_DE_PLAN.md section 1.

Fixes applied:

1. High, section 1.5. The closing sentence said the data "are not consistent with either schedule reaching the
   criterion later". `decay_slow`'s restricted-mean interval reaches +270, so that held for `decay_fast` only. Reworded.
2. Medium, the one-paragraph summary. It gave the criterion-time log-rank p values without saying that the design
   placed that outcome among the exploratory ones within a stage, or that it leans on three censored controls (both
   are stated in sections 1.3 and 5). Caveat added.

Declined or left as they are (low):

- The hunt 1 passive end rate is written 6.7e-6 throughout. The recorded value is 6.77e-6 (`exp(-4.995)`, the last
  update at lesson iteration 999), which rounds to 6.8e-6. The gap is immaterial; it is noted here and not edited.
- The 6C beat-3 Spearman p reads 0.52; the recomputation gives 0.51. This is a rounding difference.

On the analyst's four items: (1) treating section 2.2 as exploratory is right, because STATS_REVIEW row 9 and
section 3.1 reclassified it before the outcomes were seen. (2) The cross-stage counts are recomputed above and agree.
(3) The wording of section 2.8 states that no correction was made and does not imply one. (4) Counting the five
controls once over 35 distinct runs is the defensible pooling, because counting them three times would triple-count
the same runs. The page already says the design did not fix the pooling, so the lead should confirm it when H-084 is
updated.
