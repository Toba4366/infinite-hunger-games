# Evolution investigation: what F-071 and F-072 show, why evolution may have failed, and the replication design

Status: **reviewed 2026-12-12, fixes applied (see Review)**. Evidence grade: design. Written 2026-12-12 against main at `56e821c`
(0.12.x plus the program's documents). Nothing here has been trained, benchmarked or tested; the run folders under
`results/` and `docs/results/` were read only. The three reanalysis scripts that produced the new numbers in sections
1.5 and 2 are listed in Appendix A, with the command that reruns them.

Authority: [RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) 2026-12-12, owner's item 4. F-071 and F-072 stay
preliminary and are scoped to the implementations and configurations tested. Poor tournament results do not show
that the agents learned nothing, nor that evolutionary methods fail in this environment. Before any replication the
programme investigates implementation faults, fitness design, population size, mutation and crossover, selection
pressure, speciation, initialisation, generations, curriculum fit, budget and premature convergence. It prepares an
additional-seed replication that keeps the original configurations apart from improved ones. No new campaign runs
outside the authorisation, and constructive learning, complexification, neuroevolution and hybrid methods stay on the
roadmap.

Terms used throughout:

- **GA** is the genetic algorithm in [hunger_games/training/genetic.py](../../../../hunger_games/training/genetic.py).
  It keeps a population of weight vectors ("genomes") for a fixed network, scores them by playing games, and breeds
  the next population from the better ones.
- **NEAT** (NeuroEvolution of Augmenting Topologies, Stanley and Miikkulainen 2002) is in
  [hunger_games/training/neat.py](../../../../hunger_games/training/neat.py) and
  [hunger_games/brain/neat.py](../../../../hunger_games/brain/neat.py). It evolves the network's wiring as well as its
  weights. It groups genomes into **species** by a **compatibility distance** so that a new structure competes first
  with its own kind. A **compatibility threshold** decides how close two genomes must be to share a species.
- **Survival share** is a copy's mean ticks alive divided by the 576 ticks of a 24-day game. It is the survive
  lesson's metric, with a bar of 0.6 in these runs.
- **Six-copy team** is the pre-0.10 measurement: six copies of the learner among 18 voting tributes. By luck such a
  team wins 6 in 24 games, the **0.25 line** (erratum, [ERRATUM_2026-12.md](../../../results/ERRATUM_2026-12.md)).

## 0. The design in one table

| Item | Content |
| --- | --- |
| Scope (section 1) | 14 GA and NEAT champions from 13 training runs at seed 0 in experiments 1 to 4. F-071's audit counts the eleven in four `results.csv` files: 2 team wins in 825 games. With growth_neat's three it is 2 in 1,050. |
| New facts from the reanalysis (1.5) | (i) F-072's "survival fitness" lever was never read by the code that scored the genomes. (ii) Three pairs of runs log identical first 1,000 generations, so the runs are less independent than their count suggests. (iii) The GA kept 4 elites, not 5. (iv) Experiments 1 and 2 stopped on wall-clock budgets, not generation counts. |
| Candidate causes (section 2) | Eleven causes, each with the evidence for and against it, a cheap diagnostic and its cost. The strongest leads are noise in the fitness and in champion selection, the unread fitness lever, collapsed speciation, the curriculum's forced promotions and the population size. |
| Replication, original configurations (3.1) | A0, a seed-0 reproduction check on the tagged code (about 0.07 h). Then, by tier, at seeds 1 to 4 on the tagged code: A1 experiment 2's three runs (71 h at median rates) or truncated at 1,000 generations (19.5 h); A3 experiment 1 (26.4 h); A2 experiment 3 and A4 experiment 4 deferred. Every tier needs the owner. |
| Improved configurations (3.2) | A separate exploratory design with seeds 41 to 45, current code, one change per arm where possible (E3 and E4 are labelled bundles), screening at 300 generations on the survive lesson. About 3.5 h at historical rates, unmeasured on current code. Never pooled with 3.1. |
| Roadmap (section 4) | The results set the minimum standard for an evolutionary arm in v0.18.x and v0.22.x. They do not remove those programmes. |
| Compute (section 5) | Inside the authorisation: the reanalysis (done), code reading, proposed unit tests, diagnostics D2 to D10 (about 0.65 h, if the owner confirms the pilot cap still has room and releases it before 6D, 6E and 7D are evaluated), and 7D's conditional tier 2. Everything else needs the owner. |

## 1. What F-071 and F-072 show, exactly

### 1.1 The runs

Every run below has trainer seed 0 (each run's `runs/*/config.json`, `trainer.seed`). The table is built from the
`results.csv` of each block under `docs/results/` and the per-generation `learning.json` of each run under `results/`.

| Exp | Block (docs/results) | Variant | Curriculum | Generations | Training h | Team wins / 75 | Tournament survival (ticks) | In the 825 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | full_methods | genetic_cold | opponent ladder | 1,150 | 2.00 | 0 | 89.7 | yes |
| 1 | full_methods | genetic_warm | opponent ladder | 948 | 2.38 | 2 | 166.4 | yes |
| 1 | full_methods | neat | opponent ladder | 1,023 | 2.21 | 0 | 77.8 | yes |
| 2 | lessons_methods | genetic_cold | lessons | 3,990 | 14.85 | 0 | 117.5 | yes |
| 2 | lessons_methods | genetic_warm | lessons | 2,270 | 15.19 | 0 | 112.1 | yes |
| 2 | lessons_methods | neat | lessons | 4,375 | 14.54 | 0 | 102.6 | yes |
| 3 | rewards_evolution | genetic (hidden 16, 3 rounds) | lessons | 3,150 | 6.13 | 0 | 109.6 | yes |
| 3 | rewards_evolution | neat (3 rounds) | lessons | 3,150 | 7.57 | 0 | 101.6 | yes |
| 4 | growth_evolution | genetic_cold | lessons_combat | 8,150 | 13.52 | 0 | 112.7 | yes |
| 4 | growth_evolution | genetic_warm | lessons_combat | 8,150 | 29.29 | 0 | 114.4 | yes |
| 4 | growth_evolution | neat, first-budget champion of a crashed run | lessons_combat | 150 | 0.18 | 0 | 96.5 | yes |
| 4 | growth_neat/plain | neat | lessons_combat | 8,150 | 11.58 | 0 | 82.0 | no |
| 4 | growth_neat/interface | neat, growing interface | lessons_full | 8,150 | 15.71 | 0 | 79.1 | no |
| 4 | growth_neat/cascade | neat, growing interface and cascade | lessons_full | 8,150 | 17.09 | 0 | 102.7 | no |

Totals: 60,956 generations, about 152 training hours. The eleven champions in the four `results.csv` files that
[STATS_AUDIT.md](../analyses/STATS_AUDIT.md) row F-071 counts (its verification table, line 644) give 2 team wins in
825 games. Adding the three growth_neat champions, which F-071's Numbers line cites ("one promotion in 24,450 NEAT
generations"), gives 2 in 1,050. Both wins belong to experiment 1's warm GA. The growth_evolution NEAT row is the
150-generation champion of a run that crashed at generation 3,459 ([growth_evolution README](../../../results/growth_evolution/README.md)).

### 1.2 The configuration they share

From each run's `config.json` and the code at the run's tag:

- **Population 48** for both methods.
- **Fitness**: the mean undiscounted episode return of six copies of the genome in one 24-tribute game against 18
  voting tributes (`learners_per_game` 6, `opponents` "voting"). The return is the sum of the reward terms
  `survive_tick` 0.01, `death` -3, `win` 5, `placement` 2, `need_gain` 0.5, `kill` 1, `damage_taken` -2 (the
  `reward` block of every config). The score is produced by `_run_episode_job` in
  [training/reinforce.py](../../../../hunger_games/training/reinforce.py) (line 451 today: `"return": float(sum(rewards[pid]))`).
- **Rounds**: the GA plays two games per genome per generation (three in experiment 3); NEAT plays one (three in
  experiment 3). Each genome got a fresh seed in every round. Common random numbers (`common_seeds`, which plays
  every genome on the same maps) arrived in 0.10.0 and is absent from every one of these configs.
- **Validation**: the generation's champion plays 2 games (`validation_games` 2) on the fixed seeds 90000 and 90001.
  Rotating validation seeds arrived in 0.11.0.
- **Overall champion**: since 0.7.0, the generation ranked by curriculum stage, then validation win rate, then
  validation score (`champion_key`; CHANGELOG 0.7.0, Fixed). Experiment 1's page says the GA and NEAT then took the
  genome with the best training fitness ([full_methods README](../../../results/full_methods/README.md), Gotchas).
- **GA breeding**: elites `max(1, int(0.1 * 48))` = 4; tournament selection of size 3; uniform crossover with
  probability 0.5; each gene mutated with probability 0.1 by Gaussian noise of standard deviation 0.1. Network
  50 -> 64 -> 32 -> 16 tanh, 5,872 weights (16 hidden nodes, 1,088 weights, in experiment 3). The warm start is
  the imitation champion plus noise of a quarter of the mutation scale.
- **NEAT**: starts fully connected, 50 inputs to 16 outputs, 816 connections (264 for the growing interface). Per
  child, each weight mutates with probability 0.8 and 10 percent of those are replaced by a fresh uniform value in
  [-1, 1]. Add-node probability 0.03, add-connection 0.08. Target 8 species, stagnation 15, top 30 percent of a
  species may reproduce, crossover 0.75. Compatibility threshold starts at 3.0 and, under the rule of 0.9.0 and
  earlier, moved by 0.3 per generation down to a floor of 0.5.
- **Curriculum**: promotion judged on the champion's validation games over a window of 5 generations. In experiment
  4 a lesson patience of 1,000 generations forced a promotion when the bar was not met.

### 1.3 What they show

1. None of the 14 champions reached the six-copy 0.25 line in its 75-game tournament. Thirteen won 0 games and one
   won 2. Each 0 of 75 has a probability of 4.3e-10 under a true rate of 0.25 (STATS_AUDIT line 174). Every
   Wilson interval for 0 of 75 runs from 0.000 to 0.049.
2. No cold-started run passed the survive lesson's 0.6 bar (experiment 1's opponent ladder has no survive lesson; its
   survival share is given for comparison only). The highest 50-generation mean survival share was 0.376,
   for experiment 2's cold GA at generation 3,381 (Appendix A, `reanalyse_out.txt`).
3. In experiment 4's 24,450 NEAT generations, one promotion was earned (hunt 1 aggressive, cascade run). Every other
   promotion was forced by the patience rule ([growth_neat README](../../../results/growth_neat/README.md)).
4. The champions die of thirst. In 30 replayed games each, 82 of 180 deaths for both experiment 3 champions were
   dehydration. Experiment 4's cold and warm GA champions lost 87 and 93 of 180 to dehydration, the NEAT plain and
   interface champions 122 and 137, and the cascade champion 74 (the behaviour tables on the three pages).

### 1.4 What they do not show

- **That nothing was learned.** The logs show slow learning that is still in progress:
  - The cold GA's survival share rose in every cold run (Appendix A): experiment 1 from 0.150 to 0.205, still
    rising at the cap; experiment 2 from 0.133 to 0.372 (+3.51 ticks per 100 generations); experiment 3 from 0.136
    to 0.224 (+1.3, p reported as 0 on the page).
  - Policy entropy fell in the cold GA runs: 1.61 to 0.97 (experiment 1), 1.57 to 1.42 (experiment 2), 1.38 to
    0.72 (experiment 3) and 1.57 to 0.68 (experiment 4), first against last 50 generations.
  - The cold GA champions' tournament survival, 89.7 to 117.5 ticks, is above the 76 to 78 ticks that the first 50
    generations of each lessons run averaged on the survive lesson (survival share 0.13 to 0.136). Experiment 1's
    ladder started at 0.150 (86 ticks), so its champion's 89.7 is barely above its own start. The two quantities come from different
    settings, so the comparison is only suggestive. Diagnostic D4 measures it directly.
  - Experiment 1's warm GA was promoted to 7 opponents within 34 generations. Its champion lived 166.4 ticks in the
    tournament against the imitation teacher's 174, and won 2 of 75. That strength came from the warm start.
  - "Did not reach the bar" is a finding about the rate of learning under these configurations and budgets. It says
    nothing about whether learning is absent.
- **That evolution fails here in general.** The 14 champions come from two implementations, one population size,
  one fitness construction (a six-copy brawl scored by episode return), one seed, and a NEAT whose speciation never
  worked (section 2.6). They contain no evolution strategy (ES), no large population, no one-learner fitness, no
  common random numbers, no fitness tied to the lesson metric (section 1.5 (i)) and no working speciation. The
  literature reports GAs training networks of millions of weights at populations near a thousand (Such et al.
  2017), and ES with common random numbers competing with policy gradients (Salimans et al. 2017)
  ([LITERATURE_REVIEW.md](../LITERATURE_REVIEW.md) section 2). Neither result was tested here.
- **That the methods are equivalent, or that one is better than the other.** No between-run comparison exists at
  one seed.

### 1.5 Four facts the reanalysis adds

These are new, and each needs the independent cross-check before any page or finding changes (section 6).

**(i) F-072's "survival fitness" lever never reached the GA's fitness.** Experiment 3 set `kills_weight` 0 and
`days_weight` 3 for the GA ([rewards_evolution config.json](../../../results/rewards_evolution/config.json), variant
`genetic`); the block's page (line 15) described this as "a fitness that is the lesson's own metric". At the run's commit `54a9856`, those
two weights appear in `genetic.py` only in `fitness_of`. That function is called by the self-play `evaluate` (line
382) and by the self-play branch of validation (line 584). The run used `opponents` "voting". In that mode
`evaluate_against_voting` scores each genome by `o["return"]`, the episode return (line 521), and the voting
validation branch does the same (line 567). The same holds at `1819a90` (experiment 4; lines 541, 591 and 608; the package code is unchanged at `0e0ae10`, the
commit growth_evolution recorded) and in today's code (line 581 for the return, line 676 for the self-play
`fitness_of`). So experiment 3's GA was selected on the same kind of episode return as experiment 2's. Its configured
changes were 16 hidden nodes and three rounds per generation. It was also not a controlled comparison: twelve package
files changed between the `exp2-lessons` tag and `54a9856`, and experiment 3's tree was dirty
(`exp3-rewards-1-g54a9856-dirty`), which F-072's Limitations already partly cover. NEAT has no such weights at all. F-072's title and H-038 name three
levers. Only two were applied. The finding's evidence for "a survival fitness does not rescue evolution" is
therefore absent, not negative. This is the same defect class as an advertised but unread configuration field. H-038
(HYPOTHESES.yaml, status not_supported) rests on F-072 and inherits the same gap.

**(ii) Identical trunks.** All runs share seed 0, and the survive lesson's code path appears not to have changed
between releases. So several "different" runs replayed the same generations. The script `configs_and_overlap.py`
compares `mean_score`, `best_score` and `mean_length` row by row by exact float equality; genomes were not compared,
but three logged floats agreeing exactly for 1,000 consecutive generations leaves no practical doubt:

| Pair | Identical generations |
| --- | --- |
| experiment 4 genetic_cold and experiment 2 genetic_cold | the first 1,000 (all of experiment 4's survive lesson) |
| experiment 4 growth_neat/plain and experiment 2 neat | the first 1,000 |
| experiment 4 growth_neat/cascade and growth_neat/interface | the first 1,000 |
| experiment 4 genetic_warm and experiment 2 genetic_warm | the first 10 |

Experiment 4's cold GA and plain NEAT therefore add nothing on the survive lesson that experiment 2 had not already
shown. They differ only in that the patience rule forced them onward at generation 1,000 while experiment 2's runs
kept going. Not checked: whether growth_evolution's first-budget NEAT matches growth_neat/plain's first 150
generations; it is likely, since the call and the seed are the same. This weakens the owner's alternative reading in
STATS_AUDIT section 2 ("eleven differently configured seed-0 runs ... as replication"). Some of those runs are the
same run up to a branching point.

**(iii) The GA kept four elites, not five.** `elite_count = max(1, int(0.1 * 48))` is 4 at `1819a90` (line 661) and
today. The growth_evolution page says "the best five kept" and "forty-three of every forty-eight genomes take a large
random step", and F-073's Limitations repeat "43 of 48". The correct figures are 4 kept and 44 bred. The argument is
unchanged, but the number in F-073 and on that page is wrong.

**(iv) Experiments 1 and 2 ended on wall-clock budgets.** Experiment 1's extension stopped at 1,000 generations or
7,200 s; experiment 2's at 16,000 generations or 50,400 s (14 h) (`comparison.extended_iterations` and
`extended_time_budget` in the two `config.json`). Experiment 2's three runs ended at about 14.5 h each, at different
generation counts (3,990, 2,270, 4,375). Their logs contain stalls of up to 990 s per generation (median 5.8 s;
`trunk_cost.py`), which the experiment 2 page attributes to the machine sleeping. A replication cannot reproduce a
wall-clock budget, so section 3.1 caps by generation count instead.

## 2. The candidate causes

Each cause gives the evidence already in the code and the logs, a diagnostic that tests it without a campaign, and
the diagnostic's estimated cost. Costs in hours use the measured historical rates:

- 4.3 to 8.6 s per generation at population 48 on 6 workers (the median `seconds` in each `learning.json`; Appendix A);
- a lower bound of 3.8 to 4.8 tournament games a second ([EXP7D_DESIGN.md](EXP7D_DESIGN.md));
- the 0.12.0 fit of 0.66 s plus 0.058 s a game at 6 workers ([COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) section 1).

The rate of an evolutionary generation on 0.12.x is **unmeasured**. The diagnostics are small enough that a factor
of two either way does not change what fits (section 5).

### 2.1 Implementation faults, and faults shared with the gradient methods

- **For.**
  - The unread fitness weights (1.5 (i)).
  - NEAT's threshold rule could never reach the distances it was meant to separate (2.6).
  - Before 0.9.0 the GA in voting mode never recorded kills, hunts or loots, so it could pass a hunting lesson only
    on patience (CHANGELOG 0.9.0, Fixed). Experiments 1 to 3 had no hunting lesson, so it did not bite there.
  - Before 0.7.0 the GA did not pass its validation win rate to the curriculum (CHANGELOG 0.7.0, Fixed).
  - Some of these defects were found only after the runs, so a further undiscovered one cannot be ruled out.
- **Against a shared fault.** The episode runner `_run_episode_job` and the reward function are the ones REINFORCE
  and PPO train on. On the same lessons (experiment 2), cold REINFORCE won 7 of 75 after 14.5 h, about the
  evolution runs' wall clock, and warm REINFORCE 22 of 75 after 52 iterations (136 s)
  (`docs/results/lessons_methods/results.csv`). A fault in the shared runner would have
  had to spare the gradient methods. Genome round trips and NEAT growth have tests
  (`tests/test_evolution_fixes.py`, `tests/test_neat_growth.py`).
- **Diagnostics.**
  - **D1** (unit test): in voting mode, changing `days_weight` changes a genome's fitness. It is expected to fail
    on today's code, which documents (i). Cost: minutes to write, under a second to run, no compute.
  - **D2** (reproduction check, the replication's A0): rerun 25 generations of experiment 2's cold GA and NEAT at
    tag `exp2-lessons`, seed 0, in a separate worktree, and compare the rows with the original `learning.json`.
    Cost: 25 x 5.8 s + 25 x 4.3 s, about 0.07 h.
  - **D3** (champion reload): replay experiment 1's warm GA champion (2 of 75) and experiment 2's cold GA champion
    (0 of 75) on the 50000 bank through today's tournament path. This checks that the saved genome is the one
    measured. Cost: 150 games, under 0.02 h.

### 2.2 Fitness design

- **For.**
  - The fitness is the mean return of six identical copies in one game. The copies fight each other on the hunt
    lessons: the warm GA's survival share fell to 0.26 on the first generation of hunt 1 passive, before the
    population changed (growth_evolution README).
  - Survival pays 0.01 a tick, so 100 more ticks earn +1.0. Death costs -3 for nearly everyone, and placement pays
    up to 2, so the survival signal is small against the noise from placement.
  - Each genome was scored on 2 games (GA) or 1 (NEAT), on fresh seeds, without common random numbers.
  - In every run the champion's training fitness is far above its own validation score: for example -0.114 against
    -1.081 (experiment 1 cold GA) and 1.660 against 0.981 (experiment 2 cold GA). The correlation between the two
    over generations runs from 0.20 (experiment 1 NEAT) to 0.89 (experiment 2 cold GA) (Appendix A). A best-of-48
    pick from noisy scores is inflated (the winner's curse), so selection rewarded lucky maps.
  - The intended corrective, a fitness that is the lesson's metric, was never applied (1.5 (i)).
- **Against.** Fitness did rank genomes well enough to raise the cold GA's survival share from 0.133 to 0.372 in
  experiment 2. The signal is weak, not absent.
- **Diagnostic D5**, in two parts:
  - Evaluate a population of the imitation champion plus 47 random genomes through the original `evaluate` path for
    20 generations' worth of rounds, without breeding, and record the teacher's rank.
  - Play 8 genomes (the teacher, two saved champions, five random genomes) on 20 common seeds each. Estimate the
    share of fitness variance that lies between genomes (the intraclass correlation) and the number of rounds
    needed for a stated reliability.
  - Cost: about 1,100 games, about 0.1 h.

### 2.3 Population size

- **For.**
  - 48 genomes search 5,872 weights (GA) or 816 connections (NEAT). Such et al. (2017) used populations near a
    thousand. LITERATURE_REVIEW section 2 records that a 48-genome GA on a survival-tick fitness is "the
    configuration Such et al. would expect to fail".
  - With 4 elites and tournament size 3, a few lucky genomes can dominate the next generation.
- **Against.** No run varied the population, so the logs have nothing to say either way.
- **Diagnostic.** Population is not separable from budget without runs. The cheapest honest test is an arm of the
  exploratory design (3.2, arm E1: population 192 at equal games). Within the diagnostics budget, D5's variance
  estimate gives the expected gain from more evaluations per genome against more genomes. Cost: included in D5.

### 2.4 Mutation and crossover

- **For.**
  - GA: each child mutates about 587 of 5,872 genes by N(0, 0.1). The initial weights have a standard deviation of
    0.143 (measured on a fresh brain, Appendix A), so a mutated gene moves about 70 percent of a typical weight.
    The expected step norm is 2.42, about 22 percent of a random genome's norm and 7.2 percent of the imitation
    champion's norm (33.80).
  - The warm GA lost the teacher's survive skill: retention 0.78 at generation 4, 0.67 at 9, 0.17 at 1,009 (F-073).
    In all three warm runs, survival share was highest in the first 50 generations and declined (0.265 to 0.228,
    0.311 to 0.238, 0.307 to 0.153).
  - Uniform crossover between two independently initialised networks mixes hidden units that play no matching role
    (the "competing conventions" problem), so it is likely to destroy function in a cold population.
  - NEAT: 816 x 0.8 x 0.1 = about 65 connection weights are re-drawn uniformly in each child every generation. That
    is a large disruption for a genome that starts fully connected.
- **Against.** A random walk of this size is recoverable when selection is informative. The cold GA did climb.
  Whether the step is too large depends on 2.2.
- **Diagnostic D6**: from the teacher as parent, breed 47 children at mutation scale 0.1, 0.03 and 0.01, plus 47
  crossover children of the teacher and a random genome. Play each on 4 common seeds and report the share of
  children that fall below the parent by more than D5's noise. Cost: about 750 games, under 0.1 h.

### 2.5 Selection pressure

- **For.** Tournament size 3 among 48, with 4 elites. Under noisy fitness, the elites and parents are partly chosen
  by luck. Elites are re-scored every generation, which helps, but on 2 fresh games. The best-to-mean fitness gap
  over the last 50 generations is 0.33 to 2.43 across runs (Appendix A). It shows spread, not how far that spread
  can be inherited.
- **Against.** Selection is neither absent nor extreme. Tournament 3 is a conventional setting.
- **Diagnostic.** There is no separate cheap test. Pressure and noise interact, and D5 plus D6 give the two
  quantities a selection-differential calculation needs (the variance of offspring fitness and its heritable
  share). Cost: none beyond D5 and D6. A run-based test belongs to 3.2.

### 2.6 Speciation and diversity (NEAT)

- **For, and strongly.**
  - In all six NEAT runs with per-generation logs, the species count was 1 in every generation but a handful (the
    share rounds to 1.000); it reached 2 only briefly, in the interface run.
  - The threshold went from 2.7 at generation 0 to its floor of 0.5 by generation 8, and stayed there in every run
    (`extra_species` and `extra_threshold`; Appendix A).
  - The distance divides excess and disjoint genes by genome size, so for an 816-connection genome it is near 0.1
    (the comment in today's `neat.py`, `speciate`). A floor of 0.5 sits above every distance in the population.
  - NEAT therefore ran as one elitist population with no protection for new structure, and still grew 30 to 235
    hidden nodes.
  - The rule was fixed in 0.10.0 (the threshold now moves by a factor of 0.9 or 1.1, with a floor of 0.001; CHANGELOG
    0.10.0, Fixed), and `tests/test_evolution_fixes.py` shows it settling at 8 species on a synthetic population.
  - No full run has used the fixed rule (H-035, untested).
- **Against.** Kohl and Miikkulainen (2009) predict plain NEAT's failure on a "fractured" decision problem like
  this one, independently of speciation (LITERATURE_REVIEW section 6). Speciation may be necessary without being
  sufficient.
- **Diagnostic D7**: 50 NEAT generations on today's code with the original six-copy settings (`learners_per_game` 6,
  `common_seeds` False, `validation_games` 2, `rotate_validation` False), on the survive lesson, logging species
  count, threshold and the distribution of pairwise distances. Pass condition: more than one species after
  generation 20 and a threshold that tracks the distances. Cost: 50 x about 5 s, under 0.1 h.

### 2.7 Initialisation

- **For.**
  - Cold GA genomes come from the MLP's Xavier-uniform initialiser with `init_scale` 0.05 and sparsity 0.1 (absolute
    mean weight 0.12, measured). Genomes are played greedily.
  - Generation 0 survived 0.13 of the game in every run (about 75 ticks), so random genomes start from a policy
    that does not drink.
  - NEAT starts fully connected (the standard start), but at 816 connections that is a large search space.
    Cascade-NEAT and the growing interface start at 264.
- **Against.** The growing interface started small and did no better (survival share 0.13 to 0.13 over 8,150
  generations). Gradient methods start from the same initialiser and learn.
- **Diagnostic D4** (random-genome control): play 5 freshly initialised GA genomes and 5 minimal NEAT genomes as
  six-copy teams on the 50000 bank, 75 games each. Also count the distinct greedy actions each genome takes over
  1,000 observations drawn from those games, to detect near-constant policies. This is also the direct test for
  section 1.4's "learned something" against random. Cost: 750 games, about 0.05 h.

### 2.8 Generations

- **For.**
  - The cold GA was still climbing when stopped. Experiment 1 reached 90 percent of its total rise at generation
    1,039 of 1,150. Experiment 2 reached it at 3,333 of 3,990, at +3.51 ticks per 100 generations.
  - A straight-line extrapolation of experiment 2, (0.6 - 0.372) x 576 / 3.51 x 100, puts the 0.6 bar about 3,700
    generations further on, about 6.5 h at 6.3 s per generation. Straight-line extrapolation of a learning curve is
    speculative.
  - Experiment 1's and experiment 2's runs ended on wall clock (1.5 (iv)).
- **Against.** NEAT's curves are flat: +0.49 to +0.97 ticks per 100 generations, 0.13 to 0.16 at 8,150 generations.
  For NEAT, more generations under the broken speciation are unlikely to matter.
- **Diagnostic D9** (log reanalysis, done here, no compute): slopes, the generation at which 90 percent of the rise
  was reached, and maxima of the 50-generation rolling mean, per run (Appendix A). A saturating-curve fit with
  intervals is a further zero-compute step for the reviewer.

### 2.9 Curriculum compatibility

- **For.**
  - Promotion is judged on 2 validation games on fixed seeds. That is a poor test for a population whose champion
    changes every generation.
  - The 1,000-generation patience forced experiment 4's cold GA off the survive lesson while it was still rising
    (90 percent of its stage-0 rise at generation 789 of 1,000). The trunk shared with experiment 2 shows the climb
    would have continued (1.5 (ii)).
  - Forced promotions then moved a population that had not learned survival onto lessons with opponents, where the
    six copies attack each other.
  - The warm GA's collapse followed a lesson change, not a population change (growth_evolution README).
  - In experiment 4, all 8 of the cold GA's promotions were forced. Once forced into later lessons, the champion
    key (stage first) sends a late-stage, unskilled genome to the tournament.
- **Against.** Experiment 1's ladder and experiment 3's plain lessons had no forced promotions and still ended
  below the bars.
- **Diagnostic D11** (log reanalysis, no compute): per-lesson survival share before and after each forced
  promotion, from `learning.json` and the retention panels already on disk. **D10** (champion-selection overfit):
  in D7's short run, plus a 50-generation GA run, save every generation's champion and replay each on 30 fresh
  seeds. Correlate the 2-game fixed-seed validation score with the 30-game score. Cost: about 1,500 games plus the
  GA's 50 generations, about 0.2 h (1,500 games at 3.8 to 4.8 a second is 0.09 to 0.11 h, plus 50 x 6.3 s).

### 2.10 Compute budget against the gradient methods

- **For a budget explanation.**
  - A GA generation plays 96 six-copy games plus 2 validation games; a NEAT generation plays 48 plus 2.
  - In experiment 2, cold REINFORCE ran 7,296 iterations in 14.48 h and won 7 of 75. The cold GA ran 3,990
    generations in 14.85 h and won 0 (`lessons_methods/results.csv`).
  - At equal wall clock, the gradient method got further. Wall clock is not equal sample count, though: a
    REINFORCE iteration's episodes are not counted on the experiment 2 page.
- **Against.** Experiment 4 gave each evolution run 11.6 to 29.3 h, of the order of experiment 2's longest gradient
  run (cold REINFORCE, 14.5 h) and in three of five runs longer, and nothing changed.
- **Diagnostic D12** (accounting, no compute): count environment steps per method from the configs and
  `mean_length`, so that budgets are compared in games and steps as well as in hours. Cost: none.

### 2.11 Premature convergence and stagnation

- **For.**
  - Entropy fell from 1.57 to 0.68 in experiment 4's cold GA and from 1.38 to 0.72 in experiment 3's GA (first
    against last 50 generations), and from 1.49 to 0.75 in experiment 3's NEAT (the page's 1.8 to 0.75 uses a different window). The populations converged on policies that die of thirst.
  - NEAT had one species throughout, so its stagnation rule (15 generations) never removed anything; the only
    species was the champion's, which is protected.
  - The highest 50-generation survival share was often reached well before the end: experiment 4 cold GA at
    generation 2,887 of 8,150; plain NEAT at 2,905. Later lessons, though, change what survival means.
- **Against.** Experiment 2's cold GA was still improving at the end (2.8). Convergence of the policy is not proof
  that the population is stuck.
- **Diagnostic D8**: the same short runs as D7 and D10, adding mean pairwise genome distance (GA) and distance
  spread (NEAT) per generation. This needs a wrapper script that reads the population each generation. It needs no
  change to the source. Cost: included in D7 and D10.

### 2.12 Diagnostics in one place

| Id | Cause | Kind | Code | Games, generations | Estimated cost |
| --- | --- | --- | --- | --- | --- |
| D1 | 2.1, 2.2 | unit test | today | none | minutes to write; no compute |
| D2 | 2.1 | reproduction check (A0) | tag `exp2-lessons`, worktree | 25 + 25 generations | about 0.07 h |
| D3 | 2.1 | champion reload | today | 150 games | under 0.02 h |
| D4 | 2.7, 1.4 | random-genome control | today | 750 games | about 0.05 h |
| D5 | 2.2, 2.3, 2.5 | fitness discriminability and noise | today, original settings | about 1,100 games | about 0.1 h |
| D6 | 2.4, 2.5 | offspring fitness | today | about 750 games | under 0.1 h |
| D7, D8 | 2.6, 2.11 | speciation and diversity, short NEAT run | today, original settings | 50 generations | under 0.1 h |
| D10 | 2.9, 2.11 | champion-selection overfit, short GA run | today | 50 generations + about 1,500 games | about 0.2 h |
| D9, D11, D12 | 2.8, 2.9, 2.10 | log reanalysis and accounting | none | none | none (D9 done here) |
| | | | | **Total** | **about 0.65 h** (rates on 0.12.x unmeasured) |

Order: D1 and D9, D11, D12 first (no compute); then D2, which validates the replication harness; then D3 to D10.
None of them may run while an experiment-6 or 7D cell is timing on the same machine. The charter pins running
experiments, and shared CPU distorts the ledgers.

## 3. The additional-seed replication

The two parts below are separate designs, with separate run names, seeds, code and reports. No table, pooled
estimate or finding combines them.

### 3.1 (a) Replication of the original configurations

**Question.** At new training seeds, do the original configurations again end below the six-copy 0.25 line and
below the survive bar? This tests whether F-071 holds beyond seed 0. It is not a test of whether better
configurations work.

**Code and settings.** Each tier runs on the code the original run recorded, in its own worktree, with the
original command from the block's page and only `--seed` changed. The recorded commits are not all the tags:

- experiments 1 and 2: their `config.json` records no commit, so `exp1-methods` (`b28469f`) and `exp2-lessons`
  (`ba0a958`) are inferred, not recorded, and D2 is what confirms them;
- experiment 3: `54a9856` with a dirty tree (`exp3-rewards-1-g54a9856-dirty`). Its package code matches the
  `exp3-rewards` tag (`8ec28c5`), but the uncommitted changes are unknown, so A2 can only ever be a replication on a
  reconstructed tree;
- experiment 4: growth_evolution at `0e0ae10` and growth_neat at `8fbef8c`. Their package code is identical to
  `exp4-growth` (`1819a90`), but the launcher fix `cc39c3d` (`run_growth.sh` settings per block) lies between, so A4
  uses the recorded commits, not the tag.

Today's code cannot replicate them:

- the 0.9.0 speciation rule was replaced in 0.10.0;
- `learners_per_game`, `validation_games`, `common_seeds` and `rotate_validation` have new defaults;
- the lessons' bars and criteria changed in 0.10.1 to 0.11.0.

Python and numpy stay as in the environment (numpy 1.26.4). D2 must reproduce seed 0's rows exactly before any new
seed runs. If it does not, the tier is relabelled "replication on a reconstructed environment".

**Budgets.** Generation counts, not wall clock (1.5 (iv)): each new seed runs to the original run's final
generation count (for experiment 2: 3,990, 2,270 and 4,375). The original 150-generation first budget and the win
criterion stop rule are kept.

**Seeds.** 1 to 4. No evolution run has used them, and STATS_AUDIT section 4 proposes seed 1 for this cell. The
warm GA's teacher is retrained at each seed by the original `--pairs` pipeline (imitation costs 0.04 to 0.06 h). This
replicates the pipeline, not the GA alone from one fixed teacher.

**Why four.** With seed 0 that makes five runs per configuration. If none of the five reaches the line, the
one-sided 95 percent upper bound on the per-run chance of reaching it is 1 - 0.05^(1/5) = 0.45. Seven new seeds
(eight runs) would give 0.31. Four is a cost choice, stated as the precision it buys, not a rule
([RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) 2026-12-12 item 1: no arbitrary seed count). The statistical
reviewer may prefer a different number.

**Measurements, per run.**

- Primary: team wins of 75 on the 50000 bank, the bank every original champion played, so that the numbers compare
  like for like. Each run is read against 0.25 with its Wilson interval.
- Secondary:
  - survival share at generation 1,000 on the survive lesson, against the seed-0 values of 0.165 (GA) and 0.153
    (NEAT) for experiment 2's trunk (`trunk_cost.py`);
  - survival share and stage at the final generation;
  - species count and threshold (NEAT);
  - retention where it is logged.
- If tier 2 of 7D has not already done it, each champion is also played on a fresh bank, reported apart. P8's rule
  keeps the 50000 bank out of confirmatory claims.

**Decision categories (proposed for the reviewer).**

- "Replicates": every new seed's champion has its Wilson upper bound below 0.25, and no cold-started run passes the
  survive lesson on its own bar (a forced promotion is not a pass).
- "Does not replicate": any new seed's champion has its point estimate at or above 0.25, or any cold-started run
  passes the survive lesson on its bar.
- "Mixed": anything else.

The survive criterion applies to cold-started runs only. The seed-0 warm GA passed the survive lesson within five
generations in experiments 2 and 4, so a warm run passing it is the original behaviour, not a failure to replicate.
"Survival share at the final generation" is not used, because by then most runs are on later lessons where survival
share means something else.

The grade then follows the refined framework (item 5): direction, precision and replication are reported, not a
single p-value.

**Tiers, with costs at the measured rates.** The costs are the logged `train_seconds`, or the generation count times
the median generation time where stalls inflate the log, times four seeds. Tournaments add about 0.02 h per champion.

| Tier | Configuration | Runs per seed | Hours per seed | 4 seeds | Recommendation |
| --- | --- | --- | --- | --- | --- |
| A0 | experiment 2, seed 0, 25 generations of GA cold and NEAT (D2) | 2 short | 0.07 | n/a | first; inside the pilot cap |
| A1 | experiment 2 (lessons): imitation, GA cold, GA warm, NEAT, to the original generation counts | 3 (+ imitation) | 17.8 at median rates (6.98 + 4.65 + 6.14); 44.6 as logged with stalls | 71 (up to 178) | the core replication; the configuration with the longest clean climb |
| A1-short | experiment 2 truncated at 1,000 generations (the trunk shared with experiment 4) | 3 | 4.9 at median rates (1.62 + 2.05 + 1.20) | 19.5 | the cheapest replication; for the cold GA and NEAT it replicates experiment 4's survive phase and experiment 2's first quarter (the warm GA shared only 10 generations). Its read-out is the generation-1,000 survival share; its truncated champions have no seed-0 tournament counterpart |
| A3 | experiment 1 (opponent ladder): GA cold, GA warm, NEAT | 3 | 6.6 (2.00 + 2.38 + 2.21) | 26.4 | contains the only wins (warm GA 2 of 75) |
| A2 | experiment 3 | 2 | 13.7 | 54.8 | defer: its named lever was unread (1.5 (i)), so replicating it re-tests hidden 16 and three rounds only |
| A4 | experiment 4 (five evolution runs) | 5 | 87.2 | 349 | defer until the diagnostics; its survive phase is A1-short |

A minimal package is A0 + A1-short + A3, about 46 h. A fuller package is A0 + A1 + A3, about 98 h at median rates.
Both need the owner (section 5). The hours are historical, on the tagged code and the same M1. That code predates
0.12.0's faster arena, so the historical rates should hold. They are not measured for these tags on today's machine
state, and D2 measures them.

### 3.2 (b) Improved configurations: a separate exploratory design

**Question.** Which changes, if any, let an evolutionary method learn the survive lesson? This is exploratory. Its
results are leads, never evidence about F-071.

**Base.** B0 is today's code with today's evolution defaults: one learner per game, common seeds, 6 rotating
validation games, the fixed speciation rule, the 0.11 criterion with its margin. Seeds 41 to 45, kept apart from
(a)'s seeds and from experiments 5 and 6's seeds (16 to 30).

**Arms.** One change each from B0, GA unless stated:

| Arm | Change | Cause tested | Engineering needed |
| --- | --- | --- | --- |
| E0 | B0 itself, GA and NEAT | 2.6 (H-035), 2.2 (one learner, common seeds) | none |
| E1 | population 192 at one round per generation (192 games a generation, twice B0's 96 at two rounds; equal games per generation is impossible, since rounds cannot fall below 1). Read at generation 150 against E0 at 300 (equal total games) as well as at 300 | 2.3 | none |
| E2 | fitness = the lesson's metric (survival share on survive) | 2.2, 1.5 (i) | wire `days_weight`/`kills_weight`, or a metric fitness, into voting mode (plan first: it touches `genetic.py`, its docs page and tests) |
| E3 | warm GA, mutation scale 0.01 to 0.025, elites 25 percent (a bundle, not one change: needs a warm B0 arm, E0-warm, as its comparator) | 2.4 (H-060) | none |
| E4 | NEAT, weight replacement 0.01 and minimal start on the growing interface (a bundle of two changes, labelled as such) | 2.4, 2.7 | none (config) |
| E5 | evolution strategy with antithetic sampling and common random numbers (Salimans et al. 2017) | 2.3, 2.4, 2.5 | a new trainer (plan and review first) |
| E6 | hybrid: each genome gets k PPO updates before scoring (Lamarckian) or the GA searches PPO's hyperparameters (population-based training) | section 4 | a new trainer (plan and review first) |

**Screening.** 300 generations on the survive lesson only, one seed (41) per arm. Primary: survival share over
generations 251 to 300 against E0's, reported with the generation-to-generation spread. An arm advances to five
seeds only by a rule written before any arm runs, for example "the arm's mean over generations 251 to 300 exceeds
E0's by more than twice E0's between-generation standard deviation". Every number is labelled exploratory.

**Cost.** E0 (GA and NEAT), E0-warm, E2, E3 and E4 at 300 generations: about 0.5 h each at population 48, at the
historical six-copy rate of about 6 s a generation (unmeasured on 0.12.x; one-learner survive games are shorter than
the six-copy ones). E1 plays twice the games, about 1 h. In total about 4 h, before E5 and E6, which need
engineering first. All of it needs the owner.

## 4. How this should inform the roadmap rather than remove from it

The roadmap places constructive learning in v0.18.x (growth against fixed size at seeds, complexification, pruning,
weight inheritance, hybrid neuroevolution with gradient steps), and population evolution, coevolution and
quality-diversity in v0.22.x and on ([RESEARCH_ROADMAP.md](../RESEARCH_ROADMAP.md)). F-071 and F-072 bear on them in
five ways:

1. **They set a minimum standard for any evolutionary arm.** One learner per game, common random numbers, at least
   6 rotating validation games, a fitness the code is tested to read (D1), speciation verified in the logs (D7's
   pass condition as a gate), and budgets stated in games and steps as well as hours. A v0.18 or v0.22 arm without
   these would repeat the pre-0.10 configuration, not test the method.
2. **An ES baseline comes before any statement about evolution's fit to this problem.** The phrase "evolution is
   the wrong tool for a 5,872-weight network" ([full_methods README](../../../results/full_methods/README.md),
   conclusion) is not supported by these runs. Arm E5 is the literature's expected baseline.
3. **The growth results are leads for constructive learning, not refutations.**
   - Cascade-NEAT's frozen structure held the survive replay between 0.20 and 0.23 across nine promotions, while the
     unfrozen runs drifted down (growth_neat README, Retention). That is a retention mechanism to test where the
     population is learning.
   - Plain NEAT pruned its start from 816 to 423 enabled connections, a pruning baseline v0.18's pruning item can
     use.
   - Both were measured under one species and are one run each.
4. **Hybrid methods start from what works.** PPO and REINFORCE learn here. A hybrid that places evolution in the
   outer loop (population-based training over PPO's hyperparameters, or Lamarckian genomes refined by PPO steps)
   tests evolution's contribution without asking it to find a drinking policy from random weights. The warm GA's
   retention loss (F-073) says such a hybrid needs small mutation or frozen structure, which is H-060 (untested).
5. **What would justify deprioritising evolution.** Only all three together: section 3.1 replicates; section 3.2's
   E0 fails to pass the survive lesson and E1, E2 and E5 all fail to beat E0's survive curve under clean diagnostics; and D5 shows a fitness that ranks
   genomes reliably. Until then evolution is a programme whose first configuration failed for reasons partly
   identified.

## 5. Compute: what fits inside the authorisation and what needs the owner

The standing authorisation is two aggregate machine-hours for newly launched pilots, with no paid compute
([RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md), Compute). COMPUTE_BUDGET.md section 5 records 0.64 h of it used by
experiment 6's pilot (1.36 h remaining at that entry). The 296 h allocation is for experiment 6. The 7D allocation
is 4 h, tracked apart. Savings against either are not authorisation for new campaigns (COMPUTE_BUDGET.md, the
owner's rule on savings). The owner's evening instruction of 2026-12-12 (RESEARCH_DECISIONS.md) adds: preserve the
remaining compute until 6D, 6E and 7D are evaluated. Nothing below that draws on the pilot cap runs before then
unless the owner releases it.

**Fits inside it:**

- this design, the reanalysis already done (D9), and the accounting (D11, D12);
- writing D1 as a test (engineering, no compute);
- diagnostics D2 to D8 and D10, about 0.65 h estimated, if the owner confirms that the pilot cap still has the
  recorded 1.36 h and that these diagnostics may draw on it, on an idle machine between scheduled cells;
- re-tournamenting the nine NEAT and eight GA champion files on the fresh bank, if 7D's rule A admits tier 2. That
  runs inside 7D's own 4 h ([EXP7D_DESIGN.md](EXP7D_DESIGN.md), tier 2) and needs no new authorisation.

**Needs the owner:**

- every replication tier beyond A0: A1-short 19.5 h, A3 26.4 h, A1 71 h, A2 54.8 h, A4 349 h;
- the exploratory screening in 3.2, about 5 to 6 h before E5 and E6;
- any code change that alters a trainer's behaviour (E2's fitness wiring, the ES and hybrid trainers). Those also
  need a numbered plan under the planning gate;
- the text of F-071, F-072 and F-073, H-038's status, and the growth_evolution and rewards_evolution pages, which
  section 1.5 shows need correcting. Under the audit process an independent agent applies changes to findings, with the
  originals kept.

## 6. Open items for the reviewer

1. Cross-check 1.5 (i) against `git show 54a9856:hunger_games/training/genetic.py`, lines 382, 521, 567 and 584,
   and against today's lines 581 and 676. Confirm that no other path read `days_weight` in voting mode.
2. Cross-check 1.5 (ii) with `configs_and_overlap.py`, and decide whether the duplicated trunks change the
   F-071 grade's wording. They bear on the owner's alternative reading, not on the preliminary grade.
3. Decide whether F-071's count should be eleven (the four `results.csv` files) or fourteen (adding growth_neat),
   and make the Numbers line and the audit row agree.
4. Review the four-seed choice and the proposed decision categories in 3.1.
5. Confirm with the owner whether the pilot cap's remaining 1.36 h may fund D2 to D10.

## Appendix A. Reanalysis scripts and outputs (read-only)

All three scripts read `results/*/runs/*/learning.json` and `config.json` and write nothing to the repository. They
live under `/private/tmp/claude-501/s/244638631281/scratchpad/evolution/`, which is scratch space that a reboot can
clear. A reviewer who wants them kept should copy them into `analyses/scripts/`.

- `reanalyse.py` gives, per run: median and mean seconds per generation; survival share over the first and last 50
  generations and the 50-generation rolling maximum; the stage-0 slope and the generation at which 90 percent of the
  stage-0 rise was reached; first and last training fitness and the best-to-mean gap; the champion's training
  fitness against its validation score and their correlation; entropy; and for NEAT the species count, threshold,
  hidden nodes and connections. Output: `reanalyse_out.txt`.
- `configs_and_overlap.py` prints each run's trainer settings and reward block, and the length of the
  byte-identical prefix for every pair of runs. Output: `configs_out.txt`.
- `trunk_cost.py` (output not saved; rerun by the reviewer) gives the hours of the first 1,000 generations, their median and maximum seconds, and the survival
  share over generations 951 to 1,000 and 0 to 49.

Rerun: `python3 <script>` from any directory. The scripts read the space-free path
`/private/tmp/claude-501/hg-repo/results`. The genome-size and weight-scale figures in 2.4 and 2.7 came from a
one-line call to `create_brain("neural", ...)` on a fresh `SimulationConfig` (5,872 weights, standard deviation
0.143; hidden 16: 1,088) and from the imitation champion's `champion.json` in
`results/growth_evolution_plain_20260921_201156/runs/imitation_20260921_201430/` (norm 33.80).

## Review (2026-12-12, independent reviewer)

Verdict: **approve with the fixes below applied**. The scope statement matches F-071 and F-072 as now graded
(preliminary, scoped to the implementations and configurations tested) and the owner's item 4: it claims neither
that nothing was learned nor that evolution fails in general. Replication of the original configurations (3.1) and
improved configurations (3.2) are kept apart, with separate seeds, code and reports. Nothing was trained or tested;
`results/` was only read; git state was not changed. `trunk_cost.py` was rerun read-only.

**Verified as written.**

- Fact (i): at `54a9856`, `days_weight` and `kills_weight` are read only through `fitness_of`, called at lines 382
  (self-play `evaluate`) and 584 (self-play validation); the voting paths score `o["return"]` (lines 521 and 567).
  The same at `1819a90` (541, 591, 608), at `0e0ae10` (identical package code), at `b28469f` and `ba0a958`, and
  today (581, 676). No other `.py` file reads either weight at `54a9856` or today. Experiment 3's GA config has
  `opponents` "voting", `kills_weight` 0, `days_weight` 3. Confirmed.
- Fact (ii): `configs_out.txt` shows the four overlaps as stated (1,000, 1,000, 1,000 and 10 generations).
- Fact (iii): `elite_count = max(1, int(0.1 * 48))` = 4 at every tag and today (line 661 at `1819a90`); the
  growth_evolution page (lines 19 and 32) says five kept and 43 of 48; F-073 says 43 of 48.
- Fact (iv): `extended_iterations` and `extended_time_budget` are 1,000 / 7,200 s and 16,000 / 50,400 s.
- Table 1.1: every generation count, training hour (`train_seconds`), team win rate and tournament survival matches
  the five blocks' `results.csv`; totals 60,956 generations and 152.2 h. 2 of 825 and STATS_AUDIT lines 174 and 644
  as cited. Reward blocks, GA and NEAT settings, the 0.9.0 threshold rule (step 0.3, floor 0.5) and NEAT's
  per-connection weight mutation match the code and configs. Reanalysis figures in 1.3, 1.4, 2.2, 2.4, 2.6, 2.8 and
  2.11 match `reanalyse_out.txt`. CHANGELOG version attributions (0.7.0, 0.9.0, 0.10.0, 0.11.0) are correct.
- Costs: A1 (17.8 h a seed at median rates, 44.6 logged), A1-short (4.9), A3 (6.6), A2 (13.7), A4 (87.2) and the
  packages (46 h, 98 h) recompute from `results.csv` and the median seconds. The 0.12.x rate is marked unmeasured.

**Fixed (high).**

1. 3.1 said every tier runs on the experiment's git tag. The recorded commits differ: experiment 3 ran on
   `54a9856` with a dirty tree, experiment 4 on `0e0ae10` and `8fbef8c` (package code identical to `1819a90`, but
   the launcher fix `cc39c3d` lies between), and experiments 1 and 2 record no commit. Now stated per experiment.
2. The decision categories would have classified seed 0 itself as "does not replicate": the seed-0 warm GA passed
   the survive lesson in five generations in experiments 2 and 4. The survive criterion now applies to cold-started
   runs only, judged on a pass of the bar, not on the final-generation survival share.

**Fixed (medium).**

3. Today's voting-return line is 581, not 588 (1.5 (i) and section 6).
4. 2.1 said warm REINFORCE had the same wall clock; it ran 52 iterations in 136 s.
5. 2.10 said experiment 4's runs had more time than any experiment-2 gradient run; two (13.5 h, 11.6 h) had less
   than cold REINFORCE's 14.5 h.
6. E1's "equal games per generation" is impossible at population 192 (rounds cannot fall below 1); E1 is now one
   round, read at equal total games too, and the 3.2 cost recomputed to about 4 h.
7. Section 4 item 5 required E0 to beat itself; reworded.
8. Section 5 omitted the owner's evening instruction to preserve compute until 6D, 6E and 7D are evaluated.
9. "Byte-identical" overstated what was compared (three logged floats, not genomes); reworded.
10. 1.5 (i) said experiment 3's only real changes were hidden size and rounds; package code also moved between
    `ba0a958` and `54a9856`, on a dirty tree.
11. H-038 (status not_supported) rests on the unread lever; added to the corrections the owner must approve.
12. A1-short replicates experiment 4's trunk only for the cold GA and NEAT, and its truncated champions have no
    seed-0 tournament counterpart; stated.
13. E3 and E4 change more than one thing; labelled as bundles, with a warm B0 comparator for E3.

**Fixed (low).** Kohl and Miikkulainen are in LITERATURE_REVIEW section 6, not 3; experiment 3 NEAT entropy taken
from the reanalysis (1.49 to 0.75) with the page's window noted; the cascade champion's 74 of 180 dehydration
deaths added; "two" scripts corrected to three; the "lesson's own metric" quote attributed to the page; D10 cost
0.15 to 0.2 h and the diagnostics total to 0.65 h; experiment 1's ladder noted as having no survive lesson; the
species-count wording made consistent with the interface run's brief second species.

**Not fixed, for the author or owner.**

- Open item 3 (eleven or fourteen champions in F-071) stays open; the reviewer's view is that the audit row
  should keep eleven (its source files) and the Numbers line should say which three growth_neat runs it adds.
- The 4.3 to 8.6 s a generation band and the 3.8 to 4.8 games a second band are historical and lower-bound
  respectively; every compute figure here should be re-read once D2 measures the tagged code's rate.
- Whether growth_evolution's first-budget NEAT matches growth_neat/plain's first 150 generations remains unchecked.
- The reanalysis scripts live in scratch space; copy them into `analyses/scripts/` before any finding cites them.
