# Experiment 6 design: the PPO learning levers, one per stage

*Independently reviewed on 2026-12-07 (design and statistics reviewer; report in the session scratchpad, summary in RESEARCH_DECISIONS.md): arithmetic, flags and methodology confirmed; two section 1.6 figures corrected. Status: the pilot may run; the confirmatory stages run after the pilot's five checks and the owner's approval of COMPUTE_BUDGET.md.*

**Status:** draft for independent design review, 2026-12-07. Written by the experimental design and statistics
role against the mandate in [../RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md) (Standards). Nothing in this
document has been run; the compute plan is [../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md).
**Code:** release 0.12.0, commit `15deb68`. The options under test exist since that release:
`PPOConfig.target_kl` ([../../../training/ppo.md](../../../training/ppo.md), the `PPOConfig` table and the
"Target KL and the k3 estimator" paragraph) and `RLConfig.lr_schedule`, `lr_min`, `lr_horizon`, `lr_lesson_decay`
([../../../training/reinforce.md](../../../training/reinforce.md), the `RLConfig` table and
`scheduled_learning_rate`). Their unit tests are `tests/test_ppo_options.py`.
**Stages:** fixed by the owner on 2026-12-07 ([../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md), second
bullet): 6A target-KL early stopping, 6B learning-rate schedules, 6C the curriculum-aware (lesson) schedule,
6D interactions, 6E larger rollout batches; each judged on samples consumed and on wall clock, the speedup spent
on seeds; "five seeds is a starting design, not a guarantee".

## 1. What every stage shares

### 1.1 The control and the conditions

The control is experiment 5b's 64-game cold PPO cell, block 1 of
[../../../../experiments/run_experiment5b.sh](../../../../experiments/run_experiment5b.sh): `run_comparison.py
--methods ppo --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000
--games 75 --workers 6 --min-free-gb 5 --extend-iterations 3000 --config reward.discount=0.995` with the cold
settings `episodes_per_epoch=64`, `entropy_bonus=0.001`, `retention_games=5`, and the 0.11.1 rules through the
runner's defaults (alpha 0.01, margin 0.03, alpha spending, 60 confirmation games, validation seeds rotating every
iteration; [../../../results/batch64/README.md](../../../results/batch64/README.md), the Command line). Its four
finished runs at seeds 16, 19, 20 and 21 won 11, 9, 5 and 12 of 75 solo games, met the criterion twice (iterations
1,808 and 2,836) and ran to the 3,150 cap twice
([../../../results/batch64/cells_batch64.csv](../../../results/batch64/cells_batch64.csv)). Every arm of every
stage changes exactly one setting of this command (6D: two) through `--cold-set`, which parses a bare word such
as `cosine` as a string (`experiments/run_comparison.py`, `parse_settings`, the `ast.literal_eval` fallback).

Two deliberate departures from 5b, both justified:

1. **`lr_horizon` is set explicitly to 3150** in every schedule arm. `None` means the trainer's `epochs`, and the
   comparison runs 150 iterations first and extends by up to 3,000 afterwards
   ([../../../training/reinforce.md](../../../training/reinforce.md), Gotchas: "`lr_horizon` is in epochs of this
   trainer, not iterations of a comparison"). Left at `None`, a linear schedule would reach its floor at iteration
   150. The pilot (section 5) checks the `extra_learning_rate` column across the 150-iteration boundary.
2. **The code is 0.12.0, not 0.11.1.** The golden baseline proves the games and the PPO update are bit-identical
   ([../../../../CHANGELOG.md](../../../../CHANGELOG.md), 0.12.0, Added), but the goldens cover one and four
   workers over two epochs, not a 3,150-iteration comparison run on six workers. The pilot's control arm replays
   the first 300 iterations of the archived `batch64_s16` run; if its `learning.json` rows agree, the four 5b cells
   join the control at the screening seeds and are not rerun (section 5, check 2). If they do not agree, the control
   is rerun at all five screening seeds and the disagreement is a finding for 0.12.1.

### 1.2 Experimental unit, seeds, pairing

The unit is one training run (one `--seed`): one trainer, one curriculum ladder, one champion, one 75-game solo
tournament and one 75-game six-copy population tournament. Games within a run are not units; copies within a
population game are not units.

Seeds are shared across arms within a stage so that every arm sees the same arena draws and the same rotating
validation panel at the same iteration numbers, and the analysis reports the paired difference by seed. The
power calculation does **not** assume pairing helps, because the finished data say it does not: in the legality
pair at four seeds the per-seed differences were +10, +7, -7 and 0 wins (sd 7.6) while the single-arm sds were 3.9
and 5.3; the seed correlation is -0.36
([../../../results/legal_mask/cells_legal_mask_seeds.csv](../../../results/legal_mask/cells_legal_mask_seeds.csv)).
The training noise of a 3,150-iteration run swamps what the seed fixes. Pairing stays for control, not for
variance reduction.

- **Screening seed set S1 = {16, 19, 20, 21, 22}.** 16 to 21 are the frontier's and 5b's seeds; 22 was the frontier's
  fifth seed ([../../../results/frontier/paper.md](../../../results/frontier/paper.md), section 6). All five have
  been looked at in earlier experiments; they are used to rank levers, never to confirm one.
- **Confirmatory seed set S2 = {23, 24, 25, 26, 27, 28, 29, 30}.** No run in `results/` has used them (188 folders
  listed on 2026-12-07; the seeds in their names are 0, 16, 19, 20, 21, 22). S2 is touched by 6D and 6E only.

### 1.3 Outcomes, and learning efficiency against computational efficiency

| Role | Outcome | Measured as | Censoring |
| --- | --- | --- | --- |
| Primary, efficiency | Training samples to the win criterion | iterations to the criterion x 64 games (x about 4,700 environment steps a game, section 1.4) | right-censored at 3,150 iterations (201,600 games) |
| Primary, competence | Solo tournament wins | wins of 75 against 23 voting brains, per run | none |
| Powered efficiency proxy | Ladder climb | iterations to **enter** beat 23 (4 of 4 control runs did: 2,362; 2,566; 1,710; 1,745) and per-lesson durations from `promotions/promotions.csv` | per-lesson durations censored at the 1,000-iteration patience |
| Secondary | Wall clock | hours to the criterion (censored) and total hours; iterations per hour | as above |
| Secondary | Population wins | of 75 six-copy games | none |
| Diagnostics | `extra_kl`, `extra_update_epochs`, `extra_early_stopped`, `extra_learning_rate`, entropy, forced promotions, confirmation attempts | per learning row and per ledger | none |

Learning efficiency is competence per training game; computational efficiency is competence per wall-clock hour.
For 6A to 6D the two coincide, because the update is 0.3 percent of an iteration under cProfile
([../../../training/ppo.md](../../../training/ppo.md), the paragraph after the `PPOConfig` table) and every arm
plays 64 games an iteration: a lever can only change wall clock by reaching the criterion sooner. 6E is the one
stage where they separate (128 games cost 8.05 s an iteration against 4.41 s; section 1.4), and it reports three
budget bases.

### 1.4 Budget bases

The unit costs are the 0.12.0 release benchmark on the author's Apple M1 (warm medians, six workers: 16 games
1.65 s an iteration, 64 games 4.41 s, 128 games 8.05 s; the release report's section 07 table, repeated in
[../../../../CHANGELOG.md](../../../../CHANGELOG.md) under 0.12.0) and its throughput line: about 70,000
environment steps a second at 14.5 to 15.5 games a second, so about 4,700 steps per game (the profiler's smoke run
on [../../../experiments/profile_training.md](../../../experiments/profile_training.md), "How to use it", gives
6,073 steps/s at 1.32 games/s, 4,600 a game). `run_comparison.py` does not record environment steps, so samples
are reported in training games and converted to steps at 4,700 +/- 200; a step-exact count would need the
profiler's counting hook in the runner (a 0.13 item, not a blocker).

| Comparison | Budget basis | Why |
| --- | --- | --- |
| 6A, 6B, 6C, 6D against control | equal updates = equal games = equal wall clock (the 3,150 cap) | same batch size everywhere |
| 6E, 128 against 64 | equal updates (both at the 3,150 cap; the tournament is only available here) | the cap is in iterations |
| 6E | equal samples: the 128 arm read at 1,575 iterations | 1,575 x 128 = 3,150 x 64 games |
| 6E | equal wall clock: the 128 arm read at 1,725 iterations | 3,150 x 4.41 / 8.05 |

The two mid-run readings of 6E use the ladder and the criterion time only (the runner tournaments the final
champion, not a checkpoint); the tournament comparison in 6E is at equal updates and says so.

### 1.5 Variance from the finished runs

- Solo wins of 75, 64-game cold PPO: 11, 9, 5, 12; mean 9.25, sd 3.10 (n = 4). From four runs the sd is itself
  uncertain (chi-square 95 percent interval 1.8 to 11.6). The frontier's 44 cold learners at 16 games give a
  within-setting residual sd of 2.41 over 11 settings
  ([../../../results/frontier/cells_frontier.csv](../../../results/frontier/cells_frontier.csv)), which anchors
  the lower side. The plan uses 3.1 and re-estimates after the first stage's control (section 3, rule 4).
- Binomial sd of 75 games at rate 0.123 is 2.85, so the between-run sd of 3.1 shows mild overdispersion (variance
  ratio 1.18, four runs): pooled-count tests are reported but the run-level test is the one that confirms.
- Criterion events: 2 of 4 control runs, 1 of 44 cold learners at 16 games
  ([../../../results/frontier/cells_frontier.csv](../../../results/frontier/cells_frontier.csv), `crit` column).
- Ladder climb (iterations to enter beat 23): mean 2,096, sd 434 (n = 4), from the four ledgers under
  `docs/results/batch64/cells/batch64_s<seed>/promotions/promotions.csv`.
- Per-lesson durations pooled over the four ledgers (mean, sd, in iterations): survive 125 (44); hunt 1 passive
  407 (186); beat 1 472 (390); beat 3 449 (455); beat 7 552 (518); beat 23 608 (403). Each run was forced once or
  twice by the patience, so these distributions have a mass at 1,000.
- Confirmation attempts per run: 116, 153, 60, 99 (60 games each), from the same ledgers.
- Imitation control on the same seeds: 4, 2, 3, 5 of 75 (identical across the frontier's eleven settings at a
  seed, since imitation does not read the reward); it is not rerun.

### 1.6 Sample size

Practical significance threshold for the competence outcome: **5 wins of 75 (0.067)**. That is the size of the one
lever the project has confirmed, the batch size: cold PPO at 16 games averaged 3.25 wins over 44 frontier runs,
at 64 games 9.25 over four (6.0 wins), and it is the gap between the 64-game pooled rate (0.123) and the imitation
control (0.047) that 5b could not clear after correction. A lever that moves the arm by less than the batch size
did is not worth a default change on its own.

Two-sample t-test, two-sided, power 0.80, sd 3.1:

```
n per arm = 2 (z_0.975 + z_0.80)^2 (sd / delta)^2 = 2 x (1.96 + 0.84)^2 x (3.1 / 5)^2 = 2 x 7.84 x 0.384 = 6.0
with the noncentral-t correction (df = 2n - 2):       n = 8  (power 0.85 at alpha 0.05)
Holm's first step for two levels in a stage (alpha 0.025):  n = 9  (power 0.82)
delta = 4 wins at alpha 0.025:                            n = 13
```

What five seeds detect at 80 percent power: a difference of **6.3 wins** at alpha 0.05 and **7.3 wins** at alpha
0.025, i.e. only an effect as large as the batch-size effect itself. Eight seeds detect 4.7 (alpha 0.05) and 5.3
(alpha 0.025). In a 2 x 2 factorial at eight seeds a cell (6D), a main effect pools 16 runs against 16 and detects
about 3.2 wins at alpha 0.05 and 3.6 at alpha 0.0167 (three tests); the interaction contrast has four times the
variance of a main effect (twice its standard error) and detects about 7.1 to 7.5 wins at the Holm-adjusted alpha of
0.0167 the stage uses for its three tests (the independent design review of 2026-12-07 corrected an earlier 6.1,
which had used alpha 0.05 and half the variance).

Time-to-criterion: a log-rank test needs about `4 (z_a + z_b)^2 / ln(HR)^2` events, 65 for a hazard ratio of 2 and
26 for 3. A stage at five against five with the control's 50 percent event rate yields five to eight events, so
within a stage the criterion time is exploratory, reported with Kaplan-Meier curves and the restricted mean
(section 1.7). Over the whole campaign (about 60 to 70 runs on 64 games, 30 to 40 events expected) the pooled
"any improvement against control" test can detect a hazard ratio of about 2.7.

Ladder climb (sd 434 iterations): a difference of 500 iterations (one quarter of the climb, half a patience
window) needs 13 per arm at alpha 0.05; with the same exact noncentral-t method as the wins figures, five seeds
detect about 879 iterations and eight about 654 (the asymptotic z-formula gave 770 and 600; the design review of
2026-12-07 made the two consistent).

**Decision.** Screen 6A, 6B and 6C at five seeds (S1): ranking, not confirmation, with the four 5b cells as four
of the five control seeds if the pilot's reproduction check passes. Confirm 6D and 6E at **eight seeds** (S2)
with their own fresh control. Five seeds everywhere is the owner's starting point and is costed alongside in
[../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md); at five seeds 6D can confirm only an effect of six wins or more.

### 1.7 Analysis plan, common to every stage

1. **Competence.** Per-run solo wins by arm: Welch's t-test against the control (Mann-Whitney alongside as a
   check on the small n), the paired-by-seed differences with a bootstrap interval over seeds, and the pooled
   count with a Wilson 95 percent interval and Fisher's exact test against the control's pooled count. Holm
   correction over the comparisons in the stage (two in 6A to 6C, three in 6D, one in 6E). The run-level test is
   the confirmatory one (section 1.5, overdispersion).
2. **Efficiency.** Kaplan-Meier curves of iterations (and games) to the criterion by arm with right-censoring at
   3,150; log-rank test; the difference in restricted mean time to criterion at 3,150 with a bootstrap interval
   over runs. Ladder climb by Welch's t-test on iterations to enter beat 23. Per-lesson durations: a stratified
   log-rank over lessons with the 1,000-iteration patience as censoring, bootstrapped over runs because a run
   contributes up to nine lessons.
3. **Wall clock.** Hours to criterion and total hours as in 2; iterations per hour descriptively, with the
   launch-day `profile_training.py --quick` figure stated so the machine's speed that week is on record (the
   release report's recommendation).
4. **Mechanism.** The diagnostics of section 1.3 by arm, descriptively, with the charts the runner already draws.
5. **Effect sizes with intervals, always**; a result is "no evidence" when the interval covers both 0 and the
   threshold, "evidence of a negligible effect" only when the interval excludes +5 wins.
6. **Bootstrap** is over runs (the unit) in every place games or lessons are pooled.

Success criteria, fixed before any run: an arm **beats the control** when its run-level win difference is at
least 5 with Holm-adjusted p < 0.05 and its restricted-mean criterion time is not worse (point estimate). An arm
**fails** when the 95 percent interval of the win difference excludes +5. Anything else is inconclusive and is
reported as such. A screening stage's **ranking statistic** is the mean solo wins over S1, tie-broken by the
restricted mean criterion time; it is used only to pick arms for 6D.

Stopping rules: no interim looks for selection or early declaration. A stage stops early only on an engineering
failure. A cell under a watchdog of three times its expected hours (12 h at 64 games, 21 h at 128; the release
report's recommendation, pending the 0.12.1 stall detection) is killed, logged, and rerun at the same seed; no
seed is replaced or dropped. Any change to a hypothesis, level or rule after data are seen is escalated to the
owner ([../RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md), Autonomy and escalation).

Exploratory against confirmatory: 6A, 6B and 6C are **screening** stages; their results motivate 6D's arms and
are never reported as confirmed. 6D and 6E are **confirmatory**; their arms are named in
[../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) before the first S2 run starts, from S1 data only. The pilot
is a **pilot**: engineering checks and the KL calibration, no outcome claims.

## 2. The stages

### 2.1 Stage 6A: target-KL early stopping

**Question.** Does stopping PPO's update passes once the k3 KL estimate crosses a target make the 64-game cold
learner reach the criterion in fewer samples, or win more solo games, than four unconditional passes?

**Hypotheses.** H1 (primary): a target that stops a minority of updates reduces samples to the criterion
(hazard ratio above 1) without lowering solo wins; H2 (secondary): the same arm shows lower entropy collapse and
fewer forced promotions on beat 7 and beat 23, where the control's ledgers show 52 to 56 passed windows and no
passed batch. Alternatives: (a) the clip already bounds the drift and the target rarely fires, so the arm equals
the control (`extra_early_stopped` near zero); (b) a target that fires often reduces every update to one pass,
"REINFORCE with GAE and a clip" ([../../../training/ppo.md](../../../training/ppo.md), the "How to use it" table),
and learns slower per game; (c) the arm improves ladder time but not the tournament, because the criterion
certifies "beats luck plus the margin", not mastery ([../../../results/batch64/README.md](../../../results/batch64/README.md), Gotchas).

**Independent variable and levels.** `target_kl` in {None (control), k_mild, k_strong}, two levels because the
power at five seeds allows two comparisons and the question is a direction, not a curve. The levels are set from
the pilot's monitor arm (section 5): k_mild is the 75th percentile of the per-update KL after four passes (stops
about one update in four) and k_strong the 25th percentile (stops about three in four), each rounded to one
significant figure and recorded in the decisions file before 6A launches. Fallback if the pilot cannot run: 0.02
(the documentation's example) and 0.005. The lower limit of the mechanism is one full pass: the target is
checked after a pass, never inside one ([../../../training/ppo.md](../../../training/ppo.md), Gotchas).

**Design.** Two arms x S1 = 10 runs, plus the control (four 5b cells reused plus seed 22, or five new runs).
Confounders held: seeds, validation panel (rotating from the run seed), ruleset, batch size, discount, workers,
machine. The KL estimate reads the policy only and cannot change weights or the random stream
([../../../training/ppo.md](../../../training/ppo.md), `_kl_estimate`), so the only difference between arms is
how many passes run.

**Limitations.** The estimate is over the states the batch visited; a lesson with a small field (survive alone)
produces a different KL scale from beat 23, so one fixed target behaves differently along the ladder. That is a
finding to record, not a reason to vary the target by lesson within this stage.

### 2.2 Stage 6B: learning-rate schedules

**Question.** Does lowering the policy step size over the run (and the value step by the same factor) improve
samples to the criterion or solo wins against the constant rate of 1e-3?

**Hypotheses.** H1: a decaying rate reaches the criterion at a similar time but yields a stronger champion
(higher solo wins), because the late small steps stop the policy being knocked off a good region by one bad batch;
H2: cosine beats linear because it spends longer near the top rate while the early lessons are learned (the
survive and hunt lessons end by iteration 100 to 770 in the control ledgers). Alternatives: (a) the late small
steps starve the learner on beat 23, where the control still needed 584 to 1,000 iterations, so the criterion
comes later or never; (b) no difference, because the clip and gradient-norm clipping already bound the step.

**Levels.** `lr_schedule` in {constant (control), linear, cosine} with `lr_min=1e-4` (a tenth of
`learning_rate`, the release report's recommendation) and `lr_horizon=3150` (section 1.1). Two shapes, one floor,
one horizon: the floor and horizon are not varied because the question is whether any decay helps, and a
floor-by-horizon grid at five seeds would not be powered.

**Design.** Two arms x S1 = 10 runs plus the shared control. Confounders as in 6A. One extra: a run that stops on
the criterion before 3,150 never visits the low end of its schedule, so the schedule's effective shape depends on
the outcome; the analysis reports the learning rate at the criterion (from `extra_learning_rate`).

**Limitations.** A schedule tied to the cap is a schedule tied to this experiment's budget; the result does not
transfer to a longer run without re-choosing the horizon.

### 2.3 Stage 6C: the lesson schedule (promotion reset)

**Question.** Does restarting the step size at every curriculum promotion and decaying within a lesson improve the
time from one promotion to the next, and hence the ladder climb, against the constant rate?

**Hypotheses.** H1: within-lesson decay shortens the hard lessons (beat 1, 3, 7, 23; control means 449 to 608
iterations with a mass at the 1,000 patience) by letting the policy settle before the confirmation batches, so
fewer promotions are forced; H2: the restart at a promotion costs nothing on the short lessons (survive the rules
and hunt 1 aggressive take 5 to 73 iterations). Alternatives: (a) a restart after a forced promotion (the patience
restarts the clock like an earned one; [../../../training/reinforce.md](../../../training/reinforce.md), Gotchas)
throws away a nearly-settled policy on the next lesson; (b) the decay reaches too low a rate inside a 1,000-
iteration lesson and the learner stalls, which looks like the control's beat-7 wall.

**Levels.** `lr_schedule=lesson` with `lr_lesson_decay` in {0.005, 0.001}: half-lives of 139 and 693 iterations
(`ln 2 / decay`). 0.005 halves the rate within a short earned lesson and is a tenth by iteration 460, the mean
hunt-1-passive duration; 0.001 is at 37 percent of the top rate when the patience fires, a gentle version. The
control is the constant schedule, shared with 6A and 6B.

**Design.** Two arms x S1 = 10 runs. The per-lesson analysis (section 1.7, item 2) is the primary within this
stage because the mechanism is per lesson; the stage still reports the two primary outcomes.

**Limitations.** The lesson schedule and the curriculum are confounded by construction: its effect is only defined
under `lessons_combat` with this patience. A different patience (the fifth paper's next lever) changes what the
restart means.

### 2.4 Stage 6D: interactions

**Question.** Do the levers selected from 6A and from 6B or 6C add, interfere, or do nothing when combined, on
fresh seeds?

**Hypotheses.** H1 (confirmatory, main effects): each selected lever's main effect on solo wins is at least 5
wins on S2. H2: the effects add (no interaction). Alternative: a target-KL stop and a decaying rate both reduce
the effective step, so combined they over-damp (negative interaction).

**Arms and the selection rule, fixed now.** A 2 x 2 factorial: {control, A*, S*, A* + S*}. A* is the 6A level with
the better ranking statistic (section 1.7) **provided** its point estimate beats the control; S* is the better of
6B's best and 6C's best by the same statistic, same proviso. If no 6A level beats the control's point estimate,
6D collapses to {control, S*} (16 runs); if no schedule does, to {control, A*}; if neither, 6D is not run and the
campaign reports three negative screening stages and proceeds to 6E on the plain control. The chosen arms are
written to [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) before the first S2 run.

**Design.** Four arms x S2 (eight seeds) = 32 runs, including a fresh control at S2. Analysis: two-way ANOVA on
per-run solo wins (main effects and interaction; Holm over three tests), the same on the restricted mean
criterion time, and the pooled Fisher tests against the S2 control. Confounders held as in 6A; the S2 control is
new so that the comparison never leans on S1 data.

**Limitations.** Eight seeds a cell detect main effects of about 3.5 wins and an interaction only above 6 (section
1.6); a small interaction will be inconclusive and said so.

### 2.5 Stage 6E: larger rollout batches

**Question.** At 128 games per update, does the learner reach the criterion in fewer updates, fewer samples, or
less wall clock than at 64, and does its champion win more?

**Hypotheses.** H1 (equal updates): 128 games reach the criterion in fewer iterations (more events before the
cap) and win more solo games, extending 5's monotone ladder in batch size (experiment 5's batch block,
[../../../results/frontier/paper.md](../../../results/frontier/paper.md), section 6: 64 games met the criterion
in 812 updates at seed 16). H2 (equal samples): at 1,575 iterations the 128 arm is **not** ahead of the 64 arm at
3,150, because the gradient noise at 64 games is already low enough (the critical batch size has been passed).
H3 (equal wall clock, 1,725 iterations): the 128 arm is behind. The hypotheses are deliberately in tension: the
outcome tells which budget basis the batch size pays for.

**Levels.** `episodes_per_epoch` in {64 (control), 128}. Only one larger level: 128 x 6 workers is the largest
cell the benchmark measured (8.05 s), and 256 would double the stage again for a curve whose interesting region
is between 64 and 128.

**Design.** The base configuration is 6D's confirmed configuration (or the plain control if nothing confirmed);
the 64 arm is then 6D's corresponding cell at S2, reused, and 6E adds one arm of eight runs at 128 games. Three
budget bases (section 1.4). Minibatch size stays 256, so 128 games mean twice the minibatches per pass; that is
part of what "a larger batch" means here and is stated, not varied.

**Limitations.** The 128 arm at the cap uses double the samples; the tournament comparison is at equal updates
only. The 5b result that two 64-game champions are "a kind the 16-game cells did not produce" suggests batch size
changes behaviour as well as competence; the behaviour vectors are recorded and compared descriptively.

## 3. Staging order and dependencies

1. Pilot (section 5) within the two-hour cap. Outputs: the end-to-end check, the KL percentiles for 6A's levels,
   the reproduction verdict on the 5b control.
2. 6A, 6B, 6C in any order or interleaved; they share the control and the seed set and have no dependencies on each
   other. Launch order by cost of being wrong: 6C first (the curriculum lever is the project's own idea and the one
   most likely to need a 0.13 follow-up), then 6A, then 6B.
3. Decision point: write A* and S* (or the collapse) to the decisions file; the arms are chosen before any S2 run.
4. 6D on S2. 5. 6E on S2, inheriting 6D's base. Rule 4: after the first stage's control is in, re-estimate the sd
   of solo wins from all control runs and, if it exceeds 4.0, escalate the 6D seed count (12 per cell at sd 4.0 for
   the same threshold) to the owner before 6D launches rather than after.

Infrastructure dependency: the stages are written as launchers in the pattern of
[../../../../experiments/run_experiment5b.sh](../../../../experiments/run_experiment5b.sh) (a `saved` guard per
cell, resumable by rerunning) until the 0.12.1 orchestrator exists
([../AGENT_HANDOFF.md](../AGENT_HANDOFF.md), Resumption commands); the design does not depend on it.

## 4. Held-out evaluation policy

- Seeds 23 to 30 (S2) are never used for screening, pilots, calibration or level choice. Their first use is 6D.
- The solo and population tournaments of S2 runs are the confirmatory test panel; no setting is tuned against
  them. The runner draws the tournament's game seeds from the run seed (the same for every arm at a seed), which
  is what makes the by-seed pairing meaningful for the tournament even when it is not for training.
  *Erratum, 2026-12-07 (control-reuse validation, condition 4):* the runner plays the tournament's games at seeds
  50000 to 50074 for every run (`comparison.py`, `_play_tournament`); the run seed does not reach them. Every
  champion of every arm and seed therefore meets the same 75 solo and 75 population games. The by-seed pairing of
  tournament wins pairs training seeds on a common test panel, which is stronger than the text above describes. The
  population tournament seats six copies in the 24-tribute field (18 voters), chance 0.25, not 0.207 as the
  published pages state; see RESEARCH_DECISIONS.md (erratum pending the owner).
- S1's tournaments are selection data and are reported as such.
- Within a run, the rotating validation seeds (training-time selection and the criterion) and the tournament
  (test) are already distinct by the 0.11 rules; the design keeps the confirmation batches as the criterion's
  own test and never reads them as competence.
- A cross-tournament of experiment-6 champions against the 5b and frontier champions is experiment 7's
  (the fifth paper's inheritance list), on a fixed seed bank chosen then; it is out of scope here.

## 5. The pilot: two machine-hours

Purpose: run every option end to end through `run_comparison.py` and the report path, check the extension
boundary for the schedules, calibrate 6A's levels, and test whether 0.12.0 reproduces the archived 5b control
through the full runner. Not a variance pilot for the primary outcomes (the variance comes from section 1.5; 300
iterations reach only the survive and hunt lessons in the control ledgers).

The roadmap's shape, 150 + 300 iterations
([../RESEARCH_ROADMAP.md](../RESEARCH_ROADMAP.md), "Exp 6 pilot"), costs 4 x 450 x 4.41 s = 2.2 h of training
alone, over the cap. The pilot therefore runs **150 + 150 iterations** and a 30-game solo tournament with the
population tournament off. Four arms, seed 16, 64 games, six workers; shared flags:

```
BASE="--methods ppo --curriculum lessons_combat --iterations 150 --extend-iterations 150 --until-win 0.5 --window 5
      --lesson-patience 1000 --games 30 --population-learners 0 --workers 6 --min-free-gb 5 --seed 16
      --config reward.discount=0.995 --cold-set episodes_per_epoch=64 --cold-set entropy_bonus=0.001
      --cold-set retention_games=5"
python3 -u experiments/run_comparison.py $BASE --name exp6_pilot_control
python3 -u experiments/run_comparison.py $BASE --cold-set target_kl=10.0 --name exp6_pilot_klmonitor
python3 -u experiments/run_comparison.py $BASE --cold-set lr_schedule=cosine --cold-set lr_min=1e-4 \
        --cold-set lr_horizon=300 --name exp6_pilot_cosine
python3 -u experiments/run_comparison.py $BASE --cold-set lr_schedule=lesson --cold-set lr_lesson_decay=0.005 \
        --name exp6_pilot_lesson
```

Expected minutes per arm: 300 x 4.41 s = 22 min of iterations (validation included in the benchmark figure),
plus confirmation batches (the control ledger shows about 15 attempts in its first 300 iterations, 15 x 60 games
at about 0.06 s a game, under 1 min), the 30-game tournament and the report (1 to 2 min): **about 24 min**, four
arms **about 96 min**, leaving 24 min for a cold start and one watchdog kill (set at 40 min an arm). Run alone on
the machine with `caffeinate`, as the 5b launcher does.

Checks, each a yes or no recorded in the pilot's synthesis:

1. All four `results.csv` files exist and every learning row carries `extra_learning_rate`; the KL-monitor rows
   carry finite `extra_kl` and `extra_update_epochs` = 4 throughout (10.0 never fires); the schedule arms carry
   `extra_early_stopped` absent or false.
2. Reproduction: the control arm's first 300 learning rows equal the archived
   `results/batch64_s16_20261106_143422` run's first 300 rows (the first-budget folder for rows 1 to 150, the
   extension for 151 to 300), column by column except timing. Pass: the 5b cells join the control (section 1.1).
   Fail: the control is rerun at S1 and the difference goes to 0.12.1's reviewers.
3. The KL-monitor arm's rows equal the control's except the `kl` column (the estimator reads the policy only).
   The 25th and 75th percentiles of its `extra_kl`, pooled over the 300 updates and also split by lesson, become
   k_strong and k_mild.
4. The cosine arm's `extra_learning_rate` is continuous across iteration 150 (no jump at the extension) and
   reaches 1e-4 at iteration 300; the lesson arm's rate restarts at 1e-3 on each promotion in its ledger.
5. The watchdog never fires; peak memory and disk per run are read for [../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md).

The pilot's tournaments (30 games) are not compared with anything.

### 5.1 Outcome (run 2026-12-07 21:07 to 21:46 on 0.12.1, commit 78b57dd; F-077)

| Check | Result |
| --- | --- |
| 1 Files and extras | Pass: four `results.csv`; `extra_learning_rate` on every row; the monitor's `extra_kl` finite with `extra_update_epochs` 4 on all 300 rows; no early stop anywhere |
| 2 Reproduction of the archived control | Pass: the control's 300 rows equal `batch64_s16`'s first 300 on every key but timing and the new extras, so the four 5b `batch64` cells join S1's control (section 1.1) and plan A loses about 16 hours |
| 3 KL scale | Pass: monitor rows equal the control's except KL; k3 percentiles over 300 updates 0.0108 (25th), 0.0125 (median), 0.0144 (75th), max 0.053; by lesson survive 0.0107 to 0.0148, survive the rules 0.0151 to 0.0201, hunt 1 passive 0.0109 to 0.0138. **6A levels: k_strong = 0.011, k_mild = 0.0145**, monitor 10.0 |
| 4 Schedules | Pass: cosine continuous across iteration 150 (0.000559, 0.000555, 0.000550) and 1e-4 at 300; lesson restarts at 1e-3 at promotions (rows 128 and 202) |
| 5 Operations | Pass: no watchdog, one attempt each; 0.15 to 0.19 h an arm (0.64 h in all against the 1.6 h estimate: the early lessons field few tributes); peak memory 412 to 442 MB; 8.7 to 8.9 MB of disk a run |

The pilot's tournaments (30 games) are not compared. The per-iteration cost on the early ladder, about 1.8 s at 64 games and six
workers, is half the design's 4.41 s (the 24-tribute field); the plan's hours stay as upper figures because the later lessons and
the confirmation batches cost more, and the 5b cells' own 3.0 to 6.1 hours for 3,150 iterations are the better guide.

## 6. Limitations of the whole design

- One machine, one laptop's benchmark; wall-clock outcomes carry the machine's week (the 5b seed-16 control took
  12.8 h on a shared machine where its siblings took 3.0 to 6.1).
- The variance estimate rests on four 64-game runs; the sd's own interval is wide and rule 4 of section 3 exists
  because of it.
- The stages are screened at five seeds and so can miss levers with effects below six wins; a null screening
  result is "not detected at this size", not "no effect", and is recorded that way.
- The criterion time is a time-to-a-statistical-pass under alpha spending, not time-to-competence; a lever that
  makes the policy more stable may pass sooner without winning more, and the two primaries are reported apart for
  that reason.
- Everything is on `lessons_combat` with patience 1,000, discount 0.995 and 64 games; the levers' effects are
  conditional on that curriculum and ruleset, as the fifth paper's rule-set caveat says of every cross-experiment
  comparison.
- Samples are counted in games, not steps, until the runner records steps.
- The cold-start learner is the only learner; warm-started PPO and the other methods are out of scope by the
  owner's staging.
