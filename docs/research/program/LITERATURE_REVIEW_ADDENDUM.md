# Literature review addendum

A supplement to [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) (127 works, written for release 0.12.0). Written
2026-12-07 (night) for release 0.12.1 (`main` at `02d787b`; the release tag `v0.12.1` is at `78b57dd` per
[RESEARCH_STATUS.md](RESEARCH_STATUS.md)), while experiment 6A was running through `experiments/orchestrate.py`
(`results/exp6a_orchestrator.log`: `control_s22` started 23:31, `k_mild_s22` pending). It does not restate or
rewrite the review. It adds the primary sources for the questions that experiments 6 and 7 raise and that the
owner flagged, in seven topics, and it supplies the citations the theory notes
([THEORY_NOTES.md](THEORY_NOTES.md)) lean on. Works already in the review are named with "(in the review)" and
not re-entered; two of them were read beyond the abstract this time and the upgrade is recorded in section 10.
Evidence grade: none claimed for the project; each entry carries a verification tag (section 0) and bears on
project claims only through the FINDINGS.md ids it names.

## 0. How this addendum was made

**Read in the repository.** [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md), [RESEARCH_STATUS.md](RESEARCH_STATUS.md),
[AGENT_HANDOFF.md](AGENT_HANDOFF.md), [RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md),
[RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md), [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md),
[HYPOTHESES.yaml](HYPOTHESES.yaml) (whole), [FINDINGS.md](FINDINGS.md) (whole),
[EXPERIMENT_REGISTRY.yaml](EXPERIMENT_REGISTRY.yaml) (whole), [designs/EXP6_DESIGN.md](designs/EXP6_DESIGN.md)
(whole), [COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) (sections 1 and 2), [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md)
(sections 1, 3, 6.4, 7, 14, 15, 16 in full; the rest by heading and by author search),
[RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml) (RQ-052, RQ-054, RQ-057, RQ-059, RQ-060 and a keyword
search), [TECHNICAL_DEBT.yaml](TECHNICAL_DEBT.yaml) (a keyword search for the statistics items),
[../../results/batch64/README.md](../../results/batch64/README.md) (whole), `README.md` lines 400 to 430 (the
0.12.0 settings table and the criterion defaults), and the code behind the criterion:
`hunger_games/training/common.py` (`significant_wins`, `spent_alpha`, `games_for_power`, `Curriculum.needed`,
`Curriculum.confirm`), `hunger_games/training/ppo.py` (the `target_kl` check and `_batch_kl`),
`hunger_games/training/reinforce.py` (`scheduled_learning_rate`), `experiments/analyze_promotions.py` (the
expected-lucky sum). Not read: the five papers (the review's section 1.3 quotes what this addendum needs), the
results pages other than batch64, anything under `results/` except the last lines of the 6A log.

**Verification tags** are the review's (section 1.2): **inspected** means the abstract or the text itself was
fetched and read in this session (arXiv abstract pages, a publisher's or author's page, a CrossRef record that
carries the publisher's abstract, or a documentation page); **referenced** means only a bibliographic record was
confirmed (CrossRef or dblp without an abstract, or a search-engine summary) and the content was not read;
**unverified** means cited from memory with nothing fetched. Two PDFs (the PPO paper and Andrychowicz and others
2021) were fetched whole and their text extracted locally, so the sentences quoted from them are from the body,
not the abstract; every other "inspected" entry is the abstract only. Nothing below is invented: where an
abstract did not say what the entry needs, the entry says so.

**Fetch failures and limits.** IEEE withheld Dossa and others' abstract (CrossRef record confirmed; the
search-engine summary is quoted and marked as such). Heess and others' abstract does not mention the adaptive
KL penalty that the body is known for, so the entry does not claim it. Hernandez and others' page did not show
how opponents are sampled. The Spinning Up page as fetched did not show the 1.5-times factor on `target_kl`
that its code is often quoted for; the code was not read. The MIT Press page for TrueSkill was not tried (the
review reports MIT Press refuses); the abstract came from Microsoft Research's own page. Elo's 1978 book and
Kish's 1965 book were not fetched.

## 1. Adaptive and lesson-dependent target-KL thresholds

The project's `target_kl` (`hunger_games/training/ppo.py`) checks the k3 estimate over the whole batch after each
of the four passes and stops the remaining passes once it exceeds the target; the pilot measured the estimate
after four passes at a median of 0.0125, with the 25th and 75th percentiles 0.0108 and 0.0144 and a maximum of
0.053, and found it differs by lesson (survive 0.0107 to 0.0148, survive the rules 0.0151 to 0.0201, hunt 1
passive 0.0109 to 0.0138; [FINDINGS.md](FINDINGS.md) F-077). 6A's levels are those percentiles
([RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md), 2026-12-07). The question the owner flagged is whether a fixed
threshold is what the literature supports, and whether anything supports a lesson-dependent one.

**Schulman, J., Levine, S., Moritz, P., Jordan, M. I. and Abbeel, P. (2015). Trust region policy optimization.
ICML; arXiv:1502.05477.** Established: a policy update constrained so that the mean KL between the old and new
policies stays under a fixed bound gives monotonic improvement in theory and works for neural-network policies
in practice. Bearing: the ancestor of every KL device below. TRPO's bound is a hard constraint solved once per
update; the project's `target_kl` is a soft version (stop taking passes) of the same idea. The paper gives one
bound per experiment and no rule for choosing it across tasks. VERIFICATION: inspected (arXiv abstract).

**Schulman, J., Wolski, F., Dhariwal, P., Radford, A. and Klimov, O. (2017). Proximal policy optimization
algorithms. arXiv:1707.06347 (in the review; section 4 of the body read this time).** The adaptive device in
PPO adapts the penalty coefficient, not the target: "If d < d_targ / 1.5, beta <- beta / 2. If d > d_targ x 1.5,
beta <- beta x 2", and "the parameters 1.5 and 2 above are chosen heuristically, but the algorithm is not very
sensitive to them". The same section says "we found that the KL penalty performed worse than the clipped
surrogate objective". Bearing: the published adaptive mechanism keeps d_targ fixed and moves beta so the realised
KL tracks it; the project's early stop is a third device (fixed target, variable number of passes) that the paper
does not describe. The paper offers no evidence that one d_targ suits several tasks; it reports settings per
benchmark suite. VERIFICATION: inspected (body, section 4, from the extracted PDF text).

**Heess, N., TB, D., Sriram, S., Lemmon, J., Merel, J., Wayne, G., Tassa, Y., Erez, T., Wang, Z., Eslami, S. M.
A., Riedmiller, M. and Silver, D. (2017). Emergence of locomotion behaviours in rich environments.
arXiv:1707.02286.** Established (from the abstract): a scalable distributed variant of policy-gradient learning
trains locomotion across diverse terrains from a forward-progress reward, without reward shaping. Bearing: this
is the distributed-PPO paper usually cited for an adaptive KL penalty with a target; the abstract does not say
so, and the body was not read here, so the claim is left to the reader. The abstract's own point, that
environmental diversity rather than reward design produced robust behaviour, is the autocurriculum argument
the review already makes for experiment 7. VERIFICATION: inspected (arXiv abstract).

**Achiam, J. (2018). Proximal policy optimization, Spinning Up documentation. OpenAI;
spinningup.openai.com/en/latest/algorithms/ppo.html.** Established (a documentation page, not a paper): PPO-Clip
there has "early stopping based on approximate KL": "If the mean KL-divergence of the new policy from the old
grows beyond a threshold, we stop taking gradient steps", with `target_kl=0.01` as the default and the
description "Roughly what KL divergence we think is appropriate between new and old policies after an update.
(Usually small, 0.01 or 0.05.)". Bearing: this is the origin of the device the project built, and the only
guidance it gives on the level is a convention (0.01 or 0.05) with no cross-task evidence. The pilot's measured
scale (median 0.0125 after four passes, F-077) is the same order as that convention, which is a coincidence of
scale worth recording, not a validation. VERIFICATION: inspected (the documentation page).

**Huang, S., Dossa, R. F. J., Raffin, A., Kanervisto, A. and Wang, W. (2022). The 37 implementation details of
proximal policy optimization. ICLR Blog Track.** Established: a reproduction of `openai/baselines` PPO as 37
code-level details plus auxiliary ones. Early stopping on KL is listed as auxiliary, not as one of the 37: it
"can be considered as an additional mechanism to explicitly enforce the trust-region constraint", comes from
Spinning Up rather than baselines, and is off by default in their code (`--target-kl 0.01` toggles it). Learning-
rate annealing is detail 4 ("the learning rate linearly decays from 2.5e-4 to 0" for Atari, "from 3e-4 to 0" for
MuJoCo). The KL they log is the k1 estimate, `(-logratio).mean()`, with the lower-variance alternative noted.
Bearing: two of the three 6A and 6B levers are, in the reference implementation, one auxiliary option that is
off and one core detail that is on. The project's k3 choice is the lower-variance estimator this post mentions
and the review's Schulman 2020 note describes. VERIFICATION: inspected (the post).

**Dossa, R. F. J., Huang, S., Ontañón, S. and Matsubara, T. (2021). An empirical investigation of early stopping
optimizations in proximal policy optimization. IEEE Access 9, 117981 to 117992; doi 10.1109/access.2021.3106662.**
Established (from a search-engine summary; the abstract was withheld): PPO's performance is sensitive to the
number of update passes per batch, and KL-based early stopping (named KLE-Stop) and a rollback variant
(KLE-Rollback) are "a convenient alternative to tuning" that number. Bearing: the one empirical study of the
exact device 6A tests. If its finding holds here, 6A's alternative (b) in the design, that a strong target
reduces every update to one pass and learns slower per game, is the cost side of a trade the paper frames as a
tuning convenience. Its results across tasks are what would say whether 0.01 travels; they were not read.
VERIFICATION: referenced (CrossRef record confirmed; abstract withheld by the publisher; the content sentence is
a search-engine summary).

**Raffin, A. and others. Stable-Baselines3 PPO documentation; stable-baselines3.readthedocs.io.** and
**hill-a/stable-baselines issue 213, "PPO implementation does not take care of too large KL divergence".**
Established: in SB3 `target_kl` defaults to `None` with the rationale "Limit the KL divergence between updates,
because the clipping is not enough to prevent large update see issue #213"; the issue reports that the earlier
PPO2 computed the KL during optimisation but never used it to stop, where OpenAI's code did. `learning_rate` and
`clip_range` "can be a function of the current progress remaining (from 1 to 0)". Bearing: a second widely used
implementation ships the early stop off and the schedule as a user-supplied function, which is the project's
own choice (both off by default since 0.12.0, `README.md` lines 400 to 410). The rationale sentence is the
practitioners' statement of the Truly PPO result below. VERIFICATION: inspected (the documentation page and the
issue page).

**Wang, Y., He, H., Wen, C. and Tan, X. (2019). Truly proximal policy optimization. UAI 2019; arXiv:1903.07940.**
Established: "PPO could neither strictly restrict the likelihood ratio as it attempts to do nor enforce a
well-defined trust region constraint"; a rollback clipping function and a trust-region-based trigger confine
the change. Bearing: the theoretical reason the clip alone does not bound the per-update KL and therefore the
reason a KL check can fire at all (6A's alternative (a), that "the clip already bounds the drift and the target
rarely fires", is what this paper says does not hold in general). The pilot's maximum k3 of 0.053 against a
median of 0.0125 (F-077) is a small instance. VERIFICATION: inspected (arXiv abstract).

**Andrychowicz, M. and others (2021). What matters in on-policy reinforcement learning? ICLR; arXiv:2006.05990
(in the review; the body's recommendation paragraphs read this time).** The recommendations relevant here, from
the extracted text: "Use the PPO policy loss. Start with the clipping threshold set to 0.25 but also try lower
and higher values if possible" (3.1); "Go over experience multiple times ... For faster wall-clock time training
use many parallel environments and increase the batch size (both might hurt the sample complexity). Tune the
number of transitions in each iteration (C2) if possible" (3.5); "Linearly decaying the learning rate may
slightly improve performance but is of secondary importance" (3.7); "Discount factor gamma is one of the most
important hyperparameters and should be tuned per environment" (3.6). The text extracted contains no study of
KL-based early stopping (no occurrence of "early stop"); its one trust-region sentence is that the PPO clip
"enforces the trust region which makes KL penalties or constraints redundant" in the setting studied. Bearing:
the largest screening study available did not test the 6A device, found the 6B device of secondary importance,
and states the sample-against-wall-clock trade of 6E in one sentence. It does not support a fixed KL threshold
across tasks because it did not test one. VERIFICATION: inspected (body, from the extracted PDF text).

**Hilton, J., Cobbe, K. and Schulman, J. (2022). Batch size-invariance for policy optimization. NeurIPS 35;
arXiv:2110.00641.** Established: some policy-optimisation algorithms can be made invariant to batch size by
adjusting other hyperparameters, but "some policy optimization algorithms (such as PPO) do not have this
property, because of how they control the size of policy updates"; decoupling the proximal policy from the
behaviour policy restores it. Bearing: the per-update KL that 6A thresholds is a function of the batch size that
6E varies. A target calibrated at 64 games (F-077's percentiles) is not the same target at 128 games, so 6D's
factorial and 6E's base configuration should not inherit a KL level across batch sizes without re-reading the
monitor arm; the design's 6E inherits 6D's configuration (designs/EXP6_DESIGN.md section 2.5) and this is the
one place that inheritance has a known theoretical problem. VERIFICATION: inspected (arXiv abstract).

**What the inspected literature says about a fixed threshold across tasks.** Nothing inspected tests one. The
PPO paper fixes d_targ and adapts beta; Spinning Up gives a convention (0.01 or 0.05); the 37-details post and
SB3 ship the device off; Andrychowicz did not study it; Dossa and others is the one study and its abstract was
withheld. For a lesson-dependent threshold there is no direct source; the closest published device is the
coefficient adaptation (PPO section 4), which would be implemented here as "adapt the number of passes so the
realised k3 tracks the target", and the project's pilot already shows the realised k3 differs by lesson (F-077),
so 6A's fixed target is, by the design's own words, "a finding to record" (designs/EXP6_DESIGN.md 2.1,
Limitations). The theory notes state the prediction.

## 2. Learning-rate schedules against curricula and non-stationarity

The project's `lr_schedule` offers constant, linear, cosine and a lesson schedule that restarts at each promotion
and decays within a lesson (`hunger_games/training/reinforce.py`, `scheduled_learning_rate`); 6B tests linear and
cosine to a floor of 1e-4 over 3,150 iterations, 6C the lesson schedule at decays 0.005 and 0.001
(designs/EXP6_DESIGN.md 2.2 and 2.3). The review covers SGDR (Loshchilov and Hutter), Engstrom's annealing, and
the plasticity line (Nikishin; Igl; Lyle; Abbas). Added here: the cyclical-rate origin, the warm-start gap, the
Nature plasticity paper, and the plateau mechanism that bears on the ladder's walls.

**Smith, L. N. (2017). Cyclical learning rates for training neural networks. WACV; arXiv:1506.01186.**
Established: letting the learning rate vary cyclically between bounds, instead of decreasing monotonically,
improves classification accuracy without a tuned schedule. Bearing: the lesson schedule is a cycle whose period
is set by the curriculum rather than by a fixed step count; Smith's result is for supervised learning, where the
data do not change with the schedule, so it does not transfer on its own. It is the citation for 6C's restart
device alongside SGDR. VERIFICATION: inspected (arXiv abstract).

**Ash, J. T. and Adams, R. P. (2020). On warm-starting neural network training. NeurIPS 33; arXiv:1910.08475.**
Established: initialising from previously trained weights and continuing on new data reaches the same training
loss but worse generalisation than training from scratch (the "warm-start generalization gap"), and a simple
remedy closes it (the abstract does not name it; the body's remedy is known as shrink-and-perturb, not
confirmed here). Bearing: every promotion in the curriculum is a warm start on new data. If the gap exists in
this setting, a lever that shrinks and perturbs weights at promotion would beat one that only resets the step
size (6C). It is also an alternative account of the warm-PPO un-sharpening (F-011) that the theory notes state.
VERIFICATION: inspected (arXiv abstract).

**Dohare, S., Hernandez-Garcia, J. F., Rahman, P., Mahmood, A. R. and Sutton, R. S. (2023). Maintaining
plasticity in deep continual learning. arXiv:2306.13812 (later published in Nature, 2024, as "Loss of plasticity
in deep continual learning"; the Nature version was not fetched).** Established: in long sequences of tasks deep
networks "lose their ability to learn on new examples", shown on MNIST and ImageNet sequences (accuracy falling
from 89 to 77 percent); L2 regularisation with weight perturbation helps, and "continual backpropagation", which
reinitialises underused units, maintains plasticity. Bearing: the ladder is a task sequence of about nine
lessons; the control's beat-7 and beat-23 walls, where learners pass 52 to 56 windows and no batch
(designs/EXP6_DESIGN.md 2.1), could be plasticity loss or a hard lesson. The paper's diagnostics (dead and
underused units, weight norm) separate the two and the project does not log them; the review's item 6 of section
14 asks for activation sparsity for the same reason. VERIFICATION: inspected (arXiv abstract).

**Schaul, T., Borsa, D., Modayil, J. and Pascanu, R. (2019). Ray interference: a source of plateaus in deep
reinforcement learning. arXiv:1904.11455.** Established: when one network learns several components of an
objective and the data it collects depend on what it has learned, the components interfere so that learning
proceeds in sequential plateaus; the conditions are stated and connected to saddle points. Bearing: a
curriculum is one remedy the paper's framing implies (learn the components one at a time), and the ladder's
plateaus on beat 1 and beat 7 (F-028; the control ledgers) are what ray interference looks like when the next
component (closing on a fleeing opponent) is not sampled by the current policy. Bears on RQ-055 and on why a
step-size restart (6C) may not move a plateau that is a sampling problem. VERIFICATION: inspected (arXiv
abstract).

**Already in the review and relevant:** Loshchilov and Hutter 2017 (SGDR); Engstrom and others 2020 (annealing as
a code-level detail); Nikishin and others 2022 (the primacy bias and resets); Igl and others 2021 (transient
non-stationarity); Lyle and others 2023 and Abbas and others 2023 (plasticity); Kirkpatrick and others 2017 (EWC).
Andrychowicz's recommendation above adds that linear decay is "of secondary importance" in the setting studied.

**Gap.** No inspected work runs a controlled comparison of a step-size reset at task switches inside an RL
curriculum against a constant or monotone schedule with the task sequence held fixed. 6C is that comparison on
one curriculum and one patience, with the confound the design names (2.3, Limitations).

## 3. Batch size against sample efficiency in policy-gradient methods

The review has McCandlish (gradient noise scale), Shallue (steps-to-target curves) and Ilyas (gradient estimate
quality). Added: the optimiser dependence of the critical batch, the wall-clock ceiling, the RL evidence that
large batches are free in samples, and the batch-size invariance paper (section 1). The project's own numbers:
at equal wall clock the ladder is monotone in batch size on one seed (F-017); 64 games per update is the best
cold setting at four seeds (F-018); the fixed cost of an iteration is 0.66 s plus 0.058 s a game at six workers
(COMPUTE_BUDGET.md section 1), so 128 games cost 8.05 s an update against 4.41 s for 64; 6E reads the 128 arm at
equal updates (3,150), equal samples (1,575) and equal wall clock (1,725) (designs/EXP6_DESIGN.md 1.4).

**Zhang, G., Li, L., Nado, Z., Martens, J., Sachdeva, S., Dahl, G. E., Shallue, C. J. and Grosse, R. (2019).
Which algorithmic choices matter at which batch sizes? Insights from a noisy quadratic model. NeurIPS 32;
arXiv:1907.04164.** Established: the critical batch size, beyond which more data per step stops reducing steps
to a target, depends on the optimiser: "optimization algorithms that employ preconditioning, specifically Adam
and K-FAC, result in much larger critical batch sizes than stochastic gradient descent with momentum". Bearing:
the critical batch of the project's trainer depends on its optimiser (see `docs/training/reinforce.md` for which
it is; not re-read here); 6E's H2 (parity at equal samples, the critical batch passed between 16 and 64) is a
claim about that optimiser's curve, and the paper says the curve moves if the optimiser does. VERIFICATION:
inspected (arXiv abstract).

**Golmant, N., Vemuri, N., Yao, Z., Feinberg, V., Gholami, A., Rothauge, K., Mahoney, M. W. and Gonzalez, J.
(2018). On the computational inefficiency of large batch sizes for stochastic gradient descent. arXiv:1811.12941.**
Established: "increasing the batch size beyond a certain point yields no decrease in wall-clock time to
convergence", the point lies well below hardware limits and depends on model and data complexity rather than
dataset size. Bearing: the wall-clock basis of 6E. With 128 games costing 1.83 times the wall clock of 64 per
update, the 128 arm must reach the criterion in under 0.55 of the updates to win on wall clock; Golmant's result
says that past the critical batch it will not. F-017's monotone ladder at equal wall clock up to 64 says the
project was still below the ceiling at 64 on one seed. VERIFICATION: inspected (arXiv abstract).

**Stooke, A. and Abbeel, P. (2018). Accelerated methods for deep reinforcement learning. arXiv:1803.02811.**
Established: on Atari, "batch sizes considerably larger than are standard" can be used "without negatively
affecting sample complexity or final performance", on both synchronous and asynchronous schemes. Bearing: the
RL precedent for 6E's H2, that doubling the batch costs nothing in samples; it was shown with learning-rate
scaling, which 6E does not do (the design holds the learning rate at 1e-3 and the minibatch at 256), and Hilton
and others (section 1) say PPO in particular needs that scaling to be batch-size invariant. VERIFICATION:
inspected (arXiv abstract).

**Hilton, Cobbe and Schulman (2022)**, entered in section 1, is the paper that joins 6A and 6E.

**Equal samples against equal updates in the literature.** Shallue (in the review) is the curve; Golmant is the
wall-clock ceiling; Zhang is the optimiser dependence; Stooke is the RL "free in samples" claim; Andrychowicz
(section 1) states the trade in one sentence ("increase the batch size (both might hurt the sample
complexity)"). The project's comparisons so far were at equal iterations on one seed (experiment 1's sweep, 16
against 4 episodes), at equal wall clock on one seed (F-017), and at four seeds with no 16-game comparator at the
same seeds and rules (F-018, TD-039). None was at equal samples, which is the basis the literature treats as the
sample-efficiency question. The theory notes make the recommendation.

## 4. Self-play and league design; the statistics of cross-play matrices and ratings

The review covers fictitious self-play (Heinrich), PSRO (Lanctot), the AlphaStar league with exploiters
(Vinyals), population-based training (Jaderberg 2017, 2019), the spinning-top and open-ended learning papers
(Balduzzi 2019; Czarnecki), Nash averaging and alpha-rank (Balduzzi 2018; Omidshafiei), and empirical
game-theoretic analysis (Wellman). Added: the self-play formalism, the historical self-play precedent, and the
rating models a cross-play matrix needs.

**Hernandez, D., Denamganaï, K., Gao, Y., York, P., Devlin, S., Samothrakis, S. and Walker, J. A. (2019). A
generalized framework for self-play training. IEEE Conference on Games; doi 10.1109/CIG.2019.8848006.**
Established: a formal framework "with clearly defined assumptions, which encapsulates the meaning of
self-play", used to compare how self-play schemes combined with PPO approximate solution concepts; the trained
policies "exhibit cyclic patterns throughout training". Bearing: the taxonomy for experiment 7's three
compositions in the roadmap (frozen recent checkpoints, best-so-far copies, a historical league), and a warning
that a learner's strength against its own history cycles, so experiment 7's primary outcome must be measured
against a fixed held-out set, not against the pool it trained with. The page fetched did not show the
framework's sampling terms, so they are not quoted. VERIFICATION: inspected (publisher's abstract via the
Microsoft Research page).

**Tesauro, G. (1995). Temporal difference learning and TD-Gammon. Communications of the ACM 38(3), 58 to 68.**
Established: a backgammon program trained by temporal-difference learning from self-play reached strong human
level. Bearing: the historical precedent for self-play from scratch; the abstract frames board games as a
testing ground and says nothing about why self-play did not collapse in backgammon, so the reading that the dice
diversify the opponent distribution is this reviewer's, not the paper's. VERIFICATION: inspected (CrossRef
record carrying the abstract).

**Bradley, R. A. and Terry, M. E. (1952). Rank analysis of incomplete block designs: I. The method of paired
comparisons. Biometrika 39(3/4), 324 to 345.** Established: the paired-comparison model in which the
probability that i beats j is p_i / (p_i + p_j). Bearing: the model under Elo-style ratings and the one a
cross-play matrix of two-sided cells should be fitted with, each cell a binomial with its own probability and
the strengths estimated jointly; a Hunger Games game has one winner among 24, which is a ranking outcome, so the
two-player model needs its generalisation (Hunter below). VERIFICATION: referenced (CrossRef record confirmed,
no abstract).

**Elo, A. E. (1978). The Rating of Chessplayers, Past and Present. Arco.** The incremental rating update; a
running approximation to Bradley-Terry fitting. VERIFICATION: unverified.

**Glickman, M. E. (1999). Parameter estimation in large dynamic paired comparison experiments. Journal of the
Royal Statistical Society C 48(3), 377 to 394.** Established: a state-space model for paired comparisons where
abilities change over time, with an efficient approximate algorithm that improves on Elo (the Glicko system),
applied to chess and tennis. Bearing: the first rating model with a stated uncertainty per rating, which is
what the charter's "effect sizes with uncertainty intervals" requires of a cross-tournament ranking; the
time-varying part matters when checkpoints from along a run enter the pool. VERIFICATION: inspected (CrossRef
record carrying the abstract).

**Herbrich, R., Minka, T. and Graepel, T. (2007). TrueSkill: a Bayesian skill rating system. NeurIPS 19.**
Established: a Bayesian rating with per-player uncertainty that handles draws and infers skill "from team-based
competition results", including multi-player games. Bearing: the one rating model inspected that takes a
24-player outcome with teams (six copies of one policy among 18 voters is a team result), so it fits the
population tournament's data without first reducing it to pairwise wins. VERIFICATION: inspected (abstract on
the Microsoft Research page).

**Coulom, R. (2008). Whole-history rating: a Bayesian rating system for players of time-varying strength.
Computers and Games, LNCS 5131.** Established: estimating every player's whole rating history jointly by
maximum a posteriori gives better predictions than incremental systems at acceptable cost. Bearing: the right
estimator when a cross-tournament includes checkpoints of one learner at several iterations; also the method
behind many Go rating lists. VERIFICATION: inspected (the author's page).

**Hunter, D. R. (2004). MM algorithms for generalized Bradley-Terry models. Annals of Statistics 32(1), 384 to
406.** Established (from the abstract): minorisation-maximisation algorithms with convergence guarantees for
maximum-likelihood fitting of a wide class of generalisations of Bradley-Terry. The body is known to treat ties
and the Plackett-Luce ranking model; not confirmed from the abstract. Bearing: the fitting procedure for a
cross-play matrix with ranking outcomes (one winner among many), which is the Plackett-Luce extension the body
is known to cover; a tournament of n champions in shared games is exactly its data shape. VERIFICATION:
inspected (CrossRef record carrying the abstract; the body was not read).

**Already in the review and relevant:** Balduzzi and others 2018 (Nash averaging, for redundant opponents) and
Omidshafiei and others 2019 (alpha-rank, for n-player general-sum profiles) are the ranking methods; Wellman 2006
is the methodology. The statistics of the matrix itself (each cell's games share two champions and one seed
bank; rating uncertainty from the model's information, not from pooled games) are what Glickman, TrueSkill and
Hunter supply and the project's Wilson-interval habit does not.

## 5. The dependence between copies of one policy, and how a team of copies is scored

The project's six-copy population tournament scores "did any copy win" in a 24-tribute field (six copies and 18
voters; the pages document 29 and a 0.207 line, which designs/EXP7_DESIGN.md 2.1 corrects to 0.25, erratum pending) (F-065: a
population capture rate; six-copy kills include copies killing copies), and the design treats copies within a
game as non-units (designs/EXP6_DESIGN.md 1.2). The review has the parameter-sharing papers (Gupta; Terry;
Christianos). Added: how the cooperative MARL benchmarks score a team, the credit-assignment device for copies,
and the statistics of clustered binary outcomes.

**Tan, M. (1993). Multi-agent reinforcement learning: independent versus cooperative agents. ICML, 330 to 337.**
Established (bibliographic record only): the independent-learner baseline, in which each agent learns from its
own observations and the others are part of its environment, against agents that share sensations, episodes or
policies. Bearing: six copies of one policy in one game are the "share the policy" arm of Tan's comparison with
the twist that the copies compete; the paper's content was not read. VERIFICATION: referenced (dblp and ACM
records confirmed, abstract not read).

**Lowe, R., Wu, Y., Tamar, A., Harb, J., Abbeel, P. and Mordatch, I. (2017). Multi-agent actor-critic for mixed
cooperative-competitive environments. NeurIPS 30; arXiv:1706.02275.** Established: a centralised critic with
decentralised actors for mixed settings, and "a training regimen utilizing an ensemble of policies for each
agent that leads to more robust multi-agent policies". Bearing: the ensemble is the published remedy for
overfitting to co-players, which bears on section 6 as well; the paper's variance statement, that policy-gradient
variance "increases as the number of agents grows", is the theoretical reason six copies in one game give a
noisier gradient than one copy in six games at the same transition count (the copy-count brief's question,
RQ-015). VERIFICATION: inspected (arXiv abstract).

**Foerster, J., Farquhar, G., Afouras, T., Nardelli, N. and Whiteson, S. (2018). Counterfactual multi-agent
policy gradients. AAAI; arXiv:1705.08926.** Established: a counterfactual baseline that marginalises one agent's
action with the others held fixed, so each agent's advantage reflects its own contribution to a team reward.
Bearing: the credit-assignment device the six-copy design lacked; under it a copy that let another copy win
would not be paid, which is what the copy-count brief argued the six-copy fitness does. VERIFICATION: inspected
(arXiv abstract).

**Rashid, T., Samvelyan, M., Schroeder de Witt, C., Farquhar, G., Foerster, J. and Whiteson, S. (2018). QMIX:
monotonic value function factorisation for deep multi-agent reinforcement learning. ICML; arXiv:1803.11485.**
Established: centralised training of a joint action-value that factorises monotonically into per-agent values,
executed decentrally. Bearing: the cooperative-team setting this and the next entry define is one team reward,
all agents win or lose together; the project's copies are not that (they can kill each other), which is why no
cooperative team score applies without change. VERIFICATION: inspected (arXiv abstract).

**Samvelyan, M., Rashid, T., Schroeder de Witt, C., Farquhar, G., Nardelli, N., Rudner, T. G. J., Hung, C.-M.,
Torr, P. H. S., Foerster, J. and Whiteson, S. (2019). The StarCraft multi-agent challenge. AAMAS extended
abstract; arXiv:1902.04043.** Established: a benchmark of micromanagement scenarios in which decentralised
agents with private observations are scored by the team's win rate over test episodes. Bearing: the standard
team score is a per-episode binary outcome for the whole team, averaged over episodes, with seeds as the unit
of replication; the project's population win rate is the same shape, but a "team" here can win when one copy
kills the other five, so the score should be reported alongside opponent-only kills and the number of copies
alive at the end, as F-065 already asks. VERIFICATION: inspected (arXiv abstract).

**Papoudakis, G., Christianos, F., Schäfer, L. and Albrecht, S. V. (2021). Benchmarking multi-agent deep
reinforcement learning algorithms in cooperative tasks. NeurIPS Datasets and Benchmarks; arXiv:2006.07869.**
Established: a systematic comparison of independent learning, centralised policy gradient and value
decomposition across cooperative tasks (EPyMARL), with parameter sharing as a configurable implementation
detail. Bearing: the reporting template (returns over seeds with intervals, sharing on and off) for the
copy-count experiment; it is cooperative only. VERIFICATION: inspected (arXiv abstract).

**Williams, D. A. (1975). The analysis of binary responses from toxicological experiments involving reproduction
and teratogenicity. Biometrics 31(4), 949 to 952.** Established: extra-binomial variation among litters modelled
by a beta-binomial, with the litter as the cluster. Bearing: the model RQ-054 proposes for games clustered by
champion: 75 games from one run are a litter; the between-run variance ratio of 1.18 that the design measured
(designs/EXP6_DESIGN.md 1.5) is the overdispersion this model estimates. VERIFICATION: referenced (CrossRef
record confirmed, no abstract).

**Liang, K.-Y. and Zeger, S. L. (1986). Longitudinal data analysis using generalized linear models. Biometrika
73(1), 13 to 22.** Established: generalised estimating equations with a working correlation and robust standard
errors for clustered or repeated binary outcomes. Bearing: the alternative to the beta-binomial that needs no
distributional assumption on the cluster; the pooled Fisher tests of F-047 and F-018 would be replaced by a
GEE logistic model with the run as the cluster. VERIFICATION: referenced (CrossRef record confirmed, no
abstract).

**Cameron, A. C. and Miller, D. L. (2015). A practitioner's guide to cluster-robust inference. Journal of Human
Resources 50(2), 317 to 372.** Established: when and how to cluster standard errors, and the small-number-of-
clusters problem (with few clusters the robust variance is itself unreliable). Bearing: four or five runs per
arm is the few-clusters case the guide warns about; it is the reason the design's run-level t-test and bootstrap
over runs, not a cluster-robust pooled test, is the confirmatory analysis. VERIFICATION: referenced (CrossRef
record confirmed, no abstract).

**Kish, L. (1965). Survey Sampling. Wiley.** The design effect, 1 + (m - 1) rho for clusters of size m with
intracluster correlation rho, which converts pooled games into an effective sample size.
VERIFICATION: unverified.

**What this means for the pooled tests.** With the design's measured variance ratio of 1.18 over four runs of 75
games, the effective number of independent games in 300 pooled is about 254, and the z-statistic of any pooled
proportion test shrinks by about sqrt(1.18) = 1.09. F-018's p of 0.0011 against the imitation control, which
"sits at, not under" the 0.00104 line, would move the wrong side of it under that correction; the theory notes
say so as a prediction for the RQ-054 reanalysis, not as a result, since the ratio itself has a wide interval
from four runs (chi-square interval on the sd 1.8 to 11.6, designs/EXP6_DESIGN.md 1.5).

## 6. Evaluation against a fixed hand-written opponent, and its failure modes

The voting brain is a fixed opponent with eight genes; the imitation control that copies it won 14 of 300 under
the 0.10 rules and sits at chance (F-047, F-068; RQ-058 asks for a stronger control); a field of cowards let cold
PPO learn to hunt and a field of brawlers never did (F-064). The review has Gleave (adversarial policies),
Lanctot (joint policy correlation, in the PSRO paper) and Leibo 2021 (held-out co-players). Added: the
cooperative zero-shot results that show self-trained agents overfit their partners, the Go result that a fixed
superhuman policy is exploitable, and the Hanabi evaluation split.

**Carroll, M., Shah, R., Ho, M. K., Griffiths, T. L., Seshia, S. A., Abbeel, P. and Dragan, A. (2019). On the
utility of learning about humans for human-AI coordination. NeurIPS 32; arXiv:1910.05789.** Established:
agents "trained via self-play and population-based training ... perform very well when paired with themselves,
but when paired with our human model, they are significantly worse than agents designed to play with the human
model". Bearing: the mirror of the project's situation. A learner trained only against the voting brain is the
agent "designed to play with" one fixed model; its strength against that model says nothing about other fields,
which is what F-064 measured in the other direction. VERIFICATION: inspected (arXiv abstract).

**Hu, H., Lerer, A., Peysakhovich, A. and Foerster, J. (2020). "Other-play" for zero-shot coordination. ICML;
arXiv:2003.02979.** Established: self-play agents develop "highly specialized conventions that do not carry over
to novel partners"; cross-play, scoring an agent with independently trained partners, exposes it; exploiting
known symmetries of the game finds more robust strategies. Bearing: cross-play is the evaluation experiment 7
needs, with the archetype fields and independently trained champions as the "novel partners". VERIFICATION:
inspected (arXiv abstract).

**Bard, N. and others (2020). The Hanabi challenge: a new frontier for AI research. Artificial Intelligence 280,
103216 (arXiv:1902.00506, 2019).** Established (from the abstract): a cooperative imperfect-information
benchmark, built around theory of mind, offered as an experimental framework for evaluating algorithmic
advances. The body is known to define two evaluation regimes, self-play and ad-hoc team play with partners never
trained with, and to find that strong self-play scores do not imply strong ad-hoc scores; the abstract names only
the evaluation framework, and the body was not read. Bearing: the template of reporting two regimes side by side
(trained-with field, held-out field) that the charter's domain G asks for. VERIFICATION: inspected (arXiv
abstract; the regime claim is body-only and unread).

**Wang, T. T., Gleave, A., Tseng, T., Pelrine, K., Belrose, N., Miller, J., Dennis, M. D., Duan, Y.,
Pogrebniak, V., Levine, S. and Russell, S. (2023). Adversarial policies beat superhuman Go AIs. ICML;
arXiv:2211.00241.** Established: adversarial policies trained against a fixed KataGo win over 97 percent of games
at superhuman settings by inducing blunders, not by playing well; the attack transfers to other Go programs and
survives KataGo's targeted defence. Bearing: the strongest demonstration that "beats a fixed opponent" and
"plays well" are different measurements. A learner that beat the voting brain by a wide margin would need the
same check Gleave's and this paper's authors apply: is it strong against anything else. VERIFICATION: inspected
(arXiv abstract).

**Lowe and others (2017)**, entered in section 5, give the ensemble-of-policies remedy; **Hernandez and others
(2019)**, section 4, give the cycling warning.

**Failure modes, as the inspected works name them.** (1) Overfitting to the opponent: strength measured against
the training opponent does not transfer (Carroll; Hu; Bard). (2) Exploitability: a fixed policy can be beaten
by an off-distribution opponent that is not generally strong (Gleave, in the review; Wang 2023). (3) Cycling: a
learner's strength against a changing pool cycles, so a fixed held-out panel is needed to see progress
(Hernandez). (4) A weak baseline: the imitation control at chance (F-068) means "beats the control" certifies
little, which is RQ-058's point and not a literature finding. The project has evidence for (1) in F-064 and no
test yet of (2).

## 7. Measuring behavioural diversity in populations, and the retrospective clustering

The project names behavioural "kinds" after the fact from 30-game behaviour vectors: three kinds in paper 4,
"one kind" among the frontier's cold PPO champions (F-052, 8 of 44 cells selected post hoc), "a new kind" among
the 64-game champions (F-070, two of four). The review has novelty search (Lehman and Stanley), MAP-Elites
(Mouret and Clune), the QD framing (Pugh), DIAYN (Eysenbach), and item 12 of its section 14 asks for a declared
behaviour characterisation. Added: the empirical origin of behavioural diversity, the behaviour-performance
map, the scalable archive, the unifying framework, a population-level diversity measure, and the cluster-
validity statistics a retrospective clustering must report.

**Mouret, J.-B. and Doncieux, S. (2012). Encouraging behavioral diversity in evolutionary robotics: an empirical
study. Evolutionary Computation 20(1), 91 to 133.** Established: rewarding diversity in behaviour space rather
than genotype space avoids premature convergence across several behaviour distances and tasks. Bearing: the
empirical base for using the project's behaviour vector (kills, ticks, distance kept) as the space in which
diversity is measured, and the paper that compares distance measures, which the project has not chosen
deliberately. VERIFICATION: inspected (CrossRef record carrying the abstract).

**Cully, A., Clune, J., Tarapore, D. and Mouret, J.-B. (2015). Robots that can adapt like animals. Nature 521,
503 to 507; arXiv:1407.3501.** Established: a "detailed map of the space of high-performing behaviors" (a
MAP-Elites archive) built before deployment lets a damaged robot find a compensating behaviour in minutes.
Bearing: the behaviour-performance map is the object a cross-tournament should produce: cells of a declared
descriptor space, each holding its best champion, instead of names given to clusters afterwards.
VERIFICATION: inspected (arXiv abstract).

**Vassiliades, V., Chatzilygeroudis, K. and Mouret, J.-B. (2018). Using centroidal Voronoi tessellations to scale
up the multi-dimensional archive of phenotypic elites algorithm. IEEE Transactions on Evolutionary Computation
22(4); arXiv:1610.05729.** Established: a centroidal Voronoi tessellation gives MAP-Elites a fixed number of
cells in a descriptor space of any dimension. Bearing: the project's behaviour vector has more than three
entries (P3 section 2.4, per the review), so a grid would be sparse; CVT cells are the practical archive.
VERIFICATION: inspected (arXiv abstract).

**Cully, A. and Demiris, Y. (2018). Quality and diversity optimization: a unifying modular framework. IEEE
Transactions on Evolutionary Computation 22(2); arXiv:1708.09251.** Established: QD algorithms decompose into a
container (grid or archive), a selection operator and a collection-management rule, compared across tasks
against MAP-Elites and novelty search with local competition. Bearing: the vocabulary for declaring, before
experiment 7, which container and descriptors the clustering uses. VERIFICATION: inspected (arXiv abstract).

**Fontaine, M. C., Togelius, J., Nikolaidis, S. and Hoover, A. K. (2020). Covariance matrix adaptation for the
rapid illumination of behavior space. GECCO; arXiv:1912.02400.** Established: CMA-ES's self-adaptation combined
with a MAP-Elites archive (CMA-ME) more than doubles MAP-Elites on standard QD metrics (coverage and QD score).
Bearing: those two metrics, coverage (cells filled) and QD score (sum of the archive's fitnesses), are the
diversity and quality numbers the charter's domain J asks to define before claims of emergence; CMA-ME itself is
a search method the project does not need yet. VERIFICATION: inspected (arXiv abstract).

**Parker-Holder, J., Pacchiano, A., Choromanski, K. and Roberts, S. (2020). Effective diversity in population
based reinforcement learning. NeurIPS 33; arXiv:2002.00632.** Established: population diversity measured as
"the volume of the entire population in a behavioral manifold, defined by task-agnostic behavioral embeddings"
(the determinant of a kernel matrix over behavioural embeddings), adapted online. Bearing: a single
population-level diversity number for a pool of champions, which pairwise distances do not give; applicable to
the experiment-7 pool with the behaviour vector as the embedding. VERIFICATION: inspected (arXiv abstract).

**Rousseeuw, P. J. (1987). Silhouettes: a graphical aid to the interpretation and validation of cluster
analysis. Journal of Computational and Applied Mathematics 20, 53 to 65.** The silhouette width, a per-point
and per-cluster measure of how well a clustering separates. VERIFICATION: referenced (CrossRef record confirmed,
no abstract).

**Tibshirani, R., Walther, G. and Hastie, T. (2001). Estimating the number of clusters in a data set via the gap
statistic. Journal of the Royal Statistical Society B 63(2), 411 to 423.** Established: compare the within-
cluster dispersion against its expectation under a reference distribution with no clusters to choose the number
of clusters, including the answer "one". Bearing: with 8 to 15 champions and 30 games each, the gap statistic is
the test of whether "kinds" exist at all before they are named; the project has not applied it. VERIFICATION:
inspected (CrossRef record carrying the abstract).

**Hennig, C. (2007). Cluster-wise assessment of cluster stability. Computational Statistics and Data Analysis
52(1), 258 to 271.** Established: bootstrap and perturbation stability of each cluster (the Jaccard overlap of a
cluster with its best match under resampling) as a validity measure. Bearing: the statistic that would say
whether the "new kind" of F-070 (two of four champions) survives resampling the 30 replays; it is the right tool
for the small n the project has. VERIFICATION: referenced (CrossRef record confirmed, no abstract).

**Bearing on the retrospective clustering.** The QD works say: declare the descriptors and the container first,
then fill it, then read it. The cluster-validity works say: report the number of clusters by a test that allows
"one" (gap statistic), the separation (silhouette) and the stability (Hennig's bootstrap) with the sample size.
The project's kinds were named from post hoc selections (F-052: 8 of 44 cells; F-070: 2 of 4) without any of the
three, so they are hypotheses for experiment 7's descriptor space, not findings, which is how FINDINGS.md already
grades them (preliminary).

## 8. Sequential testing and anytime-valid inference (the citations the theory notes use)

The review has Armitage (repeated significance tests), Lan and DeMets (alpha spending), Howard and others
(confidence sequences) and Wald (unverified). The ladder's rule since 0.11.0 judges the k-th confirmation batch
on a lesson at alpha / (k (k + 1)), a sequence that sums to alpha (`hunger_games/training/common.py`,
`spent_alpha`). Added: the group-sequential boundaries that spending generalises, the law-of-the-iterated-
logarithm mixture that anytime-valid tests descend from, and the three modern statements of anytime validity.

**Pocock, S. J. (1977). Group sequential methods in the design and analysis of clinical trials. Biometrika
64(2), 191 to 199.** A constant nominal level at each of a fixed number of looks, chosen so the overall level is
alpha. VERIFICATION: referenced (CrossRef record confirmed, no abstract). **O'Brien, P. C. and Fleming, T. R.
(1979). A multiple testing procedure for clinical trials. Biometrics 35(3), 549 to 556.** Boundaries that are
strict early and lenient late, the opposite shape to the project's alpha / (k (k + 1)), which is lenient early and
strict late. VERIFICATION: referenced (CrossRef record confirmed, no abstract). Bearing of both: the ladder's
rule is a spending sequence for an unbounded number of looks; its shape (half the alpha on the first batch) is a
design choice the project made without citing the alternatives, and the theory notes tabulate its power.

**Robbins, H. (1970). Statistical methods related to the law of the iterated logarithm. Annals of Mathematical
Statistics 41(5), 1397 to 1409.** The mixture likelihood-ratio martingale and the confidence sequences that are
valid at every sample size; the ancestor of Howard and others (in the review) and of the e-process below.
VERIFICATION: referenced (CrossRef record confirmed, no abstract).

**Johari, R., Pekelis, L. and Walsh, D. J. (2015, revised 2019). Always valid inference: bringing sequential
analysis to A/B testing. arXiv:1512.04922 (later Operations Research, 2022, as "Always valid inference:
continuous monitoring of A/B tests").** Established: "always valid" p-values and confidence intervals that stay
valid under continuous monitoring and data-dependent stopping, as a practical interface to sequential
hypothesis testing. Bearing: the ladder is an A/B test monitored continuously (a window every iteration, a
batch after each passed window); this paper is the applied statement of why the 0.10 rule's fixed per-batch
level inflated the error and why a per-look spending rule or an always-valid statistic is needed.
VERIFICATION: inspected (arXiv abstract).

**Ramdas, A., Grünwald, P., Vovk, V. and Shafer, G. (2023). Game-theoretic statistics and safe anytime-valid
inference. Statistical Science 38(4); arXiv:2210.01948.** Established: e-processes for testing and confidence
sequences for estimation "remain valid at all stopping times"; test martingales from game theory are the
unifying construction. Bearing: the general statement of the anytime-valid alternative the roadmap plans for
v0.13.x; an e-process over all confirmation games on a lesson, rather than a fresh test per batch, is the
construction the theory notes simulate. VERIFICATION: inspected (arXiv abstract).

**Grünwald, P., de Heide, R. and Koolen, W. (2024). Safe testing. Journal of the Royal Statistical Society B
(discussion paper); arXiv:1906.07801.** Established: e-values allow "optional continuation", combining studies
when "the decision to perform a new study may depend on previous outcomes", with growth-rate optimality as the
power analogue; e-value tests are Bayes factors with particular priors. Bearing: a failed confirmation batch
followed by more training and another batch is optional continuation; the e-value framework is the one that
treats it correctly without discarding the failed batch's games, which the current rule does. VERIFICATION:
inspected (arXiv abstract).

## 9. The budget basis: what the reporting literature says

The review has Henderson, Colas (two papers) and Agarwal. Added: the two methodological papers that address
budgets and experimental units directly.

**Jordan, S. M., Chandak, Y., Cohen, D., Zhang, M. and Thomas, P. S. (2020). Evaluating the performance of
reinforcement learning algorithms. ICML; arXiv:2006.16958.** Established: inconsistent reported results trace to
flawed evaluation; a methodology for per-environment and aggregate performance with reliable uncertainty
(including, in the body, the cost of hyperparameter tuning as part of the algorithm's evaluation; the abstract
does not detail this and the body was not read). Bearing: the project tunes settings on seed 0 and seed 16 and
confirms on others; the paper's position is that the tuning is part of what is evaluated. VERIFICATION:
inspected (arXiv abstract).

**Patterson, A., Neumann, S., White, M. and White, A. (2024). Empirical design in reinforcement learning. JMLR;
arXiv:2304.01315.** Established: a guide to experiment design in RL covering performance measures, hypothesis
testing, comparisons across agents, hyperparameter handling and experimenter bias, with the warning that scale
("30 days of experience" per task) and statistical validity pull against each other. Bearing: the closest
published statement of the charter's Standards; it is the reference for stating the budget basis and the
experimental unit in each paper. VERIFICATION: inspected (arXiv abstract).

**Andrychowicz and others (2021)**, section 1, is the one inspected source that states the samples-against-
wall-clock trade in a recommendation. **Shallue** and **Golmant** (section 3) are the sources for why equal
updates, equal samples and equal wall clock give different answers for a batch-size comparison. The theory notes
give the recommended convention.

## 10. Tally of verification tags in this addendum

Counted over the `VERIFICATION:` clauses above by a script (the same method as the review's section 16); a
joint clause covering two works (Pocock and O'Brien-Fleming are separate clauses; the SB3 documentation and the
GitHub issue share one clause and count as one work) counts once per work. The two re-inspected review entries
(the PPO paper's section 4 and Andrychowicz's recommendation paragraphs) are upgrades of existing entries and
are not counted as new works.

| Tag | New works |
| --- | --- |
| inspected | 41 |
| referenced | 11 |
| unverified | 2 |
| total | 54 |

The eleven referenced works are Dossa and others 2021, Bradley and Terry 1952, Tan 1993, Williams 1975, Liang
and Zeger 1986, Cameron and Miller 2015, Rousseeuw 1987, Hennig 2007, Pocock 1977, O'Brien and Fleming 1979 and
Robbins 1970; for all eleven a CrossRef, dblp or ACM record was confirmed and only the abstract was withheld or
not fetched. The two unverified works are Elo 1978 and Kish 1965. Combined with the review, the program's
bibliography stands at 181 works: 144 inspected, 28 referenced, 9 unverified.

## Review

Date 2026-12-07. Verdict: accepted with two medium corrections, both applied; no findings declined.

- Section 4, Hunter (2004): the entry claimed multiple comparisons, ties and the Plackett-Luce extension on an
  "inspected" tag, but the CrossRef abstract says only "a wide class of generalizations of the Bradley-Terry
  model" with guaranteed convergence. Reworded so the abstract-backed part is marked as such and the ties and
  Plackett-Luce content is stated as body-only and unread, per the rule in section 0.
- Section 6, Bard and others: the arXiv abstract does not name the self-play and ad-hoc team play regimes or
  the self-play-versus-ad-hoc finding; those are in the body. Reworded so the regime claim is marked body-only
  and unread. The journal year was corrected from 2019 to 2020 (Artificial Intelligence 280, 103216; CrossRef
  record for doi 10.1016/j.artint.2019.103216); the arXiv year stays 2019.

The section 10 tally is unchanged: both entries keep the "inspected" tag, because the abstract was read; only
the claim resting on the unread body was narrowed.
