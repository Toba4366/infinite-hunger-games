# Proposal: batch size crossed with learning-rate scheduling (64 against 128 games; constant against lesson schedule)

**Correction, 2026-12-21, after the owner's review.** The S128g value below, decay 0.0025 per iteration, is wrong.
The lesson schedule decays per iteration, so at 128 games per update the decay per training game is d / 128, and
matching S64's 0.005 / 64 needs d = **0.010**. 0.0025 decays a quarter as fast per game. The sentences that give
0.0025, and the remark on gradient steps that follows from it, are kept below as written. The verification is
designs/LR_DECAY_PER_GAME.md. The owner approved option F, stage 1, on 2026-12-21; the design to be frozen is
designs/EXP6F_DESIGN.md.

Status: **proposal for the owner's review; not frozen, not authorised, nothing launched.** Written 2026-12-21 at the
owner's request, before 6E launches. It answers RQ-078. The registered 6D conclusions are preserved throughout
(analyses/EXP6D_RESULTS.md, F-082): the schedule's competence effect stays category 4b, inconclusive on size, and is
not reclassified; the schedule is the owner's preferred configuration for future optimisation (RESEARCH_DECISIONS.md
2026-12-21), and this proposal asks a new question rather than retesting it.

## 1. The question and the cells

Does the effect of doubling the games per update (the batch size; not the 60-game confirmation batch) depend on the
learning-rate configuration? Two factors, two levels each:

| Cell | Games per update | Learning rate | Exists already? |
| --- | --- | --- | --- |
| C64 | 64 | constant 1e-3 | 6D `d_control`, seeds 23 to 30 |
| S64 | 64 | lesson schedule, decay 0.005 per iteration | 6D `d_sched`, seeds 23 to 30 |
| C128 | 128 | constant 1e-3 | no |
| S128 | 128 | lesson schedule, decay 0.005 per iteration | no (it is the amended 6E's `e_b128`) |
| S128g (optional) | 128 | lesson schedule, decay **0.0025** per iteration, the same decay **per training game** as S64 | no |

Base configuration: 6D's, field for field (cold PPO, combat lessons, 150 + 3,000 iterations, 75 tournament games, six
workers, minibatch 256, lesson patience 1,000, entropy bonus 0.001, retention games 5, discount 0.995, no target-KL).

## 2. Three kinds of efficiency, kept apart

A larger batch can win on one account and lose on another, so each is a separate outcome with its own denominator.

| Efficiency | Denominator | Outcome to the win criterion | What it answers |
| --- | --- | --- | --- |
| **Optimizer-update** | parameter updates (iterations) | iterations to the criterion (O2) | does each update do more when it sees more data? |
| **Sample** | experience | training interactions to the criterion (O3: the sum over iterations of games per update x the learner's mean survival ticks), with games to the criterion beside it | does the learner need less experience in total? |
| **Computational** | machine time | machine-hours to the criterion (O4: the trainer's wall clock on the whole six-worker machine) | does it finish sooner on this hardware? |

Final competence (O1, solo wins of 75 of the final champion) is the fourth outcome. A result such as "128 games needs
fewer updates (O2), the same experience (O3) and more hours (O4)" is three answers, not a contradiction, and the
write-up must report all three.

## 3. What doubling the batch changes, and how each change is handled

**Experience per update.** 128 games per iteration against 64. This is the manipulation.

**Gradient steps per update.** The minibatch stays 256, so 128 games give about twice the minibatches and so about
twice the gradient steps per pass. Part of what "a larger batch" means in this codebase; stated, not varied.

**The schedule's decay per environment interaction.** The lesson schedule multiplies the rate by exp(-0.005) per
iteration in the lesson. At 128 games that is half the decay per training game: an S128 run that needs the same
experience as S64 to pass a lesson reaches its exit with a higher rate. S128 against S64 therefore changes the batch
and the decay clock together. **The optional fifth cell S128g** (decay 0.0025 per iteration, the same decay per game
as S64) separates them under one definition of the clock: S128g against S64 is the batch at equal decay per game;
S128 against S128g is the decay clock at equal batch. Decay can be matched per iteration (S128), per training game
(S128g) or per gradient step (not run: at 128 games an iteration takes about twice the gradient steps, so S128g
decays about a quarter as fast per step as S64). S128g matches games only, and S128 against S128g is read as the
choice of clock, not as "the decay". Without S128g the design can only say what the batch does **with the schedule as defined in
iterations**. The constant-rate cells have no clock, so C128 against C64 is the batch alone.

**Curriculum patience.** The patience (1,000 iterations) and the stall rule (two windows) are counted in iterations,
so at 128 games a forced promotion comes after twice the experience. This matters mainly on the constant-rate side,
where forced promotions are common (6D: 10 in 6 of 8 control runs; 1 in 1 of 8 schedule runs). Two options:

- **(a) Patience in iterations, as now (recommended).** Keeps 6D's definition, keeps the 64-game cells reusable, and
  treats the patience as part of the batch package; forced promotions are reported per cell and lesson as a measured
  outcome (RQ-079). Because C128 gets twice the experience before each forced promotion, its competence can rise for
  a reason other than the games per update; the forced-promotion counts and any C128 stall on beat 23 are reported
  beside O1.
- **(b) Patience in experience** (500 iterations at 128 games). Equalises the experience before a forced promotion,
  but changes a curriculum rule between arms; it would be a second deviation from 6D's protocol.

**Evaluation cadence.** Six greedy validation games run every iteration, and a 60-game confirmation batch runs when the
five-iteration window crosses the bar; both are counted in iterations. At 128 games the learner is therefore evaluated
half as often per training game, its five-iteration window spans 640 games instead of 320, and the early lessons
(survive, hunt), which are judged on training-batch means, are judged on a less noisy mean. The runner has no option
to evaluate per game rather than per iteration, and adding one would be a code change and a new version, which the
version-mixing rule forbids against the reused 6D cells. **Proposal:** keep the cadence in iterations, record the
evaluation games separately from the training games (validation and confirmation counts per run), and report the
evaluation share of all games played. A per-game cadence is listed as an engineering follow-up for a future version.
A consequence for O2 to O4: the criterion is a stopping rule on a noisy running maximum (section 2.4 of the 6D page
shows the window over-reads the fresh batch), and at 128 games it gets half as many looks per training interaction,
so criterion time per interaction can come later for reasons that are not learning speed. O3 and O4 are therefore
described as the time to pass the stopping rule, and the looks per million training interactions and the
confirmation failures per cell are reported beside them.

**Machine state.** O4 is wall clock. A cell run weeks after its pair carries whatever the machine was doing; 6D's
seconds per iteration (training seconds over iterations, per run) ranged from 1.44 to 2.65. Every option below runs on an otherwise idle machine,
logs the load average per cell, and the reuse options add calibration cells (section 5).

## 4. Analysis plan (proposed)

**Layout.** The 2 x 2 (C64, S64, C128, S128) with seed as a block, as 6D (21 residual degrees of freedom at eight
seeds). For each of O1 to O4: the batch main effect, the schedule main effect, and the batch-by-schedule interaction
as the difference of differences (S128 - C128) - (S64 - C64). S128g enters only the two pairwise comparisons named in
section 3 (paired by seed), labelled secondary.

**The confirmatory family.** RQ-078's question is the batch effect and whether it depends on the schedule, so the
family is **the batch main effect and the interaction, on each of the four outcomes: eight tests, Holm over eight**.
The schedule main effect is reported as a secondary outside the family; under the fresh-seed option the C64 against
S64 contrast is the like-for-like replication of 6D's KL-off simple effect (section 5). The two simple effects of the batch (C128 - C64 and
S128 - S64) are reported with intervals, labelled exploratory.

**Scales and margins.** O1 wins (margin 5), O2 iterations (margin 250), O3 and O4 log ratios (margin log 1.25), signs
so that positive favours 128 games; decision categories of designs/EXP6D_STATS_REVIEW.md section 7, unchanged.

**Censoring, which dominates the constant-rate side.** In 6D only 2 of 8 constant-rate runs met the criterion, so O2
to O4 for C64, and probably C128, are mostly censored at the cap. The registered efficiency analysis is a censored
one, each outcome at a common horizon in its own units, as in EXP6E_AMENDMENT.md 2.3:

- O2: the restricted mean at 3,150 iterations (as 6D).
- O3: tau_O3 is the smallest cumulative training-interaction count at the cap among the censored runs; O4: tau_O4 the
  smallest cumulative seconds. Every run enters as min(value, tau), and a run whose criterion falls after tau is
  censored at tau, read from the cumulative columns of its `learning.json`. A horizon in iterations would be wrong
  here: a censored C128 run has about twice the interactions and about 1.9 times the hours of a censored C64 run at
  the same 3,150 iterations, which would put a mechanical log 2 against 128 games into O3, O4 and the interaction.
- Beside them: the share of runs reaching the criterion by tau per cell, Kaplan-Meier curves and log-rank tests;
  the iteration-horizon restricted mean of O3 and O4 is reported as "equal updates" and labelled mechanical.

On the constant-rate side the efficiency tests therefore come close to comparing the share of runs that pass the
criterion within the horizon, and the write-up says so. O1 is measured at the cap, so on the constant-rate side it is
competence at equal updates, not equal experience (C128 has played twice the games); an equal-games reading (each
C128 run's ladder position at its C64 pair's games) is reported as descriptive.

**Resampling.** From the 6D resampling review (analyses/EXP6D_RESULTS.md 2.5): exact within-pair permutation for
main effects (2^16 arrangements), exact sign-flip of the eight per-seed contrasts for the interaction, and seed-cluster
bootstrap with studentised or paired-t intervals; no bootstrap over runs in a blocked design.

**Power** (two-sided, 21 df, eight seeds; the 6D blocked residual sd for wins was 2.20, the planning sd 3.56):

| Wins | Half-width | Detectable at 0.80, alpha 0.05 | At the Holm-of-eight first step (0.00625) |
| --- | --- | --- | --- |
| Batch main effect, sd 2.20 / 3.56 | 1.6 / 2.6 | 2.3 / 3.7 | 3.1 / 5.0 |
| Interaction, sd 2.20 / 3.56 | 3.2 / 5.2 | 4.6 / 7.4 | 6.1 / 9.9 |

Detecting a non-zero effect is not the same as reaching a registered category. Category 1 needs the estimate at or
above the margin with a Holm-significant lower bound above zero, so a true 5-win effect of the games per update
would mostly land in 4a or 4b; reaching category 1 on wins needs an estimate of about 6.6 (sd 2.20) or 7.6 (sd 3.56).
The interaction detects about 6 to 10 wins, so a moderate interaction will be inconclusive (category 4a), and
additivity cannot be declared at eight seeds. On the log outcomes the schedule side's within-arm sds (6D `d_sched`:
iterations 0.24, interactions 0.23, hours 0.33) give a detectable main effect of about 0.24 to 0.33 at alpha 0.05 and
0.32 to 0.46 at the Holm first step; category 1 against the log 1.25 margin needs about 0.40 (a ratio of 1.5 or
more), and the interaction about twice that (0.5 to 0.9, a ratio of 1.6 to 2.5). A doubling or halving is within
reach; a 20 percent change is not. These sds are borrowed from 64-game schedule cells and leave out any
batch-by-seed variance, so the true sds may be larger; the constant-rate side's efficiency power depends on the
censoring rate and is not given a figure. The power column uses the Holm first step (0.00625) and is conservative
for later steps; applying the 5-win margin to the interaction, a difference of differences, is a registered choice,
as in 6D. With a family of eight the Holm thresholds differ from 6D's family of three, so the categories are not
computed on identical thresholds.

## 5. Seeds: reuse the 6D cells, or start fresh

| | **R: reuse 6D's 64-game cells** | **F: fresh seeds** | **E: amended 6E first, factorial later** |
| --- | --- | --- | --- |
| Seeds | 23 to 30 (pairing shares the initial weights and seeds; 6D's seed block was large, F 5.75) | a new set (S3 = 31 to 38 is reserved for experiment 7, so a new set such as 39 to 46, registered before launch after checking that no earlier cell used it) | 23 to 30 |
| New cells | C128, S128 (16); + S128g (8) | C64, S64, C128, S128 (32); + S128g (8) | S128 now (8); C128 later (8) |
| Calibration | rerun one C64 and one S64 cell (seed 28: 0.45 h and about 1.5 h) to measure machine drift against the stored runs | not needed (all cells contemporaneous) | as R |
| Expected machine-hours | about 39 to 43 h; with S128g about 51 to 75 h | about 57 to 61 h; with S128g about 69 to 95 h | as R, split over two stages |
| Worst case of the C128 cells (each stuck on beat 23 to the cap, 9.3 h) | about 74 h for those eight cells | the same | the same |
| Manifest cap (plan A figures: 4.0 h a 64-game cell, 7.3 h a 128-game cell) | 116.8 h; 175.2 h with S128g | 180.8 h (88 percent of the remaining hours); 239.2 h with S128g, **above the 204.6 h remaining and, with the 91.37 h spent, above the 296 h authorisation** | as R |
| Winner's curse | S64 was chosen as the base after its results were seen, so any luck in those eight runs sits on the 64-game side, biasing S128 - S64 against 128 and the interaction towards a negative value; C64 was not selected. The planning sds also come from these cells. Only the 128-game half is blind to the analysis design, so R is confirmatory for that half only | none | as R |
| Machine drift | weeks between the 64- and 128-game cells; calibration cells measure it, cannot remove it | none | larger: two stages |
| Replication of 6D's schedule effect | none (same runs) | the C64 against S64 contrast replicates 6D's KL-off simple effect (+3.38 wins, about 1,560 iterations sooner) on fresh seeds; the factorial's schedule main effect averages over both games-per-update levels and is not like-for-like with 6D's 4.81 and 1,455 (averaged over KL); whether a replication changes a grade is for the grading review | none |

S128g is costed between S128's figure and a slower case, because a slower decay can lengthen the lessons (12 to 32 h
for the eight cells). Hours are projected from 6D's measured cells: a constant-rate 64-game cell averaged 1.70 h of wall clock (most ran to
the cap), a schedule cell 0.84 h; a 128-game iteration costs 1.83 to 2 times a 64-game one on the same lesson
(EXP6_DE_PLAN.md 3.2). C128 at the control's lesson path is about 3.1 to 3.4 h (up to 9.3 h for a run that sits on
beat 23); S128 is about 1.5 to 1.7 h if it needs as many iterations as S64 and about 0.8 h if it needs half. Against the
296 h authorisation 91.37 h are spent and 204.6 h remain.

## 6. Decision rules (proposed, to be frozen with the design)

- **Adopting 128 games for future work** requires a member of the Holm family, the main effect of games per update,
  in category 1 in favour of 128 on sample efficiency (O3) or computational efficiency (O4), with O1 **and** O4 not
  in category 3 or 4c (hours are the program's binding budget, so a sample-efficiency gain that costs hours does not
  adopt). Otherwise 64 games stays the default. Exploratory simple effects never adopt on their own.
- **If the interaction is in category 1 or 3** on the outcome that would adopt, the decision is per configuration:
  the simple effects are reported, the main effect is not used for adoption, and a follow-up on the preferred
  schedule configuration would be needed to adopt 128 there.
- **The interaction** is read as "the batch's effect depends on the schedule" only at category 1 or 3 at the Holm
  level; anything else is reported as "not shown", never as "the same under both".
- **Optimizer-update efficiency alone (O2) never adopts a batch**: fewer iterations at twice the experience per
  iteration is not a saving unless O3 or O4 agree.
- **6D's conclusions are not revisited** by any outcome of this experiment. Reused 6D cells enter this analysis only
  as C64 and S64; 6D's Holm family, categories and F-082 grades are not recomputed, and no 6D verdict is restated
  using the new family of eight.

## 7. Recommendation

Option **F with the optional S128g cell** answers every part of the request: a clean batch-by-schedule interaction on
contemporaneous fresh seeds, the decay-per-interaction question separated (S128g), and an independent replication of
the schedule's efficiency effect, in two stages: stage 1 is the four-cell core (32 cells, expected 57 to 61 h, manifest cap 180.8 h); stage 2 is S128g
(8 cells, expected 12 to 32 h, its own cap), launched only on the owner's approval after stage 1. A single manifest
with S128g would need a 239.2 h cap, above both the remaining hours and the authorisation, so it is not proposed.
Any overrun stops the stage and comes back to the owner.
**Option R with calibration** is the economical alternative (about 39 to 43 h, 51 to 75 h with S128g): it adds the batch question at the
cost of the winner's curse and drift, both stated. Option E is not recommended: it runs the same cells as R in two
stages and widens the drift. Under R or F, the amended 6E is absorbed (its S128 cell is this design's S128) and is not
run separately.

## 8. Related registrations (RESEARCH_DECISIONS.md 2026-12-21)

RQ-078 (this question), RQ-079 (forced promotions and curriculum mastery), RQ-080 (a learning-rate floor), RQ-081
(lesson-specific decay), RQ-075 with H-102 and H-103 (the target-KL interaction and its proposed mechanism).
