# Retrospective analysis: learning dynamics of the archived PPO learners

**Status: exploratory.** Every result on this page is a re-analysis of finished runs and motivates hypotheses; none is
confirmatory. Written 2026-12-07 by the research-analysis role (track D, learning dynamics) against the standards in
[../RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md). Code at the time: main `02d787b`, release 0.12.1. Nothing was
trained; experiment 6A was running on the machine and was not touched.

## Data and units

The unit everywhere is one training run (one learner). The learning rows (`runs/<variant>/learning.json`, one row
per iteration), the promotion ledger (`promotions/promotions.csv`) and the tournament row (`results.csv`) of every
run were read from the raw folders under `results/`; the committed copies under `docs/results/*/cells/` have no
learning rows. The learning row's `extra_confirmation` field, present from 0.10.1, records every confirmation batch
(its fresh-seed share or count, the games, the count needed and whether it passed), and that field is what the
batch-level analyses use.

| Family | Folders | Learners | Games an iteration | Rules | Validation panel |
| --- | --- | --- | --- | --- | --- |
| frontier (experiment 5) | 44 `results/frontier_*_s{16,19,20,21}_2026*` | 44 cold PPO, 44 warm PPO | 16 | 0.10 | six fixed seeds (`trainer.rotate_validation` absent) |
| batch64 (5b) | 4 `results/batch64_s*` | 4 cold PPO | 64 | 0.11 | rotating |
| legal mask (5b) | 8 `results/legal_{on,off}_s*` and 2 one-seed `results/legal_{on,off}_2026*` | 10 cold PPO | 16 | 0.11 (seeded) and 0.10 (one-seed, seed 16) | rotating (seeded), fixed (one-seed) |
| bar ablation (5b) | 5 `results/bar_beat1_*` | 5 cold PPO | 16 | 0.11 | rotating |

107 learners, 334,822 learning rows, 722 ledger rows, 11,376 confirmation batches. The frontier's fifth seed (22,
two folders) ran under the 0.11 rules and is outside the 88 the task names; it was excluded. The frontier's
imitation controls do not use the ladder and are not analysed.

The scripts and the intermediate CSVs they wrote are kept beside this page under
[scripts/retro_learning/](scripts/retro_learning/) (analysis scripts, not package code: they carry ordinary comments, not the
package's line-by-line standard, TD-072; they read `results/` and write CSVs to their own folder; the two large intermediates, `rows.csv` (76 MB, every learning row) and
`q6_batches.csv` (1.7 MB, every confirmation batch row), are not kept and are rebuilt by `load.py` and `q6_window_batch.py`):
`load.py` (builds `learners.csv`, `ledgers.csv`, `rows.csv`), `style.py` (figure style, the dataviz skill's
validated palette), `q1_transitions.py`, `q2_variance.py`, `q3_failed.py` with `sklearn_free_auc.py`,
`q4_correlations.py`, `q5_cost.py`, `q5b_unrecorded.py`, `q6_window_batch.py`. Each writes the CSV it reports from
beside itself. The figures are under [figures/](figures/).

## The three most consequential results

1. **Six of the frontier's eleven reward settings share one byte-identical trajectory per seed through both
   survival lessons and into the first hunting lesson** (`decay1_kill2`, `decay2_kill2_g0.995`, `kill_k2`,
   `kill_k3`, `no_damage`, `no_placement`: their terms need an opponent to fire, and the survival lessons have none;
   seeded training is reproducible, F-066). They diverge at iterations 312 to 1,437, always inside hunt 1 passive
   (`q3_identical_groups.csv`). On the survival lessons the frontier therefore holds 24 distinct trajectories per
   start, not 44. F-028's "thirteen cold learners forced through the first survival lesson, ten at seeds 20 and 21"
   is eight distinct trajectories of 24, forced 2, 1, 2 and 3 of 6 at seeds 16, 19, 20 and 21: the seed-20 count of
   seven is one trajectory counted six times plus the potential cell. The seed effect on the earliest lesson that
   F-028 reports, and that F-028 and RQ-054 say bears on experiment 6's sample size, is mostly duplication
   (experiment 6's design itself rests on batch64's sd 3.1 and the frontier's within-setting sd 2.41, not on F-028).
2. **The window over-reads the fresh-seed batch by a wide margin on every lesson.** At the 11,376 batch rows the
   window's judged value exceeded the batch's share by a median 0.32 on survive (fixed panel, duplicates pooled; 0.42
with the shared trajectory counted once, section 6; 0.21 rotating), 0.23
   to 0.25 on hunt 1 passive, 0.25 to 0.28 on beat 1 and 0.20 to 0.27 on beat 3 to beat 23; a batch passed 2 to 5
   percent of the time on the lessons that matter. Learners that the patience forced through survive had passed a
   window at 0.95 while their best batch of 76 to 149 sat at 0.38 to 0.925. Rotating the panel narrows the survive
   gap but does not remove it, so a fixed panel's overfitting is at most part of the cause; the rest looks like the
   selection of a six-game maximum from a running stream. This is the mechanism behind the long window-to-batch
   lags in section 1 and bears on H-076 and RQ-053.
3. **Where a cold learner stands on the ladder at the cap predicts its tournament wins; what it scored on
   validation when it entered a beat lesson does not.** Final lesson reached against solo wins: Spearman 0.60
   (0.44 to 0.73, n 107), 0.68 (0.44 to 0.84) for the 44 cold frontier learners; the ledger's `skill_at_exit` on
   beat 1 0.44 (0.26 to 0.60, n 104); the validation win rate in the first five iterations of beat 1 0.13 (-0.05 to
   0.32, n 104) and of beat 3 0.14 (-0.08 to 0.35, n 91). Mean wins rise from 0.4 of 75 for the 13 learners that ended
   on beat 1 to 8.3 for the 6 that ended on beat 23; the two-way ANOVA gives the seed a variance component of
   zero on cold wins and the setting 0.25, with a residual sd of 2.5 wins (30 df), under the 3.1 the experiment-6
   plan uses.

## 1. Curriculum transition dynamics (exploratory)

**Data.** Per learner and lesson: the iteration the lesson was entered, the first passed window (the ledger's
`first_candidate`) and the first passed batch (the first learning row of that stage whose `extra_confirmation.passed`
is true). A merit exit's promotion is always the iteration after its passed batch (checked: 450 of 450). Time to the
batch is right-censored at the lesson's length when the patience forced the learner on or the run hit the cap.

**Method.** Kaplan-Meier (KM) estimates of the share that passed by a given number of iterations after entry
(`statsmodels.duration.SurvfuncRight`), with the median and its 95 percent interval where the curve crosses one half;
log-rank tests across seeds and across settings; a Cox proportional-hazards model of the time to the batch on the
entry iteration (hazard ratio per 100 iterations of later entry), plus Spearman's correlation among the passed.

**Result, by lesson.** Iterations after entering the lesson; "n" is learners that entered; the median gap is window
to batch among the passed.

| Group | Lesson | n | passed, forced, cap | median to first window | KM median to batch (95% CI) | median window-to-batch gap |
| --- | --- | --- | --- | --- | --- | --- |
| frontier cold | survive | 44 | 31, 13, 0 | 138 | 511 (394 to 675) | 258 |
| frontier cold | survive the rules | 44 | 40, 4, 0 | 4 | 89 (42 to 105) | 58 |
| frontier cold | hunt 1 passive | 44 | 12, 32, 0 | 620 | not reached (12 of 44) | 145 |
| frontier cold | hunt 1 aggressive | 44 | 40, 1, 3 | 4 | 4 | 0 |
| frontier cold | beat 1 | 41 | 11, 22, 8 | 354 | not reached | 454 |
| frontier cold | beat 3 | 33 | 7, 5, 21 | 379 | not reached (lower bound 804) | 17 |
| frontier cold | beat 7 | 12 | 3, 2, 7 | 49 | not reached | 124 |
| frontier warm | survive | 44 | 38, 6, 0 | 28 | 572 (362 to 582) | 365 |
| frontier warm | survive the rules | 44 | 39, 5, 0 | 4 | 213 (9 to 666) | 169 |
| frontier warm | hunt 1 passive | 44 | 44, 0, 0 | 215 | 325 (260 to 402) | 98 |
| frontier warm | beat 1 | 44 | 26, 13, 5 | 80 | 659 (330 to -) | 255 |
| frontier warm | beat 3 | 39 | 13, 22, 4 | 293 | not reached (lower bound 932) | 160 |
| frontier warm | beat 7 | 35 | 5, 9, 21 | 293 | not reached | 0 |
| batch64 | survive | 4 | 4, 0, 0 | 51 | 113 (92 to 188) | 61 |
| batch64 | hunt 1 passive | 4 | 4, 0, 0 | 276 | 420 (195 to 645) | 77 |
| batch64 | beat 1 | 4 | 3, 1, 0 | 50 | 498 (84 to -) | 289 |
| batch64 | beat 3 | 4 | 3, 1, 0 | 30 | 644 (46 to -) | 80 |
| batch64 | beat 11 | 4 | 4, 0, 0 | 24 | 40 (27 to 117) | 15 |

Full table, every group and lesson: `q1_by_group_lesson.csv`. The eight seeded legal-mask and five bar learners
behave like the frontier's cold learners at 16 games: hunt 1 passive passed by 1 of 5 (mask on), 1 of 5 (mask off)
and 0 of 5 (bar ablation).

![KM curves of time to the passed batch](figures/fig1_time_to_batch_km.png)

Three shapes stand out. Hunt 1 aggressive and the later beat lessons, once reached, are passed in the first window
(4 iterations) or not for hundreds: the ladder's cost is almost entirely in survive, hunt 1 passive, beat 1 and beat
3. The first window arrives long before the first passed batch on the survival lessons (138 against 511 iterations
for the cold learner) and on beat 1 (354 against a batch that fewer than a third ever passed); section 6 measures
why. And the 64-game learner passes survive four to five times sooner than the 16-game one (113 against 511; four
runs).

**By seed.** The log-rank test across the four seeds is significant on the survival lessons only (cold survive
chi-square 13.7, p 0.003; warm survive 15.0, p 0.002; warm rules 16.1, p 0.001) and not on hunt 1 passive (cold p
0.19, warm p 0.98), beat 1 (p 0.16, 0.996) or beat 3 (p 0.88, 0.57) (`q1_by_seed.csv`). The survival-lesson
result is inflated: six of each seed's eleven learners are one trajectory on those lessons (section 3), so the test
counts one event six times. On the lessons where the trajectories have diverged there is no detectable seed
effect on the time to pass.

![KM medians by seed, frontier cold](figures/fig2_time_to_batch_by_seed.png)

**By setting.** The log-rank test across the eleven settings is significant on several lessons (cold beat 3 p
0.006, warm hunt 1 passive p 0.001, warm beat 1 p 0.001; `q1_by_setting.csv`), but with at most 4 learners per
setting (1 to 4 on the beat lessons) and the duplication above it says only that the settings are not
interchangeable, which the frontier's tournament already showed (F-047).

**Does the entry iteration predict the exit?** The Cox model on the time to the batch, cold learners at 16 games
pooled (frontier cold, legal, bar; n 56 to 59 per lesson):

| Lesson | n, passed | hazard ratio per 100 iterations of later entry (95% CI) | p | Spearman entry vs time among the passed |
| --- | --- | --- | --- | --- |
| survive the rules | 59, 55 | 0.78 (0.70 to 0.87) | <0.001 | 0.55 (p <0.001) |
| hunt 1 passive | 59, 14 | 0.88 (0.73 to 1.05) | 0.14 | 0.23 |
| hunt 1 aggressive | 59, 55 | 0.94 (0.89 to 1.00) | 0.04 | 0.20 |
| beat 1 | 56, 16 | 0.94 (0.81 to 1.09) | 0.40 | 0.29 |
| beat 3 | 48, 9 | 0.90 (0.77 to 1.05) | 0.18 | -0.40 |
| frontier warm, hunt 1 passive | 44, 44 | 0.84 (0.77 to 0.91) | <0.001 | 0.60 (p <0.001) |
| frontier warm, beat 1 | 44, 26 | 1.00 (0.94 to 1.07) | 0.96 | -0.10 |

(`q1_entry_predicts_exit.csv`.) A learner that reaches survive the rules late passes it more slowly (each 100
iterations of later entry cuts the hazard by 22 percent); the same holds for the warm learner on hunt 1 passive. On
beat 1 and beat 3 the entry iteration carries no information about the exit. A late entry means a slow earlier
lesson, so this reads as persistence of a learner's pace across the adjacent survival lessons, not as a budget
effect; the hazard ratios are confounded with the setting and the duplication.

**Limitations.** The 44 frontier learners per start are 24 distinct trajectories until hunt 1 passive; the KM and
log-rank results on the survival lessons overstate their precision. The lesson patience truncates every curve at
1,000 iterations. batch64 is four runs.

## 2. Seed-level heterogeneity (exploratory)

**Data and method.** The frontier's balanced 11 settings by 4 seeds, cold and warm separately, one run per cell.
A two-way fixed-effects ANOVA (setting + seed, computed by hand because `statsmodels.api` does not import on this
machine; `q2_variance.py`) on five outcomes, with eta-squared shares and method-of-moments variance components. With
one run per cell the interaction is not separable from the residual, so "residual" is error plus interaction.

| Group | Outcome | eta2 setting | eta2 seed | eta2 residual | F setting (p) | F seed (p) | variance components setting, seed, residual | residual sd |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold | solo wins | 0.43 | 0.02 | 0.55 | 2.3 (0.037) | 0.3 (0.81) | 0.25, 0.00, 0.75 | 2.5 wins |
| cold | iteration entering beat 1 | 0.59 | 0.10 | 0.31 | 5.6 (<0.001) | 3.3 (0.035) | 0.49, 0.09, 0.42 | 400 iterations |
| cold | final lesson reached | 0.50 | 0.09 | 0.41 | 3.7 (0.002) | 2.2 (0.11) | 0.38, 0.06, 0.56 | 1.0 lessons |
| cold | iteration passing hunt-p (or cap) | 0.65 | 0.12 | 0.23 | 8.4 (<0.001) | 5.0 (0.006) | 0.58, 0.11, 0.31 | 321 iterations |
| warm | solo wins | 0.64 | 0.04 | 0.32 | 5.9 (<0.001) | 1.2 (0.33) | 0.55, 0.01, 0.44 | 1.7 wins |
| warm | iteration entering beat 1 | 0.60 | 0.19 | 0.21 | 8.6 (<0.001) | 9.0 (<0.001) | 0.52, 0.20, 0.28 | 376 iterations |
| warm | final lesson reached | 0.52 | 0.16 | 0.32 | 4.9 (<0.001) | 5.0 (0.006) | 0.41, 0.16, 0.43 | 0.8 lessons |

(`q2_anova.csv`; the seed means in `q2_seed_means.csv`: cold wins 3.4, 3.6, 2.6, 3.4 and warm 3.2, 4.1, 4.5, 3.9
at seeds 16, 19, 20, 21, sd within seed 2.2 to 3.3.)

![Variance shares](figures/fig3_variance_shares.png)

The seed explains nothing of the final tournament (variance component 0 cold, 0.01 warm) and a tenth to a fifth of
the ladder timing. The timing result is the one the duplication inflates: six settings per seed share their
survival lessons, so a slow seed on survive moves six cells' beat-1 entry together. The tournament result is
cleaner, because every trajectory has diverged by then, and it says that for sample-size purposes a seed is not a
block worth pairing on, which agrees with the experiment-6 design's reading of the legality pair (its section 1.2).
The experiment-6 design already carries a frontier figure, the one-way within-setting residual sd of 2.41 (its
section 1.5); removing the seed factor as well leaves 2.49 at 30 df, so the seed adds nothing to that anchor.

**Limitations.** Fixed-effects shares in an unreplicated design; the variance components are method-of-moments
with negative estimates set to zero; the eleven settings are not a random sample of settings.

## 3. Failed learning trajectories: the first survival lesson (exploratory)

**Data.** The 13 cold frontier learners whose ledger has survive ending on the patience (seed 20: 7, seed 21: 3,
seed 16: 2, seed 19: 1; `potential` at every seed, `decay2_kill2_g0.9975` at 16 and 21, `pareto_s0_w20` at 21, and
the six shared-trajectory settings at seed 20) against the 31 that passed it. No cold learner outside the frontier
was forced through survive.

**The duplication.** Comparing `mean_score` row by row across the eleven settings within a seed
(`q3_identical_groups.csv`): the six settings named in the summary are identical until iteration 555, 312, 1,158
and 501 (cold, seeds 16 to 21) and 894, 672, 368 and 1,437 (warm), each divergence inside hunt 1 passive. At the
distinct-trajectory level (six per seed per start: the shared six, `g0.98`, `g0.9975`, `pareto w10`, `pareto w20`,
`potential`), survive was forced for cold 2, 1, 2, 3 of 6 and warm 1, 1, 1, 3 of 6 at seeds 16, 19, 20, 21
(`q6_survive_distinct.csv`). Eight distinct cold trajectories of 24 failed, four of them the potential shaping
(already known to fail the survival lessons, F-046).

**Curves.** Median and interquartile band of the 13 against the 31 over the first 1,000 iterations:

![Forced against passed, first 1,000 iterations](figures/fig4_forced_survive_curves.png)

The survival share on the lesson's own validation panel is the same for both groups: both reach 0.9 by iteration
150 and sit on the 0.93 bar with the same spread. Entropy falls faster in the forced group after iteration 200
(median 0.4 against 1.0 nats by 400), but by then the passed learners have begun to leave the lesson (first exits
at 307), so the right-hand two thirds of the entropy and game-length panels compare learners on different lessons:
the game-length drop at 450 is the passed learners entering the small hunting arena, not a change in the forced
ones.

**An early signature by iteration 100?** None found. On the 24 distinct trajectories (8 forced, 16 passed), the
rank AUC of each feature for "forced", with a bootstrap 95 percent interval (`q3_signature_distinct.csv`):

| Feature at iteration 100 (mean of 90 to 110) | median forced | median passed | AUC (95% CI) | Mann-Whitney p |
| --- | --- | --- | --- | --- |
| survival share on the panel | 0.86 | 0.82 | 0.63 (0.38 to 0.84) | 0.35 |
| entropy | 1.28 | 1.41 | 0.29 (0.08 to 0.55) | 0.11 |
| mean game length | 498 | 474 | 0.63 (0.38 to 0.84) | 0.35 |
| best panel share in any iteration to 100 | 1.00 | 0.96 | 0.72 (0.52 to 0.90) | 0.07 |
| entropy at 300 (all still on survive) | 0.62 | 0.53 | 0.52 (0.28 to 0.74) | 0.93 |

Every interval covers one half except, marginally, the best panel share, which points the wrong way: the forced
learners had already scored a perfect panel. A rule "best panel share by 100 below the bar" flags none of them.
On the 44 learners (duplicates included) the picture differs (`q3_signature.csv`): the survival share and the
game length flip to AUC 0.35 (0.17 to 0.54), and the best panel share reaches 0.68 (0.54 to 0.81, p 0.035), an
interval excluding one half. Six copies of one trajectory can move a 13-against-31 comparison either way, which is
itself the reason to read the distinct table.

**What does separate them is the batch.** Every one of the 13 passed a window (the ledger's `first_candidate` is
set for all 107 learners on survive) and then failed 76 to 149 confirmation batches each; their best batch share
was 0.38 to 0.925 (the shared seed-20 trajectory: 101 batches, best 0.87, median 0.58) while their panel sat at a
median 0.945 over the last 100 iterations. The 31 that passed had batch maxima of 0.930 to 0.985. The lesson is
not failed on the training curves; it is failed on fresh seeds, a measurement the learner never sees in its reward.
That separation is by construction, and it does not arrive early either: within the first 50 batch attempts the
best share was 0.38 to 0.91 for the 13 forced learners and 0.68 to 0.93 for the ten passed ones that played 50
(0.68 to 0.985 across all 31 passed, most of which passed before their 50th attempt;
`pareto_s0_w20` at seeds 19 and 20 passed on their 85th and 109th batch after a best of 0.70 and 0.68 in the first
50). No early-abandon rule on attempts or on the best batch share would have spared the forced learners without
cutting passing ones; the 50th attempt fell at iteration 411 to 812 of the forced learners' 1,000.

**Afterwards.** The 13 then passed survive the rules 9 of 13 (4 forced), hunt 1 passive 3 of 13 (10 forced), hunt 1
aggressive 10 of 13, beat 1 4 of 13. Their final lessons were beat 1 (5), beat 3 (4), hunt 1 aggressive (3) and
beat 7 (1); mean wins 1.5 of 75 (sd 1.9) against 4.0 (sd 2.8) for the 31. About a quarter of that gap is the four
potential cells at zero: without them the forced mean is 2.1 (n 9), a gap of 1.9 against 2.5.

**Limitations.** Eight distinct failures; the groups differ in setting (potential is a third of them); the
training-curve comparison after iteration 300 is confounded by lesson changes.

## 4. Intermediate against final competence (exploratory)

**Data and method.** For each learner the validation win rate averaged over the first five iterations after
entering beat 1, beat 3 and beat 7 (that is, before any training on the lesson), the ledger's `skill_at_exit` per
lesson (the mean judged value of the last five rows on the lesson, whatever the exit), the final lesson reached,
the count of merit exits, and the validation win rate over the last 50 iterations of the run, each against solo
tournament wins of 75. Spearman's rho with a 3,000-sample bootstrap interval (`q4_spearman.csv`).

| Predictor | all learners: rho (95% CI), n | frontier cold | frontier warm |
| --- | --- | --- | --- |
| validation win rate at beat 1 entry | 0.13 (-0.05 to 0.32), 104 | 0.26 (-0.05 to 0.54), 41 | -0.02 (-0.32 to 0.28), 44 |
| validation win rate at beat 3 entry | 0.14 (-0.08 to 0.35), 91 | -0.18 (-0.52 to 0.18), 33 | 0.20 (-0.15 to 0.51), 39 |
| validation win rate at beat 7 entry | 0.32 (0.02 to 0.58), 54 | -0.20 (-0.92 to 0.48), 12 | 0.32 (-0.04 to 0.61), 35 |
| skill at exit, beat 1 | 0.44 (0.26 to 0.60), 104 | 0.33 (-0.01 to 0.61), 41 | 0.56 (0.30 to 0.75), 44 |
| skill at exit, beat 3 | 0.32 (0.12 to 0.48), 91 | 0.47 (0.17 to 0.70), 33 | 0.10 (-0.20 to 0.38), 39 |
| skill at exit, beat 7 | 0.40 (0.15 to 0.61), 54 | 0.47 (-0.23 to 0.93), 12 | 0.19 (-0.14 to 0.48), 35 |
| final lesson reached | 0.60 (0.44 to 0.73), 107 | 0.68 (0.44 to 0.84), 44 | 0.43 (0.15 to 0.65), 44 |
| merit exits, count | 0.60 (0.44 to 0.72), 107 | 0.60 (0.34 to 0.79), 44 | 0.55 (0.30 to 0.74), 44 |
| validation win rate, last 50 iterations | -0.32 (-0.50 to -0.12), 107 | -0.37 (-0.63 to -0.06), 44 | -0.18 (-0.48 to 0.16), 44 |

![Validation at entry against wins](figures/fig6_val_entry_vs_wins.png)

Mean wins by the final lesson: hunt 1 aggressive 0.0 (n 3), beat 1 0.4 (13), beat 3 3.8 (37), beat 7 3.9 (29), beat 11
5.5 (12), beat 23 8.3 (6), generalise 7.4 (7). By the exit on beat 1: merit 5.4 wins (n 45, skill 0.74), patience 3.9
(46, skill 0.55), still there at the cap 0.4 (13, skill 0.42).

The ladder position is the best single predictor of the tournament and the validation rate at entry is close to
useless, including at beat 7 among the cold learners. The negative sign on the last 50 iterations' validation rate
is a ladder artefact: learners still on beat 3 see a rate against three opponents, those on beat 23 against 23, so a
high late validation rate marks a learner that did not climb. The `skill_at_exit` correlations (0.3 to 0.56) say
that how far below or above the bar a learner left a lesson carries information that the pass-or-fail exit alone
does not.

**Limitations.** Correlational, with the ladder position partly determined by the same settings that set the
tournament (F-047); the beat-7 and beat-11 rows rest on 12 to 54 learners; `skill_at_exit` is a fixed-panel window
mean for the frontier.

## 5. Computational cost across stages (exploratory)

**Data and method.** The learning row's `seconds` covers the iteration's training games, the validation games and
the update; the confirmation batch and the retention panel are played afterwards inside `_record_iteration`
(`hunger_games/training/reinforce.py`, lines 600 to 688) and are not in `seconds` or in `cumulative_seconds` (its
running sum). Their cost is therefore the remainder `train_seconds` minus the rows' sum, which is 2.4 to 3.2 percent
of a run by family (`q5_unrecorded.csv`). Seconds per iteration are medians over rows without a batch or panel;
shares are per learner, then averaged by group.

| Lesson | opponents | frontier cold, s (IQR) | frontier warm | batch64 (64 games) |
| --- | --- | --- | --- | --- |
| survive | 0 | 3.67 (3.56 to 3.84) | 4.15 | 6.39 |
| survive the rules | 0 | 3.71 | 4.19 | 6.80 |
| hunt 1 passive | 1 | 3.13 | 3.19 | 4.34 |
| hunt 1 aggressive | 1 | 2.87 | 3.04 | 3.62 |
| beat 1 | 1 | 3.48 | 3.75 | 5.28 |
| beat 3 | 3 | 3.63 | 3.99 | 5.83 |
| beat 7 | 7 | 3.93 | 4.37 | 6.85 |
| beat 11 | 11 | 4.18 | 4.75 | 7.65 |
| beat 23 | 23 | 4.92 | 5.60 | 9.73 |

(`q5_seconds_by_lesson.csv`.) An iteration's cost rises from 2.9 s on the small hunting arena to 4.9 s against 23
opponents at 16 games, and 3.6 to 9.7 s at 64 games; the lone survival lessons cost as much as beat 7 because a
lone tribute that drinks and eats lives to the end of the game (mean length about 500 ticks on survive, figure 4).
The warm learner's rows are 2 to 14 percent slower than the cold learner's: 2 percent on hunt 1 passive (3.19
against 3.13 s), 6 to 10 percent on hunt 1 aggressive, beat 1 and beat 3, and 13 to 14 percent on the survival
lessons and beat 11 to beat 23; the networks are the same size, so the difference is in the games it plays.

![Seconds per iteration by lesson](figures/fig7_seconds_per_iteration.png)

![Share of the wall clock by lesson](figures/fig8_wallclock_share.png)

The cold frontier learner spent on average 21 percent of its training seconds on survive, 27 on hunt 1 passive, 26
on beat 1 and 15 on beat 3 (`q5_share_by_group.csv`): the four lessons section 1 names hold 89 percent of the
clock. The warm learner spent 30 percent on the two survival lessons it starts able to pass. batch64 spent 27
percent on beat 7 and 25 on beat 23.

**Confirmation batches.** Regressing the unrecorded remainder on the counts of batch rows and retention rows per
learner gives 3.1 s per 60-game batch for the cold frontier learners (R-squared 0.99, n 44), 3.2 s for the warm
ones and 3.2 s for the legal-mask runs; the retention panel 11 to 31 s each (`q5b_unrecorded.py`). A cold frontier
run played a median 81 batches (17 to 333), so the batches cost about 4 minutes of a 3.1-hour run, about 2 percent;
the single most expensive learner (333 batches) spent 17 minutes. The batches are cheap because 60 games on six
workers take the time of one iteration; their cost is in iterations, not seconds: a learner that passes a window
every few iterations plays a batch every few iterations for as long as it stays.

**Limitations.** The remainder also holds checkpoint writes and plotting; the bar and batch64 regressions are
degenerate at n 4 and 5 and are not reported; the one-seed legal runs are 0.10 code.

## 6. The window against the batch (exploratory, found on the way)

At every batch row the window's judged value (the panel mean the promotion was proposed on) and the batch's
fresh-seed result are both recorded. Counts of 60 were turned into rates (`q6_window_vs_batch.csv`).

| Lesson | panel | batches, learners | window median | batch median | gap median (IQR) | share of batches passed |
| --- | --- | --- | --- | --- | --- | --- |
| survive | fixed | 4,235, 90 | 0.96 | 0.63 | 0.32 (0.16 to 0.55) | 0.017 |
| survive | fixed, shared trajectory once | 2,665 | 0.96 | | 0.42 | 0.014 |
| survive | rotating | 823, 17 | 0.96 | 0.73 | 0.21 (0.13 to 0.42) | 0.021 |
| survive the rules | fixed | 2,955, 90 | 0.99 | 0.72 | 0.26 (0.11 to 0.62) | 0.027 |
| survive the rules | fixed, shared trajectory once | 2,165 | 0.99 | | 0.47 | 0.019 |
| survive the rules | rotating | 124, 17 | 0.97 | 0.88 | 0.09 (0.05 to 0.13) | 0.137 |
| hunt 1 passive | fixed | 1,086, 61 | 0.50 | 0.30 | 0.23 (0.13 to 0.31) | 0.052 |
| hunt 1 passive | rotating | 188, 12 | 0.51 | 0.28 | 0.24 (0.16 to 0.33) | 0.032 |
| hunt 1 aggressive | fixed | 143, 88 | 0.38 | 0.33 | 0.06 (-0.03 to 0.13) | 0.60 |
| beat 1 | fixed | 879, 77 | 0.83 | 0.52 | 0.28 (0.18 to 0.38) | 0.043 |
| beat 1 | rotating | 158, 15 | 0.83 | 0.57 | 0.25 (0.13 to 0.35) | 0.044 |
| beat 3 | fixed | 180, 53 | 0.50 | 0.30 | 0.25 (0.15 to 0.35) | 0.117 |
| beat 3 | rotating | 136, 14 | 0.67 | 0.32 | 0.27 (0.16 to 0.43) | 0.029 |
| beat 7 to beat 23 | both | 445, 28 | 0.33 to 0.50 | 0.07 to 0.22 | 0.20 to 0.25 | 0.01 to 0.39 |

The pooled rows count the frontier's shared six-setting trajectory (section 3) six times: 2,360 of the 11,376 batch
rows (21 percent) are duplicate copies on the two survival lessons. The "shared trajectory once" rows keep one copy
of the six per seed and start; the shared trajectory's batches sit closer to the window than the others, so dropping
the copies widens the survival-lesson gaps. Per learner on survive (the learner as the unit): mean gap 0.37 (sd
0.13) for the 44 cold learners on the fixed panel, 0.19 (sd 0.15) for the 44 warm, 0.26 (sd 0.11) for the 17 cold
learners on the rotating panel. A window
that reaches the bar is the maximum of a running stream of six-game means, and a maximum over-reads; a fixed panel
adds overfitting on top. Hunt 1 aggressive, whose bar (0.27) sits far below what a learner that just passed hunt 1
passive does, is the only lesson where the window and the batch agree, and it is passed in the first window.

## Bearing on registered findings and hypotheses

- **F-028** (the ladder's wall; "thirteen cold learners forced through the first survival lesson, ten at seeds
  20 and 21, a seed effect on the earliest lesson"): the count stands but the reading does not. Eight distinct
  trajectories of 24 failed, 2, 1, 2, 3 by seed. The finding's "bears on experiment 6's sample size (RQ-054)" should
  be withdrawn or restated; the link is asserted by F-028 and by RQ-054's `existing_evidence`, not by
  `designs/EXP6_DESIGN.md`, whose sample size rests on batch64 and the within-setting sd (its section 1.5). The
  frontier's seeds do not differ detectably on any lesson after the trajectories diverge (section 1) and carry no
  variance in the tournament (section 2). Proposed: an edit to F-028, to RQ-054's `existing_evidence` line in
  `RESEARCH_QUESTIONS.yaml` (the "seed effect on the earliest lesson" entry), and a note on
  `docs/results/frontier/README.md` line 114 and `paper.md` 3.3.
- **F-047 and the frontier's design**: the six settings whose terms need an opponent are one arm until hunt 1
  passive. Any future reward experiment on the combat ladder that varies only such terms has an effective sample
  of one per seed on the survival lessons, and its ladder-timing comparisons between those arms are void there.
  Proposed debt item TD-070 (TECHNICAL_DEBT.yaml ends at TD-069): the frontier's promotion ledger tables pool duplicated trajectories.
- **H-076 / RQ-053** (rotating validation seeds remove window overfitting; untested): the rotating families show a
  smaller survive gap (0.21 against 0.32 per batch with the duplicates pooled, 0.42 with the shared trajectory
  counted once; 0.26 against 0.37 per cold learner) and the same gap on hunt 1 passive, beat 1 and beat 3.
  Observational, across families that also differ in batch size, rules and code, so it is not the ablation F-035
  asks for; it says the gap is not entirely panel overfitting, and at one copy per trajectory the fixed-panel
  excess over rotating is half of the gap rather than a third, so overfitting may be a larger part than the pooled
  rows suggest. Proposed hypothesis H-083: the window-to-batch gap is dominated by the selection of a running
  maximum of six-game means, and would persist under rotation; test by replaying a 60-game batch at every iteration
  of one run and comparing the window-triggered batches with the un-triggered ones.
- **F-030** (at beat 1 the patience is the gate, not the bar): consistent; the beat-1 window over-reads the batch
  by 0.28 at a bar of 0.73, so a learner at a true 0.5 to 0.55 passes windows and fails batches until the patience.
- **F-029 and F-076** (what a pass is worth; the ladder and the tournament): the ladder position at the cap
  correlates 0.6 to 0.68 with the tournament across 107 learners, which is the first measurement that the ladder
  tracks tournament strength at scale; it does not contradict F-076's single learner, but it weighs against the
  reading that the ladder adds nothing. Proposed hypothesis H-084: `skill_at_exit` on
  beat 1 and beat 3, a continuous measure, predicts tournament wins better than the exit type; a confirmatory test
  is a pre-registered correlation on experiment 6's runs.
- **EXP6_DESIGN section 1.5**: the design carries the frontier's within-setting sd of 2.41; the two-way residual
  with the seed removed is 2.49 at 30 df, the same anchor, not a new one. The seed component of zero supports the
  design's decision not to count on pairing.
- **TD-036 / H-077**: nothing here pools games; every test above has the run as the unit.
- **F-027**: unchanged. The batches that passed are what the ledger counts; this page adds that the windows that
  triggered them over-read by a quarter, which the alpha spending of 0.11 (H-074) already bounds.
- A negative result from section 3: neither the training curves by iteration 100 nor the confirmation record by
  the 50th attempt separates the learners that will be forced through survive from those that will pass it, so an
  early-abandon rule is not supported by these runs; the patience remains the only gate the data justify.

## Limitations of the whole page

Exploratory, post hoc, many comparisons, no correction; intervals are reported so a reader can discount. The
frontier's duplication (24 distinct trajectories per start on the early lessons) touches every section-1,
section-3 and section-6 number on the survival lessons and is stated where it matters. The families differ in
code version, rules and batch size, so no comparison across families is causal. Nothing was rerun.

## Review

2026-12-07. Independent review of the page; verdict: accepted with corrections. Every finding was re-checked
against the scratch CSVs (`q5_seconds_by_lesson.csv`, `q6_batches.csv`, `transitions.csv`, `learners.csv`,
`q3_signature.csv`, `q2_anova.csv`) and against `FINDINGS.md`, `designs/EXP6_DESIGN.md`,
`RESEARCH_QUESTIONS.yaml` and `HYPOTHESES.yaml`; all ten held, and all ten were applied.

Fixes applied:

1. Section 5: the warm learner's rows are 2 to 14 percent slower, not 10 to 15 on every lesson (hunt 1 passive is
   2 percent; the hunting lessons and beat 1 to beat 3 are 6 to 10).
2. Section 3: the best batch share in the first 50 attempts for the passed learners that played 50 is 0.68 to 0.93
   (ten learners); 0.985 is reached only by learners that passed before their 50th attempt.
3. Section 1, by setting: at most 4 learners per setting (1 to 4 on the beat lessons), not 2 to 11.
4. Section 3: potential shaping's failure on the survival lessons is F-046, not F-047.
5. Sections 6, summary 2, the H-076 bullet and the page limitations: the survive and rules fixed-panel rows are
   reported at one copy per shared trajectory (gap medians 0.42 and 0.47 over 2,665 and 2,165 rows) beside the
   pooled rows (0.32 and 0.26); the rotating-against-fixed comparison and its inference are restated with the
   one-copy figure; section 6 is added to the duplication limitation.
6. Summary 1 and the F-028 bullet: `designs/EXP6_DESIGN.md` does not cite F-028 or a seed effect; the link to
   experiment 6's sample size is asserted by F-028 and RQ-054's `existing_evidence`, and that line is added to the
   proposed edits.
7. Section 2 and the EXP6 bullet: the design already carries the frontier's within-setting sd 2.41; the two-way
   residual 2.49 (30 df) is the same anchor with the seed removed, not a new figure.
8. Section 3, afterwards: the four potential cells account for about a quarter of the wins gap (0.65 of 2.54), not
   half.
9. Section 3: the duplicated 44-learner signature table is not "the same picture"; two features flip sign and the
   best panel share's interval excludes one half. The text now says so.
10. Hypothesis ids, settled by the cross-check of 2026-12-08: `HYPOTHESES.yaml` ends at H-082; this page holds H-083
    and H-084, `RETRO_BEHAVIOUR.md` holds H-085 to H-088, and `designs/EXP7_DESIGN.md` was renumbered to H-089 to
    H-099. `RESEARCH_DECISIONS.md` line 25 still says "H-083 to H-085" for the retrospective proposals; the range is
    H-083 to H-088.

Findings declined: none.
