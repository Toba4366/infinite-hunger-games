# Retrospective analysis: curriculum timing and learning-rate exposure in the existing 6A to 6F runs

**Status: retrospective association, exploratory, uncorrected.** Every number below re-analyses finished runs. Nothing
was trained. No p value or interval is adjusted for the number of comparisons, and none is a registered test. Where a
number is a count of how often something *would have* happened (a floor binding), it describes the runs that were
actually run, not runs that would have been run with the change. Written 2026-12-25 by lane F1 of the curriculum-aware
optimisation programme (owner's mandate, [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) entry 2026-12-25, items 7
and 8). It does not repeat [RETRO_LEARNING_DYNAMICS.md](RETRO_LEARNING_DYNAMICS.md), which covers window-to-batch gaps,
transitions and variance in the 0.10 and 0.11 frontier runs; this page covers the learning-rate schedule and the
forced-promotion rule in the 0.11.1 to 0.12.3 runs.

## 1. Data and what was recorded

### 1.1 The runs

99 runs, 220,727 PPO updates, 941 lesson entries, read from `results/<run>/runs/ppo_*/learning.json`,
`promotions/promotions.csv`, `config.json` and `results.csv`. The unit is one run (one learner). Seed numbers repeat
across experiments, so a run is named below by arm and seed.

| Experiment | Arm (runs) | Rate | Games per update | Seeds |
| --- | --- | --- | --- | --- |
| 6C controls | control (5): four archived 0.11.1 `batch64` runs (rate not recorded, taken as 1e-3) and `control_s22` (0.12.1) | constant 1e-3 | 64 | 16, 19, 20, 21, 22 |
| 6A | k_strong (5), k_mild (5) | constant, target-KL | 64 | 16, 19 to 22 |
| 6B | linear (5), cosine (5) | falls over the run | 64 | 16, 19 to 22 |
| 6C | decay_fast (5), decay_slow (5) | lesson schedule, decay 0.005 and 0.001 | 64 | 16, 19 to 22 |
| 6D | d_control, d_kl, d_sched, d_both (8 each) | constant or schedule (0.005), with or without target-KL | 64 | 23 to 30 |
| 6F stage 1 | f_c64, f_s64, f_c128, f_s128 (8 each) | constant or schedule (0.005) | 64 or 128 | 39 to 46 |

The lesson schedule is `lr = 1e-3 x exp(-d x t)` with `t` the updates since the last promotion
(`hunger_games/training/reinforce.py`, `scheduled_learning_rate`). "Schedule arms" below means the 37 runs with decay
0.005: decay_fast, d_sched, d_both, f_s64 and f_s128. Every lesson has the same patience, 1,000 updates, so a forced
promotion is exactly a lesson of 1,000 updates (checked: all 71 ledger rows with exit `patience` in the 99 runs have
`iterations` equal to 1000). This page calls an exit `patience` forced and an exit `merit` earned.

### 1.2 Inventory: what is recorded per update, and what is not

| Quantity | Recorded? | Where |
| --- | --- | --- |
| Effective policy learning rate | Yes, every update, from 0.12.0 (the four archived 0.11.1 control runs `batch64_s*` lack it; their rate is the configured constant 1e-3) | `learning.json`, `extra_learning_rate` |
| Lesson name and index | Yes | `lesson`, `stage` |
| Forced or earned promotion | Yes, per lesson | `promotions.csv`, `exit` = `merit`, `patience`, `still there` |
| Promotion window statistic and its bar | Yes, nearly every update (some rows empty) | `judged`, `judged_bar` |
| Window passes, attempts | Per lesson only | `promotions.csv` `first_candidate`, `attempts` |
| Confirmation batches (fresh-seed) | Yes, on the update they ran (tens to over a hundred per run) | `extra_confirmation` |
| Policy entropy and normalised entropy | Yes | `entropy`, `extra_normalised_entropy` |
| Approximate KL | Only in runs with a target-KL monitor (k_strong, k_mild, d_kl, d_both) | `extra_kl` |
| Optimiser passes completed, KL stop fired | Yes (0.12.0 on) | `extra_update_epochs`, `extra_early_stopped` |
| Policy and value loss | Yes | `extra_policy_loss`, `extra_value_loss` |
| Retention panel after promotions | Yes (about 9 rows per run) | `extra_retention`, `retention/` |
| Clip fraction | **No** | |
| Gradient norm (before or after clipping) | **No** | |
| Size of the parameter change per update | **No** | |
| Floor activation, restarts, time since improvement | **No** (derived here from the rate and `judged`) | |
| Per-update value-network rate | **No** (the value rate is scaled by the same factor, by design) | |

### 1.3 Scripts

All under [scripts/retro_curriculum/](scripts/retro_curriculum/), read-only over `results/`, run with `python3 -I`,
every line commented, ruff clean. Outputs go to a scratch folder given by `--out` / `--tables`:
`common.py` (loader), `build_tables.py` (writes `iterations.csv`, `lessons.csv`, `runs.csv`, `inventory.csv`),
`q1_floors.py`, `q2_stagnation.py`, `q3_associations.py`, `q4_savings.py`, `q5_q6_forced.py`. Order: `build_tables.py`
first, then any `q*.py` with `--tables` pointing at its output folder. The CSV outputs are not committed.

## 2. Q1: how often and how long would a rate floor have been active

A floor `F` replaces the recorded rate with `max(lr, F)`. It binds on an update when the recorded rate is below `F`.

**Arithmetic first.** With `lr = 1e-3 x exp(-0.005 t)` the rate first falls below 1e-4 at 461 updates after a
promotion, below 3e-5 at 702 and below 1e-5 at 922. All three are inside the 1,000-update patience, so a floor can only
bind in a lesson that lasts longer than 460 updates. With decay 0.001 (decay_slow) the thresholds are 2,303, 3,507 and
4,606 updates, none reachable within a lesson; decay_slow's lowest rate was 3.7e-4, linear's 3.1e-4 and cosine's 2.4e-4.
So no floor of 1e-4 or below touches those three arms (15 runs): they are out of scope for the rest of this section.

**Counts in the 37 schedule runs** (`q1_arm.csv`, `q1_lesson.csv`, `q1_binding.csv`):

| Floor | Runs with at least one update below it | Lessons touched (of 370 entered) | Updates below it (of 53,158) | Largest gain in a run's summed rate |
| --- | --- | --- | --- | --- |
| 1e-4 | 15 of 37 | 20 (12 forced, 6 earned, 2 final) | 7,399 (13.9%) | +10.2% |
| 3e-5 | 9 of 37 | 12 (all forced) | 3,576 (6.7%) | +1.2% |
| 1e-5 | 9 of 37 | 12 (all forced) | 936 (1.8%) | +0.04% |

By arm, runs touched by the 1e-4 floor and their share of that arm's updates: decay_fast 4 of 5 (19.1%, seeds 16, 19,
20, 21); d_sched 3 of 8 (8.4%, seeds 24, 25, 29); d_both 5 of 8 (24.7%, seeds 23, 24, 25, 29, 30); f_s64 2 of 8 (2.9%,
seeds 41, 44); f_s128 1 of 8 (11.6%, seed 44). The 3e-5 and 1e-5 floors touch the same 9 runs and nothing else:
decay_fast seeds 16, 19, 21; d_sched seed 29; d_both seeds 23, 24, 29, 30; f_s128 seed 44. In games, a forced lesson at
64 games per update spent 34,496 games below 1e-4 (539 updates), 19,072 below 3e-5 (298) and 4,992 below 1e-5 (78); at
128 games the same updates are twice the games.

**By lesson** (schedule runs pooled, 37 lessons entered per lesson name): the floors bind in hunt 1 passive (12 lessons
below 1e-4, 9 below 3e-5 and 1e-5; 9 of the 12 were forced), beat 1 (4 below 1e-4, 3 below the lower two; 3 forced), beat 3
(2, earned at 488 and 503 updates), and the open-ended final lesson (2, seeds d_sched 24 and f_s64 44, which met the
criterion there). No other lesson ran past 460 updates in a schedule run.

**Reading.** The 3e-5 and 1e-5 floors would have been active only in the 12 forced lessons, for the last 298 and 78
updates of each (9 runs). Within these runs the summed learning rate would have changed by at most 1.2% and 0.04%. On
the realised data a 1e-5 floor is indistinguishable from no floor (1.8% of updates, no run changed by more than
0.04% in summed rate), and a 3e-5 floor is close to it; a 1e-4 floor is the only candidate that differs, in 20 lessons
of 15 runs. Whether any floor would turn a forced lesson into an earned one cannot be read from these data, because the
paths after the floor would be different paths. In 6F stage 1 specifically (16 schedule runs, seeds 39 to 46), only
three runs touched 1e-4 (f_s64 seeds 41, 44; f_s128 seed 44) and only one touched the lower floors; f_s64 had no forced
promotion at all.

## 3. Q2: the rate before earned and forced promotions, and during stagnation

### 3.1 Rate at the end of the lesson

Schedule runs (`q2_exit_rate.csv`):

| Exit | Lessons (runs) | Median rate at last update | Range | Median length |
| --- | --- | --- | --- | --- |
| Earned (merit) | 321 (37) | 6.8e-4 | 3.4e-5 to 9.8e-4 | 78 |
| Forced (patience) | 12 (9) | 6.8e-6 | 6.8e-6 (all) | 1,000 |
| Run ended there | 37 (37) | 6.6e-4 | 3.2e-5 to 9.8e-4 | 83 |

The forced rate is not an observation about forced promotions; it is arithmetic (`1e-3 x exp(-0.005 x 999)`), because
patience is 1,000 updates. Six earned promotions (of 321) happened with the rate below 1e-4 (d_both 25 hunt 1 passive at
656 updates; d_sched 25 hunt 1 passive at 606 and beat 3 at 488; decay_fast 20 beat 1 at 466 and beat 3 at 503; f_s64 41
hunt 1 passive at 676). So promotions are earned at rates as low as 3.4e-5, but rarely.

### 3.2 How lessons that run long end, by arm (counts)

Lessons still running T updates after entry, and how they ended (`q2_hazard.csv`). "Sched" is decay_fast, d_sched and
f_s64 (no KL stop, 64 games); "const" is control, d_control and f_c64 (no KL stop, 64 games).

| Lessons | T | Sched: still running, earned / forced | Const: still running, earned / forced / run ended |
| --- | --- | --- | --- |
| hunt 1 passive | 300 | 11 (11 runs): 7 / 4 | 18 (18 runs): 17 / 1 / 0 |
| hunt 1 passive | 460 | 6: 2 / 4 | 10: 9 / 1 / 0 |
| hunt 1 passive | 700 | 4: 0 / 4 | 4: 3 / 1 / 0 |
| beat lessons | 300 | 11 (8 runs): 11 / 0 | 43 (20 runs): 14 / 22 / 7 |
| beat lessons | 460 | 3: 3 / 0 | 37: 10 / 22 / 5 |

On hunt 1 passive, a lesson still running at 460 updates ended earned in 2 of 6 schedule lessons against 9 of 10
constant lessons (Fisher exact, unadjusted p 0.036; at T = 300, 7 of 11 against 17 of 18, p 0.054). The schedule's
forced lessons were seeds 16, 19, 21 (decay_fast) and 29 (d_sched); the one constant forced lesson was d_control seed
30. On the beat lessons the pattern reverses: 0 forced in the 56 schedule lessons that lasted more than 100 updates
against 22 forced in 61 constant lessons. These counts use only the no-KL 64-game arms. Outside that cohort the schedule
arms had 3 forced beat 1 lessons (d_both 2, f_s128 1) and 5 forced hunt 1 passive lessons (d_both 4, f_s128 1), and d_kl
was forced at hunt 1 passive in 5 of 8 runs (k_strong 4 times), so d_both's 4 against d_kl's 5 shows no shift under
target-KL. Hunt 1 passive is a forced-promotion hotspot across arms; the shift claim is limited to the no-KL 64-game
cohort. This is the pattern 6C reported (forced promotions moved from the beat lessons
to hunt 1 passive, `EXP6C_RESULTS.md`) with a count by lesson. The 128-game cells have too few long lessons to say
anything (f_s128: one hunt 1 passive and one beat 1 lesson, both forced, seed 44; f_c128: 3 forced, all in beat
lessons).

Two cautions. The cohorts at T are selected (the lessons that survive to 460 updates are the slow ones in each arm), and
a lesson that is slow on hunt 1 passive is slow because the learner has not yet produced a kill: at updates 300 to 399
the schedule's forced lessons had a median window statistic of 0.0008 of its bar (section 6), so a rate of 1.8e-4 did
not meet a learner that was close.

### 3.3 Stagnation: definition fixed before computing

Inside one lesson, let `J(t)` be the recorded window statistic `judged` at update `t` after entry and `B(t)` its running
maximum from entry. Update `t` (with `t >= W`) is **stagnant** if `B(t) - B(t - W) <= EPS`: the best window statistic of the
lesson rose by at most `EPS` over the last `W` updates. Primary: `W` = 100 updates, `EPS` = 0.01 (the statistic runs
0 to 1). Sensitivity: `W` in {50, 100, 200, 400}, `EPS` in {0, 0.01, 0.02}. Missing `judged` values are skipped. The
final open-ended lesson is excluded. Defined for lessons in schedule runs (5 arms) and constant 64- and 128-game runs
without KL.

Result at the primary setting (`q2_stagnation_grid.csv`): of 27,608 defined updates in the schedule runs, 58.7%
were stagnant (86 lessons with at least one stagnant update); in constant 64-game runs 73.0% of 40,310; constant 128-game
runs 75.2% of 9,265. The median rate at a stagnant update in the schedule runs was 1.8e-4; 37.8% of stagnant updates
were below 1e-4, 19.8% below 3e-5 and 5.2% below 1e-5 (against 8.4% of non-stagnant updates below 1e-4).

Sensitivity (schedule runs, `EPS` 0.01): the share of stagnant updates below 1e-4 is 28.0% at `W` 50, 37.8% at 100,
56.5% at 200 and 96.8% at 400. That is not a finding about stagnation: a larger `W` only moves the first defined update
later in the lesson, and the rate is a function of time. The stagnant share itself is stable (63.6%, 58.7%, 58.2%,
66.0%) and depends little on `EPS` in 0 to 0.02 (within 3.5 points at every `W`). The running maximum can only rise, so a stagnant
share that rises with time in the lesson is partly mechanical, and the same-time cohorts below are survivor-selected
(only lessons still running are counted).

The comparison that is informative is the stagnant share at the same time since entry (`q2_stagnation_by_time.csv`,
`W` 100, `EPS` 0.01; share of updates stagnant, schedule against constant 64 games):

| Updates since entry | Schedule (lessons) | Constant 64 (lessons) |
| --- | --- | --- |
| 100 to 199 | 34.7% (149) | 36.0% (100) |
| 200 to 299 | 58.7% (76) | 75.3% (71) |
| 300 to 459 | 73.9% (39) | 77.3% (64) |
| 460 to 699 | 83.0% (18) | 83.8% (48) |
| 700 to 999 | 89.8% (12) | 92.5% (31) |

The two arms are close at the same time in the lesson, once the rate differs by up to 60-fold (7e-4 near update 300 to
1e-5 near 900). By this definition, stagnation is mostly a feature of time in the lesson, not of the rate. **The
definition is also not selective**: more than 70% of updates after 200 in the lesson count as stagnant in both arms, so a
trigger built on it would fire in nearly every long lesson. A usable stagnation signal needs a stricter statistic
(a smoothed trend of `judged`, or confirmation-batch failures); that is a design question, not answerable here.

## 4. Q3: associations among rate, KL, entropy and update size

Inside a lesson the schedule's rate is a fixed function of the time since promotion, so the two are perfectly collinear
in schedule runs and cannot be separated by regression. The only contrast available is schedule against constant at the
same time since entry. All figures are medians over lessons (a lesson is one run and one lesson name; at least 20 updates
in the band); the n in each cell is small at long times.

**KL and the target-KL stop** (`q3_kl_by_band.csv`; d_kl is constant rate with target-KL, d_both is schedule with
target-KL; 8 runs each, seeds 23 to 30). The only arms with KL recorded in this comparison:

| Updates since entry | d_kl: median KL, share of updates stopped early, passes done | d_both: median rate, KL, stopped early, passes done | d_kl / d_both lessons |
| --- | --- | --- | --- |
| 0 to 99 | 0.0139, 45%, 3.2 | 7.9e-4, 0.0113, 21%, 3.7 | 43 / 46 |
| 100 to 299 | 0.0136, 44%, 3.3 | 4.0e-4, 0.0066, 0%, 4.0 | 35 / 25 |
| 300 to 459 | 0.0146, 52%, 3.3 | 1.5e-4, 0.0036, 0%, 4.0 | 23 / 10 |
| 460 to 699 | 0.0137, 46%, 3.1 | 5.9e-5, 0.0018, 0%, 4.0 | 21 / 7 |
| 700 to 999 | 0.0137, 44%, 3.1 | 1.6e-5, 0.0007, 0%, 4.0 | 14 / 6 |

With the schedule, the recorded KL falls in step with the rate (0.011 to 0.0007). The "0%" and "4.0 passes" cells above are
medians over lessons. Pooled over updates in d_both the stop fired on 25.6% of updates at 0 to 99, 0.9% at 100 to 299
(38 updates, seeds 23, 24 and 30; the largest KL there was 0.136) and 0% from 300 on. So the stop was inactive in nearly
all updates after 100, but it fired on rare spikes in 3 of 8 runs. Under a constant rate it fires on roughly half the
updates at every time. This is an association. It is consistent with F-082's finding that target-KL alone did not help.
Why the stop goes quiet (the rate keeping KL below the target) is a plausible mechanism and was not tested, and d_both
against d_sched after update 100 was not compared directly.

**Entropy** (`q3_entropy_slope.csv`; normalised entropy, slope per 100 updates by least squares, lessons of at least 560
updates, so early = updates 0 to 199, late = updates 460 on). Late slope: schedule (64 games) +0.004 over 6 lessons in 6
runs; constant (64 games) -0.001 over 39 lessons in 20 runs; constant 128 +0.004 over 9 lessons in 6 runs (schedule 128:
2 lessons in 1 run, not summarised). Median normalised entropy by band (schedule 64 against constant 64): 0.328 against
0.294 at 0 to 99, 0.281 against 0.273 at 300 to 459, 0.301 (8 lessons) against 0.264 (46) at 460 to 699, 0.320 (4)
against 0.242 (29) at 700 to 999. Entropy stayed higher in the long schedule lessons than in the long constant ones, by
0.04 to 0.08 in normalised units (the schedule's level was already 0.03 higher at the start of lessons). The schedule
cohorts at long times are 4 to 8 lessons chosen by being slow (section 3.2), the early slopes of those few lessons are
not comparable with the 39 constant lessons (-0.09 against -0.009 per 100 updates), and no test is attempted. Treat it as
a pointer, not a result.

**Update size.** The per-update change in normalised entropy (absolute value), a proxy for how far the policy moved, did
not fall as the rate fell: schedule 64 median 0.0088 (0 to 99), 0.0084, 0.0086, 0.0108 (8 lessons), 0.0096 (4); constant
64 0.0080, 0.0079, 0.0080, 0.0079, 0.0074. The entropy is measured on fresh rollouts each update, so sampling noise
dominates and the proxy cannot see a 60-fold change in step size. Mean absolute policy loss did fall with the rate
(schedule 64: 0.0070, 0.0070, 0.0054, 0.0038, 0.0020; constant 64: 0.0082, 0.0080, 0.0084, 0.0084, 0.0084), which fits
smaller steps, but the loss is not a measure of step size and the mechanism was not checked. **Missing instrumentation:**
gradient norm, clip fraction, the L2 size of the parameter change, and KL in the schedule runs that had no monitor
(6C, 6D d_sched, 6F). Without those, "the updates were small when the rate was low" is plausible and unmeasured outside
d_both.

## 5. Q4: which lessons account for the schedule's savings

For each run the updates spent in each lesson sum to the run's length (the update of the criterion, or the 3,150 cap).
The difference in mean run length, schedule minus constant, therefore splits exactly into one term per lesson
(`q4_lesson_savings.csv`; 95% percentile bootstrap intervals, 4,000 resamples, unadjusted; runs are resampled within
arm without blocking by seed, and a seed-paired version gives -1,956 to -1,254 at 64 games and -1,747 to -902 at 128).
Totals are restricted at the 3,150-update cap: a constant run that hit the cap is entered at 3,150, so constant-arm
totals are lower bounds and the savings are lower bounds (the schedule arms were never censored). A lesson a run never
entered counts as 0 updates, so a lesson's term mixes "reached it" and "how long it took". The per-lesson shares are an
attribution of updates, not a causal split.

**Relation to the registered O2.** The frozen 6F analysis (`results/exp6f_analysis/an_frozen/summary.md`) reports
iterations to criterion restricted at tau_2 = 2,650 with a seed-paired permutation test, as constant minus schedule:
S64 against C64 1,250, S128 against C128 1,128, interaction -122 (-584 to 278). The figures here use the 3,150 cap, an
unpaired bootstrap and schedule minus constant (-1,622, -1,304, +318), so they differ in horizon, method and sign. They
are descriptive decompositions, not the registered O2, whose verdicts stand.

**6F stage 1** (8 runs per arm, seeds 39 to 46). Mean updates per run, schedule minus constant (interval), and share of
the total:

| Lesson | Batch 64: diff (interval), share | Batch 128: diff (interval), share |
| --- | --- | --- |
| survive | -49 (-112 to +4), 3% | -30 (-64 to -3), 2% |
| hunt 1 passive | -112 (-272 to +58), 7% | +103 (-40 to +299), -8% |
| beat 1 | -532 (-772 to -254), 33% | -273 (-563 to +42), 21% |
| beat 3 | -263 (-533 to -20), 16% | -173 (-493 to +88), 13% |
| beat 7 | -88 (-351 to +89), 5% | -70 (-163 to +8), 5% |
| beat 23 | -119 (-374 to +87), 7% | -260 (-481 to -54), 20% |
| generalise (final) | -457 (-920 to -16), 28% | -572 (-1,142 to -35), 44% |
| **Total** | **-1,622 (-1,959 to -1,248)** | **-1,304 (-1,788 to -736)** |

Other lessons (survive the rules, hunt 1 aggressive, beat 11) contribute under 5% each. The constant arms were forced
through beat 1 in 4 of 8 runs at 64 games (0 of 8 under the schedule) and in 1 of 8 at 128 (1 of 8 under the schedule),
and through beat 3 in 1 and 2 runs; the largest lesson terms sit where the constant arms were forced.

**Does it differ by batch size?** The batch-by-schedule difference of differences, in updates, is +318 per run (the
schedule saves 318 fewer updates at 128 than at 64; interval -328 to +1,018), and in training games (updates times
games per update) -63,112 (the schedule saves more games at 128; interval -132,353 to +14,322). Per lesson, no
difference of differences excludes zero. The two largest are beat 1 (+259 updates, interval -133 to +667) and hunt 1
passive (+215, -17 to +474; the one forced 128-game schedule lesson there is f_s128 seed 44); the largest in the other
direction is beat 23 (-141, -458 to +201). With 8 runs per cell the data neither show nor exclude a batch-dependent
change in where the schedule saves.

**Elsewhere** (same decomposition; arm sizes in parentheses):

| Comparison | Total (interval) | Largest lesson terms |
| --- | --- | --- |
| 6D no KL: d_sched vs d_control (8, 8) | -1,564 (-1,882 to -1,135) | beat 1 -461 (29%), beat 23 -362 (23%), beat 3 -235 (15%), hunt 1 passive -171 (11%) |
| 6D with KL: d_both vs d_kl (8, 8) | -1,347 (-1,676 to -967) | beat 1 -412 (31%), survive the rules -260 (19%), survive -245 (18%), generalise -224 (17%); beat 23 +136 (+39 to +223) |
| 6C: decay_fast vs control (5, 5) | -1,073 (-1,450 to -537) | beat 7 -527 (49%), beat 23 -381 (35%), beat 3 -268 (25%), beat 1 -209 (19%); hunt 1 passive +303 (-19 to +611) |
| 6C: decay_slow vs control (5, 5) | -303 (-774 to +284) | beat 7 -507; generalise +277 (+54 to +526) |

Across the five comparisons with the decay 0.005 schedule (6F at 64 and at 128 games, 6D with and without KL, 6C
decay_fast), beat 1 and beat 3 save updates in all five (point estimates), beat 23 in four (6D with KL is +136), and hunt 1
passive in three (-112, -171, -27; +103 and +303 in the other two). The interval excludes zero for beat 1 in 6F at 64 games
and in both 6D comparisons, for beat 23 in 6F at 128, 6D no-KL and 6C, and for beat 3 in 6F at 64. The savings sit in the
lessons where the constant arms had forced promotions. The d_kl arm entered the late lessons in only 3 to 6 of its 8 runs,
so the late-lesson terms for 6D with KL are small partly because few constant runs got there. Constant runs that hit the 3,150 cap are censored there (6 of 8 d_control, 7 of 8 d_kl, 5 of 8 f_c64, 4 of 8
f_c128, 3 of 5 control), so every total is a lower bound on the true saving.

## 6. Q5: prolonged lessons, forced promotions, entropy, rate and update size

**Prolonged** means a lesson of at least 400 updates (final open-ended lesson excluded). To keep time in the lesson equal,
the groups are compared in updates 300 to 399 after entry (`q5_window.csv`; medians over lessons; arms without a KL stop
only; "judged / bar" is the window statistic over the bar it must reach):

| Arms | How the lesson ended | Lessons (runs) | Rate | Normalised entropy | Entropy change per update | Judged / bar |
| --- | --- | --- | --- | --- | --- | --- |
| Schedule | earned | 8 (6) | 1.8e-4 | 0.233 | 0.0081 | 0.84 |
| Schedule | forced | 6 (5) | 1.8e-4 | 0.242 | 0.0084 | 0.0008 |
| Constant | earned | 29 (20) | 1.0e-3 | 0.265 | 0.0085 | 0.82 |
| Constant | forced | 26 (18) | 1.0e-3 | 0.256 | 0.0072 | 0.76 |
| Constant | run ended there | 5 (5) | 1.0e-3 | 0.297 | 0.0074 | 0.47 |

Nothing in the rate (equal by construction within an arm at this time), the entropy or the entropy change separates a
lesson that was later forced from one that was later earned, in either arm. What does separate them is the window
statistic. In the constant arms the lessons that ended forced were at 76% of the bar at updates 300 to 399, close to the
earned ones (82%); the schedule's forced lessons were at 0.08% of the bar: they are the hunt 1 passive lessons (5 of 6;
the sixth is f_s128 seed 44 beat 1) where the learner had not yet produced a kill, a different situation from the
constant arms' near-misses. The window statistic is the only recorded quantity here that tells them apart, and it says
the schedule's forced lessons were stuck at zero, not stalling near the bar. A low rate was present in those lessons
(1.8e-4 and falling), but also in the 8 earned schedule lessons; the data cannot say whether a higher rate would have
found the kill sooner.

**Successful against unsuccessful runs.** All 29 runs in the four schedule arms without KL met the win criterion, so the
contrast exists only in the constant arms: 11 of 29 met it (control 2 of 5; d_control 2 of 8; f_c64 3 of 8; f_c128 4 of
8). Runs that did not meet it: control seeds 16, 19, 22; d_control 23, 24, 25, 28, 29, 30; f_c64 41, 42, 43, 45, 46;
f_c128 39, 42, 44, 46 (18 runs). At least one forced promotion: 13 of 18 unsuccessful against 5 of 11 successful (Fisher
exact p 0.24). Median normalised entropy in the beat lessons, 0.267 (unsuccessful, n 18) against 0.276 (successful, n
11); Mann-Whitney p 0.57. Neither separates success from failure at these sizes; the sizes would detect only large
differences.

## 7. Q6: forced promotions and later difficulty (RQ-079)

Associational only: a forced promotion is not assigned, it befalls a learner that was slow on the lesson, and a learner
slow on one lesson may be slow on the next for the same reason.

**Next-lesson length** (`q6_next_lesson.csv`, `q6_next_by_name.csv`; pairs of a lesson and its successor, excluding the
open-ended final lesson):

| Arms | Predecessor ended | Pairs (runs) | Next lesson: median length | Next lesson forced |
| --- | --- | --- | --- | --- |
| Constant | forced | 22 (14) | 86 | 4 (18%) |
| Constant | earned | 210 (29) | 90.5 | 22 (10%), plus 8 ended by the run |
| Schedule | forced | 6 (5) | 5 | 0 |
| Schedule | earned | 226 (29) | 77.5 | 6 (2.7%) |

Pooled, the medians are the same, because the successor lesson's identity dominates. Within the successor, only one
contrast has enough pairs: constant arms, beat 3 after beat 1 forced against earned: 10 pairs median 655.5 updates (4
forced) against 19 pairs median 129 (2 forced); Mann-Whitney p 0.069. Beat 7 (6 against 23: 80.5 against 121, p 0.53) and
beat 11 (5 against 24: 31 against 23.5, p 0.62) show no such pattern. For the schedule, the 5 forced hunt 1 passive
lessons (seeds decay_fast 16, 19, 21; d_sched 29; f_s128 44) were followed by hunt 1 aggressive lessons of 5 updates,
the same as after earned exits; the one forced beat 1 was followed by beat 3 for 26 updates. A second forced promotion
in the next lesson followed 4 of 22 forced constant predecessors against 22 of 210 earned ones, and 0 of 6 forced
schedule predecessors against 6 of 226.

**Later difficulty and final wins, by run** (`q6_run_level.csv`; solo wins are of 75, from `results.csv`):

| Stratum | Runs forced / not | Median solo wins forced / not | Mann-Whitney p | Criterion reached forced / not | Median run length (updates) forced / not |
| --- | --- | --- | --- | --- | --- |
| Schedule, no KL (29) | 5 / 24 | 8 / 11 | 0.47 | 5 of 5 / 24 of 24 | 1,826 / 1,295.5 |
| Constant, no KL (29) | 18 / 11 | 9 / 9 | 1.00 | 5 of 18 / 6 of 11 | 3,150 / 2,650 |
| All 99 runs | 49 / 50 | 9 / 10 | 0.076 | 23 of 49 / 43 of 50 | 3,150 / 1,562.5 |

Spearman correlation of the number of forced promotions with solo wins: schedule -0.15 (p 0.44, n 29), constant +0.09
(p 0.63, n 29), all 99 runs -0.17 (p 0.084). The pooled row mixes arms with different baselines (k_strong forced 10
promotions in 5 runs and won 5.4 of 75 on average in 6A) and is shown only because the owner asked about it; the
within-stratum rows are the fairer reading, and they show no detectable association at these sizes (5 forced runs in the
schedule stratum). The one pooled contrast that moves, criterion reached 23 of 49 against 43 of 50, mostly reflects which
arm a run was in.

**By lesson where forced** (`q6_by_lesson.csv`): updates after the lesson and median solo wins for runs forced there
against runs that earned it. Schedule, hunt 1 passive (5 forced, seeds 16, 19, 21, 29, 44; 24 earned): 676 against 847
updates after, 8 against 11 wins. Constant, beat 1 (10 forced, seeds 19, 24, 25, 27, 30, 41, 42, 43, 45, 46; 19 earned):
1,609 against 1,764, 9 against 9. Constant, beat 3 (6 forced; 23 earned): 556 against 1,285, 9.5 against 9; beat 7 (5; 24):
608 against 929.5, 9 against 9; beat 23 (4; 17): 319 against 643, 9.5 against 8. "Updates after" is censored by the
3,150 cap and ends when the criterion is met, so it is short for runs that succeeded early and for runs that were forced
late in a run; it is reported, not interpreted.

**Reading.** With 22 constant and 6 schedule forced predecessors, 5 schedule forced runs, and lesson identity entangled
with exit type, the data neither support nor exclude a link between a forced promotion and later difficulty. The only
hint, constant arms beat 3 after a forced beat 1, is one of three successor lessons examined, at p 0.069 unadjusted; about
10 or more unadjusted tests were run in this section, and that p value survives no multiplicity correction. The
schedule moves forced promotions to hunt 1 passive and away from the beat lessons (section 3.2); the 5 schedule runs that
were forced reached the criterion (5 of 5) in a median of 1,826 updates against 1,295.5 for the 24 that were not.

## 8. Q7: what existing data can answer

| Question | Answerable from existing data? | What is missing, and what would settle it |
| --- | --- | --- |
| How often would a 1e-5, 3e-5 or 1e-4 floor have been active? | **Yes** (section 2) | Nothing. |
| Would floor arms differ from no floor at all? | **Partly.** 1e-5 and 3e-5: barely (9 runs, only forced lessons, at most 1.2% change in summed rate). 1e-4: yes in 15 of 37 schedule runs | Whether the changed rate changes outcomes needs an experiment: floor (none, 3e-5, 1e-4) against no floor, on the lessons that run past 460 updates; hunt 1 passive and beat 1 first. Seeds that were forced (decay_fast 16, 19, 21; d_sched 29; d_both 23, 24, 29, 30; f_s128 44) are the informative ones. |
| Is the rate lower before forced than before earned promotions? | **Partly.** Yes by arithmetic (6.8e-6 against a median 6.8e-4), but the exit rate is a function of the lesson length | A forced promotion at a rate chosen independently of lesson length (patience change or a rate reset) |
| Does low rate cause stagnation or forced promotion? | **No.** Stagnant share is the same at the same lesson time with and without the schedule (section 3.3), and the schedule's forced lessons had a window statistic near zero | A stagnation measure that selects (smoothed trend of `judged`, confirmation-batch failures), logged per update; then a restart or rate-bump arm |
| Associations among rate, KL, entropy, update size | **Partly.** KL and early-stop fraction fall with the rate in d_both (section 4); entropy is higher in long schedule lessons (n 4 to 8); entropy change is noise | Log gradient norm, clip fraction, parameter-change norm and KL in every PPO run |
| Which lessons carry the schedule's savings? | **Yes** (section 5): beat 1 and beat 3 in all five comparisons, beat 23 in four, and in 6F the final lesson | Nothing for the existing comparisons |
| Does the pattern differ by batch size? | **Partly.** Point estimates differ, no interval excludes equality (interaction +318 updates, -328 to +1,018; -63,112 games, -132,353 to +14,322) | Stage 2's design with the sample-matched cell, more seeds; or a larger batch-by-lesson design |
| Do prolonged lessons coincide with low entropy or small updates? | **Partly.** No difference in entropy, entropy change or rate between later-forced and later-earned lessons at updates 300 to 399; the window statistic differs | Gradient norm and parameter-change logging |
| Do forced promotions predict longer later lessons or fewer wins (RQ-079)? | **Partly, associational.** One hint (constant, beat 3 after beat 1 forced, p 0.069 unadjusted); no association in the run-level contrast within stratum | An experiment that manipulates patience (or remediates after a forced promotion) with a retention check; the retention matrix (`extra_retention`, about 9 rows per run) is recorded and was not analysed here |
| Does the schedule shift forced promotions toward hunt 1 passive? | **Partly, as association, in the no-KL 64-game arms only** (section 3.2: 4 of 21 against 1 of 21 forced at hunt 1 passive; 0 of 56 against 22 of 61 in beat lessons; not seen with target-KL) | Whether a higher rate at the end of hunt 1 passive would rescue those runs: floor or restart experiment |
| Does the window statistic mislead promotion timing (H-083)? | **Not in this lane.** Confirmation batches are recorded (`extra_confirmation`) | Left to the promotion-measurement lane |

## 9. Limitations

0. The control arm mixes four archived 0.11.1 `batch64` runs (rate imputed as the configured 1e-3, seeds 16, 19, 20, 21) with
   `control_s22` (0.12.1); the `batch64` runs also appear in RETRO_LEARNING_DYNAMICS.md.
1. Retrospective, with no randomisation between arms inside a lesson; the long-lesson cohorts are selected by being slow.
2. The schedule rate is a deterministic function of time in lesson, so "rate" and "time in lesson" are not separable
   in schedule runs; the contrast with constant arms is the only handle, and it rests on 4 to 8 schedule lessons at long times.
3. 99 runs but only 37 schedule runs, 12 forced lessons in 9 runs, and 5 schedule runs forced in the non-KL arms;
   seeds repeat across experiments (seed 24 is both a d_sched and a d_both run) but each run is a separate learner.
4. Floor counts use the realised rate path; a floor changes the path.
5. Intervals are unadjusted percentile bootstraps over 5 to 8 runs per arm; the lesson terms are many comparisons.
6. The 6A and 6B arms contribute only to the inventory, the floor arithmetic and the all-run contrast in section 7: none
   of them uses a lesson schedule that reaches the floors, and both 6B schedules fall over the run, not by lesson.

## Proposed registry changes (not applied)

- **RQ-080 (floor):** add "on existing data, a 1e-5 or 3e-5 floor binds only in the 12 forced lessons (9 runs; at most
  1.2% of summed rate), a 1e-4 floor in 20 lessons of 15 of 37 schedule runs; 1e-5 and 3e-5 arms would be hard to
  distinguish from no floor; first candidates are 1e-4 and a restart" (source: this page, section 2).
- **RQ-079 (forced promotion):** add "in the no-KL 64-game arms the schedule moved forced promotions from the beat lessons
  to hunt 1 passive (0 of 56 against 22 of 61 forced in beat lessons; 4 of 21 against 1 of 21 in hunt 1 passive), where
  the window statistic was near zero; not seen with target-KL (d_both 4 against d_kl 5 forced at hunt 1 passive), and hunt
  1 passive is a forced-promotion hotspot across arms; the within-stratum association of forced promotion with solo wins is not detected at 5 and 18 forced runs;
  retention matrices unexamined."
- **RQ-081 (lesson-specific decay):** add "savings concentrate in beat 1, beat 3, beat 23 and the final lesson; hunt 1
  passive is not reliably shortened (+103 and +303 updates in two of five comparisons) and is a forced-promotion hotspot
  across arms, so it is a candidate lesson for a different decay, not evidence that the schedule harms it."
- **New instrumentation item (RQ or technical debt):** log gradient norm, clip fraction, parameter-change norm, time since
  improvement and floor activation per update; and a stricter stagnation statistic, since the one tested marks over 70%
  of updates after 200 in a lesson as stagnant in both arms.
- **New candidate finding (exploratory, retrospective):** in the d_both runs the target-KL stop was inactive in nearly
  all updates after 100 updates into a lesson (pooled stop share 0.9% at 100 to 299, 0% from 300 on, against 44% to 52%
  of updates for d_kl; seeds 23 to 30), with rare spikes in 3 of 8 runs; the mechanism (the schedule's rate keeping KL
  below target) is untested.
