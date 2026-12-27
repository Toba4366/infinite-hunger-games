# Stagnation metric: candidate definitions and a retrospective validation

**Status: retrospective, exploratory, not a trigger.** Four candidate detectors (the roadmap's 3.1a, 3.1b, 3.1c, and a
point-estimate variant of 3.1a), plus the first rule as a reference, were defined with fixed parameters and scored on
finished runs: 842 lessons from 99 runs (the final open-ended lesson is excluded). Nothing was trained and no detector
was used to change a run. Parameters were chosen on the 6A to 6D runs (67 runs) and checked once on the 6F stage 1
runs (32 runs). The check half has only 12 forced lessons, so its intervals are wide. Written 2026-12-25 for item 8 of
the owner's approvals in [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md); candidates from
[../designs/CURRICULUM_OPT_ROADMAP.md](../designs/CURRICULUM_OPT_ROADMAP.md) section 3. Scripts:
[scripts/hunt1_stagnation/](scripts/hunt1_stagnation/) (`stagnation_candidates.py`, `retention_counts.py`,
`h1_common.py`). Outputs are not committed. To reproduce, run `scripts/retro_curriculum/build_tables.py` first, because these scripts reuse its per-update tables.

## 1. Result in brief

- The old rule (the running best of the window statistic rose by at most 0.01 in 100 updates) flags 83% of the
  constant-rate 64-game updates after update 200 in 6A to 6D and 80% in 6F. Its flag rate before a forced exit is
  only 1.4 times its rate before an earned exit (95% interval 1.2 to 1.6). It stays dropped.
- **3.1a with the interval (slope upper bound below 1 or 2% of the bar per 100 updates) is the only candidate that meets
  all three roadmap conditions**, on point estimates, at three of its four grid settings (the fourth, W 200 with s 0.02,
  has a ratio of 2.94 in 6A to 6D): 7 to 15% of constant-rate updates flagged, a forced-to-earned ratio of 4.6 to 8.6 in
  6A to 6D (3.7 to 7.1 in 6F, with intervals that include 1 for three of the four settings), and a spread of 2.5 to 3.6
  points across its grid. 3.1c (level) passes (i) and (iii) and has a rate before earned exits of zero.
- **Both detect one thing: a lesson whose window statistic sits at or near zero.** They alarm in 23 of 24 forced hunt 1
  passive lessons in 6A to 6D. Among the 45 forced beat lessons, 3.1a alarms in 7 of 34 (6A to 6D) and 3 of 11 (6F) and
  3.1c in none. Forced beat lessons stall near the bar and are mostly missed. 3.1a flags 49 to 63% of forced lessons in 6A to 6D and 25 to 58% in 6F; 3.1c flags 39% and 8%.
- **3.1b (window-mean change) and the point-estimate slope fail**: they flag 74 to 84% and 46 to 53% of constant-rate
  updates.
- 3.1d (a fresh-batch probe) cannot be evaluated: it needs games that were not played.
- Definitions of progress, mastery, recovery, forgetting and floor exposure are in section 6. Mastery cannot be computed from
  existing runs (no policy checkpoints). In the retention records the below-bar share does not rise with age, so
  forgetting is not visible at 5 replay games.

## 2. The series and what it can show

`judged` is the window statistic the promotion rule reads, one value per update: the share of games with a kill on the
hunting lessons (64 or 128 training games), the survival share on the survival lessons, and the validation win rate
(6 games, so multiples of 1/6) on the beat lessons. Its bar `B` is `judged_bar`. The series is noisy by construction: a
64-game rate at 0.3 has a standard error of 0.06, a 6-game win rate of 0.5 has 0.2. A detector must say "flat" through
that noise, and a series at exactly zero has no noise, which matters below.

The first retrospective rule used `B(t) = max J` so far, which only rises and so stops rising in any long lesson; that is
why it flags time in the lesson and not the learner.

## 3. The candidates, with parameters fixed before computing

Lesson time `t` counts updates since entry. A lesson alarm needs the flag on for `P = 25` consecutive updates. Lessons
shorter than 300 updates are left out of the exit comparisons (their last 100 updates would not all be defined). All of
the following are constants at the top of `stagnation_candidates.py`.

| Name | Rule | Parameter grid | Primary |
| --- | --- | --- | --- |
| Old | running best of `J` rose by at most `eps` over the last `W` updates | W 50, 100, 200; eps 0.01 | W 100 |
| 3.1a (A, interval) | least-squares slope of `J` over the last `W` updates, upper 95% bound (slope + 1.96 standard errors) below `s x bar` per 100 updates | W 100, 200; s 0.01, 0.02 | W 100, s 0.02 |
| A0 (point slope) | the slope itself below `s x bar` per 100 updates; declared with A, before computing, because the interval form cannot flag a noisy flat series | same grid | W 100, s 0.02 |
| 3.1b (B) | mean of the last `W` minus mean of the `W` before is at most `k` standard errors | W 50, 100; k 1.5, 2 | W 100, k 2 |
| 3.1c (C) | from update `T` on, mean of the last 20 updates below `f x bar` (the 20-update smoothing is an added parameter) | f 0.05, 0.1, 0.25; T 200, 300 | f 0.1, T 200 |
| 3.1d | fresh-batch probe | not computable | none |

Selection rule, fixed in advance: among a family's grid points that flag at most 25% of constant 64-game updates after
update 200 in the 6A to 6D runs, take the one with the largest value of (share of forced lessons alarmed minus share of
earned lessons falsely alarmed); ties by grid order. If none passes, the family is reported as failing and its least-flagging
point is shown. The roadmap's three conditions: (i) at most 25% of constant-arm updates after update 200 flagged; (ii)
flag rate in the last 100 updates before forced exits at least 3 times that before earned exits; (iii) flagged share
within 10 points across the grid. "False alarm" means an alarm in an earned lesson more than 100 updates before its exit.
Constant 64-game arms here are control, d_control and f_c64 (no KL stop). The interval on ratio (ii) is a lesson-level
bootstrap (500 resamples, seed 0).

## 4. Results (all `stag_*.csv` in the outputs folder)

Counts of eligible lessons (at least 300 updates): 6A to 6D, 59 forced and 96 earned; 6F, 12 forced and 31 earned.
The forced lessons are 71 in total (all lessons), 24 hunt 1 passive in 6A to 6D and 1 in 6F.

### 4.1 The three conditions, primary settings and the develop-selected setting

| Detector and setting | Flag share, constant 64 after 200 (6A-6D / 6F) | Flag rate before forced / earned exit, ratio (95% interval), 6A-6D | Same, 6F | Forced lessons alarmed, earned falsely alarmed, 6A-6D | Same, 6F |
| --- | --- | --- | --- | --- | --- |
| Old, W 100 | 0.833 / 0.804 | 0.949 / 0.672, 1.41 (1.23 to 1.65) | 0.928 / 0.592, 1.57 (1.18 to 2.34) | 59 of 59, 68 of 96 | 12 of 12, 19 of 31 |
| A, W 100, s 0.02 (primary) | 0.131 / 0.087 | 0.351 / 0.060, 5.89 (3.38 to 11.08) | 0.156 / 0.042, 3.75 (0.47 to 37.2) | 31 of 59, 19 of 96 | 4 of 12, 3 of 31 |
| A, W 200, s 0.01 (selected on 6A-6D) | 0.126 / 0.071 | 0.350 / 0.076, 4.61 (2.46 to 9.17) | 0.130 / 0.018, 7.07 (0.86 to 628.7) | 33 of 59, 17 of 96 | 5 of 12, 2 of 31 |
| A0, W 100, s 0.02 (primary) | 0.490 / 0.462 | 0.669 / 0.332, 2.01 (1.68 to 2.44) | 0.556 / 0.307, 1.81 (1.23 to 2.66) | 59 of 59, 67 of 96 | 12 of 12, 18 of 31 |
| B, W 100, k 2 (primary) | 0.790 / 0.771 | 0.906 / 0.567, 1.60 (1.36 to 1.90) | 0.942 / 0.546, 1.72 (1.34 to 2.50) | 59 of 59, 58 of 96 | 12 of 12, 16 of 31 |
| C, f 0.1, T 200 (primary) | 0.090 / 0.032 | 0.340 / 0.000, ratio undefined | 0.083 / 0.000, undefined | 23 of 59, 3 of 96 | 1 of 12, 1 of 31 |
| C, f 0.05, T 200 (selected on 6A-6D) | 0.088 / 0.028 | 0.329 / 0.000, undefined | 0.083 / 0.000, undefined | 23 of 59, 3 of 96 | 1 of 12, 1 of 31 |

For the families selected on 6A to 6D: A (interval) passes condition (i) in all four grid points; B and A0 pass
at none, and C at all six. The selected A and C settings above were chosen by the rule in section 3, and the check
half shows lower flag shares and, for A, a similar ratio with a much wider interval.

Condition (iii), spread of the constant-arm flag share across the grid (6A-6D / 6F): old 16.3 / 18.6 points; A 3.6 /
2.5; A0 7.1 / 6.3; B 10.2 / 13.8; C 1.5 / 1.9. B exceeds 10 points on both halves; A, A0, C meet it.

Median lead time before a forced exit, among alarmed forced lessons (all forced lessons last exactly 1,000 updates): A
777 to 877 updates in 6A to 6D (the alarm sits at update 125 to 225), 249 to 580 in 6F; C 776 for T 200 (676 for T 300),
and 776 in 6F (one lesson). 
### 4.2 What each detector actually catches

By lesson (`stag_by_lesson.csv`, A with W 100 and s 0.02, eligible lessons, alarmed of eligible):

| Lesson | 6A-6D forced | 6A-6D earned (false alarms) | 6F forced | 6F earned (false alarms) |
| --- | --- | --- | --- | --- |
| hunt 1 passive | 23 of 24 | 4 of 29 | 1 of 1 | 2 of 13 |
| beat 1 | 4 of 20 | 3 of 24 | 2 of 6 | 1 of 8 |
| beat 3 | 0 of 6 | 1 of 9 | 1 of 3 | 0 of 4 |
| beat 7 | 2 of 4 | 0 of 4 | 0 of 1 | 0 of 2 |
| beat 23 | 1 of 4 | 2 of 14 | 0 of 1 | 0 of 3 |
| survive, survive the rules | 1 of 1 | 9 of 16 | none | 0 of 1 |

C alarms in no beat lesson in either half and in 23 of 24 (6A to 6D) and 1 of 1 (6F) of the forced hunt 1 passive
lessons, plus 3 and 1 earned ones. In lessons without a KL stop (6A to 6D only, 27 forced and 64 earned eligible), A
alarms in 11 to 14 forced lessons (41 to 52%) and falsely in 8 to 12 earned (12 to 19%); C alarms in 8 forced and 3
earned lessons. The beat-lesson failures, the half of the forced lessons that matter in constant-rate runs, are
detected by none of the candidates: they stall near the bar, so their window statistic is neither flat at zero nor
declining.

False alarms are not cheap: an alarm in an earned lesson more than 100 updates before its exit means an adaptive-patience rule would have
left a lesson that went on to earn its promotion. For A (W 100, s 0.02) that is 19 of 96 eligible earned lessons in 6A to 6D and 3 of
31 in 6F; for C, 3 and 1. The survive lessons account for 9 of the 19 in 6A to 6D, because a survival share near its bar is
smooth and can look flat.

### 4.3 Noise floor, floor exposure and genuine progress

- **Shuffle test** (statistic order permuted within each lesson, seed 0; lessons of at least 300 updates, after update
  200): share flagged real against shuffled: old 0.851 against 0.922; A 0.246 against 0.213; A0 0.565 against 0.654; B 0.794
  against 0.977; C 0.207 against 0.192. A and C flag as much of the shuffled series as of the real one, so they respond to a
  series that is near zero with little variation, not to its order in time. B and the old rule flag nearly every
  shuffled lesson: at these settings they cannot distinguish a learner from noise.
- **Floor exposure.** After lesson update 461 the schedule's rate (decay 0.005) is below 1e-4. Flag share there, lesson
  schedule against constant 64 games: A 0.507 against 0.096, C 0.535 against 0.053, old 0.865 against 0.876, B 0.792 against
  0.848, A0 0.689 against 0.497. The lesson-schedule updates after update 461 are 7,097, and the 12 forced lessons
  contribute 539 each (6,468 by arithmetic, 91%), nearly all hunt 1 passive lessons that never found a kill. The
  contrast is therefore the forced hunting lessons of section 3 of [HUNT1_PASSIVE.md](HUNT1_PASSIVE.md) again, not an
  effect of a low rate on learners that were making progress. Low rate and flag do not separate: six earned promotions
  occurred below 1e-4 (RETRO_CURRICULUM_OPT.md section 3.1).
- **Genuine progress** (definition in section 6, window 100, k 2, minimum gain 0.1 of the bar): in the last 100 updates
  before an exit, 2.3% of defined updates show progress before forced exits (7,100 updates) and 35.7% before earned exits
  (12,700 updates); in 6A to 6D 1.7% and 34.2%; in 6F 5.2% and 40.3%. Progress before an earned exit is partly
  mechanical: the lesson ended because the window statistic reached its bar.

## 5. What can and cannot be concluded

- Meets the roadmap's proposed rule on point estimates: 3.1a with the interval, at three of four settings (conditions
  i, ii, iii in both halves; W 200 with s 0.02 has a 6A to 6D ratio of 2.94). Its interval on the ratio in 6F includes 1
  for three settings (both W 100 settings and W 200 with s 0.01; W 200 with s 0.02 gives 1.06 to 62.0); the 6F half is 12
  forced lessons. H-NEW-3 is therefore **supported on point estimates and not confirmed on the check half**.
- That is a statement about selectivity, not about benefit. A detector that alarms in 23 of 24 forced hunt 1 passive lessons
  by update 225 can shorten those lessons by about 775 updates if acting on it were harmless, which the data do not test:
  several of those lessons are stuck for reasons unrelated to patience, and extending or ending them earlier is
  an intervention.
- 3.1c and 3.1a are close to the same detector on this data, since both respond to a series at zero. Neither gives an
  early signal for the beat-lesson stalls. A detector for those would need a different input than `judged`:
  the confirmation-batch record (windows that pass and batches that fail; the number of attempts per lesson is recorded)
  is the natural candidate and was not scored here.
- The roadmap's selectivity condition (ii) is easy for any rule on `judged` to pass in part, because the window
  statistic just before an earned exit is rising by construction. The earned side of every ratio here is therefore
  biased low.
- Other limits: windows overlap, so the 25-update alarm rule and the bootstrap over lessons treat correlated updates; the
  slope interval ignores autocorrelation of the series; the hunting and survival series are on different scales and
  noise levels from the win series; 6F has 12 forced eligible lessons and one is hunt 1 passive.

## 6. Proposed definitions (not adopted; all retrospective, exploratory)

**Stagnation (a lesson-level alarm).** The series `J` shows stagnation at update `t` when the upper 95% bound of its
100-update (or 200-update) least-squares slope is below 1 or 2% of the bar per 100 updates, for 25 consecutive updates
(3.1a), or when its trailing 20-update mean is below 5 or 10% of the bar from update 200 (3.1c). Report which
of the two fired: they mean different things (no upward trend with noise; at zero).

**Genuine progress.** In a window of 100 updates the mean of `J` rose over the previous 100 by more than 2 standard errors
and by at least 0.1 of the bar (the definition used in section 4.3). Sensitivity: window, 1.5 or 2 standard errors, minimum gain
0.05 or 0.1. Also reported per million environment interactions so batch size does not change what counts.

**Mastery (independent of the promotion trigger; links H-083).** A lesson is mastered at update `t` when a policy frozen
at `t` scores at or above the bar minus a tolerance (0 or 0.02) on `n` fresh games (60 or 120) with seeds used by neither the
window nor the confirmation batch, judged by the lower bound of its interval. This is the replay H-083 proposes, and
it separates skill from the selection of a running maximum of 6-game means. **It cannot be computed retrospectively**: runs
keep the champion but not the per-update policies, so the only fresh-sample records are the confirmation batches
(60 games, only when a window passed) and the retention replays (5 games after later promotions). A forced promotion
without mastery is then a forced exit whose fresh score is below the bar. Of the 25 forced hunt 1 passive lessons only
one has any confirmation attempt, so retrospectively no forced promotion can be classified. Prospectively it needs
an optional policy snapshot at every lesson exit and at fixed intervals in a long lesson.

**Recovery.** After a disturbance (a promotion, a rate restart or a forgetting event) recovery is the first update at which
the 20-update mean of `J` on the current lesson returns to within 0.05 of its running maximum over the 100 updates
before the disturbance, or, for an older lesson, when its retention replay returns to within 0.05 of its replay at
promotion. Time to recovery is measured in updates and in interactions, censored at the end of the lesson.
Not yet computed.

**Catastrophic forgetting.** After a later promotion a lesson is forgotten when its replay score is below half its bar
in two consecutive retention records while its replay at its own promotion was at or above the bar. The replays are five
games, so one low record means little. Descriptive counts from `retention_counts.py` (4,076 cells in 99 runs): the
share of cells below the bar is 37.4% at age 0 (the lesson just passed, 842 cells), 32.7% at age 1 (743), 34.6% at age 2 (644) and
27.7% at age 3 or more (1,847); below half the bar, 14.9%, 10.8%, 5.6% and 1.9%. The below-bar share does not rise
with age (a lesson just passed is below its bar more often than an old one, which is the window selection again), and
the share below half the bar falls with age. At five games the data show no forgetting signal and could not
show a small one. A test of forgetting needs more replay games per lesson (20 or more) and the same replay at
promotion and later.

**Prolonged floor exposure (not by itself stagnation).** The share of a lesson's updates with the effective rate below
a floor `f` (1e-4, 3e-5, 1e-5), from the recorded rate (`extra_learning_rate`). It is an exposure variable. It becomes
relevant to stagnation only in the joint form "floor-bound and flagged", which section 4.3 shows is dominated by the
same forced hunt 1 passive lessons. Earned promotions occurred at rates down to 3.4e-5, so low rate is not stagnation.

## 7. Next steps this page does not take

- Score the confirmation-batch record (attempts without a pass) as a candidate for beat-lesson stalls.
- Rerun with the 6F stage 2 runs as a second check half when they finish, with the settings frozen from this page.
- Record, per update, gradient norm, clip fraction, parameter change, and the hunting instrumentation listed in
  HUNT1_PASSIVE.md, so a detector can use something besides `judged`.

## Proposed registry changes (not applied)

- **H-NEW-3 (RQ-NEW-1):** status "supported on point estimates; check half inconclusive". Add: 3.1a with the interval
  (three of four settings of W 100 or 200 and s 0.01 or 0.02) meets (i), (ii), (iii) in 6A to 6D and in 6F on point estimates; 3.1b and the
  point-slope variant fail (i); 3.1c meets (i) and (iii) with an earned-exit rate of 0. Both alarm mainly on hunt 1
  passive lessons at zero (23 of 24 forced in 6A to 6D) and on 7 of 34 (3.1a) or none (3.1c) of the forced beat lessons
  in 6A to 6D. The ratio interval in 6F includes 1 for three of the four 3.1a settings. Source: this page.
- **RQ-NEW-1:** note that a detector on `judged` alone does not see the beat-lesson stalls; the confirmation-batch record
  is the candidate input.
- **RQ-083 / H-083:** note that mastery cannot be computed from existing runs (no policy snapshots); the proposed
  replay needs a snapshot at each lesson exit.
- **Instrumentation item:** policy snapshot at every lesson exit; more retention replay games (20 or more); the
  sighting and action counts in HUNT1_PASSIVE.md section 5.
