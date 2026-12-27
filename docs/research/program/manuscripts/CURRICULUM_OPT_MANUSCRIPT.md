# Curriculum-Aware Optimization in Competitive Multi-Agent Reinforcement Learning: Interactions Between Learning-Rate Scheduling, Rollout Batch Size, and Sample Efficiency

Status: **provisional internal draft, 2026-12-25; updated 2026-12-26 for stage 2. Not for submission or publication without the owner's
authorisation.** It makes no novelty claim. Experiment 6F stage 2 ran (12 of 12 runs) and was accepted by the owner on 2026-12-26 after independent statistical review; its primary reading is inconclusive (analyses/EXP6F_STAGE2_RESULTS.md, F-084a and F-084b in FINDINGS.md). No section has been through external
review. The 6F stage 1 results page was independently reviewed on 2026-12-25 (PASS WITH FIXES, fixes applied) and reviewed by the owner the same day (analyses/EXP6F_RESULTS.md, status line; RESEARCH_DECISIONS.md 2026-12-25). The title is the owner's working title.

Source tags used in this draft (paths are relative to docs/research/program/ unless they start with results/):

| Tag | Source |
| --- | --- |
| [6B] [6C] [6D] [6F] | analyses/EXP6B_RESULTS.md, EXP6C_RESULTS.md, EXP6D_RESULTS.md, EXP6F_RESULTS.md |
| [CMP] | analyses/EXP6D_6F_COMPARISON.md |
| [RETRO] | analyses/RETRO_CURRICULUM_OPT.md |
| [DES] | designs/EXP6F_DESIGN.md (frozen 2026-12-21) |
| [STD] | designs/STATISTICAL_REPORTING_STANDARD.md (proposal, approved by the owner 2026-12-25, item 5) |
| [RD] | RESEARCH_DECISIONS.md, entry 2026-12-25 |
| [F-nnn] | FINDINGS.md entry |
| [LR] [LRA] [ROAD] | LITERATURE_REVIEW.md, LITERATURE_REVIEW_ADDENDUM.md, designs/CURRICULUM_OPT_ROADMAP.md section 2 |

`results/` is git-ignored, so numbers taken from `results/exp6f_analysis/` are quoted through [6F], which cites the
file each came from. A number marked "computed here" is arithmetic on a quoted value.

## Abstract (provisional)

A learner trained by proximal policy optimisation (PPO) climbs a ladder of lessons in a 24-player competitive survival
game. Each lesson is passed by a statistical test, and the final measure of success is a win criterion followed by a
75-game solo tournament. We report a sequence of experiments on how the learning rate and the number of games per
update affect the number of updates, environment interactions and hours needed to reach the criterion, and the solo
wins at the end. In two pre-registered experiments on eight fresh seeds each, a learning rate that restarts at each
promotion and decays within the lesson brought the criterion 1,455 iterations sooner on the restricted mean (6D,
interval +1,188 to +1,723) and 1,189 iterations sooner at 6F (exploratory simple contrast, interval 919 to 1,459);
all 32 runs with the schedule met the criterion, against 10 of 32 without it (descriptive counts, not pooled). The
competence effect was smaller and less certain: +4.81 solo wins of 75 in 6D (interval +3.19 to +6.43), and +0.75 for
the matched cell in 6F (interval -2.43 to +3.93). Doubling the games per update from 64 to 128 used about 33 percent
more learner interactions to the criterion on a restricted geometric-mean scale (ratio 1.327, interval 1.157 to 1.523,
Holm p 0.0027, 32 runs); the harm was shown to be non-zero but not beyond a 25 percent threshold. The conclusions are
limited to one game, one learner, one curriculum and one machine, and the main efficiency result has not been
replicated by an independent team. A confirmatory second stage and a fresh-seed confirmation are planned.
[Provisional: numbers to be re-checked against the final results pages before any use.]

## 1. Introduction

Training a reinforcement learner through a curriculum changes the problem several times during one run. Each lesson
has a different opponent mix, a different reward profile and a different data distribution. A single learning-rate
schedule that is tuned for stationary benchmarks may not suit a run whose task changes at each promotion. Likewise the
number of games collected per update (the rollout batch) trades the noise of each update against the number of
updates, and in a curriculum the promotion test, patience rule and validation cadence are all counted in updates, so
changing the batch changes what those rules mean.

This draft asks three questions in one project setting.

1. Does restarting the learning rate at each promotion and decaying it within the lesson speed up learning, and does
   it change the final competence? (experiments 6B, 6C, 6D, 6F)
2. Does collecting twice as many games per update help, hurt, or do nothing, once sample cost is counted in
   environment interactions? (6F stage 1)
3. Do the two interact? That is, does the effect of the batch size depend on the schedule? (6D, 6F)

The contributions are modest and mostly methodological (section 8): a sequence of pre-registered, seed-blocked
experiments, an analysis of time-to-criterion that handles runs that never reach the criterion, and a recorded case of
a protocol deviation (a laptop sleeping during a timed run) handled by a correction registered as primary with the
uncorrected analysis kept as a sensitivity check. **No claim of novelty is made.** Whether any of the combinations
studied here are new is to be assessed after a full literature review (section 11).

## 2. Related work

This section cites only works whose abstracts are recorded as inspected in the project's literature reviews, with the
identifier the review gives. This draft did not reopen them: each statement is the review's, limited to what an
abstract supports. Where the review gives no identifier, the gap is marked.

**Curriculum learning in reinforcement learning.** Bengio and others (2009), "Curriculum learning", ICML (identifier
not recorded in [LR]; the review notes the abstract was withheld), argue that presenting easier examples first can
speed convergence. Narvekar and others (2020), arXiv:2003.04960, give a framework separating task generation,
sequencing and transfer. Portelas and others (2020), arXiv:2003.04664, survey automatic curricula that choose the next
task from the learner's progress. In those terms the curriculum here is hand-sequenced, promotes by a pass-or-fail
test and transfers by keeping the weights [LR section 4]. Whether anything in this paper adds to that literature is
**to be assessed after a full literature review.**

**Learning-rate schedules and restarts.** Loshchilov and Hutter (2017), arXiv:1608.03983, report cosine annealing with
warm restarts improving convergence on image tasks. Smith (2017), arXiv:1506.01186, reports cyclical rates replacing a
tuned monotone schedule in supervised classification. The lesson schedule used here restarts at promotions rather than
at fixed periods; the project's reviews found no inspected work comparing a step-size reset at task switches inside an
RL curriculum with a constant or monotone schedule while holding the task sequence fixed [LRA, section on schedules,
"Gap"]. That statement is limited to the works the review inspected, so it is not a claim that none exists. **To be
assessed after a full literature review.**

**PPO and its tuning.** Schulman and others (2017), arXiv:1707.06347, introduce PPO. Engstrom and others (2020),
arXiv:2005.12729, and Andrychowicz and others (2021), arXiv:2006.05990, study how code-level and design choices
change results; the review records the latter as finding linear decay of secondary importance on stationary
benchmarks (taken from the paper's body, not re-verified [LRA]). Huang and others (2022), "The 37 implementation
details of proximal policy optimization" (ICLR blog track, no arXiv identifier in [LRA]), catalogue the details.

**Batch size.** Shallue and others (2019), arXiv:1811.03600, and McCandlish and others (2018), arXiv:1812.06162,
describe steps-to-target falling with batch size and then flattening, and a gradient noise scale that predicts the
largest useful batch. Goyal and others (2017), arXiv:1706.02677, scale the rate linearly with batch size with warm-up.
Smith and others (2018), arXiv:1711.00489, report that raising the batch can replace decaying the rate. Hilton and
others (2022), arXiv:2110.00641, note that PPO is not batch-size invariant because of how it controls update size. All
are supervised-learning or benchmark results except Hilton; none of them tests a curriculum whose promotion rules are
counted in updates.

**Reporting and seeds.** Henderson and others (2018), arXiv:1709.06560, and Colas and others (2018), arXiv:1806.08295,
document seed variance and the need for power analysis in deep RL experiments. The project's reporting standard
[STD] follows the same concern.

**Gaps in this section.** No search outside the project's reviews was done for this draft. Searches still needed:
learning-rate resets at task boundaries in curriculum RL; batch size in on-policy RL with sample cost counted in
environment interactions; censoring-aware time-to-threshold reporting in RL; competitive many-agent survival games.
Unopened or identifier-free items the project reviews mention (for example Nikishin and others 2022, Dohare and
others 2023, Igl and others 2021) are not cited here.

## 3. Environment and methods

### 3.1 The game

A game has 24 tributes on an arena. The last survivor wins; chance for one learner among 23 opponents is 1 in 24,
about 3.1 wins of 75 [6F section 2.1]. Games are seeded, so the arena draw and the opponents' random numbers are
reproducible. The opponents are "voting brains", a fixed hand-built decision rule that is not trained during these runs (its exact
rules are in docs/brain/, to be summarised here). The
game's rules and defaults are documented in README.md and docs/game.md; this draft does not restate them. Limits on
what the environment can support are in section 9.

### 3.2 The learner and the curriculum

The learner is a feed-forward policy trained cold (random initial weights, no imitation) by PPO with a clipped
surrogate objective [Schulman and others 2017, as recorded in LR]. Settings common to every run in 6D and 6F [CMP
section 1.1]: policy learning rate 1e-3, value learning rate 3e-3, 64 training games per update (128 in the larger
cells), 4 PPO epochs per batch, clip 0.2, minibatch 256, no target-KL (unless stated), discount 0.995, entropy bonus
0.001, curriculum `lessons_combat`, lesson patience 1,000 updates, win window 5, confirmation batch 60 games, 150
plus 3,000 updates (cap 3,150), 75 tournament games. The code version was release 0.12.1 for 6B (F-079), 0.12.2 for 6D and 0.12.3 for 6F (the 6C version is
not checked here); the 0.12.3 change only added step counts and no random draws [CMP section 1.1].

The curriculum is a fixed ladder of lessons. The names that recur in the results are "hunt 1 passive", "beat 1",
"beat 3", "beat 7", "beat 23", a "generalise" lesson and an open-ended final lesson [RETRO section 2; 6D]. The
ladder's definition is in the source (docs/curriculum pages); the full lesson table is **to be added** to this draft
from that page.

### 3.3 The promotion rule

A lesson ends in one of two ways. A promotion by merit needs a window of validation games (five iterations of six
validation games) to pass a significance test at alpha 0.01, and then a fresh confirmation batch of 60 games to pass
as well, with the significance level spent across attempts (docs/research/comparison.md, `alpha`, `win_window`).
A promotion by patience is forced when a lesson has lasted 1,000 updates without passing. Every lesson has the same
patience; checked in all 71 ledger rows with exit `patience` in 99 runs [RETRO section 1.1].

### 3.4 The win criterion and the tournament

The win criterion stops training when the validation win rate over the last five iterations, all played at the final
stage, passes the significance test and the confirmation batch passes too (docs/research/comparison.md, win
criterion). Each run is trained until it meets the criterion or reaches the cap of 3,150 updates. The final champion
then plays a 75-game solo tournament against 23 voting brains (outcome O1) and a six-copy population tournament
(descriptive only). Because training stops at the criterion, runs that meet it have trained for less than runs that
do not; section 9 returns to this.

### 3.5 The learning-rate schedule

With the lesson schedule the policy rate at update t after the last promotion is lr = 1e-3 x exp(-d t), with decay
d = 0.005 (half-life about 139 updates) [RETRO section 1.1; 6C]. The rate restarts at exactly 1e-3 at every promotion
[6C]. The constant cells keep 1e-3 throughout. 6B's whole-budget schedules (linear and cosine from 1e-3 to 1e-4 over
3,150 updates) are a different kind and are reported as such. The schedule code is in
hunger_games/training/reinforce.py (`scheduled_learning_rate`; [RETRO section 1.1]).

### 3.6 Outcomes

| | Outcome | Scale | Practical margin |
| --- | --- | --- | --- |
| O1 | Solo tournament wins of 75, final champion | wins | 5 wins |
| O2 | Iterations (PPO updates) to the criterion | iterations, positive = fewer | 250 |
| O3 | Learner interactions (decisions) to the criterion | log ratio, positive = fewer | log 1.25 = 0.2231 |
| O4 | Hours to the criterion, measured wall clock | log ratio, positive = fewer | log 1.25 |

Source: [DES section 3]. O2 to O4 are censored at the run cap.

### 3.7 Statistical methods

Descriptions below follow [DES sections 3 to 5], [6F section 1] and [STD].

- **Unit.** One independently trained run (one seed in one condition). Games, iterations and tournament games are not
  units. Seeds are shared across cells inside a stage so the seed is a block.
- **Design.** In 6D and 6F stage 1, four cells per seed (a 2 x 2 factorial), eight seeds, one run per cell, 32 runs.
  Cell order was randomised within seed blocks [DES section 1].
- **Model.** A two-way analysis of variance with seed as a block, 21 residual degrees of freedom, on the outcome's own
  scale (O1, O2) or on the log of the restricted value (O3, O4).
- **Censoring and restricted means.** A run that does not reach the criterion is censored: it needed more than it
  used. For O3 and O4 every run enters as min(value, tau), where tau is the smallest total among the censored runs.
  A contrast of mean logs is then a ratio of restricted geometric means. It is not a ratio of means or medians, and
  not "how many times longer a run takes". Where the cap presses hard (most constant-rate runs), the ratio is
  compressed toward 1 by construction [6F section 1]. For O2 the restricted mean uses the cap, 3,150 updates (6B to
  6D) or the common horizon (6F, 2,650).
- **Multiplicity.** Eight registered comparisons in 6F stage 1, Holm correction over the eight p values. Intervals are
  ordinary unadjusted 95 percent intervals; Holm adjusts only p values.
- **Registered categories.** Each comparison is placed in one of 1, 2, 3, 4a, 4b, 4c or 5 by an interval-against-margin
  rule [designs/EXP6D_STATS_REVIEW.md section 7], and the report adds five plain statements: non-zero established,
  beyond threshold established, equivalence established, inconclusive, unsupported [STD; 6F section 1]. "Inconclusive"
  is never read as "no effect".
- **Resampling checks.** Exact permutation and bootstrap checks sit beside the model results [6F section 4].
- **Screening stages.** 6B and 6C used five seeds, Welch tests with Holm adjustment on competence, Kaplan-Meier curves
  and log-rank tests, and restricted means with bootstrap intervals on time to criterion [6B; 6C]. The design was built
  to detect about 7 wins, so smaller gains are neither shown nor excluded.

## 4. Experiments

All experiments use the same control (cold 64-game PPO, constant rate 1e-3) and change one setting, except 6D (two) and
6F (two).

| Experiment | Question | Cells | Seeds | Stage grade |
| --- | --- | --- | --- | --- |
| 6B | Does a whole-budget schedule (linear or cosine, 1e-3 to 1e-4 over 3,150 updates) help? | control, linear, cosine | 5 (S1 = 16, 19 to 22) | screening |
| 6C | Does the lesson schedule (restart at promotion, decay 0.005 or 0.001) help? | control, decay_fast, decay_slow | 5 (S1) | screening |
| 6D | Target-KL and the lesson schedule, crossed | d_control, d_kl, d_sched, d_both | 8 fresh (S2 = 23 to 30) | confirmatory for main effects; interaction exploratory |
| 6E | Larger batch | amended, superseded by 6F, never run | none | none |
| 6F stage 1 | Games per update (64, 128) crossed with schedule (constant, lesson) | C64, C128, S64, S128 | 8 fresh (S4 = 39 to 46) | confirmatory for eight registered comparisons |
| 6F stage 2 | Does a larger decay at 128 games mitigate the batch penalty? | S128g, with S128 reference reruns | 8 (S4) | ran 12 of 12, accepted 2026-12-26; primary contrast inconclusive (section 7) |

Sources: [6B], [6C], [6D], [6F], [DES section 0 and 8], [RD item 1]. 6A (target-KL alone, five seeds) is outside this
draft's scope except as context for 6D. The 6D and 6F schedule runs used the same schedule (decay 0.005) and 6D's
controls share their configuration with 6F's constant 64-game cell [CMP section 1.1].

## 5. Results

Every number carries its source page. Intervals are 95 percent and unadjusted unless stated.

### 5.1 6B: whole-budget schedules (screening, five seeds)

Neither schedule separated from the constant rate on competence. Linear won 2.6 more solo games of 75 (interval -1.75
to +6.95; Holm-adjusted Welch p 0.371) and cosine 1.0 more (-4.2 to +6.2; Holm p 0.669). All ten schedule runs met the
criterion (at 1,568 to 2,405 iterations) against two of five controls. The restricted mean time to the criterion was
847 (linear) and 835 (cosine) iterations sooner (bootstrap intervals -1,340 to -266 and -1,310 to -255; log-rank p
0.0197 each). Verdicts: inconclusive on the registered success rule. [6B; F-079]

### 5.2 6C: the lesson schedule (screening, five seeds)

`decay_fast` (decay 0.005) won 3.2 more solo games (-2.16 to +8.56; Holm p 0.412), `decay_slow` (0.001) 1.4 more
(-3.86 to +6.66; Holm p 0.556). All ten runs met the criterion against two of five controls. The restricted mean time
was about 1,070 iterations sooner for `decay_fast` (bootstrap -1,444 to -540; log-rank p 0.0127) and about 300 sooner
for `decay_slow` (-762 to +270; log-rank p 0.074). The criterion time was a design-exploratory outcome and the three
censored controls carry both statistics. Verdicts: inconclusive. By the registered rule `decay_fast` was chosen as the
schedule for 6D. [6C; F-080]

6B and 6C share the same five controls, so their ten-of-ten counts are not independent.

### 5.3 6D: target-KL and the lesson schedule (eight fresh seeds)

| Quantity | Estimate | 95% interval | Holm p |
| --- | --- | --- | --- |
| Schedule main effect on solo wins | +4.81 of 75 | +3.19 to +6.43 | < 0.001 |
| Schedule main effect on criterion time (restricted mean) | 1,455 iterations sooner | +1,188 to +1,723 | < 0.001 |
| Target-KL main effect on solo wins | -1.44 | -3.06 to +0.18 | not stated here |
| Interaction on solo wins (exploratory) | +2.88 | -0.36 to +6.11 | 0.158 |

Criterion met: 16 of 16 schedule runs against 3 of 16 without. By category the efficiency gain is category 1
(meaningful at the lower bound against the 250-iteration margin) and the competence gain is category 4b (a real gain
whose size against the 5-win margin is inconclusive). Exploratory simple effects of the schedule on wins: +3.38 against
the plain control and +6.25 with target-KL on. Mean wins by arm: d_control 8.62, d_kl 5.75, d_sched 12.00, d_both
12.00. Target-KL alone lowered wins (8.6 to 5.75, exploratory) and 5 of 8 d_kl runs never reached beat 23. [6D; F-082]

### 5.4 6F stage 1: games per update crossed with the schedule (eight fresh seeds)

Criterion attainment: S64 8 of 8, S128 8 of 8, C128 4 of 8, C64 3 of 8. Mean solo wins (sd across seeds): C64 7.75
(2.38), C128 10.88 (2.17), S64 8.50 (3.55), S128 10.62 (3.42). Nine of 32 runs were censored; the constant cells are
capped heavily (C128 8 of 8 at the O3 horizon, C64 6 of 8). [6F sections 2.1 and 1]

The eight registered comparisons (positive estimate = 128 games better; 21 residual degrees of freedom; Holm over
eight) [6F section 3.1]:

| Comparison | Estimate | Interval (unadjusted) | Holm p | Registered category |
| --- | --- | --- | --- | --- |
| O1 batch main effect | +2.625 wins | +0.606 to +4.644 | 0.0798 | 4a inconclusive |
| O1 interaction | -1.000 wins | -5.038 to +3.038 | 1.000 | 4c |
| O2 batch main effect | +156.1 iterations fewer | -114.1 to +426.2 | 0.729 | 4a |
| O2 interaction | -122.4 iterations | -662.7 to +418.0 | 1.000 | 4a |
| O3 batch main effect | ratio 1.327 (128 over 64) | 1.157 to 1.523 | 0.0027 | 3 harm |
| O3 interaction | ratio 1.526 | 1.159 to 2.010 | 0.0305 | 3 harm (interference) |
| O4 batch main effect, sleep-corrected (primary) | ratio 1.246 | 1.052 to 1.476 | 0.0798 | 4a |
| O4 interaction, sleep-corrected (primary) | ratio 1.463 | 1.042 to 2.053 | 0.1189 | 4a |

Ratios are computed here as exp(-estimate) from the log estimates in [6F section 3.1]. A ratio above 1 means the
128-game runs used more.

What the table establishes: a non-zero effect on O3, about 33 percent more learner interactions at 128 games on the
restricted geometric mean, with the interval's lower end (15.7 percent) below the 25 percent threshold. It does not
establish a harm beyond 25 percent, and it establishes no effect on O1, O2 or O4. Exploratory simple effects (O3
ratio, 128 over 64): S128/S64 1.640 (1.240 to 2.169, unadjusted) and C128/C64 1.074 (0.946 to 1.221). The schedule main
effect in 6F: 1,189 iterations fewer (919 to 1,459), ratio 0.571 on O3, 0.595 on O4 (corrected); all exploratory,
unadjusted [6F section 5; F-083].

Registered adoption rule: 128 games per update is not adopted; 64 stays the default [DES section 6; F-083]. This is not a
claim that 64 is optimal.

### 5.5 6D against 6F: where they agree and where they differ

The efficiency effect agrees in direction and rough size. The competence effect differs: for the matched cells (64
games, no target-KL) the schedule advantage is +3.38 solo wins in 6D (interval +1.08 to +5.67, registered blocked, 8 seeds
per cell) and +0.75 in 6F (-2.43 to +3.93). The two controls agree (8.62 against 7.75); the gap is in the schedule cell
(12.00 against 8.50). The difference of the two effects is 2.62 wins (paired within each experiment, interval about
-0.2 to +5.5); the effects are neither shown to differ nor shown to agree. Counts: all 32 schedule runs (16 per
experiment) met the criterion against 10 of 32 without (3 of 16 in 6D, 7 of 16 in 6F); on the plainest comparison
(64 games, no target-KL) it is 16 of 16 against 5 of 16. These totals are descriptive and are not pooled. [CMP section 0;
RD item 4]

### 5.6 Retrospective association (exploratory)

Across 99 runs and 220,727 PPO updates, a floor of 1e-4 on the schedule would have been active in 15 of 37 schedule
runs (20 lessons of 370; 7,399 of 53,158 updates, 13.9 percent), changing a run's summed rate by at most 10.2 percent.
Floors of 3e-5 and 1e-5 would have touched only 9 runs, only in forced lessons, changing the summed rate by at most
1.2 percent and 0.04 percent. The retrospective data cannot say whether a floor would change outcomes, because the
paths after the floor would differ. The schedule's savings fall mostly in beat 1 and beat 3 (all five comparisons)
and beat 23 (four). Association only; no registered test. [RETRO sections 2, 5 and 8]

## 6. What is established, preliminary, negative and unresolved

Grades are the findings register's. This draft does not upgrade any.

**Established (one pre-registered experiment each, adequate design, replication still needed for "confirmed")**

- The lesson schedule reached the win criterion sooner at 64 games per update: 1,455 fewer iterations (6D, interval
  +1,188 to +1,723; 16 of 16 against 3 of 16), consistent in direction at 6F (+1,250 iterations, 948 to 1,552, S64
  minus C64, exploratory simple effect). [F-082a; 6F section 5]
- At 128 against 64 games per update, learner interactions to the criterion were non-zero higher on the restricted
  geometric mean: 1.327 (1.157 to 1.523), Holm p 0.0027. [F-083a]. The permutation check sits near the Holm line
  (p 0.00586 times 8 = 0.047) [F-083a].

**Supported in direction only**

- The schedule raised solo wins in 6D by 4.81 (category 4b, size against the margin inconclusive). [F-082b] The 6F
  matched-cell estimate (+0.75) did not reproduce 6D's +3.38 at that size (section 5.5). A caveat that F-082b did not
  carry originally: schedule runs stop at the criterion and censored controls run to the cap, so the competence
  comparison is not at equal training. [CMP section 3.5]

**Preliminary**

- The batch-by-schedule interaction on O3: the 128-game penalty is larger on the schedule side (1.526, 1.159 to
  2.010, Holm p 0.031), partly mechanical because the constant side is censored; size unresolved. [F-083c]
- Retrospective associations in section 5.6, which are exploratory and unadjusted.

**Negative or null (screening nulls, not equivalence)**

- Whole-budget linear or cosine decay did not detectably improve solo wins at five seeds; the data bound the effect
  above by about +6 to +7 wins and do not show it is zero. [F-079]
- The lesson schedule at five seeds (6C) did not detectably improve solo wins; same limits. [F-080]
- Target-KL at 0.0145 showed no average effect on wins (-1.44, -3.06 to +0.18) and is unsupported as a lever. Alone it
  lowered wins (exploratory). [F-082c]
- 128 games per update did not detectably improve solo wins (+2.625, Holm p 0.080), update efficiency or hours. Each
  is inconclusive, not zero. [F-083b]

**Unresolved**

- Whether the 128-game O3 cost is beyond 25 percent.
- Whether the O1 and O2 interactions exist (O1 interaction category 4c, harm not excluded; O2 4a).
- The O4 interaction: 4a with the sleep correction (primary) and 4c without (sensitivity). Both unresolved.
- Whether the 128-game penalty is a batch effect or a curriculum-rule effect. The cells estimate a total effect under
  rules counted in updates; the isolated effect is registered as RQ-082.
- Whether a larger decay at 128 games removes the penalty. Stage 2 gave an inconclusive reading against S128 (section 7); a fresh-seed confirmation is deferred and registered as a possible replication.
- Whether the competence gain of the schedule is real at equal training (H-104).

## 7. Stage 2: a larger decay at 128 games per update

Stage 2 (owner approved, [RD item 1]) ran S128g: 128 games per update, lesson schedule, decay 0.010 (which matches S64's
decay per training game), at the eight registered S4 seeds, 39 to 46. It was frozen in commit f045663, ran 12 of 12
runs on 2026-12-26 (eight S128g and four S128 reference reruns, none failed) and was accepted by the owner on 2026-12-26
after independent statistical review. All four reference reruns reproduced stage 1 exactly, so the stage 1 controls are
reproducible on this machine and code. The results are stated as the results page states them (analyses/EXP6F_STAGE2_RESULTS.md;
F-084a and F-084b in FINDINGS.md); nothing here is upgraded.

- **Primary, S128g against S128 (F-084a, unsupported for any effect claim on O2 to O4).** Interactions to the win
  criterion, ratio of restricted geometric means at tau_3 = 4.75e7: 1.04 (unadjusted 95% interval 0.72 to 1.52, Holm p
  1.00). The reading is inconclusive, and inconclusive is not equivalence. Mean solo wins differ by -0.75 of 75
  (unadjusted -4.3 to 2.8), equivalence on the unadjusted interval only; the Bonferroni interval crosses the margin.
  The interval still allows a saving of up to 28 percent, so a partial decay-clock contribution is not excluded.
- **Secondary, S128g against S64 (F-084b, preliminary).** S128g used 1.71 times the interactions (unadjusted 1.38 to
  2.12, Holm p 0.002, 8 of 8 seeds) and 1.54 times the hours (1.22 to 1.95, Holm p 0.010). The arms differ in several
  confounded ways, so no single mechanism is attributed. The decay clock alone does not explain the gap between 128
  and 64 games.
- **Scope.** Eight runs an arm, the seed as the unit, paired t; lesson schedule, voting opponents, version 0.12.3, one
  machine. A fresh-seed confirmation of S128g against S128 is deferred and registered as a possible replication.

## 8. Methodological contributions (descriptive, no novelty claim)

1. **Pre-registration with frozen artefacts.** The 6F analysis script (sha256 cb516d2e..., [F-083]) and design were
   frozen and hashed before any stage-1 cell ran; 6D's script (7bf02887...) was frozen before its last cell
   finished. Registered verdicts are quoted as produced.
2. **Censoring-aware restricted means with a common horizon.** The restricted geometric-mean ratio handles runs that
   never reach the criterion, with the caveat that the ratio is compressed toward 1 where the cap presses.
3. **A five-word vocabulary** (non-zero, beyond threshold, equivalent, inconclusive, unsupported) kept apart from the
   registered categories, with unadjusted intervals labelled as such [STD].
4. **The sleep deviation and its correction.** The first 6F cell, f_s64_s45, was suspended by the operating system for
   2,230.5 s while running (stage log, deviation 1). The owner ruled on 2026-12-22 that O4 uses sleep-adjusted time as
   primary, with the recorded time kept as a sensitivity analysis. The correction (1.7971 h to 1.1776 h for that run)
   touches O4 only; O1 to O3 are identical in both analyses. Two classifications moved: the O4 interaction (4a corrected,
   4c uncorrected) and a secondary O4 stop-rule contrast (category 3 corrected, 4c uncorrected). No decision changed.
   The stage-2 criteria are identical in both. A thermal emergency during the same run is a possible, unmeasured timing
   confound; a limited check found no slowdown and is not a clearance. After the deviation the orchestrator was run
   under a system-sleep assertion. [6F sections 4 and 7; F-083]
5. **A recorded caution after the fact.** The 6D-to-6F comparison identified that the schedule's competence comparison
   was at unequal training and that 6D's headline +4.81 includes about 1.43 wins arithmetically from the target-KL
   arm [CMP; F-082 note].

## 9. Limitations of the environment and design

- **One game, one learner family.** The environment is a single custom simulator with scripted voting-brain
  opponents. Nothing here shows the findings hold for other games, arenas, opponent policies or algorithms.
- **Opponent design.** The opponents are fixed and not co-adapting. The setting is competitive but not self-play, so
  "multi-agent" refers to the 24-tribute game, not to learning in a population of adapting learners.
- **Curriculum as treatment.** Patience, validation windows and confirmation cadence are counted in updates, so the
  batch effect is a total effect under those rules.
- **Eight seeds.** Half-widths are 0.62 times the margin for the O3 main effect and 1.23 times for the O3 interaction,
  so a harm just inside or beyond 25 percent cannot be separated. The O4 interaction half-width is 1.52 times the
  margin. [6F section 9]
- **Censoring.** 9 of 32 runs in 6F are censored, mostly on the constant side, so constant-side contrasts largely
  reflect the share of runs passing within the horizon.
- **Unequal training at evaluation.** Runs stop at the criterion; competence compares unlike amounts of training.
- **One machine and one code version per experiment.** O4 is wall clock on a six-worker laptop; the thermal question
  for one run is open. 6D ran on 0.12.2 and 6F on 0.12.3, and the seeds differ between experiments.
- **The control is partly archival.** Four of the five 6B and 6C controls are archived 0.11.1 runs with the rate
  imputed as 1e-3 [RETRO section 9].
- **Reporting layers.** The 6F stage 1 results page was independently reviewed on 2026-12-25 (PASS WITH FIXES, fixes applied); the findings register carries the registered
  verdicts.
- **Not tested here.** Learning-rate floors, optimiser-state resets, evaluation cadence, adaptive patience,
  held-out arenas or opponents, other batch sizes, and rate scaling with batch (the constant rate was not scaled with
  the batch).

## 10. Planned studies

**Confirmatory**
1. Stage 2 is done (section 7); its fresh-seed confirmation of S128g against S128 is deferred and registered as a possible replication.
2. A fresh-seed confirmation with prospectively registered criteria (RD item 1), launched after independent review under the standing mandate (designs/ROADMAP_JUNE_2027.md section 4).
3. A cadence-and-patience experiment matching those rules by games or interactions, to separate the batch effect from
   the curriculum-rule effect (RQ-082; RD item 9).

**Curriculum-aware optimisation track (RD item 7).** A 1e-4 floor as the primary candidate (3e-5 and 1e-5 deferred);
schedule and reset ablations against global decay; Adam optimiser-state resets as a separate intervention;
lesson-specific optimisation only after a shared-schedule shortfall is shown.

**Generalisation (RD item 12).** Held-out arenas, rules and opponents; an individual-against-population comparison
(INDIVIDUAL_VS_POPULATION_OUTLINE.md); behavioural descriptors; a mastery-validation study (MASTERY_VALIDATION_OUTLINE.md).

**Baselines and replication portfolio (RD item 11).** Stronger imitation baselines, PPO fine-tuning from a teacher,
reward horizon by batch by GAE lambda, tournament confirmation. These are prioritised, not authorised as a campaign.

## 11. Figures and tables to produce, with provenance

Scripts are under docs/research/program/analyses/scripts/. Data under results/ is git-ignored and local.

| # | Figure or table | Content | Script or data that makes it | Status |
| --- | --- | --- | --- | --- |
| T1 | Settings table | PPO and curriculum settings | designs/EXP6_DESIGN.md section 1.1; config.json in each run | to assemble |
| T2 | Lesson ladder | Names, opponents, bars | curriculum docs page (path to confirm) | to write |
| T3 | Experiments summary | Cells, seeds, grade | section 4 above; EXPERIMENT_REGISTRY.yaml | draft |
| F1 | Learning-rate trajectories | Constant, linear, cosine, lesson schedule | scripts/lr_decay/lr_decay.py; scripts/exp6f_stage2/lr_trajectories.py (figure exp6f_stage2_lr_trajectories.png) | script exists |
| F2 | Kaplan-Meier, iterations to criterion | 6B, 6C, 6D | scripts/exp6a/stage_analysis.py; scripts/exp6d/analysis.py (figures exp6b_criterion_km, exp6c_criterion_km, exp6d_criterion_km) | figures exist |
| F3 | Solo wins by seed | 6B, 6C, 6D | same scripts (exp6*_wins_by_seed.png) | figures exist |
| F4 | 6F wins and time to criterion by cell | 6F stage 1 | scripts/exp6f/analysis.py and analysis_o4_sleep.py; results/exp6f_analysis/an_corrected/ | outputs exist, figures not in repo |
| T4 | Eight registered comparisons | section 5.4 table | results/exp6f_analysis/an_corrected/contrasts.csv | draft |
| T5 | Primary against sensitivity (sleep) | O4 rows | an_corrected and an_frozen contrasts.csv; 6F section 4 | draft |
| F5 | 6D against 6F matched cells | wins, criterion | scripts/exp6d_6f/compare.py | script exists |
| F6 | Floor binding counts | 1e-4, 3e-5, 1e-5 | scripts/retro_curriculum/ | script exists |
| F7 | Forest plot of all registered effects with margins | estimate, interval, margin | to be written from contrasts.csv files | not started |
| F8 | Stage 2 results | S128g against S128 and S64 | scripts/exp6f_stage2/ (frozen, run once); analyses/EXP6F_STAGE2_RESULTS.md | results page accepted 2026-12-26; figure not yet drawn |

## 12. Evidence required before external submission

Each unchecked item is open at this date.

- [x] Stage 2 completed, analysed by the frozen script and independently reviewed (accepted 2026-12-26; inconclusive primary reading).
- [ ] Comparison against the primary literature: a full literature search and read of the original papers, not
  abstracts, including the gaps in section 2; novelty then assessed, not before.
- [ ] Stronger baselines: tuned PPO with the standard code-level set, a rate scaled with batch size, a global anneal
  matched in budget, and a learner that restarts the optimiser state.
- [ ] Independent confirmation of the schedule's efficiency effect on fresh seeds with prospectively registered
  criteria, preferably by someone not involved in the design.
- [ ] Held-out evaluation: arenas, rules and opponents not used in training or promotion.
- [ ] Generalisation to different arenas and at least one different game or environment.
- [ ] Competence at equal training, to remove the stopping-rule confound.
- [ ] Isolation of the batch effect from the curriculum-rule effect (cadence and patience experiment).
- [ ] External review: statistical and domain reviewers outside the project.
- [x] The 6F stage 1 results page through its independent review (2026-12-25, PASS WITH FIXES, fixes applied; commit 7e61dbc).
- [ ] The 6F thermal-confound question closed or bounded.
- [ ] Reproducibility package: frozen scripts with hashes, run folders or their summaries, and code release.
- [ ] The owner's authorisation to submit.

## Appendix: claims this draft does not make

It does not claim the lesson schedule beats other schedules in general, that 64 games per update is optimal, that
larger batches are harmful in general, that the two effects are independent, that the mechanism is understood, that
any finding generalises beyond this game, or that any part is new.
