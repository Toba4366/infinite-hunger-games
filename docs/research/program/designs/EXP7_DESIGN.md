# Experiment 7 design: copy counts, self-play compositions, opponent populations and the cross-tournament

Status: **draft for independent design review**. Evidence grade: design. Written 2026-12-07 against main at 02d787b (release 0.12.1)
while experiment 6A runs. Nothing here has been run. The design follows the standards fixed in
[EXP6_DESIGN.md](EXP6_DESIGN.md) sections 1.2 to 1.7 (the run as the unit, pairing by seed, censoring at the cap,
bootstrap over runs, Holm within a stage, a held-out panel no setting is tuned against) and the charter
([../RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md), Standards). It reads the copy-count brief in the repository
root (`infinite hunger games & more - How good is one tribute controlled by this policy when dropped into a
Hunger Games.md`, git-ignored) as the source of the questions and of blocks A to D, and it departs from the brief
where the finished data or the runner's shape require it; every departure is named.

Two things about the ground this design stands on. First, every number in it that is a variance comes from
`docs/results/frontier/cells_frontier.csv` (132 rows, 44 cells by three learners) and
`docs/results/batch64/cells_batch64.csv` (four rows), recomputed for this page with pandas; the arithmetic is in
section 3.6. Second, the runner has today no opponent pool, no checkpoint league, no cross-tournament script and no
per-game outcome file: `_play_tournament` in `hunger_games/research/comparison.py` (line 729) plays one
`LearnerSpec` with `learners` copies against a field built uniformly from `config.brain_name` (`play_rl_episode`,
`hunger_games/training/reinforce.py` lines 262 to 312: every non-learner slot calls `create_brain` with the one
`voting_genes` and the one `block_program`), and `summarise_tournament` (line 187) keeps means only.
`experiments/tournament_from_champions.py` replays one run folder's champions against voters; it is not a
cross-tournament. Section 6 lists what has to be built, and section 7 what must wait for experiment 6.

## 1. The questions

### 1.1 Existing registry entries this experiment serves

| RQ | Question (abridged) | Status today | What experiment 7 does with it |
| --- | --- | --- | --- |
| RQ-015 | What do six identical copies do to the objective and the sample count; is a six-copy win rate one tribute's skill | deferred | stages 7A and 7B measure it (copy count at equal learner episodes and equal wall clock; within-game correlation) |
| RQ-059 | Do six copies of a solo-trained champion beat the voting brain | not_supported (F-063) | the team tournament of 7D at the fixed-field chance line |
| RQ-049 | Does the field's temperament change what is learned | awaiting_confirmation (F-064, one seed) | the archetype arm of 7C at eight seeds and the held-out archetype fields of 7E |
| RQ-050 | How do the champions of different blocks rank; are the 64-game champions a new kind | proposed (H-071) | the cross-tournament of 7D |
| RQ-013, RQ-058 | Is any learner stronger than an equal voter; is a stronger control needed | inconclusive, proposed | 7D gives a league ranking in which the imitation control and the tuned voting brain are members |
| RQ-054 | Is the unit the run or the game | proposed (TD-036) | every analysis here is at the run level; the per-game outcome file (section 6, P2) lets the frontier be reanalysed |

### 1.2 New questions proposed for the registry

Fields follow `RESEARCH_QUESTIONS.yaml`; question ids continue after the registry's RQ-060, hypothesis ids after H-088 (H-083 to H-088 are held by the retrospective analyses, `../analyses/RETRO_LEARNING_DYNAMICS.md` and `../analyses/RETRO_BEHAVIOUR.md`). Dates and artefacts
are to be filled when the runs exist.

```yaml
- id: RQ-061
  question: At an equal budget of learner episodes, does the number of current-policy copies per game (1, 3, 6) change the standardised solo win rate, the ladder climb and the time to the criterion of cold PPO?
  motivation: The copy-count brief's block A; RQ-015 was deferred because 0.10.0 changed the design before the measurement was taken.
  significance: Decides whether six-copy training (experiments 1 to 4) was a sample-efficiency gain or a different objective; fixes the training distribution for every later domain.
  theoretical_background: K copies of one policy in one game give K correlated trajectories, change the field the policy faces, let copies kill copies (the +1 kill and -3 death land on the same network), and inflate any-copy win statistics by K. Parameter sharing helps in cooperative teams (Terry 2020, Christianos 2021); competing copies are unstudied (LITERATURE_REVIEW.md 15.4).
  literature: LITERATURE_REVIEW.md section 7 (Gupta 2017, Terry 2020, Christianos 2021, Leibo 2017)
  related_experiments: [EXP-7A, EXP-7B]
  hypotheses: [H-089, H-090]
  alternative_hypotheses: [the copies help by acting as hard self-play (the brief's own alternative); the difference is a batch-size effect because games per update change with K]
  existing_evidence: [F-063, F-065, docs/results/frontier/README.md (population tournament, documented under a 6-in-29 line but played at 6 in 24; erratum pending, section 2.1)]
  evidence_gaps: [no within-game correlation has been measured; no learner-transition counter exists]
  proposed_designs: [EXP7_DESIGN.md stage 7A]
  independent_variables: [copies per game K in 1, 3, 6, field held at 24]
  dependent_variables: [standardised solo wins on the held-out bank, iterations and episodes to the criterion, ladder climb, team wins at K]
  controls_and_confounders: [games per update is 64/K so the per-update game count is confounded with K by design; lower lessons' field sizes change with K; validation held solo]
  statistics: run-level Welch and paired-by-seed bootstrap, Holm over two contrasts; Kaplan-Meier on time to criterion
  engineering_prerequisites: [P2 per-game outcomes, P4 copy and field options, P5 transition counter]
  compute: about 33 h at eight seeds (section 5)
  depends_on: [RQ-048 for the control's batch size]
  priority: 1
  status: designed
  domain: F
  audit_category: proposed_untested

- id: RQ-062
  question: At equal wall clock, which copy count buys the most competence for cold PPO?
  motivation: The brief asks for the comparison repeated under a fixed wall-clock budget, because games with six copies yield six episodes for one game's cost.
  significance: Computational efficiency is a different question from sample efficiency; the charter asks for both bases when they answer different questions.
  theoretical_background: A 64-game iteration costs 0.66 s + 0.058 s a game at six workers (COMPUTE_BUDGET.md section 1), so eleven games cost 1.3 s against 4.4 s; six copies get about 3.4 times the updates in the same hours.
  literature: LITERATURE_REVIEW.md section 3 (Shallue 2019 on updates against wall clock)
  related_experiments: [EXP-7A]
  hypotheses: [H-091]
  alternative_hypotheses: [more updates of correlated data overfit the current opponents and the wall-clock advantage does not reach the tournament]
  existing_evidence: [docs/results/batch_size/README.md (equal wall clock, one seed, batch size), F-017]
  evidence_gaps: [none measured at K above 1 under the 0.10 rules]
  proposed_designs: [EXP7_DESIGN.md stage 7A, wall-clock arm]
  independent_variables: [K in 3, 6 at the control's wall clock]
  dependent_variables: [as RQ-061]
  controls_and_confounders: [the machine's speed on the day; the launch-day profiler figure is recorded]
  statistics: as RQ-061, screening grade at five seeds
  engineering_prerequisites: [P4]
  compute: about 45 h at five seeds
  depends_on: [RQ-061]
  priority: 2
  status: designed
  domain: F
  audit_category: proposed_untested

- id: RQ-063
  question: If six copies in one arena learn worse than one copy in six arenas at equal episodes, is the mechanism fratricide, resource competition, or correlated experience (a low effective sample count)?
  motivation: The brief's block B and its gradient-cosine diagnostic.
  significance: Separates sample reuse, correlation, self-play and deployment shift, which the six-copy design entangled.
  theoretical_background: With N games of m copies and within-game correlation rho, the effective count is Nm / (1 + (m - 1) rho) (the brief, clustered sampling); the policy gradient of two copies in similar states with opposite outcomes conflicts (GradPS, the brief).
  literature: LITERATURE_REVIEW.md section 7 (Leibo 2017 on scarcity and aggression)
  related_experiments: [EXP-7B]
  hypotheses: [H-092, H-093]
  alternative_hypotheses: [no deficit exists at equal episodes and the question is moot]
  existing_evidence: [the `copy_kills` field of IterationStats (hunger_games/training/common.py line 107) is printed but no run page tabulates it]
  evidence_gaps: [no per-game record of copy kills, encounters or nearest-copy distance; no per-trajectory gradients]
  proposed_designs: [EXP7_DESIGN.md stage 7B]
  independent_variables: [friendly fire on or off at K 6; K from 7A]
  dependent_variables: [solo wins, copy kills a game, within-game ICC of survival and return, gradient cosine within against between games]
  controls_and_confounders: [no-friendly-fire is a diagnostic condition and never a training default]
  statistics: ICC with a bootstrap over runs; paired cosine comparison
  engineering_prerequisites: [P2, P23 copy-aware telemetry, P4 friendly-fire flag, P7 gradient logging (optional)]
  compute: about 15 h
  depends_on: [RQ-061]
  priority: 2
  status: designed
  domain: F
  audit_category: proposed_untested

- id: RQ-064
  question: Does one learner per arena trained against a field that includes frozen recent checkpoints, a historical league, or block-program archetypes reach a higher standardised solo win rate than one trained against 23 voting brains?
  motivation: The brief's block C and its league proposal; the autocurriculum literature's case for a changing field.
  significance: Opens the opponent-pool programme that domains G and J build on.
  theoretical_background: Fictitious self-play (Heinrich 2015), PSRO (Lanctot 2017) and the AlphaStar league (Vinyals 2019) train against past or diverse strategies to avoid cycling against the current self; the voting brain is a fixed field that a learner may exploit rather than beat (Gleave 2020).
  literature: LITERATURE_REVIEW.md section 7
  related_experiments: [EXP-7C]
  hypotheses: [H-094, H-095, H-096]
  alternative_hypotheses: [a mixed field is harder and slows the ladder without raising the final rate; the gain appears only against held-out co-players (RQ-065), not against voters]
  existing_evidence: [F-064 (cowards can be hunted, brawlers cannot), one seed]
  evidence_gaps: [no pool exists]
  proposed_designs: [EXP7_DESIGN.md stage 7C]
  independent_variables: [pool composition: 23 voters; 18 voters + 5 recent checkpoints; 18 + 5 league; 18 + 5 archetypes]
  dependent_variables: [standardised solo wins, ladder, time to criterion, held-out co-player wins]
  controls_and_confounders: [the criterion and validation stay against 23 voters for every arm so the bar does not move with the field; frozen opponents play greedy]
  statistics: run-level, Holm over three contrasts
  engineering_prerequisites: [P1 opponent pool, P6 checkpoints, P2]
  compute: about 120 h at eight seeds, 74 h at five (both with the 10 percent surcharge for five neural opponents)
  depends_on: [RQ-061]
  priority: 1
  status: designed
  domain: F
  audit_category: proposed_untested

- id: RQ-065
  question: Do champions trained against an opponent pool generalise better than voter-trained champions to co-player fields they never met (cowards, brawlers, tuned voters, league members outside their pool)?
  motivation: The charter's domain G names opponents as a held-out axis; Melting Pot (Leibo 2021) is the template.
  significance: Separates "beats the voting brain" from "plays the Hunger Games".
  theoretical_background: A policy trained against one fixed opponent can be an exploit of that opponent (Gleave 2020); performance against held-out co-players measures what survives the field change.
  literature: LITERATURE_REVIEW.md sections 7 and 8
  related_experiments: [EXP-7E]
  hypotheses: [H-097]
  alternative_hypotheses: [every champion collapses against brawlers (F-064) and the fields do not discriminate]
  existing_evidence: [F-064]
  evidence_gaps: [no champion has been played against a field other than the one it trained against]
  proposed_designs: [EXP7_DESIGN.md stage 7E]
  independent_variables: [training arm (from 7A and 7C); held-out field]
  dependent_variables: [solo wins per field; the in-distribution to out-of-distribution drop]
  controls_and_confounders: [the archetype arm of 7C sees cowards and brawlers in training, so its held-out field is the tuned voter only]
  statistics: run-level drop per arm with a bootstrap interval; mixed-effects on run by field as a check
  engineering_prerequisites: [P3 cross-tournament, P8 held-out bank]
  compute: about 3 h, tournaments only
  depends_on: [RQ-064]
  priority: 2
  status: designed
  domain: G
  audit_category: proposed_untested

- id: RQ-066
  question: Is the empirical game among the saved champions transitive (one strength axis) or does it carry cycles, and where do the 64-game champions and the archetype champion sit?
  motivation: RQ-050 asks for the ranking; the spinning-top model (Czarnecki 2020) predicts cycles at intermediate strength.
  significance: A ranking against the voting brain alone cannot show either.
  theoretical_background: Empirical game-theoretic analysis (Wellman 2006); alpha-rank for n-player general-sum games (Omidshafiei 2019); Nash averaging against redundant opponents (Balduzzi 2018).
  literature: LITERATURE_REVIEW.md section 7
  related_experiments: [EXP-7D]
  hypotheses: [H-098, H-071]
  alternative_hypotheses: [the champions are too close to chance for any structure to show at 75 games a pairing]
  existing_evidence: [docs/results/batch64/README.md "How they play"; F-052; F-070]
  evidence_gaps: [no cross-play game has been played]
  proposed_designs: [EXP7_DESIGN.md stage 7D]
  independent_variables: [champion pairing]
  dependent_variables: [pairwise outlast probability; alpha-rank mass; mean finishing rank]
  controls_and_confounders: [one copy of each evaluated policy per game; the panel excludes the evaluated champion]
  statistics: paired by seed (sign test on who outlasts whom); bootstrap over seeds of the ranking
  engineering_prerequisites: [P3]
  compute: about 3 to 6 h
  depends_on: []
  priority: 1
  status: designed
  domain: F
  audit_category: proposed_untested

- id: RQ-067
  question: How much of a champion's solo win rate does a fresh learner trained against it remove (exploitability), and does pool training reduce the loss?
  motivation: Gleave 2020; LITERATURE_REVIEW.md item 14.11.
  significance: The measurement that separates competence from an exploit of the voting brain's eight genes.
  theoretical_background: An adversarial policy trained against a fixed victim finds off-distribution observations the victim mishandles; the victim's loss is a lower bound on its exploitability.
  literature: LITERATURE_REVIEW.md section 7 (Gleave 2020; Lanctot 2017 for exploitability as the PSRO measurable)
  related_experiments: [EXP-7F]
  hypotheses: [H-099]
  alternative_hypotheses: [a cold learner cannot learn to target one tribute in 3,150 iterations and the measurement is censored]
  existing_evidence: []
  evidence_gaps: [everything]
  proposed_designs: [EXP7_DESIGN.md stage 7F (optional, pilot grade)]
  independent_variables: [victim champion (two); exploiter seed (two)]
  dependent_variables: [victim's solo wins with the exploiter in the field against without]
  controls_and_confounders: [the exploiter's reward is the project's default; a targeted reward is a reward-design question for domain D]
  statistics: paired by seed, descriptive at four cells
  engineering_prerequisites: [P1 (a frozen champion as a pool member)]
  compute: about 18 h
  depends_on: [RQ-064]
  priority: 3
  status: proposed
  domain: G
  audit_category: proposed_untested
```

## 2. What every stage shares

### 2.1 The three measures and their three chance rates

The brief's central point, and the charter's domain F, is that three different things have been called "win rate".
This design names them and never pools them.

| Measure | Definition | Game | Chance rate under equal strength | What it measures |
| --- | --- | --- | --- | --- |
| Standardised solo win rate | wins / games with one copy of the policy among 23 voting brains | 24 tributes | 1/24 = 0.0417 (3.1 of 75) | one tribute's competence; the primary competitive outcome of every stage |
| Individual win rate at K | wins by any single copy / (games x K) in a game with K copies | 24 tributes (field held) | 1/24 | the same tribute's competence in the game it was trained in, not in the deployment game |
| Team capture rate at K | games where any copy won / games | 24 tributes (field held) | K/24: 0.125 at 3, 0.25 at 6 | a K-entry shared-policy team's result; the "population win rate" of experiments 1 to 4 and of the 5b population tournament, which were played in the same 24-tribute field (six copies among 18 voters, 6/24 = 0.25) although their pages document a 23 + K field (6/29 = 0.207) |

Two facts tie them together. Wins are exclusive, so in a K-copy game the team capture rate is exactly K times the
mean individual win rate; the team rate adds no information about winning beyond the individual rate, it only has a
different chance line. And the individual rate at K is not the standardised solo rate: the game is different (fewer
voters, K - 1 copies that eat, drink, arm and kill), which is the whole reason stage 7A exists. Survival and kills do
not share the exclusivity, so for them the copies' outcomes within a game are positively dependent (one map, one
policy) and the per-copy mean has an effective count of K x games / (1 + (K - 1) rho); rho is measured in 7B from the
per-game outcome file.

The design holds the field at 24 tributes wherever K varies (23, 21 and 18 voters for K of 1, 3 and 6), as the
brief asks, so that chance is 1/24 for every individual and K/24 for every team. The evaluation field is already
held: `_play_tournament` builds its config from `base_config` with `num_players` 24 and calls `learner_ids(24, K)`
(`comparison.py` lines 731 to 733), which returns K slot indices below 24 (`common.py` lines 1027 to 1032), and
`Game` creates exactly `num_players` players, so every population tournament of experiments 5 and 5b was six copies
among 18 voters at chance 6/24 = 0.25 (checked in process with the batch64 seed-21 champion: 24 players, 6 copies,
18 voting brains; every run folder's `config.json` records `num_players` 24). Only the training lessons grow with K
(`stage_config`, `common.py` line 397: players = learners + opponents), so P4's `field_fixed` of section 6 is a
training-lesson option and nothing in the evaluation needs it. The project's documented line is wrong: the frontier
README (line 91), the frontier paper (lines 25 and 116), the batch64 README (line 19) and F-063 all say 6 in 29
(0.207), while F-062 in the same FINDINGS.md says 0.25 for experiments 1 and 2 under the same roster code. An
erratum for those four places is escalated with this design; F-063's "batch64 teams 0.25 against 0.207, p 0.04"
becomes exactly chance. No 7D claim cites the legacy `pop_win` numbers until the erratum has landed; after it they
are at the same 6/24 line as 7D's team structure and differ from it only by the seed bank.

### 2.2 Experimental unit, dependence, pairing

The unit is the training run, as in [EXP6_DESIGN.md](EXP6_DESIGN.md) 1.2. Four kinds of dependence are modelled
rather than ignored:

1. **Copies within a game** share a policy and a map. The team outcome is one Bernoulli observation per game; the
   per-copy outcomes are one cluster. Nothing in the analysis treats K x 75 copy outcomes as K x 75 trials.
2. **Games within a tournament** share a champion. The frontier's residual between-run sd of solo wins is 2.41 over
   11 settings and the 64-game control's is 3.10 against a binomial 2.85 (overdispersion ratio 1.18; EXP6 1.5); the
   same computation for `pop_win` gives a within-setting residual sd of 0.049 over 75 team games for cold PPO (df 33)
   and 0.038 for the four 64-game cells, against a binomial sd of 0.050 at the 0.25 line the games were in fact
   played at (variance ratio about 0.96, so no overdispersion in the team rate). Pooled-count tests are reported
   beside the run-level tests; the run-level test confirms.
3. **Champions across arms** share tournament seeds (the runner plays seed 50000 + i for every champion,
   `comparison.py` line 733), so comparisons are paired by tournament seed. EXP6_DESIGN.md section 4 says the
   opposite, that the tournament's game seeds are drawn from the run seed; the code does not do that, the pairing
   of tournaments is by the tournament seed shared across all champions and not by the run seed, and an erratum for
   EXP6 section 4 is raised with this design. Pairing weakens as K changes: the same seed draws the same arena, but once the
   roster differs the game diverges at the first copy's action. The by-seed pairing is kept for control, not
   counted on for power (EXP6 1.2: the legality pair showed a seed correlation of -0.36).
4. **Pool opponents across games** in 7C share checkpoints, so a learner's 64 games an update are not 64
   independent draws of the field. This is a property of the training distribution, not of the outcome; the
   outcome is still measured against 23 fixed voters.

Seed sets: screening on S1 = {16, 19, 20, 21, 22} and confirmation on S2 = {23 to 30} as experiment 6 defines them,
so that experiment 6's control runs serve as experiment 7's K = 1 arm at both sets without being rerun (section 7
says when that is allowed). No run has used seeds above 30; if experiment 6 ends up touching S2 for a selection
decision, experiment 7's confirmatory set moves to S3 = {31 to 38} and the control is rerun (eight cells, about
36 h, added to the budget).

### 2.3 Opponent composition and the fixed test field

Every chance line above assumes exchangeable tributes. Against a field that contains frozen neural policies or
archetype programs the line is unknown, so "beats chance" means nothing across fields. The design therefore keeps
one evaluation field for every arm of every stage (23 voting brains at the default genes on the held-out bank,
section 4) and treats every other field as either a training distribution (7C) or a held-out co-player set (7E),
compared only within a field. The imitation control and the tuned voting brain (`teacher_genes`, 0.11.0) are
played on the same bank so the "equal voter" reference RQ-013 asks for exists in the same table.

Inside a pool arm the criterion and the rotating validation games are played against 23 voters at K = 1, as the
brief recommends ("solo validation for curriculum promotion even if training uses multiple copies"), for two
reasons: the promotion bars are the voting brain's own levels (0.10.3) and would be undefined against a mixed
field, and a bar measured against a drifting pool of recent checkpoints would move with the learner. The
training field is the treatment; the judgement is held fixed.

### 2.4 Tournament structure for cross-play

A 24-player general-sum game has no natural head-to-head, so 7D plays three structures and names what each scores.

- **Solo benchmark.** One copy among 23 voters on the held-out bank. Scores competence against the fixed reference.
- **Panel round robin.** One copy of the evaluated champion among 18 voters and one copy each of five fixed panel
  policies, the same five in the same slots for every seed and every champion; a champion that is itself a panel
  member is replaced in the panel by the next reserve, so no policy ever plays itself. Scores wins and mean
  finishing rank against a mixed field. The panel is declared before any 7D game: the imitation champion of seed 16,
  the 64-game seed-21 champion (the flee-when-hurt kind), the frontier's no-injury cold champion of seed 19 (the
  attack-when-hurt kind), the coward-field champion and a brawler block program; two reserves.
- **Pairwise outlast.** Champion A and champion B, one copy each, plus 22 voters; the paired outcome per seed is
  which of the two outlasts the other (a win is one of 24 and too sparse to pair on). The matrix of outlast
  probabilities is the empirical game (Wellman 2006); it is ranked by alpha-rank (Omidshafiei 2019, built for
  n-player general-sum) with a Bradley-Terry fit on the outlast outcomes reported beside it as the simple check,
  and never by Elo, which assumes a transitive two-player game.

Three rules stop copy counts from leaking into the ranking: exactly one copy of each evaluated policy in every
cross-play game; team tournaments compared only against teams of the same K at the K/24 line; and the standardised
solo rate as the primary outcome of every training stage. Non-transitivity is tested on the pairwise matrix by
counting cyclic triples against the count expected from the bootstrap over seeds of a transitive fit.

### 2.5 Budget bases

| Comparison | Basis | Question it answers | How it is held |
| --- | --- | --- | --- |
| 7A equal-episode arm, K of 3 and 6 against 1 | equal learner episodes: 64 episodes an update (64, 22 and 11 games; 66 episodes at K 3 and 6, within three percent), 3,150 updates | sample efficiency: does a copy's episode teach as much as a solo episode | the runner's `episodes_per_epoch` is the game count today, so `games = ceil(64 / K)` is set per arm (P4) |
| 7A equal-transition reading | equal learner action steps, read from the transition counter (P5) | the brief's preferred basis; copies live different lengths than solo tributes (frontier survival 150 to 260 ticks) | a mid-run reading of the ladder and criterion time at the control's transition total; the tournament stays at equal episodes because the runner tournaments the final champion only (EXP6 1.4 has the same limit) |
| 7A wall-clock arm | equal hours: K of 3 and 6 run until the control's training hours (3,150 x 4.41 s, 3.86 h) with `--extend-hours` | computational efficiency | iteration caps of about 7,200 at K 3 and 10,700 at K 6, from the per-game fit; the launch-day `profile_training.py --quick` figure is recorded |
| 7B, 7C | equal episodes and equal updates at 64 games (K = 1) | mechanism; the value of a changing field | identical to the control's shape |
| 7D, 7E, 7F | games on the held-out bank | evaluation only | 150 solo, 150 team and the panel and pairwise games per champion |

The equal-episode and equal-transition bases answer the sample question; the wall-clock basis answers the compute
question; they are reported in separate tables and never averaged.

## 3. The stages

Order: 7D first (it needs no training and ranks the champions that already exist), in two passes: the solo and
team structures run once P2, P8 and P3 exist, because they play one spec with K copies against a uniform field, which
is what the runner does today; the panel and pairwise structures, and 7E's league field, need two or more different
policies in one game, which `play_rl_episode` cannot do (every non-learner slot is the one `create_brain` call,
`reinforce.py` lines 293 to 312), so they wait for P1's per-slot factory or its heterogeneous-slots slice (section
6). Then 7A, 7B, 7C, 7E, and 7F if budget remains. 7A to 7C are confirmatory at the seed counts below unless section 7's conditions move them to
screening; 7F is a pilot.

### 3.1 Stage 7A: copy count at equal episodes and at equal wall clock (RQ-061, RQ-062)

**Question.** Does K of 1, 3 or 6 current-policy copies per game change what cold PPO becomes, at equal learner
episodes and at equal hours?

**Hypotheses.** H-089 (the brief's prior): at equal episodes the standardised solo rate falls with K, by at least
the practical threshold of 5 wins of 75 between K 1 and K 6. H-090: the ladder is climbed in fewer episodes at
higher K (the copies' hunting and survival lessons are easier with fewer voters in a 24-field). H-091: at equal wall
clock K 6 reaches a higher solo rate than K 1 because it takes 3.4 times the updates. Alternatives: no difference
at equal episodes (the copies' correlation costs nothing measurable at this budget); K 6 wins at equal episodes
(hard self-play, the brief's own alternative); the wall-clock gain is eaten by overfitting to the copies.

**Levels.** K in {1, 3, 6}: the brief's three; 1 is the 0.10 default and the experiment-6 control; 6 is the regime
of experiments 1 to 4; 3 is the one interior point that separates a linear from a threshold effect. No fourth
level: at sd 3.1 a fourth arm costs eight cells and buys a curve the two contrasts already bound.

**Control.** K = 1 at 64 games an update, the experiment-6 control at its final default (section 7); its S1 and S2
runs are reused, not rerun.

**Unit and seeds.** The run. Equal-episode arm at S2 (eight seeds), confirmatory; wall-clock arm at S1 (five
seeds), screening grade, because eight more cells at 4.5 h each would be 36 h for a secondary basis.

**Confounders, and what is done about them.** Games per update falls with K (64, 22, 11), so the update sees fewer
distinct maps; this is the treatment, not a nuisance, and the equal-transition reading guards the episode-length
side of it. The lower lessons' field sizes change with K (beat 1 at K 6 is a seven-tribute game); the field is held
at 24 only on beat 23, generalise and the tournaments, and the hunting lessons are pinned to one copy with the
existing `hunt_learners` dial so the hunt rate means the same thing in every arm. Validation, the criterion, the
confirmation batches and the retention panel are played at K = 1 against 23 voters for every arm (P4,
`validation_learners`), so promotions are judged on one scale. Team wins at K are a secondary outcome at the K/24
line and are compared only across the K 3 and K 6 arms' own lines.

**Outcomes.** Primary: standardised solo wins of 150 on the held-out bank (section 4). Secondary: episodes and
transitions to the criterion (censored at the cap), ladder climb, team capture rate at K, per-game copy kills and
opponent kills, hours.

**Sample size.** From EXP6 1.6 with sd 3.1 and the 5-win threshold: eight seeds detect about 5.3 wins at Holm's
first step for two contrasts (alpha 0.025) with power 0.80; five seeds detect 7.3. So the equal-episode arm at
eight seeds is powered for the threshold, and the wall-clock arm at five seeds ranks and does not confirm. For the
team rate at K 6 the per-run sd over 75 games is 0.038 to 0.049 against a binomial 0.050 at 0.25 (section 2.2); at
150 team games the binomial sd at 0.25 is 0.035 and, with no overdispersion to add, the run sd is taken as 0.035, so
eight seeds detect a 0.05 difference in team rate at alpha 0.05 with power about 0.80; that is why the tournaments
are 150 games here (minutes of compute).

**Analysis.** EXP6 1.7 items 1 to 6 verbatim, plus: the equal-transition reading as a second ladder table; the
team rate against its own K/24 line by run-level t-test and a one-sample test of the pooled count; the individual
rate at K beside the standardised rate for the same champion so the deployment shift (the brief's fourth entangled
question) is a number.

**Success and failure, fixed now.** K 6 fails the brief's prior if the 95 percent interval of its solo-win
difference from K 1 excludes -5 (no deficit of the practical size); the prior is supported if the difference is at
or below -5 with Holm p < 0.05. Any wall-clock claim is screening grade.

### 3.2 Stage 7B: the mechanism behind a copy-count effect (RQ-063)

**Question.** If K 6 differs from K 1 at equal episodes, is it fratricide, resource competition, or correlation?

**Hypotheses.** H-092: switching off learner-on-learner attacks recovers at least half of the K 6 deficit (then
fratricide is the main mechanism). H-093: same-game copies' per-trajectory gradients have a lower mean cosine than
different-game trajectories (correlated and conflicting experience). Alternatives: friendly fire changes nothing and
the deficit is resource competition or clustering; the cosines are higher within games (aligned gradients, the
brief's opposite outcome), which would be a finding too.

**Levels.** One new arm: K 6, friendly fire off, equal episodes, eight seeds at S2. The K 1 and K 6 arms come from
7A. The brief's "six independent arenas at equal transitions" is 7A's K 1 arm at 64 games (the same network, six
times the arenas), so block B needs no further training. No-friendly-fire is diagnostic only and is never proposed
as a training default.

**Measurements** (all from the per-game outcome file, P2, plus the copy-aware telemetry extension P23; the
telemetry `play_rl_episode` attaches today records the distance to the nearest visible tribute by alive bin and
`perception.nearest_threat`, `hunger_games/research/telemetry.py` lines 86 and 167, and has no notion of which
tributes are copies): copy kills and opponent kills a game; the fraction of combat encounters that involve another
copy (P23); nearest-copy distance (P23); same-target convergence on water and weapons (P23); the within-game intraclass correlation of survival and of
return at K 3 and 6, with a bootstrap over runs; the design effect and effective count that follow. Gradient
cosines (P7) are computed offline on saved champions: one backward pass per trajectory over a 64-game batch, same-
game pairs against different-game pairs, so no training run pays for it.

**Sample size.** The friendly-fire contrast is one comparison at eight seeds against 7A's K 6: 4.7 wins at alpha
0.05. The ICC is estimated from the team tournament's per-game rows, 8 runs x 150 games x 6 copies per arm, enough for
an interval of about +/- 0.05 on a rho near 0.2 with the bootstrap over runs.

**Compute.** Eight cells at K 6 and 11 games: about 1.8 h each (section 5), 15 h.

### 3.3 Stage 7C: self-play composition at one learner per arena (RQ-064)

**Question.** With one copy per arena, does a field of 18 voters plus five learned or programmed policies produce
a stronger tribute than 23 voters?

**Hypotheses.** H-094: the historical-league arm beats the control by the threshold (the brief's "best overall").
H-095: the recent-checkpoint arm does not beat the control (training against one's recent self is the narrow
self-play the brief warns against). H-096: the archetype arm's champion hunts more (kills a game) without a higher
solo rate (F-064's direction). Alternatives: every mixed field slows the ladder and lowers the final rate at this
budget; the gains show only against held-out co-players (7E).

**Levels.** Four arms. Control: 23 voters (7A's K 1 arm, reused). Recent: 18 voters + 5 frozen snapshots of the
learner's own policy from the last 200 iterations, refreshed every 50 (the brief's delta term). League: 18 voters +
5 policies sampled each game from the historical league (section 6, P1: the saved champions of experiments 5, 5b
and 6 with their provenance; the brief's beta term). Archetype: 18 voters + 5 block programs, cowards and brawlers
mixed 3 and 2 (the gamma term). The brief's mixture is the general case; these three pure arms are the levels that
tell the terms apart, and a mixed arm is the follow-up if two of them help. Five of 23 is the brief's example and is
kept because a larger share would change the chance lines of the lower lessons in ways the design does not control.

**Control, unit, seeds.** As 7A; eight seeds at S2, confirmatory, Holm over three contrasts.

**Confounders.** Frozen neural opponents play greedy (chaos 0) as champions do in the tournament, so the field is
deterministic given the seed; the voting brain's stochastic chaos stays at the default for the 18. The league's
members were selected on the legacy tournament seeds 50000 to 50074, which is why the evaluation bank is new
(section 4). A learner in the league arm may meet a copy of its own warm-start ancestor; the league manifest excludes
any champion from the learner's own seed. Validation and the criterion are against 23 voters in every arm (2.3).

**Outcomes.** Primary as 7A. Secondary: ladder, time to criterion, kills a game, and the held-out co-player wins of
7E, which this stage's champions feed.

**Sample size.** Eight seeds detect about 5.7 wins at the Holm first step for three contrasts (alpha 0.0167); five
seeds would detect about 8. The stage is costed at eight (section 5) with the five-seed screening version as plan B.

**Success and failure.** As 7A, per contrast. H-095 is "supported" only as evidence of a negligible effect: the
interval of the recent arm's difference must exclude +5.

### 3.4 Stage 7D: the cross-tournament of every champion (RQ-050, RQ-066, RQ-059, RQ-013)

**Question.** How do the saved champions rank against each other, against the fixed reference and against the
archetype fields, and is the ranking transitive?

**Hypotheses.** H-071 (existing): the 64-game champions are a distinct kind that ranks differently against the
frontier's. H-098 (new, from Czarnecki 2020): the pairwise outlast matrix has more cyclic triples among the
mid-ranked champions than a transitive fit predicts. Alternative: at 75 to 150 games a pairing the champions are
indistinguishable from each other and from the imitation control.

**Members.** Every champion with a `champion.json` under `results/` from experiments 5, 5b and 6 (the 88 frontier
PPO learners and their 4 imitation controls, the 4 batch64 champions, the 2 archetype champions, the legality and
bar-ablation cells, experiment 6's cells as they finish), later every 7A to 7C champion; the imitation control, the
voting brain at default genes and at `teacher_genes`, and the three block presets as fixed references. The manifest
(P3) records each member's run folder, commit, seed, setting, rule regime and training field.

**Structure.** Section 2.4: solo benchmark (150 games), team of six at the 6/24 line (150 games, for RQ-059; the
same line the legacy population tournaments were played at, section 2.1), panel round robin (150 games), pairwise outlast for a declared subset (the 30 members nearest the
top of the solo benchmark plus the references, 75 seeds a pair; a full matrix over 100 members is 4,950 pairs and is
not worth its 3 to 10 hours before the ranking shows structure).

**Analysis.** Alpha-rank on the outlast matrix with a bootstrap over seeds; Bradley-Terry beside it; cyclic-triple
count against the transitive fit; the solo ranking with run-level intervals where a setting has several seeds; the
team rate at 6/24 on the held-out bank beside the legacy population number for the same champion, which was played
at the same 6/24 line on the legacy bank (section 2.1), so the comparison is a bank check and not a field change,
and is reported only once the erratum of section 2.1 has landed. Behaviour descriptors (`behaviour/` vectors, 30 replays) are joined to the
ranking so "kind" is a declared characterisation before any replay is read (LITERATURE_REVIEW.md 14.12).

**Compute.** Tournaments only; section 5.

### 3.5 Stage 7E: generalisation to held-out co-player fields (RQ-065, RQ-049)

**Question.** How much of each champion's solo rate survives a change of field?

**Hypotheses.** H-097: the pool-trained champions of 7C lose less of their solo rate against held-out fields than the
voter-trained ones. H-070 (existing): the field's temperament changes the result (cowards are hunted, brawlers are
not), now at eight seeds.

**Fields.** Cowards, brawlers, the voting brain at `teacher_genes`, and a league field of five members drawn from
runs the champion never trained against. The first three are uniform fields (`block_program`, `voting_genes`) and
run on today's episode code; the league field needs P1's per-slot assignment and runs with 7D's second pass. For the 7C archetype arm the coward and brawler fields are in-distribution
and are reported as such; its held-out fields are the other two.

**Analysis.** Per run, the drop from the voter field to each held-out field; per arm, the mean drop with a bootstrap
interval over runs; a mixed model with run as a random effect and field as fixed, as a check. The archetype
champion of experiment 5 is played among voters for the first time, closing the gap the archetypes page names.

**Compute.** Tournaments only.

### 3.6 Stage 7F (optional, pilot): exploitability (RQ-067)

Two champions (the top of 7D's solo ranking, one voter-trained and one pool-trained), two exploiter seeds each: a
cold PPO learner at the control's settings trained with the frozen champion filling five of its 23 opponent slots
(P1 with a one-member pool). The measurement is the victim's solo wins with one exploiter copy in the field against
without, paired by seed, four cells, descriptive. It is a pilot because the exploiter has the default reward and
no incentive to target the victim; a targeted reward is domain D's question. Compute: four cells of about 4.5 h.

### 3.7 The variance behind the sample sizes

Computed for this page from the two CSVs (MPLBACKEND=Agg, pandas):

| Quantity | Value | Source rows |
| --- | --- | --- |
| Solo wins of 75, cold PPO at 64 games | 11, 9, 5, 12; sd 3.10 | `cells_batch64.csv` |
| Solo wins, within-setting residual sd, cold PPO at 16 games | 2.41 (df 33) | `cells_frontier.csv`, `variant == ppo_cold` |
| Solo wins, imitation, 44 cells (four distinct) | mean 3.50, sd 1.13 | same, `imitation` |
| Team rate of 75 at 6/24 (documented as 6/29, section 2.1), within-setting residual sd, cold PPO | 0.049 (df 33); mean 0.084 | same, `pop_win` |
| Team rate, warm PPO | mean 0.102, sd 0.057 | same |
| Team rate, imitation | mean 0.180, sd 0.031 (four distinct values 0.133, 0.213, 0.173, 0.200) | same |
| Team rate, 64-game cold PPO | 0.28, 0.20, 0.24, 0.28; sd 0.038 | `cells_batch64.csv` |
| Binomial sd of a 75-game team rate | 0.050 at 0.25, the line the code plays (0.047 at 0.207 is the documented line's value and does not apply) | arithmetic |
| Correlation of solo wins with team rate across cells | cold PPO 0.69, warm 0.43, imitation -0.29 | `cells_frontier.csv` |

The last row is a caution: for cold PPO the two measures move together across cells, so a 7A result on the team rate
will not be independent evidence for a result on the solo rate; they are two readings of one champion.

## 4. Held-out evaluation policy

- **A fresh tournament seed bank T2 = 60000 to 60149** (150 games) for every evaluation in experiment 7 and never
  for a selection decision. The legacy bank 50000 to 50074 has been the selection set since experiment 1
  (LITERATURE_REVIEW.md section 8) and every league member was chosen on it; results on it are reported once more
  for comparability with experiments 5 and 5b and labelled legacy. The runner needs a `--tournament-seed-base`
  option (P8).
- **Training seeds** as 2.2: S1 for screening, S2 for confirmation; no arm is chosen on S2 data; S3 is the reserve.
- **Fields.** The 23-voter field at default genes is the one reference field; the archetype and league fields of
  7E are held out for the arms that never trained against them and labelled in-distribution for the one that did.
- **Within a run** the 0.11 separation holds: rotating validation seeds and confirmation batches are the
  criterion's own data and are never read as competence.
- **The panel of 7D** is declared in section 2.4 before any 7D game; a change after results is escalated.

## 5. Compute

Unit costs: 4.5 h for a 3,150-iteration 64-game cell, this design's own allowance; `COMPUTE_BUDGET.md` section 2
plans 4.0 h (3.86 h of iterations at the 0.12.0 release benchmark's 4.41 s an iteration, section 1 of that page, plus
about 10 minutes of confirmation batches, tournaments and the report), and the half hour on top is this design's
margin for retention and the longer tournaments, not a measured figure; the pilot itself ran at about 1.8 s an
iteration on the early ladder (EXP6 5.1), which is not the cap-rate figure; 9 h for a three-learner frontier cell at 16
games (`docs/results/frontier/README.md`, Cost). Per-iteration costs for fewer games from the six-worker fit 0.66 s
+ 0.058 s a game: 22 games 1.94 s, 11 games 1.30 s. Tournament and cross-play games at 5 to 15 games a second
(the release benchmark's 14.5 at the top, the frontier's implied rate near the bottom), taken as 10. The band on
every training figure is -15 to +35 percent: the machine ran the first batch64 cell at 12.8 h instead of 6 under
background load, and a watchdog kill reruns a cell at the same seed.

| Stage | Cells | Hours per cell | Hours | Band | Notes |
| --- | --- | --- | --- | --- | --- |
| 7D cross-tournament | about 100 members x 450 games + 465 pairs x 75 games | games only | 4 | 2 to 8 | before any training; grows by minutes per new champion |
| 7A equal-episode, K 3 and 6 at S2 | 16 | 2.3 and 1.8 | 33 | 28 to 45 | control reused from experiment 6 |
| 7A wall-clock, K 3 and 6 at S1 | 10 | 4.5 by construction | 45 | 40 to 55 | screening grade |
| 7B no-friendly-fire K 6 at S2 | 8 | 1.8 | 15 | 12 to 20 | plus offline gradient cosines, under an hour |
| 7C recent, league, archetype at S2 | 24 | 4.5 + 10 percent for five neural opponents | 120 | 100 to 160 | plan B at S1: 15 cells x 4.95 h, 74 h (63 to 100) |
| 7E held-out fields | about 40 champions x 4 fields x 150 games | games only | 3 | 1 to 6 | |
| 7F exploitability pilot | 4 | 4.5 | 18 | 15 to 25 | optional |
| **Total without 7F** | | | **220** | **185 to 295** | |
| **Total with 7F** | | | **238** | **200 to 320** | |

If experiment 6 changes the control (section 7) and its S2 control cells cannot be reused, add eight control cells,
36 h. If the confirmatory set moves to S3, the same. Disk: about 16 to 50 MB a run, under 3 GB in all; the 11 GB
free on 2026-12-07 23:30 (MAINT_0122_PLAN.md 2.4) suffices if `results/` is not otherwise grown. The whole of experiment 7 is beyond the two-hour
pilot authorisation and needs its own resource plan approved before the first training cell; 7D alone fits a pilot
cap of a few hours and can go first.

## 6. Engineering prerequisites

Each item is a documented option under the four-step definition of done, behind a flag that leaves the golden
baseline unchanged. The graph: P2 and P8 have no dependencies; P4 and P5 depend on nothing but touch the runner;
P6 is needed by P1; P1 needs P6 and feeds P3's manifest format; P3 needs P2 (its outputs are per-game rows) and P8
for its solo and team structures, and P1's per-slot factory (or the heterogeneous-slots slice below) for the panel
and pairwise structures and for 7E's league field; P23 extends P2's rows for 7B; P7 is standalone and optional; P9
is the orchestrator's view of P1 and P4.

**P2. Per-game outcome recording.** `play_rl_episode` already returns, per copy, `return`, `survival`, `kills`,
`opponent_kills` and `won`, and per game `learner_won` (`reinforce.py` lines 450 to 461); `summarise_tournament`
reduces them to means and the tournament's games are not saved (`docs/research/comparison.md`, the resume table:
"they are not saved per champion"). The prerequisite is a `games.csv` per tournament and per confirmation batch in
the run folder: one row per game and copy with the seed, the copy's slot, `won`, `survival`, `kills`,
`opponent_kills`, `copy_kills`, finishing rank and the telemetry counts the recorder has (encounters, nearest
visible tribute by alive bin), written atomically beside `summary.json`; the copy-aware counts are P23. Interface: `summarise_tournament(results)`
unchanged; a new `tournament_rows(results, seeds, learners) -> pd.DataFrame` called by `run_tournament` and by the
cross-tournament. Serves F (this experiment), G (per-field drops), H (behaviour descriptors per game rather than
per 30 replays), and the TD-036 reanalysis. Build first: everything downstream reads it.

**P8. Held-out tournament seed base.** A `tournament_seed_base` field on `ComparisonConfig` (default 50000, so
nothing changes) and `--tournament-seed-base` on the launcher; the cross-tournament passes 60000. One line in the
job tuple. Serves G.

**P4. Copy, field and validation options.** Four flags on `ComparisonConfig` and the trainer: `games_per_update`
derived from a `learner_episodes_per_update` so K and the episode budget are set independently (today
`episodes_per_epoch` counts games); `field_fixed` so a lesson's opponent count is `field - K` on the lessons where
the field is held (the tournaments already play `num_players` slots, section 2.1, and need nothing); `validation_learners` (default: the training count) so the criterion,
validation, confirmation and retention games can be played at one copy while training uses K; and
`friendly_fire` (default on) which removes learner slots from the attack targets a copy may choose. The first three
are config plumbing through `Curriculum` and `learner_ids`; the last touches the action menu and needs a golden
check that the default is byte-identical. Serves F and C (a solo-judged curriculum is a curriculum question too).

**P5. Learner-transition counter.** The runner records games, not steps (EXP6 1.4 names this as a 0.13 item); the
profiler already counts steps. Add `transitions` (learner action steps summed over copies) to `IterationStats`
and the learning rows, so equal-transition readings are a filter on the saved series. Serves B (6E's batch
question is a transition question), E (performance per sample).

**P6. Checkpoint snapshots during training.** `save_run` writes the champion only. Add `checkpoint_every` (default
0): every N iterations the trainer writes `checkpoints/<iteration>.json` in the champion's format
(`load_champion_spec` reads it back), with the iteration, lesson and validation rate in the file. Serves P1 (the
recent-checkpoint pool reads these), C (retention against a dated checkpoint rather than the final champion), and
the charter's "selection of checkpoints is accounted for".

**P1. The opponent pool.** A module `hunger_games/training/pool.py`: `OpponentPool(members, weights, rng)` where a
member is a `LearnerSpec` (frozen, played greedy), a block program name, or `"voting"` with its genes; `assign(k)
-> list[LearnerSpec | str]` samples k opponents for one game by the mixture weights (the brief's alpha, beta, gamma,
delta). Three sources fill `members`: `recent(run_dir, last=200, every=50)` from P6's checkpoints; `league(manifest)`
from a YAML listing champion files with provenance (run folder, commit, seed, setting, rules, training field) and a
seed-exclusion rule; `archetypes(["coward", "brawler"])`. The job tuple passed to `play_rl_episode` grows by one
field, `opponents: list[LearnerSpec | str] | None`, and the brain factory at `reinforce.py` line 293 consults it per
slot before falling back to `create_brain`; the trainer draws one assignment per game per update. The job-tuple
field and the per-slot factory are the **heterogeneous-slots slice** of P1: built alone, with a fixed list and no
sampling sources, they are what 7D's panel and pairwise structures and 7E's league field need, and they can precede
the pool's sources. A best-so-far
member (the brief's second pool kind) is the champion spec at the time of the draw and needs no file. Serves F
(7C, 7F), J (coevolution and a league are the same object with the learner's own population as members), G (held-out
fields are pools the learner never drew from). The pool's manifest is the provenance record 7D's manifest extends.

**P3. The cross-tournament script.** `experiments/cross_tournament.py manifest.yaml --out docs/results/cross/`: the
manifest lists members (champion file, provenance as in P1's league manifest, a role: evaluated, panel, reserve,
reference), the bank (`seed_base`, `games`), the structures to play (solo, team at K with the field held, panel,
pairwise with a member subset) and the fields (voters at genes, block programs). It writes `members.csv` (the
manifest resolved, with the commit of the running tree), one `games.csv` per structure (P2's rows plus the
structure and the opponents' member ids per slot), `pairwise.csv` (the outlast matrix with counts), `ranking.csv`
(alpha-rank mass, Bradley-Terry strength, mean finishing rank, solo and team rates with run-level intervals where a
setting has several seeds) and a `README.md` stub. It reuses `load_champion_spec`, `run_jobs` and P1's per-slot
assignment; `tournament_from_champions.py` stays as the rebuild tool for pre-0.12.1 folders. Serves F (7D), G (7E
is the same script with held-out fields), H (behaviour vectors joined to the ranking), K (the empirical game is
the object the game-theory questions analyse).

**P7. Per-trajectory gradient logging (optional).** An offline script, `experiments/gradient_cosines.py
<champion.json> --games 64 --learners 6`: plays a batch with the saved champion at its training temperature,
computes one policy-gradient vector per trajectory with the trainer's own loss, and writes the mean cosine within
games against between games with a bootstrap over games. No change to training. Serves F (7B) and B (gradient
noise scale, LITERATURE_REVIEW.md 14.5, is the same computation summed).

**P23. Copy-aware telemetry.** `BehaviorTelemetry` is given the learner slots and counts, per copy and game,
combat encounters with a copy against with a voter, the distance to the nearest copy by alive bin, and
same-target convergence (two copies heading for the same water or weapon tile in the same window); the counts join
P2's rows. Today the recorder knows only the nearest visible tribute (line 86) and `nearest_threat` (line 167).
A hard prerequisite of 7B's mechanism measurements, none of 7A's. Serves F (7B) and H.

**P9. Manifest fields for the orchestrator.** `experiments/orchestrate.py` groups gain `pool:` (P1's source and
weights), `learners:`, `field_fixed:`, `validation_learners:`, `tournament_seed_base:` passed through as flags, and a
`cross_tournament:` analysis hook that appends each finished cell's champion to 7D's manifest. Serves every later
experiment that uses the orchestrator.

## 7. What must wait for experiment 6

1. **The control's shape.** Experiment 7's K = 1 arm and 7C's control are "cold PPO at the project default after
   experiment 6". If 6A to 6E change a default (target-KL on, a schedule, the promotion reset, 128 games), the
   control is the new default and 7A's `learner_episodes_per_update` follows the new batch (128 at K 1 is 43 and 22
   games at K 3 and 6); the per-cell hours in section 5 then scale by the new iteration cost (8.05 s at 128 games,
   about 7.6 h a control cell). Until the decision is recorded in `RESEARCH_DECISIONS.md`, the arms cannot be
   launched; the pool, the cross-tournament and the outcome file can be built and 7D can run.
2. **The reuse of experiment 6's control runs** as 7A's K 1 arm at S1 and S2 is allowed only if the default did not
   change after those runs, so that they are the same configuration; otherwise eight S2 control cells are added.
3. **The variance re-estimate** (EXP6 section 3, rule 4): once experiment 6's control runs exist (nine or more), the
   sd of solo wins is re-estimated; if it exceeds 4.0 the eight-seed stages here are re-powered (about twelve seeds
   at sd 4.0 for the same threshold) and the plan is re-presented.
4. **6E's result** decides whether the transition counter (P5) matters at the control's batch: if 128 games is
   adopted, equal-transition and equal-episode readings diverge more and P5 moves from desirable to required.
5. **6C's promotion reset**, if adopted, changes what a checkpoint is (weights reset at promotion), which the recent-
   checkpoint pool must know: a snapshot from before a reset is a different policy. P6 records the lesson and the
   reset flag in each checkpoint for that reason.

## 8. Limitations of the design

- The copy-count levels are confounded with games per update by construction; the equal-transition reading and
  the wall-clock arm bound two sides of it, and nothing in this design separates "fewer maps per update" from
  "copies in the map" except 7B's friendly-fire arm.
- The field is held at 24 only on the top lessons and in evaluation; the lower lessons differ by K. A design that
  holds every lesson's field would change the curriculum's meaning (a six-copy survive lesson is not a survival
  lesson, as the brief says), so the lower lessons are left to differ and said to differ.
- The chance lines assume exchangeable tributes, which the voting brain's field approximately satisfies and no
  mixed field does; every mixed-field number is compared within its field only.
- 7C's three pure pools test the brief's mixture terms one at a time; interactions among them are a later stage.
- The pairwise outlast structure measures who survives whom in a 24-player game, which is not a two-player result;
  alpha-rank is the appropriate tool but its output depends on a ranking-intensity parameter that will be swept and
  reported, not chosen after the fact.
- The historical league is drawn from champions selected on the legacy bank, so the league itself carries a
  selection effect; the held-out bank protects the evaluation, not the league's composition.
- Every hour figure is from a benchmark at six workers on a free machine; the first batch64 cell took twice its
  estimate under load.

## Review

2026-12-07, independent design review applied by the editor. Verdict: the design stands with six corrections; no
stage is dropped, and 7D is split into two passes.

Fixes applied:

1. The evaluation field was never 23 + K. `_play_tournament` holds the roster at `num_players` 24, so every legacy
   population tournament was 6 of 24 (chance 0.25), not 6 of 29 (0.207). Sections 1.2 (RQ-061), 2.1, 2.2 item 2,
   3.1, 3.4, 3.7 and P4 corrected; the team-rate overdispersion ratio is about 0.96 (none) and the 150-game team sd
   is 0.035. An erratum is escalated for `docs/results/frontier/README.md` line 91, `docs/results/frontier/paper.md`
   lines 25 and 116, `docs/results/batch64/README.md` line 19 and F-063 in FINDINGS.md (the batch64 teams' 0.25
   is exactly chance); this document does not change those files, and no 7D claim cites the legacy population
   numbers until the erratum lands.
2. The panel round robin, the pairwise outlast and 7E's league field need two or more policies in one game, which
   `play_rl_episode` cannot do today. 7D is split: solo and team structures after P2 + P8 + P3, panel and pairwise
   after P1's heterogeneous-slots slice (sections 3, 3.5, 6).
3. The copy-aware counts 7B needs (encounters with a copy, nearest-copy distance, same-target convergence) do not
   exist in `telemetry.py`; they are now P23, a hard prerequisite of 7B (sections 1.2 RQ-063, 3.2, 6).
4. Section 5's unit cost now cites 4.41 s as the release benchmark, 4.0 h as COMPUTE_BUDGET's planning figure and
   4.5 h as this design's allowance; the 0.64 h was back-solved and is withdrawn.
5. 7C's plan B carries the same 10 percent surcharge as plan A: 74 h, band 63 to 100 (section 5, RQ-064).
6. Section 2.2 item 3 names the disagreement with EXP6_DESIGN.md section 4 on how tournament games are seeded and
   raises an erratum for it.

Findings declined: none. All six were checked against the cited lines of `comparison.py`, `common.py`,
`reinforce.py`, `telemetry.py`, COMPUTE_BUDGET.md and EXP6_DESIGN.md and held.
