# Experiment 7 readiness: where it stands, the champion payoff matrix, and staged next steps

Status: **plan; launches after independent review under the standing mandate of 2026-12-26; nothing here has been run.** Evidence grade: design. Written 2026-12-25
under the owner's item 10 of that date ([../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)): experiment 7 and
multi-agent research are a next major priority, with the champion payoff matrix as a central artefact. It reads
[EXP7_DESIGN.md](EXP7_DESIGN.md), [EXP7D_DESIGN.md](EXP7D_DESIGN.md), [EXP7D_PRERUN_CHECK.md](EXP7D_PRERUN_CHECK.md),
[../analyses/EXP7D_RESULTS.md](../analyses/EXP7D_RESULTS.md), F-081 and
[OPPONENT_POOL_ARCHITECTURE.md](OPPONENT_POOL_ARCHITECTURE.md), and it takes the questions (RQ-013, RQ-015,
RQ-049, RQ-050, RQ-054, RQ-058, RQ-059, RQ-061 to RQ-067) from them. Machine-hour figures are design estimates
unless a source is named; the 135.92 elapsed hours (stage 2 ceiling 33 h, reserve 40 h, exploratory 62.92 h) and its reserve framing are superseded: the 2026-12-26 mandate has no compute cap, and the budget is ROADMAP_JUNE_2027.md section 4. 6F stage 2 has finished (12 of 12 runs, accepted 2026-12-26), so the no-machine-time restriction no longer applies; every run is followed by a 210 s cooldown. **This plan is pending the roadmap's work packages:** W03 (fresh-bank replay, payoff matrix, retention panel), W29 (7A copy-count pilot), W61 (reduced league and 7C), and the engineering package E09 (two-policy games) they depend on.

## 1. Where experiment 7 stands

| Stage | Question | State | Code needed |
| --- | --- | --- | --- |
| 7D first pass | rank every saved champion on a fresh bank; solo and six-copy team structures | **done** 2026-12-12, 2.0 h of its 4 h; F-081; C2 inconclusive (+0.072, -0.029 to +0.173), 35 of 173 champions above 1/24 solo, one team above 6/24 | none |
| 7D second pass | panel round robin and pairwise outlast (the payoff matrix, section 3) | **not started**; needs two or more different policies in one game | P1 heterogeneous-slots slice |
| 7A | copy count K of 1, 3, 6 at equal episodes and equal wall clock (RQ-061, RQ-062) | designed, not run | P4 (copy, field, validation options), P5 (transition counter) |
| 7B | mechanism of a copy-count effect (RQ-063) | designed, not run | P23 copy-aware telemetry, P4 friendly-fire flag |
| 7C | opponent pools: recent checkpoints, historical league, archetypes (RQ-064) | designed, not run | P1 with its sources, P6 checkpoints, a decision on 6C's promotion reset |
| 7E | generalisation to held-out co-player fields (RQ-065) | designed; uniform fields (cowards, brawlers) can run on today's episode code, the league field needs P1 | P1 slice for the league field |
| 7F | exploitability pilot (RQ-067) | proposed, optional | P1 with a one-member pool |

**What is built.** On the branch `dev-0.13.0` (commit 557eae6, release 0.12.1 plus 0.13.0 work; **not merged to main**,
which is at 0.12.3): P2 (per-game and per-copy outcome tables), P8 (the held-out seed bank module
`hunger_games/research/seeds.py`, banks registered) and P3 (`experiments/cross_tournament.py` with the `solo` and
`team` structures, hash deduplication, manifest provenance, the ranking helper `hunger_games/research/ranking.py` with
Wilson intervals, Bradley-Terry fit and bootstrap). Its `panel` and `pairwise` structures parse but are refused at run
time ("requires the heterogeneous-slots slice of P1"). The 7D run used it. `git ls-tree` of that branch shows no
`pool.py` and no checkpoint writer, so P1, P6 and the checkpoint source do not exist; P4, P7, P9 and P23 were not
found there either. Whether 0.12.3's recording of environment steps and learner decisions covers part of P5 was not
checked for this page.

**What is missing, in dependency order** (EXP7_DESIGN.md section 6 and PREREQUISITE_GRAPH.md): (1) the merge decision for
`dev-0.13.0`; (2) the P1 heterogeneous-slots slice (an eighth job-tuple field and a per-slot brain factory in
`play_rl_episode`, `hunger_games/training/reinforce.py` lines 293 to 312, golden check unchanged), 1 to 2 days;
(3) analysis functions for the payoff matrix (section 3), which are new code with hand-checkable tests; (4) P6
checkpoints, P4, P5, P1's sources, P23, P9 for the training stages. The owner's decision 15 forbids behaviour changes
inside an active confirmatory experiment: (2) and (4) touch the training path and wait for stage 2 to finish.

**Seeds.** S3 = training seeds 31 to 38 is registered as `train_s3`, status `fresh`, the reserve of EXP7_DESIGN.md
2.2. S1 is 16, 19 to 22 (spent), S2 is 23 to 30 (6D). 6F used 39 to 46. Whether S2 counts as touched for a selection
decision by experiment 6 (the schedule is now the working configuration) decides whether 7A's control can be reused
or must be rerun on S3 (section 5, decision 2).

**What 7D already changes.** The leaderboard of F-081 is one column of any larger game. Its numbers also bound the
next design: the 64-game kind's team rate has sd 0.096 across champions (design planned 0.059), so champion-level
claims need either more champions per group or more seeds per setting; and the one team above 6/24, `decay_slow_s22/ppo`
(63 of 150), is probably over-stated by selection (EXP7D_CHAMPION_CONFIRMATION.md).

## 2. The owner's topics: what each needs, and where it sits

| Topic | What it asks | Home | Needs | Comment |
| --- | --- | --- | --- | --- |
| Learner copy counts | does K = 1, 3, 6 current-policy copies per game change what cold PPO becomes | 7A, 7B (RQ-061 to RQ-063) | P4, P5, P23; a control decision | K copies change games per update (64/K) and the field; equal-episode, equal-transition and equal-wall-clock readings are kept in separate tables (EXP7 2.5) |
| Fixed against adaptive opponents | does a field that changes with the learner beat 23 fixed voters | 7C (RQ-064) | P1, P6 | the criterion and validation stay on 23 voters at K = 1 so the bar does not move |
| Self-play | the learner against recent copies of itself | 7C "recent" arm | P6, P1 `recent` source | primary outcome measured on the fixed field, because strength against one's own history cycles (Hernandez 2019, as recorded in LITERATURE_REVIEW_ADDENDUM.md section 4, inspected from an abstract) |
| Historical checkpoints | a league of saved champions or snapshots | 7C "league" arm; fictitious self-play with sampled past policies (Heinrich 2015) | P1 `league` source with a seed-exclusion rule | league members were chosen on the legacy bank; the league carries that selection |
| Diversity | does opponent variety, not strength, matter | 7C archetype arm; payoff-matrix redundancy (section 3) | P1; ratings from the matrix | measure variety by behaviour descriptors and by the matrix, not by a label |
| Population composition | how many of which opponents | mixture weights in the pool spec (OPPONENT_POOL_ARCHITECTURE.md 2.6) | schema only now | pure arms first (control, recent, league, archetype); mixed arms only if two help |
| Coevolution | the learner's own population is the pool, updated by fitness | domain J; `PoolUpdater` protocol (OPPONENT_POOL_ARCHITECTURE.md 2.9) | after 7C; GA and NEAT audited first (decision 11) | no implementation proposed here |
| Cross-tournaments | every champion against every other | 7D second pass (section 3) | P1 slice | the central artefact |
| Unseen-opponent generalisation | do champions keep their rate against fields they never met | 7E (RQ-065); Melting Pot template (Leibo 2021, LITERATURE_REVIEW.md section 7) | uniform fields now, league field after P1 | the anchor of 7D E6 shows block fields are not exchangeable with voters: non-learning controls win 0.07 there |
| Individual against population competence | is a six-copy win rate one tribute's skill | 7A and 7B; the team structure already played; RQ-054 on the unit | P2 rows (built) | exact identity: team rate = K x mean individual rate. For `decay_slow_s22/ppo` the team rate 0.420 is 0.070 a copy against 0.180 alone: the copies take wins from each other. Per-copy rows already exist in 7D's `team_copies.csv`, so a first descriptive table costs no games |
| Non-transitivity | cycles among champions | the payoff matrix; RQ-066, H-098 | P1 slice | falsifiable prediction from the spinning-top model; see the caveat in section 3.5 |

## 3. The champion payoff matrix

### 3.1 What it is

An **empirical game** (Wellman 2006, cited in LITERATURE_REVIEW.md section 7 as "estimate a game's payoff matrix over a
finite set of sampled strategies by simulation, then analyse it with game theory") whose strategies are the saved
champions and whose payoffs are measured by playing them against each other in the simulator. The central object is a
matrix M with one row and one column per champion. The entry M[A, B] is the probability that A outlasts B in a game
that holds one copy of A, one copy of B and 22 default voting brains, with the seeds, seat positions and field fixed
and recorded. A second layer stores the same games' other payoffs: each copy's win, finishing rank and survival time.
A win is one of 24 and too sparse to pair on (EXP7 2.4), so "outlasts" is the primary entry and the others are
secondary.

It is **not** what `payoff.csv` in the 7D folder holds. That file is one row per champion: its rate against a fixed
field and the excess over chance. It is one column of the matrix' meaning (the champion against voters) and carries no
information about champion against champion. The name collision should be settled before the matrix is written
(proposal: the new file is `matrix.csv`).

### 3.2 How it is built from the existing tournament code

| Step | Existing piece | New piece |
| --- | --- | --- |
| Member list with hashes, bank, structures | `experiments/cross_tournament.py` manifest (`champions`, `seed_bank`, `structures`), `dedupe` | none; the `pairwise` structure is already parsed |
| Two policies in one game | `run_jobs` and the job tuple `(config, scenario, spec, learner_ids, seed, greedy, record)` | **P1 heterogeneous-slots slice**: an `opponents` job-tuple field and a per-slot factory, with a seat-permutation rule so slot index is balanced |
| Per-copy rows (survival, rank, kills, win) | P2 `tournament_rows`, `write_outcomes`, `read_outcomes`, `verify` | a column naming the opponent member ids per slot |
| Counts per pair, intervals, bootstrap | `hunger_games/research/ranking.py`: `paired_counts`, `sign_flip_p`, `outcome_matrix`, `bradley_terry`, `bootstrap_bradley_terry`, Wilson intervals | functions for alpha-rank, Nash averaging, cyclic triples, each with a hand-checkable test case, as `docs/research/ranking.md` already instructs |
| Reproducibility | seed banks with `check_disjoint`; manifest sha256 frozen before play (the 7D freeze procedure) | a new bank for the second pass, declared before play; the pairwise subset is chosen on legacy-bank data, not on T2 (EXP7D_DESIGN.md section 8 raises the selection problem) |

The pairing is by game: in a pairwise game both champions face the same map, voters and dice, so the outcome for the
pair is one observation of a three-outcome variable (A outlasts B, B outlasts A, simultaneous elimination counted as
a half to each). Pairs share champions and a bank, so cells are dependent; intervals come from the model's information
and a bootstrap over seeds, not from pooled games (LITERATURE_REVIEW_ADDENDUM.md section 4).

### 3.3 Cost per entrant pair

Rates measured in 7D at six workers on a free machine: 22.6 games a second with one neural entrant among voters, 18.7
with six. Per neural player that is about 0.009 s extra a game (arithmetic from those two figures, unmeasured at two
entrants), so a pairwise game is estimated at 22 games a second, **0.045 s a game**: 6.8 s a pair at 150 games, 3.4 s at
75. Unordered pairs, one game scoring both orientations.

| Members | Pairs | Games a pair | Hours |
| --- | --- | --- | --- |
| 10 (pilot) | 45 | 150 | 0.09 |
| 30 (EXP7 plan) | 435 | 150 | 0.8 |
| 40 | 780 | 150 | 1.5 |
| 60 | 1,770 | 150 | 3.3 |
| 100 | 4,950 | 75 | 4.7 |
| 173 (every distinct tier-1 file) | 14,878 | 75 | 14.1 |

The design's 3 to 10 hours (EXP7 3.4) held at 5 games a second; 7D measured three to four times faster. At 150 games
a cell's standard error is about 0.04 at 0.5, so a pair is called only where M departs from 0.5 by more than about 0.08
(two standard errors); a matrix of near-0.5 cells shows nothing. Panel round robin (one champion among 18 voters and
five fixed panel members): 40 champions x 150 games at the six-neural rate is 6,000 games, 0.09 h.

### 3.4 What it enables

- **Rankings that are not "wins against the voting brain".** Nash averaging (Balduzzi, Tuyls, Perolat and Graepel
  2018, "Re-evaluating evaluation", arXiv:1806.02643; abstract opened for this page) weights agents by a maximum-entropy
  Nash equilibrium so that adding redundant opponents does not change the ranking, which is the right guard against a
  league full of near-copies of the same champion (the batch64 and 6B to 6C 64-game champions are such a family).
  alpha-Rank (Omidshafiei and others 2019, arXiv:1903.01373; abstract opened) ranks strategy profiles by an
  evolutionary Markov chain, applies to symmetric and asymmetric empirical games, and runs in polynomial time where a
  Nash equilibrium of a general-sum game is intractable. Both are run, plus the Bradley-Terry fit of the design, with
  alpha-rank's ranking-intensity parameter swept and reported, not chosen after the result (EXP7 section 8).
- **Cycles.** The spinning-top model (Czarnecki and others 2020, "Real world games look like spinning tops",
  arXiv:2004.09468; abstract opened) says real games have a transitive strength axis and a cyclic layer widest at
  intermediate strength. The test of H-098 is a count of cyclic triples against the count expected from a bootstrap of
  a transitive fit. The archetype result (cowards are hunted, brawlers are not, F-064) is one such triple in a block
  field.
- **Frequency dependence.** A champion's payoff depends on who else is in the game. The `team` structure already varies
  K at fixed field; the panel structure varies who fills five slots; together they give payoff as a function of
  composition. A champion whose rate rises when its own copies are rarer is frequency dependent, which is the
  individual-against-population question in measurable form.
- **Specialisation.** Join the behaviour descriptors (7D E3) to the matrix: does a champion that flees when hurt beat
  hunters and lose to brawlers? Pre-declare the descriptor set before reading any cell.
- **Exploitability bound.** The best response within the saved set against a champion is a lower bound on how much it
  loses; a trained exploiter (7F) goes further.

### 3.5 Why one leaderboard is not enough, and one caveat the matrix has

A single ranking against 23 voters is one column of the game. It cannot show a cycle (a transitive-looking order says
nothing about cycles, EXP7D_RESULTS.md section 5). It is field dependent: in 7D E6 the coward champion won 24 of 150 in
cowards and 25 in brawlers while the brawler champion won 5 and 1, and non-learning controls win about 0.07 in both
block fields against 1/24 in the voter field, so rankings in different fields are not interchangeable. It confuses
individual and team competence: 7D E2 found Spearman 0.80 between solo and team rates but large disagreements
(`frontier_decay1_kill2_s20/imitation` solo 3, team 31). And it is a weak reference: five imitation controls at chance
cannot say whether "beats the control" means skill (RQ-058).

**The caveat.** In a 24-tribute game with two entrants and 22 voters, the entrants meet rarely, so "A outlasts B"
may mostly reflect each one's own survival, and the matrix may be nearly rank one by construction. A transitive result
would then be partly an artefact of how seldom the two interact. Three checks belong in the pilot before the full
matrix is trusted: (i) the share of games in which A and B have any combat encounter, from the P2 telemetry counts;
(ii) the same matrix on a smaller field, which changes the game and its chance lines, so it is a sensitivity arm and
not a replacement; (iii) multi-entrant games with six to eight different champions among voters (the panel structure
widened). If (i) is low, the owner should decide whether the empirical game is defined at 24 players or at a smaller
field before the full run.

I opened only the three abstracts above. Details such as Nash averaging's restriction to antisymmetric (zero-sum)
matrices and how alpha-rank takes n-player profiles were not read; the project's review says alpha-rank is the one built
for n-player general-sum games, but that is an inference to be checked in the paper's text before the analysis is
frozen. A 24-player game with a single winner must be reduced to a two-sided or n-player table first, and which
reduction is used is part of the design.

## 4. Staged next steps, with hours and decision gates

Hours are design estimates, not charged to any pool (superseded; see the roadmap's section 4 and work packages W03, W29, W61). They exclude the 210 s cooldown after each run.

| Stage | Content | Hours | Gate to the next stage |
| --- | --- | --- | --- |
| 0. Prepare (no stage-2 contention) | review of 7D second-pass design; merge decision for `dev-0.13.0`; write analysis functions and tests (alpha-rank, Nash averaging, cyclic triples, on synthetic matrices with known answers: a transitive chain, a rock-paper-scissors triple, a redundant copy); draft manifest | 0 | independent review of the design and of the functions; owner approves the P1 slice and its golden check |
| 1. P1 slice, then the pilot matrix | 10 champions chosen on legacy-bank data (the retrospective's candidates and the legacy top), 150 games a pair, encounter-rate check (3.5) | 0.1 to 0.3 | the matrix is not a rank-one artefact (encounter share and cell spread reported); owner chooses the field size |
| 2. Full matrix and panel | 40 champions, 150 games a pair, plus the panel; Bradley-Terry, Nash averaging, alpha-rank, cyclic-triple count, behaviour join | 1.5 to 3 (band 1 to 6) | H-098 reported with its interval; if cycles are absent the matrix still ranks the library for pool design |
| 3. 7E held-out fields | about 40 champions x 4 fields x 150 games (block fields run at 2.6 to 2.7 games a second, voter fields at 17 to 23) | 1.5 to 3 | which fields discriminate |
| 4. 7A pilot | K = 6 against the control on S3, three seeds (31 to 33), equal episodes; 6D's mean cell cost was 41.46 h over 32 cells, 1.3 h, a lower bound for K 6 that includes schedule runs finishing early | 6 to 12 | whether the equal-episode difference is detectable at three seeds; sd re-estimated |
| 5. 7C pilot | league and recent arms against a control, three seeds each, after P1 sources and P6 | 12 to 27 | a registered effect size; only then a request for a confirmatory stage |
| Reserve item, separate | fresh-panel confirmation of the 63-of-150 champion (EXP7D_CHAMPION_CONFIRMATION.md) | 0.25, plus 210 s cooldown per run (see that page) | independent review, then launch |

Stages 1 to 5 sum to about 21 to 45 h before cooldowns and before any other claim on the roadmap's budget. The full EXP7
programme at eight seeds (220 h, band 185 to 295, EXP7_DESIGN.md section 5) is not affordable from either reserve and
is not proposed; every stage after 3 is a pilot whose purpose is to size a confirmatory request.

## 5. What needs the owner's approval (as written 2026-12-25; under the 2026-12-26 mandate only the items that are owner decisions by the charter still need it)

1. **Merge `dev-0.13.0` into main** (or a named alternative), since the cross-tournament tooling lives only there.
2. **The 7A control.** If experiment 6 used S2 for a selection decision, the confirmatory set moves to S3 and the
   control is rerun (EXP7 section 2.2, +36 h); otherwise 6D's cells are reused. Also whether 7A's batch is 64 or 128
   games (EXP7 section 7).
3. **The P1 heterogeneous-slots slice** after stage 2: scope, the golden check, and who reviews it.
4. **The empirical game's definition:** 24 players with two entrants, or a smaller field, or multi-entrant games
   (section 3.5); and the reduction of a one-winner game to a pairwise table.
5. **The member selection rule** for the matrix, written before any pairwise game and drawn from legacy-bank data, with
   the bank for the second pass declared in advance.
6. **The stage plan and hours of section 4**, and that stages 4 and 5 are pilots.
7. **The confirmation** of the 63-of-150 champion, in its own design (cost and cooldowns there).
8. Settling the name `payoff.csv` against the matrix file.

## 6. Limitations

All hour figures for pairwise games are extrapolated from tournaments with one and six neural entrants. No pairwise game
has been played. The matrix measures champions in one field and one arena family. Champions in the library share
training seeds and recipes, so redundancy is the rule, not the exception, and unit-of-analysis cautions from
EXP7D_PRERUN_CHECK.md apply to anything said about a setting. The three papers' abstracts were opened; their full texts
were not read for this page.

## 7. Proposed registry changes

- **RQ-066** (empirical game): add the 7D evidence line "no head-to-head games; solo ranking is one column"; add
  proposed design pointer to this page; add the encounter-rate check as an evidence gap.
- **New experiment entry, EXP-7D-PASS2**: payoff matrix; status `designed`; budget basis the exploratory pool; prerequisite
  P1 slice.
- **PREREQUISITE_GRAPH.md**: mark P3's solo and team structures built (branch `dev-0.13.0`, not merged), P1 slice the
  next item, alpha-rank and Nash averaging as new analysis functions.
- **RESEARCH_ROADMAP.md**: stages 0 to 5 of section 4 for experiment 7.
