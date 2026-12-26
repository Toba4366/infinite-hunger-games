# Curriculum-aware optimisation: literature review and draft roadmap

Status: **draft for the owner's review, written 2026-12-25 under the owner's mandate of that date
(RESEARCH_DECISIONS.md, item 7), revised the same day after an independent review and after
analyses/RETRO_CURRICULUM_OPT.md was finished. Nothing here is adopted, frozen, authorised or launched.** Definitions in
section 3 are proposals. Costs are rough. Where the retrospective decides a go or no-go, the decision is stated in the
stage and marked "retrospective".

## 0. Summary

- The owner's programme asks one question in many forms: given a curriculum with a promotion rule, how should the
  learning rate, the patience, the batch and the target-KL behave, lesson by lesson, so the learner reaches the win
  criterion with less experience and without carrying unmastered skills forward?
- Existing evidence is narrow. In 6F stage 1 the lesson schedule (S) reached the criterion in 16 of 16 runs against
  7 of 16 for constant rate (C) (`results/exp6f_analysis/an_corrected/summary.md`: S64 8 of 8, S128 8 of 8, C64 3 of 8,
  C128 4 of 8). The schedule's gain is in efficiency (O2 schedule main effect +1,189 iterations, O3 log-ratio +0.56, both
  descriptive secondary contrasts, unadjusted). Its effect on solo wins is not established (O1 +0.25 wins, interval
  -1.77 to +2.27, 32 runs).
- The retrospective (99 runs) changes the picture in four ways. First, floors below 1e-4 almost never bind. Second,
  the stagnation definition tried there is not selective (section 3.1). Third, forced promotions under the schedule sit
  in one lesson, hunt 1 passive, where the window statistic was near zero: that looks like an exploration problem, not a
  rate problem. Fourth, the schedule's savings are in beat 1, beat 3, beat 23 and the final lesson.
- Budget: about 135.9 h of elapsed time remain (COMPUTE_BUDGET.md section 6.7, the lead's proposal, one clock). 6F
  stage 2 takes about 17 h expected and 33 h conservative (designs/EXP6F_STAGE2_DESIGN.md section 6), leaving a shared
  pool of about 118.9 h expected or 102.9 h conservative. Section 5 sizes the stages against that pool.

## 1. What is already known here (not repeated from the reviews)

Schedule code: `scheduled_learning_rate` in `hunger_games/training/reinforce.py`. Lesson schedule:
eta(k) = eta_0 exp(-d (k - k_p)), k_p the iteration of the last promotion, earned or forced. With d = 0.005 the rate
halves every ln 2 / 0.005 = 139 iterations and falls to 1e-4 after 461 iterations, to 3e-5 after 701 and to 1e-5
after 922 in one lesson (eta_0 = 1e-3). The lesson patience is 1,000 iterations, so a forced lesson ends at a rate of
6.8e-6.

Retrospective findings used below (analyses/RETRO_CURRICULUM_OPT.md; retrospective association, exploratory,
uncorrected; the schedule arms are the 37 runs with decay 0.005):

- Floors (section 2 there). 1e-4 binds in 15 of 37 schedule runs (20 lessons, 13.9% of updates, at most +10.2% on a run's
  summed rate) but in only 3 of 16 6F schedule runs. 3e-5 and 1e-5 bind only in 12 forced lessons of 9 runs, for the last
  298 and 78 updates of each, changing a run's summed rate by at most 1.2% and 0.04%.
- Forced promotions (sections 3.2 and 6). Under the schedule they moved from the beat lessons (0 forced of 56 long lessons,
  against 22 forced of 61 under constant rate) to hunt 1 passive (4 of 21 schedule lessons forced against 1 of 21 constant).
  In updates 300 to 399 the schedule's forced lessons had a window statistic at 0.0008 of its bar, the earned ones at 0.84.
  Entropy and the rate did not separate forced from earned lessons.
- Stagnation (section 3.3 there). The best-so-far definition marks 58.7% of schedule updates and 73.0% of constant 64-game
  updates stagnant, with the same share at the same time in the lesson in both arms. It is not selective.
- Savings (section 5 there). The schedule's saving in updates sits in beat 1 (-532 at 64 games, interval -772 to -254),
  beat 3, beat 23 and the final lesson; hunt 1 passive is not shortened.
- Missing instrumentation: gradient norm, clip fraction, parameter-change size, and KL in runs without a monitor.

Variability figures for the precision notes are derived from the 6F stage 1 contrasts (corrected analysis) and are rough:
solo wins have a between-run standard deviation of about 2.2 to 3.5 (cell values 2.2, 2.4, 3.4, 3.5); the log O3
contrasts imply a run-to-run standard deviation of about 0.19 log units (from the interaction's standard error 0.132 over
a contrast with weight sqrt(4/8)). **That 0.19 comes from O3 values capped at the horizon for censored runs, so it
understates the true spread, and every plus-or-minus percentage built on it below is a lower bound on the interval
width.**

## 2. Literature

Papers already reviewed are only listed with the new angle (LITERATURE_REVIEW.md, section 3 and 4;
LITERATURE_REVIEW_ADDENDUM.md, sections 2 and 3). Verification tags: **opened** means the arXiv or publisher abstract
page was fetched in this review; **not opened** means it was not; the full text was not read for any entry, so claims
are limited to abstracts.

### 2.1 Cyclical rates and warm restarts

**Smith, L. N. (2017). Cyclical learning rates for training neural networks. WACV. arXiv:1506.01186.** Already in
the addendum (section 2), abstract inspected there; not reopened here. Found: cycling the rate between bounds can
replace a tuned monotone schedule in supervised image classification. Applies here: a damped cycle is one candidate
recovery schedule (stage 7). Limits: the data do not depend on the schedule; in this project they do (the opponent
mix and the learner's own states change with the policy), so a rate spike can change what is sampled.

**Loshchilov, I. and Hutter, F. (2017). SGDR: stochastic gradient descent with warm restarts. ICLR. arXiv:1608.03983.**
Already in the review (domain B). Not reopened. Found: cosine annealing with restarts improves convergence on image
tasks. Applies: the lesson schedule is SGDR with promotions as restart times; stage 7 asks whether restarts should
also fire on stagnation. Limits: SGDR uses fixed, lengthening periods; ours are set by the learner's own progress.

**Gotmare, A., Keskar, N. S., Xiong, C. and Socher, R. (2018). A closer look at deep learning heuristics: learning
rate restarts, warmup and distillation. arXiv:1810.13243 (ICLR 2019 per the authors' record, venue not confirmed on the
page). Opened.** Found: analysing networks with mode connectivity and canonical correlation, the usual explanations
for cosine annealing's success are not supported; warm-up mainly keeps the deeper layers from destabilising early
training. Applies: a warm-up after each promotion (a short ramp rather than an instant return to 1e-3) is a
candidate stage 4/7 condition, and the paper warns that the reasons the schedule helps may not be the ones assumed.
Limits: image classifiers, not a changing-data RL loop; it does not test restarts at task changes.

### 2.2 Warm-up, batch size and learning-rate scaling

**Goyal, P., Dollar, P., Girshick, R., Noordhuis, P., Wesolowski, L., Kyrola, A., Tulloch, A., Jia, Y. and He, K.
(2017). Accurate, large minibatch SGD: training ImageNet in 1 hour. arXiv:1706.02677. Opened.** Found: scale the
learning rate linearly with the minibatch size, with a warm-up phase, and the large-batch run matches the small-batch
accuracy up to batch 8,192. Applies: 6F's O3 penalty for 128 games might be partly a rate that did not scale (the
batch changed, the rate stayed 1e-3 with minibatch 256); S128g matches the decay per game, not the rate. Limits:
SGD on supervised data; the rule is a heuristic that breaks down past a batch size; for Adam, square-root scaling
is often argued instead and was not checked here. For PPO, the update's size is bounded by clipping and passes, so
linear scaling is not guaranteed to carry over (Hilton et al., addendum section 1, is the PPO-specific paper).

**Liu, L., Jiang, H., He, P., Chen, W., Liu, X., Gao, J. and Han, J. (2019). On the variance of the adaptive learning
rate and beyond (RAdam). ICLR 2020. arXiv:1908.03265. Opened.** Found: Adam's adaptive step has problematically large
variance early in training, and warm-up works as variance reduction. Applies: after a promotion the second-moment
estimate describes the previous lesson's gradients, so the first iterations of a new lesson are the project's
closest analogue of Adam's early-training variance problem; this motivates warm-up and the optimiser-state conditions
(2.7). Limits: it concerns the start of training, not the middle of a run, and the second-moment decay here (0.999,
assumed from the usual default and not checked in the code) spans about 1,000 gradient steps, roughly one to a few
iterations at four passes over about 25,000 decision rows (the row count is illustrative).

**Smith, S. L., Kindermans, P.-J., Ying, C. and Le, Q. V. (2018). Don't decay the learning rate, increase the batch
size. ICLR. arXiv:1711.00489. Opened.** Found: raising the batch size over training can replace decaying the rate and
gives the same learning curves for SGD, momentum and Adam, with fewer parameter updates. Applies: the direct
justification for stage 8 (adaptive batch as a partner or substitute for decay), and a reason the 6F batch-by-schedule
interaction deserves investigation: decay and batch growth are two routes to the same noise level. Limits:
supervised, a fixed dataset; in RL a larger batch also changes the experience collected per update, and 6F found the
larger batch costs about 33 percent more interactions to criterion (O3, restricted geometric mean).

**McCandlish, S., Kaplan, J., Amodei, D. and the OpenAI Dota Team (2018). An empirical model of large-batch training.
arXiv:1812.06162. Opened.** Already in the review. Found: the gradient noise scale predicts the largest useful batch
across supervised, Atari and Dota, and it increases as the loss falls. Applies: the noise scale can be measured per
lesson from quantities PPO already computes (per-minibatch gradient norms against the full-batch norm), turning
"batch 64 against 128" into a prediction and giving an adaptive-batch trigger. Limits: the estimate is noisy at
small samples and assumes a fixed loss; PPO's surrogate changes every update.

### 2.3 Learning-rate schedules and annealing in PPO

**Andrychowicz, M. and 11 others (2021). What matters in on-policy reinforcement learning? ICLR. arXiv:2006.05990.**
Opened; the abstract says nothing on schedules (it states over 50 choices were studied). The addendum records the
body's statement that linear decay is of secondary importance, which was taken from the earlier review and not
re-verified here. Huang and others (below) report this paper found annealing improved four of five tasks with
small gains; that is a second-hand statement. Applies: sets the expectation that a global anneal gives small gains
on benchmark tasks, so large gains here need a curriculum explanation. Limits: stationary benchmarks, no promotion.

**Huang, S., Dossa, R. F. J., Raffin, A., Kanervisto, A. and Wang, W. (2022). The 37 implementation details of
proximal policy optimization. ICLR Blog Track. https://iclr-blog-track.github.io/2022/03/25/ppo-implementation-details/
Opened (the last 1,195 characters of the page were not read).** Found: learning-rate annealing (linear to zero) is
one of 13 core PPO details; Adam epsilon 1e-5 rather than the framework default is another. Applies: a baseline
checklist for the stage 3 comparison: the "global decay without resets" arm is the standard PPO annealing, so the
curriculum-aware schedule is tested against what practitioners already use. Limits: a code walk-through, not an
experiment.

**Engstrom, L. and others (2020), Implementation matters in deep policy gradients, arXiv:2005.12729.** In the
review, not reopened. Found: annealing is among the code-level choices that account for much of PPO's advantage.

### 2.4 Plasticity loss and resets

**Nikishin, E., Schwarzer, M., D'Oro, P., Bacon, P.-L. and Courville, A. (2022). The primacy bias in deep
reinforcement learning. ICML. arXiv:2205.07802. Opened.** Found: agents over-fit early experience; periodically
resetting part of the agent improves Atari 100k and DeepMind Control results. Applies: "partial resets" in stage 7;
a reset is also the extreme of the recovery schedule (rate back to the top plus weights perturbed). Limits: off-policy
agents with a replay buffer that hold early data; PPO discards its data each update, so the primacy mechanism as
stated may not exist here, and a reset throws away a policy that took thousands of iterations to learn.

**Lyle, C., Zheng, Z., Nikishin, E., Avila Pires, B., Pascanu, R. and Dabney, W. (2023). Understanding plasticity in
neural networks. ICML. arXiv:2303.01486. Opened.** Found: plasticity loss is tied to curvature changes of the loss
landscape and is not explained by saturated units alone; some parameterisation and optimisation choices preserve it.
Applies: the diagnostic to log (curvature proxy, effective rank, dormant units) to separate plasticity loss from a
hard lesson at the walls of the ladder (beat 7, beat 23). Limits: shown in supervised and Atari value-based
settings.

**Lyle, C., Zheng, Z., Khetarpal, K., van Hasselt, H., Pascanu, R., Martens, J. and Dabney, W. (2024). Disentangling
the causes of plasticity loss in neural networks. arXiv:2402.18762. Opened.** Found: plasticity loss has several
independent mechanisms; fixing one is not enough; layer normalisation plus weight decay is highly effective. Applies:
warns that a learning-rate recovery schedule alone may not restore learning if the cause is elsewhere, and that a
negative recovery result would not rule out plasticity loss. Limits: the project's network is a small MLP with no
normalisation layers (not re-read here).

**Sokar, G., Agarwal, R., Castro, P. S. and Evci, U. (2023). The dormant neuron phenomenon in deep reinforcement
learning. ICML. arXiv:2302.12902. Opened.** Found: dormant neurons accumulate in deep RL and recycling them (ReDo)
helps. Applies: dormant-neuron fraction is a cheap per-lesson diagnostic. Limits: mainly value-based Atari agents.

**Moalla, S., Miele, A., Pyatko, D., Pascanu, R. and Gulcehre, C. (2024). No representation, no trust: connecting
representation, collapse, and trust issues in PPO. NeurIPS 2024. arXiv:2405.00662. Opened.** Found: PPO agents show
feature-rank deterioration and capacity loss under non-stationarity; the trust region does not prevent the collapse
and the two worsen each other; an auxiliary loss on representation dynamics helps. Applies: the closest paper to
this setting (PPO, non-stationary). It says a target-KL or clip is not enough to protect against collapse, which
bears on H-102 and H-103 and on the joint-adaptation stage. Limits: Atari and MuJoCo with large networks.

**Dohare, S., Hernandez-Garcia, J. F., Rahman, P., Mahmood, A. R. and Sutton, R. S. (2024). Loss of plasticity in deep
continual learning. Nature 632.** In the addendum via the arXiv version 2306.13812 (abstract inspected there). The
Nature page returned HTTP 503 here and was **not opened**; the volume number is from memory and unconfirmed. Found
(per the addendum): continual backpropagation maintains plasticity across long task sequences. Limits: supervised
task sequences, many more tasks than this ladder.

### 2.5 Learning-progress curricula

**Graves, A., Bellemare, M. G., Menick, J., Munos, R. and Kavukcuoglu, K. (2017). Automated curriculum learning for
neural networks. ICML. arXiv:1704.03003. Opened.** Found: a non-stationary bandit that rewards learning progress
(rate of accuracy gain, rate of complexity growth) picks the syllabus, sometimes halving the time to a performance
level on LSTM tasks. Applies: its progress signals are the template for the stagnation and meaningful-progress
definitions (section 3). Limits: it chooses which task, whereas this project's order is fixed and the questions are
how long to stay and how to change the step size.

**Matiisen, T., Oliver, A., Cohen, T. and Schulman, J. (2017). Teacher-student curriculum learning. arXiv:1707.00183.
Opened.** Found: a teacher picks tasks where the student's learning curve is steepest or where performance is
falling, which counters forgetting; matches hand-built curricula. Applies: the "falling performance" half is the
remediation trigger (stage 5): return to an earlier lesson when retention drops. Limits: tasks are chosen
independently each round; in a ladder, returning to a lesson costs a promotion.

**Portelas, R., Colas, C., Hofmann, K. and Oudeyer, P.-Y. (2019). Teacher algorithms for curriculum learning of deep
RL in continuously parameterized environments. CoRL. arXiv:1910.07224. Opened** (the existing review cites the
journal-length 2020 survey by Portelas and others; this is the separate CoRL paper). Found: ALP-GMM models absolute
learning progress and is robust to unlearnable regions. Applies: absolute learning progress (progress in either
direction) is a model for the stagnation measure and warns that a flat curve may be an unlearnable region, not a
stalled learner. Limits: continuous parameterised environments, no promotion rule.

### 2.6 Adaptive KL and target-KL in PPO

**Schulman, J. and others (2017). Proximal policy optimization algorithms. arXiv:1707.06347. Opened.** In the
review. Found: PPO's family includes a KL-penalty variant with an adaptive coefficient, as an alternative to clipping
(from the paper body, not the abstract page; the abstract fetched here does not mention it). Applies: an adaptive
penalty is one route to "target-KL that depends on the lesson"; the addendum section 1 covers adaptive thresholds in
depth and is not repeated. Limits: see Moalla above on what trust regions do not protect.

### 2.7 Optimiser-state resets

**Asadi, K., Fakoor, R. and Sabach, S. (2023). Resetting the optimizer in deep RL: an empirical study. NeurIPS 2023.
arXiv:2306.17833. Opened.** Found: Adam's moment estimates carry information from earlier iterations that can be
contaminated when the loss landscape shifts; resetting the optimiser state at the start of each new iteration of
approximate value iteration improved Rainbow on Atari. Applies: promotion is a task change; zeroing Adam's moments
at promotion is a cheap, separable condition (stage 3 or 7) that the lesson schedule does not do (the schedule
changes only the rate; whether the trainer also resets moments was not checked here and must be checked before
the stage is designed). Limits: value-based, with a natural iteration boundary; for PPO the boundary is the lesson.

### 2.8 What the literature does not give

No inspected paper controls the step size, patience and batch at promotion points of an RL curriculum with the
sequence held fixed (the addendum's gap statement stands). Nothing found defines a mastery measure independent of a
promotion rule. Both gaps make the definitions below the project's own to validate.

## 3. Measurable definitions (proposals, not adopted)

All are computed per run and per lesson from `runs/<stamp>/history.json` and `promotions/promotions.csv`, after the
run, so they can be applied retrospectively to 6A to 6F. Parameters are marked **[p]**. Each definition is registered
before it is applied to confirmatory data, with the sensitivity check named.

**3.1 Stagnation.**

*Tried and failed (retrospective).* The first proposal here, and the one the retrospective lane fixed before computing
(analyses/RETRO_CURRICULUM_OPT.md section 3.3): update t is stagnant if the running best window statistic `B` rose by at
most EPS (0.01) over the last W (100) updates. It marks 58.7% of schedule updates and 73.0% of constant 64-game updates
stagnant, more than 70% of updates after 200 in a lesson in both arms, with the same share at the same lesson time
whatever the rate. Because `B` is a running maximum, it can only stop rising, and in a long lesson it almost always has.
A trigger on it would fire in nearly every long lesson. **This definition is dropped.** Its stagnant share is a function
of time in the lesson, not of the learner.

*Proposed replacements, to be tested for selectivity before any is used.* The window statistic `J` (the recorded
`judged`) is the series; `bar` is the lesson's bar.
- **3.1a Trend.** Fit a least-squares line to `J` over the last W updates (W [p] 100, 200). The learner is stagnant if the
  upper 95% bound of the slope is below s [p] (0.01, 0.02 of `bar` per 100 updates). This uses the series, not its
  running maximum, so a noisy flat series is flagged and a rising one is not.
- **3.1b Window-mean change.** Compare the mean of `J` over the last W updates with the mean over the W before; stagnant
  if the difference is below a band of k [p] (1.5, 2) standard errors above zero. Same inputs, no regression.
- **3.1c Level.** Stagnant if `J` is below a fraction f [p] (0.05, 0.1, 0.25) of `bar` at T [p] (200, 300) updates into the
  lesson. This is the case the forced schedule lessons fall in (0.0008 of the bar at updates 300 to 399) and the case the
  trend definitions can miss, because a series near zero can be flat for good reason.
- **3.1d Fresh-batch probe.** Every K [p] (50, 100) updates, play n [p] (60) fresh games and compare the mean with the
  last probe. It costs n games per K updates (about 1 to 2% extra experience at 64 games per update for n 60, K 100,
  by arithmetic), but is not subject to the selection that inflates `J`.

*Selectivity test (pre-registered before use, run on existing runs first).* A candidate is acceptable only if (i) it
flags at most 25% of lesson-updates after update 200 in the constant 64-game arms (the failed definition flagged 73%); (ii)
its flag rate in the 100 updates before a forced exit is at least three times its rate in the 100 updates before an
earned exit; and (iii) its flagged share changes by under 10 points across its parameter grid. A definition that
fails any of these is not used to trigger anything. Noise floor: shuffle the order of `J` windows within a lesson and
count how often noise alone flags it. Missing `judged` values are skipped, as in the retrospective.

**3.2 Meaningful progress.** An interval of W iterations contains meaningful progress if the smoothed score gains at
least delta and the gain exceeds k times its standard error from the game count in the window (k [p] 2). This is
the same machinery as 3.1 from the other side; stagnation is the absence of meaningful progress for W iterations.
Sensitivity: the same grid; also a practical variant on skill gain per 1e6 interactions, so the batch size does not
change what counts.

**3.3 Mastery, independent of the promotion trigger.** A lesson is mastered at iteration t if a fresh evaluation
set, not the window that triggers promotion and not the confirmation batch, shows a score at or above the bar. The
operational form is the replay in H-083's test: freeze the policy at chosen iterations, play n fresh games (n [p]
60, 120) with seeds never used by the window or the batch, and compare. This is how RQ-083 and H-083 separate
selection from skill. Reported as skill at iteration t with an interval; mastery time is the first t (over a grid of
checkpoints) with the lower interval bound at or above the bar minus a tolerance [p] (0, 0.02). Retention variant:
mastery of lesson j measured at the end of lesson j+1 or j+2 using the retention panel (`retention/`). Forced
promotion without mastery = a forced exit whose fresh score is below the bar. Sensitivity: n, tolerance, and the
checkpoint grid spacing; and the share of promotions classified differently from the trainer's confirmation batch.
Not available retrospectively without policy checkpoints; the retrospective lane should say which runs have them.

**3.4 Recovery.** After a promotion (or another disturbance), the learner has recovered when the smoothed score on
the new lesson regains its running best from before the disturbance, or, for retention, when the older lesson's
retention score returns within tolerance [p] (0.02, 0.05) of its value at exit. Recovery time is iterations (and
interactions) to that point, censored at the lesson's end. Alternative: recovery of the training-time return only,
reported separately. Sensitivity: tolerance and smoothing m. For the recovery schedules (stage 7) the outcome is
recovery time, with the rate-spike cost counted in interactions.

**3.5 Floor-bound time.** For a candidate floor f [p] (none, 1e-4; 3e-5 and 1e-5 add nothing on the data, section 1) the floor-bound share of a lesson is
the fraction of its iterations in which the unfloored schedule rate is below f, from the logged
`extra_learning_rate`. A run's floor-bound time is the sum over lessons. This can be computed from existing logs
for any f without a run. Report the share of lessons with any floor-bound time, the share of all iterations, and
whether those iterations are also stagnant (3.1): a floor matters only if it binds while the learner is making
meaningful progress or could. Sensitivity: f; and decay (the same logs give the rate for d = 0.0025 or 0.010 by
recomputing the formula, as designs/LR_DECAY_PER_GAME.md did, with the caveat that the lesson lengths themselves
would change).

## 4. Roadmap

Order is the owner's provisional order. Per-cell machine-hours (6F stage 1, elapsed time, 0.12.3, six workers; the stage 2
design gives the means): S64 0.49 to 1.19 (mean 0.86), S128 0.59 to 2.54 (mean 1.42), C64 1.37 to 2.58 (mean 1.96), C128
1.96 to 6.05 (mean 3.77). "Expected" below is cells x the mean; "conservative" is cells x the S64 maximum 1.19 (or the
stated maximum). The schedule arms are cheap because they finish early; a variant that stalls costs more than the range.
"Rough precision" uses the derived spreads in section 1 and a two-sample t interval at the stated seeds (unadjusted);
the percentages are lower bounds on interval width because the log spread is from capped values. They are planning
numbers, not registered power calculations. Seeds 39 to 46 are used up in 6F; new runs would use new seeds (proposed
47 and up).

**Shared reference.** One concurrent S64 reference arm (8 seeds, 47 to 54) is run once, in stage 3, and is the
reference for stages 3, 4, 5 and 7 and the factorial. Stage 4 uses its first four seeds. This fixes the earlier
inconsistency where stage 4 claimed a reference that no stage paid for. The stage 2 design argues O1 to O3 do not drift
with the machine and O4 does, so the choice of 6F's S64 as a reference for O1 to O3 only is a saving of 8 cells (about
6.9 h expected) if the owner prefers it; O4 would then be secondary.

### Stage 1. Retrospective analysis (done; 0 h)

Done: analyses/RETRO_CURRICULUM_OPT.md. It decides the following: 3e-5 and 1e-5 floors are dropped; the best-so-far
stagnation definition is dropped; the question about forced promotions is narrowed to hunt 1 passive. Still owed from it:
per-run floor shares (the page gives arm-level shares and run counts, not the per-run distribution; the scripts' tables
hold it), the same retrospective on 3.1a to 3.1d, and a mastery check on forced exits, which needs policy
checkpoints (which runs have them was not stated).

### Stage 2. Floor screening (defer; 0 h as a stage)

- Motivation: RQ-080.
- Evidence (retrospective): a floor can only bind in a lesson longer than 460 updates. 3e-5 and 1e-5 bind in 12 forced
  lessons only and change a run's summed rate by at most 1.2% and 0.04%: those arms would be indistinguishable from no
  floor and are dropped. 1e-4 bound in 15 of 37 schedule runs but in 3 of 16 6F runs; at 8 seeds a 1e-4 arm would have
  about 2 touched runs, so a whole-run comparison cannot detect a floor effect unless it is large (roughly the 10%
  summed-rate change in the touched runs, diluted across all 8).
- Hypotheses: a floor keeps the gain and removes a long-lesson tail; against: floors do nothing because lessons rarely
  run long enough; against: low rates in long lessons are protective.
- Candidate (one arm only): floor 1e-4. Not run standalone. The 1e-4 floor is folded into stage 7 as one of the recovery
  arms, where it competes with a restart for the same forced hunt-1-passive lessons.
- Prerequisites: an `lr_floor` option on the lesson schedule (the existing `lr_min` serves only linear and cosine).
- Cost if run standalone: floor arm 8 cells plus the shared reference, 8 cells x 0.86 = about 6.9 h expected (3.9 to 9.5 h).
- Information gain: low. Proceed if per-run shares (stage 1, owed) show a larger touched share in a configuration the
  owner cares about (for example 128-game runs: one touched of 8). Defer otherwise.

### Stage 3. Schedule and promotion-reset ablation, including global decay without resets (24 cells, about 11.8 to 28.6 h)

- Motivation: 6F cannot say whether the gain is decay, the reset at promotion, or fewer forced promotions (item 7).
  Global anneal without resets is also the practitioner standard (Huang et al.) and has not been run here as a
  decay-matched arm (6B's linear and cosine arms ran at five seeds, F-079).
- Evidence: 6B, 6C (screening); 6D and 6F (S against C); retrospective: savings sit in beat 1, beat 3, beat 23 and the
  final lesson, the lessons where the constant arms were forced, which is where a reset at promotion matters.
- Hypotheses (H-100 split): the decay is what matters; the reset at promotion matters; both help only through fewer
  forced promotions; alternative: any decay works.
- Candidates, S64 base, two new arms plus the shared reference: G, global exponential decay with the same d that never
  resets, matched on the rate averaged over the iterations S64 takes (a design choice to settle in review); O, lesson
  schedule with Adam's moment estimates zeroed at promotion (first check whether the trainer already does this).
  The partial reset (rate returns to a lower peak at promotion) moved to stage 7. Reference: concurrent S64 seeds 47 to 54.
- Prerequisites: a global exponential-decay option; an optimiser-state reset flag; per-promotion logging (exists);
  gradient norm and clip fraction logging (missing, section 1) if the mechanism is to be read.
- Design: each new arm against the reference on matched seeds, 8 seeds; registered family of two contrasts, Holm.
  O2 to O4 as in 6F.
- Rough precision at 8 seeds: solo wins plus or minus 3.8 wins (3.5 x 0.5 x 2.145); O3 at least plus or minus 22%.
- Cost: 3 arms x 8 = 24 cells = 11.8 to 28.6 h (expected 20.6 h). G may run slower in long lessons.
- Information gain: high. Dependencies: none new. Proceed.

### Stage 4. Initial rate and decay or half-life sensitivity (16 cells, about 7.8 to 19.0 h)

- Motivation: 1e-3 and d 0.005 were chosen in 6B and 6C, not optimised (Goyal; Smith).
- Evidence: 6C decay 0.005 against 0.001 only (F-080).
- Hypotheses: flat near the chosen values against sharp; against: a higher initial rate with faster decay is better.
- Candidates: the four one-factor neighbours of the centre: initial rate 3e-4 and 3e-3 at d 0.005, and d 0.010 and 0.0025
  at 1e-3 (half-lives 70 and 280 iterations). Not the full 3 x 3 (64 cells, 31 to 76 h).
- Prerequisites: none.
- Design: 4 seeds per condition, against the first four seeds of the shared reference. Exploratory screening.
- Rough precision at 4 seeds: the interval for a difference is 3.5 x 0.707 x 2.447 = about 6.0 wins; O3 at least plus
  or minus 0.33 log units (about 39%), a lower bound. Only large effects show. A null is inconclusive, not zero.
- Cost: 16 cells = 7.8 to 19.0 h (expected 13.8 h). Information gain: moderate. Dependencies: stage 3.
  Defer if stage 3 shows the decay has no role (G and S64 alike).

### Stage 5. Forced promotion, adaptive patience and remediation, redirected to hunt 1 passive (24 cells, 11.8 to 28.6 h)

- Motivation: RQ-079. Retrospective: under the schedule forced promotions are concentrated in hunt 1 passive (4 of 21
  lessons against 1 of 21 under constant rate), their window statistic was near zero (0.0008 of the bar at updates 300
  to 399, against 0.84 for earned lessons), and the rate does not separate forced from earned lessons. By the exit the
  rate is 6.8e-6, so a rate floor or a longer patience at that rate offers nothing. What the data show is a learner that
  has not yet produced a kill, which is an exploration problem in that lesson. A within-stratum link of forced
  promotions to later wins is not detected (5 forced schedule runs).
- Hypotheses: forced exits carry unmastered skill (RQ-079 mechanism); against: forced exit at hunt 1 passive is harmless
  because hunt 1 aggressive then takes 5 updates (retrospective: a forced hunt 1 passive was followed by 5 updates in the next
  lesson, the same as after an earned exit); against: more patience at a low rate helps.
- First step, 0 h: measure what the forced hunt 1 passive lessons lack (kills per game, the kill rate in the window),
  from the existing logs. If it is zero kills, the lever is exploration, not patience.
- Candidates, S64 base, three arms: shorter patience on hunt 1 passive only (500 updates; fires before the rate has
  fallen below 1.8e-4); adaptive patience (a level rule in the spirit of 3.1c: leave early when the window statistic is
  below f of the bar at T, extend only while 3.1a shows a rising trend, within an absolute cap of 2,000 updates per
  lesson); remediation (after a forced exit with a fresh score below the bar, return once to the previous lesson, with a
  budget). A restart or a higher rate at hunt 1 passive is a stage 7 candidate for the same lessons.
- Prerequisites: adaptive patience and remediation are new curriculum code with the absolute caps enforced; the fresh
  evaluation at exits (3.3); a rule on whether a return counts as a promotion.
- Design: one factor at a time against the shared reference, 8 seeds, O1 with the retention panel, O2 to O4.
- Rough precision: as stage 3. Forced exits are rare under S64 (1 of 8 d_sched runs; 5 of 29 schedule runs overall), so
  the arms can differ only in the few runs where the lesson would be forced: a run-level contrast has little power for
  mastery, which is why the first step above is owed before spending.
- Cost: 3 arms x 8 = 24 cells = 11.8 to 28.6 h (expected 20.6 h; an arm that stalls costs more). The earlier four-arm
  version (including fixed 2,000) would be 32 cells, 15.7 to 38.1 h, and is dropped because patience beyond 1,000 gives a
  rate under 7e-6 for its last 80 updates.
- Information gain: high for RQ-079 if exploration is confirmed, low otherwise. Dependencies: stages 1 and 3.
  Proceed if the first step shows a zero-kill pattern in forced hunt 1 passive lessons; if it shows near-bar stalls,
  redirect to the beat lessons.

### Stage 6. Lesson-specific optimisation (defer)

- Motivation: RQ-081. Retrospective: savings concentrate in beat 1, beat 3, beat 23 and the final lesson; hunt 1 passive
  is not shortened (+103 and +303 updates in two of five comparisons); a lesson-specific rate would aim at hunt 1
  passive, where the forced lessons are, and not at the lessons where the schedule already saves time.
- Candidates if run: slower decay or a restart at hunt 1 passive only, a lesson-group decay table tuned on separate seeds.
- Cost: 16 cells = 7.8 to 19.0 h (expected 13.8 h), not in the allocation.
- Proceed only if stage 5's first step finds hunt 1 passive is rate-limited rather than exploration-limited, and stage 4
  shows a response to decay. Defer otherwise.

### Stage 7. Adaptive and recovery schedules (24 cells, about 11.8 to 28.6 h, at 4 seeds across six arms)

- Motivation: the lesson schedule only decays; a learner that has stopped progressing cannot get its rate back.
- Evidence: the literature (Smith; Loshchilov; Gotmare; Nikishin; Asadi); no project data on restarts. Retrospective:
  the premise "a stalled learner at 1e-5" is rare: 1e-5 is reached only in the last 78 updates of 12 forced lessons. A
  recovery lever therefore has most use at hunt 1 passive, where the statistic is near zero and the learner is
  searching for a first kill, and a rate spike there is an exploration device, not a recovery of a stalled optimiser.
- Hypotheses: a restart recovers progress; against: the stall is a plasticity or sampling problem (Lyle; Schaul in the
  addendum) that a rate does not move; against: spikes cause forgetting.
- Candidates (six, 4 seeds each): floor 1e-4; damped cyclical; cosine with warm restarts; event-triggered restart (trigger
  3.1c at hunt 1 passive, then whichever of 3.1a to 3.1d passes the selectivity test) with decreasing amplitude; the
  same with constant amplitude; the same with a partial reset (rate returns to a lower peak, optimiser moments zeroed).
  Increasing amplitude and weight perturbation wait for a positive screen.
- Prerequisites: a detector that passes the section 3.1 selectivity test on existing runs; schedule options; recovery
  budgets (a maximum number of restarts per lesson and a maximum share of the lesson at a raised rate); restart and
  recovery logging (3.4); optional diagnostics (dormant fraction, effective rank).
- Design: screening, 4 seeds per arm, against the shared reference seeds 47 to 50; the surviving arm or two go into the
  factorial.
- Rough precision at 4 seeds: about 6.0 wins and at least plus or minus 39% on O3.
- Cost: 6 x 4 = 24 cells = 11.8 to 28.6 h (expected 20.6 h).
- **Testable proceed rule (retrospective, stage 1 follow-up).** Proceed if some definition among 3.1a to 3.1d passes the
  three selectivity conditions in section 3.1 on the existing 99 runs, and the flagged lessons include the forced hunt 1
  passive lessons (12 forced schedule lessons; at least 10 of the 12 flagged before their forced exit). **Defer if** no
  definition passes, since a trigger that fires in nearly every long lesson is a restart schedule, not an adaptive one,
  and that case is covered by the damped and warm-restart arms alone.

### Stage 8. Adaptive batch, target-KL and cadence (defer; 34 to 60 h as designed in the 6F stage 2 follow-up)

- Overlap: the evaluation-cadence and patience-by-samples experiment proposed in designs/EXP6F_STAGE2_DESIGN.md (arms
  V, W and A, about 34 h expected and 60 h conservative, plus a code change) answers RQ-082 and is also the batch half of
  this stage. They are one experiment, not two; the budget counts it once.
- Motivation: Smith and McCandlish: a rising batch can replace decay; the noise scale rises through training. 6F found
  128 games cost about 33% more interactions to criterion (O3, restricted geometric mean). H-102 and H-103 (target-KL) are
  open. Retrospective: in d_both the stop is inactive after about 100 updates into a lesson (stop share 0% against 44% to 52%
  in d_kl), because the schedule already keeps KL below the target; a stage on target-KL with the schedule on has little to
  act on late in a lesson.
- Candidates: batch 64 growing to 128 on stagnation (needs a passing detector); target-KL relative to the current rate;
  the cadence arms of the stage 2 design.
- Prerequisites: a mid-run batch change; per-lesson noise-scale logging; the 6F batch-by-schedule interaction first.
- Cost: 34 to 60 h as designed; not in the expected allocation. Defer until stages 3 to 7 have named a recipe.

### Stage 9. Integrated adaptive PPO (the factorial of section 5 serves as this stage)

- Candidates: the recipe from stages 3 to 7 against the shared reference. If both the adaptive-patience and the
  recovery arms help alone, the factorial of section 5 is the integrated test and a separate stage 9 is not run.
  If only one helps, run that arm plus the reference at 8 new seeds: 16 cells = 7.8 to 19.0 h (expected 13.8 h).
- Proceed only if at least one earlier stage shows a lever beyond S64.

### Stage 10. Independent confirmation (24 cells, 11.8 to 28.6 h; reserved)

- Fresh seeds from a new block, ideally on a second run host (the thermal event of 6F, drift in O4). The single adopted
  recipe against S64, 12 seeds each, S64 base: 24 cells = 11.8 to 28.6 h (expected 20.6 h).
- Correction to the earlier version: a three-arm version (candidate, S64 and C64, 12 seeds each) is 36 cells; at the 6F
  ranges that is 24 S64-type cells (11.8 to 28.6 h) plus 12 C64 cells (16.4 to 31.0 h), 28.2 to 59.6 h in all
  (expected 44.2 h). That can exceed a 40 h reserve, so the C64 arm is dropped from the reserved plan: 6F's C64 stays the
  constant-rate reference and the efficiency claim against C is taken from the 6F data.
- Proceed only after stage 9. Never spent on a lever that was only exploratory.

## 5. Owner's suggested factorial and the resource cap

The owner's factorial (patience: fixed or adaptive) x (schedule: standard or recovery-enabled), S64 base, from decision
item 7. Four cells: fixed and standard (the shared S64 reference, already paid for in stage 3); adaptive and standard;
fixed and recovery; adaptive and recovery.

- Seeds: 8 new per cell, the same block as the reference (47 to 54), if the reference arm is run first.
- Cost: 3 new cells x 8 = 24 cells = 11.8 to 28.6 h (expected 20.6 h). The reference is not paid twice.
- Proposed absolute cap: **40 machine-hours (elapsed) for the factorial, a per-cell cap of 4 h** (the S64 maximum is
  1.19 h, so 4 h marks a stall), and a stop at 25 h if fewer than half the runs have finished. The numbers are proposals.
- Precision: the interaction at 8 seeds a cell on O3 has standard error 0.19 x 0.707 = 0.134 and half-width 2.05 x 0.134 =
  0.28 log units, **at least plus or minus 32%** (a lower bound: the 0.19 is from capped values). A main effect has half-width at
  least 0.14 (13%). Only a large interaction is detectable.
- Prerequisite: the adaptive-patience and recovery arms must have passed screening (stages 5 and 7); a factorial of
  untested pieces confounds a broken implementation with a null.

### Allocation against the shared pool (elapsed time)

Pool: 135.9 h elapsed remain (COMPUTE_BUDGET.md section 6.7, lead's proposal). Less 6F stage 2 (S128g and four reference
reruns): 17 h expected, 33 h conservative. Shared pool: **118.9 h expected, 102.9 h conservative.** The earlier
"139 h" is withdrawn; the active-time figure (139.98 h) is not used, so one clock is used throughout.

| Stage | Cells | Expected (h) | Conservative (h) | Status |
| --- | --- | --- | --- | --- |
| 1 retrospective | 0 | 0 | 0 | done |
| 2 floors | (8 if run) | 0 | 0 | defer; 1e-4 arm folded into stage 7 |
| 3 ablation, with the shared S64 reference | 24 | 20.6 | 28.6 | proceed |
| 4 sensitivity | 16 | 13.8 | 19.0 | conditional on stage 3 |
| 5 patience and remediation | 24 | 20.6 | 28.6 | conditional on its first step |
| 6 lesson-specific | (16) | 0 | 0 | defer |
| 7 recovery screening | 24 | 20.6 | 28.6 | conditional on a passing detector |
| Factorial, serving as stage 9 | 24 | 20.6 | 28.6 | conditional on 5 and 7 |
| 8 batch, target-KL, cadence | (34 to 60 h) | 0 | 0 | defer; counted once with the 6F stage 2 follow-up |
| 10 confirmation (S64-based, 12 seeds) | 24 | 20.6 | 28.6 | reserved |
| **Total** | 136 | **116.8** | **162.0** | |

Arithmetic: expected 24 x 0.86 = 20.6 and 16 x 0.86 = 13.8; 5 x 20.6 + 13.8 = 116.8 h. Conservative 24 x 1.19 = 28.6 and
16 x 1.19 = 19.0; 5 x 28.6 + 19.0 = 162.0 h. A stand-alone stage 9 would add 13.8 expected only if the factorial is not
run.

Reading: the expected total (116.8 h) fits the expected pool (118.9 h) with about 2 h to spare. The conservative total
(162.0 h) is 59 h above the conservative pool (102.9 h), so not every stage can run at its conservative cost.
Proposed rule: hold back the stage 10 reserve first (20.6 h expected, 28.6 h conservative); run the other stages in
order, each gated as written; stop a stage that has used its conservative cost; stages 2, 6 and 8 stay deferred unless
an earlier stage frees hours. If the conservative case occurs, drop stage 4 first, then reduce stage 7 to four arms. The
cadence follow-up (34 to 60 h) cannot be afforded alongside this plan: it displaces stages 5 to 7 together, which is a
decision for the owner. This is a proposal.

## 6. Proposed registry changes

Existing ids checked: the registries run to RQ-083 and H-103; the 6D-against-6F comparison page
(analyses/EXP6D_6F_COMPARISON.md) proposes H-104 to H-106, so the next free ids are **H-107 and RQ-084**. The registry
owner assigns ids; RQ-NEW and H-NEW below are placeholders. No existing entry covers stagnation detection, adaptive
patience, recovery schedules, remediation or joint adaptation. RQ-082 (cadence and patience matched by samples)
overlaps stage 8, and its experiment is the one in designs/EXP6F_STAGE2_DESIGN.md, so stage 8 is not a separate question.

**RQ-079 (expanded).** Do forced promotions leave unmastered skills, and does the schedule's gain come from fewer
forced promotions? Expanded wording: measure mastery at lesson exit independently of the promotion trigger (fresh
evaluation seeds, definition 3.3), for forced against earned exits, then manipulate patience (shorter patience on hunt 1 passive, and an adaptive rule within an absolute cap) with the rate
schedule held fixed. Retrospective note to add: the schedule moves forced promotions from the beat lessons to hunt 1
passive (0 of 56 against 22 of 61 in beat lessons; 4 of 21 against 1 of 21 in hunt 1 passive), where the window statistic
was near zero, which looks like an exploration problem; no within-stratum link to solo wins is detected (5 forced
schedule runs). Outcomes: fresh skill at
exit, retention one and two lessons later, time in the next lesson, final O1 to O4. Links: RQ-083, H-083, stage 5.

**RQ-080 (expanded).** Does a floor on the lesson schedule's rate (none, 1e-4) change efficiency or
competence, and how much of the run does it bind? The 3e-5 and 1e-5 arms are dropped: they bind only in 12 forced lessons
of 9 runs and change a run's summed rate by at most 1.2% and 0.04% (retrospective). A 1e-4 floor bound in 15 of 37
schedule runs but 3 of 16 6F runs, so a whole-run screen has about 2 touched runs at 8 seeds. Deferred; the 1e-4 arm is
folded into the recovery screen (stage 7).

**RQ-081 (expanded).** Initial rate, decay and half-life: how sensitive are O2 to O4 to the initial rate (3e-4 to
3e-3) and to the half-life (70 to 280 iterations), and should the decay differ by lesson group? Order: one-factor
neighbours first, lesson-specific decay only after a response to decay is shown. Include the decay unit (per update,
per game, per interaction; designs/LR_DECAY_PER_GAME.md) in every report.

**RQ-NEW-1 (stagnation detection).** Can a lesson's stagnation be detected online, from the validation score alone,
early enough and reliably enough to act on (definition 3.1 and 3.2)? The best-so-far definition failed (58.7% of schedule
updates flagged, not selective). Outcome: the three selectivity conditions of section 3.1 for each of 3.1a to 3.1d, then
precision and recall against a later-progress label and the false-trigger rate under the shuffled null.

**RQ-NEW-2 (adaptive patience).** Does extending patience while the learner makes meaningful progress, and
shortening it on stagnation, within an absolute per-lesson cap, beat a fixed patience on O1 to O4 and on mastery at
exit? Competing: fixed patience at its best value is as good (adaptation buys nothing).

**RQ-NEW-3 (recovery schedules).** After stagnation, do rate recovery schedules (damped cyclical, warm restarts,
event-triggered restarts with decreasing, constant or increasing amplitude, partial resets, optimiser-state resets,
recovery budgets) restore progress, and at what cost in interactions? Competing: stalls are plasticity or sampling
limits that a rate does not move (Lyle; Schaul).

**RQ-NEW-4 (remediation).** Does returning to an earlier lesson after a forced promotion with low mastery (a
remediation step) improve final competence enough to repay its interactions?

**RQ-NEW-5 (joint adaptation).** After each lever is isolated, do rate, batch, target-KL and patience adapt jointly
better than the best single-lever recipe, and is the interaction positive? Long-term; not scheduled.

**RQ-NEW-6 (optimiser state at promotion).** Does zeroing Adam's moment estimates at promotion change early-lesson
progress, separately from the rate reset? (Asadi; Liu.) Small and cheap; first check whether the code already does it.

**H-NEW-1 (RQ-079).** Forced exits with a fresh skill below the bar are followed by longer next lessons than earned
exits (a retrospective association). Decided by: stage 1 and stage 5. Exploratory.

**H-NEW-2 (RQ-080).** At floor 1e-4 and decay 0.005, floor-bound updates are under 10 percent of a run's updates in at
least 75 percent of runs, so a 1e-4 floor cannot change O2 to O4 by more than a small amount in most runs. Decided by:
per-run floor shares from the retrospective scripts' tables. **The retrospective page does not give per-run shares**: it
gives arm-level shares (2.9% to 24.7% of an arm's updates), run counts (15 of 37; 3 of 16 in 6F) and the overall 13.9%
of updates, so this hypothesis cannot be decided from the page. It is undecided until the per-run table is read.

**H-NEW-3 (RQ-NEW-1).** At least one of the proposed stagnation definitions 3.1a to 3.1d passes the three
selectivity conditions of section 3.1 on the existing 99 runs: at most 25 percent of lesson-updates after update 200 flagged
in the constant 64-game arms, a flag rate in the 100 updates before a forced exit at least three times that before an
earned exit, and a flagged share within 10 points across the parameter grid. The best-so-far definition already failed
(73.0 percent flagged). Decided by: the retrospective scripts rerun with the new definitions. Exploratory.

**H-NEW-4 (RQ-NEW-2).** Adaptive patience reduces forced promotions without raising median interactions to
criterion by more than the practical threshold. Decided by: stage 5.

**H-NEW-5 (RQ-NEW-3).** An event-triggered restart with decreasing amplitude shortens recovery time (3.4) compared
with the lesson schedule alone, and constant or increasing amplitude does not. Decided by: stage 7. The
literature does not decide it (Smith found cycling helpful in supervised settings; Gotmare doubts the mechanisms).

**H-NEW-6 (RQ-NEW-3, null).** Recovery schedules do not improve recovery time when stagnation coincides with
dormant-unit or effective-rank decline (Lyle; Sokar), because the limit is representational. Decided by: stage 7
with the diagnostics logged.

**H-NEW-7 (H-100 split).** The efficiency gain of the lesson schedule is retained by a global decay without
promotion resets (stage 3 arm G). Competing: it is lost, so the reset is the active ingredient.

**H-NEW-9 (hunt 1 passive).** The forced hunt 1 passive lessons under the schedule are exploration-limited, not
rate-limited: the learner has produced almost no kills in them (window statistic 0.0008 of the bar at updates 300 to 399),
and a restart or a higher rate at the lesson does not raise the share earned. Decided by: stage 5's first step
(kills per game from existing logs), then the hunt 1 passive restart arm of stage 7.

**H-NEW-8 (RQ-NEW-5).** A within-lesson batch increase from 64 to 128 on stagnation shortens late-lesson time
without the early-lesson sample penalty seen at fixed 128 (6F O3). Decided by: stage 8; deferred.

## 7. Limits of this page

- Papers were read at abstract level only; every "found" is the abstract's claim. The Nature version of Dohare and
  others was not opened. No full paper was read, so the Limits lines for each paper are this page's judgment.
- Per-cell hours and spreads are from 6F stage 1 and the corrected analysis; precision figures are derived, rough, assume
  near-normal log values and ignore censoring. The O3 spread is from capped values, so the percentage intervals are lower
  bounds on width.
- Retrospective findings are association over finished runs, exploratory and uncorrected; floor counts describe the
  realised paths, not paths under a floor.
- Not checked: whether the trainer already resets Adam's moments at promotion, and its beta2; which old run folders
  hold policy checkpoints for the mastery measure; per-run floor shares.
- The 135.9 h and the stage 2 costs are taken from COMPUTE_BUDGET.md section 6.7 and designs/EXP6F_STAGE2_DESIGN.md
  section 6, not recomputed from the ledger.

## Lead's verification note (2026-12-25)

Optimiser state at promotion, checked in the code: the policy's Adam optimiser is created once
(`hunger_games/training/reinforce.py` line 542, beta1 0.9, beta2 0.999 in `hunger_games/brain/mlp.py`) and is never
recreated. At a promotion the lesson schedule changes only the learning rate (`reinforce.py` line 968); Adam's moment
estimates carry over. The one exception is `grow_on_promotion`, which widens the network and maps the Adam state
with it (`reinforce.py` line 739). So every schedule run so far has reset the rate and kept the moments: an optimiser
reset is a separate, untested intervention, and a stage that tests it must say so rather than combine the two.
