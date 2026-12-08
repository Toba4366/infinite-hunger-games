# Literature review

A survey of the published work that bears on the Infinite Hunger Games research program, organised by the
charter's domains ([RESEARCH_CHARTER.md](RESEARCH_CHARTER.md), "Research domains"). Written 2026-12-07 for
release 0.12.0 (commit `15deb68`). For every work it gives the citation, what the work established, how it bears on
this project (which finding it explains or contradicts, which experiment it would improve, which baseline it
supplies) and a verification tag. It ends with the baselines the project should compare against, the
methodological changes the literature suggests for experiments 6 and 7, and the gaps the project is placed to fill.

## 1. How this review was made

### 1.1 What was read in the repository

Every claim about the project below cites a file. The project sources read in full were: the five papers
([../../results/full_methods/paper.md](../../results/full_methods/paper.md) (P1),
[../../results/lessons_methods/paper.md](../../results/lessons_methods/paper.md) (P2),
[../../results/rewards_farsighted/paper.md](../../results/rewards_farsighted/paper.md) (P3),
[../../results/growth_fixed/paper.md](../../results/growth_fixed/paper.md) (P4),
[../../results/frontier/paper.md](../../results/frontier/paper.md) (P5, whose section 6 is experiment 5b)); the
results index [../../results/README.md](../../results/README.md); the five program pages in this folder; the three
briefs in the repository root, which are untracked and git-ignored: the reward-engineering brief
(`Reward Engineering for the Infinite Hunger Games_Survival Spectacle and Realistic Tribute Strategy.md`, called
[B] in the papers), the copy-count brief (`infinite hunger games & more - How good is one tribute controlled by
this policy when dropped into a Hunger Games.md`, [C]) and the progressive-neuroevolution brief
(`hunger_games_progressive_neuroevolution_research.docx`, [N], read from its `word/document.xml`); the
publication-strategy brief (`infinite hunger games - the best way to train a neural network.pdf`, 36 pages, read
from a text extraction); and the 0.12.0 release report
(`scratchpad/release_0_12_0_report.html`, sections 01, 03 and 13).

Read in part: `README.md` (the first 80 lines), `CHANGELOG.md` (the release headings 0.1.0 to 0.12.0 only, not
the bodies), [../README.md](../README.md) (the research guide, truncated by the tool at about 20,000 characters),
the first page of each of the four other PDFs in the root (`infinite hunger games.pdf`, `infinite hunger games &
more.pdf`, `infinite hunger games & more - 7 devs simulate survival.pdf`, and a fifth, `p5_speed`, which is the
speed brief behind 0.12.0). Not read: the bodies of the eighteen `experiments/run_*.sh` launchers (listed only),
the 32 individual run pages under `docs/results/<run>/README.md` and their CSVs (the papers quote them; the
results index summarises each), and the run folders under `results/` (listed, not opened). Where a claim below
rests on one of the partly read sources, it says so.

**Referenced documents that do not exist.** The charter, roadmap and status pages link to `FINDINGS.md`,
`RESEARCH_QUESTIONS.yaml`, `RESEARCH_HISTORY.md` and `COMPUTE_BUDGET.md` in this folder. At the time of reading,
the folder held only `AGENT_HANDOFF.md`, `RESEARCH_CHARTER.md`, `RESEARCH_DECISIONS.md`, `RESEARCH_ROADMAP.md`
and `RESEARCH_STATUS.md`. Those four files are being written by the audit lanes
([RESEARCH_STATUS.md](RESEARCH_STATUS.md), "Running"); nothing in this review relies on their content. The three
briefs that the papers mark "not in the repository" are in the repository root as untracked files.

### 1.2 How the sources were verified

Web search and fetch were available. Tags:

- **inspected**: the abstract or full text of the work itself was fetched and read during this review (arXiv
  abstract pages, publisher pages, the CrossRef or Europe PMC record carrying the publisher's abstract, or the
  author's own page). The whole paper was not read for any entry; "inspected" means the abstract.
- **referenced**: the work is known only through a secondary source during this review: a bibliographic record
  without an abstract (Semantic Scholar or CrossRef returned title, authors, venue and year but the publisher
  withheld the abstract), a search-engine summary, or another paper's description of it. The bibliographic
  details of these entries were confirmed; their content was not read.
- **unverified**: cited from memory; no source was fetched. These are classical works whose details the reader
  should check before relying on them.

Publishers that refused the fetch: MIT Press (403), Science (403), Nature (login redirect); Semantic Scholar
rate-limited the last searches. Where an open mirror existed it was used and the entry says which.

### 1.3 The project findings the literature has to speak to

The findings below are the ones each domain is read against. Each is quoted from the paper that made it.

1. Warm-started PPO erases the imitation copy: entropy 0.45 to 1.82 over training (P1 section 4.1), 0.48 to 1.85
   (P2 section 3.10), 0.48 to 1.99 (P4 section 3.2). REINFORCE's single pass kept it (P1 section 4.1).
2. A skill-ordered lesson curriculum let cold policy-gradient learners bootstrap where an opponent ladder did not
   (P2 sections 3.2 and 4.1); it did nothing for the genetic algorithm or NEAT (P2 section 4.1, hypothesis 3).
3. The survivor is the default product of every reward and horizon tried; one schedule, an endgame kill bonus with
   survival decaying in the alive fraction, produced a cold learner that fought and won more on one seed (P4
   abstract and section 3.8), and that result did not replicate at four seeds (P5 section 3.2).
4. Cold PPO's win rate has a hump in the discount (0.98 to 0.9975 then down at 0.999) that depends on a short GAE
   lambda; lambda 0.99 never met the criterion (P4 section 3.7). At four seeds the peak sits at 0.995 (P5 section
   3.2).
5. Net2Wider growth preserved the function (KL under 1e-6 across 24 widenings) and did not beat starting at the
   full size (P4 section 3.4).
6. NEAT's speciation collapsed to one species in every run; a warm-started GA lost the imitation champion's
   survival skill within a thousand generations (P4 section 3.6).
7. Under promotion rules that must beat luck and be confirmed, four of 118 learners met the criterion and were
   worth 6 to 12 of 75 in the tournament; promotions were earned (8 lucky batches expected in 362) (P5 sections
   3.3 and 3.4).
8. At equal wall clock the larger PPO batch wins monotonically; 64 games per update is the project's best cold
   setting at four seeds, 37 of 300 (P5 sections 3.5 and 6).
9. Six copies of no champion beat the voting brain in the population tournament (P5 section 3.10); the copy-count
   brief argues the six-copy design is shared-policy population training, not an individual's win rate ([C]).
10. A field of cowards let cold PPO learn to hunt; a field of brawlers never did (P5 section 3.8). The legality
    mask's one-seed gap did not survive four seeds (P5 section 6).
11. Health-potential shaping scored 0 of 600 and failed the survival lessons at every seed (P5 section 3.2); the
    non-potential approach term taught survival and no hunting (P3 section 4.1).
12. The retention panel shows learners staying at the level of the early bars rather than losing a skill (P5
    section 3.12); the clearest forgetting in the project is the warm GA's (P4 section 4.2).

## 2. Domain A. Comparative learning algorithms, imitation and warm starts

**Williams, R. J. (1992). Simple statistical gradient-following algorithms for connectionist reinforcement
learning. Machine Learning 8, 229 to 256.**
Established: the REINFORCE family of likelihood-ratio policy-gradient estimators, with a baseline to reduce
variance. Bearing: `training/reinforce.py`'s single-pass update is this algorithm with a learned value baseline
(P1 table in section 2.3). The project's finding that REINFORCE's one gentle pass keeps a warm start while PPO's
several passes erase it (P1 section 4.1) is a property of step size, not of the estimator; the comparison the
literature would expect is REINFORCE against PPO at matched policy change per update, which the target-KL lever of
0.12.0 now makes possible (release report, section 03 C). VERIFICATION: referenced (CrossRef record confirmed,
no abstract supplied).

**Pomerleau, D. A. (1989). ALVINN: an autonomous land vehicle in a neural network. NIPS 1.** Established:
behaviour cloning from a teacher's (perception, action) pairs trains a network that drives. Bearing: the
project's imitation trainer is behaviour cloning from the voting brain (P1 section 2.3); P1 cites this paper as
its precedent. VERIFICATION: inspected (NeurIPS proceedings abstract).

**Ross, S., Gordon, G. J. and Bagnell, J. A. (2011). A reduction of imitation learning and structured prediction to
no-regret online learning. AISTATS; arXiv:1011.0686.** Established: plain behaviour cloning compounds errors,
because the student visits states the teacher never labelled; DAgger relabels the student's own states with the
teacher and trains on the union. Bearing: the imitation control is at the chance rate in the solo tournament
(14 of 300, P5 section 3.2) although its validation accuracy on the teacher's choices is 0.84 (P1 section 3.8).
That gap between accuracy and competence is the compounding-error gap. A DAgger pass is a cheap, untested way to
raise the control, and P5 section 4.3 asks for a stronger control. VERIFICATION: inspected (arXiv abstract).

**Rajeswaran, A., Kumar, V., Gupta, A., Vezzani, G., Schulman, J., Todorov, E. and Levine, S. (2018). Learning
complex dexterous manipulation with deep reinforcement learning and demonstrations. RSS; arXiv:1709.10087.**
Established: pretraining a policy on demonstrations and then adding a demonstration term to the policy-gradient
objective during RL keeps the demonstrated behaviour while improving on it. Bearing: this is the standard remedy
for finding 1. The project's warm start is pretrain-then-fine-tune with no anchor to the teacher; the literature's
version keeps the teacher in the loss. An arm with a behaviour-cloning or KL-to-teacher term is the baseline the
warm-PPO result lacks. VERIFICATION: inspected (arXiv abstract).

**Schmitt, S. and others (2018). Kickstarting deep reinforcement learning. arXiv:1803.03835.** Established: a
student trained with RL plus a distillation loss toward a teacher, with the loss weight annealed by
population-based training, learns about ten times faster on DMLab-30 and ends 42 percent above the un-kickstarted
agent. Bearing: the same remedy as Rajeswaran from the distillation side; the anneal schedule is what lets the
student eventually exceed the teacher, which the project's 0.12.0 learning-rate schedules (release report,
section 03 C) do not do for the teacher term because there is none. VERIFICATION: inspected (arXiv abstract).

**Uchendu, I. and others (2022). Jump-start reinforcement learning. arXiv:2204.02372.** Established: a guide
policy controls the start of each episode and an exploration policy the rest, with the handover moving earlier as
the learner improves; the guide reduces sample complexity from exponential to polynomial in theory. Bearing: a
third warm-start design, in which the imitation champion plays the opening of each game and the learner the
rest, which would test whether the un-sharpening is a problem of the whole trajectory or only of early decisions.
VERIFICATION: inspected (arXiv abstract).

**Glorot, X. and Bengio, Y. (2010). Understanding the difficulty of training deep feedforward neural networks.
AISTATS.** and **He, K., Zhang, X., Ren, S. and Sun, J. (2015). Delving deep into rectifiers. ICCV;
arXiv:1502.01852.** Established: variance-preserving initialisation for sigmoid-family and rectifier networks
respectively. Bearing: the initialiser run (P1 section 3.9): Xavier won, He's imitation copy won 1 of 75, zeros
never learned. The project's hidden activation is tanh ([N], section 6), so Xavier is the matching rule and the
He result is consistent with a mismatch rather than a surprise. VERIFICATION: inspected (PMLR page; arXiv
abstract).

**Salimans, T., Ho, J., Chen, X., Sidor, S. and Sutskever, I. (2017). Evolution strategies as a scalable
alternative to reinforcement learning. arXiv:1703.03864.** Established: a natural-evolution-strategies estimator
with antithetic sampling and common random numbers competes with policy gradients on Atari and MuJoCo, is
indifferent to delayed rewards and long horizons, and parallelises almost perfectly. Bearing: the project's
evolutionary baselines are a 48-genome GA and NEAT (P1 section 2.3), both of which never learned to drink (P2
section 3.2). ES with common random numbers is the evolutionary method the literature would expect as the
baseline before concluding that "evolution is the wrong tool for a 5,872-weight network" (P1 section 5), and it
is cheap in this codebase because games are already seeded. VERIFICATION: inspected (arXiv abstract).

**Such, F. P., Madhavan, V., Conti, E., Lehman, J., Stanley, K. O. and Clune, J. (2017). Deep neuroevolution:
genetic algorithms are a competitive alternative for training deep neural networks for reinforcement learning.
arXiv:1712.06567.** Established: a simple GA trains networks of millions of weights on Atari and humanoid
locomotion, with populations of about a thousand and novelty search where reward is deceptive. Bearing:
contradicts the project's reading that weight count is what defeats the GA (P2 section 4.1). The difference is
population size and evaluation count, and the deceptiveness of the fitness (section 6 below). A GA at 48 genomes
on a fitness that pays survival ticks is the configuration Such et al. would expect to fail. VERIFICATION:
inspected (arXiv abstract).

## 3. Domain B. Reinforcement-learning optimisation

**Schulman, J., Wolski, F., Dhariwal, P., Radford, A. and Klimov, O. (2017). Proximal policy optimization
algorithms. arXiv:1707.06347.** Established: the clipped surrogate objective and several epochs of minibatch
updates per batch of experience. Bearing: `training/ppo.py` (P1 section 2.3). The several passes are what the
project blames for the un-sharpening (P1 section 4.1); the paper's own adaptive-KL variant is the alternative
the 0.12.0 `target_kl` option implements (release report, section 03 C). VERIFICATION: inspected (arXiv
abstract).

**Schulman, J., Moritz, P., Levine, S., Jordan, M. and Abbeel, P. (2016). High-dimensional continuous control
using generalized advantage estimation. ICLR; arXiv:1506.02438.** Established: the lambda-weighted advantage
estimator trades bias for variance; the value function cuts policy-gradient variance substantially. Bearing:
finding 4 is a worked example. P4 section 3.7's crossing shows that raising lambda toward 1 at a long discount
hands PPO the Monte Carlo return REINFORCE cannot learn from; the reward brief's prior that lambda should rise
with the discount ([B], "Fix the time horizon") is refuted at these budgets (P4 section 4.1). The literature
would add that the value loss, which the project logs (`value_loss`, research guide section 3), is the
diagnostic: a critic that fits poorly at long discounts is the mechanism the hump implies. VERIFICATION:
inspected (arXiv abstract).

**Engstrom, L., Ilyas, A., Santurkar, S., Tsipras, D., Janoos, F., Rudolph, L. and Madry, A. (2020).
Implementation matters in deep policy gradients: a case study on PPO and TRPO. ICLR; arXiv:2005.12729.**
Established: code-level choices (value clipping, reward scaling, advantage normalisation, learning-rate
annealing, orthogonal initialisation) account for most of PPO's advantage over TRPO. Bearing: the project
normalises advantages per epoch (research guide, section 3) and until 0.12.0 had no learning-rate schedule;
experiment 6B tests schedules (release report, section 13). A PPO baseline with the standard code-level set, run
once, would say how much of the project's PPO behaviour is PPO and how much is this implementation.
VERIFICATION: inspected (arXiv abstract).

**Ilyas, A., Engstrom, L., Santurkar, S., Tsipras, D., Janoos, F., Rudolph, L. and Madry, A. (2020). A closer look
at deep policy gradients. ICLR; arXiv:1811.02553.** Established: in practice the surrogate objective does not
track the true reward landscape, learned critics fit the true value poorly, and per-batch gradient estimates
correlate weakly with the true gradient at usual batch sizes. Bearing: the batch-size result (finding 8) is the
project's measurement of the last point; the gradient-correlation diagnostic the copy-count brief proposes
([C], "How I would measure") is the same instrument. VERIFICATION: inspected (arXiv abstract).

**Hsu, C. C.-Y., Mendler-Dünner, C. and Hardt, M. (2020). Revisiting design choices in proximal policy
optimization. arXiv:2009.10897.** Established: PPO's standard surrogate and Gaussian parameterisation have
failure modes outside the usual benchmarks that alternative surrogates and parameterisations avoid; design
choices are environment-specific. Bearing: supports treating the un-sharpening of a sharp warm start (finding 1)
as a failure mode of the clipped surrogate at this entropy, to be tested with a KL-penalised surrogate, rather
than as a fact about PPO. VERIFICATION: inspected (arXiv abstract).

**Andrychowicz, M. and others (2021). What matters in on-policy reinforcement learning? A large-scale empirical
study. ICLR; arXiv:2006.05990.** Established: over fifty design choices across 250,000 agents; recommendations
on initialisation, advantage normalisation, value-function design, entropy and learning-rate schedules.
Bearing: the project's sensitivity sweep (P1 section 4.3; fourteen variants, one seed) screened three settings.
This paper is the screening the project did not run and should be read before experiment 6's hyperparameter
arms are fixed, especially on separate value networks (roadmap v0.17.x) and on the entropy bonus. VERIFICATION:
inspected (arXiv abstract; the abstract does not list the recommendations, which are in the body).

**McCandlish, S., Kaplan, J., Amodei, D. and the OpenAI Dota team (2018). An empirical model of large-batch
training. arXiv:1812.06162.** Established: the gradient noise scale predicts the largest useful batch across
supervised learning, RL and generative models, and it grows during training. Bearing: finding 8 says the bigger
batch won at equal wall clock up to 64 games; the noise-scale model predicts where the gain stops (a critical
batch beyond which steps buy nothing) and that it moves as the policy sharpens. Experiment 6E compares 64 and
128 games (release report, section 13); measuring the noise scale per lesson would turn 6E's two points into a
prediction. P5 section 4.2 already cites this paper. VERIFICATION: inspected (arXiv abstract).

**Shallue, C. J., Lee, J., Antognini, J., Sohl-Dickstein, J., Frostig, R. and Dahl, G. E. (2019). Measuring the
effects of data parallelism on neural network training. JMLR; arXiv:1811.03600.** Established: steps-to-target
fall linearly with batch size, then with diminishing returns, then not at all; the transition points depend on
model and optimiser; larger batches did not hurt out-of-sample performance. Bearing: the shape experiment 6E
should expect, and the reason to report 6E in both updates and wall clock, as the decision of 2026-12-07
requires ([RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md)). VERIFICATION: inspected (arXiv abstract).

**Loshchilov, I. and Hutter, F. (2017). SGDR: stochastic gradient descent with warm restarts. ICLR;
arXiv:1608.03983.** Established: cosine annealing with periodic warm restarts improves convergence on CIFAR and
ImageNet variants. Bearing: 0.12.0's `lr_schedule` offers constant, linear, cosine and a lesson schedule that
restarts at each promotion (release report, section 03 C); the lesson schedule is SGDR with the curriculum
choosing the restart times. Experiment 6B is the test. VERIFICATION: inspected (arXiv abstract).

**Schulman, J. (2020). Approximating KL divergence. Blog post, joschu.net.** Established: the `k3` estimator,
mean of (ratio minus one minus log ratio), is an unbiased low-variance sample estimator of the KL between the old
and new policies. Bearing: the 0.12.0 release report names this estimator as the one `target_kl` uses (section
03 C). VERIFICATION: referenced (the fetch failed with a connection reset; the estimator is described in the
release report and the project's own code, not read here).

**Huang, S. and Ontañón, S. (2022). A closer look at invalid action masking in policy gradient algorithms.
FLAIRS; arXiv:2006.14171.** Established: masking illegal actions at sampling time is a valid policy-gradient
procedure (the masked policy is a different policy, and its gradient is correct) and matters more as the share of
invalid actions grows; removing the mask after training can hurt. Bearing: the legality mask (finding 10). The
one-seed gap (11 against 2, P5 section 3.7) did not survive four seeds (26 against 16 of 300, P5 section 6),
which the paper would attribute to a small share of illegal actions in this menu. The paper's requirement that
the mask be applied consistently in the update, which [N] section 3.3 also stresses, is a correctness check the
project's implementation should document. VERIFICATION: inspected (arXiv abstract).

**Berner, C. and others (2019). Dota 2 with large scale deep reinforcement learning. arXiv:1912.06680.**
Established: PPO with very large batches and self-play reaches champion level on a game with long horizons and
partial observability. Bearing: an existence proof that PPO's horizon problem is solved in practice by batch and
compute rather than by reward redesign, which is the direction findings 4 and 8 point. The paper's specific
settings were not confirmed from the abstract and are not quoted. VERIFICATION: inspected (arXiv abstract).

**Henderson, P., Islam, R., Bachman, P., Pineau, J., Precup, D. and Meger, D. (2018). Deep reinforcement learning
that matters. AAAI; arXiv:1709.06560.** Established: seed variance, implementation and hyperparameters make
single-run comparisons unreliable; guidelines for reporting. Bearing: P5 section 3.2's sentence that "a fifth of
the cells would have been reported as a finding at one seed" is this paper's thesis measured in this project.
VERIFICATION: inspected (arXiv abstract).

**Colas, C., Sigaud, O. and Oudeyer, P.-Y. (2018). How many random seeds? Statistical power analysis in deep
reinforcement learning experiments. arXiv:1806.08295.** and **Colas, C., Sigaud, O. and Oudeyer, P.-Y. (2019). A
hitchhiker's guide to statistical comparisons of reinforcement learning algorithms. arXiv:1904.06979.**
Established: how seed count sets the false-positive and false-negative rates of t-tests and bootstrap tests on
RL learning curves; which tests hold up under non-normal, unequal-variance samples. Bearing: the charter asks
that sample sizes come from pilot variability and effect-size targets ("Standards"), and the decision of
2026-12-07 calls five seeds a starting design, not a guarantee. These two papers are the procedure for turning
the experiment-6 pilot's variance into a seed count, with the training run as the unit. VERIFICATION: inspected
(arXiv abstracts).

**Agarwal, R., Schwarzer, M., Castro, P. S., Courville, A. and Bellemare, M. G. (2021). Deep reinforcement
learning at the edge of the statistical precipice. NeurIPS; arXiv:2108.13264.** Established: with few runs,
report interval estimates of aggregate performance, performance profiles and the interquartile mean; the
`rliable` library. Bearing: the project reports Wilson intervals on game counts and Fisher tests on pooled wins
(P1 section 2.6); those treat games as the unit and ignore seed-to-seed variance. Pooling 300 games over four
seeds (P5 section 2.4) is the aggregation this paper warns about when the per-seed rates differ as much as
P5 section 3.2 shows (0, 4, 1, 0 against 10, 5, 2, 4). VERIFICATION: inspected (arXiv abstract).

**Armitage, P., McPherson, C. K. and Rowe, B. C. (1969). Repeated significance tests on accumulating data. JRSS
A 132(2).** Established: applying a fixed-level test at every look inflates the overall false-positive rate.
Bearing: P5 section 4.2 names this as the promotion ledger's problem and the ledger's expected-lucky column as
the bookkeeping. VERIFICATION: referenced (Semantic Scholar record confirmed, no abstract).

**Lan, K. K. G. and DeMets, D. L. (1983). Discrete sequential boundaries for clinical trials. Biometrika 70(3),
659 to 663.** Established: the alpha-spending function, which allocates the error rate across looks without
fixing their number in advance. Bearing: the 0.11.0 "alpha spending across confirmation attempts"
([RESEARCH_STATUS.md](RESEARCH_STATUS.md), "Done"; P5 section 6) is this method; the paper is its citation,
which the project does not yet give. VERIFICATION: inspected (Biometrika abstract).

**Howard, S. R., Ramdas, A., McAuliffe, J. and Sekhon, J. (2021). Time-uniform, nonparametric, nonasymptotic
confidence sequences. Annals of Statistics 49(2); arXiv:1810.08240.** Established: confidence sequences valid
at every stopping time, so a learner can be checked after every window without alpha accounting. Bearing: the
roadmap's "anytime-valid confirmation" for v0.13.x ([RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md)); P5 section 4.2
cites it. VERIFICATION: inspected (arXiv abstract).

**Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. JASA 22, 209 to
212.** The interval on every tournament rate (P1 section 2.6). VERIFICATION: referenced (CrossRef record
confirmed, no abstract). **Fisher, R. A. (1935). The Design of Experiments.** The exact test. VERIFICATION:
unverified. **Wald, A. (1945). Sequential tests of statistical hypotheses. Annals of Mathematical Statistics.**
The sequential probability ratio test, the ancestor of the anytime-valid methods above. VERIFICATION: unverified.

## 4. Domain C. Curriculum learning, promotion, retention and forgetting

**Bengio, Y., Louradour, J., Collobert, R. and Weston, J. (2009). Curriculum learning. ICML.** Established:
training on easier examples first, ordered by a difficulty measure, speeds convergence and can improve the final
optimum. Bearing: P2 section 4.4 names the lesson curriculum as this idea in its original sense. VERIFICATION:
referenced (Semantic Scholar record confirmed, abstract withheld).

**Narvekar, S., Peng, B., Leonetti, M., Sinapov, J., Taylor, M. E. and Stone, P. (2020). Curriculum learning for
reinforcement learning domains: a framework and survey. JMLR; arXiv:2003.04960.** Established: a framework that
separates task generation, sequencing and transfer, and classifies curricula by who designs the sequence and
what is transferred. Bearing: the project's curriculum is hand-sequenced with a fixed order, promotion by test,
and transfer by weights. In the survey's terms its open questions are sequencing (lesson order, roadmap
v0.15.x) and the transfer measure (retention). VERIFICATION: inspected (arXiv abstract).

**Portelas, R., Colas, C., Weng, L., Hofmann, K. and Oudeyer, P.-Y. (2020). Automatic curriculum learning for
deep RL: a short survey. IJCAI; arXiv:2003.04664.** Established: the family of methods that pick the next task
from the learner's current capacity, for sample efficiency, sparse rewards and generalisation. Bearing: the
project's promotion rule is binary (pass a bar); automatic curricula use continuous learning-progress signals.
The patience, which fires after 1,000 iterations without a pass regardless of progress (P4 section 2.2), is the
decision the survey's methods would make from the slope instead. VERIFICATION: inspected (arXiv abstract).

**Graves, A., Bellemare, M. G., Menick, J., Munos, R. and Kavukcuoglu, K. (2017). Automated curriculum learning
for neural networks. ICML; arXiv:1704.03003.** Established: a non-stationary bandit over tasks rewarded by
learning progress (loss decrease or complexity gain) finds curricula that beat hand-designed ones. Bearing: a
bandit over the eight lessons, rewarded by validation-rate slope, is the automatic alternative to the fixed
order; it would also answer whether the beat-1 wall (P5 section 3.3) is a wall or a bad place in the order.
VERIFICATION: inspected (arXiv abstract).

**Matiisen, T., Oliver, A., Cohen, T. and Schulman, J. (2017). Teacher-student curriculum learning.
arXiv:1707.00183.** Established: a teacher chooses the subtask on which the student's progress is fastest or
performance is falling; it beat manual curricula on addition and Minecraft mazes. Bearing: the "performance
falling" criterion is a retention signal; a teacher of this kind would send a learner back to a lesson its
retention panel shows slipping (P5 section 3.12, 898 cells below a bar), which the fixed ladder never does.
VERIFICATION: inspected (arXiv abstract).

**Florensa, C., Held, D., Wulfmeier, M., Zhang, M. and Abbeel, P. (2017). Reverse curriculum generation for
reinforcement learning. CoRL; arXiv:1707.05300.** Established: for sparse goal tasks, start the agent near the
goal and move the start states outward as it succeeds. Bearing: the cold learner's wall is beat 1 and the warm
learner's beat 3 (P5 section 3.3); the win is sparse and far. A reverse curriculum would start beat 1 with the
opponent already wounded or the learner already armed, and move the start back. It is the one curriculum design
in the literature aimed exactly at the project's sparse terminal win. VERIFICATION: inspected (arXiv abstract).

**Dennis, M., Jaques, N., Vinitsky, E., Bayen, A., Russell, S., Critch, A. and Levine, S. (2020). Emergent
complexity and zero-shot transfer via unsupervised environment design. NeurIPS; arXiv:2012.02096.**
Established: an environment-generating adversary trained on the regret between a protagonist and an antagonist
produces solvable, increasingly hard environments and better zero-shot transfer. Bearing: the reward brief's
proposal of a Gamemaker that learns interventions ([B], "Tribute objectives and Gamemaker objectives should be
separated") is PAIRED with the Gamemaker as the adversary; the brief cites it. The roadmap places this after
v0.22.x. VERIFICATION: inspected (arXiv abstract).

**Jiang, M., Grefenstette, E. and Rocktäschel, T. (2021). Prioritized level replay. ICML; arXiv:2010.03934.**
Established: sampling procedurally generated levels by estimated learning potential creates an emergent
curriculum and improves generalisation. Bearing: the generalise lesson draws its layout, shape and rules
uniformly per game (P2 section 1.2); PLR would weight those variants by the learner's value loss on them, and is
the cheapest fix for the lesson that held cold REINFORCE for 3,497 iterations (P2 section 4.2). VERIFICATION:
inspected (arXiv abstract).

**Farquhar, G., Gustafson, L., Lin, Z., Whiteson, S., Usunier, N. and Synnaeve, G. (2020). Growing action
spaces. ICML; arXiv:1906.12266.** Established: a curriculum of progressively larger action spaces, with value
functions estimated jointly across spaces and transferred, accelerates learning in combinatorial action spaces.
Bearing: the interface mask (P4 section 3.5) is a growing action and observation space; [N] section 2 cites
this paper. P4's one-seed result is open; this paper's design (joint estimation across spaces, not just masking)
is the stronger version to test. VERIFICATION: inspected (arXiv abstract).

**Czarnecki, W. M. and others (2018). Mix & Match: agent curricula for reinforcement learning. ICML;
arXiv:1806.01780.** Established: a curriculum over agents rather than tasks, mixing a simple and a complex
policy and shifting weight to the complex one, with distillation between them. Bearing: the alternative to
growing the network (finding 5): keep both the 16-unit and the 64x32 network and anneal between them, which
transfers knowledge without a morph. [N] lists it among its anchors. VERIFICATION: inspected (arXiv abstract).

**Kirkpatrick, J. and others (2017). Overcoming catastrophic forgetting in neural networks. PNAS;
arXiv:1612.00796.** Established: elastic weight consolidation slows learning on weights important to earlier
tasks and preserves them across a sequence of Atari games. Bearing: a remedy for forgetting if the retention
panel ever shows it in the gradient learners; so far it shows learners held at early bars rather than losing
skills (finding 12), so EWC is not yet indicated. VERIFICATION: inspected (arXiv abstract).

**Lopez-Paz, D. and Ranzato, M. (2017). Gradient episodic memory for continual learning. NIPS;
arXiv:1706.08840.** Established: metrics for continual learning, including backward transfer (the change in
performance on earlier tasks after learning later ones), and a method that constrains updates not to raise past
losses. Bearing: the retention matrix (P5 section 3.12) is a backward-transfer matrix measured with five games
per cell; this paper supplies the standard summary numbers (average accuracy, backward transfer, forward
transfer) that would let the project report retention as one figure per learner, measured with the promotion
measure rather than five games, as P4 section 4.2 asks. VERIFICATION: inspected (arXiv abstract).

**Nikishin, E., Schwarzer, M., D'Oro, P., Bacon, P.-L. and Courville, A. (2022). The primacy bias in deep
reinforcement learning. ICML; arXiv:2205.07802.** Established: agents overfit early experience and under-use
later data; periodically resetting the last layers while keeping the replay buffer fixes it. Bearing: experiment
6C, "the promotion reset" ([RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md)), is this idea with the curriculum
choosing the reset times. The paper is its citation and predicts it helps most for the learners that stall
longest on one lesson. VERIFICATION: inspected (arXiv abstract).

**Igl, M., Farquhar, G., Luketina, J., Boehmer, W. and Whiteson, S. (2021). Transient non-stationarity and
generalisation in deep reinforcement learning. ICLR; arXiv:2006.05826.** Established: non-stationarity during
training leaves a memory effect in the network that hurts generalisation; iterated relearning (distilling the
policy into a fresh network) removes it. Bearing: a curriculum is deliberate non-stationarity; a learner that
climbed eight lessons carries eight regimes. Distilling the champion into a fresh network before the generalise
lesson is a 6C variant with a published mechanism. VERIFICATION: inspected (arXiv abstract).

**Lyle, C., Zheng, Z., Nikishin, E., Avila Pires, B., Pascanu, R. and Dabney, W. (2023). Understanding
plasticity in neural networks. ICML; arXiv:2303.01486.** and **Abbas, Z., Zhao, R., Modayil, J., White, A. and
Machado, M. C. (2023). Loss of plasticity in continual deep reinforcement learning. CoLLAs; arXiv:2303.07507.**
Established: networks trained long on shifting targets lose the ability to fit new ones; the loss tracks
curvature changes and sparser activations; concatenated ReLUs and resets help. Bearing: warm PPO's 9,406
iterations on beat 23 (P2 section 3.10) and the 16,150-iteration cap runs are long enough for plasticity loss
to be a competing explanation of the stall, distinct from un-sharpening. Logging activation sparsity per lesson
is a cheap check. VERIFICATION: inspected (arXiv abstracts).

## 5. Domain D. Reward shaping and credit assignment

**Ng, A. Y., Harada, D. and Russell, S. (1999). Policy invariance under reward transformations: theory and
application to reward shaping. ICML, 278 to 287.** Established: a shaping term of the form gamma Phi(s') minus
Phi(s) leaves the set of optimal policies unchanged; other shaping can change it. Bearing: finding 11. The
project's health-potential shaping (P5 section 3.2) is potential-based and cannot, by this theorem, change what
is optimal; it can only change learning speed, and here it made learning worse (0 of 600, survival lessons
failed). The approach term (P3) and the endgame kill bonus (P4 section 3.8) are not potential-based and did
change behaviour, as P3 section 4.4 and P4 section 4.4 say. The literature's conclusion is sharper than the
project's: potential shaping cannot produce a fighter from a reward whose optimum is a hider; only a change of
objective can. VERIFICATION: referenced (the Berkeley PDF fetched as unreadable binary; details from the ACM
record and a search summary).

**Wiewiora, E. (2003). Potential-based shaping and Q-value initialization are equivalent. JAIR 19, 205 to 208.**
Established: for tabular learners, potential-based shaping produces exactly the updates that initialising the
Q-values to the potential would. Bearing: explains why a health potential can hurt: it is equivalent to telling
the learner at the start that healthy states are already valuable, which flattens the advantage of the actions
that keep it healthy. Together with Ng it says the shaping failure is not evidence against shaping but
evidence that this potential was wrong. VERIFICATION: inspected (JAIR abstract).

**Devlin, S. and Kudenko, D. (2012). Dynamic potential-based reward shaping. AAMAS.** Established: potentials
that change over time still preserve the optimal policy if the shaping is written in the time-indexed form.
Bearing: the project's "contextual potentials" (potentials that depend on need state, P4 section 1.3) are
dynamic potentials; this paper is the condition under which they stay invariant. The reward brief suspected the
approach term was not globally potential-based ([B], "Use potential-based shaping"); Devlin and Kudenko give
the test. VERIFICATION: referenced (search-engine summary and the White Rose repository record; abstract not
read).

**Randløv, J. and Alstrøm, P. (1998). Learning to drive a bicycle using reinforcement learning and shaping.
ICML.** Established: the canonical example of shaping that is learned instead of the task (the agent circles
to collect the shaping reward). Bearing: P3 section 4.4 cites it for the approach term being learned instead of
hunting. VERIFICATION: unverified (not fetched; known through P3's citation and memory).

**Sutton, R. S. and Barto, A. G. (2018). Reinforcement Learning: An Introduction, second edition. MIT Press.**
Established: the textbook account of returns, discounting and the bias-variance trade in n-step methods, cited
by P3 and P4. Bearing: the reward brief's horizon arithmetic (half-life 34 ticks at 0.98, [B], "But
discounting is probably an even larger problem") follows chapter 3. VERIFICATION: referenced (the book's web
page failed to fetch; cited through P3 section 4.4 and P4 section 4.4).

**Arjona-Medina, J. A., Gillhofer, M., Widrich, M., Unterthiner, T., Brandstetter, J. and Hochreiter, S. (2019).
RUDDER: return decomposition for delayed rewards. NeurIPS; arXiv:1806.07857.** Established: redistribute a
delayed return to the decisions that produced it so that expected future reward is zero, which keeps the optimal
policy and makes credit assignment immediate. Bearing: the brief's third response to sparse victory ([B],
"Redistribute delayed rewards"). It is the alternative to lengthening the discount (finding 4): move the win
backward in time rather than make the agent look further forward. Untested in the project. VERIFICATION:
inspected (arXiv abstract).

**Harutyunyan, A. and others (2019). Hindsight credit assignment. NeurIPS; arXiv:1912.02503.** Established:
credit past actions by the probability that they led to the observed outcome, estimated in hindsight.
Bearing: same role as RUDDER with a different estimator; relevant because the project can replay any game from
its seed, so hindsight likelihoods are computable offline. VERIFICATION: inspected (arXiv abstract).

**Pardo, F., Tavakoli, A., Levdik, V. and Kormushev, P. (2018). Time limits in reinforcement learning. ICML;
arXiv:1712.00378.** Established: if a time limit is part of the task, the agent must observe the remaining time
or states are aliased; if it is only a training convenience, bootstrap at the cutoff instead of treating it as
terminal. Bearing: the 24-day cutoff and the draw are part of the objective (a draw pays placement 2 to both
survivors, [B], "The raw hider arithmetic is real"); the perception includes a day-fraction feature ([N],
section 3.2 table). The project should confirm that `max_days` itself is observable, not only the day fraction,
when rules vary in the generalise lesson. VERIFICATION: inspected (arXiv abstract).

**Skalse, J., Howe, N. H. R., Krasheninnikov, D. and Krueger, D. (2022). Defining and characterizing reward
hacking. NeurIPS; arXiv:2209.13085.** Established: a formal definition of reward hacking as a proxy whose
optimisation lowers the true reward, and a proof that unhackable non-trivial proxies are rare. Bearing: the
project's hider is the proxy (survival ticks and placement) optimised against the true reward (the win); the
hunting lesson passed by fratricide (P3 section 3.2) is a hacked lesson metric. The paper supplies the
vocabulary the roadmap's "reward hacking checks" (v0.16.x) need. VERIFICATION: inspected (arXiv abstract).

**Amodei, D., Olah, C., Steinhardt, J., Christiano, P., Schulman, J. and Mané, D. (2016). Concrete problems in
AI safety. arXiv:1606.06565.** Established: the taxonomy of specification problems, including reward hacking
and negative side effects. Bearing: the background citation for the previous entry. VERIFICATION: inspected
(arXiv abstract).

**Burda, Y., Edwards, H., Storkey, A. and Klimov, O. (2019). Exploration by random network distillation. ICLR;
arXiv:1810.12894.** Established: prediction error of a fixed random network as intrinsic reward solves
hard-exploration Atari games. Bearing: the brief flags it as speculative here because novelty could produce
"arena tourism" ([B], "Improve exploration"). The project has not needed it; the lessons supply exploration by
construction. VERIFICATION: inspected (arXiv abstract).

## 6. Domain E. Neural architecture, growth, pruning and neuroevolution

### 6.1 Constructive and function-preserving growth

**Chen, T., Goodfellow, I. and Shlens, J. (2016). Net2Net: accelerating learning via knowledge transfer. ICLR;
arXiv:1511.05641.** Established: Net2WiderNet and Net2DeeperNet transform a trained network into a wider or
deeper one that computes the same function, so training continues from where it was. Bearing: finding 5 is a
direct replication of the function-preservation claim (KL under 1e-6, P4 section 3.4) and a negative result on
the acceleration claim at this task size. VERIFICATION: inspected (arXiv abstract).

**Evci, U., van Merriënboer, B., Unterthiner, T., Vladymyrov, M. and Pedregosa, F. (2022). GradMax: growing
neural networks using gradient information. ICLR; arXiv:2201.05125.** Established: new neurons added with
Net2Net-style duplication or zero weights learn slowly because they start with no useful gradient; initialising
them to maximise the gradient norm (via an SVD) while leaving the function unchanged makes growth pay.
Bearing: the most direct candidate explanation for "growth preserves but does not win" (P4 section 4.1): the
widenings added units that broke symmetry by noise only. GradMax is the control the growth programme (roadmap
v0.18.x) should run before concluding that growth does not help. VERIFICATION: inspected (arXiv abstract).

**Wei, T., Wang, C., Rui, Y. and Chen, C. W. (2016). Network morphism. ICML; arXiv:1603.01670.** Established:
function-preserving morphs for depth, width and kernel size, including through non-linear activations via
parametric activations. Bearing: [N] section 6 notes that exact Net2Deeper needs ReLU and the project's hidden
activation is tanh; network morphism is the published route to a depth morph under tanh, if roadmap v0.17.x
tests depth. VERIFICATION: inspected (arXiv abstract).

**Fahlman, S. E. and Lebiere, C. (1990). The cascade-correlation learning architecture. NIPS 2 (1989
conference).** Established: start minimal, add one hidden unit at a time trained to correlate with the residual
error, then freeze its input weights. Bearing: the cascade nodes in the project's NEAT variant (P4 section 2.4)
borrow the freezing, not the correlation training, as [N] section 2 warns is necessary without an RL surrogate
for residual error. The frozen structure did hold the cascade population's small skill (P4 section 3.6).
VERIFICATION: inspected (NeurIPS proceedings abstract).

**Rusu, A. A. and others (2016). Progressive neural networks. arXiv:1606.04671.** Established: a new column per
task, old columns frozen, lateral connections for transfer; no forgetting by construction, parameters grow with
tasks. Bearing: [N] section 5 recommends progressive columns only if retention tests show forgetting. They do
not for the gradient learners (finding 12); they do for the warm GA (P4 section 3.6). So the indicated use is on
the evolutionary side, as P4 section 4.1 concludes. VERIFICATION: inspected (arXiv abstract).

### 6.2 Pruning and capacity

**Han, S., Pool, J., Tran, J. and Dally, W. J. (2015). Learning both weights and connections for efficient neural
networks. NIPS; arXiv:1506.02626.** Established: train, prune small weights, retrain; nine- to thirteen-fold
parameter reduction at equal accuracy on ImageNet. Bearing: the roadmap's "performance per parameter" (v0.17.x,
v0.18.x) needs a pruning baseline; plain NEAT pruned its own fully connected start from 816 to 423 connections
(P4 section 3.6), so pruning pressure exists in the evolutionary side and has no gradient-side counterpart yet.
VERIFICATION: inspected (arXiv abstract).

**Frankle, J. and Carbin, M. (2019). The lottery ticket hypothesis: finding sparse, trainable neural networks.
ICLR; arXiv:1803.03635.** Established: dense networks contain sparse subnetworks that, with their original
initialisation, train to the same accuracy; 10 to 20 percent of the weights suffice. Bearing: a hypothesis for
why the 16-unit network fine-tuned as well as 64x32 in two runs (P1 section 3.8; P2 section 3.11): the task
needs a small subnetwork, and width helps only the imitation copy. Testable by pruning the 64x32 champion.
VERIFICATION: inspected (arXiv abstract).

### 6.3 Neuroevolution

**Stanley, K. O. and Miikkulainen, R. (2002). Evolving neural networks through augmenting topologies.
Evolutionary Computation 10(2), 99 to 127.** Established: NEAT evolves topology and weights from a minimal
start, with historical markings for crossover and speciation to protect new structure. Bearing: finding 6. With
the compatibility threshold at its floor and one species in every run (P4 section 3.6), the protective mechanism
the paper describes was absent, and P4 section 4.4 rightly calls the result "a hill-climber with structural
mutation". The paper's own experiments tune the threshold to hold a target species count; the project's
adaptive threshold reached its floor, which is a tuning bug the paper anticipates. VERIFICATION: inspected
(author's page at nn.cs.utexas.edu and CrossRef abstract).

**Kohl, N. and Miikkulainen, R. (2009). Evolving neural networks for strategic decision-making problems. Neural
Networks 22(3), 326 to 337.** Established: neuroevolution fails on "fractured" problems, where the correct
action changes discontinuously across nearby states; local receptive fields and a cascaded architecture
(Cascade-NEAT) help. Bearing: a 16-way action menu over a 50-value perception, where "drink" and "flee" are
right in adjacent states, is fractured in Kohl's sense. The paper predicts plain NEAT's failure here (P2 section
3.2; P4 section 3.6) independently of speciation, and names the fix the project built (cascade nodes) but could
not evaluate because speciation had collapsed. P2 section 4.4 cites it. VERIFICATION: inspected (author's page
abstract).

**Stanley, K. O., D'Ambrosio, D. B. and Gauci, J. (2009). A hypercube-based encoding for evolving large-scale
neural networks. Artificial Life 15(2), 185 to 212.** Established: HyperNEAT evolves a pattern-producing
network that paints the weights of a large network, exploiting geometric regularity. Bearing: the perception
has spatial structure (nearest water, food, weapon and enemy as directions and distances); an indirect encoding
could exploit it. Untested; lower priority than fixing speciation. VERIFICATION: inspected (CrossRef abstract).

**Papavasileiou, E., Cornelis, J. and Jansen, B. (2021). A systematic literature review of the successors of
"NeuroEvolution of Augmenting Topologies". Evolutionary Computation 29(1).** Established: 61 NEAT successors,
grouped by search-space treatment, domain combination and evolved properties. Bearing: the catalogue to consult
before building another NEAT variant. Note: [N] lists this title with the authors "Galván and Mooney (2021)";
CrossRef shows the review is by Papavasileiou, Cornelis and Jansen, and Galván and Mooney wrote the next
entry. VERIFICATION: inspected (CrossRef abstract).

**Galván, E. and Mooney, P. (2021). Neuroevolution in deep neural networks: current trends and future
challenges. IEEE Transactions on Artificial Intelligence; arXiv:2006.05415.** Established: a survey of
evolutionary approaches to designing and training deep networks. Bearing: background for the hybrid lane
(roadmap v0.18.x). VERIFICATION: inspected (arXiv abstract).

**Stanley, K. O., Clune, J., Lehman, J. and Miikkulainen, R. (2019). Designing neural networks through
neuroevolution. Nature Machine Intelligence 1, 24 to 35.** Established: a review arguing that neuroevolution
remains competitive at scale and explores topologies and hyperparameters gradient methods cannot. Bearing:
background. VERIFICATION: referenced (CrossRef record confirmed, no abstract).

**Khadka, S. and Tumer, K. (2018). Evolution-guided policy gradient in reinforcement learning. NeurIPS;
arXiv:1805.07917.** Established: a population evolved on episode fitness, with a gradient-trained policy
injected into it periodically and the population's experience filling the gradient learner's buffer; the hybrid
beats both parts on sparse-reward control. Bearing: the roadmap's "hybrid neuroevolution with gradient steps"
(v0.18.x) has this as its published form; it is also the natural way to give the GA the imitation champion
without the warm GA's collapse (P4 section 3.6), because the gradient learner keeps re-injecting it.
VERIFICATION: inspected (arXiv abstract).

### 6.4 Quality diversity and novelty

**Lehman, J. and Stanley, K. O. (2011). Abandoning objectives: evolution through the search for novelty alone.
Evolutionary Computation 19(2), 189 to 223.** Established: in deceptive tasks, rewarding behavioural novelty
instead of the objective finds the objective faster. Bearing: an alternative reading of the GA's failure (P2
section 4.1 blames the search space). A fitness that pays survival ticks is deceptive for a random network: the
first ticks are earned by standing still, which is nowhere near drinking. Novelty on the project's behaviour
vector (distance to water, drinks, kills) is the experiment that separates "search space too big" from "fitness
deceptive". VERIFICATION: inspected (CrossRef abstract).

**Mouret, J.-B. and Clune, J. (2015). Illuminating search spaces by mapping elites. arXiv:1504.04909.**
Established: MAP-Elites keeps the best solution in each cell of a user-chosen behaviour space, producing a map of
how behaviour trades against performance. Bearing: the reward brief's archetype table (Career, Foxface, Johanna;
[B], "Reward configurations worth deliberately creating") and the publication brief's "cluster the policies"
figure are a MAP-Elites grid over (kills per game, ticks survived, distance kept). The project has the
descriptors (the behaviour vector, P3 section 2.4) and not the algorithm. Roadmap v0.22.x. VERIFICATION:
inspected (arXiv abstract).

**Pugh, J. K., Soros, L. B. and Stanley, K. O. (2016). Quality diversity: a new frontier for evolutionary
computation. Frontiers in Robotics and AI 3, 40.** Established: the QD framing, and the finding that a
behaviour characterisation misaligned with quality hurts, which multiple characterisations repair. Bearing: the
charter's demand for "measurable definitions of novelty, diversity and complexity before claims of emergence"
(domain J) has its operational form here: the behaviour characterisation is the definition, and QD coverage is
the diversity measure. VERIFICATION: inspected (Frontiers abstract).

## 7. Domain F. Multi-agent learning, self-play, leagues and populations

**Heinrich, J., Lanctot, M. and Silver, D. (2015). Fictitious self-play in extensive-form games. ICML.**
Established: learning a best response to the average of past strategies, with the average learned by
supervised learning, converges to approximate Nash equilibria in poker. Bearing: experiment 7's "historical
league" ([RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md), "Then") is fictitious self-play with the average
replaced by sampling past checkpoints; [C] names it. VERIFICATION: inspected (PMLR abstract).

**Lanctot, M. and others (2017). A unified game-theoretic approach to multiagent reinforcement learning. NIPS;
arXiv:1711.00832.** Established: policy-space response oracles (PSRO) grow a population by training a best
response to a meta-strategy over the population, generalising fictitious play, double oracle and iterated best
response. Bearing: the publication brief's paper 2 is a PSRO study on this simulator ("best way to train"
brief, "Paper 2"); the measurable it produces, exploitability of the meta-strategy, is the number the charter's
domain F ("exploitability") asks for and the project does not yet compute. VERIFICATION: inspected (arXiv
abstract).

**Wellman, M. P. (2006). Methods for empirical game-theoretic analysis. AAAI.** Established: estimate a game's
payoff matrix over a finite set of sampled strategies by simulation, then analyse it with game theory. Bearing:
the cross-tournament of every champion planned for experiment 7 is an empirical game; this paper is the
methodology, and the publication brief names Wellman's group as the closest match for that paper.
VERIFICATION: inspected (AAAI page).

**Jaderberg, M. and others (2017). Population based training of neural networks. arXiv:1711.09846.**
Established: a population of learners whose hyperparameters are mutated and whose weights are copied from
better members discovers schedules, not just settings. Bearing: the reward brief proposes PBT over reward
weights and the discount ([B], "Population-Based Training"); the charter's budget (two machine-hours for
pilots) rules it out for now. VERIFICATION: inspected (arXiv abstract).

**Jaderberg, M. and others (2019). Human-level performance in 3D multiplayer games with population-based
reinforcement learning. Science 364, 859 to 865.** Established: a population of agents trained concurrently in
Capture the Flag, with PBT over internal rewards, reaches human level from pixels. Bearing: the "internal
reward" learned per agent is a learned reward shaping; the alternative to the hand-swept reward terms of P4.
VERIFICATION: inspected (Semantic Scholar record with abstract).

**Vinyals, O. and others (2019). Grandmaster level in StarCraft II using multi-agent reinforcement learning.
Nature 575, 350 to 354.** Established: a league of main agents, main exploiters and league exploiters, started
from supervised imitation of human play and kept near it by a KL term, reaches grandmaster level. Bearing: two
things. The league is the template for experiment 7's opponent pools and for the exploiter idea in [C]. The KL
term to the supervised policy is the remedy for finding 1 at the largest scale it has been tried; P5 section 4.2
already cites this paper for the population result. VERIFICATION: inspected (Europe PMC abstract).

**Silver, D. and others (2018). A general reinforcement learning algorithm that masters chess, shogi, and Go
through self-play. Science 362, 1140 to 1144.** Established: self-play with search from random weights reaches
superhuman play in three perfect-information two-player games. Bearing: the reference point the publication
brief warns against imitating: the Hunger Games is a 24-player, partially observed, general-sum game, so
two-player zero-sum self-play results do not transfer and the league literature above is the right one.
VERIFICATION: inspected (Semantic Scholar record with abstract).

**Balduzzi, D., Garnelo, M., Bachrach, Y., Czarnecki, W. M., Perolat, J., Jaderberg, M. and Graepel, T. (2019).
Open-ended learning in symmetric zero-sum games. ICML; arXiv:1901.08106.** and **Czarnecki, W. M. and others
(2020). Real world games look like spinning tops. NeurIPS; arXiv:2004.09468.** Established: real games have a
transitive strength axis and a non-transitive cycle layer that is widest at intermediate strength; populations
must cover the cycles or self-play cycles; PSRO with rectified Nash does so. Bearing: the archetype result
(cowards can be hunted, brawlers cannot; P5 section 3.8) is one non-transitive triple (hider, hunter, brawler).
The spinning-top model predicts the cross-tournament will show cycles among the mid-strength champions and a
clear order only at the top; it is a falsifiable prediction for experiment 7. VERIFICATION: inspected (arXiv
abstracts).

**Balduzzi, D., Tuyls, K., Perolat, J. and Graepel, T. (2018). Re-evaluating evaluation. NeurIPS;
arXiv:1806.02643.** and **Omidshafiei, S. and others (2019). alpha-Rank: multi-agent evaluation by evolution.
Scientific Reports 9; arXiv:1903.01373.** Established: Nash averaging weights agents and tasks by a maximum-
entropy Nash equilibrium so redundant opponents do not inflate a ranking; alpha-rank ranks strategy profiles by
an evolutionary Markov chain in polynomial time for n-player general-sum games. Bearing: a cross-tournament of
champions against each other and against archetype fields (P5 section 5) needs a ranking that is not "wins
against the voting brain"; these two are the published candidates, alpha-rank being the one built for n-player
general-sum games like this one. VERIFICATION: inspected (arXiv abstracts).

**Gleave, A., Dennis, M., Wild, C., Kant, N., Levine, S. and Russell, S. (2020). Adversarial policies: attacking
deep reinforcement learning. ICLR; arXiv:1905.10615.** Established: a fixed victim policy can be beaten by an
opponent trained against it whose behaviour looks random, because the victim's observations of the opponent
are off-distribution. Bearing: the voting brain is a fixed opponent, so every learner that beats it may have
learned an exploit of its eight genes rather than general competence. The coward-field result (P5 section 3.8)
shows learners are sensitive to the field's policy. Exploitability of the voting brain by a learner, and of
each champion by a fresh learner, is the measurement that separates competence from exploit. VERIFICATION:
inspected (arXiv abstract).

**Gupta, J. K., Egorov, M. and Kochenderfer, M. J. (2017). Cooperative multi-agent control using deep
reinforcement learning. AAMAS workshops.** Established: parameter sharing across homogeneous agents with
agent-indexed observations as a scalable multi-agent training scheme. Bearing: the six-copy design (P1 section
2.2) is parameter sharing without agent indices; [C] calls it that. VERIFICATION: referenced (Semantic Scholar
record confirmed, no abstract).

**Terry, J. K., Grammel, N., Son, S., Black, B. and Agrawal, A. (2020). Revisiting parameter sharing in
multi-agent deep reinforcement learning. arXiv:2005.13625.** and **Christianos, F., Papoudakis, G., Rahman, A.
and Albrecht, S. V. (2021). Scaling multi-agent reinforcement learning with selective parameter sharing. ICML;
arXiv:2102.07475.** Established: full sharing forces one policy on every agent, and its benefit depends on the
environment; sharing among agents with similar roles and not across roles trains faster and ends higher.
Bearing: finding 9. These papers study cooperative teams; the project's copies compete with each other and kill
each other (P3 section 3.2), which neither paper covers. The copy-count experiment in [C] (one, three, six
copies at matched transitions) would be a contribution to this literature, not an application of it.
VERIFICATION: inspected (arXiv abstracts).

**Hernandez-Leal, P., Kaisers, M., Baarslag, T. and Munoz de Cote, E. (2017). A survey of learning in
multiagent environments: dealing with non-stationarity. arXiv:1707.09183.** Established: a taxonomy of how
learners handle other learners (ignore, forget, respond to target models, learn models, theory of mind).
Bearing: the project's one-learner-against-a-fixed-field design is stationary by construction (research guide,
"The opponent is fixed"); experiment 7 leaves that regime and the survey says what the learner then needs.
VERIFICATION: inspected (arXiv abstract).

**Leibo, J. Z., Zambaldi, V., Lanctot, M., Marecki, J. and Graepel, T. (2017). Multi-agent reinforcement
learning in sequential social dilemmas. AAMAS; arXiv:1702.03037.** Established: in a gathering game, conflict
emerges from resource scarcity and the agents' capacity to harm each other; aggression rises as resources fall.
Bearing: a prediction for the project. The reward brief and P5 section 4.2 both note copies crowding the same
water; this paper predicts aggression rising with scarcity, testable by sweeping water count and measuring
the attack share. VERIFICATION: inspected (arXiv abstract).

**Leibo, J. Z. and others (2021). Scalable evaluation of multi-agent reinforcement learning with Melting Pot.
ICML; arXiv:2107.06857.** Established: evaluate a trained population against held-out co-player policies it
never trained with, across 80 scenarios; training performance hides large gaps. Bearing: the template for the
charter's "generalisation to alternative opponent populations" (experiment 7): the archetype fields (P5 section
3.8) are the first two held-out co-player sets. VERIFICATION: inspected (arXiv abstract).

**Bansal, T., Pachocki, J., Sidor, S., Sutskever, I. and Mordatch, I. (2018). Emergent complexity via multi-agent
competition. ICLR; arXiv:1710.03748.**, **Baker, B. and others (2020). Emergent tool use from multi-agent
autocurricula. ICLR; arXiv:1909.07528.** and **Leibo, J. Z., Hughes, E., Lanctot, M. and Graepel, T. (2019).
Autocurricula and the emergence of innovation from social interaction. arXiv:1903.00742.** Established:
competition between learning agents produces a curriculum nobody designed, with successive phases of strategy
and counter-strategy. Bearing: by contrast, the project's curriculum is designed and its field is fixed, so no
autocurriculum can arise, which is one reason the behaviour kinds are few (three, P4 section 3.9). The
autocurriculum literature is the case for experiment 7 and for keeping the designed curriculum as the control.
VERIFICATION: inspected (arXiv abstracts).

## 8. Domain G. Generalisation and robustness

**Zhang, C., Vinyals, O., Munos, R. and Bengio, S. (2018). A study on overfitting in deep reinforcement
learning. arXiv:1804.06893.** and **Cobbe, K., Klimov, O., Hesse, C., Kim, T. and Schulman, J. (2019).
Quantifying generalization in reinforcement learning. ICML; arXiv:1812.02341.** Established: agents overfit to
the training seeds; the same agent can be optimal in training and fail on new levels; a held-out set of levels
is needed to measure generalisation, and regularisation helps. Bearing: the tournament seeds 50000 to 50074 have
been the selection set for every experiment since P1 (P1 section 2.5), and P5 section 4.3 admits the frontier's
eleven settings were chosen on seed-0 results. The 0.11 rotating validation seeds protect the promotion gate,
not the tournament. The charter's "the test panel is not tuned against" ("Standards") needs a fresh seed bank
that no selection has touched. VERIFICATION: inspected (arXiv abstracts).

**Cobbe, K., Hesse, C., Hilton, J. and Schulman, J. (2020). Leveraging procedural generation to benchmark
reinforcement learning. ICML; arXiv:1912.01588.** Established: sixteen procedurally generated environments;
diverse training distributions are essential; larger models generalise better. Bearing: the generalise lesson
samples five variants (P2 section 1.2), which is a narrow distribution; Procgen's lesson is that the number of
distinct training levels is the lever. The 128x64 network's poorer tournament (P2 section 3.11) runs against
Procgen's size finding, consistent with the publication brief's point that the large network may be
undertrained rather than worse. VERIFICATION: inspected (arXiv abstract).

**Justesen, N., Torrado, R. R., Bontrager, P., Khalifa, A., Togelius, J. and Risi, S. (2018). Illuminating
generalization in deep reinforcement learning through procedural level generation. arXiv:1806.10729.**
Established: training on procedurally generated levels generalises to new and to human-designed levels;
difficulty adjustment speeds learning. Bearing: the arena generator (Perlin terrain, layouts, presets) is a
procedural level generator already; held-out map families are the generalisation lane's cheapest arm (roadmap
v0.19.x). VERIFICATION: inspected (arXiv abstract).

**Kirk, R., Zhang, A., Grefenstette, E. and Rocktäschel, T. (2023). A survey of zero-shot generalisation in deep
reinforcement learning. JAIR; arXiv:2111.09794.** Established: a taxonomy of generalisation settings
(in-distribution, out-of-distribution, by state, observation, dynamics, reward) and of methods. Bearing: the
charter's domain G lists seeds, arenas, rules and opponents; the survey's taxonomy is the vocabulary to state
which kind each experiment tests. VERIFICATION: inspected (arXiv abstract).

## 9. Domain H. Emergent behaviour and its measurement

The project's instrument is the behaviour vector (attack and flee shares by field size, attack against flee by
health, first attack, distance kept, draws, placement, deaths by cause; P3 section 2.4, P4 section 2.5). In the
literature this is a hand-designed behaviour characterisation (Mouret and Clune; Pugh, Soros and Stanley,
section 6.4). The works below add measures the vector lacks.

**Eysenbach, B., Gupta, A., Ibarz, J. and Levine, S. (2019). Diversity is all you need: learning skills without a
reward function. ICLR; arXiv:1802.06070.** Established: maximising the mutual information between a skill
variable and the states visited yields distinguishable skills without reward. Bearing: the mutual information
between a policy's identity and the states it visits is a diversity measure for a set of champions, computable
from replays; it would give the "strategy diversity" number paper 2 of the publication brief needs.
VERIFICATION: inspected (arXiv abstract).

**Jaques, N. and others (2019). Social influence as intrinsic motivation for multi-agent deep reinforcement
learning. ICML; arXiv:1810.08647.** Established: causal influence of one agent's action on another's, computed
counterfactually, equals the mutual information between their actions and can be used as a reward. Bearing:
the project measures what a tribute does, not what it does to others; counterfactual influence (replay the
tick with the learner's action swapped) is computable in a deterministic simulator and would measure whether a
hunter changes the field's behaviour or only its own. VERIFICATION: inspected (arXiv abstract).

**Klyubin, A. S., Polani, D. and Nehaniv, C. L. (2005). Empowerment: a universal agent-centric measure of
control. IEEE CEC.** and **Salge, C., Glackin, C. and Polani, D. (2014). Empowerment: an introduction. In
Guided Self-Organization: Inception; arXiv:1310.1863.** Established: empowerment is the channel capacity from
an agent's actions to its future sensors, a reward-free measure of how much control a state affords. Bearing:
a hider's states should have low empowerment (few actions change anything) and a Career's high; it is the
information-theoretic descriptor the charter's domain H asks for, and it needs only the simulator and the
perception. VERIFICATION: Klyubin referenced (Semantic Scholar record, no abstract); Salge inspected (arXiv
abstract).

**Lehman, J. and others (2020). The surprising creativity of digital evolution. Artificial Life 26(2);
arXiv:1803.03453.** Established: a collection of cases where evolving systems satisfied the letter of a fitness
function by an unintended route. Bearing: the hunting lesson passed by copies killing each other (P3 section
3.2) is an entry for this collection; the paper is the right citation when the project writes that episode up
as specification gaming. VERIFICATION: inspected (arXiv abstract).

## 10. Domain I. Memory, partial observability and world models

The charter defers this lane until "the observation space's information limits are established" (domain I;
roadmap v0.21.x). The literature says how to establish them.

**Kaelbling, L. P., Littman, M. L. and Cassandra, A. R. (1998). Planning and acting in partially observable
stochastic domains. Artificial Intelligence 101, 99 to 134.** Established: the POMDP formalism and belief-state
planning. Bearing: a tribute sees the nearest water, food, weapon and enemy and a count of who is left (P1
section 2.1), not the arena; the decision problem is a POMDP and a memoryless policy is the project's standing
approximation. VERIFICATION: referenced (CrossRef record confirmed, no abstract).

**Hausknecht, M. and Stone, P. (2015). Deep recurrent Q-learning for partially observable MDPs. AAAI fall
symposium; arXiv:1507.06527.** Established: adding an LSTM lets a value network integrate observations over
time and tolerate flickering inputs. Bearing: the first memory architecture to try. VERIFICATION: inspected
(arXiv abstract).

**Ni, T., Eysenbach, B. and Salakhutdinov, R. (2022). Recurrent model-free RL can be a strong baseline for many
POMDPs. ICML; arXiv:2110.05038.** Established: a well-tuned recurrent PPO or SAC matches or beats specialised
POMDP methods on 18 of 21 tasks. Bearing: the baseline the memory lane should start from, and the paper's
measure of the information limit, the gap between a memoryless and a recurrent policy on the same task, is the
test the charter asks for before claims about planning. VERIFICATION: inspected (arXiv abstract).

**Ha, D. and Schmidhuber, J. (2018). World models. NeurIPS; arXiv:1803.10122.** and **Hafner, D., Lillicrap, T.,
Ba, J. and Norouzi, M. (2020). Dream to control: learning behaviors by latent imagination. ICLR;
arXiv:1912.01603.** Established: a learned latent dynamics model trained from experience, and a policy trained
inside it, is sample-efficient and can transfer. Bearing: the simulator is cheap and deterministic from its
seed, so a learned world model buys little sample efficiency here; its use would be as a measurement of what is
predictable from the perception, which is another route to the information limit. VERIFICATION: inspected
(arXiv abstracts).

## 11. Domain J. Open-ended learning and artificial life

**Stanley, K. O., Lehman, J. and Soros, L. (2017). Open-endedness: the last grand challenge you've never heard
of. O'Reilly Radar.** Established: open-endedness as unbounded production of novelty, with biological evolution
as the one known run. Bearing: the charter's objective sentence ("the program does not end when...") is this
stance; the article's warning is that nobody has built such a system. VERIFICATION: inspected (article).

**Hughes, E. and others (2024). Open-endedness is essential for artificial superhuman intelligence. ICML
position paper; arXiv:2406.04268.** Established: a definition of open-endedness through novelty and
learnability to an observer. Bearing: the charter asks for measurable definitions before claims (domain J);
this is the most recent formal one. VERIFICATION: inspected (arXiv abstract).

**Wang, R., Lehman, J., Clune, J. and Stanley, K. O. (2019). Paired open-ended trailblazer (POET).
arXiv:1901.01753.** Established: co-generate environments and agents, transferring agents between environments,
to produce challenges direct optimisation cannot solve. Bearing: the Gamemaker-as-generator idea from the
reward brief, in its evolutionary form; the arena generator and the config system are the pieces. Roadmap
v0.22.x and after. VERIFICATION: inspected (arXiv abstract).

**Ofria, C. and Wilke, C. O. (2004). Avida: a software platform for research in computational evolutionary
biology. Artificial Life 10(2), 191 to 229.** Established: a digital-evolution platform with experimental
controls and measurement for self-replicating programs. Bearing: the model of what the charter calls a
"computational research laboratory": instrumentation first, claims later. VERIFICATION: inspected (CrossRef
abstract).

**Bedau, M. A., Snyder, E. and Packard, N. H. (1998). A classification of long-term evolutionary dynamics.
Artificial Life VI, 228 to 237.** Established: evolutionary activity statistics (cumulative adaptive activity,
component diversity) that classify a system's dynamics as bounded or unbounded; the fossil record passes,
artificial systems of the time did not. Bearing: the measurable definition of "open-ended" the charter asks
for, applicable to a champion archive or a league once experiment 7 produces one. VERIFICATION: referenced
(search-engine summaries; the paper was not fetched).

**Ray, T. S. (1991). An approach to the synthesis of life. Artificial Life II.** Tierra. VERIFICATION:
unverified.

## 12. Domain K. Interdisciplinary connections that yield falsifiable questions

**Maynard Smith, J. and Price, G. R. (1973). The logic of animal conflict. Nature 246, 15 to 18.** Established:
the hawk-dove game and the evolutionarily stable strategy; a population of pure hawks is not stable when
fighting is costly, so a mixed strategy or a mix of types persists. Bearing: the reward brief's observation that
Careers (hawks) create a niche for hiders (doves) and vice versa ([B], "Train heterogeneous personalities") is
this model. Falsifiable here: in a field whose aggression gene is drawn from a distribution, the win rate of a
hider champion should fall as the field's hawk share rises past the ESS mix, because hawks kill each other
less often than they kill doves. The archetype fields (P5 section 3.8) are the two pure populations.
VERIFICATION: referenced (CrossRef record confirmed, no abstract).

**Axelrod, R. and Hamilton, W. D. (1981). The evolution of cooperation. Science 211, 1390 to 1396.**
Established: reciprocity can establish and sustain cooperation in repeated prisoner's dilemmas. Bearing: the
simulator has no alliance mechanic and the publication brief advises against adding one yet; the reward brief
notes alliances were decisive in the fiction. This is the literature that would make an alliance mechanic a
testable question rather than a feature. VERIFICATION: inspected (Europe PMC abstract).

**Hamilton, W. D. (1971). Geometry for the selfish herd. Journal of Theoretical Biology 31, 295 to 311.**
Established: under predation, individuals that move toward neighbours reduce their own risk, so aggregation
emerges from selfish motives. Bearing: two of the four 64-game champions "stay near the field and rarely
attack" (P5 section 6). The selfish-herd model predicts that a tribute's risk of being attacked falls with the
number of nearer tributes between it and the attacker, which the replay data can test directly, and that the
behaviour should appear more under archer fields than under fist fields. VERIFICATION: referenced (Semantic
Scholar record confirmed, no abstract).

**Fretwell, S. D. and Lucas, H. L. (1969). On territorial behavior and other factors influencing habitat
distribution in birds. Acta Biotheoretica 19, 16 to 36.** Established: the ideal free distribution: competitors
spread over patches so that each patch's per-capita yield is equal. Bearing: P5 section 4.2 explains the weak
six-copy team by "six identical policies crowd the same water". The ideal free distribution predicts how many
copies a water patch should carry; a count of copies per patch against patch size would say whether the
copies crowd (a parameter-sharing artefact) or distribute (a learned response). VERIFICATION: referenced
(Semantic Scholar record confirmed, no abstract).

**Amengual, P. and Toral, R. (2006). Truels, or the survival of the weakest. Computing in Science and
Engineering 8(5); arXiv:math/0606181.** and **Kilgour, D. M. and Brams, S. J. (1997). The truel. Mathematics
Magazine 70(5), 315 to 326.** Established: in three-way and n-way duels the best shot is not the most likely
survivor, because the others target it; the effect grows with the number of players, and with some firing rules
nobody wants to shoot first. Bearing: the most direct game-theoretic account of the project's hider. P4 section
3.3 says cold REINFORCE's 17 wins "are games in which the voting brains killed each other"; the truel
literature says that is the equilibrium outcome for a weak player among strong ones that target each other.
Falsifiable: a hider champion's win rate should rise with the field's mutual kill rate and fall when the field
is made to ignore each other (the passive archetype), independent of the hider's own skill. VERIFICATION:
Amengual and Toral inspected (arXiv abstract); Kilgour and Brams referenced (search summary).

**Holland, J. H. (1992). Complex adaptive systems. Daedalus 121(1), 17 to 30.** The framing of agents, rules
and emergent aggregate behaviour. VERIFICATION: unverified. **Tullock, G. (1980). Efficient rent seeking. In
Toward a Theory of the Rent-Seeking Society.** The contest success function the publication brief's paper 3
would build on; the brief cites an unnamed recent contest-theory review. VERIFICATION: unverified.
**Lotka, A. J. (1925) and Volterra, V. (1926).** Predator-prey cycles; the ecological model for hunter and hider
population shares. VERIFICATION: unverified.

## 13. Established baselines the project should compare against

Each baseline is named with the finding it would calibrate and the work it comes from.

1. **A tuned recurrent or feedforward PPO with the standard code-level set** (Engstrom; Andrychowicz): value
   clipping, advantage normalisation, orthogonal initialisation, linear learning-rate anneal, run once at the
   64-game batch on the fixed lessons, so the project knows how much of its PPO behaviour is implementation.
2. **Warm start with a teacher anchor** (Rajeswaran; Schmitt; Vinyals): PPO from the imitation champion with a
   KL or cross-entropy term to the teacher, annealed. This is the missing arm behind finding 1; without it the
   claim that "PPO erases the warm start" is a claim about unanchored fine-tuning only.
3. **DAgger imitation** (Ross, Gordon and Bagnell): the imitation control relabelled on its own states. The
   control is at chance in the solo tournament (P5 section 3.2) and P5 section 4.3 asks for a stronger one.
4. **Evolution strategies with common random numbers** (Salimans) and **a GA with a population in the hundreds**
   (Such): before "evolution is the wrong tool" stands, the evolutionary side needs a method the literature
   expects to work at this weight count.
5. **Novelty search on the behaviour vector** (Lehman and Stanley): separates deceptive fitness from search-space
   size as the explanation of the GA's failure to drink.
6. **NEAT with working speciation** (Stanley and Miikkulainen): the project has not yet run NEAT as published;
   P4 section 3.6 names the defect.
7. **A random policy and a seeded random policy** (already in the golden baseline, release report section 03
   S): the chance line every solo and population rate is read against (P5 section 1.2).
8. **A fictitious-self-play opponent pool** (Heinrich; [C] block C): the first self-play baseline for experiment
   7, against the fixed voting field as the control.
9. **Nash averaging or alpha-rank** (Balduzzi 2018; Omidshafiei) as the ranking for the cross-tournament, with
   the plain win count against the voting brain reported beside it.
10. **Recurrent PPO** (Ni) against the memoryless policy on identical lessons, as the measurement of the
    observation space's information limit the charter requires before the memory lane opens.

## 14. Methodological improvements the literature suggests for the next experiments

For experiment 6 (6A target-KL, 6B schedules, 6C promotion reset, 6D interactions, 6E batches; release report
section 13; [RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md) 2026-12-07):

1. **Seed count from pilot variance, with the run as the unit** (Colas 2018 and 2019; Agarwal). The pilot's
   four arms at seed 16 give one run per arm; the variance estimate has to come from the batch64 cells at four
   seeds (P5 section 6: 11, 9, 5, 12 of 75). Report interquartile means and bootstrap intervals over seeds, not
   Wilson intervals over pooled games.
2. **Paired comparisons on common seeds** (Salimans's common random numbers; the publication brief's
   "common-random-number evaluation"). The tournament already plays the same 75 seeds for every champion; the
   test should be paired (McNemar on per-seed outcomes, or a paired bootstrap), not Fisher on pooled counts.
3. **A fresh held-out seed bank** (Zhang; Cobbe 2019) that no setting was ever chosen on, kept apart from
   50000 to 50074, which has served as the selection set since P1.
4. **6A: report the KL estimator and its variance** (Schulman 2020 blog, referenced) and add the
   teacher-anchored arm (baseline 2) so target-KL against the old policy and KL against the teacher are
   distinguished.
5. **6E: measure the gradient noise scale per lesson** (McCandlish) so the 64-against-128 comparison predicts
   the critical batch instead of sampling two points, and report updates and wall clock (Shallue).
6. **6C: cite and match the reset literature** (Nikishin; Igl): reset the last layers or distil into a fresh
   network at promotion; log activation sparsity (Abbas) so plasticity loss can be told from un-sharpening.
7. **Anytime-valid confirmation** (Howard) in place of the alpha-spending batch sequence, as the roadmap plans
   for v0.13.x, with Lan and DeMets cited for what 0.11 already does.

For the curriculum lane and experiment 7:

8. **A learning-progress patience** (Matiisen; Graves): fire the patience on a flat validation slope, not on an
   iteration count, and send learners back to slipping lessons.
9. **A reverse curriculum for beat 1** (Florensa), the lesson where the cold learner's wall is (P5 section
   3.3).
10. **Retention as backward transfer** (Lopez-Paz and Ranzato) measured with the promotion measure, as P4
    section 4.2 asks.
11. **Held-out co-players** (Leibo 2021) and **exploiter training** (Gleave; Vinyals) so "beats the voting
    brain" is separated from "exploits the voting brain".
12. **A fixed behaviour characterisation and a MAP-Elites grid** (Mouret and Clune; Pugh) declared before the
    cross-tournament, so archetypes are cells in a declared space, not names given afterwards.

## 15. The gaps the project is placed to fill

These are questions the inspected literature does not answer and this codebase can.

1. **Hand-designed skill curricula with statistical promotion gates.** The automatic-curriculum literature
   (Portelas; Graves; Matiisen) studies who picks the task; the promotion ledger (P5 section 3.3) studies how
   often a gate is passed by luck. No inspected work reports expected lucky promotions per lesson or treats the
   gate as a sequential test. The 0.10 and 0.11 rules are a contribution if written up against Armitage and
   Lan-DeMets.
2. **Function-preserving growth inside an RL curriculum, with the morph's KL and a retention matrix logged.**
   Net2Net and GradMax report supervised accuracy; the project's 24 widenings with KL under 1e-6 and retention
   replays (P4 sections 3.4 and 4.2) are, as far as this review found, the only such record in an RL
   curriculum. Adding the GradMax control makes it a paper.
3. **The discount-lambda hump measured with behaviour.** GAE's bias-variance trade is known; a non-monotone win
   rate in the discount whose peak depends on lambda, with the behaviour vector showing the longer horizon
   makes a longer-lived hider, not a fighter (P4 section 3.7), is a worked example the literature lacks for a
   multi-agent survival game.
4. **Competitive parameter sharing.** Terry and Christianos cover cooperative teams; six copies of one policy
   that compete and kill each other, against one copy in many arenas at matched transitions ([C] blocks A and
   B), is unstudied.
5. **The survivor equilibrium in n-player elimination contests with learning agents.** The truel literature is
   analytic and small (three to a handful of players); a 24-player contest where a learner finds the
   "survival of the weakest" strategy and the Gamemaker's circle breaks it (P4 section 3.8, the only lever that
   did) is new ground for both game theory and RL.
6. **Negative results on NEAT in a fractured 50-by-16 interface.** Kohl and Miikkulainen diagnosed fracture on
   small benchmarks; a documented failure of plain, interface-grown and cascade NEAT over 24,450 generations with
   speciation collapse named as the confound (P4 section 3.6) is a usable negative result once speciation is
   fixed and the comparison rerun.
7. **The Gamemaker as a contest designer.** The reward brief's and the publication brief's framing (tribute
   utility against designer utility; circle speed, feasts, sponsors as mechanisms) is contest theory with
   boundedly rational learned agents. The simulator has the levers (`quiet_days_before_intervention`,
   `intervention_days`, the circle; publication brief, "Econ Study A"); the four Gamemaker cells of P4 section
   3.8 are the only data so far, and they are one seed.

## 16. Tally of verification tags

Counted over the entries above by a script that reads every `VERIFICATION:` clause in this file; a joint entry
whose single tag covers several works (for example Glorot and He, or Bansal, Baker and Leibo) counts once per
work.

| Tag | Works |
| --- | --- |
| inspected | 103 |
| referenced | 17 |
| unverified | 7 |
| total | 127 |

The seventeen referenced works are Williams 1992, Schulman's 2020 KL note, Armitage 1969, Wilson 1927, Bengio
2009, Ng 1999, Devlin and Kudenko 2012, Sutton and Barto 2018, Stanley and others 2019, Gupta 2017, Klyubin
2005, Kaelbling 1998, Bedau 1998, Maynard Smith and Price 1973, Hamilton 1971, Fretwell and Lucas 1969, and
Kilgour and Brams 1997; for fifteen of them a bibliographic record was confirmed and only the abstract was
withheld. The seven unverified works are Fisher 1935, Wald 1945, Randløv and Alstrøm 1998, Ray 1991, Holland
1992, Tullock 1980, and Lotka 1925 with Volterra 1926.
