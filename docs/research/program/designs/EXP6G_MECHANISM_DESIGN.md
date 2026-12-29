# Experiment 6G: what makes 128 games per update cost more than 64 (mechanism design)

**Status at freeze, 2026-12-28 (supersedes every "proposal", "draft", "not frozen", "not implemented", "no code exists" and "for the owner" statement below, which are kept as the record of how the design got here).** Stage 1 is frozen: the interaction cap, the diagnostic level and the analysis script are implemented and tested; the manifest, budget (50 h, escalation 45 h), the 10 h safety stop and every hash are in [EXP6G_STAGE1_FROZEN_PLAN.md](EXP6G_STAGE1_FROZEN_PLAN.md), which also records the registered analysis command. Stages 2 and 3 are not frozen.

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
- **One new arm splits the gap into two parts.** A new arm U2g takes two updates of 64 games and judges the learner once
  per 128 games. The second round of 64 games is collected under the policy that the first round's update produced, so
  U2g changes **both** how often the optimizer updates **and** how fresh the policy is that collects the data. Against
  S128g, U2g therefore estimates the combined effect of update frequency and policy freshness, not update frequency
  alone. Against S64 it estimates the effect of the curriculum and evaluation clock (a bundle). Both contrasts reuse arms
  that already exist at the same eight seeds. This needs one small code option, default off. Section 3a lists, for every
  arm, which of the owner's nine factors it changes and which it holds, and section 4 describes an optional extra arm
  (U2g-stale) that would separate frequency from freshness; it is not in the budget below.
- **Three arms test sub-mechanisms inside the 128-game setting** with single-factor changes from S128: fewer optimizer
  epochs per batch (E2), more optimizer epochs per batch (E8), and a faster evaluation cadence (EV, which needs a second
  small code option). One run of patience 500 (P) at the one seed whose control had forced promotions. A conditional
  target-KL arm (KL) is conditional on the diagnostics (merged in main, commit d691004).
- **Controls.** Stage 1 and stage 2 controls at seeds 39 to 46 are reused for O1 to O3 because determinism held 4 of 4.
  Twelve instrumented reference reruns (S64, S128, S128g at four seeds) serve as the behaviour-neutrality gate, as the
  O4 reference under the new thermal regime, and as the diagnostic baselines.
- **Size.** Screening (stages 1 and 2) is 45 runs: 81.9 h expected and 117.8 h conservative in training hours plus
  cooldown (was 63.6 and 95.2, before the measured diagnostic overhead); about 86.4 h and 122.3 h wall clock with about
  0.1 h setup and tournament overhead per run (was 68.1 and 99.7; section 8). In the conservative case stage 1 did not
  fit a 45 h launch budget; the owner raised it to 50 h on 2026-12-28, with 45 h kept as the escalation threshold (section 8). Confirmation on fresh seeds
  55 to 66 (stage 3) is specified in outline, 36 to 60 runs, and is frozen separately after screening.
- **What screening can and cannot do.** At 8 seeds and the spread seen in 6F, a contrast has 80 percent power only for
  an effect of about 0.45 on the log scale (a ratio of 1.57) at an unadjusted 5 percent level. That is about the whole
  gap (0.538, the observed S128g-against-S64 log ratio that U2g splits; the power figures below use the rounded 0.50). Screening can therefore identify a dominant mechanism. A null result for a partial mechanism is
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
| 1 Update frequency | `episodes_per_epoch` | **Yes** | Changing `episodes_per_epoch` moves the update, the judgement, the patience clock and the decay clock together. Separating the update from the judgement clock needs a second unit, updates per judged iteration; even then update frequency and policy freshness move together (section 3a). |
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
| 1 | **Update frequency and policy freshness (confounded in U2g).** Two snapshots per 128 games against one; the second batch is collected by an already updated policy. | One update per 128 games against two. Steps per game equal (about 4.05). | **U2g against S128g** (section 4): 64-game updates, two per judged iteration, decay matched per game, judged once per 128 games. Everything the curriculum counts is the same as S128g; update frequency, update batch size, steps per update and policy freshness all differ together, so the contrast estimates their combined effect. Only the optional U2g-stale arm (section 4) would hold freshness fixed. | U2g needs about as many updates as S128g (1,200) but 64 games each: O3 about 0.6 of S128g, near S64. Updates to criterion about 1,250. Diagnostics: per-update KL and clip fraction lower at U2g than S128g, near S64's. |
| 2a | **Optimizer epochs per batch.** | 4 epochs both; steps per update 519 against 260. | **E2** (2 epochs) and **E8** (8 epochs) at 128 games, against S128. Rows per update held fixed. | If progress per update is step-limited at 128 games: E8 cuts iterations (O2 down 20 percent or more, O3 ratio near 0.8) and E2 raises them. If the extra steps are wasted (clipped or saturated, which the near-equal updates to the criterion, 0.92 to 0.97 of S64's, suggest): O2 about equal across E2, S128, E8; hours fall at E2 and rise at E8. Equal O2 means progress per update does not buy anything from steps and the gap must come from sample use or the clocks. |
| 2b | **Minibatch size.** | 256 both. | Deferred. M512 (260 steps per update with 512-row steps) separates reuse from step noise only if E2 or E8 moves something. Not in the core set. | Run only if E2 or E8 shows a response in O2. |
| 3 | **Evaluation and confirmation cadence.** | Validation games per training game 0.047 against 0.094; window 640 games against 320; looks per million interactions 29.9 against 60.1 (stage 1); validation share of time 6 against 12 percent. Per section 1.2 the gate is 31 percent of the excess. | **U2g against S64** (the whole cadence bundle at equal update frequency and equal decay per game) and, inside S128's setting, **EV** against S128: lesson window 3 and 10 validation games per iteration, final-criterion window 3 (the bar stays 30 games; window 384 games; 0.078 validation games per training game). | EV recovers some of the 900-game gate excess: O3 ratio against S128 about 0.84 if it recovers all of it (log 0.17). U2g against S64 at about 1.15 to 1.2 in the same situation. |
| 4 | **Patience in iterations against samples.** | 1,000 iterations is 64,000 games against 128,000; forced promotions 0.25 a run against 0 (both at seed 44). | **P**: S128 with patience 500 (64,000 games, S64's), at the one seed (44) where a control lesson exceeded 500 iterations. By determinism the other seven runs would equal the controls until a lesson passes 500 iterations, and none did. This holds for S128 only: S64 has lessons of 676 (seed 41) and 535 (seed 44) iterations. | Seed 44's cost falls by about 1,000 iterations. Section 1.3 says forced promotions do not explain the registered ratio; the arm quantifies the tail, nothing more. |
| 5 | **Gradient variance and update geometry.** | Noise per step lower at 128 games per update (more rows) but 519 steps drift from one snapshot against 260. | **Diagnostics** on every instrumented run; **KL** (conditional, section 4): S128 with `target_kl` set to S64's median end-of-update KL, which stops the passes at the drift S64 never reaches. | If drift matters: S128's per-update KL and clip fraction are clearly above S64's and KL lowers O3 against S128. 6D's target-KL arms at 64 games did not help (F-082c), so a null here would fit. |
| 6 | **Interactions.** | All of the above move together. | Stage 3: the promoted single factors, then their stack, on fresh seeds. A single-chain U2g design cannot measure the update-frequency by cadence interaction. EV (at 128 games) against U2g against S64 (at 64 games) compares the cadence effect at the two update frequencies informally. | Additivity: the stack closes the sum of the singles. |
| (7) | Decay clock | Equal per update, half per game. | Done: S128g against S128, ratio 1.04, 0.72 to 1.52, inconclusive (F-084a). U2g keeps decay per update **and** per game equal to S64's (d = 0.010 per judged iteration of two updates). | Not re-tested. |

**What U2g does and does not hold.** (Section 3a gives the full factor table.) U2g against S64: update frequency, batch per update (64), gradient steps per update
(260) and the learning rate per update and per game are equal. The learning rate is held constant within a judged
iteration, so it steps every two updates; the difference from S64's smooth per-update decay is at most 0.5 percent per
update. What differs is the judgement unit: window 640 against 320 games, validation games per training game 0.047
against 0.094, patience 128,000 against 64,000 games, attempt spacing, and promotion granularity. U2g against S128g:
the learning rate per game, the judgement clock, the validation rate and the patience are equal; the update batch (64
against 128), the update frequency, the steps per update (260 against 519) and the lag differ. Update frequency and update batch
size cannot be separated by any contrast, because the batch is what defines the frequency at fixed games. Policy
freshness cannot be separated from update frequency by U2g either: in U2g the second round of games is collected under
the policy updated after round one, so U2g against S128g changes frequency and freshness together. This is what
mechanism 1 means, and the U2g-against-S128g contrast must be written up as the combined effect of update frequency and
policy freshness.

**What the chain cannot do.** S64, U2g and S128g are three corners of a 2 x 2 (update frequency by judgement clock).
The fourth corner (128-game updates judged every 64 games) does not exist without a fractional rollout, so the
interaction between the two is not identified in stage 1. EV at 128 games is the nearest stand-in.

## 3a. What each arm can and cannot separate

The owner's approval (RESEARCH_DECISIONS.md, 2026-12-26, later, item 1) names nine factors and asks the design to
distinguish them as far as it permits. Nothing here distinguishes all nine; this section says which contrast moves which
factors, so no result is described as isolating something it also moved. One game batch is 64 or 128 games; "per 128
games" puts every arm on one scale.

| Factor | S64 | S128 | S128g | U2g | E2 / E8 | EV | P | KL | U2g-stale (option) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 Optimizer-update frequency (updates per 128 games) | 2 | 1 | 1 | 2 | 1 (held, vs S128) | 1 (held) | 1 (held) | 1 (held) | 2 |
| 2 Policy freshness (which policy collects each batch) | each 64-game batch under the latest policy | 128 games under one policy | as S128 | round 2 under the policy updated after round 1 (fresh, like S64) | held | held | held | held | both rounds under one policy (stale, like S128 in collection); round 2's update uses data one update old |
| 3 Optimization intensity (gradient steps per training game) | 4.05 | 4.05 | 4.05 | 4.05 | E2 2.03, E8 8.1 (changed) | 4.05 (held) | 4.05 (held) | at most 4.05, set by the KL stop (changed) | 4.05 |
| 4 Number of optimizer steps and epochs (per update; epochs) | 260; 4 | 519; 4 | 519; 4 | 260; 4 | E2 260; 2, E8 1,040; 8 (changed) | 519; 4 (held) | 519; 4 (held) | variable, at most 519; 4 | 260; 4 |
| 5 Rollout batch size (games per update; per collection) | 64; 64 | 128; 128 | 128; 128 | 64; 64 | 128; 128 (held) | 128; 128 (held) | 128; 128 (held) | 128; 128 (held) | 64; 128 |
| 6 Evaluation cadence (judged every N training games; validation games per iteration) | 64; 6 | 128; 6 | 128; 6 | 128; 6 | held | 128; 10, and the criterion window is 3 (changed) | held | held | 128; 6 |
| 7 Curriculum patience (games before a forced promotion; the stall rule, stall_windows x patience iterations on the final lesson, moves with it) | 64,000 | 128,000 | 128,000 | 128,000 | held | held | 64,000 (changed); stall rule on the final lesson halves too (changed) | held | 128,000 |
| 8 Promotion-window effects (window; games between attempts; confirmation) | 5 x 6 = 30; 320; 60 | 5 x 6 = 30; 640; 60 | as S128 | as S128 | held | 3 x 10 = 30; 384; 60 (changed) | held | held | as S128 |
| 9 Learning-rate exposure (decay per judged iteration; per game; per step) | 0.005; 0.005/64 games; 0.005/260 steps | 0.005; half of S64's per game; 0.005/519 steps | 0.010; as S64's per game; 0.010/519 steps | 0.010; as S64's per game and per step | per iteration 0.005; per step changes with the steps (E2 and E8 differ from S128) | 0.005 (held) | 0.005 (held) | per iteration 0.005; per step changes with the KL stop | 0.010 |

Notes on the table. "Held" means equal to the comparator S128 of the stage 2 family (S128 has decay 0.005 per
iteration). Each cell is the design value, not a measurement. The realised steps per update, the clipping and the applied
learning rate come from the diagnostics (section 5, exploratory analyses).

**What each contrast changes together, stated per contrast.**

- **U2g against S128g.** Changes factors 1 (frequency), 2 (freshness), 4 (260 against 519 steps per update) and 5 (update
  batch 64 against 128). Holds 3, 6, 7, 8 and 9 (decay per game matched). The estimate is the **combined effect of update
  frequency and policy freshness** (with the update batch size and the steps per update that come with them). It is not the
  effect of update frequency alone, and no sentence of the write-up may say it is. Factors 1, 2, 4 and 5 are confounded
  with one another in this contrast.
- **U2g against S64.** Changes factors 6, 7, 8 (a bundle: judging cadence, patience in games and promotion-window spacing)
  and, slightly, the way the learning rate steps (constant over two updates). Holds 1, 2, 3, 4, 5 and the learning rate
  per game and per step. Factors 6, 7 and 8 are confounded with one another here: the contrast cannot say which part of
  the cadence bundle matters.
- **E2 and E8 against S128.** Change factors 3 and 4 together (they are one dose in steps per batch) and, through them,
  factor 9 per step (the learning rate per iteration is the same, so the exposure per optimizer step is not). Hold 1, 2,
  5, 6, 7, 8. Intensity, step count and learning-rate exposure per step are confounded; epochs are the only dial.
- **EV against S128.** Changes factors 6 and 8 together (cadence of the lessons and of the criterion, validation games,
  window) and, as riders, the champion key and the validation share of time. Holds 1 to 5, 7 and 9. A bundle by design.
- **P against S128.** Changes factor 7 only, at one seed. One run against one run: a description, not a contrast.
- **KL against S128.** Changes factors 3 and 4 (the number of steps becomes variable) and thereby factor 9 per step;
  holds the rest. Confounded in the same way as E2.
- **S128g against S128 (6F, already estimated).** Changes factor 9 per game only (decay per iteration 0.010 against 0.005),
  and leaves the per-game and per-step exposure unequal in the other direction (the learning rate falls twice as fast
  per step).
- **S128 against S64 (6F).** Changes everything in the table; this is the gap the design decomposes.
- **U2g-stale against U2g (option).** Changes factor 2 (freshness) with frequency (2 updates per 128 games), update
  batch (64), steps per update (260), and the cadence factors all held. The one rider is the off-policy second update:
  its data is one update old, which is what staleness means here, so the clipping ratio of the second update is part
  of the effect, and the collection batch (128) differs from U2g's (64).
- **U2g-stale against S128g (option).** Changes factors 1, 4 and 5 (frequency, steps per update, update batch size)
  with freshness held in collection (both collect 128 games under one policy; the second update still sees data one
  update old). An estimate of update frequency, update batch size and steps per update together, no longer mixed with
  collection freshness.

**What none of the arms can separate.** Update frequency from update batch size and from steps per update (at fixed
games the batch defines the frequency). The parts of the cadence bundle (factors 6, 7, 8) from one another in U2g
against S64 and in EV. Optimization intensity from step count and from learning-rate exposure per step in E2, E8 and KL.
Everything in the fourth corner of the update-frequency by cadence table (128-game updates judged every 64 games). The
combination of the factors (interactions) is untested before stage 3.

**Telescoping if U2g-stale is run.** Per seed, log(S128g / S64) = [log(S128g / U2g-stale)] + [log(U2g-stale / U2g)] +
[log(U2g / S64)] = (frequency, update batch size and steps per update, freshness held) + (freshness at equal frequency)
+ (cadence bundle). Without U2g-stale only the first two parts are merged, as g.

## 4. Recommended staged design

All arms: cold PPO, lesson curriculum `lessons_combat`, voting opponents, version 0.12.3 plus the two default-off
options of section 9, base settings exactly as `exp6f_stage2.yaml`: `iterations 150`, `extend_iterations 9850`, `max_interactions 95000000` (both section 8a), `games
75`, `workers 6`, `lesson_patience 1000`, `cold_set {episodes_per_epoch 64, entropy_bonus 0.001, retention_games 5}`,
`config {reward.discount 0.995, instrument "mechanism"}` (every 6G run, references and treatments alike, records the
diagnostics at `RLConfig.instrument = "mechanism"`, the superset of "full" added by the diagnostics extension; lead decision 2026-12-26, amended the same day after the extension's independent review; section 5 explains the choice), flags `--until-win 0.5 --window 5
--min-free-gb 5`, curriculum `lessons_combat`, `lr_schedule lesson`. Arms override only what is listed.

### Stage 0. Prerequisites (no experiment runs; owner approval needed)

Code (section 9), analysis script written and hashed, manifests hashed, the instrumentation (merged in main, commit d691004, independently reviewed, with behaviour-neutrality tests in
`tests/test_instrumentation.py`), the thermal orchestrator merged and its sleep tool reused. The reference reruns of stage 1 are the
real-cell behaviour check.

**Pre-launch gates, in the owner's order (decision of 2026-12-26).** Stage 1 launches under the standing authority only
after all six pass, in this order:
1. The independently reviewed diagnostics extension and checkpoint-and-resume changes are merged into main.
2. The analysis script is complete, to the specification in section 6.
3. The reference configurations are verified (the reference reruns' manifests match the 6F runs they reproduce: seeds,
   configuration, code path; the pinned numerical environment of section 8 applied).
4. Reproducibility and diagnostic non-interference are confirmed: the default and mechanism levels give identical
   learning rows and genomes on a short run; the per-arm overhead is measured on a quiet machine (section 8).
5. The design, manifest and analysis script are frozen with their hashes. For provenance, the SHA-256 of the git-ignored
   raw records and analysis scripts of gate 4 (`results/gate4/runs.jsonl`, `analyse.py`, `analysis.txt`) and of the timing
   benchmark (`results/timing_off/runs.jsonl`, `analyse.py`, `analysis.txt`, `probe.py`, `driver.py`) are recorded at the
   freeze too.
6. The final pre-launch review is complete.
The reference-rerun gate of section 8 then applies inside stage 1, before any treatment run.

### Stage 1. Decomposition and the behaviour gate (seeds 39 to 46; 20 runs)

| Arm | Settings (overrides of the base) | Contrasts it enters |
| --- | --- | --- |
| **U2g** (new, 8 runs) | `episodes_per_epoch 64`, `updates_per_iteration 2`, `lr_lesson_decay 0.010` | against S128g (combined update frequency and policy freshness) and against S64 (cadence bundle). The trainer decays the learning rate once per judged iteration, not per update (independent code review of commit cea28c5), so the per-game match is carried by `lr_lesson_decay 0.010` alone |
| ref S64 (4 runs) | `episodes_per_epoch 64`, `lr_lesson_decay 0.005` | gate, O4 reference, diagnostics |
| ref S128 (4 runs) | `episodes_per_epoch 128`, `lr_lesson_decay 0.005` | gate, O4 reference, diagnostics |
| ref S128g (4 runs) | `episodes_per_epoch 128`, `lr_lesson_decay 0.010` | gate, O4 reference, diagnostics |

The comparison arms S64, S128 and S128g are the eight runs each already on disk at seeds 39 to 46 (stage 1 and stage 2).
They are used for O1 to O3 because the stage 2 reference reruns matched stage 1 exactly on O1, O2 and O3 in 4 of 4 runs
(and `analyses/EXP6F_CALIBRATION.md` found 27 of 27 learning columns identical for a 6D run on 0.12.3). This is the
cheaper alternative to rerunning 24 comparison cells (about 29 h) and is justified only while the gate holds: **the
twelve reference reruns must reproduce the stored O1, O2 and O3 exactly. The gate checks 4 of the 8 seeds of each control arm; any mismatch stops the experiment and invalidates the reuse of the other 4 seeds too** before
treatment results are read. The reuse of the other 4 seeds rests on an inference, not a check: it assumes nondeterminism
(if any) is not seed-specific, so four matching seeds per arm support matching on the rest. That assumption is stated, not
tested, and is a limit of the reuse. Three of them run first as a preflight, about 3.6 h:
the four reference seeds are drawn once, in a fixed order, from seeds 39 to 46 by `numpy.random.default_rng(20261227)`
(never chosen by outcome; clarified 2026-12-26 before the freeze: the call is `rng.choice(range 39 to 46, 4, replace=False)`, the method 6F stage 2 used, which gives 43, 40, 45, 41 in that order) and are the same four for S64, S128 and S128g; the preflight is the first seed of that
drawn order, run once for each of the three control arms, so the same seed serves all three arms, so a broken default
behaviour is found before 8 U2g runs are spent. The drawn seeds are written into the manifest, as in stage 2.

The twelve reference runs also carry the O4 reference (the 210 s cooldown and a new thermal state may move hours, so
the stored hours of 6F cannot stand in), and they carry the full diagnostics, which the stored controls lack.
Determinism means their trajectories equal the controls', so the diagnostics describe the controls' learning exactly
(provided the instrumentation is behaviour-neutral, which the same gate checks).

Seeds for the 20 runs: 39 to 46 for U2g; four of them (drawn) for each reference arm. Run order: preflight three, then
the remaining 17 in a random order drawn with the same generator, one at a time.

**Note, 2026-12-27 (lead and owner): sections 4 and 8 on run order.** Section 4 runs three preflight references and then
the other 17 cells in one random order. Section 8 requires the reference reruns to reproduce 6F before any treatment run.
Section 8 governs: all twelve reference reruns run first, in a random order among themselves, the gate is checked, and
then the eight U2g cells run in a random order. No separate preflight remains.

This confounds execution order with arm: machine state, thermal history and background load can differ between the two
blocks. It matters for timing (O4, hours), not for O3 interactions, which are deterministic given seed and code. U2g
timing set against the stored 6F controls is already a comparison across time. The analysis should therefore read U2g's
O4 as confounded with time, show the reference reruns' timing ratio to their 6F hours as the drift check, and draw no
timing conclusion that the drift could explain. That ratio comes from the first block only and cannot detect a change
during the second. The analysis script is not changed.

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
- KL: run only if stage 1's diagnostics (reference runs only; no stage 2 outcome is read) show S128's end-of-update KL above
  S64's by at least 25 percent. The end-of-update KL of an update is the approximate KL (the k3 estimate) after its last
  completed pass. Per reference run, take the median of that value over all updates of all lessons of the run; per arm,
  take the median of those per-run medians over its four reference runs. The trigger is S128's arm value at least 1.25
  times S64's. K is S64's arm value, frozen with the trigger decision at the end of the stage 1 analysis, before KL
  starts. 8 more runs.
- Not run in the core set: M512 (minibatch 512), E8 at 64 games, a 32-game dose arm `episodes_per_epoch 32,
  lr_lesson_decay 0.0025` (a package dose-response probe, about 5 h for 8 runs; informative for the roadmap but not a
  mechanism).

**Lead decision 2026-12-26: U2g-stale is adopted as a conditional stage 2 arm** (box below). It runs under the registered rule in the box below, written before stage 1 starts. Its code option is implemented, reviewed and gated like P1 and P2, and only if the trigger fires. It stays out of the 45-run budget.

> **Registered trigger rule for U2g-stale (fixed before stage 1 starts; never revised).**
>
> (a) **Contrast.** Per seed, g_s = log O3(S128g, seed s) - log O3(U2g, seed s), on the eight stage 1 seeds 39 to 46, with O3
> the restricted geometric-mean log interactions to the criterion at tau_3 = 4.75e7 exactly as section 5.1 defines it (the
> same contrast A of section 6). g_bar is the mean of the eight g_s.
> (b) **Effect-size threshold.** g_bar >= 0.45 (a ratio S128g / U2g of 1.57 or more).
> (c) **Uncertainty requirement.** The unadjusted two-sided 95 percent t interval on g_bar (7 df: g_bar +- 2.365 x SD(g_s) /
> sqrt(8)) has its lower bound above 0.
> (d) **Decision.** Launch U2g-stale (stage 2, 8 seeds 39 to 46) only if (b) and (c) both hold. Otherwise do not launch; the
> log records g_bar, its interval, which condition failed, and the sentence "freshness was not separated; the U2g result is
> the combined effect of update frequency and policy freshness".
> (e) **Timing.** Evaluated once, at the stage 1 analysis, with the frozen script, before any stage 2 outcome exists. The
> result is written to the log and never revised, by new data, new seeds or new diagnostics.
>
> *Why 0.45.* U2g-stale's contrast against U2g has 80 percent power only for an effect of about 0.45 (0.52 conservative) at
> n = 8. Freshness is at most the combined g (if the parts add), so a g below 0.45 cannot contain a freshness effect the arm
> can resolve; spending 8 runs (10.1 h expected, 15.4 h conservative) then buys an inconclusive answer by construction. 0.45 is
> also about 84 percent of the 0.538 gap, so a g that large would change the roadmap on its own (section 11).
>
> *What the threshold does to the chance the arm runs* (simulated, 200,000 draws of eight seeds, paired-difference SD
> 0.39 central, 0.45 conservative in brackets; "(c) only" is the lower-bound rule alone, which already requires g_bar above
> 2.365 x SD / sqrt(8) = 0.326, 0.376 conservative; "(b) and (c)" is this rule):
>
> | True combined g | (c) only | (b) and (c) |
> | --- | --- | --- |
> | 0 (no effect) | 0.03 (0.02) | 0.00 (0.00) |
> | 0.20 | 0.24 (0.19) | 0.03 (0.05) |
> | 0.25 | 0.35 (0.27) | 0.07 (0.09) |
> | 0.37 (a 70 to 30 split of the gap, section 7) | 0.64 (0.52) | 0.28 (0.29) |
> | 0.50 | 0.87 (0.77) | 0.63 (0.60) |
> | 0.538 (the whole gap) | 0.92 (0.82) | 0.73 (0.68) |
>
> The threshold is stricter than the lower-bound rule alone by design: at a true g of 0.37 the arm runs about 28 percent of the
> time instead of 64, and at 0.25 about 7 percent instead of 35. The price is that a real but moderate combined effect usually
> leaves freshness unseparated, which the log then says plainly. The lead may choose the lower-bound rule alone (which
> implies g_bar above 0.326) before stage 1 starts; after that the choice is closed.

**Cost note, 2026-12-28 (the registered rule above is unchanged).** Wherever this section gives 10.1 h expected and 15.4 h
conservative for 8 runs, the figures are superseded by 15.8 h and 21.0 h (measured U2g cost with the gate 4 overhead,
section 8: 8 x 1.538 x 1.249 + 0.47 = 15.8; 8 x 1.923 x 1.332 + 0.47 = 21.0).

**Conditional arm U2g-stale (not in the 45-run budget).**

> **U2g-stale (8 runs, conditional).** Same as U2g (`episodes_per_epoch 64`, `lr_lesson_decay 0.010`, two updates per judged
> iteration, judged once per 128 games) except that both 64-game rounds are collected before either update, under the
> policy that opened the iteration; the optimizer then updates twice, once on each batch. Freshness is held at S128's
> (collection under one policy); frequency, update batch and steps per update stay at U2g's. It needs a third default-off
> code option (for example `RLConfig.collect_before_update`, default false), a numbered plan under the planning gate,
> its own test that the default is byte-identical, and a review of the second update's old log-probabilities (they must
> come from the collecting policy, so the clipping ratio is meaningful).
>
> Cost at the design's unit: 8 runs x 1.2 h = 9.6 h plus cooldown 8 x 0.0583 = 0.47 h = 10.1 h expected (10.07 before
> rounding); conservative 8 x 1.7 = 13.6 h, x 1.1 = 14.96 h, plus 0.47 h = 15.4 h. Screening would then be 53 runs:
> 63.6 + 10.1 = 73.7 h expected and 95.2 + 15.4 = 110.6 h conservative in training hours plus cooldown, or about 79.0 h and
> 115.9 h wall clock with 0.1 h setup per run (68.1 + 10.1 + 0.8 and 99.7 + 15.4 + 0.8). Stage elapsed ceilings would
> change accordingly (1.2 times the conservative total).
> *Superseded 2026-12-28:* 8 runs cost 15.8 h expected and 21.0 h conservative, and 53 runs are 81.9 + 15.8 = 97.7 h and
> 117.8 + 21.0 = 138.8 h, or 103.0 h and 144.1 h wall clock (+ 53 x 0.1). The 1.2 rule for ceilings no longer holds (section 8).
>
> **Decision (lead decision 2026-12-26): stage 2, conditional, not stage 1; trigger as above.** Reasons: (1) stage 1's contrast A is only worth
> splitting if it shows a large combined effect (conditions (b) and (c) of the registered trigger rule); if g is near zero or moderate, there is nothing to split and the 10.1 h are saved. (2) It needs a third code option that
> would delay the stage 1 gate and the preflight, and stage 1 is the priority (section 8). (3) Stage 1's diagnostics
> (per-round KL and clip fraction in U2g, section 5) say whether the second round is measurably fresher in the sense that
> matters (smaller drift), which tells the lead whether the split is plausible. If the lead wants the owner's
> factor-separation request met inside stage 1, the price is the arithmetic above and a later stage 1 start. The
> alternative of leaving it out entirely is allowed, in which case every U2g-against-S128g result is reported as the
> combined effect of frequency and freshness and the write-up says freshness was not separated.

**The case for U2g-stale (written for the owner; lead decision 2026-12-26 stands, with the limits below).**

*1. The question only this arm asks.* U2g against S128g moves update frequency and policy freshness together. No other
arm separates them. U2g-stale collects both 64-game rounds under one policy and then updates twice, so against U2g it
changes freshness at fixed frequency, batch and steps, and against S128g it changes frequency and update batch at
(nearly) fixed collection freshness. Nothing else in the design can say which of the two the combined effect g belongs to.

*2. Expected information gain.* It only runs if stage 1's g interval has a lower bound above 0. If g is large, the arm
splits it: g = [S128g against U2g-stale, frequency side] + [U2g-stale against U2g, freshness side]. If g is small or
indeterminate, it does not run and nothing is spent. Precision of the freshness contrast (U2g against U2g-stale) at n = 8:
two new arms are close to unpaired, so the paired-difference SD on O3 is about 0.39 (central, sqrt(2) x the pooled
single-arm SD of 0.278) and 0.45 (conservative). The unadjusted 95 percent half-width is 2.365 x 0.39 / 2.828 = 0.326
(0.376 conservative). The smallest freshness effect with 80 percent power at alpha 0.05 is 0.451 on the log scale
(ratio 1.57), 0.52 conservative. That is about the whole 0.538 gap, so a freshness effect that is only part of g is
mostly undetectable: if freshness were all of a g of 0.37, power would be 0.64 (0.52 conservative); at 0.20 it would be
0.24 (0.19). **Eight seeds are enough to see only a dominant freshness effect.** Detecting 0.35 needs 12 seeds (16
conservative); 0.25 needs 22 (28); 0.16 (about 30 percent of the gap) needs 49 (65). A report from 8 seeds can therefore
show "freshness is large" or "freshness is not large, but unresolved", not an estimate of a modest share.
The frequency-side contrast (against S128g) has the same precision and the same limit.

*3. Cost.* 8 runs: 15.8 h expected and 21.0 h conservative, about 16.6 h and 21.8 h of wall clock with
setup (0.1 h a run) (was 10.1 and 15.4, about 11 and 16, before the measured overhead). Engineering for the third default-off option (collect both rounds, then update twice, with the
second update's old log-probabilities taken from the collecting policy): about 2 to 3 lane-days by analogy to P1 (about 1 day to
implement, 0.5 day for tests, docs and changelog, 0.5 day for independent review, 0.25 to 0.5 day for the byte-identical
default gate). This is an estimate, not a measurement, and it is spent only if the trigger fires.

*4. Remaining confounds, and the plain answer.* (a) The second update is off-policy: its data was collected under the
policy before the first update, so PPO's importance ratio starts away from 1 and the clipping, KL and value fit behave
differently from U2g's on-policy second update. That difference is part of what "stale" means, but it is not separable
from freshness: the arm measures freshness together with the off-policy correction it forces. (b) Its step count matches
U2g's (260 per 64-game update, 520 per judged iteration), so intensity is held, but the second update's gradient is
computed on data one update old, so the effective progress per step may differ. (c) The collection batch is 128 games
(S128's), not U2g's 64, so the rollout batch per collection and the advantage normalisation of the two arms differ in
which games share a normalisation (per 64-game update batch in both, by design; to be checked in the code). (d) Update
frequency still moves with the update batch (64) and steps per update; those cannot be separated by any arm. (e) One
learner, one curriculum, 8 seeds. **Plain answer:** it separates update frequency from policy freshness partly, not
cleanly, and only under three assumptions: that the second update's staleness (one update, 260 steps) is the freshness
difference the question is about; that the off-policy ratio behaviour is counted as part of staleness, not as a separate
factor; and that an effect at least as large as about 0.45 is what matters, since 8 seeds cannot see a smaller one.
For a modest effect it returns an inconclusive estimate.

*5. Alternatives if that is not enough.* (i) Extend the freshness contrast to 12 seeds with four unused seeds (67 to 70; 39 to 46, 47 to 54 and 55 to 66 are taken), running both U2g
and U2g-stale there: 8 more runs, 8 x 1.2 + 8 x 0.0583 = 10.1 h expected and 15.4 h conservative on top of the 8 runs above (20.2 and
30.8 h in all; superseded 2026-12-28: 15.8 and 21.0 h more, 31.6 and 42.0 h in all). It detects 0.35 (0.45 conservative SD needs 16 seeds), not smaller. (ii) A deterministic, lower-noise
diagnostic only: use stage 1's per-round diagnostics of U2g (KL, clip fraction and value fit of round 2 against round 1,
section 5.2) as the freshness evidence, at no run cost; it is descriptive, not a contrast, and cannot give an effect on O3.
(iii) A freshness-held-fixed design with varying update count (S128 collection with 1, 2 and 4 sequential updates on
sub-batches of 128, 64 and 32 games): three arms, 8 seeds each, 24 runs, about 24 x 1.2 + 24 x 0.0583 = 30.2 h expected
(the 4-update arm is more costly and unmeasured), plus a second code option and about 3 lane-days. It separates frequency
from freshness more cleanly, at three times the cost and the same precision limit. (iv) Report g as the combined effect
and say freshness was not separated (no cost; the stated fallback). The lead decision is to run U2g-stale on the trigger and
accept its limits; the cost of alternative (iii) is for the owner's information.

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

Defined exactly as in 6F (EXP6F_STAGE2_FROZEN_PLAN.md), restated for arms with two updates per iteration. This section
has two parts that never mix: registered outcomes, which carry the verdicts (5.1), and exploratory mechanism analyses,
which only describe (5.2).

> **Registered and exploratory are separate, and the second can never change the first.** The registered outcomes
> (O1 to O4, the contrasts and Holm families of section 6, the reading rule, the promotion rule and the decision rules of
> section 11) are fixed before the first treatment run and produce the category labels and verdicts. The mechanism
> diagnostics, the learning-rate exposure comparison and the cadence decomposition (5.2) are exploratory: they explain
> and suggest, are reported in their own tables with no p values and no category labels, and **cannot change, overturn,
> rescue or add to a registered verdict**, whatever they show. A pattern seen only in 5.2 becomes a hypothesis for stage
> 3 or a later experiment, nothing more.

### 5.1 Registered outcomes (primary and secondary)

- **O1** solo wins of 75 tournament games at the stopped champion. Margin 5 wins.
- **O2** updates (not judged iterations) to the criterion: for U2g, 2 times the judged iterations. The judged iteration
  count is reported beside it. Margin 250 updates.
- **O3 (primary)** learner interactions (summed learner decisions of the training games) to the criterion, as a
  restricted geometric mean at the fixed horizon tau_3 = 4.75e7, paired by seed on the log scale. Margin: a ratio of 1.25
  (log 0.223). Sensitivity horizon 4.7962e7 as in 6F. A run that reaches the scientific cap, or is ended by the
  stall rule, without the criterion takes tau_3 as its capped value with event 0 (section 8a; the stage 2 rule of 6F,
  EXP6F_STAGE2_FROZEN_PLAN.md, section "Outcomes, horizons, censoring"). A run stopped by the 10 h safety stop is
  not censored.
- **O4** training hours to the criterion at tau_4 = 1.72 h (sensitivity 1.8195 h), with the sleep tool and the drift
  adjustment from stage 2 (a ratio from the reference reruns). The 210 s cooldown sits between runs and is outside the
  run's clock; thermal holds are recorded separately and are not stopping criteria (section 8). Time-based, so
  sensitive to other load on the machine: the concurrency rule and sensitivity analysis of section 8 apply. Margin 1.25.
  It is quantity 1 of section 5.3 (instrumented for the 6G runs) and is reported as potentially distorted by
  measurement overhead.
- **O1 guard, every arm:** O1 at stop is reported for every arm, not only EV, so a faster declaration on a weaker learner is visible.
- **Other secondary, all descriptive:** validation share of time (especially EV), per-game gradient step counts beside O2, forced promotions a run, confirmation attempts a lesson, looks per million interactions, learning rate at promotion per game.
- Counts of wins, updates and interactions (O1 to O3) do not depend on what else runs on the machine; O4 does (section 8).

### 5.2 Exploratory mechanism analyses (descriptive, no tests, no verdicts)

**Diagnostics level: every 6G run sets `RLConfig.instrument = "mechanism"` (lead decision 2026-12-26, amended from "full" after the diagnostics extension's review: "full" records none of the importance-ratio, effective-sample-size, update-cosine or optimiser-step columns). The freeze waits for that extension to merge and for its overhead to be re-measured on a quiet machine.** Overhead was measured
on seven interleaved repetitions, median seconds per iteration: basic 1.019 times, full 0.994 times, with a spread of
about 20 percent between repetitions. Both differences are far inside the spread, so overhead does not separate the
levels and is no reason to choose the lesser one. These measurements are for basic and full only; the mechanism level is
not yet measured (its quiet-machine, per-arm measurement is a freeze gate, section 8). Mechanism, a superset of full, is the
chosen level because the owner asked for optimisation diagnostics and full's extra fields bear directly on the epochs arms (E2, E8) and on policy freshness: entropy before and after the update,
KL after each pass, and explained variance after the update. One level on every run (references and treatments) keeps
runs comparable; a mixed level would make O4 comparisons and behaviour-neutrality checks depend on the level. The 10
percent instrumentation allowance in section 8 is superseded for stage 1 by the gate 4 result (section 9): the measured
overhead is 21 to 25 percent; the stage 1 figures are recomputed in sections 8 and 9.

**Per-round diagnostics.** With `updates_per_iteration = 2` the diagnostics are recorded per round as implemented (the
engineering lane decides the column scheme; the analysis reads the implemented scheme and does not assume one). The
analyses that need rounds (the first against the second round of U2g, and U2g-stale if run) cannot be done if the
implemented scheme blends the rounds; section 10, risk 10, makes that a pre-freeze check.

| Diagnostic or record | Source | Mechanism analysis it feeds |
| --- | --- | --- |
| Clip fraction, approximate KL at the end of the update (`extra_diag_*` columns) | `RLConfig.instrument` (basic fields) | Update geometry and drift (mechanism 5); S128 against S64 drift; the KL threshold K; freshness (U2g round 2 against round 1; U2g-stale if run); E2 and E8 dose response |
| Explained variance of the value function before the update | basic fields | Whether larger batches fit the value function better per update; freshness (value fit on the second round) |
| Gradient norm before clipping, global and per layer; share of steps clipped at `max_grad_norm 5.0` | basic fields | Gradient noise and batch size (rows per update); whether extra steps (E8) are wasted |
| Step norm, step-to-weight ratio, Adam sqrt second moment | basic fields | Update geometry; learning-rate exposure per step (below) |
| Applied learning rate | basic fields | Learning-rate exposure (below) |
| `promotions.csv` per lesson (iterations and games before the first candidate window, iterations and games in the gate, confirmation attempts, forced promotions) and the lesson-phase label from the run logs | curriculum records | Cadence decomposition (section 1.2 split, every arm); promotion-window effects; patience; where U2g, EV and P gain or lose games |
| Entropy before and after the update (full level) | full | Epochs arms: does a longer update (E8) collapse entropy faster, a shorter one (E2) leave it; entropy drop per update at 128 against 64 games; freshness (entropy drop in round 2 against round 1 of U2g) |
| KL after each pass (full level) | full | Epochs arms: where in the passes drift grows, so whether passes 5 to 8 of E8 add drift or are clipped away, and whether passes 3 to 4 of S128 do; the KL arm's stop point; freshness (round 2's KL path) |
| Explained variance after the update (full level) | full | Epochs arms: value fit gained per extra epoch (E2, S128, E8); freshness (value fit after an update on fresher or staler data) |
| Learning rows (iterations, games, learner decisions, validation win rate) | standard run folder | Steps and games per iteration for the intensity and step counts; looks per million interactions |

With the full level, no extra field is promised beyond those above.

**Diagnostics inventory (checked against `hunger_games/training/ppo.py`, `hunger_games/training/reinforce.py` and
`tests/test_instrumentation.py` in main; a column is "available" only if the test or the code writes it at
`instrument = "full"`).**

*Group A. Available now at `instrument = "full"`.*

| Quantity | Columns (as written) | Contrast or question it informs | Note |
| --- | --- | --- | --- |
| PPO clip fraction | `extra_diag_clip_fraction` | Drift per update: S128 against S64; E2 and E8; U2g round 2 against round 1 | Share of rows whose ratio fell outside the clip range, over all passes |
| Approximate KL | `extra_diag_approx_kl` (mean over passes), `extra_diag_kl_by_pass` (one value per completed pass) | Drift and where in the passes it grows: E2 against S128 against E8; the KL trigger and K; U2g rounds | The end-of-update KL of section 4 is the last entry of `extra_diag_kl_by_pass` |
| Gradient magnitude, global and per layer | `extra_diag_grad_norm_policy_mean`, `_max`, `_layer0` and the other layers; `extra_diag_grad_norm_value_*`; `extra_diag_grad_clipped_share_policy` | Gradient noise and batch size; whether E8's extra steps are clipped away | Before clipping |
| Update size | `extra_diag_step_norm_policy`, `extra_diag_step_ratio_policy`, per layer `extra_diag_step_ratio_policy_layer*`, `extra_diag_adam_sqrt_v_*` | Update geometry; learning-rate exposure per step | |
| Applied learning rate | `extra_diag_lr_policy`, `extra_diag_lr_value` | Learning-rate exposure (section 5.2) | |
| Critic explained variance | `extra_diag_explained_variance` (basic), `extra_diag_explained_variance_after` (full) | Value fit per extra epoch (E2, S128, E8); freshness | The first is computed from the critic's predictions as the passes run; confirm in `ppo.py` whether it is the pre-update critic before reading it as "before" |
| Entropy | `extra_diag_entropy_before`, `extra_diag_entropy_after` (full only) | Epochs arms (entropy loss per update); freshness | |

*Group B. Requires additional implementation (not in main).*

| Quantity | Contrast or question it informs | Effort (estimate, not measured) | Before freeze, as a default-off, behaviour-neutral extension? |
| --- | --- | --- | --- |
| Importance-ratio distribution (mean, spread, tail quantiles, fraction outside the clip range per pass) | Off-policy behaviour of U2g-stale's second update; E8's later passes; S128 against S64 | 0.5 lane-day (the ratio is already computed in the pass loop; summarise and record) | Yes: read-only, a new level or flag, golden hashes unchanged |
| Effective sample size of the importance weights, (sum w)^2 / sum w^2 | Same as above; how much of the batch is still informative on later passes | 0.25 lane-day on top of the ratio summary | Yes, same extension |
| Gradient alignment: cosine between successive updates | Whether the steps of E8 or S128 agree or oscillate; update geometry | 1 lane-day (store the previous update's step) | Yes, read-only, but adds memory and a vector per update |
| Cosine between the two rounds of U2g (and of U2g-stale) | Freshness: does round 2 push the same way as round 1 | 0.5 lane-day beyond the previous row, and needs the per-round scheme | Yes, if the per-round diagnostics exist |
| Cosine between minibatch gradients (noise proxy) | Gradient noise against batch size (S64 against S128) | 1 to 1.5 lane-days (extra backward passes; values unchanged, time rises) | Possible but not behaviour-neutral in time; recommend deferring |

Not promised and not planned: gradient-noise scale, effective rank, phase timers. If the Group B extension is added
before freeze it is one extra default-off level, used on every 6G run so runs stay comparable; if it is not ready, the
analyses in its rows are dropped, not approximated from Group A.

Earlier note, kept for the record: not available and not promised: gradient-noise scale, effective rank, update cosine, phase timers. (Amended 2026-12-26: update cosines, importance-ratio summaries pooled over passes and at the end of the update, effective sample size and optimiser-step counters are now provided at `instrument = "mechanism"`; the cosines and the round cosine are exploratory diagnostics. Gradient-noise scale, effective rank and phase timers remain unavailable.)

**Learning-rate exposure, measured per arm.** Exposure is the amount of learning rate an arm has received, so arms with
different clocks can be compared. For each run, at each of three horizons (the end of each lesson; the criterion; a
common horizon of 4.75e7 learner interactions) compute from the learning rows and the applied-learning-rate diagnostic:
(a) exposure per optimizer step, the sum over all optimizer steps of the learning rate applied at that step, which is
the sum over iterations of (learning rate of the iteration) x (steps in the iteration, from the realised step count where
the diagnostics give it, else `update_epochs x ceil(rows / minibatch_size)` per update, times updates per iteration);
(b) exposure per training game, the sum over iterations of (learning rate of the iteration) x (games in the iteration),
which for a constant-within-iteration schedule is the integral of the learning rate over games; (c) the same two sums
divided by the number of steps and of games, the mean learning rate per step and per game. Reported as ratios to S64's
value at the same lesson or horizon. By design U2g, S128g and S64 have equal exposure per game and per step (0.010 per 128
games, 0.005 per 64 games); S128 has half the exposure per game; E2, E8 and KL change exposure per step through the step
count while leaving the per-iteration schedule at 0.005. The comparison is descriptive: it can say that an arm that
learned faster or slower also had more or less exposure, not that exposure is the cause.

**Labels.** Every analysis in this section, and every Group A and Group B diagnostic, is exploratory unless it is prospectively
registered before freeze. Recommended for registration as **descriptive secondary outcomes** (reported with the registered
tables, no tests, no verdict force): (1) per-round end-of-update KL and clip fraction for U2g, so the freshness reading
has a pre-stated measure; (2) end-of-update KL for the S64 and S128 reference runs, which the KL trigger already reads;
(3) entropy before and after and explained variance after, per update, for E2, S128 and E8, because the epochs contrast
is otherwise read without any measure of what the extra steps did; (4) clipped-gradient share. Everything else (gradient
magnitude by layer, step ratios, Adam scale, ratio summaries, ESS, cosines, learning-rate exposure, cadence decomposition)
stays exploratory. Registering a diagnostic fixes what is computed and how it is summarised; it does not make it a test.

**Cadence decomposition.** The section 1.2 split (games and iterations before the first candidate window, in the gate,
confirmation attempts) is computed for every arm from the promotion records. It describes where the extra games go for
each treatment and is read next to the registered O3 contrasts; it is never a test and never adjusts them.

**Summaries.** By arm, by phase and by lesson, on the reference runs and every treatment run. A diagnostic that differs
between S64 and S128 but does not move with an intervention is reported as a correlate, not a cause (section 6).

### 5.3 Time and efficiency: five quantities, kept apart (amendment of 2026-12-28, before the freeze)

The owner's decision of 2026-12-28: keep the full mechanism diagnostics, report O4 as potentially distorted by
measurement overhead, and run a separate diagnostics-off timing benchmark (section 9). Five different things could be
called "efficiency". Every statement about speed or efficiency in a 6G report names which one it means.

| # | Quantity | Definition | Source | Affected by the diagnostics? |
| --- | --- | --- | --- | --- |
| 1 | **Observed instrumented training time to criterion** | O4 as measured: summed training seconds of a 6G run up to the criterion, at level mechanism, sleep-corrected. `efficiency.csv` has a value only for runs that reached the criterion, and does not cap it (the registered O4 contrasts and arm table cap at tau_4) | 6G runs | Yes. Reported as potentially distorted by measurement overhead |
| 2 | **Uninstrumented iteration throughput** | Seconds per judged iteration (and learner interactions per second) at level off, for a stated arm and lesson | The timing benchmark, gate 4's level-off runs, stored 6F rows | No: measured directly with the diagnostics off |
| 3 | **Estimated uninstrumented computational efficiency** | For each 6G run that reached the criterion, its quantity 1 divided by its arm's ratio of level-mechanism to level-off seconds | A model, not a measurement | Removed only as far as the assumptions below hold |
| 4 | **Optimiser-update efficiency** | PPO updates to criterion (O2) and policy optimiser (minibatch) steps to criterion | Counts in the learning rows | No: counts do not depend on the clock |
| 5 | **Sample efficiency** | Learner interactions to criterion (O3, the registered primary outcome) | Counts in the learning rows | No |

**Assumptions of quantity 3 (it is always labelled "estimate").** (a) An arm's overhead ratio is the same in every
lesson; it was measured only on the first 60 iterations of seed 43 (gate 4), and no later lesson has been measured.
(b) The trajectory is the same with diagnostics on or off (checked for 60 iterations, not for a whole run). (c) The
ratio does not depend on the machine's load or thermal regime. Its range comes from the 95% interval of the ratio (S64
1.125 to 1.296, S128 1.179 to 1.258, S128g 1.150 to 1.357, U2g 1.165 to 1.332) and carries no other uncertainty. The
quantity is reported per run and per arm, with no test, no category label and no contrast verdict.

**What the timing benchmark does and does not show.** A short benchmark measures throughput (quantity 2) only. It does
not establish uninstrumented time to criterion across a whole training trajectory: that depends on how long the run
spends in each lesson and on how game length changes as the policy learns. Only a level-off replay of the same
trajectory would measure it (section 9, "Timing benchmark").

**O4 compares across diagnostic levels.** The stored 6F controls of contrasts A (S128g) and B (S64) were recorded at
level off; the new U2g runs are instrumented. The unadjusted O4 contrasts therefore carry the whole overhead, against
U2g in both. They are reported with that sentence beside them. The drift-adjusted O4 multiplies the stored hours by one
ratio pooled over the twelve reference reruns, which now contains instrumentation overhead as well as machine drift.
It does not remove differences in overhead between arms. The registered drift-ratio rules (section 6) are applied as
written; a ratio inside or outside their ranges no longer says by itself whether the machine drifted.

**Claims that are not allowed.** No report says the arms are equally fast, or equally costly to instrument, or that
they differ, unless the interval quoted supports that statement; an interval that spans no difference is
"inconclusive", never "equal". No equivalence test is registered. On overhead, the gate 4 data show neither that the
four arms differ nor that they agree within 2%, and that uncertainty is carried into quantity 3.

The analysis script writes quantities 1 and 3 to 5 per run to `efficiency.csv` (quantity 2 comes from the timing
benchmark).

## 6. Statistics

**Unit and method.** The seed is the unit; paired t on the eight seed differences (7 df) of log restricted values, as in 6F
stage 2, with the exact sign-flip test and a seed-resampling bootstrap-t as checks. Ratios are exp of the log
estimates. The script is a copy of the stage 2 analysis with the contrasts below, written, tested, hashed and frozen
before the first treatment run, run once with the registered command.

**Labels.** Stages 1 and 2 are **exploratory screening**. The question was selected after seeing stage 1 and 2 results at
these seeds, so no contrast here is confirmatory; the controls were registered and are reused, but the new arms' contrasts
are hypothesis-generating. Stage 3 on fresh seeds is the confirmatory step. Stages 1 and 2 produce **screening labels** (the 6F category labels, the reading-rule label, the promotion decision), not verdicts; wherever this page says "verdict" for a screening result it means a registered screening label, and only stage 3 can confirm. Intervals are unadjusted unless labelled
Bonferroni; they are reported together with Holm p values as in 6F.

**Stage 1 family (two contrasts, O3 primary, Holm over two).**
- A: U2g against S128g (the combined effect of update frequency and policy freshness, with the update batch and steps per update that come with them; section 3a). Reported as g = log(S128g / U2g), so a positive g means that this combination costs.
- B: U2g against S64 (cadence bundle). Reported as j = log(U2g / S64).
- Per seed, g + j = log(S128g / S64), so the two contrasts are two parts of the stage 2 secondary contrast (observed
  0.538, interval 0.32 to 0.75). The estimates are negatively correlated; the interval for j is computed from the per-seed
  values of log(U2g/S64), not from g.
- O1, O2 (updates), O4 for the same two contrasts: descriptive, in a table, with unadjusted intervals and the 6F
  category labels.
- **Reading rule (one quantity, written now).** The share of the S64-to-S128g gap that U2g closes, defined as a ratio of
  means: c = g_bar / (g_bar + j_bar), where g_bar and j_bar are the means over the eight seeds of g and j (so the
  denominator is the mean of log(S128g / S64), the 0.538 gap). The interval is a seed bootstrap (resample the eight seeds,
  recompute g_bar, j_bar and c each time, percentile interval), with the per-seed values of g and j shown. A bootstrap
  draw whose g_bar + j_bar is at or below zero is counted and reported, and if more than 5 percent of draws are such,
  c is not read. Pole 1 (update frequency and policy freshness together) is c = 1 (U2g at S64's level); pole 2 (cadence
  bundle) is c = 0 (U2g at S128g's level). Labels, applied to the interval [lo, hi]: **"frequency-dominant"** (frequency
  and freshness together) if lo is at least 0.5; **"cadence-dominant"** if hi is at most 0.5; **"mixed"** if the
  interval contains 0.5 and excludes both 0 and 1; otherwise **"indeterminate"** (the interval contains 0 or 1 and 0.5).
  Because g and j share U2g's noise with opposite sign, g and j are reported but are not read separately. If the
  S128g-S64 gap is near zero in mean, c is unstable, and the per-seed table is part of the result. An indeterminate
  reading is a result.

- **Reading rule for U2g-stale (if it runs).** The analysis must document, wherever its result appears, that U2g-stale cannot
  completely separate policy freshness from PPO's treatment of experience collected under an earlier policy: its second update
  is off-policy, so the importance ratio and the clip act on data one update old, and that treatment is part of the
  contrast. The contrast against U2g is therefore "freshness together with off-policy handling", not freshness alone. An
  inconclusive result at eight seeds (the smallest effect resolvable is about 0.45, section 4) is not evidence that
  freshness is irrelevant, and must not be written as such. Its contrasts are descriptive and outside Holm (section 6, stage 2).

**Stage 2 family (three contrasts, O3 primary, Holm over three).** E2, E8 and EV, each against the S128 control. P is one
run against one control run and is a description. KL, if run, joins the family (Holm over four). The size of the family (three or four) is fixed at the start of stage 2,
from stage 1 diagnostics alone (the KL trigger below reads no stage 2 outcome), and is written in the log before the
first stage 2 run. U2g-stale, if it fires, is outside the family: its contrasts (against U2g and against S128g) are
descriptive, are never adjusted by or added to Holm, and carry a winner's-curse warning because the arm exists only
because stage 1's g was large (the trigger selects on g, so contrasts that involve g are biased toward larger effects). Equivalence is not attainable at 8 seeds on O3 or O4 (the half-width exceeds the margin, section 7), so
the category labels 4a (inconclusive) and 3 (harm or benefit established) are the likely outcomes; category 5 is possible
on O1 only.

**Multiplicity across stages.** The stage 1 and stage 2 families are not jointly adjusted; they are screening and stage 3 confirms. A screening null at n = 8 is weak: around the observed estimate (not around zero), the unadjusted 95 percent half-width on O3 is about 0.33 to 0.38 on the log scale (central and conservative SD, section 7), and for a Holm family of four the half-width is about 0.46 to 0.53 (t = 3.335 against 2.365 unadjusted, 1.410 times wider; section 7). A null excludes only effects that are further than that from the observed estimate; it does not exclude effects around zero, and it does not exclude the 0.25 margin-sized effects that matter here.

**Closure.** For an arm A in stage 2 the share of the S128-to-S64 gap it closes is (log S128 - log A) / (log S128 - log
S64), computed per seed; a seed-resampling bootstrap interval is reported and is descriptive. At 8 seeds it is wide.

**Promotion to stage 3 (exploratory rule, to be applied by the lead, recorded in the log).** An arm is promoted if its O3
point estimate closes at least 40 percent of the gap (log 0.20 or more in the direction of S64) or its unadjusted
interval excludes zero in that direction. If more than two arms are promoted, the two with the largest O3 closure share (point estimate, as defined above) go
forward; a tie within 0.05 in closure share is broken by the number of the eight seeds on which the arm is faster than
its control, then by the lower expected hours per run. This is a sensitivity-oriented rule for screening, not a test; its false-
positive rate is high by design, and stage 3 is where the false positives are removed.

**Diagnostic reading (exploratory, section 5.2).** Predictions in section 3 are checked qualitatively against the diagnostics, and this reading cannot change any verdict above. A diagnostic that
differs between S64 and S128 but does not change with the intervention (for example KL differs but E2 and KL leave O3
unchanged) is reported as such: a correlate, not a cause.

**Determinism and drift.** The determinism gate is a stop rule. The O4 drift ratio is the median of the reference
rerun hours over their stored hours (stage 2's was 0.987, four pairs, 0.92 to 1.06; a ratio from four pairs is imprecise, and is reported with its range and not as a point correction); it may move because of the cooldown,
and a ratio outside 0.85 to 1.15 means O4 is secondary only.

**Amendment (lead, 2026-12-28, before the freeze and before any 6G result): drift and diagnostic level.** The twelve
reference reruns run at level mechanism and their stored twins ran at level off, so the registered drift ratio now
measures instrumentation overhead and machine drift together. With the gate 4 overhead (21 to 25 percent) it is
expected near 1.2, outside 0.85 to 1.15. The registered rules are not changed: if the ratio falls outside 0.85 to 1.15,
O4 is secondary only, which agrees with the owner's decision of 2026-12-28 to report O4 as potentially distorted by
measurement overhead; the stage 2 extra-reference trigger (0.9 to 1.1) is restated at the stage 2 freeze, before stage 2
results exist. In addition, the frozen script reports, descriptively and driving no rule, the median of each pair's
ratio divided by its arm's gate 4 overhead, as the closest available estimate of drift alone (early-lesson overhead,
assumed constant). For the O4 contrasts the same applies: U2g runs at level mechanism and the stored S64 and S128g
controls ran at level off, so the unadjusted O4 contrasts carry the whole overhead against U2g. The drift-adjusted O4
contrasts (stored hours scaled by the drift ratio, which now includes the overhead) and the labelled estimate of
section 5.3 are the closer same-condition readings. Neither is a measured uninstrumented time to criterion, and no
equality or difference is claimed beyond what the intervals show.

### Analysis script specification (frozen at freeze)

**Amendment (lead, 2026-12-26, before any freeze or result).** The statistical review of the stage 1 script found that this specification lists stage 2 outputs (the stage 2 family table, closure shares, the promotion decision and the U2g-stale contrasts) that cannot be computed before stage 2 exists. The stage 1 freeze therefore covers a stage 1 script only (`analyses/scripts/exp6g/analysis.py`); a separate stage 2 script is written to this specification, independently reviewed and frozen with its hashes before stage 2 launches. Stopping events and missing outcomes follow section 8a. The script discloses that capped runs enter at the cap with no event (the 6F stage 2 rule: an early stop counts as a failure at the cap, not a censoring-adjusted mean) and that sensitivity horizons use min(raw, cap).

- **Inputs.** The stage manifests as run (flags as run); every run folder's learning rows, `config.json`,
  `promotions/promotions.csv` and the diagnostics columns; the stored 6F `runs.csv` files for S64, S128 and S128g at
  seeds 39 to 46; the gate comparison files; the run log with cooldown, thermal-hold and heavy-work overlap records
  (section 8); and the drawn-seed record.
- **Per-round diagnostics column check.** Before any analysis, the script reads the implemented `extra_diag_*` column
  scheme, checks that a `updates_per_iteration = 2` run has distinct per-round values (not blended), and refuses to run
  the freshness analysis (first against second round) if it does not; it prints the column list it found. Everything
  registered runs without the per-round columns.
- **Outputs.** (1) Registered: the stage 1 family table (g, j, Holm p values, unadjusted intervals, 6F category labels),
  the c reading with its label and the count of discarded bootstrap draws, the stage 2 family table with the family size
  as fixed at stage 2 start, the closure shares and the promotion decision, O1 to O4 per arm, the gate comparison, the
  O4 drift ratio with its range, and the O4 concurrency sensitivity table. (2) Exploratory, in separate files and tables
  with no p values and no labels: diagnostics by arm, phase and lesson, learning-rate exposure (section 5.2), the
  cadence decomposition, and U2g-stale's descriptive contrasts if it ran.
- **Freeze.** The script's hash, the manifests' hashes and the registered command are recorded at freeze and not changed
  afterwards; it is run once with the registered command, and a changed script is a new, labelled analysis.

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
at n = 8; 2.201 / 3.464 = 0.635 at n = 12; 2.131 / 4 = 0.533 at n = 16. With the Holm-sized level (smallest Holm step for a
family of four, two-sided alpha 0.0125) the 7 df quantile is t = 3.335 (not 3.499, which is the alpha 0.01 quantile), so
the factor at n = 8 is 3.335 / 2.828 = 1.179, which is 3.335 / 2.365 = 1.410 times the unadjusted half-width. Half-widths
on O3 (SD 0.39 central, 0.45 conservative): unadjusted 0.836 x 0.39 = 0.326 and 0.836 x 0.45 = 0.376; Holm-4 1.179 x 0.39 =
0.460 and 1.179 x 0.45 = 0.531 (checked with scipy; the power figures below at alpha 0.0125 already used the correct quantile).

| Outcome (margin) | Half-width n = 8, central / conservative | n = 12 | Smallest effect with 80 percent power, alpha 0.05, n = 8 / 12 (central SD) | Same at alpha 0.025 (family of two) |
| --- | --- | --- | --- | --- |
| O3 (log 0.223) | 0.326 / 0.376 (1.46 and 1.69 times the margin) | 0.248 / 0.286 | 0.451 / 0.347 | 0.522 / 0.393 |
| O4 (log 0.223) | 0.376 / 0.426 | 0.286 / 0.324 | 0.520 / 0.400 | 0.603 / 0.454 |
| O1 (5 wins) | 3.85 / 4.93 | 2.92 / 3.75 | 5.3 / 4.1 | 6.2 / 4.6 |
| O2 (250 updates) | 513 / 702 | 390 / 534 | 710 / 546 | 822 / 619 |

(The minimum detectable effects come from the non-central t distribution, computed for this page; an effect at that size
has a 0.80 chance of an unadjusted interval that excludes zero.)

**Power at O3, central SD 0.39, at n = 8 (conservative SD 0.45 in brackets):** an effect equal to the whole gap (0.538 observed, computed here at the rounded 0.50):
0.87 (0.77) at alpha 0.05; 0.76 (0.63) at 0.025; 0.63 (0.48) at 0.0125. An effect of half the gap (0.25): 0.35 (0.27),
0.23 (0.17), 0.14 (0.11). An effect of 0.15: 0.16 (0.13), 0.09, 0.05. At n = 12: whole gap 0.98 (0.94), 0.95 (0.88),
0.90 (0.79); half the gap 0.53 (0.42), 0.39 (0.30), 0.28 (0.20).

**Seeds needed for 80 percent power, O3, alpha 0.05 (0.025):** an effect of 0.50: 7 (9) seeds, conservative 9 (11); of
0.35: 12 (15), conservative 16 (19); of 0.25: 22 (26), conservative 28 (34). A half-width at or inside the margin (0.223)
needs 15 seeds at SD 0.39 and 19 at SD 0.45.

**What this means.**
- Stage 1 (n = 8) can find a dominant combined update-frequency-and-freshness or cadence effect (g or j of 0.4 to 0.5), with power 0.70 (g = 0.40) to 0.87
  (0.50) at alpha 0.05 and 0.55 to 0.76 at 0.025. If section 1.2 is right and the split is roughly 70 to 30, g is about 0.37 and j about
  0.17: g is detected with probability 0.64 at alpha 0.05 (0.49 at 0.025; 0.52 and 0.37 at SD 0.45) and j is not (power below 0.2).
- No stage 1 or stage 2 contrast can show an effect smaller than the 25 percent margin to be absent. A null is inconclusive: the unadjusted half-width on O3 is 0.33 to 0.38 (central and conservative), about 0.46 to 0.53 for a Holm family of four (t = 3.335, 1.410 times the unadjusted width), and the exclusion is around the observed estimate, not around zero.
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
totals (about 86.4 h expected, 122.3 h conservative; was 68.1 and 99.7). The 10 percent allowance is superseded by the gate 4
overhead for every row below (2026-12-28).

| Stage | Runs | Expected hours | Conservative hours |
| --- | --- | --- | --- |
| 1: U2g 8 x 1.2 = 9.6; references 4 x (0.85 + 1.40 + 1.36) = 14.4; cooldown 20 x 0.0583 = 1.2 (hours at level off; the two totals now include overhead) | 20 | 34.3 (was 25.2; dry run 33.16 + 1.2) | 45.7 (was 36.4; 24.0 + 20.5 = 44.5, + 1.2; see the note below) |
| 2: E2 9.6; E8 14.4; EV 11.2; P 1.7 (sum 36.9, level off; x 1.25 overhead = 46.1); cooldown 25 x 0.0583 = 1.5 | 25 | 47.6 (was 38.4) | 72.2 (was 58.8; 13.6 + 20.0 + 16.0 + 2.5 = 52.1, x 1.357 = 70.7, + 1.5) |
| **Screening total (stages 1 and 2)** (34.3 + 47.6; 45.66 + 72.16, unrounded) | **45** | **81.9** (was 63.6) | **117.8** (was 95.2) |
| 2, conditional KL (expected 8 x 1.4 x 1.25 + 0.47 = 14.5; conservative 8 x 2.0 x 1.357 + 0.47 = 22.2) | +8 | +14.5 (was 11.7) | +22.2 (was 18.1) |
| 2, conditional U2g-stale (measured U2g cost: 8 x 1.538 x 1.249 + 0.47 = 15.8 expected; 8 x 1.923 x 1.332 + 0.47 = 21.0 conservative) | +8 | +15.8 (was 10.1) | +21.0 (was 15.4) |
| Screening total if U2g-stale fires (53 runs; 81.9 + 15.8, 117.8 + 21.0; wall clock about 103.0 and 144.1 with 0.1 h setup per run; was 79.0 and 115.9) | 53 | 97.7 (was 73.7) | 138.8 (was 110.6) |
| 2, if four extra S128 references are needed for O4 drift (4 x 1.4 x 1.218 + 0.23; conservative 4 x 1.7 x 1.258 + 0.23) | +4 | +7.1 (was 5.8) | +8.8 (was 7.8) |
| 3, one promoted arm: that arm, S64, S128, 12 seeds each | 36 | 52.9 (was 43.5) | 74.1 (was 62.8) |
| 3, two promoted arms plus their stack plus S64, S128 | 60 | 91.8 (was 74.9) | about 132.5 (was 109) |

Stage 2 and 3 rows were recomputed on 2026-12-28 with the gate 4 overhead in place of the 10 percent allowance
(ROADMAP_JUNE_2027.md 14.7; unmeasured arms assumed 1.25 expected, 1.357 conservative). Stage 3 hours, one arm: 12 x (1.2 x
1.25 + 0.85 x 1.210 + 1.40 x 1.218) = 50.8 plus 36 x 0.0583 = 2.1; conservative 12 x (1.7 x 1.357 + 1.2 x 1.296 + 1.7 x
1.258) = 72.0, plus 2.1. For two arms and a stack, level-off base 71.4 h gives 88.3 plus 3.5. Elapsed
days at continuous running: screening 3.4 days expected (81.9 / 24), 4.9 conservative (117.8 / 24); was 2.7 and 4.0. These are planning figures, not
measurements for new arms.

**Note, 2026-12-28: stage 1 recomputed with the measured overhead; the 45 h budget went to the owner, who raised it to 50 h.** The stage 1 row's
old figures and the 10 percent allowance are superseded (gate 4 measured 21 to 25 percent, section 9). Stages 2 and 3 are
recomputed above and in ROADMAP_JUNE_2027.md 14.7.

- **Expected:** 33.16 h of estimates (dry run), 34.3 h with 1.2 h of cooldown. It fit the then 45 h budget.
- **Conservative** (level-off conservative hours times the upper 95 percent overhead): references 4 x (1.2 x 1.296 +
  1.7 x 1.258 + 1.7 x 1.357) = 24.0 h; U2g 8 x (1.7 x 1.131 x 1.332) = 20.5 h; training 44.5 h; with 20 x 0.0583 = 1.2 h
  of cooldown, 45.7 h. The budget counts attempt time, which is training plus about 0.1 h of setup and tournament a run and
  no cooldown: 44.5 + 2.0 = 46.5 h against 45 h.
- **With the late-lesson U2g ratio** (about 1.04, timing benchmark, section 9) in place of 1.131: U2g 18.8 h, attempt time
  24.0 + 18.8 + 2.0 = 44.8 h.
- **So in the conservative case stage 1 did not fit the then 45 h launch budget,** or fits by at most 0.2 h with no room for a
  retry. The U2g cells run last, so they are the ones a refusal would hit (at 46.5 h, about 43.8 h are spent before the
  last cell, and 43.8 + 1.92 passes 45).
- **Owner's decision, 2026-12-28:** the stage 1 budget is 50 elapsed machine-hours, enforced at new-cell launch boundaries
  (`max_hours: 50`); 45 h stays the escalation and forecasting threshold (`escalate_hours: 45`, an alert that stops nothing).
  The extra 5 h is contingency for completing the registered design, not authorisation to expand its scope. The 10 h
  per-run stop and the 95,000,000-interaction cap are unchanged. Against 50 h the conservative 46.5 h leaves about 3.5 h,
  about one U2g retry.

(Was: U2g 8 x 1.7 x 1.332 = 18.1 h, 43.3 h with cooldowns, about 0.9 h margin. That omitted the U2g per-iteration factor
1.131.)

**Experiment-level limits (proposed, for each stage's manifest).**
- One run at a time (`max_concurrent 1`). Training workers 6 as in 6F. No other heavy job on the machine during a run.
- One pinned numerical environment for every 6G run, references and treatments alike (owner's decision of 2026-12-26: pin
  actual, reproducible library behaviour, not an unstated reading of "library defaults"). The diagnostics review found
  that setting the numerical-library thread counts to 1 changes golden PPO genomes in their last digits, on main as well;
  hashes and trajectories are never compared across thread settings. Measured on the experiment machine on 2026-12-26
  with every thread variable unset: NumPy 1.26.4 linked to OpenBLAS 0.3.23.dev (pthreads, armv8), 8 effective BLAS
  threads per process (threadpoolctl), 8 logical CPUs. 6F ran with every thread variable unset and recorded no library
  versions, so 8 threads is the inferred 6F behaviour. The manifest key `thread_env` therefore pins the explicit value
  `OPENBLAS_NUM_THREADS=8` (and `OMP_NUM_THREADS=8`, `VECLIB_MAXIMUM_THREADS=8` for any library that reads them),
  applied before NumPy is imported in every runner and worker process. Each run records the requested values (the raw
  variables), the effective values where observable (threadpoolctl per library: internal API, version, threading layer,
  thread count), and the NumPy, SciPy and BLAS versions and build. A registered 6G run refuses to start, and refuses
  automatic resumption, if the effective environment differs from the manifest's; there is no compatibility rule, so any
  difference refuses.
- Reference-rerun gate (owner's decision of 2026-12-26). The reference reruns must reproduce the registered 6F learning
  outputs (O1, O2, O3, learning rows and genome hash) exactly before any treatment run starts. If any does not:
  (1) the launch stops; (2) the lead diagnoses the discrepancy (library version, thread count, code path, seed handling)
  and writes it down; (3) an independent reviewer approves a resolution before anything else runs. The environment is
  never varied until a favourable match appears: at most the one documented diagnosis is tested, and every attempted
  configuration is logged with its result. (4) If the historical outputs cannot be reproduced for an identified, benign
  reason, the comparison with 6F is not made; the lead proposes contemporaneous controls (the control arms rerun
  inside 6G under the pinned environment) as a prospective design amendment for the owner, recorded before any
  treatment result exists.
- Diagnostic overhead by arm (owner's decision of 2026-12-26). The mechanism level adds work per update (one extra
  forward pass for the end-of-update ratios, plus cosines), so arms with more updates per iteration (E2, E8) pay more of
  it, and the time outcome O4 could favour the arms with fewer updates for a reason unrelated to learning. Before the freeze
  the overhead is re-measured on a quiet machine for each arm's configuration (interleaved repeats, the same seeds, at
  least 5 per arm). If the overhead differs between arms by more than 2 percent of iteration time, O4 is reported as
  confounded by instrumentation and a separate timing benchmark (the same arms at the default diagnostic level, short
  fixed-iteration runs) supplies the computational-efficiency comparison. Otherwise the limitation is reported with the
  measured per-arm overhead. The count outcomes O1 to O3 are unaffected (diagnostics do not change learning; the
  non-interference test checks it). **Applied 2026-12-27 and 2026-12-28:** gate 4 could not resolve 2 percent, the rule
  was applied conservatively, and section 5.3 sets what is reported.
- Per-run safety stop **10 h** of wall clock, the same for every arm (owner, 2026-12-28; it was 6 h in this proposal and
  8 h on 2026-12-27). A maximum safety ceiling, not a target. It is an operational stop, never censoring (section 8a,
  "The safety stop").
- Progress timeout 900 s; one retry, from scratch, for a failed or stalled run (section 8a).
- Stage elapsed ceilings: stage 1, 50 h (was 45 h; owner, 2026-12-28; 45 h is the escalation line); stage 2, 70 h (with KL, 90 h). They were set as 1.2 times the earlier conservative
  totals and no longer are (2026-12-28). Stage 1's budget is 50 h by the owner's decision of 2026-12-28 (1.08 to 1.12 times the conservative attempt time,
  50 / 46.5 and 50 / 44.8), with 45 h as the escalation threshold. Stage 2's 70 h (90 h with KL) is below the recomputed conservative 72.2 h (72.2 + 22.2 =
  94.4 h with KL) and is reset at the stage 2 freeze. A stage
  that reaches its ceiling stops and the lead escalates. They are planning budgets enforced at launch, not bounds on
  elapsed time (section 8a, "Planning budget and maximum elapsed time").
- Stop rules: a determinism mismatch in any reference rerun; two failed or stalled cells in one stage after retry;
  free disk under 5 GB (the volume is at 91 percent used, 43 GB free; a run folder is 12 to 16 MB, so 45 runs is under 1
  GB); the orchestrator's thermal state persistently serious or critical (pause and notify, per mandate item 22).
- Thermal: every run is followed by the 210 s cooldown and then the thermal gate (main, commit 77898c4) before the next
  run starts; the state checks of item 22 apply. Cooldown seconds and thermal-hold seconds are recorded per run in their
  own fields, separate from the run's training clock, and are not scientific stopping criteria (a thermal hold never
  counts toward the per-run cap, the progress timeout or the stage ceilings, and never ends a run). Sleep correction by
  the stage 2 tool. If checkpoint-resume becomes available before launch, it may be used for 6G only after it is
  validated byte-identical (a resumed run reproduces the learning rows, genome and promotions of an uninterrupted run
  exactly, on a real cell); until then, an interrupted run is retried from the start as above.
- Concurrency: the time-based outcome O4 (training hours) is sensitive to other CPU load; the count-based outcomes O1,
  O2 and O3 are not. Any other heavy work on the machine during a 6G cell (a full test suite, a benchmark, a profile
  run, another training job) is logged with its start and end times in the run log, against the cell it overlapped. O4
  is reported twice: all cells, and a sensitivity analysis that excludes every cell which overlapped heavy work (with the
  matching reference cells, so the drift ratio is computed on the same set). A verdict that differs between the two is
  reported as dependent on machine load. The existing rule of no other heavy job during a run remains the plan; this
  rule covers what slips through.
- Fit to the schedule: stages 1 and 2 are about 3.4 to 4.9 days of machine time (was 2.7 to 4 before gate 4). The lead checks the June 14 critical path
  before freezing stage 2 and may run only stage 1 and the first two stage 2 arms (E8 and EV) if the machine is needed.
- Priority order if hours must be saved: stage 1 (34 h expected, was 25 h before gate 4; answers mechanism 1 and the decomposition); EV;
  E8; E2; P; KL. The reference reruns are not optional because they are the gate.

  **Note, 2026-12-28:** the safety stop is 10 h; see "The safety stop" in section 8a.

## 8a. Scientific cap and stopping events (amendment of 2026-12-26, for independent statistical review)

This section replaces the open freeze item of section 8. A run killed at a wall-clock limit keeps no usable learning
rows, and a time limit censors by machine speed. The owner approved a prospectively defined scientific cap and kept the
wall-clock limit (then 6 h, now 10 h) as an operational safety stop. Nothing here is frozen. The stage 1 analysis script implements it.

### What one judged iteration contains

A judged iteration is one `step_epoch`: one or more collect-and-update rounds, then validation, then one curriculum look.
"Interactions" are O3's unit: summed learner decisions of the training games. Validation and confirmation games are not
counted. The interaction figures are the median over the eight 6F runs of each run's O3 divided by its judged iterations
(about 259 decisions a game). U2g's is assumed equal to S128's and has not been measured.

| Arm | PPO updates | Training games | Interactions, about | Stall rule on the final lesson, in interactions (stall_windows x patience iterations) |
| --- | --- | --- | --- | --- |
| S64, ref S64 | 1 | 64 | 16,600 | 2,000 iterations, 3.3e7 |
| S128, ref S128 | 1 | 128 | 33,000 | 2,000 iterations, 6.6e7 |
| S128g, ref S128g | 1 | 128 | 33,400 | 6.7e7 |
| U2g | 2 | 128 (2 x 64) | 33,000 (assumed) | 6.6e7 |
| E2, E8, EV, KL | 1 | 128 | 33,000 (the policy changes game length) | 6.6e7 |
| P | 1 | 128 | 33,000 | 1,000 iterations, 3.3e7 |

U2g-stale, if it runs, is as U2g.

### The unit and the value

**Cap: 95,000,000 learner interactions, the same for every arm.** A cap decides how much exposure a run gets before it
counts as a failure. The primary outcome O3 is interactions, so the cap is in interactions.

| Cap | S64 gets | S128 and S128g get | U2g gets | Effect |
| --- | --- | --- | --- | --- |
| 3,150 judged iterations (6F's) | 3,150 updates, 5.2e7 interactions | 3,150 updates, 1.05e8 | 6,300 updates, 1.05e8 | S64 gets half the exposure, U2g twice the updates of the others |
| 5,720 updates | 9.5e7 | 1.9e8 (about 7 h) | 2,860 iterations, 9.5e7 | 128-game arms get twice the data |
| **9.5e7 interactions** | 5,720 updates and iterations, about 367,000 games | 2,860 updates, about 367,000 games | 5,720 updates, 2,860 iterations, about 367,000 games | equal data; updates differ by design |

Why 9.5e7:

- O3 does not depend on any cap of at least 4.80e7 (the sensitivity horizon; the primary horizon is 4.75e7).
- It is twice tau_3 (4.75e7), the horizon of the primary outcome, so no capped run is censored before the horizon at
  which it is analysed. It also exceeds tau_4's exposure at the fastest observed rate (1.72 h x 4.05e7 = 7.0e7). A
  128-game run at the cap has about 2,860 updates, past tau_2 (2,650) at the median game length. Games can run
  above 280 decisions a game, seen in 6F runs (S128 means 294, S128g 309), where a capped 128-game run reaches about
  2,400 to 2,500 updates and enters O2 at 2,650 with no event; O2 is secondary.
- It is 1.32 times the 95th percentile of the slowest control arm (7.2e7 in S128g and in S128, 8 runs each, so the
  percentile is close to the maximum) and above the largest of the 24 control runs (8.93e7, S128 seed 44).
- Time at the cap stays under the 10 h safety stop at observed rates (the table under "The safety stop" in section 9;
  the "Hours at the cap" table below is the earlier version with an assumed 10 percent allowance).

**Expected censoring rate.** The lognormal column fits the eight 6F values of the arm; it is a planning figure from a
small sample with one long tail, not an estimate to rely on.

| Arm | 6F runs above the cap | Lognormal fit, share above the cap |
| --- | --- | --- |
| S64 | 0 of 8 | below 0.1 percent |
| S128 | 0 of 8 | 1 percent |
| S128g | 0 of 8 | 3 percent |
| U2g, E2, E8, EV, KL, P | unmeasured | 0 to 3 percent if like their 6F neighbours; about 10 percent for an arm 1.5 times as expensive as S128 |

0 of 8 bounds an arm's rate only below 31 percent (one-sided 95 percent); 0 of 24 pooled, below 12 percent.

**Hours at the cap** (6F interactions per hour; "slowest" adds the 10 percent instrumentation allowance):

| Arm | Median-rate run | Slowest run |
| --- | --- | --- |
| S64 | 3.9 | 5.2 |
| S128 | 3.5 | 4.5 |
| S128g | 3.5 | 4.3 |
| U2g (assumed between S64 and S128g) | 3.5 to 3.9 | 5.2 |
| E8 (1.3 times S128's time per interaction, section 8's estimate) | 4.5 | about 5.9 |

So the cap normally binds before the safety stop. **Note, 2026-12-28:** the stage 1 rows of this table are superseded
by section 9's 10 h table (measured overhead). The profile run must still measure E8 before stage 2 is frozen; the 5.5 h
trigger written here was set against a 6 h stop, and the stage 2 freeze restates it against 10 h.

### Enforcement: runner code is needed

No existing option does this. `--iterations` and `--extend-iterations` count judged iterations, and `--extend-hours` is
wall clock. The change is an engineering item under the planning gate with its own review; it is **not implemented**.

**Note, 2026-12-27.** `max_interactions` and the `once_from_scratch` retry policy are implemented and merged in
12df17a.

- `ComparisonConfig.max_interactions: int = 0` (0 is off) and `--max-interactions N`.
- In `Comparison._train_steps`, the sum of the learning history's learner decisions is compared with N after the
  criterion check and the stall check (so the iteration that crosses the cap can still meet the criterion), and also
  before each step (so the extension phase and a resumed run do not pass it). At the cap the variant stops, saves its
  learning rows and plays its tournament, so the folder is complete.
- The default 0 changes nothing: a test reproduces the golden rows.
- The 6G manifest sets `max_interactions 95000000`, `iterations 150`, `extend_iterations 9850`. The 10,000 judged
  iterations never bind first (S64 needs about 6,000). The budget change does not alter a trajectory, and the reference
  reruns check that. Stored 6F controls keep their 3,150 budget: none reached it or 9.5e7.
- The orchestrator must retry a failed run from scratch. Today it resumes any folder that holds a checkpoint, and with
  the thermal "suspend" action the first-budget boundary writes one. The script refuses a retry that resumed.

### Stopping events

| Event | Definition and detection | Analysis |
| --- | --- | --- |
| (i) Scientific censoring | Finished folder, criterion not met, no stall, learning rows sum to at least the cap | Right-censored at the cap. The cap is outcome-independent and prespecified. Enters at tau with no event |
| (ii) Algorithmic stop | Finished folder, `verdict.json` "stalled" set (the rule of section 5.1) | Not censoring: the training procedure gave up, which is part of what an arm is (P changes it). A failure to reach the criterion: tau, no event, counted separately |
| (iii) Thermal interruption | Ledger attempt `thermal_suspended` or `thermal_terminated`; resume by checkpoint | Not a stop if resumed-equals-uninterrupted is validated before the freeze (`CHECKPOINT_RESUME_VALIDATED`). If not validated, the manifest must not use the suspend action, a resumed run is refused, and the cell is rerun under the retry rule |
| (iv) Operational interruption | Ledger `stalled` (10 h safety stop or silent log), `interrupted` (orchestrator died, power loss), or `failed` with a signal exit code (kill, crash) | Never censoring. One retry from scratch in its own folder |
| (v) Implementation failure | Ledger `failed` (exception), `refused` or `blocked`; a determinism-gate mismatch; a protocol mismatch; a finished folder below the cap with no criterion and no stall; missing results.csv or learning rows | One retry from scratch for a failed run. A gate or protocol mismatch stops the analysis (section 8). A fix that changes code is an amendment, not a retry |

**On (ii) and the 6F precedent.** 6F counted its two stall stops as administratively censored at the stop
(EXP6F_RESULTS.md section 6.1), and 6F stage 2 entered every run without the criterion at tau with no event. The numbers
here follow stage 2. The label differs: the stall rule depends on the learner's progress, so it is informative and is
not called censoring. It is not exposure-equal across arms: S64 and P can stall after half the final-lesson
interactions of the others. 6F's schedule arms had 0 stall stops in 24 runs.

### Missing outcomes

Attempts are counted from the ledger's `attempts`: one without a history item died with the orchestrator and is an
operational interruption. A cell with two operational or implementation failures and no finished folder is **missing**. It is not censored and not
dropped silently. With one failure the retry is owed, and the script refuses to run. A cell the ledger does not explain,
or one completed after two failures, is refused.

- **Primary analysis:** complete pairs, with every missing and interrupted cell listed and counted per arm.
- **Threshold:** more than 1 of 8 pairs missing in a contrast makes every outcome of that contrast **"inconclusive:
  missingness"**, c is not read, and U2g-stale does not launch. At 1 missing pair the contrast is read on 7 pairs (6
  df; the U2g-stale rule then uses that interval).
- **Two sensitivity bounds on O3,** whenever a U2g cell is missing, for both contrasts: "slow" sets the missing run to
  the cap (tau_3, no event); "fast" sets it to the smallest O3 of any stored control run, a plausible bound and not a
  best case in the logical sense. The slow bound is the worst
  case for A's claimed direction; the fast bound is the plausible bound against B's claimed direction, not a logical
  worst or best case. A label is "robust to the missing data" only if both bounds give
  the primary label; otherwise "depends on the missing data". The bounds never lift a blocked verdict.
- **The decisions under the bounds:** the reading rule (on the per-seed g and j with the imputed U2g values) and the
  U2g-stale trigger (on each bound's contrast A) are computed under both bounds, written to `decisions.json` and the
  summary, and marked "depends on missing data" when the label or the launch decision differs between the bounds.
- **Differential missingness:** the stored controls cannot be missing, so any missing U2g cell is differential. The
  output prints the count per arm and states that missingness may be informative.
- **Reference reruns:** all twelve are required. A missing one means the determinism gate cannot pass, so there is no
  control reuse, no drift ratio and no result; the failure procedure of section 8 applies.

### The safety stop

**10 h per attempt, the same for every arm: `budget.max_hours_per_cell: 10`** (owner, 2026-12-28, replacing 6 h in the
proposal and 8 h of 2026-12-27). The 10 h stop is a maximum safety ceiling, not a target duration. It protects the
machine from a hung or runaway run. It replaces none of the other protections, which all stay as registered: the
interaction cap (95,000,000), the curriculum stopping conditions and the stall rule, the progress watchdog (900 s of
silence), the thermal protections (cooldown, thermal gate, suspend) and checkpoint-and-resume.

A run that reaches the stop is recorded by the rules registered before any result: it is an operational interruption
("Stopping events", row (iv)), never censoring; it is retried once from scratch; a cell with two failures is missing and
handled under "Missing outcomes" (listed and counted per arm, complete pairs, the threshold of one missing pair, the two
bounds on O3, differential missingness stated). **No arm is selectively excluded, restarted or extended after results
are seen:** the stop, the retry rule and the budget are the same for every arm and are not changed after launch. Because
a deterministic run repeats its trajectory, a retry that hits the stop again for slowness alone will usually end as
missing; the 10 h table in section 9 says how far each arm is from it. The analysis script reads the stop used from the
ledger, not from a constant.

### Planning budget and maximum elapsed time

The `max_hours` of 50 (owner, 2026-12-28; was 45) is a **campaign budget enforced at launch**, not a bound on elapsed
time; 45 h is kept as the escalation and forecasting threshold (`escalate_hours`), which alerts the lead and stops
nothing. An attempt (first run, retry or thermal resume) starts only if the hours already spent plus its estimate do not
pass 50. "Spent" is
the wall clock of all attempts in the ledger (and of attempts lost when the orchestrator died), not cooldowns or thermal
holds. A running attempt is not stopped by the budget; only its own 10 h safety stop applies.

So the latest permitted launch starts with at most 50 - e hours spent, where e is that cell's estimate, and may then run
10 h: at most 60 - e hours of attempt time. The smallest estimate is 1.03 h (S64), which gives **50 - 1.03 + 10 = 58.97
h** (58.29 h if the last cell is an S128 or S128g cell at 1.71 h; 58.08 h for U2g at 1.92 h). Under the earlier 45 h
budget it was 53.97 h, and 51.97 h with the 8 h stop. The 58.97 h assumes the orchestrator does not crash. A runner left alive by a crash has no 10 h stop, and its
time after the restart is not counted in `lost_seconds`. The crash cooldown change (TD-091, committed before this design) makes the restarted orchestrator wait for a live orphan before launching; it does not kill it. The retry
policy adds nothing beyond this: a retry or resume is a launch under the same check. A retry that the budget refuses is
not started; the cell stays owed, the analysis refuses to run, and the lead escalates.

On top of the 58.97 h come the waits, which the budget does not count: 210 s after every attempt (1.2 h for 20 attempts,
about 2.3 h if all 20 cells were retried), any thermal holds, and the pause for the reference gate.

**No run is admitted contrary to this policy.** `enforce_max_hours` stays true; `max_hours` is not raised beyond the owner's 50 h, and the
campaign is not moved to another results folder or ledger (which would reset "spent"), without the owner's approval.

### Implementation note (lead, 2026-12-27, before freeze)

The reviewed text above is unchanged. The code differs from it, or settles what it leaves open, as follows.

- A `thermal_terminated` attempt restarts from scratch without using the retry, where (iii) says resume. Accepted as the
  more conservative choice: 6G uses `thermal_critical_action: suspend`, so a termination happens only if a suspend fails.
  Only a `thermal_suspended` attempt is resumed, including a suspended retry.
- A `thermal_suspended` attempt whose checkpoint is lost is not restarted by the policy. The cell is refused until a
  person passes `--allow-fresh-restart`, which is recorded and does not use the retry.
- The ledger counts an attempt before its process starts, so a death during the start uses the retry.
- The cap option defaults to None (off), not 0.
- The cap is checked once per iteration, after the stall rule, and a capped run is not extended.
- A runner disk refusal uses up the retry.
- Finished but invalid folders, and gate or protocol mismatches, are not retried; the analysis refuses them.
- `CHECKPOINT_RESUME_VALIDATED` is True: the validation was completed, independently reviewed and merged in 6e85972.
- The 6G manifest must set, in `base`, `max_interactions: 95000000`, `iterations: 150` and `extend_iterations: 9850`;
  `retry: {policy: once_from_scratch, thermal_resume_validated: true}`; and `budget.max_hours_per_cell: 6`. The proposed
  8 h is still the owner's decision.

**Note, 2026-12-28:** the owner set 10 h; the manifest carries `max_hours_per_cell: 10`. See "The safety stop" above.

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

**P3. An interaction cap** (`max_interactions`, section 8a). Added by the amendment of 2026-12-26; not implemented. It is
required before launch, with the orchestrator's retry from scratch.

**Note, 2026-12-27:** implemented; see the note under "Enforcement" in section 8a.

**Why neither changes defaults.** Neither adds a draw or reorders a draw at its default; both are verified by the golden
test and by the twelve reference reruns of stage 1, which must equal the stored runs exactly. The defaults of
`config.py`, the README's defaults table and every recorded decision stay as they are; no setting is proposed to change.

**Not code, but a dependency.** The instrumentation is merged in main (commit d691004) with behaviour-neutrality tests, so it is
no longer a blocker. The reference reruns carry its diagnostics; the gate on real cells is still the stage 1 reference reruns.
If the diagnostics were dropped, mechanism 5 would be untested.

### Pre-launch gates 3 and 4 (draft)

Dated 2026-12-27. Draft, not frozen, nothing launched. Manifest: `experiments/manifests/exp6g_stage1.yaml`
(status `exploratory`; the schema has no draft status, so nothing in the orchestrator blocks a launch). Dry run: 20
cells, 24.04 h estimated (about 25.2 h with cooldowns), budget 45 h. Order: the twelve reference reruns, then the eight
U2g cells, each block permuted by `default_rng(20261227)` after its first draw
`rng.choice(range(39, 47), 4, replace=False)`, which gives 43, 40, 45, 41. A draft status is not needed: the lead
launches only after the freeze and the final review.

**Budget.** `max_hours` is 50 by the owner's decision of 2026-12-28, with `escalate_hours` 45 as the escalation and
forecasting threshold (an alert that stops nothing). It was 45, set as 1.2 x 36.4 h conservative = 43.7; the 36.4 h was
superseded by the conservative attempt time of 46.5 h (44.8 h with the late-lesson U2g ratio), which 45 h did not cover
(section 8). The manifest sets `enforce_max_hours`, so no new cell, retry or thermal
resume starts once spent hours plus its estimate would pass 50 (owner, 2026-12-28; 45 h is the escalation line). A running cell is not killed.

The check uses the manifest's estimates, not the safety stop, so the stage can end well past 50 h: at most 58.97 h of
attempt time (section 8a, "Planning budget and maximum elapsed time").

**Thread check.** A runner that refuses its thread count is classed `refused`: an implementation failure that uses the
cell's one retry although no training ran. This is accepted as the registered class. It is conservative, not silent,
and it stops the queue.

**Launch procedure.** The orchestrator does not enforce the reference gate. From the repository root, after the freeze
(which sets `STORED_RUNS_SHA256`):

1. The twelve reference cells:

```bash
python3 experiments/orchestrate.py experiments/manifests/exp6g_stage1.yaml --only h_ref64 h_ref128 h_ref128g
```

2. The analysis script's determinism gate on them. The script's command line needs all 20 cells, so this calls its
   functions; it writes nothing.

```bash
python3 -I - <<'EOF'
import importlib.util
spec = importlib.util.spec_from_file_location("g", "docs/research/program/analyses/scripts/exp6g/analysis.py")
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)
new = {(a, s): g.S2.find_one("results", g.NEW_ARMS[a], s)[0] for a in g.TWIN for s in g.REF_SEEDS}
old = {(a, s): g.S2.find_one("results", p, s)[0] for a, p in g.STORED_ARMS.items() for s in g.REF_SEEDS}
assert all(new.values()) and all(old.values()), "a reference or stored run folder is missing"
runs = g.read_new_runs("results", new, True)
stored = g.read_stored("results/exp6f_stage2_analysis/runs.csv")
print(g.determinism_gate(runs, stored, old).to_string(index=False))
print("GATE PASS")
EOF
```

3. Only if it prints `GATE PASS`:

```bash
python3 experiments/orchestrate.py experiments/manifests/exp6g_stage1.yaml --only h_u2g
```

Horizon arithmetic: 150 + 9,850 = 10,000 judged iterations. In the 6F runs at seeds 39 to 46 the smallest run-average
interactions per iteration was 15,846 (S64), 31,368 (S128) and 29,962 (S128g). The cap of 95,000,000 therefore binds by
about 6,000 iterations (S64) or 3,200 (128 games). The iteration budget does not bind first. Consistent with section 8a.

**Gate 3: configuration.** Each 6G arm was compared with its 6F cells at seeds 43, 40, 45, 41 (U2g: 39 to 46, against
S128g): the manifest command words, and the settings the current runner builds against the stored `config.json`
(32 simulation, 25 comparison and 28 trainer-setting fields). Names and results folder are ignored.

| Difference | 6F value | 6G value | Arms | Declared in |
| --- | --- | --- | --- | --- |
| `max_interactions` | none | 95,000,000 | all | 8a |
| `extend_iterations` | 3,000 | 9,850 | all | 8a |
| `instrument` | absent (off) | mechanism | all | 4 |
| `lesson_window` (recorded) | absent (5 built in) | 5 | all | 9, P2 |
| `updates_per_iteration` (recorded) | absent (1) | 1; U2g 2 | all | 9, P1 |
| `episodes_per_epoch` | 128 | 64 | U2g only | 4 |
| thread variables | unset | 8 | all | 8 |
| retry | failed and stalled | once from scratch | all | 8a |
| critical thermal action | flag | suspend | all | 8a |
| safety stop, `max_hours_per_cell` | 12 | 10 | all | 8a; owner, 2026-12-28 |
| `--require-blas-threads` | none | 8 | all | 8 |
| experiment budget | warns (95 and 33 h) | enforced, 50 h; escalation alert at 45 h | all | 8; owner, 2026-12-27 and 2026-12-28 |

| Arm | 6F configuration | Settings | Code path |
| --- | --- | --- | --- |
| h_ref64 | `f_s64` (stage 1) | PASS | see below |
| h_ref128 | `f_s128` (stage 1) | PASS | see below |
| h_ref128g | `g_s128g` (stage 2) | PASS | see below |
| h_u2g | `g_s128g` plus U2g's overrides | PASS | see below |
| stored controls | the 6F folders themselves | PASS (nothing is rerun) | 6F commits a06797a and f045663 |

Since the first draft of this table the manifest also passes `--require-blas-threads 8` (section 8's thread pin), and
all 20 cells build `neural.initializer = xavier_uniform`.

**Note, 2026-12-27: code path, declared differences.** 6F ran commits a06797a and f045663. These commits under
`hunger_games/` came after a06797a and are declared for 6G. The evidence is tests, review and the row comparison below,
not a proof.

| Commit | What it adds | Why results at the 6G settings should not change |
| --- | --- | --- |
| 07ac5d8 | orthogonal initialiser fix | touches only `orthogonal`; all 44 stored 6F run folders and all 20 6G cells use `xavier_uniform` |
| 129a736 | simulator v2 M0: extension flags, environment record | every flag off and nothing reads them; its goldens kept every earlier value byte-identical |
| d691004 | per-update diagnostics | read-only; `tests/test_instrumentation.py` compares weights, Adam moments and rows across levels |
| 1fe274d | diagnostic level `mechanism` (on in 6G) | draws nothing from the generator; same hashes at default, full and mechanism |
| cea28c5 | `updates_per_iteration`, `--lesson-window` | defaults 1 and 5; stored run fingerprints reproduced |
| 77898c4 | cooldown and thermal gate | orchestrator and manifest only; acts between cells |
| c337a6c | checkpoint, resume, run lock, numerics record | checkpoints off by default; resumed equals uninterrupted |
| 6e85972 | checkpoint follow-up | resume refusals and restart records only |
| 12df17a | interaction cap, once-from-scratch retry | opt-in; the cap acts only at 95,000,000 interactions |
| this round (uncommitted) | thread check, enforced budget | both opt-in; neither is read during training |

In addition, the rows of `h_ref64_s43` reproduced the stored 6F rows for 20 iterations (smoke, below),
and the full golden suite passed with `HG_GOLDEN_FULL=1`. **Gate 3: PASS with declared differences.** The stage 1
determinism gate on the twelve reference reruns remains the full check.

**Gate 4 plan (to run later, on a quiet machine).** Status 2026-12-27: run on a machine that was not quiet; see
"Gate 4 result" below.

1. Arms: the four stage 1 configurations (S64, S128, S128g and U2g), seed 43, `--iterations 60 --extend-iterations 0`.
   U2g must be included: its time per iteration has never been measured.
2. Levels: `instrument=off` (what 6F ran) and `mechanism`, at least 5 pairs per arm. Pairs are run back to back, order
   alternated (off first, then mechanism first), arms interleaved, 210 s apart, thermal state checked before each.
3. Non-interference: within a pair, learning rows (without clock, memory and `extra_diag_*` columns), champion SHA-256
   and `results.csv` (without time columns) must be equal. RNG: suspend one pair per arm at the same iteration and
   compare the generator state in the two checkpoints.
4. Overhead: per iteration `seconds`, ratio mechanism over off at the same iteration; the median per pair; mean and 95%
   t interval over the pairs, per arm. If arms differ by more than 2% of iteration time, section 8's O4 rule applies.
5. Cost: 40 runs, roughly 3 h, mostly cooldown. Limit: 60 iterations only reach the early lessons, where games are
   short; a resumed late-run checkpoint would be needed to measure late-lesson overhead.
6. Update the estimates: replace each arm's assumed time per iteration with the measured one (U2g against S128g from
   the same session, scaled onto the 6F rates), then recompute the manifest's `estimated_hours`, the dry run and the safety
   stop table below before the freeze.

**Gate 4 smoke result (not the gate).**
Run 2026-12-27, 01:52 to 02:06, on `h_ref64_s43` with `--iterations 20 --extend-iterations 0` and the manifest's thread
variables. Four invocations, 210 s apart, thermal state nominal before each, no other training or test process seen.
All 20 iterations are in the first lesson (`survive`).

| Comparison (n = 1 pair each) | 20 learning rows, diagnostic columns included | Champion SHA-256 | `results.csv` (1 row, 24 columns) |
| --- | --- | --- | --- |
| A against B (repeat) | identical | identical | only `train_seconds` differs |
| A against C (checkpoint at iteration 11, exit 75, resumed) | identical | identical | only `train_seconds` differs |

Clock and memory columns are excluded from the rows. A's first 20 rows also equal the stored 6F `f_s64_s43` rows
(level off, thread variables unset), `extra_diag_*` columns aside. This covers 20 early iterations only, not the gate.

Median seconds per iteration at level mechanism: A 1.59, B 2.37, C 1.56. These are rough: B took about 45% longer than A
for the same work, so these runs cannot resolve a 2% overhead. Overhead against level off was not measured.

**Gate 4 result (2026-12-27, 09:45 to 14:36; not a quiet machine).** 40 runs, 5 off/mechanism pairs per arm, seed 43,
60 iterations, all exit 0. Raw data (git-ignored): `results/gate4/` in the main checkout (`driver.py`,
`runs.jsonl`, `analyse.py`, `analysis.txt`, the 40 run folders).

*Deviations from the plan.*

- The machine was not quiet. The owner asked for a quiet one; after 3 hours of waiting macOS `mediaanalysisd` still used
  about 85% of one of 8 cores, and the lead decided to proceed with the paired design. It was the busiest other process at the peak sample
  in 29 of 40 runs.
- The RNG check used `--checkpoint-every 30` in pair 1 of each arm and copied the checkpoints while the run was alive,
  instead of suspending. The same writer saves the same state; no run was suspended or resumed.
- `caffeinate -i`, later also `-s` (10:03), held the machine awake while the driver ran. No setting was changed. One
  maintenance sleep (09:56, 73 s) fell in a cooldown, not in a run; it lengthened that gap to 281 s.
- No thermal or performance warning was recorded before or after any run. The CPU was not otherwise monitored for
  throttling.

*Non-interference: PASS in all 20 pairs.* Learning rows (without clock, memory and `extra_diag_*` columns), champion
SHA-256 and `results.csv` (without time columns) were equal within every pair, and each arm gave one champion hash in all
10 runs. RNG: the generator state was equal at iterations 30 and 60 in pair 1 of every arm. The level off rows of the
three reference arms also equal the stored 6F seed 43 rows for 60 iterations.

*Overhead* (per iteration `seconds`, mechanism over off at the same iteration, median per pair, mean and 95% t interval
over pairs).

| Arm | n pairs | Ratio | 95% CI |
| --- | --- | --- | --- |
| h_ref64 (S64) | 5 | 1.210 | 1.125 to 1.296 |
| h_ref128 (S128) | 5 | 1.218 | 1.179 to 1.258 |
| h_ref128g (S128g) | 5 | 1.254 | 1.150 to 1.357 |
| h_u2g (U2g) | 5 | 1.249 | 1.165 to 1.332 |

The mechanism level costs 21 to 25% of an off-level iteration on these early lessons, well above the 10% allowance this
design assumed. **The point estimates differ between arms by up to 4.3 points (S128g against S64), more than the 2%
limit, but the run cannot resolve 2%:** pair ratios range from 1.13 to 1.40, and the 95% interval of that 4.3 point
difference is about -7 to +16 points unpaired (Welch), or -0.4 to +9.1 points paired by round. It shows neither that the arms differ nor that they agree within 2%. Read as
written (the rule acts on the measured difference), section 8's O4 rule applies: O4 is confounded by instrumentation and
a separate timing benchmark at the default level supplies the efficiency comparison. **Lead decision (2026-12-27):**
the rule is applied this conservative way, so O4 is reported as confounded by instrumentation and the timing benchmark
(the same arms at level off, short fixed-iteration runs) is added before the freeze. The owner may revisit it. The
8 h safety stop was put back to the owner, because the condition of the 2026-12-27 approval (that the estimates
support it) then held only narrowly. **Decided 2026-12-28:** the stop is 10 h; the O4 reading is approved (section 5.3).

*Seconds per iteration* (mean over 5 runs of each run's mean over 60 iterations; range of run means in brackets).

| Arm | off | mechanism | Over S128g, same round, off (95% CI) | mechanism |
| --- | --- | --- | --- | --- |
| S64 | 1.77 (1.60 to 1.97) | 2.13 (2.04 to 2.24) | 0.534 (0.487 to 0.581) | 0.514 (0.493 to 0.536) |
| S128 | 3.43 (3.14 to 3.57) | 4.16 (3.96 to 4.28) | 1.036 (0.955 to 1.117) | 1.005 (0.942 to 1.067) |
| S128g | 3.32 (3.19 to 3.43) | 4.15 (3.87 to 4.60) | 1 | 1 |
| U2g | 3.75 (3.61 to 4.15) | 4.70 (4.64 to 4.74) | 1.131 (1.068 to 1.193) | 1.137 (1.037 to 1.237) |

*Background load* (percent of one core, all processes outside the run's process group, sampled every 10 s). Mean of the
40 run means 58 (range 18 to 83); 57 over the off runs and 58 over the mechanism runs; largest single sample 354. Run
time relative to its arm and level correlates with load (r = 0.43, n = 40). The pair ratio against the pair's load
difference gives r = 0.32 (n = 20), which is not distinguishable from zero. Load outside the run also depends on how much
CPU the run itself takes, so neither figure is a causal estimate.

*What "not quiet" means here.* Pairing protects the ratios only partly: the load changed within pairs, and the spread
above swamps a 2% resolution. Absolute seconds are probably affected by the load, but they are not higher than 6F's: at
level off, the first 60 iterations of seed 43 took 0.99 (S64), 0.81 (S128) and 0.96 (S128g) of the stored 6F time. So
the measured seconds cannot be assumed conservative for the safety-stop check.

*Limit.* Only early lessons were measured. Overhead and the U2g ratio in late lessons are unknown.

*Updated estimates (step 6).* Manifest `estimated_hours` are the 6F mean hours times the arm's overhead; U2g is S128g's
1.36 h times 1.131 (off, over S128g) times 1.249: S64 1.03, S128 1.71, S128g 1.71, U2g 1.92 (before: 0.85, 1.40, 1.36,
1.20). Dry run: 20 cells, 33.16 h estimated (about 34.3 h with cooldowns) against the enforced 45 h; manifest sha256 `6da54d33c055`.
This replaces the 24.04 h above. With the 10 h stop the dry run gives the same 33.16 h and manifest sha256
`13b7c55156d0`, and the last permitted launch could end at 53.97 h under the 45 h budget (58.97 h under the owner's 50 h of 2026-12-28). At the freeze (2026-12-28, `max_hours` 50, `escalate_hours` 45) the manifest's sha256 is `025e75860683` (full value in EXP6G_STAGE1_FROZEN_PLAN.md) and the dry run is 33.16 h of 50 h. The hour figures for later stages are recomputed in
section 8 and in the roadmap (14.7).

**The 10 h safety stop against the dry run.** Hours a run would take to reach 95,000,000 interactions, projected from
the 6F runs at seeds 39 to 46 (level off), times the gate 4 overhead of the arm. `f_s64_s45` is excluded because the
machine slept during it. "Whole run" uses a run's average rate plus its setup and tournament time. "Late" uses the rate
over its last 500 iterations (training only; add at most 0.11 h). U2g is S128g's figures times 1.131 (gate 4, level off)
times U2g's overhead. The last column replaces the earlier assumed 10% allowance.

| Arm | Rates from | Slowest late, level off | Median, whole run | Slowest, whole run | Slowest, late |
| --- | --- | --- | --- | --- | --- |
| h_ref64 | S64, n=7 | 6.34 | 4.62 | 5.08 | 7.67 |
| h_ref128 | S128, n=8 | 5.69 | 4.24 | 5.00 | 6.93 |
| h_ref128g | S128g, n=8 | 5.15 | 4.36 | 4.80 | 6.46 |
| h_u2g | S128g, n=8, scaled | 5.82 | 4.91 | 5.41 | 7.27 |
| (not in stage 1; 10% allowance, not measured) | C128, n=8 | 5.86 | 4.62 | 5.89 | 6.45 |

Margins against 10 h, using each arm's slowest late rate plus 0.11 h of setup and tournament:

| Arm | Projected, point overhead | Margin | Projected, upper 95% overhead | Margin |
| --- | --- | --- | --- | --- |
| h_ref64 | 7.78 | 2.22 h | 8.33 (6.34 x 1.296 + 0.11) | 1.67 h |
| h_ref128 | 7.04 | 2.96 h | 7.27 (5.69 x 1.258 + 0.11) | 2.73 h |
| h_ref128g | 6.57 | 3.43 h | 7.10 (5.15 x 1.357 + 0.11) | 2.90 h |
| h_u2g | 7.38 | 2.62 h | 8.29 (5.15 x 1.193 x 1.332 + 0.11, upper limits of both factors) | 1.71 h |

No stage 1 arm is projected to reach 10 h; the smallest margin is about 1.7 h. These projections apply early-lesson overhead to late lessons,
which is not measured. The stop is per attempt, so a run resumed after a thermal suspension starts a new 10 h.

The dry run estimates 33.16 h and `max_hours` is 50 (the owner's decision of 2026-12-28; 45 h is the escalation line), enforced for new launches. If every cell ran to the cap at the
last column's rate (plus 0.11 h) the stage would need about 145 h; if every cell ran to the 10 h stop, 201.2 h; with
retries, about 402 h. The enforced budget stops new launches long before any of those: the lead would then escalate with
the stage unfinished.

### Timing benchmark: level-off throughput (added 2026-12-28, before the freeze)

**Question.** At diagnostic level off, how many seconds does one judged iteration of each stage 1 arm take, and how
many learner interactions a second does it process? This is quantity 2 of section 5.3. It is throughput only. It does
not establish uninstrumented time to criterion over a whole trajectory.

**Arms.** S64, S128, S128g and U2g, with the manifest's seed 43 command and `instrument=off`, thread variables 8.

**Coverage.**

| Part | What | Lessons | n | Status |
| --- | --- | --- | --- | --- |
| A | Gate 4's level-off runs: the first 60 iterations of a real run | `survive` | 5 runs per arm | already run, 2026-12-27 |
| B | A probe of the real trainer pinned to later lessons | `hunt 1 passive`, `beat 23`, `generalise` | 4 runs per arm, 6 measured iterations per lesson after 1 discarded | run for this amendment |
| context | Stored 6F rows, whole trajectories, seeds 39 to 46 | all | 7 or 8 runs per reference arm; none for U2g | recorded in 6F |

**Part B method.** The probe builds each arm's trainer through the runner's own code, loads one common starting policy
(the stored `g_s128g_s43` champion), sets the lesson, switches promotion off and takes judged iterations. All arms
therefore start from the same policy and lesson. The networks' optimiser state and the value network are fresh. The
probe does no curriculum training and produces no O1 to O4 value of any 6G cell. Probes run one at a time, 210 s apart,
arm order rotated by round, `pmset -g therm` before each, background load sampled every 10 s. Repeats of an arm do the
same work (same seeds), so the interval describes timing noise on this machine, not variation between seeds or policies.

**Analysis.** Per arm and lesson: the mean of the measured iterations' `seconds` per run, then mean and 95% t interval
over runs; the ratio to S128g paired by round; interactions per second. No test and no label. Raw records, the driver,
the probe and the analysis script are in `results/timing_off/` (git-ignored, copied to the main checkout).

**What it does not cover.** The lessons `beat 1` to `beat 11`; policies other than the one starting champion; the
level-mechanism overhead in any late lesson; any whole-trajectory time for U2g.

**Uninstrumented time to criterion, if it is wanted later.** A 6G checkpoint cannot be resumed at level off:
`instrument` is part of the trainer settings, so it enters the checkpoint's `config_hash` and the runner's resume check,
and both refuse. The manifest also writes no periodic checkpoints. The way to measure it, without new code, is a
level-off replay of a completed cell: the same command with `instrument=off`, after stage 1. The trajectory should be
identical (non-interference, checked so far for 60 iterations, and checkable row by row on the replay), so it gives an
observed uninstrumented time and a whole-run overhead ratio for that cell. It costs about 1 to 2 h a cell, is not part
of this freeze, and needs the lead's approval. It must not overlap a 6G cell.

**Result (2026-12-28, 01:38 to 03:07).** Part B: 16 probes and one repeat, all exit 0. The CPU lock was held. No
thermal or performance warning was recorded. `caffeinate -is` held the machine awake; no setting was changed.

*One deviation.* The first probe (`t_h_ref64_r1`) ran beside another Python process (another python3 was the busiest
other process in 13 of its 17 load samples; its per-iteration times ranged from 1 to 27 s for the same work). It was
repeated as `t_h_ref64_r1b` under the same conditions, and the repeat is used. This rule was decided after seeing the
load and timing record. The cause was identified afterwards: another engineering lane ran three test files from
01:31:55 to 01:40:28 without taking the shared CPU lock, overlapping this probe (01:38:13 to 01:41:02) and no other.
The original is kept; with it, S64 reads 2.17 (`hunt 1 passive`) and 6.01 (`beat 23`) s with
intervals that include zero. No other probe saw another python3 as its busiest process. The machine was not quiet:
mean background load over the 16 used probes 67% of one core (range 8 to 115), mostly `mediaanalysisd`.

*Part A* (gate 4, level off, first 60 iterations, seed 43, mean of run means, 95% t interval, n = 5 runs per arm).

| Arm | s per iteration | interactions per s |
| --- | --- | --- |
| S64 | 1.77 (1.60 to 1.95) | 15,600 |
| S128 | 3.43 (3.21 to 3.65) | 16,800 |
| S128g | 3.32 (3.21 to 3.42) | 16,900 |
| U2g | 3.75 (3.46 to 4.04) | 16,900 |

*Part B* (level off, common starting policy, seconds per iteration, mean over n = 4 runs, 95% t interval; ratio to
S128g paired by round).

| Lesson | Arm | s per iteration | Ratio to S128g | interactions per s |
| --- | --- | --- | --- | --- |
| hunt 1 passive | S64 | 0.90 (0.86 to 0.94) | 0.55 (0.49 to 0.60) | 14,500 |
| hunt 1 passive | S128 | 1.94 (1.30 to 2.59) | 1.18 (0.79 to 1.57) | 14,400 |
| hunt 1 passive | S128g | 1.65 (1.54 to 1.76) | 1 | 15,800 |
| hunt 1 passive | U2g | 1.76 (1.60 to 1.92) | 1.07 (0.98 to 1.16) | 14,800 |
| beat 23 | S64 | 3.71 (3.61 to 3.80) | 0.52 (0.50 to 0.55) | 5,200 |
| beat 23 | S128 | 7.17 (6.95 to 7.39) | 1.01 (0.96 to 1.07) | 5,500 |
| beat 23 | S128g | 7.07 (6.87 to 7.27) | 1 | 5,600 |
| beat 23 | U2g | 7.36 (6.98 to 7.73) | 1.04 (0.97 to 1.11) | 5,400 |
| generalise | S64 | 3.44 (3.16 to 3.71) | 0.52 (0.49 to 0.54) | 5,100 |
| generalise | S128 | 6.70 (6.45 to 6.95) | 1.01 (0.98 to 1.04) | 5,200 |
| generalise | S128g | 6.65 (6.42 to 6.88) | 1 | 5,500 |
| generalise | U2g | 6.72 (6.51 to 6.93) | 1.01 (0.97 to 1.06) | 5,100 |

*Reading, throughput only.* A second of level-off training processes about three times fewer interactions in the two
late lessons (about 5,100 to 5,600) than in the first 60 iterations (15,600 to 16,900). At 128 games, the S128
and U2g intervals for the ratio to S128g include 1 in every probed lesson; that is inconclusive, not equality. U2g's ratio to
S128g was 1.13 (1.07 to 1.19) in the early lessons (gate 4) and its point estimates are 1.01 to 1.07 here; the 10 h
table keeps the early figure, the larger one. For scale, the probe's `beat 23` and `generalise` times for the three
reference arms are within 7% of the stored 6F medians for those lessons (context only: the policy differs). None of
this says how long any arm takes to reach the criterion.

## 10. Risks

1. **Underpowered screening.** Section 7. A partial mechanism is likely to be missed or to look larger by selection (the
   winner's curse in any screen). The promotion rule is deliberately liberal and stage 3 is the check.
2. **Control reuse.** The stored controls are used only if the gate holds on real cells. New default-off options and the
   instrumentation could each break bitwise equality. The gate is a stop rule and costs 3.6 h for its preflight.
3. **Post hoc question.** The question was chosen after seeing these seeds. Mitigations: contrasts and rules written before the
   runs, the analysis hashed, stage 3 on fresh seeds. The label stays exploratory.
4. **U2g is not S64 with fewer looks, and it does not isolate update frequency.** It changes update frequency and policy
   freshness together (the second round is collected under the policy updated after round one), and also the sampling
   stream, the per-update learning-rate step and the way advantages are normalised (per 64-game batch). Its merged round
   statistics are a correctness risk (section 9, test d). Contrast A estimates the combined effect of update frequency and
   policy freshness with those riders, and the write-up must say so; U2g-stale (section 4 options) is the only arm that
   would separate the two, and only partly.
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
10. **Instrumentation coverage.** U2g needs diagnostics per round inside an iteration (per-round diagnostics as
    implemented); if the implemented scheme records per iteration only, U2g's two rounds are blended and the freshness
    reading of section 5.2 is lost. Check the implemented columns before the freeze.
11. **Seed overlap with the optimisation roadmap.** Avoided: stage 3 uses 55 to 66, not the 47 to 54 proposed there.

## 11. What result would change the roadmap

**Roadmap guidance, no verdict force.** These rules say what the lead should consider doing next given a screening
label. They are not verdicts, they do not change any registered outcome, and they are read in order; the first row that
matches applies, and the last row catches everything else. "g" and "j" are the means over eight seeds with their
unadjusted 95 percent t intervals (7 df); "c" is the reading-rule ratio with its bootstrap interval.

- **U2g close to S64: the reading rule says "frequency-dominant"** (c interval lower bound at least 0.5; as a guide, g at
  least 0.40 with its interval above 0, and j at most 0.15). The combined effect of update frequency and policy freshness
  is the cost (U2g does not say which of the two; U2g-stale, if it fires, partly does): the working batch should be
  chosen as a number of updates, not of samples. The 32-game dose arm becomes a priority (cheap, about 5 h), later
  campaigns that compare batch sizes must count their clocks in updates, and the optimiser and update-geometry campaign (A)
  moves up. S64 stays the working configuration; smaller may be better.
- **U2g close to S128g: "cadence-dominant"** (c interval upper bound at most 0.5; as a guide, j at least 0.40 with its
  interval above 0, and g at most 0.15). The curriculum's evaluation clock is the cost. Every later
  comparison that varies batch size must count window, patience and decay in games, EV-like and patience-in-games options
  become prerequisites, and the evaluation-design work (sequential tests with alpha spending, 60-game batches) moves ahead of
  schedule screening.
- **"Mixed"** (the c interval contains 0.5 and excludes 0 and 1). Both go forward to stage 3 as a pair with their stack; later schedule experiments adopt game-counted clocks as well
  as update-matched ones.
- **E8 reduces iterations, E2 raises them.** Defined as in section 3, row 2a: E8's O2 at least 20 percent below S128's
  with an O3 ratio near 0.8, and E2's O2 above S128's, each with its unadjusted interval reported. The 128-game update is
  step-limited and the "progress per update is flat" reading is wrong; optimiser epochs belong in campaign A as a factor
  and the 6F ratio becomes partly an epochs ratio.
- **E2, S128 and E8 equal in iterations** (O2 within 20 percent of S128's for both, intervals including zero). Steps per
  batch are saturated; the diagnostics (clip fraction, KL, entropy and KL per pass at the full level) say why; the next
  mechanism work is KL and clipping. At 8 seeds this is a weak statement (the hedges of section 6 apply).
- **Determinism gate fails.** Findings about the code come before findings about learning; the instrumentation or an option
  changed default behaviour.
- **Everything else, including every arm inconclusive, a c reading of "indeterminate", E2 and E8 moving in opposite
  or unexpected directions, or a mixed pattern across O1 to O4.** The mechanism stays unidentified at this precision. The
  lead records the result, does not read it as "no mechanism", keeps S64 as the working configuration, and decides whether stage
  3 or the campaigns get the hours.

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

**For the owner.** (1) Approve the two default-off code options (P1, P2) as a numbered plan? (2) Is a screening of 45 runs, 81.9 h
expected and 117.8 h conservative in training hours plus cooldown (was 63.6 and 95.2; about 86.4 h and 122.3 h wall clock with about 0.1 h setup and
tournament overhead per run), in scope, and may the lead drop E2 and P (about 11 h at level off, about 14 h with the measured overhead) if the machine is needed? (3) Is
reusing the S4 controls for O1 to O3 acceptable, given the exploratory label? (4) Seeds 55 to 66 for stage 3, kept apart from other roadmaps' references? (5) Should the 32-game dose arm run as a roadmap probe?
