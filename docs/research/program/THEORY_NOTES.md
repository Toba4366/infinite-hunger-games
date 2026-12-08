# Theory notes

What theory predicts for the program's standing results, written 2026-12-07 (night) for release 0.12.1 while
experiment 6A was running (`results/exp6a_orchestrator.log`). Three parts: for each standing result, the account
that predicts it, the account that predicts the opposite, and the named experiment that would decide between
them; the sequential-testing arithmetic of the ladder, computed from the project's own functions; and the
budget-basis question with a reporting convention for the papers. Every project claim cites
[FINDINGS.md](FINDINGS.md) by finding id or a file; every literature claim cites
[LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) or [LITERATURE_REVIEW_ADDENDUM.md](LITERATURE_REVIEW_ADDENDUM.md)
by author. "Account" below means a mechanism stated so that an experiment can refute it; none is a finding.
Evidence grade: exploratory; nothing here changes a registered grade.

The standing results covered are those graded confirmed or supported in FINDINGS.md, grouped where several share
one mechanism, plus the preliminary 64-game result (F-017, F-063's batch64 exception and F-070, with F-018 as the
supported part). Infrastructure findings (F-005, F-009, F-074, F-075) are not theoretical and are left out;
F-066 (reproducibility) and F-065 (a design fact) are noted briefly.

## 1. Standing results: predicting account, opposite account, deciding experiment

### 1.1 Warm PPO un-sharpens the imitation copy (F-011, confirmed)

Entropy rose in every warm PPO run of experiments 1 to 4 under lr 1e-3, entropy bonus 0.01, four passes, clip 0.2,
from about 0.45 to between 1.2 and 2.0 depending on the run's length (0.45 to 1.82 in full_methods, to about 1.2 in
sizes, to 1.17 and 1.44 in initializers, 0.48 to 1.85, 1.73 and 1.99 in the longer runs; F-011).

- **Predicting account (optimisation).** Four passes of the clipped surrogate on one batch do not bound the KL
  between the old and new policies (Wang and others 2019, addendum section 1; Schulman 2017 built the adaptive
  penalty for the same reason), and the entropy bonus's gradient is largest where the policy is sharpest, so a
  sharp warm start is pushed toward uniform faster than the reward pulls it back. Prediction: stopping the passes
  on a KL target or using one pass holds entropy roughly flat for the same reward.
- **Opposite account (reward optimum).** The teacher is sharper than the reward's optimum: against a stochastic
  field with the survival tick dominating (F-043), a higher-entropy policy scores as well or better, so any
  correct optimiser raises entropy and the rise is learning, not damage. Prediction: a one-pass or KL-stopped
  update raises entropy at the same rate, and the un-sharpened policy's training return is not lower.
- **Third account (warm-start gap).** Ash and Adams 2020 (addendum section 2): continuing from trained weights
  reaches the same loss as training from scratch but generalises worse, so the copy's tournament strength fades
  for reasons unrelated to entropy. Prediction: shrink-and-perturb at the start of fine-tuning beats both the
  plain warm start and the KL-stopped one in the tournament.
- **Deciding experiment.** RQ-011's proposed design (warm PPO at lr 1e-4 to 1e-3 crossed with entropy 0.001 and
  0.01 and `target_kl` on, three seeds, 150 iterations; [RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml)
  RQ-011) with the entropy slope and `train_return` as outcomes. The optimisation account is refuted if
  `target_kl` at the pilot's k_strong (0.011) leaves the slope unchanged; the reward account is refuted if the
  slope falls to zero while `train_return` holds. It costs about 150 x 4.41 s per run at 64 games
  ([COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) section 1), under 15 minutes a run, so it fits inside the pilot cap.

### 1.2 A bigger rollout batch is the lever for a cold start (F-012 and F-018 supported; F-017 preliminary)

- **Predicting account (gradient noise).** Below the critical batch size, steps to a target fall about linearly
  with the batch (McCandlish; Shallue, in the review), so at 16 games the gradient is too noisy for the clipped
  update to make progress on the ladder and at 64 it is not. Prediction: at equal updates the larger batch wins
  by about the batch ratio until the critical batch, after which the gain stops.
- **Opposite account (wall-clock amortisation).** The iteration's fixed cost (0.66 s of 4.41 s at 64 games,
  COMPUTE_BUDGET.md section 1) and the parallel pool mean more games per update are cheap, so at equal wall clock
  the big batch simply plays more games; at equal samples 16 games x 12,600 updates would match 64 x 3,150.
  Prediction: no difference at equal samples.
- **A third account (validation coverage).** The criterion is tested on the same iteration count regardless of
  batch, so a 64-game learner has four times the training games per confirmation attempt and arrives at each
  attempt with a more settled policy; the ladder gain is in the attempt rate, not in the gradient. Prediction:
  the gain vanishes when attempts are indexed by games rather than iterations.
- **Deciding experiment.** 6E's three readings (designs/EXP6_DESIGN.md 1.4 and 2.5) decide between the first two
  at 64 against 128; the missing 16-game cell at the 5b seeds under the 0.11 rules (TD-039) at equal samples
  (12,600 iterations, about 5.8 hours at 1.65 s an iteration) decides them at 16 against 64, where the project's
  claim actually lives. The third account is decided by re-indexing the existing ledgers by training games, an
  analysis only.

### 1.3 Cold PPO learns faster than cold REINFORCE at every setting (F-006, supported; F-010 preliminary)

- **Predicting account (variance and reuse).** The GAE critic and four passes give PPO a lower-variance,
  more-reused gradient (Schulman 2016; Schulman 2017, in the review). Prediction: REINFORCE at 64 games per
  update narrows the gap, since the batch reduces its variance too.
- **Opposite account (step control).** REINFORCE's failure is a step-size failure (lr 3e-3 on an unclipped
  objective), not variance; F-010's "nothing at any batch size" already weighs against the pure variance account
  and for this one. Prediction: REINFORCE with the clip and one pass (PPO at one pass, the "REINFORCE with GAE
  and a clip" of `docs/training/ppo.md`) matches four-pass PPO on the ladder.
- **Deciding experiment.** PPO at `update_epochs` 1 against 4 at 64 games, three seeds, 1,000 iterations;
  REINFORCE's learning rate swept 3e-4 to 3e-3 at 64 games on one seed. If one-pass PPO climbs like four-pass,
  reuse is not the mechanism; if REINFORCE at a small rate climbs, the step account holds.

### 1.4 The discount hump and its dependence on lambda (F-038, F-039, F-050, supported; F-016 supported)

Cold PPO's wins peak at discount 0.995 and fall at 0.999; lambda 0.98 and 0.99 destroy the peak (F-039); cold
REINFORCE cannot use a long horizon (F-016).

- **Predicting account (bias-variance of GAE).** A long discount with high lambda is a Monte Carlo return over a
  game of about 300 ticks and 24 agents; its variance swamps the signal, and a short lambda keeps the critic's
  bias but not the variance (Schulman 2016, in the review). Prediction: `value_loss`, which the project logs,
  rises with lambda at fixed discount, and a larger or longer-trained critic moves the hump right.
- **Opposite account (reward timescale).** The survival tick makes the reward's optimum a policy that lives a few
  hundred ticks; beyond that horizon the discount only adds noise because nothing after 300 ticks is reachable.
  Prediction: the hump's position does not move with critic capacity or lambda once the critic fits, and moves
  with `max_days`.
- **Deciding experiment.** `value_loss` by discount and lambda from the saved experiment-4 learning rows (an
  analysis only), then a two-seed cell at discount 0.999, lambda 0.95, with hidden (128, 64) for the value
  network only (the project trains a separate value network; `docs/training/reinforce.md`, not re-read). If the
  hump moves right, the bias-variance account holds; if not, the timescale account does.

### 1.5 A criterion pass certifies beating luck plus the margin, worth 6 to 12 of 75 (F-029 supported; F-076 preliminary)

- **Predicting account (the bar is what it says).** The rule tests wins against chance plus 0.03 (null 0.072) on
  60 fresh games (`hunger_games/training/common.py`, `Curriculum.needed`); a learner with a true rate near 0.12
  passes eventually and plays the tournament at its true rate, 6 to 12 of 75 (0.08 to 0.16). Prediction: a
  certified champion's rate on a fresh 300-game panel equals its pass batch's rate within binomial error.
- **Opposite account (winner's curse).** The pass is a stopping time at a lucky batch, so the certifying count
  (9 to 17 of 60, 0.15 to 0.28: 11 for the rewards2 shaped pass, 11 for batch_size e64, 9 for the frontier kill-2
  seed-21 pass, 11 for the coward field, 15 and 17 for batch64 seeds 20 and 21, from each page's README) overstates
  the true rate, and the tournament shows the shrinkage. Prediction:
  the fresh-panel rate is systematically below the certifying batch's rate, by more than the tournament's own
  binomial error allows.
- **Deciding experiment.** Replay the six certified champions of experiments 5 and 5b (F-029 lists them) on 300
  fresh games each, an analysis-grade tournament of 1,800 games (about 0.06 s a game, under three minutes), and
  compare each champion's rate with its certifying batch. Note the batch64 passes were at 15 and 17 of 60 (0.25
  and 0.28) and their tournaments 5 and 12 of 75 (0.07 and 0.16), which the winner's-curse account predicts and
  the first account does not; this is a prediction to check, not a finding.

### 1.6 Luck accounts for 2.2 passed batches per hundred, above the pre-stated one per hundred (F-027, supported)

An arithmetic result: 8.0 lucky batches expected in 362 passed, 5.7 of them on beat 1 where chance is 0.5 and
the bar 40 of 60 (tail 0.0067 per attempt under the 0.10 rules). No account predicts the opposite; what the
number implies for the next design is in section 2. The one testable account is about the window stage, which
the expected-lucky column omits (F-027, Limitations): overlapping 30-game windows checked every iteration are
not independent attempts, so the realised lucky count could be above or below 8.0. Deciding analysis: simulate
a learner at exactly the null through the window-then-batch rule and count passes, against the ledgers'
attempt counts.

### 1.7 The ladder's wall is beat 1 for cold learners and beat 3 for warm ones (F-028, supported); the patience is the gate at beat 1 (F-030, preliminary)

- **Predicting account (sampling, ray interference).** Beating one voter one-to-one needs closing on a fleeing
  opponent, which a policy that hides never samples, so its advantage is never estimated (Schaul and others
  2019 on plateaus from the coupling of learning and data, addendum section 2; RQ-055). Prediction: the beat-1
  wall does not move with the bar (F-030 found this at one seed) or the step size (6C), and does move when the
  prey is slowed or the arena shrunk (a reverse curriculum, Florensa, in the review).
- **Opposite account (capacity or plasticity).** The policy has lost the ability to learn by the time it reaches
  beat 1 after 500 to 1,000 iterations (Dohare and others; Lyle and others, addendum section 2). Prediction:
  dead-unit and weight-norm diagnostics worsen along the ladder, and a reset or a cold start at beat 1 learns
  it faster than the learner that climbed to it.
- **Deciding experiment.** A cold start placed directly on beat 1 (the curriculum entered at that lesson) at
  three seeds against the control's beat-1 duration (472 iterations, sd 390, designs/EXP6_DESIGN.md 1.5). If the
  fresh network is no faster, the sampling account holds; if it is, the plasticity account does. Add the
  diagnostics the addendum names to `learning.json` first (a 0.13 item).

### 1.8 Learners stay at the level of the first bars rather than forgetting (F-031, F-032, supported)

- **Predicting account (compatible skills).** Surviving and hunting are not in conflict with hiding, so there is
  no interference to forget by (Kirkpatrick's catastrophic forgetting, in the review, needs conflicting
  gradients). Prediction: retention slips are binomial noise around the bar, one game of five, with no trend.
- **Opposite account (interference masked by resolution).** Forgetting exists but a five-game panel in steps of
  0.2 cannot see it (F-032). Prediction: a 30-game panel judged by the promotion test shows a downward trend on
  the survive lessons after the combat lessons begin.
- **Deciding experiment.** RQ-040's larger panel on saved champions: replay the 88 saved retention matrices'
  checkpoints at 30 games a lesson (an analysis of saved weights). The warm GA's clear forgetting (F-073) is the
  positive control.

### 1.9 Under the 0.10 rules the earlier passes measured luck and six-copy crowding (F-034, F-022, supported and confirmed)

Arithmetic plus the regime change: 100 passes in 219 variants under point bars, 4 in 118 under tested bars. The
account is the rule's own: a point bar on a two-game window is passed by chance within thousands of iterations
(F-022). The only competing account, that the 0.10 rules are too hard rather than the old ones too easy, is
answered by the lucky arithmetic of section 2 (the new rule's error is under alpha per lesson by construction)
and by the tournament rates of the certified champions (section 1.5): a rule that certified 100 learners of
which the best won 0.29 of six-copy games against a 0.25 equal-strength line (F-062) was not measuring skill.
No further experiment is needed; the regime change is a design fact.

### 1.10 Health-potential shaping is robustly bad (F-046, supported); the approach term teaches survival not fighting (F-036, preliminary)

- **Predicting account (finite-budget dynamics).** Potential-based shaping preserves the optimal policy (Ng, in
  the review) but changes the learning dynamics; a health potential pays staying healthy, which at a cold start
  is standing still, so the learner never finds water before the budget ends (the 29 hazard and 32 starvation
  deaths in 30 games, F-046). Prediction: the same potential with `need_gain` kept (the frontier cell set it to
  0, F-046 Limitations) is no longer fatal but still does not help.
- **Opposite account (Ng holds in practice).** Shaping is harmless and the 0 of 600 is the `need_gain` confound
  alone. Prediction: with `need_gain` kept the potential cell matches the default.
- **Deciding experiment.** RQ-042's two-seed check with `need_gain` kept, 1,000 iterations.

### 1.11 The frontier's one-seed standouts did not replicate (F-047, F-048, F-049, supported)

- **Predicting account (selection).** Choosing the best of 43 cells at one seed selects noise (Henderson; Colas,
  in the review); regression to the mean follows. Prediction: a fresh seed on any chosen cell lands near the
  pooled mean of its setting, which F-048 and F-049 show (0, 4, 1, 0 of 75 where one seed gave 29).
- **Opposite account (rule change).** The effect was real under the 0.9 rules (six copies, point bars) and the
  0.10 rules removed it. Prediction: rerunning the standout under the 0.9 rules at seeds 19 to 21 reproduces 29
  of 75.
- **Deciding experiment.** The rerun under the old rules at three seeds (about 1,000 iterations each at 16
  games, under the two-hour cap in total on 0.12.1 code). The project has not run it; the cross-regime count in
  F-034 makes the selection account the default.

### 1.12 Cold learners under the default reward are hiders; a kill reward buys hunting and no more wins (F-051 confirmed; F-041 preliminary)

- **Predicting account (the reward's optimum is hiding).** The death and injury penalties read as "stay away"
  (F-044); with the survival tick, hiding is the optimum a cold learner can reach, and paying for kills moves
  behaviour without moving wins because kills cost survival (F-041).
- **Opposite account (exploration).** Fighting wins would be found if sampled; the hider never samples a fight
  it could win, so the value of attacking is never estimated. Prediction: a learner started warm from a fighter
  (the imitation copy) under the default reward keeps fighting and wins more than the hider; warm REINFORCE's
  0.64 kills and 22 of 75 (F-051, F-001) are consistent with this and with the reward account both, since the
  warm start also inherits the teacher's survival.
- **Deciding experiment.** Cold PPO with both penalties removed at three seeds against the default (the
  experiment-4 ablation at one seed gave 20 against 18 wins with 0.13 kills, F-044). If wins rise with kills, the
  reward account holds; if kills rise and wins do not, exploration is not the limit either and the win objective
  is simply indifferent to fighting in this field.

### 1.13 Six copies of no champion beat the voting brain; a six-copy rate is a capture rate (F-062; F-063, whose registry grade is preliminary for the batch64 exception, with the general case read here as standing on F-062; F-065 a design fact)

- **Predicting account (crowding and self-kills).** Copies share one policy and therefore the same water and
  the same reaction to each other; they crowd and kill each other (F-065), so the team's capture rate is pulled
  to or under the documented 0.207 chance line (designs/EXP7_DESIGN.md 2.1 finds the roster held at 24, so the line
  is 0.25; erratum pending) even when a single copy is above its 1 in 24 (Leibo 2017 on scarcity-driven
  conflict, in the review).
- **Opposite account (a team is a stronger unit).** Six copies that each beat chance should capture more than six
  independent tributes would; parameter sharing is a strength in cooperative MARL (Gupta; Terry, in the
  review). Prediction: the capture rate exceeds the line by about the per-copy edge.
- **Deciding experiment.** The copy-count brief's design ([C], via the review): one, three and six copies of the
  same champion at matched games, with opponent-only kills and copies alive at the end logged; the batch64 teams
  at 0.25 against the documented 0.207 (p 0.04 uncorrected, F-063; exactly chance once the erratum lands) make the crowding account's prediction (teams at the line)
  weaker for the 64-game champions, who stay near the field and rarely attack (F-070), than for the frontier's.

### 1.14 Evolution as configured does not learn (F-071, F-072 confirmed; F-061 preliminary)

- **Predicting account (deceptive fitness, no gradient).** A fitness of survival ticks is deceptive for a random
  network: the first ticks are earned by standing still, far from water (Lehman and Stanley, in the review), and
  a population of 48 on a 50-by-16 interface has no gradient toward drinking.
- **Opposite account (budget).** The GA's trend of +3.5 ticks per 100 generations (F-071) is real and would reach
  the bar given 20,000 generations; the method is slow, not blind. Prediction: extending any GA run reaches the
  survive bar at a predictable generation.
- **Deciding experiment.** Novelty search on the behaviour vector at equal evaluations against the plain GA on
  the survive lesson, two seeds, 2,000 generations; NEAT with the speciation defect fixed (RQ-024). If novelty
  reaches the bar where fitness does not, deception is the account; if neither does within the budget and the
  trend continues, the budget account stands as unfalsified.

### 1.15 Net2Wider preserves the policy; growing did not beat starting wide (F-057 supported; F-058 preliminary)

- **Predicting account (function preservation).** The widening is an exact function-preserving map, so KL under
  1e-6 is a property of the construction, not a finding about learning; nothing in it predicts a benefit from
  growing.
- **Opposite account (capacity curriculum).** A small network learns the early lessons faster and the widened one
  inherits them, so grown should beat fixed on time to criterion. Prediction: grown reaches the survive and hunt
  lessons sooner.
- **Third account (warm-start gap).** Ash and Adams predicts the grown network generalises worse than one trained
  wide from the start.
- **Deciding experiment.** RQ-030's grown against fixed at five seeds, with the per-lesson durations as the
  outcome (the capacity account predicts an early gain even if the tournament ties).

### 1.16 The legality mask's one-seed gap was not confirmed (F-059 preliminary, F-060 supported as absence of evidence)

- **Predicting account.** The mask matters in proportion to the share of illegal actions sampled (Huang and
  Ontañón, in the review); if that share is small in this menu, the effect is small and four seeds cannot see it.
- **Opposite account.** The mask changes the policy gradient's support and should help at any share.
- **Deciding analysis.** Log the illegal-action share per lesson from the saved champions (an analysis of
  replays) and test whether the mask-on advantage by seed (+10, +7, -7, 0; designs/EXP6_DESIGN.md 1.2)
  correlates with it. The design keeps the mask as a paired control in experiment 6.

### 1.17 Zero weights never learn; Xavier over He (F-056, supported for the zeros)

The zeros result is deterministic symmetry (every unit identical, every gradient identical); nothing opposes
it. The Xavier-against-He half is one seed and confounded (F-056); the account that predicts He worse for a
tanh-or-sigmoid network is the variance-scaling argument of both papers (in the review), and the deciding
experiment is RQ-005's five seeds with the imitation budget fixed. Low priority.

### 1.18 Reproducibility (F-066, confirmed) and the pilot's instrument check (F-077, supported)

Both are design facts. F-066's untested part is reproducibility across worker counts and machines; the account
that predicts a difference is floating-point reduction order in the pool, and the test is the golden baseline
at one, four and six workers, which 0.12.1 widened (`tests/test_golden.py`). F-077's content that matters for
theory is in section 1.19.

### 1.19 The preliminary 64-game result: 37 of 300, teams at 0.25, two champions of a new kind (F-018 supported; F-017, F-063's exception, F-070 preliminary)

- **Predicting account (competence).** The batch size bought competence (section 1.2) and the solo rate 0.123
  against the imitation control's 0.047 is the first real edge over the teacher's copy. Prediction: the
  seed-level reanalysis (RQ-054) keeps the difference significant, and 6E extends it.
- **Opposite account (behaviour and a weak control).** The batch changed what the learner became (near the
  field, rarely attacking; F-070), the solo tournament against a fixed field rewards that kind, and the control
  is at chance (F-068), so "beats the control" is weak evidence (addendum section 6). Prediction: the 64-game
  champions lose to the frontier's champions in a cross-tournament even though they beat the voting brain more
  often, and against the archetype fields their edge disappears.
- **Statistical prediction.** Under the design's measured overdispersion (variance ratio 1.18 over four runs,
  designs/EXP6_DESIGN.md 1.5), the pooled test's z shrinks by about 1.09 and the p of 0.0011 against the control
  moves above the 0.00104 line; a run-level test at four seeds (11, 9, 5, 12 against 4, 2, 3, 5) is significant
  at 0.05 but not at the experiment-wide level. Prediction for RQ-054's reanalysis: the result is graded
  supported on direction and inconclusive on the corrected comparison with the control, as RESEARCH_STATUS.md
  already says.
- **Deciding experiments.** RQ-054's reanalysis (analysis only); the cross-tournament of RQ-050 on a fixed seed
  bank (experiment 7); 6E on fresh seeds.

### 1.20 The pilot's KL scale differs by lesson (F-077)

- **Predicting account (state-distribution scale).** The k3 estimate is a mean over the states the batch visited;
  a two-tribute survive game and a 24-tribute beat-23 game have different action distributions and different
  numbers of decisions per game, so the same weight change gives a different mean KL. Prediction: `extra_kl`
  after four passes rises along the ladder, and a fixed target fires on a rising share of updates, so k_strong
  (0.011) is a strong stop early and a near-always stop late.
- **Opposite account (trust region is a property of the optimiser).** With advantages normalised per epoch and a
  fixed clip, the per-update KL is set by the step and the clip, not by the lesson. Prediction: `extra_kl` is
  flat along the ladder and the stop rate is constant.
- **Deciding experiment.** 6A itself, reading `extra_early_stopped` and `extra_kl` by lesson from the monitor and
  treatment arms (the design's own "finding to record", designs/EXP6_DESIGN.md 2.1). The pilot's survive-the-rules
  figures (0.0151 to 0.0201 against 0.0107 to 0.0148) already lean to the first account on ten updates.

## 2. The sequential-testing arithmetic of the ladder

Computed with the project's `significant_wins`, `spent_alpha`, `binomial_tail` and `games_for_power`
(`hunger_games/training/common.py`) and a 20,000-replicate simulation per cell; the script is in the session
scratchpad (`ladder_arith.py`) and is reproducible from the numbers below.

### 2.1 The rule in force

One learner among 23 voters wins by chance 1 in 24 (0.0417); with the 0.03 margin the null on the top win lesson
and the criterion is 0.0717. A window of 30 games needs 7 wins (tail 0.0045 at alpha 0.01). The k-th
confirmation batch on a lesson is judged at alpha / (k (k + 1)), so the 60-game bar rises: 11, 12, 13, 13, 13, 14,
14 wins for attempts 1 to 7, matching the batch64 page's "11 to 15" over 17 to 20 attempts
([../../results/batch64/README.md](../../results/batch64/README.md)). The README's "7 of 30 then 10 of 60" and
"power 0.79 at a true rate of 0.20" (`README.md` line 415; H-075) describe a 60-game batch at the full alpha
without spending; under spending the first batch needs 11 and has power 0.68.

| attempt k | level | needed of 60 | luck passes | power at 0.20 | at 0.15 | at 0.123 |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 0.00500 | 11 | 0.0033 | 0.677 | 0.284 | 0.113 |
| 2 | 0.00167 | 12 | 0.0010 | 0.551 | 0.181 | 0.059 |
| 3 to 5 | 0.00083 to 0.00033 | 13 | 0.0003 | 0.424 | 0.106 | 0.029 |
| 6, 7 | 0.00024, 0.00018 | 14 | 0.0001 | 0.306 | 0.058 | 0.013 |
| no spending (0.10.3) | 0.01 | 10 | 0.0106 | 0.787 | | |
| 0.10 rule, no margin | 0.01 | 8 | | 0.933 | | |

`games_for_power` says a single batch that detects 0.20 against 0.0717 at power 0.8 and alpha 0.01 needs 67
games; 0.15 needs 148; 0.123 (the batch64 pooled rate) needs 322. The 60-game batch is sized for a learner at
0.20 and cannot see one at 0.12 in one try.

### 2.2 Alpha across attempts: what each rule does to a learner of known rate

Probability of passing within K attempts (simulation, 20,000 replicates, batches independent):

| true rate | K | spending (0.11 rule) | fixed alpha (0.10.3) | e-process (section 2.4) |
| --- | --- | --- | --- | --- |
| 0.0717 (null) | 1 | 0.0037 | 0.0106 | 0.0001 |
| 0.0717 | 5 | 0.0056 | 0.0488 | 0.0003 |
| 0.0717 | 20 | 0.0063 | 0.1805 | 0.0006 |
| 0.10 | 20 | 0.084 | 0.788 | 0.398 |
| 0.123 | 5 | 0.234 | 0.668 | 0.294 |
| 0.123 | 20 | 0.326 | 0.988 | 0.984 |
| 0.15 | 5 | 0.577 | 0.928 | 0.785 |
| 0.15 | 20 | 0.778 | 1.000 | 1.000 |
| 0.20 | 5 | 0.971 | 1.000 | 0.998 |

Reading: the 0.10.3 rule certified a null learner 18 percent of the time by the twentieth attempt, which is
F-022's mechanism in numbers; the spending rule holds the null under 0.0063 at twenty attempts (the bound is
alpha times K / (K + 1)), which is F-019 working. The cost is power: a learner at 0.123, the rate the project's
best cold setting actually plays at (F-018), is certified by the spending rule one time in three after twenty
attempts, and one at 0.15 three times in four. Seeds 16 and 19 of batch64 (tournaments 11 and 9 of 75, about
0.13) making 17 and 20 attempts with best batches of 12 and 11 (F-019) are what this table predicts for true
positives of that size: the rule's error rate is right and its power at the rates the learners reach is low.

### 2.3 What 2.2 per hundred implies for the next design

The 8.0 lucky batches in 362 (F-027) were under the 0.10 rules, where every attempt was judged at alpha and the
expected lucky count grew with the attempt count (about 850 beat-1 attempts at a tail of 0.0067 give the 5.7 on
beat 1). Under the 0.11 spending rule the expected lucky passes per learner per lesson are bounded by alpha
regardless of attempts, and the batch64 ledgers measured 0.02 per learner over the whole ladder
([../../results/batch64/README.md](../../results/batch64/README.md)). For experiment 6's plan A (about 75 runs
of up to nine lessons, COMPUTE_BUDGET.md section 3) the worst case, every learner at the null on every lesson,
is at most 0.01 x 675 = 6.75 expected lucky promotions campaign-wide, and the realistic figure from the ledgers
is 0.02 x 75 = 1.5, against roughly 600 to 700 passed batches, so about 0.2 per hundred. The paper's threshold
of one lucky pass per hundred passed batches, missed at 2.2 under the 0.10 rules, is met under the 0.11 rules by
construction. Two consequences for the design and the papers:

1. State the luck budget per learner-lesson (alpha) rather than per hundred passes, because the per-hundred
   figure depends on how many attempts learners happen to make; report the realised expected-lucky sum from
   the ledgers next to it, as `experiments/analyze_promotions.py` already computes.
2. Count the window stage. The expected-lucky column sums batch tails only (F-027, Limitations); the window
   that triggers a batch is itself a test at alpha on overlapping games, so the realised rate at which null
   learners reach a batch is not the independent-attempt figure. A simulation of the full window-then-batch
   rule at the null is a small analysis that closes this.

### 2.4 Would an anytime-valid test change the bars

The e-process simulated above is the simplest anytime-valid test for a binomial rate: the Beta(1, 1)-mixture
likelihood ratio of the cumulative wins over all confirmation games on a lesson against the point null 0.0717
(Robbins 1970; Ramdas and others 2023; Grünwald and others 2024, addendum section 8), certifying when it reaches
1 / alpha = 100. It is valid at every attempt without spending, and it keeps every game the failed batches
played instead of discarding them. The table in 2.2 shows what changes:

- At the null it is more conservative than spending (0.0006 against 0.0063 at twenty attempts), so the error
  rate is not the cost.
- On the first attempt it almost never certifies (0.012 at 0.123, 0.30 at 0.20, against spending's 0.11 and
  0.68): the bar on the first batch rises, because one 60-game batch is weak evidence against a composite null.
- By five attempts it has caught up (0.29 against 0.23 at 0.123; 0.79 against 0.58 at 0.15; 0.998 against 0.97 at
  0.20) and by twenty it certifies a learner at 0.123 almost surely (0.98 against 0.33) and one at 0.10 four times
  in ten (0.40 against 0.08).

So yes: an anytime-valid rule would change the bars from "the k-th batch needs n_k of 60" to "the cumulative
wins over all batches on this lesson must cross a boundary", would certify later on the first attempt and
much more often on later ones at the rates the project's learners reach, and would hold the same alpha. Three
cautions before adopting it for v0.13.x:

1. **The learner changes between batches.** The e-process assumes one rate; a learner that improves between
   attempts is pooled with its earlier, weaker self, which biases the cumulative test downward, and one that
   gets worse is credited with its earlier wins. The spending rule has the same problem in a milder form (it
   discards the earlier batches, which under-uses evidence but never credits a stale policy). A time-decayed or
   windowed e-process, or restarting the process on a forced promotion, is the design question to settle first.
2. **The null is composite.** The simulation tests the point null at chance plus the margin, which is the
   boundary of "at or below the margin"; the one-sided construction for the composite null is standard and
   slightly more conservative, and should be the one implemented.
3. **The window stage stays.** The window (7 of 30) decides when a batch is played; nothing above changes it,
   and section 2.3's second point applies.

The effect-size question is separate: the margin sets the null at 0.072, so a learner at 0.12 is a true
positive under the current definition, and the current rule's low power for it is a power problem, not a
definition. If the owner wants the criterion to mean "clearly strong" (0.20 or more), the margin, not the test,
is the lever, and `games_for_power` gives the batch size.

### 2.5 The alpha across lessons and the campaign

Each lesson spends at most alpha, so a null learner is certified somewhere on a nine-lesson ladder with
probability at most about 0.09; only the final criterion is reported as the certificate, and the earlier
lessons are forced by the patience when failed, so their error lands on the ladder record, not on the
certificate. Across experiment 6's stages the design corrects the tournament comparisons by Holm within a stage
(designs/EXP6_DESIGN.md 1.7) and does not correct the criterion events, which are reported as censored
survival; that is consistent, since the criterion is a within-run measurement and not a hypothesis test across
arms.

## 3. The budget basis

### 3.1 Why the four bases answer different questions here

- **Equal updates** (iterations) asks about the optimiser: given the same number of gradient steps, which
  setting learns more. It is the project's cap (3,150) and the basis of every ladder comparison so far.
- **Equal games** asks about sample efficiency in the unit the runner counts: how many episodes a setting needs.
  It is experiment 6's primary basis (designs/EXP6_DESIGN.md 1.3).
- **Equal environment steps** asks about the simulator's work, which is what "samples" means in the literature
  (Shallue; Stooke; Andrychowicz, addendum sections 1 and 3). The runner does not record steps; the design
  converts at 4,700 steps a game.
- **Equal wall clock** asks the engineer's question on one machine on one day; F-075 and the batch64 page's
  12.8 hours shared against 6.1 free for two 3,150-iteration runs of the same setting (seeds 16 and 19) say how
  unreliable it is across runs.

For a curriculum learner the first three diverge in a way a fixed-task learner's do not: **the games change
length and size with the lesson.** The early lessons field two to eight tributes and the pilot's arms cost 0.15
hours instead of the 0.40 estimated from full-field games (F-077); a 4,700-step figure is a full-field number.
So equal games is not equal steps, and a lever that climbs faster spends the rest of its budget on longer,
fuller games: measured per game it looks less efficient than a learner stuck on survive, and measured per step
it looks more so. The same applies to wall clock, since the per-game cost grows with the field. Any comparison
of two arms that are on different lessons at the same iteration is therefore comparing different unit costs,
and a mid-run reading of a 128-game arm at iteration 1,575 (6E's equal-samples reading) compares a learner at one
point on the ladder with another at a different point, with games of different length behind each.

### 3.2 Recommended reporting convention for the papers

1. **Name the primary basis in the hypothesis**, as 6E does, and say which question it answers. A claim of
   "faster" without a basis is not a claim.
2. **Report four counters for every arm, always:** updates, training games, environment steps, and wall clock,
   with the launch-day `profile_training.py --quick` figure for the machine. Environment steps need a counter in
   `run_comparison.py` (the design's 0.13 item); until it exists, say "games, converted at N steps a game
   measured on the full field" and give the per-lesson game length from the replays so the reader can see the
   conversion's error.
3. **Time-to-criterion on each basis as censored survival** (Kaplan-Meier with the cap as censoring), so the
   bases can be compared on one plot; the restricted mean at the cap is the summary.
4. **For batch-size comparisons, three readings** (equal updates, equal samples at the matched iteration, equal
   wall clock at the matched iteration), with the tournament at equal updates only and said so, as the design
   already specifies for 6E.
5. **Per-lesson accounting.** Report games and steps spent per lesson from the ledgers, so a lever's effect on
   the climb is separated from its effect on the cost of the games after the climb.
6. **Never compare wall clock across experiments or machines** without the machine state, and never report a
   wall-clock ranking from runs that shared the machine (F-075).
7. **State the unit.** The run is the unit; games and copies are not (designs/EXP6_DESIGN.md 1.2); every
   interval is over runs, and pooled-game intervals are labelled as descriptive.

## 4. The three predictions most worth testing

1. **The target-KL stop fires on a share of updates that rises along the ladder, so one fixed target is a
   different lever on each lesson** (section 1.20). Decided by 6A's `extra_early_stopped` and `extra_kl` by
   lesson, already being collected. If true, 6A's result is lesson-specific and the published adaptive device
   (adapt the number of passes so the realised KL tracks the target, after Schulman 2017 section 4) is the
   follow-up; if false, the fixed target is the right instrument and the pilot's lesson differences were noise
   on ten updates.
2. **At equal samples the 128-game arm does not lead the 64-game arm, and the 16-game arm at equal samples does
   not trail it** (sections 1.2 and 3.1). The first half is 6E's H2; the second needs TD-039's missing 16-game
   cell at the 5b seeds. Together they decide whether the project's one confirmed lever is sample efficiency
   (gradient noise below the critical batch) or wall-clock amortisation, which changes what the papers may claim
   about it and whether 6E's budget is well spent.
3. **A KL-stopped or one-pass update holds the warm start's entropy flat** (section 1.1). Decided by RQ-011's
   150-iteration runs at three seeds, under 15 minutes a run. It is the cheapest experiment that decides the
   mechanism of a confirmed finding (F-011), and its answer says whether the project's PPO is damaging sharp
   policies, which bears on every warm-start comparison the papers make.

A fourth, analysis only and no compute: the winner's-curse check of section 1.5 on the six certified champions
and the seed-level reanalysis of section 1.19, which together decide what a criterion pass and the 64-game
result are worth before experiment 7 builds on them.

## Review

2026-12-07. Verdict: accepted with four corrections; no finding declined.

- Section 1.1: the entropy range is now F-011's range, 0.45 to between 1.2 and 2.0 by run length, not "1.8 or more".
- Section 1.5: the certifying count range starts at 9 of 60 (0.15), the frontier kill-2 seed-21 pass; the six counts are listed.
- Section 1.13 heading: F-063's grade is quoted as the registry writes it, preliminary for the batch64 exception; "supported for the general case" was the notes' reading, and the registry maintainer should split the grade before it is restated as supported.
- Section 3.1: the wall-clock contrast is seeds 16 and 19 at 3,150 iterations each (12.8 h shared, 6.1 h free); 3.0 h was seed 20, stopped at 1,808 iterations.
