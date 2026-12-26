# Experiment 6F, stage 2 (S128g): design review and proposal

Status: **proposal for the owner's review, 2026-12-25. Nothing here is frozen.** It answers items 3, 4 and 9.1 to 9.4 of
the owner's decision of 2026-12-25 (RESEARCH_DECISIONS.md). The frozen design is designs/EXP6F_DESIGN.md (section 8
registers stage 2's questions and criteria); this page does not edit it. The earlier decay verification is
designs/LR_DECAY_PER_GAME.md; this page re-derives it from the code and adds the measured interactions per game.

Outcome in one paragraph. The owner's reasoning is **confirmed from the code**: the lesson schedule counts PPO
updates (iterations), so S128g needs `lr_lesson_decay` 0.010 to match S64's decay per training game at 128 games.
The decay per game of S128g (7.81e-5) equals S64's and is twice S128's. Matching per game does not match per
environment interaction exactly, because game length differs by lesson and by arm (up to 21 percent in one lesson in
the stage 1 data); and it does not match the rate at which a run leaves a lesson, because S128 lessons took 1.78 times
the games of S64's, not 2 times. S128g against S128 isolates the decay clock at 128 games. S128g against S64 changes
five other things at once and must not be read as a batch-size effect alone. At 8 seeds stage 2 can detect large
effects but cannot show an effect on O2, O3 or O4 to be smaller than the margins.

## 1. Decay verification from the code

### 1.1 The equation and its clock

`scheduled_learning_rate` in hunger_games/training/reinforce.py (lines 155 to 166; the lesson branch is line 166):

    return rl.learning_rate * float(np.exp(-rl.lr_lesson_decay * (epoch - promotion_epoch)))

that is `eta(k) = eta_0 * exp(-d * (k - k_p))`.

- `eta_0` is `learning_rate` (1e-3 in experiment 6); `d` is `lr_lesson_decay`.
- `k` is `self.epoch`, the trainer's iteration counter (line 966 calls the function with `self.epoch` and
  `self._promotion_epoch`). One epoch is one PPO update: `episodes_per_epoch` training games are collected, then
  `update_epochs` (4) passes over them in minibatches of 256 (ppo.py lines 114 to 119). The word "epoch" in
  `RLConfig` therefore means iteration; the four passes are `update_epochs`, a different thing.
- `k_p` is `self._promotion_epoch`, set to `self.epoch` inside `if promoted:` (line 689), after an earned or a forced
  promotion alike. A failed confirmation batch does not set it. Because `epoch` already counts the next iteration, the
  first iteration of a new lesson has t = 0 and the full rate.
- The function takes no games argument at all. `tests/test_lr_decay_clock.py::test_rate_ignores_the_games_per_update`
  pins that.
- The rate is computed once at the top of the iteration (lines 966 to 972) and set on the policy optimiser (and the value
  optimiser, by the same factor). **All four passes and all minibatches in one iteration share one rate.** The decay
  is therefore per iteration, not per gradient step.

### 1.2 Decay per update, per game, per interaction, per gradient step

Measured per-game quantities from the stage 1 S64 and S128 cells (8 runs each; results/exp6f_analysis/an_corrected/
cells.csv and the runs' learning.json):

| Quantity | S64 | S128 | Source |
| --- | --- | --- | --- |
| Environment steps per training game | 306.5 | 306.8 | cells.csv env_steps / training_games |
| Learner decisions per training game | about 260 | about 259 | cells.csv lr_per_game / lr_per_interaction |
| Gradient steps per iteration (4 passes, minibatch 256) | about 260 | about 519 | arithmetic, 4 x ceil(G x 259 / 256) |

Averaged over a whole run the arms have near-equal game length (0.1 percent in environment steps, 0.5 percent in
decisions). By lesson they do not (section 1.5).

Decay constant (the exponent's slope) per unit, with 259 learner decisions per game and 306.6 environment steps per game:

| Cell | per update | per training game (d / G) | per learner decision | per environment step | per gradient step |
| --- | --- | --- | --- | --- | --- |
| S64 (G 64, d 0.005) | 0.005 | 7.81e-05 | 3.02e-07 | 2.55e-07 | 1.9e-05 |
| S128 (G 128, d 0.005) | 0.005 | 3.91e-05 | 1.51e-07 | 1.27e-07 | 9.6e-06 |
| **S128g (G 128, d 0.010)** | 0.010 | **7.81e-05** | 3.02e-07 | 2.55e-07 | 1.9e-05 |

Half-lives (the time for the rate to halve, `ln 2 / d` updates):

| Cell | updates | training games | learner decisions | environment steps |
| --- | --- | --- | --- | --- |
| S64 | 138.6 | 8,872 | 2.30 million | 2.72 million |
| S128 | 138.6 | 17,745 | 4.60 million | 5.44 million |
| S128g | 69.3 | 8,872 | 2.30 million | 2.72 million |

(These use the run-average game length; in a given lesson the interaction half-lives differ, section 1.5.)

**Confirmed value: d = 0.010 for S128g.** Reasoning: d / G must equal 0.005 / 64, so d = 0.005 x 128 / 64 = 0.010. The
owner's step (t counts updates, so doubling games per update needs a doubled d) is correct. The withdrawn 0.0025 would
give a quarter of the decay per game. Per gradient step, matching holds too, because both the gradient steps per game
and the decay per game match when game lengths match.

### 1.3 Recorded rate against the stage 1 data

The stage 1 median rate at promotion (stage2.csv criterion 3): S64 6.02e-4, S128 7.69e-4, ratio 1.278 against the 1.25
threshold (eight runs per arm, ten lessons each pooled; this is a median over lessons and runs, not a per-seed
statistic). S128 leaves lessons at higher rates because it spends half the decay per game.

What S128g would do is not known. As arithmetic only: if S128g needed the same number of iterations per lesson as S128
(about 109), its rate at promotion would be about the square of S128's decay factor, a median near 5.9e-4, within 2
percent of S64's. That assumes the faster decay does not change how many iterations a lesson takes, which is exactly
what stage 2 would measure.

### 1.4 Promotion timing, and why matching per game is not matching at promotion

- S64 lessons took 122.2 iterations (7,818 games) on average; S128 lessons took 108.9 iterations (13,941 games). S128
  needed 0.89 times the iterations and 1.78 times the games of S64, not 2.0.
- At promotion the decay factor (mean-lesson arithmetic) is exp(-0.005 x 122.2) = 0.54 for S64 and exp(-0.005 x 108.9)
  = 0.58 for S128.
- If S128g's lessons took S128's 108.9 iterations it would leave at exp(-0.010 x 108.9) = 0.34, lower than S64's 0.54,
  because S128 used 1.78 times S64's games and S128g's decay is per game. The matching per game holds at matched
  games; runs do not leave at matched games.
- Each promotion resets the clock, and promotions fall at different iteration counts in every run. The rate trajectory
  of a run is a sawtooth with a different tooth length per lesson. Matching the decay per game matches the slope, not
  the saw.
- A forced promotion (patience 1,000 iterations) comes after 64,000 games at S64, 128,000 at S128 and S128g. The rate
  there is 6.7e-6 (S64 and S128, exp(-5)) and 4.5e-8 (S128g, exp(-10)). The lesson schedule has no floor. Forced
  promotions are rare (stage 1: 0 in 8 S64 runs, 2 in total in the 8 S128 runs, both in one run, seed 44).

### 1.5 Game length: per-game matching against per-interaction matching

Mean decisions per training game by lesson, pooled over the eight runs of each arm (stage 1 learning.json,
`extra_learner_decisions` over games):

| Lesson | S64 | S128 | S128 / S64 |
| --- | --- | --- | --- |
| survive | 482.9 | 463.6 | 0.96 |
| survive the rules | 562.6 | 566.4 | 1.01 |
| hunt 1 passive | 214.9 | 260.7 | **1.21** |
| hunt 1 aggressive | 92.3 | 92.4 | 1.00 |
| beat 1 | 180.2 | 212.6 | 1.18 |
| beat 3 | 226.0 | 226.9 | 1.00 |
| beat 7 | 251.7 | 253.3 | 1.01 |
| beat 11 | 268.4 | 277.9 | 1.04 |
| beat 23 | 297.5 | 297.4 | 1.00 |
| generalise | 280.0 | 282.7 | 1.01 |

In most lessons the two arms have the same game length. In the passive-hunt and beat 1 lessons the 128-game arm's
games are 18 to 21 percent longer (a difference between learners at different skill and at different times, not a
property of the batch size). In those lessons S128g's decay per learner decision is 17 to 21 percent smaller than
S64's. So d = 0.010 matches per game exactly and per interaction approximately and unequally across lessons. The
analysis reports the realised rate per interaction (stage 1 columns `lr_per_game`, `lr_per_interaction`) for S128g too.
The 21 percent lesson is also the lesson that took the most games (S64 about 19,900 games, S128 about 46,200): so the
mismatch sits where most of the training is.

## 2. Learning-rate trajectories

Table of the rate (units 1e-4, base rate 10) against training games since promotion, from the real function
(docs/research/program/analyses/scripts/exp6f_stage2/lr_trajectories.py, which also draws
docs/research/program/analyses/figures/exp6f_stage2_lr_trajectories.png).

| Training games since promotion | S64 | S128 | S128g |
| --- | --- | --- | --- |
| 0 | 10 | 10 | 10 |
| 3,840 | 7.41 | 8.61 | 7.41 |
| 7,680 | 5.49 | 7.41 | 5.49 |
| 15,360 | 3.01 | 5.49 | 3.01 |
| 25,600 | 1.35 | 3.68 | 1.35 |
| 64,000 | 0.067 | 0.82 | 0.067 |
| 128,000 | 0.00045 | 0.067 | 0.00045 |

S64 and S128g lie on one curve against games. Against iterations S128 and S64 share a curve and S128g falls twice as
fast. The realised median rate at promotion in stage 1 is 6.02e-4 (S64) and 7.69e-4 (S128), above. For S128g there is
no measurement.

## 3. Mechanism map

"Isolates" means the contrast changes only that factor.

| Mechanism | S128g vs S128 (same G 128, d 0.010 vs 0.005) | S128g vs S64 (G 128 vs 64, equal decay per game) | Verdict |
| --- | --- | --- | --- |
| Data per PPO update | equal (128) | differs (128 vs 64) | Changed only in the S64 contrast, together with all rows below |
| Updates per training game | equal | differs (half as many at 128) | Confounded with data per update in the S64 contrast |
| Interactions between evaluations (window of 5 iterations, 6 validation games per iteration) | equal | differs (twice as many games per window at 128) | Confounded; stage 2 cannot separate it |
| Chances to show mastery (looks at the window and confirmations per million interactions) | equal | differs (stage 1 looks per million interactions, cells.csv: S64 60.1, S128 29.9) | Confounded; only recorded |
| Sample exposure before forced promotion (patience 1,000 iterations = 64,000 vs 128,000 games) | equal | differs | Confounded; also S128g decays to exp(-10) there |
| Decay per update | differs (0.010 vs 0.005) | differs (0.010 vs 0.005) | Not matched per update in either contrast; the S64 contrast is matched per game instead |
| Decay per training game | differs (2x) | **equal** | Isolated by the S128g vs S128 contrast at fixed batch size |
| Decay per interaction | differs (2x, in total) | **equal on average, not per lesson** (section 1.5) | Approximately isolated; the residual is measured |
| Policy lag within an update (about 520 against 260 gradient steps per batch per update, which changes clipping and staleness) | equal | differs | Confounded with data per update; not isolated by any arm |
| Update frequency (gradient steps per interaction) | equal | equal (fixed minibatch 256, 4 passes) | Held equal; not varied |

What stage 2 isolates: **a doubling of the decay at 128 games per update** (S128g vs S128; this changes decay per update, per game and per interaction together, so it is not by itself "the decay clock"). The per-game reading comes only from the comparison with S64. Also: whether S128 vs S64's difference shrinks when
decay per game is matched (S128g vs S64). What stays confounded: data per update, evaluation cadence, chances to show
mastery and patience in games, which move together in every 128 against 64 contrast. Those are RQ-082 and need the
follow-up in section 5. The first contrast has the cleaner interpretation; the second is informative only as a
"batch package at equal decay per game", never as "batch size". The pre-registered reading in EXP6F_DESIGN section 8
already limits the second claim in the same way.

## 4. Stage 2 power and precision

Stated as precision, not a promise. The contrasts are paired by seed (the cells share a seed's start). The paired-t
95 percent interval half-width is `t(0.975, n - 1) x SD / sqrt(n)`. The SDs are the seed-level SDs of the stage 1 simple
contrast S128 - S64 (SD = se x sqrt(8), from an_corrected/contrasts.csv, n = 8): O1 3.31 wins, O2 529 iterations, O3 0.334
(log), O4 0.410 (log). These come from a different pair of arms than S128g vs S128, whose SD is unknown; a "cushion"
column inflates them by 25 percent. O3 and O4 are on the restricted-geometric-mean scale.

| Outcome (margin) | n = 8 | n = 12 | n = 16 | n = 8, SD +25% |
| --- | --- | --- | --- | --- |
| O1 (5 wins) | 2.77 (0.55 x margin) | 2.11 (0.42) | 1.77 (0.35) | 3.46 (0.69) |
| O2 (250 iterations) | 443 (1.77) | 336 (1.35) | 282 (1.13) | 553 (2.21) |
| O3 (log 1.25 = 0.223) | 0.280 (1.25) | 0.212 (0.95) | 0.178 (0.80) | 0.349 (1.57) |
| O4 (log 1.25 = 0.223) | 0.343 (1.54) | 0.261 (1.17) | 0.218 (0.98) | 0.429 (1.92) |

The proxy and its limits. The SDs are those of S128 - S64, not of any S128g contrast. The 25 percent cushion is arbitrary, not
estimated. Censoring is ignored: the intervals assume complete data. Pairing is weak (correlations in section 7), so
the intervals are close to unpaired-scale ones. "Seeds beyond 8 need new S64 and S128 runs" applies only to the S64
contrast and to a paired reading; S128g against S128 needs the same for S128.

How to read it.
- A half-width above the margin means the interval cannot lie inside plus or minus the margin even for an estimated
  difference of zero. At 8 seeds that is the case for O2, O3 and O4: stage 2 cannot establish that S128g is
  equivalent to S128 or S64 on those outcomes, and a null result would be inconclusive, not zero.
- It can identify a large effect: an O3 difference of log 1.5 or more would have an interval excluding zero.
- O1 at 8 seeds has half-width 0.55 times the margin, so equivalence is possible if the estimate is within about 2.2
  wins of zero.
- Reaching half-width at or below the margin on O3 and O4 needs about 16 seeds. 12 seeds reaches it on O3 only.
  Seeds beyond 8 require comparator runs at the new seeds too (section 7).
- Censoring (some runs not reaching the criterion) widens these intervals; stage 1 S128 and S64 reached the criterion
  in 8 of 8 runs each (at the common horizon S64 had 8 of 8 O3 and O4 events and S128 had 7 of 7 uncensored events with one run censored there), so little censoring is expected, but a faster decay could slow learning.

## 5. Follow-up proposal (separate; independent of decay; needs approval)

Not part of stage 2. This answers RQ-082 (cadence and patience matched by samples rather than iterations). One factor
at a time, from the stage 1 S128 cell as the baseline, so that it does not depend on the decay value that stage 2 may
select.

**What has to be built first (a code change and a version bump):** options to count the curriculum clocks in games, not
iterations: a patience in games, a validation cadence (evaluate every k-th iteration) and a window counted in
evaluations. This is a runner and trainer change that triggers the planning gate (three or more files) and a new
software version. Until then the arms below are specification, not runnable. Exact settings are to be fixed
when the option exists; they are labelled "specified in games".

**Baseline (no new runs):** S128, seeds 39 to 46 (stage 1, 8 runs; mean 1.42 h each). If the new version changes any
learning columns, the baseline must be rerun on it (the calibration approach of EXP6F_DESIGN section 7).

| Arm | One factor changed from S128 | Matches S64 in |
| --- | --- | --- |
| P (patience) | lesson patience in games: 500 iterations (64,000 games, S64's) | forced-promotion point in games |
| V (evaluation samples) | validation games per iteration 12 instead of 6 (same evaluation games per training game) | evaluation samples per training game |
| W (window) | the window counted in games: window of 2.5 iterations of 128 games is not whole; use evaluation every iteration, window 3 and 2 as a bracket if the owner wants the exact match, or a window counted in evaluations | interactions between evaluations |
| A (all three) | P, V and W together | the whole curriculum clock, with the batch still 128 |

An additive reading (the sum of P, V and W against A) needs the four arms to share seeds. P is expected to differ
from the baseline only in runs with a forced promotion, which occurred in 1 of 8 stage 1 S128 runs (two forced promotions in seed 44), so P is
unlikely to be informative at 8 seeds; this is a reason to keep it small (or to drop it) and not a reason to run
more seeds before looking.

**Outcomes:** O1 to O4 as in 6F (same margins), plus forced promotions, confirmation failures, looks per million
interactions and the realised rate per game and per interaction. Reporting standard of decision item 5.
**Seeds:** 39 to 46 (paired with the baseline).
**Cost:** per arm about 8 x 1.4 = 11.4 h expected (stage 1 S128 mean), up to 8 x 2.5 = 20 h conservative; V adds
validation games (about 3 to 6 percent more wall clock, a rough figure from eval_share 6.2 percent). Arms V, W and A:
about 34 h expected, 60 h conservative; with P, about 46 h and 80 h.
**Dependencies:** RQ-082 (priority 3, proposed); the code option; a budget check against COMPUTE_BUDGET.md; stage 2 is
not required, but if stage 2 finds that decay per game matters, A should be repeated at the decay clock that stage 2
supports. The 0.12.3 calibration comparisons must be repeated on any new version.

## 6. Cost

Stage 1 elapsed hours per cell from the ledger (results/exp6f_stage1.ledger.json; wall clock as recorded, so the stage 1
sleep intervals described in analyses/EXP6F_LOG.md are included): S64 0.49 to 1.19 h (mean 0.86), S128 0.59 to 2.54 h
(mean 1.42), C64 mean 1.96, C128 mean 3.77.

**S128g, 8 seeds.**
- Expected: the S128 cost, 8 x 1.42 = 11.4 h, if the faster decay leaves the number of iterations unchanged. The S128
  average is a lower bound if a decay twice as fast slows learning; 6D's decay 0.005 against none lengthened nothing
  in games (it reached the criterion sooner), but a faster decay has not been tried at this scale.
- Conservative: 1.5 to 2 times, 17 to 23 h. The earlier range was 12 to 32 h (EXP6F_DESIGN section 8); I keep 32 h as
  the planning figure for the cap and 23 h as the conservative estimate.
- A single cell can be stopped at the per-cell limit of 12 h; none of the 32 stage 1 cells exceeded 6.05 h.

**Contemporaneous reference reruns.**
- Four S128 cells: expected 4 x 1.42 = 5.7 h, at most 10 h (four slow cells).
- Together with S128g: about 17 h expected, 33 h conservative.

**Recommendation on the reruns.**
- For O1 to O3 they add no statistical information. The calibration rerun (analyses/EXP6F_CALIBRATION.md) reproduced
  6D's d_sched_s28 on 0.12.3 identically in all 27 learning columns at all 858 iterations, so a rerun of a stage 1 seed
  would return the same iteration count, interactions and tournament result. The only use is a free correctness check
  that the code is still the code. O1 to O3 do not drift with the machine.
- O4 (hours) does drift. Seconds per iteration on the same survive lesson (a workload that is the same in every cell)
  ranged within a condition from 1.86 to 3.19 (S64) and from 3.6 to 5.5 (S128) over the three days of stage 1
  (corrected runs.csv). That is a factor up to 1.7, and the 0.12.3 calibration found 6.6 percent in median seconds per
  iteration, 11.9 percent in total, with competing load. That variation is the same size as the margin (25 percent)
  in a smaller form, so an O4 comparison of S128g against S128 cells run weeks earlier is weak.
- Recommendation: run four S128 reference reruns for O4 only, at randomly chosen seeds (drawn with a recorded
  generator before the first cell, not chosen by outcome), interleaved with the S128g cells; and record the survive-lesson
  seconds per iteration of every S128g cell as a free per-cell calibration. If the owner wants to save about 6 h, the
  alternative is S128g's O4 reported as secondary with the drift range stated. The reruns' trajectories must match
  stage 1's bit for bit; a mismatch is a finding about the software or the environment, to be stopped on.
- Budget. COMPUTE_BUDGET.md section 6.7 gives about 135.92 h remaining on elapsed time and 139.98 h on active time.
  The 204.6 h in EXP6F_DESIGN section 9 predates the calibration and stage 1 and is superseded.
- Worst case: 8 cells at the 12 h per-cell cap is 96 h, and a retry of a stalled cell can double a cell's cost.
  The conservative 17 to 23 h figure ignores a slow-learning tail (a few runs far slower than S128's mean).

## 7. Seeds and analysis plan

**Seeds are not a proposal.** The frozen design registers stage 2 at S4, seeds 39 to 46 (EXP6F_DESIGN.md section 1,
and section 8, "Its plan": eight cells at seeds S4). They were fixed before stage 1, and no S128g outcome is known.
S3 (31 to 38) stays reserved for experiment 7.

**What reusing the seeds does and does not buy.** The same seed means the same initial weights and the same first
batch only. The training-game seeds and minibatch permutations come from `self.rng` and diverge after update 1.
Stage 1's seed-level correlations between S128 and S64 were O1 0.55, O2 0.21, O3 0.11, O4 0.23. So the reuse saves
cost (the S64 and S128 cells at new seeds, about 18 h) and gives only modest pairing precision. The stage 1 S128 and
S64 runs are not independent evidence for the stage 2 contrasts, and they are not pooled with them. The stage 2
contrasts are treated as a blocked comparison with seed as a block or random effect, as in stage 1.

**Contrasts and multiplicity (proposed for the owner to freeze).**
- Primary, pre-specified: S128g against S128 (a doubling of the decay at 128 games per update).
- Secondary: S128g against S64.
- Multiplicity: Holm over the two contrasts within each outcome (O1 to O4), alpha 0.05. The two contrasts are not
  pooled across outcomes. The reporting standard of decision item 5 applies.
- Labels: the decision to run stage 2 is data-dependent (it follows stage 1's criteria), and the S128g against S128
  question was selected by stage 1's results. The stage 2 findings are therefore confirmatory only for the
  pre-specified contrast on new runs, and carry that selection in their write-up.
- More precision: a new seed batch (47 to 54) with all three arms (S64, S128, S128g), analysed jointly over seeds
  39 to 54 under a rule fixed before it runs. Extra cost for S64 and S128 at those seeds: 8 x (0.86 + 1.42) = 18 h on
  top of S128g. Not recommended unless the owner wants more precision than section 4 shows.
- Checked 2026-12-25: only the registry statement that 39 to 46 are S4 and that the highest earlier training seed
  was 30; I did not re-scan run folders.

## 8. Proposed registry changes

Proposals only; no registry file was edited.

1. **EXPERIMENT_REGISTRY.yaml**, new entry EXP-6F-S2 (status proposed): name "Experiment 6F stage 2: S128g, decay matched per
   training game"; question as in EXP6F_DESIGN section 8; arms S128g with S128 and S64 comparators; seeds 39 to 46 (S4, registered in EXP6F_DESIGN section 8);
   contrasts and multiplicity as in section 7; manifest and analysis not yet written; design page this file.
2. **RESEARCH_QUESTIONS.yaml**: add to RQ-082 `artefacts` this page's section 5 and update `compute` to
   "about 34 to 60 h for arms V, W and A, plus a code change"; add a note to RQ-078 (stage 2's contrast on the decay
   clock, if it exists).
3. **RESEARCH_DECISIONS.md**: record the owner's item 3 result: the decay value 0.010 is confirmed from the code by
   this page, and the matching holds per game, not per interaction (section 1.5).
4. **FINDINGS.md**: no new finding row. The facts here are verification, not results. If wanted, a short
   non-result note under the 6F finding: "S128g decay per game verified; reruns needed only for O4".
5. **COMPUTE_BUDGET.md**: add a planned line for stage 2: 11 to 23 h for S128g plus 6 to 10 h for four reruns,
   against a 32 h planning figure for S128g; and a follow-up line (arms V, W and A) as proposed only.
6. **docs/README.md** table: add `tests/test_lr_decay_clock.md` (the lesson schedule's clock: half-lives, per-game matching
   and the reset), and CHANGELOG.md under Unreleased, Added: "tests/test_lr_decay_clock.py: pure-maths tests of the lesson
   schedule's clock for the S128g design review; no behaviour change".
7. **Files created by this lane:** designs/EXP6F_STAGE2_DESIGN.md (this page), tests/test_lr_decay_clock.py,
   docs/tests/test_lr_decay_clock.md, analyses/scripts/exp6f_stage2/lr_trajectories.py and
   analyses/figures/exp6f_stage2_lr_trajectories.png.

## 9. What was not done

- No S128g run exists, so every statement about S128g's rate at promotion, duration or outcome is arithmetic.
- The interaction column used learner decisions per game from the recorded ratio of two means, not per-run values.
- The power figures use S128 - S64's SD as a stand-in for the unknown S128g contrasts' SD.
- The follow-up needs code that does not exist.
