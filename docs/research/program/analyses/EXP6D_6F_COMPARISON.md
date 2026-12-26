# Experiment 6D against experiment 6F stage 1: where they agree, where they differ, and why the competence gain was smaller in 6F

Stage grade: **exploratory and retrospective**. Nothing here is registered, nothing is pooled, and every "association"
below is a pattern in runs that already exist, not a test of a cause. Written 2026-12-25 for the owner's item 2 of
the 2026-12-25 decision (RESEARCH_DECISIONS.md).

Inputs: the 64 run folders under `results/` (`d_{control,kl,sched,both}_s23..s30` and
`f_{c64,c128,s64,s128}_s39..s46`: `summary.json`, `config.json`, `promotions/promotions.csv`,
`runs/*/learning.json`), the 6D page [EXP6D_RESULTS.md](EXP6D_RESULTS.md), the 6F stage 1 outputs
(`results/exp6f_analysis/an_corrected/`), the calibration record [EXP6F_CALIBRATION.md](EXP6F_CALIBRATION.md), and the
code in `hunger_games/research/comparison.py` and `hunger_games/training/reinforce.py`. The numbers below come from
[scripts/exp6d_6f/compare.py](scripts/exp6d_6f/compare.py), run as
`python3 -I compare.py <results dir> <output dir>`; it writes a per-run table (`runs.csv`) and prints every number
quoted here.

## 0. Summary

- **The counts the owner quoted are right.** All 32 schedule runs (16 in 6D, 16 in 6F) met the win criterion, against
  10 of 32 runs without the schedule (3 of 16 in 6D, 7 of 16 in 6F). The "without" group mixes cells that are not
  alike: it includes 6D's target-KL arm (1 of 8) and 6F's 128-game cell (4 of 8, two of the four misses stopped by the
  stall rule). On the plainest comparison (64 games, no target-KL) it is 16 of 16 with the schedule against 5 of 16
  without.
- **The efficiency effect agrees in both experiments.** The schedule reached the criterion at about half the
  training of the controls, and the two experiments' estimates of the iterations saved overlap (section 1.3).
- **The competence effect differs.** At 64 games per update and no target-KL, the matched cells give a schedule
  advantage of +3.38 solo wins of 75 in 6D (95 percent interval +1.08 to +5.67, registered blocked, 8 seeds a cell) and +0.75 in 6F
  (-2.43 to +3.93, blocked). The two controls agree closely (8.62 against 7.75); the gap is in the schedule cell (12.00 in
  6D, 8.50 in 6F).
- **The effects are not shown to differ, and not shown to agree.** The difference of the two effects is 2.62 wins
  (paired within each experiment: standard error 1.46, interval about -0.2 to +5.5; a conservative unblocked Welch check
  gives -1.77 to +7.02).
- **Batch size and target-KL cannot explain the gap in the matched cells**, because the two matched pairs have the
  same batch (64) and neither uses target-KL. They do bear on the headline numbers (section 3.1 and 3.2).
- **The stopping rule is the largest structural difference between the arms** and it affects how both experiments'
  competence numbers should be read: schedule runs stop when they reach the criterion, at about 1,250 to 1,400
  updates; censored controls run to the 3,150-update cap. The competence comparison is therefore "schedule, stopped
  at the criterion" against "constant rate, run to the cap", not a comparison at equal training (section 3.5).

## 1. Cell by cell

### 1.1 Are the matched cells the same configuration?

The script compares every run's `config.json` (game settings, comparison settings, PPO settings, config overrides,
curriculum) with the first run of its cell, leaving out the seed, the results folder and the run name.

| Pair | Fields that differ in any run |
| --- | --- |
| `d_control` against `f_c64` | none |
| `d_sched` against `f_s64` | none |

Both pairs use: learning rate 1e-3, value learning rate 3e-3, 64 training games per update, 4 PPO epochs over each
batch, clip 0.2, minibatch 256, no target-KL, discount 0.995, `lessons_combat` curriculum, lesson patience 1,000
updates, win window 5, confirmation 60 games, 150 plus 3,000 updates (cap 3,150), 75 tournament games. The schedule
pair has `lr_schedule` lesson and `lr_lesson_decay` 0.005 (the rate restarts at 1e-3 at each promotion and falls by
exp(-0.005 x updates in the lesson)). The only differences are outside the config: the seeds (23 to 30 against 39 to
46) and the code version.

Versions. 6D ran on 0.12.2: `d_control_s23` carries the describe string `v0.12.2-1-g44ad934-dirty` and the other 31
runs `v0.12.2-2-g5b1bcf0`. 6F ran on 0.12.3 (`v0.12.3-1-ga06797a`). The 0.12.3 changelog entry says it only added
record-keeping (three step counts per iteration, no random draws), and EXP6F_CALIBRATION.md records that a 6D run
(`d_sched_s28`) rerun on 0.12.3 reproduced all 27 learning columns and the tournament exactly. That is one run, so it
supports "the version did not change the training" and does not prove it for every seed. 6D's own page says the
dirty launch ran committed code (EXP6D_RESULTS.md, section on the dirty flags).

### 1.2 The matched cells side by side

Solo wins of 75 in the tournament (one run per seed), whether the run met the win criterion (1 yes, 0 no), and the
updates trained. Seeds differ between experiments, so rows are not pairs.

| Cell | Seed: wins / met / updates trained |
| --- | --- |
| 6D `d_control` (seeds 23-30) | 23: 9/0/3150; 24: 12/0/3150; 25: 10/0/3150; 26: 6/1/1743; 27: 6/1/3113; 28: 5/0/3150; 29: 6/0/3150; 30: 15/0/3150 |
| 6F `c64` (seeds 39-46) | 39: 4/1/1971; 40: 10/1/2168; 41: 8/0/3150; 42: 5/0/3150; 43: 7/0/3150; 44: 9/1/3123; 45: 8/0/3150; 46: 11/0/3150 |
| 6D `d_sched` (seeds 23-30) | 23: 15/1/1294; 24: 13/1/1768; 25: 13/1/1828; 26: 11/1/1380; 27: 9/1/1283; 28: 8/1/858; 29: 10/1/1304; 30: 17/1/1529 |
| 6F `s64` (seeds 39-46) | 39: 3/1/1023; 40: 6/1/1510; 41: 8/1/1297; 42: 9/1/1416; 43: 11/1/1341; 44: 7/1/1406; 45: 15/1/1316; 46: 9/1/730 |

Cell summaries (8 runs each; SD is the between-seed standard deviation of wins):

| Cell | Wins mean (SD) | Met criterion | Updates trained, mean | Training games, mean | Mean updates to criterion, runs that met it |
| --- | --- | --- | --- | --- | --- |
| 6D `d_control` | 8.62 (3.54) | 2 of 8 | 2,970 | 190,048 | 2,428 (n = 2) |
| 6F `c64` | 7.75 (2.38) | 3 of 8 | 2,877 | 184,096 | 2,421 (n = 3) |
| 6D `d_sched` | 12.00 (3.07) | 8 of 8 | 1,406 | 89,952 | 1,406 (n = 8) |
| 6F `s64` | 8.50 (3.55) | 8 of 8 | 1,255 | 80,312 | 1,255 (n = 8) |

For the other cells of each experiment (not matched to anything in the other): 6D `d_kl` 5.75 wins (SD 3.65), 1 of 8
met the criterion; 6D `d_both` 12.00 (2.67), 8 of 8; 6F `c128` 10.88 (2.17), 4 of 8 (two stopped by the stall rule);
6F `s128` 10.62 (3.42), 8 of 8.

Reading across, matched cell by matched cell:

- **Controls (`d_control` against `c64`):** difference of means +0.88 wins (-2.08 to +3.83). They agree.
- **Schedule cells (`d_sched` against `s64`):** difference +3.50 wins (+0.25 to +6.75). They differ, at the edge of what
  eight seeds a cell can show.
- **Criterion attainment:** schedule 8 of 8 in both. Controls 2 of 8 and 3 of 8. They agree.
- **Training before the stop:** controls 2,970 against 2,877 updates (they agree); schedule 1,406 against 1,255
  (6F 10.7 percent sooner, a modest difference).
- **Curriculum:** section 3.4.

Intervals for cell-to-cell differences in this section are Welch normal-approximation intervals (estimate plus or minus
1.96 standard errors), a conservative unblocked check. The schedule effects within each experiment use the blocked
intervals (6D: EXP6D_RESULTS.md; 6F: EXP6F_RESULTS.md); all are unadjusted. The 6D simple effect is exploratory in
6D's own record (F-082b).

### 1.3 The two experiments' headline effects

| Quantity | 6D | 6F stage 1 |
| --- | --- | --- |
| Design | 2 x 2 of target-KL (0.0145) and schedule; 64 games; seeds 23-30 | 2 x 2 of schedule and batch (64, 128); no target-KL; seeds 39-46 |
| Schedule main effect on solo wins | +4.81 (+3.19 to +6.43), registered, Holm p < 0.001 | +0.25 (-1.77 to +2.27), secondary, unadjusted |
| Schedule effect, 64 games, no target-KL | +3.38 (+1.08 to +5.67, blocked), exploratory | +0.75 (-2.43 to +3.93, blocked), secondary |
| Schedule main effect on updates to criterion (restricted mean) | 1,455 sooner (1,188 to 1,723) at horizon 3,150 | 1,189 sooner (919 to 1,459) at horizon 2,650 |
| Runs meeting the criterion, schedule against none | 16 of 16 against 3 of 16 | 16 of 16 against 7 of 16 |

The two efficiency estimates overlap but are not on the same horizon (3,150 against 2,650 updates), so they are
consistent, not identical in definition. The competence row to compare is the matched-cell row, not the main effects:
6D's +4.81 averages over the target-KL arm, where the schedule's gain is larger (+6.25, d_both against d_kl) because
d_kl alone was harmed (section 3.2). 6F has no target-KL arm, so its main effect corresponds to 6D's no-KL simple
effect (+3.38), not to +4.81. Of the 6D headline, +1.43 (4.81 minus 3.38) is therefore a part 6F could never
reproduce.

6F's schedule main effect (+0.25, interval upper end +2.27) excludes 6D's +3.38 on its face, but the 6F main effect
averages 64-game and 128-game cells, and 6D has no 128-game cell. At 64 games alone, 6F's interval (-2.43 to +3.93)
contains 6D's +3.38.

### 1.4 Criterion counts, verified

Verified from `summary.json` of every run (`reached_criterion`):

| Group | Met the criterion |
| --- | --- |
| Schedule, 6D (`d_sched` 8, `d_both` 8) | 16 of 16 |
| Schedule, 6F (`s64` 8, `s128` 8) | 16 of 16 |
| All schedule runs | **32 of 32** |
| No schedule, 6D (`d_control` 2, `d_kl` 1) | 3 of 16 |
| No schedule, 6F (`c64` 3, `c128` 4) | 7 of 16 |
| All runs without the schedule | **10 of 32** |
| No schedule, 64 games, no target-KL (`d_control` 2, `c64` 3) | 5 of 16 |
| Schedule, 64 games, no target-KL (`d_sched` 8, `s64` 8) | 16 of 16 |

The 32 against 10 is descriptive. The groups differ in target-KL (8 of the 32 schedule runs and 8 of the 32 plain
runs carry it), in batch size and in version, so the ratio mixes conditions.

## 2. What a pooled analysis would need

This page does not pool. A pooled estimate of the schedule effect across 6D and 6F would need:

1. **An independently reviewed justification, written before the pooling is run.** It would state the target
   quantity (the schedule effect at 64 games and no target-KL? averaged over batch sizes?) and why the two experiments
   estimate the same one. The owner's 2026-12-25 note requires this explicitly.
2. **A heterogeneity assessment between experiments.** The matched competence effects (+3.38 and +0.75) differ by
   2.62 wins with an interval (about -0.2 to +5.5) that reaches zero and 5 wins, which is too wide to call either homogeneous or
   heterogeneous. Two experiments cannot estimate between-experiment variance. A random-effects model with two
   groups has almost no information on it.
3. **A model that respects the differences:** different seeds (23-30 against 39-46; no seed is shared, so there is no
   pairing), different code versions (0.12.2 against 0.12.3, behaviourally identical on one calibration run), and
   different factors (target-KL and batch size appear in only one experiment each). The experiment would enter as a
   block.
4. **The same outcome definitions.** O1 (solo wins of 75) is shared. The time and interaction outcomes are not:
   6D has no environment-step counts (they are recorded from 0.12.3), and the restricted horizons differ (3,150 against
   2,650 updates).
5. **A decision about the first experiment's role.** 6D was designed to confirm a lead from 6C; 6F was designed with
   6D's estimates in hand (its sample size and margins used them). Using both in one estimate double-counts the
   information that shaped the second design.

## 3. Why was the competence effect smaller in 6F? Retrospective associations

Each subsection says what the existing data show and whether they could separate the idea. None of these is a test.

### 3.1 Batch size (interaction)

The two matched pairs both use 64 games, so batch size cannot account for 6D's +3.38 against 6F's +0.75. It can
account for part of the difference between the main effects, because 6F's main effect averages in the 128-game cells,
where the schedule effect is -0.25 (S128 minus C128; interval -3.93 to +3.43). In 6F, larger batches raised the controls by 3.1 wins (`c64` 7.75, `c128` 10.88) and the schedule cells by 2.1
(`s64` 8.50, `s128` 10.62). 6F's registered batch-by-schedule interaction on O1 is -1.0 wins (-5.04 to +3.04),
inconclusive. A schedule gain that depends on batch size is possible, and with 8 runs per cell it is neither shown
nor excluded. It is not what separates 6D from 6F at 64 games.

### 3.2 Target-KL (interaction, H-102)

Neither matched cell uses target-KL, so it cannot explain the matched-cell gap. It does explain part of the headline
gap: 6D's registered main effect (+4.81) averaged a no-KL effect of +3.38 and a with-KL effect of +6.25, and the larger
second value came from `d_kl` being low (5.75, with 3 of 8 runs reaching the beat 23 lesson against 8 of 8 in the
other arms), not from `d_both` being high (`d_both` 12.00 equals `d_sched` 12.00). That is H-102's pattern, and 6F's
design had no target-KL arm to test it. Net: 1.43 wins of the 4.56 wins gap between the two main effects (4.81 against
0.25) is accounted for arithmetically by the target-KL arm; the other 3.1 wins are not. This is bookkeeping, not a causal
statement, and 6F's main effect also averages over the 128-game cells (section 3.1).

### 3.3 Seed variability

Between-seed SD of wins in the matched cells: 3.54 (`d_control`), 2.38 (`c64`), 3.07 (`d_sched`), 3.55 (`s64`); the
root mean square of the four is 3.17. An 8-against-8 difference of means with that spread has a standard error of
about 1.59.

Two readings of the +0.75 in 6F:

- **If the schedule's true effect were exactly 6D's +3.38**, a 6F-sized estimate (+0.75 or lower) would be 1.65
  standard errors below it, a probability of about 0.04 under a normal approximation with the paired standard error (2.62 over 1.46, z = 1.80,
  one-sided tail 0.036; 0.05 if the unpaired spread is used). That treats 6D's truth as the point estimate, which is
  not known.
- **Allowing for both experiments' uncertainty**, with each effect estimated blocked by seed (paired within an
  experiment, unpaired across), the difference of the two effects is 2.62 with standard error 1.46 (0.56 in 6D, 1.35 in
  6F; my own paired computation in compare.py). The normal interval is -0.24 to +5.49 and the t(14) interval -0.51 to
  +5.76. The interval reaches zero at its low end and 5 wins at its high end: the effects are not shown to differ and
  not shown to agree. The unblocked Welch check is wider (difference 2.62, standard error 2.24, -1.77 to +7.02;
  bootstrap over runs -1.50 to +6.62) and is a conservative check, not the primary figure.

A second point about what the spread consists of. A single tournament has 75 games, so a run's win count has binomial
noise of its own: at the observed win rates (about 0.11 to 0.16) the standard deviation is about 2.7 to 3.0 wins,
up to about 3.2 at a win rate of 0.16 (the schedule cells), close to the between-seed SD of 3.17. The binomial figure is
an upper bound for the real noise: the 75 games use fixed seeds shared across runs, so run-to-run noise is below
binomial. Even so, a large part of the seed-to-seed spread in a cell may be tournament sampling noise and not
differences between the trained policies; this is not measured here. Longer tournaments would tighten every
competence comparison in the programme; the 75-game length is the floor on what a 8-run cell can resolve.

A caution on direction. 6D's +3.38 was a simple effect that was noticed after the registered main effect, and
estimates that were selected for attention tend to be larger than a repeat finds. 6C's earlier estimate for the same
schedule (decay 0.005, five seeds) was +3.2 (Holm p 0.41, inconclusive), so the three experiments' direction is
consistently positive, with sizes of +3.2, +3.38 and +0.75. That is a description, not a pooled estimate, and 6C's
controls were shared with 6A and 6B.

### 3.4 Curriculum progression

Lessons reached (of 10) and forced promotions (cell means over 8 runs):

| Cell | Lessons reached | Forced promotions |
| --- | --- | --- |
| `d_control` | 9.6 | 1.2 |
| `c64` | 9.8 | 0.9 |
| `d_sched` | 10.0 | 0.1 |
| `s64` | 10.0 | 0.0 |
| `d_kl` | 7.4 | 1.5 |
| `d_both` | 10.0 | 0.8 |
| `c128` | 10.0 | 0.4 |
| `s128` | 10.0 | 0.2 |

The matched cells progress alike, in both experiments, so curriculum progress does not separate 6D from 6F. The
d_kl row is the exception (7.4 lessons) and is already the subject of H-102 and H-103.

One association within the controls, with a confound. In the 16 non-schedule 64-game runs, the champion came from the
final lesson ("generalise", stage 9) in 11 runs and from beat 23 (stage 8) in 5. Mean solo wins were 6.82 (range 4 to
10) for the 11 and 11.20 (range 8 to 15) for the 5. But the 5 beat-23 runs are exactly the runs that never entered
the final lesson, so they could not meet the criterion (it is only judged on the final lesson). The stage split and the
criterion are the same split, and the comparison of criterion against no criterion across all 16 (7.00 against 8.73)
is an artefact of it. Within the 11 runs that did reach the final lesson, the 5 that met the criterion averaged 7.00
wins and the 6 that did not averaged 6.67: no separation. I have no tested explanation for why runs stuck at beat 23
had more wins; it could be chance (n = 5), or it could be that facing the final lesson changes what the champion
learns. It is proposed as a weak hypothesis (H-105 below), not claimed.

### 3.5 Checkpoint selection and stopping rules

How the champion is chosen (code: `hunger_games/training/reinforce.py`, around line 993, and `champion_key` in
`hunger_games/training/common.py`): after every iteration the trainer plays 6 greedy validation games (seeds
rotating) and keeps the policy with the highest key (curriculum stage reached, then validation win rate, then
validation return), replacing it only on a strictly higher key. The champion is therefore the best-scoring single
iteration of the whole run, not the policy at the moment of stopping. At the end of training, that champion plays the
75-game solo tournament. The script reconstructs the key from `learning.json`.

How training stops (code: `_train_steps` and `train_all` in `hunger_games/research/comparison.py`): every
iteration, once the policy is on the final lesson, a window of 5 iterations at the final stage must pass the
criterion's significance count (7 wins of 30 validation games) and a fresh confirmation batch of 60 games must
pass (10 wins needed); then **training stops and returns**. A run that has not met it after 150 iterations is extended
by up to 3,000 more. A stall rule (two lesson-patience windows, 2,000 updates, on the final lesson without the criterion)
ends a run early; only two of the 64 runs stopped that way, both 6F `c128` runs.

The consequence for the competence comparison:

| Cell | Updates trained (mean) | Champion iteration (mean) | Updates after the champion |
| --- | --- | --- | --- |
| `d_control` | 2,970 | 2,803 | 166 |
| `c64` | 2,877 | 2,527 | 348 |
| `d_sched` | 1,406 | 1,318 | 87 |
| `s64` | 1,255 | 1,147 | 107 |

Schedule runs stop at about 44 to 47 percent of the updates (and games) that censored controls receive, and their
champions are chosen from a window half as long. The competence comparison is therefore not "equal training with and
without the schedule". It is "the policy the schedule had at the moment it met the criterion" against "the best of
about 3,000 updates at a constant rate".

What this does and does not say. It does mean the existing O1 data cannot answer whether the schedule improves
competence at equal training. If extra training helps a constant-rate learner, stopping the schedule runs early
understates their competence at matched training (conservative for the schedule). If extra training lets a constant-rate
learner drift or forget, the stop favours the schedule. The data have a weak hint of the first (Spearman correlation of wins
with updates trained: +0.30 in the 16 controls and +0.37 in the 16 schedule runs, n = 16 each, too few to read) and
the champion-stage pattern in 3.4 is confounded and gives no hint. I do not take either as evidence, because the tournament was
played only on each run's final champion; no earlier checkpoint was evaluated. A matched-training comparison needs a
design that plays tournaments at fixed training amounts (section 5).

The stop at the criterion is a known confound: EXP6F_DESIGN.md lines 98-100 state that runs are judged after
different amounts of training, "the same protocol as 6D". EXP6D_RESULTS.md and F-082 carry no such caveat; a sentence
on F-082b is proposed in section 5. Proposed H-104 would quantify it, not discover it.

Selection noise. The champion is picked on only 6 validation games per iteration, a win rate that moves in steps of
1/6. A run that trains longer draws more such validations, so its best key is more likely to reflect a lucky draw
(the winner's curse), and the champion's validation wins overstate its true strength. The champion's mean validation
wins (of 6, each on the lesson the champion was at) were 4.12 (`d_control`), 4.00 (`c64`), 3.25 (`d_sched`) and 3.50
(`s64`); the controls' higher values come partly from earlier stages having easier opponents and partly from more draws,
and the two cannot be separated here. The tournament's 75 fresh games are not subject to this selection, which is why it
is the outcome, but it does mean the champion for a long run is chosen among many noisy candidates and the champion
for a short run among fewer.

### 3.6 Learning-rate exposure

The rate used at each update is recorded from 0.12.3; for 6D it is rebuilt from the schedule formula and the
promotion updates (the formula matched all 858 recorded rates of `d_sched_s28`, per the 0.12.3 changelog).

| Cell | Mean rate over training | Sum of rate over all updates (cell mean) | Rate at the champion |
| --- | --- | --- | --- |
| `d_control` | 1.00e-3 | 2.969 | 1.00e-3 |
| `c64` | 1.00e-3 | 2.876 | 1.00e-3 |
| `d_sched` | 5.55e-4 | 0.763 | 7.07e-4 |
| `s64` | 6.02e-4 | 0.741 | 8.26e-4 |

The schedule cells received about 26 percent of the controls' total learning-rate exposure, and the two schedule
cells received almost the same (0.763 and 0.741). Exposure does not separate 6D from 6F. 6F's champions were taken at a
slightly higher rate (8.3e-4 against 7.1e-4). That cannot be tied to a competence difference with these data.

### 3.7 Experience consumed

| Cell | Training games to the criterion, runs that met it (mean) | Training games at the end of training (mean) | Environment interactions (ticks) at the end |
| --- | --- | --- | --- |
| `d_control` | 155,392 (n = 2) | 190,048 | not recorded |
| `c64` | 154,923 (n = 3) | 184,096 | 5.64e7 |
| `d_sched` | 89,952 (n = 8) | 89,952 | not recorded |
| `s64` | 80,312 (n = 8) | 80,312 | 2.46e7 |

Interactions are recorded only from 0.12.3, so 6D has none. In 6F the ticks per training game were 309.8 (`c64`) and
305.9 (`s64`), so the two cells' experience differs by games, not by game length. At 64 games per update, games and
interactions are proportional, and 6D's games line up with 6F's. For the controls that met the
criterion the training games to the criterion (about 155,000) are similar in both experiments. Experience before the
criterion therefore agrees between 6D and 6F, and the schedule runs needed about 58 percent (6D) and 52 percent (6F)
of the controls' games to the criterion, on those controls that met it (a biased comparison, since the controls that
met it are the faster ones).

### 3.8 Summary of the candidate explanations

| Idea | Can it explain the 64-game matched-cell gap? | What the data say |
| --- | --- | --- |
| Batch-size interaction | No, both are 64 | Might explain the main-effect gap; not separable at n = 8 |
| Target-KL interaction | No, neither has it | Accounts arithmetically for 1.43 of the 4.56 gap between the two main effects |
| Seed variability | Possibly | The difference of effects is 2.62 (about -0.2 to +5.5): not shown to differ, not shown to agree; tournament noise is a large part of the cell SD |
| Curriculum progression | No | Matched cells progress alike |
| Checkpoint selection | Partly, in how O1 is read | Champion is the best single iteration on 6 validation games; longer runs give more draws (winner's curse, 3.5) |
| Stopping rule | Possibly | Schedule runs stop at the criterion; controls run to the cap; direction of bias unknown |
| Learning-rate exposure | No | Schedule cells almost equal (0.763 against 0.741) |
| Experience before the criterion | No | Schedule cells almost equal (89,952 against 80,312 games) |
| Version | Unlikely | One calibration run reproduced exactly |

## 4. How to characterise the schedule

Consistent with the owner's wording: **the lesson schedule is primarily an efficiency improvement, with a competence
effect that may depend on the configuration.**

- Efficiency: the schedule reached the criterion in 32 of 32 runs against 10 of 32 and used about half the training
  of the controls, in two experiments with different seeds, batch sizes and code versions, and the iterations-saved
  estimates overlap (1,455 and 1,189). This is the replicated part. It is a stopping-time comparison: the schedule
  hits the bar sooner, and the bar is a validation-based criterion.
- Competence: the direction was positive in 6C, 6D and 6F at 64 games, but the size ranges from +0.75 to +3.38 for the
  plain-control comparison, and no experiment has shown a gain larger than the 5-win margin. Whether the gain is
  real, small, or configuration-dependent (batch size, target-KL, stopping rule) is not settled. The
  stop at the criterion also confounds the comparison (3.5).

Evidence that would change this:

- **Toward "also a competence improvement":** an experiment that evaluates tournament champions at the same training
  amount (updates or games) in both arms, with a tournament long enough to give a small standard error, and a positive
  difference whose interval excludes the margin; or a further fresh-seed replication at 64 games that returns an
  effect near +3.
- **Toward "efficiency only":** the same matched-training comparison returning a difference near zero with a narrow
  interval, or a further fresh-seed replication at 64 games near +0.75.
- **Toward "configuration-dependent":** a registered test of the schedule at several batch sizes (and target-KL
  levels, with the simple effect of target-KL at a constant rate as the registered outcome, per H-102) where the
  effect differs by configuration beyond the interval.
- **Toward "the criterion is not a competence proxy":** a consistent gap between validation-based criterion attainment
  and tournament wins across more runs than the 16 here.

## 5. Proposed registry changes

All of these are proposals for the owner or the lead. None has been applied, and no registry file was edited.

1. **H-100 note (proposal).** Add: "6F stage 1 (seeds 39-46, 0.12.3): 16 of 16 schedule runs met the criterion against
   7 of 16 without; solo-win main effect +0.25 (-1.77 to +2.27, secondary); at 64 games S64-C64 +0.75 (-2.43 to +3.93, blocked).
   Across 6D and 6F, 32 of 32 schedule runs against 10 of 32 without (descriptive, not pooled). The efficiency lead
   is replicated at a second set of seeds; the competence effect at 64 games is +3.38 (6D) and +0.75 (6F), a
   difference of 2.62 (about -0.2 to +5.5, paired within each experiment). See analyses/EXP6D_6F_COMPARISON.md." The status field is the owner's to
   decide; this page does not recommend a change of status beyond noting that the efficiency half now has two
   experiments.
2. **F-082 note (proposal).** F-082b's grade is unchanged. Add a sentence that 6F's S64-C64 simple effect (+0.75)
   does not reproduce 6D's +3.38 at that size (the difference, 2.62, has an interval about -0.2 to +5.5: not shown to
   differ, not shown to agree); that 6D's headline +4.81 includes about 1.43 wins that arithmetically come from the
   target-KL arm and that 6F could not reproduce; and a caveat F-082b does not yet carry: schedule runs stop at the
   criterion and controls at the cap, so the competence comparison is not at equal training (section 3.5; the 6F
   design states this, EXP6D_RESULTS.md and F-082 do not). Add the pointer to this page.
3. **New hypothesis H-104 (proposed).** This quantifies a confound the 6F design already states (EXP6F_DESIGN.md lines
   98-100: runs are judged after different amounts of training, "the same protocol as 6D"). Statement: "Stopping a run at
   the win criterion gives schedule runs about half the training of censored constant-rate runs; the tournament
   competence comparison between them depends on whether additional training raises or lowers a policy's tournament wins,
   and the direction is unknown." Evidence: section 3.5. Test: evaluate the tournament at fixed training amounts (for
   example champions at 1,000, 1,500 and 2,000 updates) for both arms from checkpoints saved during the run, with no early
   stop. Needs a trainer option to save checkpoints; the current runs keep only the final champion.
4. **New hypothesis H-105 (proposed, weak).** Statement: "Among constant-rate runs, those stuck at beat 23 had more
   solo wins than those promoted to the final lesson; this is confounded with never facing the final lesson." Evidence:
   section 3.4 (16 runs; 11.20 against 6.82 by champion stage). Among the 11 that reached the final lesson, meeting the
   criterion did not separate wins (7.00 for 5 runs against 6.67 for 6). A pattern in a small retrospective sample that
   could be chance. A test would use runs already on disk from more experiments (6A to 6C controls) first, at no
   compute cost.
5. **New hypothesis H-106 (proposed).** Statement: "Run-to-run noise in tournament solo wins of 75 is a large part of the
   between-seed spread in a cell: the binomial standard deviation is up to about 3.2 wins at these win rates, and since
   the 75 games use fixed seeds shared across runs, the real noise is somewhat below that." Test: replay a few champions
   in 300 or more games and compare the between-run SD of wins with the binomial expectation. This bears on the
   precision of every O1 comparison.
6. **A note for the stage 2 and later designs (proposal).** Report the schedule's competence effect at matched training
   (checkpoint tournaments) in addition to at the stop, so the stopping rule's effect on O1 is separated from the
   schedule's.

## 6. What was not done

- No pooled model, no test with a registered error rate, and no adjustment for multiplicity in this page.
- No claim about causes: all of section 3 is association in existing runs.
- The comparison of seeds assumes 8 independent runs per cell and normal-approximation intervals, which are coarse at
  this size. The bootstrap interval is the check, and its ends are within about 0.4 wins of the normal interval's.
- Environment interactions for 6D do not exist (the counts begin in 0.12.3).
- Early checkpoints were not evaluated in any run, so equal-training competence cannot be computed from this data.
- The statements about the tournament's map seeding and the independence of its 75 games come from reading
  `hunger_games/research/comparison.py` and were not tested.
- An independent statistical review (2026-12-25) returned PASS WITH FIXES: blocked intervals, the champion-stage
  artefact, the known stopping-rule confound, tournament noise and causal wording; all seven fixes are applied. The
  final fact cross-check covers this page with the rest of the 2026-12-25 package.
