# Experiment 6G: what makes 128 games per update cost more than 64 (mechanism design)

Status: **PROPOSAL for independent statistical review and for the owner's approval, 2026-12-26.** Nothing here is frozen,
no run has started, no code has been written. Implementation status of every item below is "missing" unless it says
otherwise. Evidence status of every mechanism named below is "untested". The owner's mandate (RESEARCH_DECISIONS.md,
2026-12-26, item 1) asks for the next mechanisms, each isolated and never one combined treatment: optimizer-update
frequency; minibatch size and optimizer epochs; evaluation and confirmation cadence; curriculum patience in iterations
against samples; gradient variance and update geometry; and their interactions. This page answers that.

## 0. The design in brief

- **The question.** In 6F, 128 games per update (S128) needed 1.64 times the learner interactions of 64 games (S64) to
  reach the win criterion (stage 1, 8 seeds; unadjusted interval 1.24 to 2.17), and matching the learning-rate decay per
  training game (S128g) did not close it (1.71 against S64, 1.38 to 2.12). The number of updates to the criterion was
  about the same in all three arms (mean 1,255, 1,160, 1,219). So the extra cost is almost exactly the doubled games per
  update. The design asks why a 64-game update makes as much progress as a 128-game one.
- **One new arm decomposes the whole gap.** A new arm U2g takes two updates of 64 games and judges the learner once per
  128 games. It is S64 in update frequency and S128g in everything the curriculum counts. Against S128g it isolates
  update frequency. Against S64 it isolates the curriculum and evaluation clock. Both contrasts reuse arms that
  already exist at the same eight seeds. This needs one small code option, default off.
- **Three arms test sub-mechanisms inside the 128-game setting** with single-factor changes from S128: fewer optimizer
  epochs per batch (E2), more optimizer epochs per batch (E8), and a faster evaluation cadence (EV, which needs a second
  small code option). One run of patience 500 (P) at the one seed whose control had forced promotions. A conditional
  target-KL arm (KL) is conditional on the diagnostics (merged in main, commit d691004).
- **Controls.** Stage 1 and stage 2 controls at seeds 39 to 46 are reused for O1 to O3 because determinism held 4 of 4.
  Twelve instrumented reference reruns (S64, S128, S128g at four seeds) serve as the behaviour-neutrality gate, as the
  O4 reference under the new thermal regime, and as the diagnostic baselines.
- **Size.** Screening (stages 1 and 2) is 45 runs: 63.6 h expected and 95.2 h conservative in training hours plus cooldown; about 68.1 h and 99.7 h wall clock with about 0.1 h setup
  and tournament overhead per run (section 8). Confirmation on fresh seeds 55 to 66 (stage 3) is specified in outline, 36 to 60 runs, and is frozen
  separately after screening.
- **What screening can and cannot do.** At 8 seeds and the spread seen in 6F, a contrast has 80 percent power only for
  an effect of about 0.45 on the log scale (a ratio of 1.57) at an unadjusted 5 percent level. That is about the whole
  gap (0.50). Screening can therefore identify a dominant mechanism. A null result for a partial mechanism is
  inconclusive, not evidence of no effect (section 7).

## 1. What the 6F data say that shapes this design

Sources: `analyses/EXP6F_RESULTS.md`, `analyses/EXP6F_STAGE2_RESULTS.md`, `designs/EXP6F_STAGE2_DESIGN.md`,
`designs/LR_DECAY_PER_GAME.md`, and run-level files under `results/` (git-ignored: `exp6f_analysis/an_corrected/runs.csv`,
`exp6f_stage2_analysis/runs.csv`, and each run's `promotions/promotions.csv`). The arithmetic below was done for this
page from those files; it is exploratory and carries no verdict.

**1.1 The gap is the batch size, not a slower learner per update.** Restricted geometric means at tau_3 = 4.75e7,
8 seeds an arm: S64 2.04e7 interactions, S128 3.35e7, S128g 3.50e7. Iterations (updates) to the criterion, mean over 8
seeds: 1,255 (S64), 1,160 (S128), 1,219 (S128g). Games per update differ by a factor of 2; updates differ by 0.92 to
0.97. Interactions follow games.

**1.2 Where the extra games go.** From `promotions.csv`, lessons left on merit (72, 70 and 69 lessons in S64, S128 and
S128g; the forced lessons and the final lesson are excluded). A lesson is split at its first candidate window, the
first time a window passed the significance test (the confirmation batch then ran and, usually, failed).

| Per merit lesson, mean | S64 | S128 | S128g |
| --- | --- | --- | --- |
| Iterations before the first candidate window | 50.2 | 40.5 | 34.4 |
| Training games before it | 3,213 | 5,183 | 4,402 |
| Iterations from it to promotion (the gate) | 71.9 | 43.0 | 51.5 |
| Training games in the gate | 4,604 | 5,504 | 6,592 |
| Confirmation attempts | 6.6 | 4.7 | 5.1 |

S128 against S64: +1,970 games before the first window (69 percent of the extra 2,870) and +900 in the gate (31
percent). Iterations before the first window fall only to 0.81 times S64's under twice the data. The gate takes 0.60
times the iterations but 1.2 times the games. Caveats: a first window can pass by luck, so "before the first candidate"
is a lower bound on learning time; merit lessons only; unadjusted; a derived split, not a registered outcome. It is the
reason the design puts update frequency first and the cadence of evaluation second, and it is a prior, not a result.

**1.3 Two lessons carry most of the extra games.** Mean training games per lesson, thousands (8 seeds): hunt 1 passive
19.9 (S64) against 46.2 (S128) and 69.5 (S128g); beat 1 13.2 against 30.9 and 30.6; generalise 10.0 against 23.0 and
13.2. Of S128's extra 68.2k games over S64's 80.3k, hunt 1 passive is 26.3k and beat 1 is 17.7k. S128's seed 44 alone
spent two forced promotions of 1,000 iterations each (128k games each), about 32k of the 68k average excess in
arithmetic means. The registered restricted geometric mean caps that run, and the paired S128/S64 ratio over the seven
seeds without a forced promotion is 1.59 (SD of the seven log differences 0.35) against 1.64 over all eight. So forced
promotions inflate the tail of S128's cost but do not explain the registered gap.

**1.4 Seed-level spread, for the power section.** Natural-log restricted values, 8 seeds each (computed from runs.csv):

| Outcome | SD of one arm (S64, S128, S128g) | SD of paired differences: S128-S64, S128g-S128, S128g-S64 | Correlation of arms across seeds |
| --- | --- | --- | --- |
| O3 log interactions | 0.251, 0.249, 0.328 | 0.334, 0.446, 0.256 | 0.11, -0.18, 0.64 |
| O4 log hours | 0.289, 0.365, 0.291 | 0.410, 0.513, 0.280 | 0.23, -0.22, 0.53 |
| O1 solo wins of 75 | 3.55, 3.42, 2.70 | 3.31, 4.27, 5.85 | 0.55, 0.04, -0.75 |
| O2 iterations | 255, 520, 480 | 529, 839, 382 | 0.21, -0.40, 0.61 |

Pairing by seed helps little (correlations are small and of both signs, except S128g with S64 at 0.64 on O3). A new arm
against an old arm at the same seeds should be planned as nearly unpaired.

## 2. The trainer's knobs, read from the code

Files read: `hunger_games/training/reinforce.py` (RLConfig, `step_epoch`, `_record_iteration`),
`hunger_games/training/ppo.py` (PPOConfig, `_update`), `hunger_games/training/common.py` (CurriculumConfig, `Curriculum`,
`run_confirmation`), `hunger_games/research/comparison.py` and `experiments/run_comparison.py` (the flags), and
`experiments/manifests/exp6f_stage2.yaml`.

- **One iteration** (`step_epoch`) is: set the learning rate from the schedule; draw `episodes_per_epoch` training seeds;
  collect those games; run one PPO update (`update_epochs` passes, minibatches of `minibatch_size` rows, the rows
  reshuffled each pass); play `validation_games` greedy games; record; let the curriculum look at the iteration. The
  update, the validation, the curriculum look and the learning-rate clock are all tied to this one unit.
- **Rows per update** are about 259 learner decisions per game, so 33,000 rows at 128 games and 16,600 at 64. Gradient
  steps per update are `update_epochs x ceil(rows / minibatch_size)`: about 519 at 128 games and 260 at 64. Per training
  game both arms take about 4.05 steps. So S128 does not take more steps per game; it takes the same steps in half as
  many snapshots of the policy, and each snapshot's steps drift farther from the policy that collected the data.
- **The advantages are normalised over the whole batch** (`ppo.py`): batch size changes the normalisation sample.
- **The curriculum judges per iteration.** `Curriculum.observe` is called once per iteration. A window is the last
  `window` iterations (5), each carrying `validation_games` (6) greedy games, so a window is 30 games and judges the
  count of wins against chance at alpha 0.01. A window that passes owes a confirmation batch of 60 fresh games, judged at
  alpha spent across attempts (the k-th attempt at alpha / (k (k + 1))). A failed batch empties the window, so the next
  attempt needs five new iterations. Patience (`max_iterations_per_stage`, `--lesson-patience`, 1,000) counts
  iterations. The final win criterion has its own window and its own confirmation batch (`--window`, and
  `_confirmed` in `comparison.py`).
- **The lesson learning-rate schedule** `eta_0 exp(-d (k - k_p))` counts iterations since the last promotion, constant
  within an iteration (`scheduled_learning_rate`).
- **A finding of this review that affects the design:** the lessons' own window is `CurriculumConfig.window`, set by
  `CurriculumConfig.lessons(window=5)`. `_make_curriculum` in `comparison.py` builds the curriculum without passing a
  window, and the runner's `--window` flag goes only to the final criterion (`win_window`). So **the lesson window
  cannot be changed from a manifest today**; only the final-criterion window can.

### Which mechanisms can be isolated with existing knobs

| Mechanism | Existing knob | Needs code | Why |
| --- | --- | --- | --- |
| 1 Update frequency | `episodes_per_epoch` | **Yes** | Changing `episodes_per_epoch` moves the update, the judgement, the patience clock and the decay clock together. Isolating the update needs a second unit: updates per judged iteration. |
| 2 Minibatch size, optimizer epochs | `PPOConfig.update_epochs`, `minibatch_size` | No | Both are PPOConfig fields; a manifest `cold_set` accepts them. |
| 3 Evaluation and confirmation cadence | `validation_games`; `--confirmation-games`; `--alpha` | **Yes, for the lesson window** | `validation_games` alone changes the bar (a window of 5 x 10 = 50 games is a different test). Matching the bar while changing the cadence needs a window and a per-iteration game count that multiply to 30, which needs the lesson window. `--confirmation-games` and `--alpha` change stringency, not cadence. |
| 4 Patience in iterations against samples | `--lesson-patience` | No, at fixed batch | At 128 games, patience 500 is 64,000 games, S64's. At a mixed batch size the games differ by arithmetic. A "patience counted in games" option is not needed for this design. Note the stall rule is `stall_windows x lesson_patience` iterations on the final lesson, so patience also moves the stop rule. |
| 5 Gradient variance, update geometry | `target_kl`, `clip_ratio`, `max_grad_norm`, `gae_lambda` (interventions); diagnostics (merged in main, commit d691004) | Diagnostics only | Per-update clip fraction, approximate KL, explained variance, gradient norm (global and per layer) and step-to-weight ratio come from `RLConfig.instrument` (off, basic, full). Full adds entropy before and after, KL per pass and explained variance after. Not available: gradient-noise scale, effective rank, update cosine, phase timers. |
| 6 Interactions | any pair above | No beyond 1 and 3 | Stage 3 stacks promoted factors. |
| Evaluation decoupled from updates | none | **Yes (same option as 1)** | Judging after every k-th update is the same option as updates per iteration. |

## 3. Mechanism map

Each row says how S128 differs from S64 on the mechanism, which contrast isolates it while holding the others fixed, and
what to expect if it is the cause. Predictions are hypotheses written before the data, with the reasoning shown.

| # | Mechanism | S128 against S64 | Isolating intervention (others held) | If it is the cause |
| --- | --- | --- | --- | --- |
| 1 | **Update frequency and policy lag.** Two snapshots per 128 games against one; the second batch is collected by an already updated policy. | One update per 128 games against two. Steps per game equal (about 4.05). | **U2g against S128g** (section 4): 64-game updates, two per judged iteration, decay matched per game, judged once per 128 games. Everything the curriculum counts is the same as S128g; only the update frequency, its batch size and its lag differ. | U2g needs about as many updates as S128g (1,200) but 64 games each: O3 about 0.6 of S128g, near S64. Updates to criterion about 1,250. Diagnostics: per-update KL and clip fraction lower at U2g than S128g, near S64's. |
| 2a | **Optimizer epochs per batch.** | 4 epochs both; steps per update 519 against 260. | **E2** (2 epochs) and **E8** (8 epochs) at 128 games, against S128. Rows per update held fixed. | If progress per update is step-limited at 128 games: E8 cuts iterations (O2 down 20 percent or more, O3 ratio near 0.8) and E2 raises them. If the extra steps are wasted (clipped or saturated, which the near-equal updates to the criterion, 0.92 to 0.97 of S64's, suggest): O2 about equal across E2, S128, E8; hours fall at E2 and rise at E8. Equal O2 means progress per update does not buy anything from steps and the gap must come from sample use or the clocks. |
| 2b | **Minibatch size.** | 256 both. | Deferred. M512 (260 steps per update with 512-row steps) separates reuse from step noise only if E2 or E8 moves something. Not in the core set. | Run only if E2 or E8 shows a response in O2. |
| 3 | **Evaluation and confirmation cadence.** | Validation games per training game 0.047 against 0.094; window 640 games against 320; looks per million interactions 29.9 against 60.1 (stage 1); validation share of time 6 against 12 percent. Per section 1.2 the gate is 31 percent of the excess. | **U2g against S64** (the whole cadence bundle at equal update frequency and equal decay per game) and, inside S128's setting, **EV** against S128: lesson window 3 and 10 validation games per iteration, final-criterion window 3 (the bar stays 30 games; window 384 games; 0.078 validation games per training game). | EV recovers some of the 900-game gate excess: O3 ratio against S128 about 0.84 if it recovers all of it (log 0.17). U2g against S64 at about 1.15 to 1.2 in the same situation. |
| 4 | **Patience in iterations against samples.** | 1,000 iterations is 64,000 games against 128,000; forced promotions 0.25 a run against 0 (both at seed 44). | **P**: S128 with patience 500 (64,000 games, S64's), at the one seed (44) where a control lesson exceeded 500 iterations. By determinism the other seven runs would equal the controls until a lesson passes 500 iterations, and none did. This holds for S128 only: S64 has lessons of 676 (seed 41) and 535 (seed 44) iterations. | Seed 44's cost falls by about 1,000 iterations. Section 1.3 says forced promotions do not explain the registered ratio; the arm quantifies the tail, nothing more. |
| 5 | **Gradient variance and update geometry.** | Noise per step lower at 128 games per update (more rows) but 519 steps drift from one snapshot against 260. | **Diagnostics** on every instrumented run; **KL** (conditional, section 4): S128 with `target_kl` set to S64's median end-of-update KL, which stops the passes at the drift S64 never reaches. | If drift matters: S128's per-update KL and clip fraction are clearly above S64's and KL lowers O3 against S128. 6D's target-KL arms at 64 games did not help (F-082c), so a null here would fit. |
| 6 | **Interactions.** | All of the above move together. | Stage 3: the promoted single factors, then their stack, on fresh seeds. A single-chain U2g design cannot measure the update-frequency by cadence interaction. EV (at 128 games) against U2g against S64 (at 64 games) compares the cadence effect at the two update frequencies informally. | Additivity: the stack closes the sum of the singles. |
| (7) | Decay clock | Equal per update, half per game. | Done: S128g against S128, ratio 1.04, 0.72 to 1.52, inconclusive (F-084a). U2g keeps decay per update **and** per game equal to S64's (d = 0.010 per judged iteration of two updates). | Not re-tested. |

**What U2g does and does not hold.** U2g against S64: update frequency, batch per update (64), gradient steps per update
(260) and the learning rate per update and per game are equal. The learning rate is held constant within a judged
iteration, so it steps every two updates; the difference from S64's smooth per-update decay is at most 0.5 percent per
update. What differs is the judgement unit: window 640 against 320 games, validation games per training game 0.047
against 0.094, patience 128,000 against 64,000 games, attempt spacing, and promotion granularity. U2g against S128g:
the learning rate per game, the judgement clock, the validation rate and the patience are equal; the update batch (64
against 128), the update frequency, the steps per update (260 against 519) and the lag differ. Update frequency, batch
per update and lag cannot be separated from one another by any contrast, because the batch is what defines the
frequency at fixed games; this is what mechanism 1 means.

**What the chain cannot do.** S64, U2g and S128g are three corners of a 2 x 2 (update frequency by judgement clock).
The fourth corner (128-game updates judged every 64 games) does not exist without a fractional rollout, so the
interaction between the two is not identified in stage 1. EV at 128 games is the nearest stand-in.

## 4. Recommended staged design

All arms: cold PPO, lesson curriculum `lessons_combat`, voting opponents, version 0.12.3 plus the two default-off
options of section 9, base settings exactly as `exp6f_stage2.yaml`: `iterations 150`, `extend_iterations 3000`, `games
75`, `workers 6`, `lesson_patience 1000`, `cold_set {episodes_per_epoch 64, entropy_bonus 0.001, retention_games 5}`,
`config {reward.discount 0.995}`, flags `--until-win 0.5 --window 5 --min-free-gb 5`, curriculum `lessons_combat`,
`lr_schedule lesson`. Arms override only what is listed.

### Stage 0. Prerequisites (no experiment runs; owner approval needed)

Code (section 9), analysis script written and hashed, manifests hashed, the instrumentation (merged in main, commit d691004, independently reviewed, with behaviour-neutrality tests in
`tests/test_instrumentation.py`), the thermal orchestrator merged and its sleep tool reused. The reference reruns of stage 1 are the
real-cell behaviour check.

### Stage 1. Decomposition and the behaviour gate (seeds 39 to 46; 20 runs)

| Arm | Settings (overrides of the base) | Contrasts it enters |
| --- | --- | --- |
| **U2g** (new, 8 runs) | `episodes_per_epoch 64`, `updates_per_iteration 2`, `lr_lesson_decay 0.010` | against S128g (update frequency) and against S64 (cadence bundle) |
| ref S64 (4 runs) | `episodes_per_epoch 64`, `lr_lesson_decay 0.005` | gate, O4 reference, diagnostics |
| ref S128 (4 runs) | `episodes_per_epoch 128`, `lr_lesson_decay 0.005` | gate, O4 reference, diagnostics |
| ref S128g (4 runs) | `episodes_per_epoch 128`, `lr_lesson_decay 0.010` | gate, O4 reference, diagnostics |

The comparison arms S64, S128 and S128g are the eight runs each already on disk at seeds 39 to 46 (stage 1 and stage 2).
They are used for O1 to O3 because the stage 2 reference reruns matched stage 1 exactly on O1, O2 and O3 in 4 of 4 runs
(and `analyses/EXP6F_CALIBRATION.md` found 27 of 27 learning columns identical for a 6D run on 0.12.3). This is the
cheaper alternative to rerunning 24 comparison cells (about 29 h) and is justified only while the gate holds: **the
twelve reference reruns must reproduce the stored O1, O2 and O3 exactly. The gate checks 4 of the 8 seeds of each control arm; any mismatch stops the experiment and invalidates the reuse of the other 4 seeds too** before
treatment results are read. Three of them (one per control arm, at seeds drawn by `numpy.random.default_rng(20261227)`
for the four reference seeds, never chosen by outcome) run first as a preflight, about 3.6 h, so a broken default
behaviour is found before 8 U2g runs are spent. The drawn seeds are written into the manifest, as in stage 2.

The twelve reference runs also carry the O4 reference (the 210 s cooldown and a new thermal state may move hours, so
the stored hours of 6F cannot stand in), and they carry the full diagnostics, which the stored controls lack.
Determinism means their trajectories equal the controls', so the diagnostics describe the controls' learning exactly
(provided the instrumentation is behaviour-neutral, which the same gate checks).

Seeds for the 20 runs: 39 to 46 for U2g; four of them (drawn) for each reference arm. Run order: preflight three, then
the remaining 17 in a random order drawn with the same generator, one at a time.

### Stage 2. Sub-mechanisms inside the 128-game setting (seeds 39 to 46; 25 runs)

Run after stage 1 is analysed, because the lead may drop arms (section 6, decision rules) and because the diagnostics
from stage 1 fix the KL threshold. Each arm is a single-factor change from the S128 control already on disk.

| Arm | Settings (overrides of the base; all at `episodes_per_epoch 128`, `lr_lesson_decay 0.005`) | Mechanism | Runs |
| --- | --- | --- | --- |
| **E2** | `update_epochs 2` | 2a: steps per batch halved (260, equal to S64's per update) | 8 |
| **E8** | `update_epochs 8` | 2a: steps per batch doubled (1,040) | 8 |
| **EV** (a cadence bundle, not a single factor) | `validation_games 10`, `--lesson-window 3`, `--window 3` | 3: cadence toward S64's, bar fixed at 30 games | 8 |
| **P** | `lesson_patience 500`, seed 44 only | 4: patience in samples | 1 |
| **KL** (conditional) | `target_kl K` | 5: cap the drift per update | (8) |

- E2 and E8 are a dose in steps per batch: the value-network passes share the same loop, so policy and value steps
  change together. Per-game step counts are reported beside O2.
- The base flag `--window 5` is followed by `--window 3` for EV; the later flag wins in the runner's parser. The manifest
  check must show the flags as run.
- EV: the lesson window and the criterion window are both 3, with 10 validation games per iteration, so the bar stays 30
  games for the lessons and for the final criterion. EV is a bundle: validation games rise from 6 to 10 per iteration, which also changes the champion key (validation win
  rate), the validation seeds drawn, the validation share of time and the stop declaration, and it moves the cadence of
  **both** the lessons and the criterion. O1 (the 75-game tournament at stop) is the guard against
  a learner stopped early by a faster declaration, and the analysis reports it with the arm.
- KL: run only if stage 1's diagnostics show S128's median end-of-update KL (the k3 estimate) above S64's by at
  least 25 percent. K is then S64's median end-of-update KL over the reference runs, frozen before KL starts. 8 more runs.
- Not run in the core set: M512 (minibatch 512), E8 at 64 games, a 32-game dose arm `episodes_per_epoch 32,
  lr_lesson_decay 0.0025` (a package dose-response probe, about 5 h for 8 runs; informative for the roadmap but not a
  mechanism).

### Stage 3. Confirmation on fresh seeds (outline; frozen later, after stages 1 and 2 are analysed)

- Seeds S5 = **55 to 66**, 12 fresh seeds (nothing has used them), kept apart from the reference seeds of any other
  roadmap (CURRICULUM_OPT_ROADMAP.md proposes 47 to 54 for its own S64 reference; no runs are shared with it).
- Arms: each factor that screening promotes (at most two), their stack if two are promoted, and concurrent S64 and S128
  references at all twelve seeds (the new code, the thermal regime and fresh seeds have no stored controls).
- Confirmatory contrasts: one per promoted arm against its natural reference, O3 primary, Holm over the promoted arms.
  The stack against the sum of the singles is the interaction check (mechanism 6), reported as an estimate.
- Size stage 3 on a shrunk effect, about half the screening estimate, to allow for selection. The stack-against-sum
  interaction is not estimable at 12 seeds (its SD is about the square root of 2 larger than a single contrast's); it is
  reported as a descriptive estimate only.
- At 12 seeds the design can confirm an effect of about 0.35 to 0.45 on the log scale; a partial mechanism of 0.25 needs 22
  to 34 seeds (section 7). If screening suggests a partial mechanism, the confirmation size is chosen then, and
  the lead can decide that the question is not worth it.

### Randomisation and blocking

As in 6F: a seed is a block, the unit of analysis. Stage 1 and stage 2 are separate randomised sequences, so a time trend
between stages is not balanced across arms in O4; the reference reruns (stage 1 only) calibrate O4. For O4 in stage 2
the arms are compared with the stage 1 reference reruns under a drift ratio, as stage 2 of 6F did, and an additional
four S128 references are added to stage 2 if the stage 1 drift ratio is outside 0.9 to 1.1 (4 runs, about 6.4 h).

## 5. Outcomes

Defined exactly as in 6F (EXP6F_STAGE2_FROZEN_PLAN.md), restated for arms with two updates per iteration.

- **O1** solo wins of 75 tournament games at the stopped champion. Margin 5 wins.
- **O2** updates (not judged iterations) to the criterion: for U2g, 2 times the judged iterations. The judged iteration
  count is reported beside it. Margin 250 updates.
- **O3 (primary)** learner interactions (summed learner decisions of the training games) to the criterion, as a
  restricted geometric mean at the fixed horizon tau_3 = 4.75e7, paired by seed on the log scale. Margin: a ratio of 1.25
  (log 0.223). Sensitivity horizon 4.7962e7 as in 6F.
- **O4** training hours to the criterion at tau_4 = 1.72 h (sensitivity 1.8195 h), with the sleep tool and the drift
  adjustment from stage 2 (a ratio from the reference reruns). The 210 s cooldown sits between runs and is outside the
  run's clock; thermal holds are recorded separately and are not stopping criteria. Margin 1.25.
- **Mechanism diagnostics (secondary, descriptive, no tests):** per update, from `RLConfig.instrument` (merged in main, commit
  d691004): clip fraction, approximate KL, entropy before and after (full level), explained variance of the value function,
  gradient norm before clipping (global and per layer), step norm and step-to-weight ratio, Adam sqrt second moment, applied
  learning rate. The share of steps clipped at `max_grad_norm 5.0` is derived from the pre-clip norm. Not available in main and
  not requested as agreed work: gradient-noise scale, effective rank, update cosine, phase timers, curriculum clocks and a
  promotion record; the lesson-phase label (before or after the first candidate window) must come from the run logs. Whether
  U2g's two updates per iteration are recorded separately (one record per update, not per iteration) is to be checked against
  the merged code before the freeze. Summaries by arm, by phase and by lesson, on the reference runs and on every treatment run.
- **O1 guard, every arm:** O1 at stop is reported for every arm, not only EV, so a faster declaration on a weaker learner is visible.
- **Other secondary, all descriptive:** validation share of time (especially EV), per-game gradient step counts beside O2, forced promotions a run, confirmation attempts a lesson, iterations and games
  before the first candidate window and in the gate (the section 1.2 split, for every arm), looks per million
  interactions, validation share of time, learning rate at promotion per game.

## 6. Statistics

**Unit and method.** The seed is the unit; paired t on the eight seed differences (7 df) of log restricted values, as in 6F
stage 2, with the exact sign-flip test and a seed-resampling bootstrap-t as checks. Ratios are exp of the log
estimates. The script is a copy of the stage 2 analysis with the contrasts below, written, tested, hashed and frozen
before the first treatment run, run once with the registered command.

**Labels.** Stages 1 and 2 are **exploratory screening**. The question was selected after seeing stage 1 and 2 results at
these seeds, so no contrast here is confirmatory; the controls were registered and are reused, but the new arms' contrasts
are hypothesis-generating. Stage 3 on fresh seeds is the confirmatory step. Intervals are unadjusted unless labelled
Bonferroni; they are reported together with Holm p values as in 6F.

**Stage 1 family (two contrasts, O3 primary, Holm over two).**
- A: U2g against S128g (update frequency). Reported as g = log(S128g / U2g), so a positive g means update frequency costs.
- B: U2g against S64 (cadence bundle). Reported as j = log(U2g / S64).
- Per seed, g + j = log(S128g / S64), so the two contrasts are two parts of the stage 2 secondary contrast (observed
  0.538, interval 0.32 to 0.75). The estimates are negatively correlated; the interval for j is computed from the per-seed
  values of log(U2g/S64), not from g.
- O1, O2 (updates), O4 for the same two contrasts: descriptive, in a table, with unadjusted intervals and the 6F
  category labels.
- **Reading rule (one quantity, written now).** The share of the S64-to-S128g gap that U2g closes, computed per seed as
  c = (log S128g - log U2g) / (log S128g - log S64), with a seed-bootstrap interval (resampling the eight seeds) and the
  per-seed values shown. Pole 1 (update frequency) is c = 1 (U2g at S64's level); pole 2 (cadence bundle) is c = 0 (U2g at
  S128g's level). Update frequency is called dominant only if the interval excludes 0; the cadence bundle only if it
  excludes 1; both excluded is "mixed"; neither excluded is "indeterminate". Because g and j share U2g's noise with
  opposite sign, g and j are reported but are not read separately. Seeds where the S128g-S64 difference is near zero make
  c unstable, so the per-seed table is part of the result. An indeterminate reading is a result.

**Stage 2 family (three contrasts, O3 primary, Holm over three).** E2, E8 and EV, each against the S128 control. P is one
run against one control run and is a description. KL, if run, joins the family (Holm over four) and is declared
before KL starts. Equivalence is not attainable at 8 seeds on O3 or O4 (the half-width exceeds the margin, section 7), so
the category labels 4a (inconclusive) and 3 (harm or benefit established) are the likely outcomes; category 5 is possible
on O1 only.

**Multiplicity across stages.** The stage 1 and stage 2 families are not jointly adjusted; they are screening and stage 3 confirms. A screening null at n = 8 excludes only effects above about 0.5 on the log scale.

**Closure.** For an arm A in stage 2 the share of the S128-to-S64 gap it closes is (log S128 - log A) / (log S128 - log
S64), computed per seed; a seed-resampling bootstrap interval is reported and is descriptive. At 8 seeds it is wide.

**Promotion to stage 3 (exploratory rule, to be applied by the lead, recorded in the log).** An arm is promoted if its O3
point estimate closes at least 40 percent of the gap (log 0.20 or more in the direction of S64) or its unadjusted
interval excludes zero in that direction. This is a sensitivity-oriented rule for screening, not a test; its false-
positive rate is high by design, and stage 3 is where the false positives are removed.

**Diagnostic reading.** Predictions in section 3 are checked qualitatively against the diagnostics. A diagnostic that
differs between S64 and S128 but does not change with the intervention (for example KL differs but E2 and KL leave O3
unchanged) is reported as such: a correlate, not a cause.

**Determinism and drift.** The determinism gate is a stop rule. The O4 drift ratio is the median of the reference
rerun hours over their stored hours (stage 2's was 0.987, four pairs, 0.92 to 1.06); it may move because of the cooldown,
and a ratio outside 0.85 to 1.15 means O4 is secondary only.

## 7. Power and precision

Planning spreads come from section 1.4. A contrast between a new arm and an old arm at the same seeds is close to
unpaired, so the central SD of a paired difference is sqrt(2) times the pooled single-arm SD; the conservative value is
the largest paired SD seen in 6F.

- O3: pooled single-arm variance (0.251^2 + 0.249^2 + 0.328^2) / 3 = (0.0630 + 0.0620 + 0.1076) / 3 = 0.0775, SD 0.278;
  central 0.278 x 1.414 = 0.39; conservative 0.45 (S128g against S128 observed 0.446).
- O4: (0.289^2 + 0.365^2 + 0.291^2) / 3 = (0.0835 + 0.1332 + 0.0847) / 3 = 0.1005, SD 0.317; central 0.45; conservative 0.51.
- O1: (3.55^2 + 3.42^2 + 2.70^2) / 3 = (12.6 + 11.7 + 7.3) / 3 = 10.5, SD 3.25; central 4.6; conservative 5.9.
- O2: (255^2 + 520^2 + 480^2) / 3 = (65.0k + 270k + 230k) / 3 = 188k, SD 434; central 614; conservative 840.

Half-width of the unadjusted 95 percent interval is t(0.975, n - 1) x SD / sqrt(n). The factors are 2.365 / 2.828 = 0.836
at n = 8; 2.201 / 3.464 = 0.635 at n = 12; 2.131 / 4 = 0.533 at n = 16. With the Holm-sized level (alpha 0.0125, for a
family of four) the factor at n = 8 is 3.499 / 2.828 = 1.237.

| Outcome (margin) | Half-width n = 8, central / conservative | n = 12 | Smallest effect with 80 percent power, alpha 0.05, n = 8 / 12 (central SD) | Same at alpha 0.025 (family of two) |
| --- | --- | --- | --- | --- |
| O3 (log 0.223) | 0.326 / 0.376 (1.46 and 1.69 times the margin) | 0.248 / 0.286 | 0.451 / 0.347 | 0.522 / 0.393 |
| O4 (log 0.223) | 0.376 / 0.426 | 0.286 / 0.324 | 0.520 / 0.400 | 0.603 / 0.454 |
| O1 (5 wins) | 3.85 / 4.93 | 2.92 / 3.75 | 5.3 / 4.1 | 6.2 / 4.6 |
| O2 (250 updates) | 513 / 702 | 390 / 534 | 710 / 546 | 822 / 619 |

(The minimum detectable effects come from the non-central t distribution, computed for this page; an effect at that size
has a 0.80 chance of an unadjusted interval that excludes zero.)

**Power at O3, central SD 0.39, at n = 8 (conservative SD 0.45 in brackets):** an effect equal to the whole gap (0.50):
0.87 (0.77) at alpha 0.05; 0.76 (0.63) at 0.025; 0.63 (0.48) at 0.0125. An effect of half the gap (0.25): 0.35 (0.27),
0.23 (0.17), 0.14 (0.11). An effect of 0.15: 0.16 (0.13), 0.09, 0.05. At n = 12: whole gap 0.98 (0.94), 0.95 (0.88),
0.90 (0.79); half the gap 0.53 (0.42), 0.39 (0.30), 0.28 (0.20).

**Seeds needed for 80 percent power, O3, alpha 0.05 (0.025):** an effect of 0.50: 7 (9) seeds, conservative 9 (11); of
0.35: 12 (15), conservative 16 (19); of 0.25: 22 (26), conservative 28 (34). A half-width at or inside the margin (0.223)
needs 15 seeds at SD 0.39 and 19 at SD 0.45.

**What this means.**
- Stage 1 (n = 8) can find a dominant update-frequency or cadence effect (g or j of 0.4 to 0.5), with power 0.70 (g = 0.40) to 0.87
  (0.50) at alpha 0.05 and 0.55 to 0.76 at 0.025. If section 1.2 is right and the split is roughly 70 to 30, g is about 0.37 and j about
  0.17: g is detected with probability 0.64 at alpha 0.05 (0.49 at 0.025; 0.52 and 0.37 at SD 0.45) and j is not (power below 0.2).
- No stage 1 or stage 2 contrast can show an effect smaller than the 25 percent margin to be absent. A null is inconclusive.
- Stage 3 at 12 seeds reaches the margin-scale precision only for a large effect. Its size is chosen after screening.
- The planning SD is a proxy: the spread of a new arm is unknown (S128g, for example, had the largest single-arm SD,
  0.328). If the stage 1 U2g SD differs by a quarter or more, the stage 3 sizes above are recomputed before freezing.

## 8. Runtime, cost and experiment-level limits

Measured hours per run in 6F (seeds 39 to 46, corrected) are means: S64 0.85 (0.48 to 1.18), S128 1.40 (0.57 to 2.53),
S128g 1.36 (0.80 to 2.11). The orchestrator ledgers give medians: S64 0.85 h (range 0.49 to 1.19, n=8), S128 1.35 (0.59 to 2.54,
n=8), S128g 1.33 (0.81 to 2.13, n=8). The budget below uses the means. Conservative values: S64 1.2, S128 1.7, S128g 1.7 (the
brief's ranges). These are EXP6G's own per-arm basis; they are distinct from the program's planning rule for an S64 schedule
run (1.0 h expected, 1.5 h conservative, plus 210 s cooldown). Hours per run for
new arms are estimates. U2g: 1.2 expected (between S64 and S128g; it is the cost per update of S64 and per iteration of
S128), 1.7 conservative. E2: 1.2 and 1.7 (fewer steps per iteration). E8: 1.8 and 2.5 (the share of an iteration spent
in gradient steps is unmeasured; `experiments/profile_training.py` can measure it in minutes before the freeze, and this
estimate should be replaced by that). EV: 1.4 and 2.0. P: 1.7 and 2.5 (the control took 2.53 h with two forced
promotions). Conservative totals include a 10 percent allowance for instrumentation overhead (the instrumentation
plan estimated 1 to 3 percent for the KL pass plus the other items; this is a margin, not a measurement). The 210 s
cooldown adds 0.0583 h a run. The totals below are O4 (training) hours plus cooldown; wall-clock per run adds about 0.1 h of setup
and final tournament (6F wall-clock means: S64 0.94, S128 1.42, S128g 1.38 h), so add 4.5 h to the 45-run screening
totals (about 68.1 h expected, 99.7 h conservative).

| Stage | Runs | Expected hours | Conservative hours |
| --- | --- | --- | --- |
| 1: U2g 8 x 1.2 = 9.6; references 4 x (0.85 + 1.40 + 1.36) = 14.4; cooldown 20 x 0.0583 = 1.2 | 20 | 25.2 | 36.4 (13.6 + 18.4 = 32.0, x 1.1 = 35.2, + 1.2) |
| 2: E2 9.6; E8 14.4; EV 11.2; P 1.7 (sum 36.9); cooldown 25 x 0.0583 = 1.5 | 25 | 38.4 | 58.8 (13.6 + 20.0 + 16.0 + 2.5 = 52.1, x 1.1 = 57.3, + 1.5) |
| **Screening total (stages 1 and 2)** | **45** | **63.6** | **95.2** |
| 2, conditional KL (8 x 1.4 + 8 x 0.0583) | +8 | +11.7 | +18.0 |
| 2, if four extra S128 references are needed for O4 drift (4 x 1.4 + 4 x 0.058) | +4 | +5.8 | +7.8 |
| 3, one promoted arm: that arm, S64, S128, 12 seeds each | 36 | 43.5 | 62.8 |
| 3, two promoted arms plus their stack plus S64, S128 | 60 | 74.9 | about 109 |

Stage 3 hours: 12 x (1.2 + 0.85 + 1.40) = 41.4 plus 36 x 0.0583 = 2.1 for one arm; the conservative figure is 12 x (1.7 + 1.2
+ 1.7) = 55.2, x 1.1 = 60.7, plus 2.1. For two arms and a stack, 12 x (1.2 + 1.2 + 1.3 + 0.85 + 1.4) = 71.4 plus 3.5. Elapsed
days at continuous running: screening 2.7 days expected, 4.0 conservative. These are planning figures, not
measurements for new arms.

**Experiment-level limits (proposed, for each stage's manifest).**
- One run at a time (`max_concurrent 1`). Training workers 6 as in 6F. No other heavy job on the machine during a run.
- Per-run cap 6 h (the longest S-arm run in 6F was 2.7 h; the longest of any 6F cell, a constant-rate C128, was 6.05 h). A
  run past the cap is stopped, recorded as censored at the cap, and not retried.
- Progress timeout 900 s; one retry for a failed or stalled run, as in stage 2.
- Stage elapsed ceilings: stage 1, 45 h; stage 2, 70 h (with KL, 90 h). These are 1.2 times the conservative totals; a stage
  that reaches its ceiling stops and the lead escalates.
- Stop rules: a determinism mismatch in any reference rerun; two failed or stalled cells in one stage after retry;
  free disk under 5 GB (the volume is at 91 percent used, 43 GB free; a run folder is 12 to 16 MB, so 45 runs is under 1
  GB); the orchestrator's thermal state persistently serious or critical (pause and notify, per mandate item 22).
- Thermal: the mandatory 210 s cooldown between runs and the state checks of item 22 apply; hold and cooldown seconds
  are recorded per run and are not scientific stopping criteria. Sleep correction by the stage 2 tool.
- Fit to the schedule: stages 1 and 2 are about 2.7 to 4 days of machine time. The lead checks the June 14 critical path
  before freezing stage 2 and may run only stage 1 and the first two stage 2 arms (E8 and EV) if the machine is needed.
- Priority order if hours must be saved: stage 1 (25 h expected, answers mechanism 1 and the decomposition); EV;
  E8; E2; P; KL. The reference reruns are not optional because they are the gate.

## 9. Code prerequisites, and a confirmation that defaults do not change

Both options are new fields that default to today's behaviour. Together with the merged instrumentation (main, commit d691004) they
are the only code the design needs. Each is a proposal under the planning gate (three or more files, so the owner approves
a numbered plan before any code); every new Python line gets a comment for a beginner; ruff and the full suite stay green;
a docs page and a CHANGELOG line go with each.

**P1. `RLConfig.updates_per_iteration: int = 1`** (file `hunger_games/training/reinforce.py`, its docs page and a test file).
`step_epoch` runs this many collect-and-update rounds, each with `episodes_per_epoch` games and its own training seeds
drawn from `self.rng`, before the one validation, record and curriculum look. The learning rate is set once per
iteration, as now. With the value 1 the loop runs once with the same statements in the same order, so no random draw
moves. The row of an iteration carries the summed `game_ticks` and `learner_decisions` of its rounds; the games per
iteration are `episodes_per_epoch x updates_per_iteration`, recorded in `config.json`, not as a new column, so a default run
folder keeps its shape. Tests: (a) a short default run reproduces the golden learning rows byte for byte; (b) with 2, an
iteration plays twice the games, `epoch` rises once, the learning rate is the same for both rounds, the genome differs from
the one-round run; (c) the curriculum sees one look per iteration; (d) with 2, the merged training stats (win_rate, train_return, scores,
telemetry, update_extras) cover both rounds, since a naive loop records only the second round and overwrites
`update_extras` (KL, passes completed); (e) with 1, a default run reproduces the golden rows (the same gate as for P2).
Per-update diagnostics come from the merged instrumentation (`RLConfig.instrument`, the `extra_diag_*` columns, main commit
d691004, reviewed), not from `update_extras`. The 6F analysis scripts are frozen and assume one
update per iteration, so the new analysis reads the option and multiplies.

**P2. A lesson window option** (files `hunger_games/research/comparison.py`, `experiments/run_comparison.py`, tests and
two docs pages): `ComparisonConfig.lesson_window = 5` and `--lesson-window`, set on `curriculum.config.window` in
`_make_curriculum`. Default 5 is what `CurriculumConfig.lessons()` already builds, so a default run is unchanged; a test pins
that a run built without the flag has window 5 in every curriculum kind, and one with the flag has the requested window.

**Why neither changes defaults.** Neither adds a draw or reorders a draw at its default; both are verified by the golden
test and by the twelve reference reruns of stage 1, which must equal the stored runs exactly. The defaults of
`config.py`, the README's defaults table and every recorded decision stay as they are; no setting is proposed to change.

**Not code, but a dependency.** The instrumentation is merged in main (commit d691004) with behaviour-neutrality tests, so it is
no longer a blocker. The reference reruns carry its diagnostics; the gate on real cells is still the stage 1 reference reruns.
If the diagnostics were dropped, mechanism 5 would be untested.

## 10. Risks

1. **Underpowered screening.** Section 7. A partial mechanism is likely to be missed or to look larger by selection (the
   winner's curse in any screen). The promotion rule is deliberately liberal and stage 3 is the check.
2. **Control reuse.** The stored controls are used only if the gate holds on real cells. New default-off options and the
   instrumentation could each break bitwise equality. The gate is a stop rule and costs 3.6 h for its preflight.
3. **Post hoc question.** The question was chosen after seeing these seeds. Mitigations: contrasts and rules written before the
   runs, the analysis hashed, stage 3 on fresh seeds. The label stays exploratory.
4. **U2g is not S64 with fewer looks.** It also changes the sampling stream, the policy lag between its two batches, the
   per-update learning-rate step and the way advantages are normalised (per 64-game batch). Its merged round statistics
   are a correctness risk (section 9, test d). Contrast A is "update
   frequency" with those riders, and the write-up must say so.
5. **EV moves the criterion's cadence too.** An arm can look faster because the criterion is declared sooner on a
   learner of the same strength. O1 at stop is the guard; a lower O1 with fewer interactions would be reported as a
   measurement effect, not a learning effect.
6. **The section 1.2 split is retrospective** (merit lessons only, first-candidate windows can be lucky), so the 70 to 30 prior
   may be wrong. The design does not depend on it: stage 1 measures the split directly.
7. **O4 under a new thermal regime.** The cooldown can lower hours per run against 6F. The reference reruns and the
   drift ratio handle this, but a ratio outside 0.85 to 1.15 demotes O4.
8. **One environment, one learner, one curriculum, two batch sizes, this machine.** No claim reaches beyond 64 and 128
   games, the lesson schedule, voting opponents, version 0.12.3 plus options, this hardware.
9. **E8's cost is unmeasured.** If it is much higher than 1.8 h a run the stage 2 hours grow; the profile run before the
   freeze settles it.
10. **Instrumentation coverage.** U2g needs per-update records inside an iteration; if the merged instrumentation records per
    iteration only, U2g's two updates are blended. Check this against main d691004 before the freeze.
11. **Seed overlap with the optimisation roadmap.** Avoided: stage 3 uses 55 to 66, not the 47 to 54 proposed there.

## 11. What result would change the roadmap

- **U2g close to S64 (g at least 0.40, j at most 0.15).** Update frequency is the cost: the working batch should be
  chosen as a number of updates, not of samples. The 32-game dose arm becomes a priority (cheap, about 5 h), later
  campaigns that compare batch sizes must count their clocks in updates, and the optimiser and update-geometry campaign (A)
  moves up. S64 stays the working configuration; smaller may be better.
- **U2g close to S128g (j at least 0.40, g at most 0.15).** The curriculum's evaluation clock is the cost. Every later
  comparison that varies batch size must count window, patience and decay in games, EV-like and patience-in-games options
  become prerequisites, and the evaluation-design work (sequential tests with alpha spending, 60-game batches) moves ahead of
  schedule screening.
- **Mixed.** Both go forward to stage 3 as a pair with their stack; later schedule experiments adopt game-counted clocks as well
  as update-matched ones.
- **E8 reduces iterations, E2 raises them.** The 128-game update is step-limited and the "progress per update is flat" reading
  is wrong; optimiser epochs belong in campaign A as a factor and the 6F ratio becomes partly an epochs ratio.
- **E2, S128 and E8 equal in iterations.** Steps per batch are saturated; the diagnostics (clip fraction, KL) say why;
  the next mechanism work is KL and clipping.
- **Every arm inconclusive.** The mechanism stays unidentified at this precision. Stop mechanism work on batch size, keep S64, and
  spend the hours on the campaigns. Do not read it as "no mechanism".
- **Determinism gate fails.** Findings about the code come before findings about learning; the instrumentation or an option
  changed default behaviour.

## 12. Not done, and questions for the owner

- No code, manifest, analysis script or run exists. No hours were measured for U2g, E2, E8 or EV; the figures are estimates
  from 6F run times.
- The O3 and O4 SDs are proxies from other arm pairs. The minimum-effect and power figures were computed with a non-central
  t for this page and have not been cross-checked by another person or tool.
- Stage 3 is an outline. The fourth corner of the update-frequency by cadence table is not tested.
- Mechanism 2b (minibatch size), 5's variance interventions (`clip_ratio`, `gae_lambda`) and the 32-game dose arm are named but not in
  the core set.
- The instrumentation fields in section 5 are those merged in main (commit d691004); gradient-noise scale, effective rank,
  update cosine and phase timers are not implemented.

**For the owner.** (1) Approve the two default-off code options (P1, P2) as a numbered plan? (2) Is a screening of 45 runs, 63.6 h
expected and 95.2 h conservative in training hours plus cooldown (about 68.1 h and 99.7 h wall clock with about 0.1 h setup and
tournament overhead per run), in scope, and may the lead drop E2 and P (about 11 h) if the machine is needed? (3) Is
reusing the S4 controls for O1 to O3 acceptable, given the exploratory label? (4) Seeds 55 to 66 for stage 3, kept apart from other roadmaps' references? (5) Should the 32-game dose arm run as a roadmap probe?
