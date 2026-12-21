# Experiment 6E: the amended design and analysis plan (128 against 64 games per update, on the lesson schedule)

Status: **draft for review, not frozen, not launched.** Written 2026-12-21 after the owner's decision of the same
date; revised the same day after an independent design review (eight fixes, applied below). Freezing means recording
this page's sha256, the manifest's and the analysis script's in RESEARCH_DECISIONS.md before any 6E cell starts. The
owner's second instruction of 2026-12-21 holds the launch until the design, cost and decision rules are approved, and
asked for a batch-by-schedule factorial (designs/EXP6F_FACTORIAL_PROPOSAL.md); if the owner chooses that design's
option R or F, 6E's b128 cell becomes one of its cells and this page is superseded rather than run on its own.

## 0. The amendment, and what it does not change

**What the original plan said.** designs/EXP6_DE_PLAN.md 3.4: 6E's base is 6D's arm confirmed by rule 1 (a
main-effect win difference of at least 5, Holm p below 0.05, criterion time not worse), else the plain control.

**What 6D found** (analyses/EXP6D_RESULTS.md, F-082, both unchanged by this page). The schedule main effect on solo
wins was +4.81 of 75 (95 percent interval +3.19 to +6.43, Holm p < 0.001), category 4b: improvement shown, size
against the 5-win margin inconclusive. Its effect on the criterion time was 1,455 iterations sooner (+1,188 to
+1,723), category 1, practically meaningful (at the lower bound). Both figures are main effects averaged over
target-KL on and off. For the configuration 6E uses (the schedule against the plain control, KL off) the exploratory
simple effect on wins is +3.38 (+1.08 to +5.67, paired p < 0.001) and the restricted mean criterion time is about
1,560 iterations sooner (1,406 against 2,970). No arm is confirmed by rule 3.4, so the original rule selects the plain control.

**The amendment (the owner's decision, 2026-12-21).** 6E runs on the lesson-schedule configuration without
target-KL (6D's `d_sched`), not on the plain control. This is a prospective amendment to 6E's design taken after
6D's data, recorded as such in RESEARCH_DECISIONS.md. The owner's reasons: the schedule showed a statistically
significant improvement in competence and a practically meaningful improvement in training efficiency, which makes
it a promising configuration for further optimisation, although the size of its competence gain is inconclusive
under the registered threshold.

**What stays as it was.**

- Rule 3.4 is preserved as written; it is not edited, and its outcome for 6D ("no arm confirmed; base: plain
  control") stays on record.
- 6D's verdicts are preserved: the schedule's competence effect remains category 4b, inconclusive on size; it is
  **not** reclassified as confirmed against the 5-win margin, here or anywhere 6E is reported.
- 6E answers a question about batch size **on the schedule configuration**. It does not test the schedule again,
  and no 6E result is evidence for or against the schedule's 6D effect.

**What the amendment costs in interpretation.** 6E's answer applies to the schedule configuration only. Batch size
and the learning rate can interact (a larger batch tolerates or needs a different rate, and this schedule's decay is
counted in iterations, section 1.2), so 6E says nothing about batch size for the plain learner. A future experiment
crossing batch size with both learning-rate configurations is registered as a question (RQ-078), not run.

## 1. Design

### 1.1 Arms, seeds, version

| Arm | Configuration | Cells | Source |
| --- | --- | --- | --- |
| **b64** = `d_sched` | cold PPO, 64 games per update, `lr_schedule lesson`, `lr_lesson_decay 0.005`, no target-KL | 8 | 6D's eight complete cells at seeds 23 to 30, reused unchanged (the orchestrator finds them complete by name) |
| **b128** = `e_b128` | the same, with `episodes_per_epoch 128` | 8 | new, seeds 23 to 30 |

Everything else is 6D's base, field for field: combat lessons, 150 + 3,000 iterations, 75 tournament games, six
workers, lesson patience 1,000, entropy bonus 0.001, retention games 5, discount 0.995, `--until-win 0.5 --window 5`.
Code: 0.12.2, the same as 6D (the last code commit is unchanged; checked at launch with `git diff --stat 5b1bcf0
HEAD -- hunger_games 'experiments/*.py' tests pyproject.toml`, which must be empty; the pathspec leaves out
`experiments/manifests/`, because the 6E manifest itself is committed after 5b1bcf0; the commit string recorded in
the b128 run folders will differ textually from the b64 folders' and that is expected). The unit is the run; the pairs are the
seeds, so every comparison is b128 minus b64 at the same seed.

### 1.2 What "a larger batch" changes here, stated and not varied

- **Samples per update.** 128 training games an iteration against 64.
- **Gradient steps per update.** The minibatch stays 256, so 128 games give about twice the minibatches, and so
  about twice the gradient steps, per pass (EXP6_DE_PLAN.md 3.1).
- **The schedule's clock.** The lesson schedule decays as exp(-0.005 x iterations in the lesson). Counted in
  iterations, b128's rate falls at the same pace per update and at **half the pace per training game**. A b128 run
  that needs the same number of games as b64 to pass a lesson does so with a higher rate. This is part of what 6E
  compares and is reported (section 2.4, the learning rate per game), not corrected.
- **Evaluation games do not scale.** The six validation games per iteration and the 60-game confirmation batches are
  the same in both arms, so per training game b128 spends less on evaluation.
- **Promotion judging on the early lessons.** The survive and hunt lessons are judged on the training batch's means,
  which at 128 games are less noisy; a b128 run may promote or fail to promote on those lessons for that reason alone.
- **Patience and the stall rule count iterations.** The 1,000-iteration lesson patience and the two-window stall rule
  give b128 twice the training games before a forced promotion. Reported with the forced promotions (2.4).
- **The b64 arm was selected after its data were seen (winner's curse).** `d_sched` was chosen as 6E's base because
  of its 6D results, so any favourable luck in those eight runs sits in the b64 arm and biases the comparison against
  b128; the b128 arm was not selected. Stated, not corrected; the factorial proposal's fresh-seed option removes it.
- **Machine state between the arms (O4).** The b64 cells ran on 2026-12-12 to 14; the b128 cells would run weeks later.
  Wall clock carries whatever else the machine is doing. Each b128 cell's one-minute load average is logged at start
  and finish (from `uptime`, by the lead, into the stage log), the machine is otherwise idle, and one calibration cell
  is proposed: `d_sched_s28`'s exact command rerun beside the b128 cells (about 0.45 h estimated from 6D's 0.84 h
  average and s28's shorter run) as `e_cal_s28`, whose hours against the stored s28 measure drift. It is added to the
  manifest only on the owner's approval; it does not enter the registered test.

## 2. Outcomes and the registered analysis

### 2.1 The four registered outcomes (the owner's list)

Each is computed per run, then compared as b128 minus b64 within each of the eight seeds.

| # | Outcome | Per-run value | Scale of the comparison | Margin M | Sign |
| --- | --- | --- | --- | --- | --- |
| O1 | **Final competence** | solo wins of 75 of the final champion against 23 voting brains (`tournament_win_rate` x 75) | difference in wins | 5 wins | positive favours b128 |
| O2 | **Iterations to criterion** | `iterations_to_criterion`; a run that never meets it is censored at its last iteration | difference in iterations | 250 iterations | fewer favours b128 |
| O3 | **Training interactions to criterion** | the sum over iterations 1 to T of (games per update x `mean_length`), where T is O2 and `mean_length` is the learner's mean survival in ticks over that iteration's training games (one learner per game, one decision per tick) | log ratio b128 / b64 | log 1.25 = 0.223 | fewer favours b128 |
| O4 | **Machine-hours to criterion** | `seconds_to_criterion` / 3,600: the trainer's wall clock from start to the criterion on the whole machine (six workers), which includes validation and confirmation games | log ratio b128 / b64 | log 1.25 = 0.223 | fewer favours b128 |

Why these scales. Fewer iterations do not imply fewer samples or less compute when the batch differs (the owner's
point), so O2 is reported beside O3 and O4, never in place of them. O3 and O4 are compared as ratios because a
doubled batch is expected to move them by factors, not by fixed amounts; the margin of 25 percent either way
(ratio 0.80 to 1.25) is the practical threshold for "cheaper" or "dearer". O3 counts the learner's decisions in
training games only. Evaluation interactions (validation and confirmation games) are reported separately as a
secondary (2.4), because they do not scale with the batch. Games to criterion (games per update x T) is reported
beside O3 as the coarser count the plan used before `mean_length` was adopted.

### 2.2 The test

- For each outcome, the eight per-seed differences (O1, O2) or log ratios (O3, O4); a one-sample t on them (7 df);
  the two-sided 95 percent interval; the p value; **Holm over the four outcomes**. All four are confirmatory
  questions about batch size on the schedule configuration.
- Decision categories: designs/EXP6D_STATS_REVIEW.md section 7, applied to each outcome with its margin M and with
  the sign so that a positive estimate favours b128 (for O2 to O4 the estimate is b64 minus b128, or minus the log
  ratio). The categories, their precedence and their names are unchanged.
- Robustness, beside the verdict and never replacing it: the Wilcoxon signed-rank test on the same eight values
  (approximate when there are ties or zero differences, which O1's whole-number wins can produce), and an exact
  sign-flip permutation test (2^8 = 256 relabellings, all enumerated).
- The interval that sets the category is the unadjusted 95 percent paired-t interval; Holm adjusts the p values only.

### 2.3 Censoring

A run that hits the 3,150-iteration cap without meeting the criterion is censored on O2 to O4 at its value at the
cap. In 6D every `d_sched` run met the criterion (at 858 to 1,828 iterations), so censoring is expected to be rare.
The rule, fixed now:

- **No censored run in either arm**: the paired analysis of 2.2 is the registered test, as written.
- **Any censored run**: for O2 to O4 the registered test becomes the paired analysis on restricted values, each run's
  value capped at a common horizon tau, where tau is the smallest at-cap value among the censored runs, and every run
  enters as min(value, tau). For O2, tau is in iterations (the cap, 3,150). For O3 and O4, tau is the smallest
  interaction count (or hour count) any censored run had accumulated at the 3,150-iteration cap, so every run is
  compared at the same horizon in that outcome's own units. This is conservative toward no difference.
- A run stopped by the per-cell watchdog or `max_hours_per_cell` is a failure, not a censoring: it is rerun from the
  start at the same seed, and the rerun's values are used; both attempts are logged. Beside it: Kaplan-Meier curves per arm and the
  log-rank test, labelled as checks. O1 is never censored (every run has a final champion).
- A censored run is entered and flagged, never dropped.

### 2.4 Secondary and descriptive (no verdicts)

The frozen analysis script computes the evaluation games, the seconds per training game and the games to the
criterion. The other items below are computed after the data by a separate script and are labelled post hoc
descriptive in the write-up.

- **Equal games**: each b128 run's ladder position and confirmation state at the iteration where its training games
  equal its b64 pair's games to the criterion.
- **Equal wall clock**: the same at matched `cumulative_seconds`.
- **Ladder climb**: the first iteration on beat 23, censored at the cap, in iterations, games, interactions and hours.
- **Evaluation interactions**: validation and confirmation games to the criterion per run (from `promotions.csv`
  attempts and the six validation games a learning row; the confirmation count is lesson confirmations only, not
  the final win-criterion batches), and their share of all games played.
- **Seconds per iteration and per training game** by lesson; the ratio b128 / b64.
- **Population rate** against the 0.25 line (one-sample references, not tests).
- **The learning rate per game**: the rate as a function of training games in each lesson, showing the halved
  per-game decay of 1.2.
- **Forced promotions** per arm and lesson.

### 2.5 Planning figures

From 6D's eight `d_sched` runs: solo wins sd 3.07; on a log scale, iterations 0.236, interactions 0.228, hours 0.325.
The paired sd depends on the within-seed correlation, which is unknown. Two bounds, rho 0 (no correlation) and 0.5:

| Outcome | 95 percent half-width, rho 0 / 0.5 | Detectable at power 0.80, alpha 0.05 | At the Holm first step (0.0125) |
| --- | --- | --- | --- |
| O1 wins | 3.6 / 2.6 | 5.0 / 3.5 wins | 6.6 / 4.7 wins |
| O2 iterations, as log ratio | 0.28 / 0.20 | 0.39 / 0.27 | 0.51 / 0.36 |
| O3 interactions, log ratio | 0.27 / 0.19 | 0.37 / 0.26 | 0.49 / 0.35 |
| O4 hours, log ratio | 0.38 / 0.27 | 0.53 / 0.38 | 0.70 / 0.50 |

On O2's registered raw scale (iterations; 6D `d_sched` sd 307.8): half-width 364 at rho 0 and 257 at rho 0.5;
detectable at power 0.80, alpha 0.05, 503 and 356 iterations; at the Holm first step 667 and 471. A 250-iteration
margin is therefore below what eight pairs can detect unless the correlation is high.

O2 is tested in iterations (margin 250); its log-scale row is for orientation (a 250-iteration change at 1,400 is a
log ratio of about 0.2). What eight pairs can and cannot settle, stated before the data:

- If b128 halves the iterations (a log ratio of -0.69), O2 will detect it at either correlation.
- Equivalence on O3 or O4 (the whole interval inside 0.80 to 1.25) needs a half-width under 0.22, reachable only if
  the within-seed correlation is near 0.5 or higher; "equal interactions" will most likely be category 4a
  (inconclusive), not category 5.
- O1 can detect a 5-win difference only if the correlation is moderate; a smaller one will be inconclusive.

## 3. Operations

- **Manifest**: `experiments/manifests/exp6e_batch128.yaml`, groups `d_sched` (identical name and fields to 6D's, so
  its eight cells are complete and nothing reruns) and `e_b128`. `estimated_hours` 7.3 for `e_b128` (plan A's
  full-field figure), `max_hours` 59, `max_hours_per_cell` 21, `progress_timeout` 900, one cell at a time.
- **Expected cost.** A 128-game iteration costs 1.83 to 2 times a 64-game one on the same lesson (EXP6_DE_PLAN.md 3.2).
  If b128 needs as many iterations as b64 (1,406 on average), about 1.5 to 1.7 h a cell, 12 to 14 h; if it needs half
  as many, about 0.8 h a cell; a run that reaches the cap costs about 4.7 h on the control's lesson path and up to 9.3 h if it sits on beat 23 (EXP6_DE_PLAN.md 3.2), under the 21 h per-cell watchdog. Against 204.6 h remaining of the
  296 h.
- **Launch conditions**: the hashes of this page, the manifest and the analysis script recorded; a dry run shows
  eight `d_sched` cells complete and eight `e_b128` cells pending; the machine idle, the lid open, on power.
- **Analysis**: `docs/research/program/analyses/scripts/exp6e/analysis.py`, frozen before launch, run once after the
  eighth b128 cell; it refuses to run on fewer than sixteen complete cells.

## 4. Hypotheses touched

- RQ-048 (what the batch size buys), RQ-057 (the schedule is now the base) and RQ-006, the three the original plan named, now on the schedule configuration.
- EXP6_DESIGN.md 2.5's three hypotheses, read with the amendment's scope: H1 (equal updates: 128 games reach the
  criterion in fewer iterations and win more solo games) on O2 and O1; H2 (equal samples: the 128 arm is not ahead,
  because the critical batch size is already passed at 64) on O3 and the equal-games secondary; H3 (equal wall clock:
  the 128 arm is behind) on O4 and the equal-clock secondary. The design states them in tension on purpose; 6E's
  outcome says which budget the batch pays for.
- No 6E outcome bears on H-102 or H-103 (the 6D interaction and its proposed mechanism, registered 2026-12-21 for
  further investigation).
