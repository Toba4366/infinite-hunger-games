# Retrospective analysis D: behaviour, champions and cost

Exploratory analysis of the archived champions, written 2026-12-07 against main at 02d787b (release 0.12.1).
Nothing was trained; every number comes from files already committed under `docs/results/`. All five questions
are exploratory in the charter's sense: they motivate hypotheses and change no evidence grade. The script, its
intermediate CSVs and the exact numbers quoted here are kept beside this page under [scripts/retro_behaviour/](scripts/retro_behaviour/) (analysis scripts with ordinary
comments, TD-072; `behaviour_long.csv`, the stacked raw vectors, is rebuilt by the script and not kept; `retro_behaviour.py`, `behaviour_long.csv`, `champions_clustered.csv`,
`descriptor_correlations.csv`, `solo_vs_population.csv`, `champion_table.csv`, `frontier_pooled_by_setting.csv`,
`kills_survival_wins.csv`, `complexity.csv`); the charts are in [figures/](figures/) with the prefix `behaviour_`.

## Data

**The behaviour vector.** `experiments/analyze_behaviour.py` replays a champion on 30 seeded tournament games
with **six copies per game** (stated in every `behaviour/behaviour.md`, line 3, for example
`docs/results/batch64/cells/batch64_s16/behaviour/behaviour.md`) and reports 21 columns: kills per game, attack
and flee shares with most of the field alive and in the final few, the attack-or-flee choice when hurt and when
healthy with the counts of those combat decisions, proximity to the nearest tribute, the decision of the first
attack, the share of copies attacked, placement, thirst at drinking, the share of deaths from need, the draw rate,
survival ticks, and deaths by cause. This matters for question 2: the vector is measured under the population
condition, not the solo one, even for the champions of the one-learner experiments.

**Coverage.** 111 `behaviour.csv` files hold 344 champion rows. Identical descriptor vectors are the same champion
replayed again: the one imitation teacher of experiment 4 appears 42 times (one per sweep cell), each experiment-5
imitation control once per cell of its seed, and the three byte-identical bar cells (0.67, 0.73, 0.80) three
times. One copy of each was kept. Experiment 3's vector (release 0.8.0; `docs/results/rewards_farsighted`,
`rewards_shaped`, `rewards_evolution`) lacks `attacked_share`, `mean_placement` and `need_death_share`; those
twelve champions are in `behaviour_long.csv` and out of the clustering. That leaves **247 unique champions, 54 of
them under the one-learner rules** (0.10.3 and 0.11.1: frontier 30 rows in ten cells, batch64 4, legal_mask 10,
archetypes 2, bar_ablation 3 unique of 5, baseline 5, batch_e64 2, rewards2_shaped 5, after the repeated imitation controls are collapsed) and 193 under the six-copy
rules of experiments 4 (horizon 38, the reward sweeps 142, growth 7, NEAT 3, evolution 3; 0.9.0 code, point
bars). Those are unique champions: the sweeps' default configuration, which seven families name once each, was
collapsed to one row, as were the two horizon g0.98_s0 champions that are growth_fixed's cold learners. The frontier's ten behaviour cells (eight chosen by the page author plus the two fifth-seed cells) were not a random sample (`docs/results/frontier/README.md`
line 122), so the one-learner set over-represents the endgame-bonus, no-damage and no-placement settings.

**Performance.** For the one-learner champions, `results.csv` in each cell gives `tournament_win_rate` (75 solo
games, chance 1 in 24) and `population_win_rate` (six copies in the population tournament; the pages document the chance line as 0.207 for six
of 29, `docs/results/batch64/README.md` line 19, while [../designs/EXP7_DESIGN.md](../designs/EXP7_DESIGN.md) section 2.1
finds the roster held at 24, so the line is 0.25; an erratum is pending and 0.207 is quoted below as the documented line). For experiments 1 to 4 only the six-copy tournament exists. The
champion table of question 4 uses the committed `cells_*.csv` summaries of experiments 5 and 5b (188 champion rows,
165 on 0.10.3 and 23 on 0.11.1).

**Handling of missing descriptors.** A missing value means the event never happened: no hurt or healthy combat
decision (attack-or-flee set to 0), never attacked (first attack set to the latest first attack observed), never
reached the final few (shares 0, proximity copied from the early-game value), never drank (one NEAT champion;
thirst set to the maximum). The three count-like descriptors (combat decisions per game, first attack) were
log-transformed. Every descriptor was standardised to zero mean and unit variance over the 247 champions.

## Question 1. Behavioural kinds (exploratory)

**Method.** k-means on the 18 standardised descriptors (win rate excluded; survival, placement and draw rate kept,
because the project's pages treat them as part of the vector), k chosen by the silhouette over 2 to 8; Ward
hierarchical clustering cut at the same k; a two-component PCA for the picture. Robustness: the same k-means with
the four outcome-flavoured descriptors removed (survival, placement, draw rate, need deaths), and a separate
k-means on the 54 one-learner champions alone.

**Result.** The silhouette peaks at k = 7 (0.40; k = 4 to 6 give 0.38 to 0.39, k = 2 gives 0.28), so the kinds
are real but not sharply separated. k-means and Ward agree with an adjusted Rand index of 0.71; dropping the
outcome descriptors changes the partition little (ARI 0.86). The first two components carry 34 and 27 percent of
the variance.

![dendrogram](figures/behaviour_dendrogram.png)

![embedding](figures/behaviour_embedding.png)

| kind | n | one-learner | who is in it | kills/game | attack when hurt | healthy combat decisions/game | proximity (early) | survival ticks | need-death share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| K1 | 39 | 5 | cold REINFORCE 34 (28 sweep cells, 4 horizon, baseline_s16 and rewards2_shaped), the brawler-field PPO, potential_s16 cold PPO, rewards2_shaped warm PPO, NEAT, the warm GA | 0.01 | 0.00 | 0.5 | 4.5 | 122 | 0.68 |
| K2 | 12 | 2 | cold REINFORCE 7, NEAT 2, failed PPO 2, cold GA | 0.03 | 0.78 | 0.7 | 4.9 | 117 | 0.67 |
| K3 | 46 | 1 | experiment 4's cold PPO 39 (27 sweep cells and 12 horizon: the hiders), horizon REINFORCE 5, growth_fixed cold REINFORCE, batch_e64 PPO | 0.05 | 0.28 | 14 | 4.0 | 278 | 0.58 |
| K4 | 69 | 4 | experiment 4's warm PPO 35 (34 sweep cells, growth_fixed), cold PPO 21 (7 sweep cells, growth_fixed, 11 horizon, growth_grow and growth_masked) and REINFORCE 9 (4 warm sweep cells, 4 horizon, growth_grow); batch64 s19 and s21; one frontier warm PPO; batch_e64 REINFORCE | 0.07 | 0.04 | 75 | 6.4 | 211 | 0.62 |
| K5 | 36 | 1 | warm REINFORCE 33 (31 sweep cells, growth_fixed, baseline_s16), horizon REINFORCE 2, one warm PPO (an ablation cell) | 0.37 | 0.02 | 212 | 5.8 | 243 | 0.45 |
| K6 | 35 | 35 | every other one-learner PPO champion, cold 25 and warm 10 | 0.39 | 0.87 | 11 | 4.3 | 147 | 0.28 |
| K7 | 10 | 6 | the imitation teachers and controls, one warm REINFORCE | 0.64 | 0.05 | 118 | 4.2 | 170 | 0.23 |

The horizon sweep's champions (cold learners, `docs/results/horizon/README.md` line 21) fall in K3 (12 PPO,
5 REINFORCE), K4 (11 PPO, 4 REINFORCE), K1 (4 REINFORCE) and K5 (2 REINFORCE).

The kinds follow the rule set and the method before they follow the reward setting. Under the six-copy rules, cold
PPO (K3, K4) and cold REINFORCE (K1) never fight and differ in how long they live; warm REINFORCE (K5) keeps the
teacher's kill rate but flees when hurt; the teacher (K7) kills most and is attacked most. Under the one-learner
rules, 35 of the 54 champions form one kind, K6: 0.39 kills a game, attack when hurt in 87 percent of those
decisions, few healthy combat decisions (11 a game), short lives (147 ticks) and few need deaths (0.28). No
six-copy champion falls in K6, and the five frontier settings with a vector (endgame-bonus, kill-2, no-damage,
no-placement, potential) do not split it, apart from the two never-fighting champions (potential_s16 cold PPO in
K1, no_damage_s22 cold PPO in K2) and one endgame-bonus warm PPO in K4; the other six frontier settings have no
vector and cannot be placed. K6 is the kind F-052 already recorded for the frontier's cold PPO (attack when hurt,
kill 0.24 to 0.63 a game); the legal-mask, bar-ablation and coward-field champions join it.

**The descriptors that separate the kinds** (one-way F over 247 champions, all p below 1e-20): the number of
combat decisions when hurt (F 255) and when healthy (213), the share of copies attacked (201), the flee share with
most of the field alive (197), the attack share early (161), the kill rate (153), attack-or-flee when healthy
(153) and the decision of the first attack (148). Thirst at drinking (41) and the attack share in the final few
(45) separate least. Full table in `cluster_separation.csv`; the profile chart is
[figures/behaviour_kind_profiles.png](figures/behaviour_kind_profiles.png).

**Do the 64-game champions form their own kind?** Partly, and not a new one.

- In the all-champion clustering, batch64 s16 and s20 are K6 (the one-learner kind) and s19 and s21 are **K4**, the
  kind of experiment 4's six-copy PPO: near the field (proximity 4.5 and 5.3 against 4.3 for K6), many healthy
  combat decisions (601 and 2,983 in 30 games), fleeing when hurt (attack in 41 and 19 percent). Their nearest
  neighbours in the standardised space are each other, the batch_e64 PPO champion (also 64 games per update, seed
  16, 0.10.3 rules) and a schedule_decay1_kill2 cold PPO champion from experiment 4 (`batch64_neighbours.csv`).
- In the one-learner-only clustering (k = 5, silhouette 0.42), **four of the five 64-game champions** (batch64 s16,
  s19, s21 and batch_e64's PPO) sit in one cluster of six, L1, with baseline_s16's warm REINFORCE and the
  endgame-bonus warm PPO at seed 20; **no 16-game cold PPO champion is in it**. The fifth, batch64 s20, is in L0 with
  the 34 frontier-kind champions, as `docs/results/batch64/README.md` already says.

| one-learner cluster | n | members | kills/game | attack when hurt | healthy combat decisions/game | proximity | solo rate (sd) | population rate (sd) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| L0 | 34 | the frontier kind: cold and warm PPO of frontier, legal_mask, bar_ablation, archetype_coward, baseline, batch64_s20 | 0.40 | 0.88 | 9.7 | 4.3 | 0.073 (0.046) | 0.115 (0.056) |
| L1 | 6 | batch64 s16, s19, s21; batch_e64 PPO; baseline_s16 warm REINFORCE; decay2_kill2_g0.995_s20 warm PPO | 0.26 | 0.28 | 72.7 | 5.2 | 0.109 (0.047) | 0.200 (0.067) |
| L2 | 6 | the learners that never fought: archetype_brawler, potential_s16 cold PPO, no_damage_s22 cold PPO, baseline and rewards2_shaped cold REINFORCE, rewards2_shaped warm PPO | 0.01 | none | 0.1 | 4.9 | 0.002 (0.005) | 0.011 (0.021) |
| L3 | 6 | the five imitation controls and rewards2_shaped warm REINFORCE | 0.70 | 0.05 | 114 | 4.2 | 0.051 (0.020) | 0.180 (0.028) |
| L4 | 2 | batch_e64 REINFORCE, rewards2_shaped cold PPO | 0.03 | 0.16 | 8.7 | 5.3 | 0.000 | 0.007 |

**Reading.** F-070 said the 64-game champions were a kind the 16-game cells did not produce, and H-071 (RQ-050,
untested) states it with a second half: that the kind also ranks differently against the frontier's champions. The
clustering is the first evidence on H-071. It supports the first half for three of four champions; the ranking half
waits for the cross-tournament. It adds that the kind is familiar: it is the kind experiment 4's six-copy cold and warm PPO
champions were (K4: stay near others, many combat decisions, rarely strike, flee when hurt). One difference between
the regimes is the number of trajectories per update: 16 games with six copies gave 96 learner trajectories, the
one-learner cells 16, the 64-game cells 64. That is a hypothesis, not a result; it is proposed below as H-085.

**Limitations.** 30 replay games of six copies per champion; the imputation choices above; the silhouette's
preference for k = 7 is weak; the one-learner set is 54 champions chosen in part by the page authors; the two rule
sets ran on different code (0.9.0 against 0.10.3 and 0.11.1), so "kind follows the rule set" also means "kind
follows the code version and the lesson definitions".

## Question 2. Behaviour against performance (exploratory)

**Method.** Spearman rank correlations between each standardised descriptor and (a) the solo tournament win rate
and (b) the population win rate over the 54 unique one-learner champions, and (c) the six-copy tournament win rate
over the 193 six-copy champions. No correction for 18 descriptors by three targets; the p-values are descriptive.

![correlations](figures/behaviour_correlations.png)

| descriptor | solo rho (p) | population rho (p) | six-copy tournament rho (p), experiments 4 |
| --- | --- | --- | --- |
| mean_survival | 0.39 (0.004) | 0.66 (<0.001) | 0.81 (<0.001) |
| combat_healthy_per_game | 0.29 (0.03) | 0.60 (<0.001) | 0.50 (<0.001) |
| kill_rate | 0.33 (0.02) | 0.55 (<0.001) | 0.69 (<0.001) |
| flee_share_final_few | 0.21 (0.14) | 0.51 (<0.001) | 0.36 (<0.001) |
| combat_hurt_per_game | 0.18 (0.19) | 0.45 (0.001) | 0.43 (<0.001) |
| flee_share_most_alive | 0.15 (0.28) | 0.41 (0.002) | 0.49 (<0.001) |
| attacked_share | 0.15 (0.30) | 0.39 (0.004) | 0.51 (<0.001) |
| attack_share_most_alive | 0.18 (0.19) | 0.38 (0.004) | 0.24 (0.001) |
| attack_vs_flee_hurt | **0.37 (0.006)** | 0.13 (0.34) | 0.33 (<0.001) |
| attack_vs_flee_healthy | 0.21 (0.13) | 0.01 (0.92) | 0.39 (<0.001) |
| proximity_final_few | -0.33 (0.02) | -0.29 (0.03) | -0.26 (<0.001) |
| proximity_most_alive | -0.15 (0.28) | -0.29 (0.04) | -0.07 (0.35) |
| need_death_share | -0.20 (0.14) | -0.33 (0.01) | -0.66 (<0.001) |
| mean_placement | -0.29 (0.03) | -0.60 (<0.001) | -0.82 (<0.001) |

(The other four descriptors, draw rate, attack share in the final few, first attack and thirst, are under 0.25 in
magnitude for both one-learner targets; full table in `descriptor_correlations.csv`.)

**Result.** Fourteen of the 18 descriptors correlate more strongly (in magnitude) with the population rate than
with the solo rate, which is expected: the vector is measured with six copies, the population tournament's
condition. The four exceptions are attack-or-flee when hurt and when healthy, proximity in the final few and the
attack share in the final few. Survival, kills, healthy combat decisions and placement go with both. The clearest
exception: **attacking rather than fleeing
when hurt is the descriptor most tied to solo wins (rho 0.37, p 0.006) and unrelated to population wins (0.13,
p 0.34)**. Healthy combat decisions per game, the K4 and L1 signature, is tied to population wins (0.60) twice as
strongly as to solo wins (0.29).

**Do the two disagree?** Solo and population rates rank the 54 champions with a Spearman of 0.67, so they mostly
agree, and the disagreements are of two kinds (chart
[figures/behaviour_solo_vs_population.png](figures/behaviour_solo_vs_population.png), table
`solo_vs_population.csv`):

| champion | kind | solo rate | population rate | solo rank | population rank | gap |
| --- | --- | --- | --- | --- | --- | --- |
| decay2_kill2_g0.995_s19/imitation | K7 | 0.027 | 0.213 | 40 | 5 | -35 |
| no_damage_s22/imitation | K7 | 0.040 | 0.187 | 33 | 9.5 | -23.5 |
| batch64_s20/ppo | K6 | 0.067 | 0.240 | 23.5 | 3.5 | -20 |
| decay2_kill2_g0.995_s20/imitation | K7 | 0.040 | 0.173 | 33 | 13 | -20 |
| no_placement_s20/ppo_warm | K6 | 0.120 | 0.107 | 10.5 | 28 | +17.5 |
| no_damage_s19/ppo_cold | K6 | 0.120 | 0.093 | 10.5 | 32 | +21.5 |
| decay2_kill2_g0.995_s19/ppo_warm | K6 | 0.107 | 0.080 | 13.5 | 36 | +22.5 |
| decay2_kill2_g0.995_s21/ppo_warm | K6 | 0.093 | 0.053 | 16 | 43 | +27 |
| archetype_coward/ppo | K6 | 0.160 | 0.080 | 2 | 36 | +34 |

- The imitation controls (K7) win as a team and not alone: population 0.18 on average (sd 0.03, ranks 5 to 13)
  against solo 0.05 (ranks 23 to 40). Six copies of the voting brain's imitation do about what the voting brain's
  own copies do.
- The frontier kind (K6, L0) is the opposite: the coward-field champion is second solo (12 of 75) and 36th as a
  team (0.08); the endgame-bonus and no-damage champions have the same sign. By cluster, L1 (the 64-game kind)
  averages 0.109 solo and 0.200 population against L0's 0.073 and 0.115 (Mann-Whitney over 6 against 34
  champions: solo p 0.11, population p 0.009, uncorrected). The L1 kind is the one that wins both ways in this
  sample; the K6 kind wins alone and loses as a team.

**Limitations.** 54 champions, 35 of one kind; the population rate correlates the six trajectories of a game
(H-025); the behaviour vector and the population tournament share the six-copy condition, so (b) is partly a
measurement of itself; the choice of which frontier cells got a vector was not random; no multiple-comparison
correction. These are correlations across champions that differ in seed, setting and code version at once.

## Question 3. Kills, survival and wins across the reward settings (exploratory)

**Method.** Experiment 4's six sweep families (43 cells at seed 0, 75 six-copy games each,
`docs/results/rewards_*/cells_*.csv`; 35 of the 43 are distinct runs, because seven families name the default
configuration once each (k1, s0.01_w5, decay0_kill0, q1.0_d6.0, baseline, d-2, p2), pareto s0_w5 is the no_survive
ablation and kill k0 is the no_kill ablation, so the correlations are given over the 43 rows and over the 35 runs) and experiment 5's frontier (eleven settings by four seeds, 75 solo games
each, `docs/results/frontier/cells_frontier.csv`), the horizon sweep pooled over its two seeds
(`docs/results/horizon/cells.csv`). Spearman correlations of tournament kills with wins and survival across cells,
per learner, and again with the never-fighting cells (kills at or below 0.1) removed. Wilson 95 percent intervals
on pooled counts; the seed standard deviation where seeds exist. The two rule sets are kept apart throughout: kills
per copy in a six-copy game and kills per tribute in a solo game are not the same quantity, and the tournaments
differ in level (chance 0.25 of a six-copy game against 1 in 24).

![kills vs wins](figures/behaviour_kills_vs_wins.png)

| data | learner | rho kills-wins (p, n) | rho kills-survival | rho survival-wins | kills-wins with never-fighting cells removed (n) |
| --- | --- | --- | --- | --- | --- |
| experiment 4 sweeps, six-copy, seed 0 | cold PPO | 0.39 (0.009, 43); 0.56 (0.001, 35 runs) | 0.10; 0.18 | 0.59; 0.52 | **-0.27 (0.48, 9)** |
| experiment 4 sweeps, six-copy, seed 0 | warm REINFORCE | 0.71 (<0.001, 43); 0.67 (<0.001, 35 runs) | 0.28; 0.25 | 0.52; 0.48 | 0.65 (<0.001, 40); 0.58 (<0.001, 32 runs) |
| frontier, one-learner, 4 seeds | cold PPO | 0.73 (<0.001, 44) | 0.81 | 0.80 | **0.52 (0.002, 33)** |
| frontier, one-learner, 4 seeds | warm PPO | 0.59 (<0.001, 44) | 0.56 | 0.58 | 0.48 (0.002, 39) |

**Result.** Under both rule sets, cells with more kills had more wins and longer survival; at the cell level there
is no kills-against-survival trade-off. (Counting each experiment-4 run once moves the cold-PPO kills-wins rho from
0.39 to 0.56: the default run, 18 wins at 0.04 kills, had been counted seven times. The nine fighting cells are
nine distinct runs either way.) The difference between the rule sets is what happens among the cells that
did fight. Under the six-copy rules, the nine cold-PPO cells with more than 0.1 kills per copy won no more for
killing more (rho -0.27, n 9), which is the fourth paper's finding that the kill reward buys hunting and no wins
(F-041). Under the one-learner rules, kills and wins stay linked among the fighting cells (0.52 over 33
cells, 0.48 over 39 for warm PPO). Fighting is worth more to a tribute alone than to six copies of it, which is
consistent with question 2's finding that attacking when hurt predicts solo wins.

**Pooled by seed, the frontier** (four seeds, 300 solo games per setting; `frontier_pooled_by_setting.csv`):

| setting | learner | wins of 300 | seed sd (of 75) | rate [95%] | survival | kills | population rate (sd) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| no_damage | cold PPO | 25 | 2.2 | 0.083 [0.057, 0.120] | 212 | 0.31 | 0.110 (0.026) |
| kill_k2 | cold PPO | 22 | 3.9 | 0.073 [0.049, 0.109] | 216 | 0.37 | 0.114 (0.052) |
| decay2_kill2_g0.995 | cold PPO | 21 | 3.4 | 0.070 [0.046, 0.105] | 223 | 0.36 | 0.130 (0.035) |
| decay1_kill2 | cold PPO | 14 | 1.7 | 0.047 [0.028, 0.077] | 182 | 0.20 | 0.100 (0.063) |
| kill_k3 | cold PPO | 13 | 1.0 | 0.043 [0.025, 0.073] | 207 | 0.27 | 0.080 (0.022) |
| decay2_kill2_g0.98 | cold PPO | 13 | 1.9 | 0.043 [0.025, 0.073] | 195 | 0.29 | 0.080 (0.026) |
| no_placement | cold PPO | 13 | 3.3 | 0.043 [0.025, 0.073] | 204 | 0.16 | 0.090 (0.077) |
| pareto_s0_w20 | cold PPO | 11 | 2.8 | 0.037 [0.021, 0.064] | 160 | 0.08 | 0.053 (0.062) |
| pareto_s0_w10 | cold PPO | 6 | 1.7 | 0.020 [0.009, 0.043] | 194 | 0.16 | 0.087 (0.068) |
| decay2_kill2_g0.9975 | cold PPO | 5 | 1.9 | 0.017 [0.007, 0.038] | 168 | 0.15 | 0.083 (0.044) |
| potential | cold PPO | 0 | 0 | 0.000 [0.000, 0.013] | 133 | 0.02 | 0.000 (0.000) |
| no_placement | warm PPO | 28 | 2.2 | 0.093 [0.065, 0.132] | 202 | 0.32 | 0.123 (0.020) |
| decay2_kill2_g0.995 | warm PPO | 27 | 1.3 | 0.090 [0.063, 0.128] | 224 | 0.28 | 0.086 (0.034) |
| decay1_kill2 | warm PPO | 20 | 2.2 | 0.067 [0.044, 0.101] | 196 | 0.32 | 0.093 (0.029) |
| kill_k3 | warm PPO | 20 | 2.8 | 0.067 [0.044, 0.101] | 216 | 0.34 | 0.130 (0.045) |
| no_damage | warm PPO | 18 | 1.9 | 0.060 [0.038, 0.093] | 210 | 0.19 | 0.187 (0.038) |
| kill_k2 | warm PPO | 17 | 2.1 | 0.057 [0.036, 0.089] | 210 | 0.35 | 0.163 (0.030) |
| decay2_kill2_g0.9975 | warm PPO | 15 | 0.5 | 0.050 [0.031, 0.081] | 204 | 0.31 | 0.067 (0.026) |
| pareto_s0_w20 | warm PPO | 12 | 1.4 | 0.040 [0.023, 0.069] | 179 | 0.17 | 0.143 (0.054) |
| decay2_kill2_g0.98 | warm PPO | 8 | 0.8 | 0.027 [0.014, 0.052] | 185 | 0.18 | 0.070 (0.013) |
| pareto_s0_w10 | warm PPO | 8 | 1.8 | 0.027 [0.014, 0.052] | 184 | 0.15 | 0.027 (0.019) |
| potential | warm PPO | 0 | 0 | 0.000 [0.000, 0.013] | 148 | 0.10 | 0.037 (0.020) |

The imitation control is 14 of 300 at every setting (it is the same four champions). The seed standard deviation
of a cell is 1 to 4 wins of 75, and the settings other than potential span 5 to 28 of 300; with four seeds the
intervals of the top seven cold-PPO settings overlap. The ranking by population rate differs from the solo
ranking (no_damage warm PPO is first by population at 0.187 and seventh solo), which repeats question 2 at the
setting level. The horizon sweep (two seeds, 150 six-copy games per discount, `horizon_pooled.csv`) keeps the hump
of F-038: cold PPO 14 of 150 at 0.98, 37 at 0.995, 40 at 0.9975, 23 at 0.999, with kills under 0.08 per copy
everywhere. The six-copy sweep cells of experiment 4 are in `reward_sweeps_exp4.csv`; the three best cold-PPO
cells are schedule decay2_kill2 (29 of 75, the only one over 0.3 kills), pareto s0.003_w10 (25) and pareto s0_w20
(23), as the pages say; the worst are the two fastest-Gamemaker cells (q1.0_d3.0 at 4 of 75, q0.5_d3.0 at 5) and the
no-survive ablation (7, the same run as pareto s0_w5), while the potential ablation sits mid-table at 11.

**Limitations.** Cells pooled as independent games (TD-036); 43 one-seed cells in experiment 4, 35 of them distinct
runs; the correlation
with the never-fighting cells removed rests on nine cells for six-copy cold PPO; survival and kills are measured
in the same tournament as the wins, so these are associations within one outcome, not causes.

## Question 4. Every one-learner champion on one table (measurement)

`champion_table.csv` holds all 188 champion rows of experiments 5 and 5b (`cells_*.csv` of frontier, including
the fifth-seed cells, batch64, legal_mask at one and four seeds, archetypes, bar_ablation, baseline, batch_size,
rewards2) with the rule-set release, seed, method and start, setting, criterion iteration, solo wins with a Wilson
interval, population rate, kills, survival, and the behavioural kind where a vector exists (54 rows). The rows at
or above 7 solo wins or at or above the documented 0.207 population line, with the repeated imitation controls collapsed:

| experiment | cell | seed | learner | rules | criterion at | solo wins of 75 [95%] | population rate | kills | survival | kind |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| batch64 | batch64_s21 | 21 | cold PPO, 64 games | 0.11.1 | 2,836 | 12 [0.09, 0.26] | 0.280 | 0.25 | 280 | K4 / L1 |
| legal_mask | legal_on_s19 | 19 | cold PPO, mask on | 0.11.1 | no | 12 [0.09, 0.26] | 0.240 | 0.48 | 269 | K6 |
| archetypes | archetype_coward | 16 | cold PPO, coward field | 0.10.3 | 2,762 | 12 [0.09, 0.26] | 0.080 | 0.35 | 233 | K6 |
| batch64 | batch64_s16 | 16 | cold PPO, 64 games | 0.11.1 | no | 11 [0.08, 0.24] | 0.280 | 0.32 | 257 | K6 / L1 |
| legal_mask | legal_on | 16 | cold PPO, mask on | 0.10.3 | no | 11 [0.08, 0.24] | 0.173 | 0.27 | 246 | K6 |
| frontier | kill_k2_s21 | 21 | cold PPO | 0.10.3 | 2,578 | 10 [0.07, 0.23] | 0.187 | 0.53 | 223 | K6 |
| legal_mask | legal_on_s16 | 16 | cold PPO, mask on | 0.11.1 | no | 10 [0.07, 0.23] | 0.173 | 0.41 | 241 | K6 |
| frontier | decay2_kill2_g0.995_s16 | 16 | cold PPO | 0.10.3 | no | 10 [0.07, 0.23] | 0.160 | 0.47 | 261 | K6 |
| batch64 | batch64_s19 | 19 | cold PPO, 64 games | 0.11.1 | no | 9 [0.06, 0.21] | 0.200 | 0.24 | 270 | K4 / L1 |
| legal_mask | legal_off_s20 | 20 | cold PPO | 0.11.1 | no | 9 [0.06, 0.21] | 0.147 | 0.08 | 223 | K6 |
| frontier | kill_k3_s20 | 20 | warm PPO | 0.10.3 | no | 9 [0.06, 0.21] | 0.133 | 0.53 | 205 | no vector |
| frontier | no_placement_s20 | 20 | warm PPO | 0.10.3 | no | 9 [0.06, 0.21] | 0.107 | 0.36 | 203 | K6 |
| frontier | no_damage_s19 | 19 | cold PPO | 0.10.3 | no | 9 [0.06, 0.21] | 0.093 | 0.44 | 237 | K6 |
| batch_size | batch_e64 | 16 | cold PPO, 64 games | 0.10.3 | 812 | 8 [0.06, 0.20] | 0.173 | 0.20 | 260 | K3 / L1 |
| frontier | no_placement_s19 | 19 | warm PPO | 0.10.3 | no | 8 [0.06, 0.20] | 0.133 | 0.29 | 221 | no vector |
| frontier | decay2_kill2_g0.995_s19 | 19 | warm PPO | 0.10.3 | no | 8 [0.06, 0.20] | 0.080 | 0.40 | 235 | K6 |
| rewards2 | rewards2_farsighted | 16 | warm REINFORCE | 0.10.3 | no | 7 [0.05, 0.18] | 0.280 | 0.52 | 239 | no vector |
| frontier | no_damage_s21 | 21 | warm PPO | 0.10.3 | no | 7 [0.05, 0.18] | 0.240 | 0.20 | 195 | no vector |
| bar_ablation | bar_beat1_0.55 | 16 | cold PPO | 0.11.1 | no | 7 [0.05, 0.18] | 0.200 | 0.55 | 262 | K6 |
| frontier | eight more cells at 7 | 16 to 21 | cold and warm PPO | 0.10.3 | no | 7 [0.05, 0.18] | 0.05 to 0.15 | 0.19 to 0.49 | 191 to 248 | K6, K4 or no vector |
| batch_size | batch_e32 | 16 | cold PPO, 32 games | 0.10.3 | no | 6 [0.04, 0.16] | 0.213 | 0.28 | 261 | no vector |
| batch64 | batch64_s20 | 20 | cold PPO, 64 games | 0.11.1 | 1,808 | 5 [0.03, 0.15] | 0.240 | 0.29 | 294 | K6 |
| frontier | imitation control, seed 21 (eleven cells) | 21 | imitation | 0.10.3 | no | 5 [0.03, 0.15] | 0.200 | 0.93 | 188 | K7 |
| frontier | imitation control, seed 19 (eleven cells) | 19 | imitation | 0.10.3 | no | 2 [0.01, 0.09] | 0.213 | 0.56 | 168 | K7 |

By learner over the 188 rows: imitation 3.5 solo wins and 0.177 population on average (49 rows, five champions at
seeds 16, 19, 20, 21 and 22), all cold PPO 3.2 and 0.081 (49 rows; the frontier's 46 alone 3.3 and 0.084), all
warm PPO 3.8 and 0.097 (49; frontier alone 3.9 and 0.101), the single-variant PPO cells of legal_mask, archetypes,
bar_ablation and batch64 5.9 and 0.136 (21 rows; the 17 on 0.11.1 alone 5.8 and 0.150), warm REINFORCE 5.0 and 0.195 (3), cold REINFORCE 0 and 0 (3 of its cells, and 0 at every batch size).

**Champions for a cross-tournament (experiment 7, RQ-050).** The round-robin is informative where the entrants
differ in kind and where the solo and population rankings disagree. From this table and the clustering, one
entrant per kind, each with its 75-game solo rate and population rate already measured on the same code:

1. `batch64_s21` cold PPO (K4 / L1, criterion pass, 12 of 75, 0.280): the 64-game kind, strong both ways.
2. `legal_on_s19` cold PPO (K6, 12 of 75, 0.240): the frontier kind's best all-rounder.
3. `archetype_coward` cold PPO (K6, criterion pass, 12 of 75, 0.080): wins alone, loses as a team; trained
   against a coward field, so also the entrant for whether a field-specific champion transfers.
4. `batch64_s20` cold PPO (K6, criterion pass, 5 of 75, 0.240): the team-strong, solo-weak member of the frontier
   kind.
5. `frontier_kill_k2_s21` cold PPO (K6, criterion pass, 10 of 75, 0.187): the one frontier criterion pass.
6. `rewards2_farsighted` warm REINFORCE (7 of 75, 0.280; no behaviour vector, which should be taken first): the only
   non-PPO learner above the population line.
7. The seed-19 and seed-21 imitation controls (K7, 2 and 5 of 75, 0.213 and 0.200): the teacher's kind.
8. From experiment 4, if their saved weights load on the current brain interface: the schedule decay2_kill2 cold
   PPO (29 of 75 six-copy, 0.36 kills, the one six-copy fighter) and a horizon 0.9975 cold PPO (the pure hider,
   K3). RQ-050's evidence gap says `tournament_from_champions.py` writes a different column set; loading 0.9.0
   champions is the engineering prerequisite to check first.

The archetype block brains (brawler, coward) belong in the field as reference opponents rather than as entrants.

## Question 5. Policy complexity against performance (exploratory)

**Data.** Parameter counts for the 50-input, 16-output MLP (`docs/brain/neat.md` line 428 gives the interface;
weights plus biases: 1,088 at 16 hidden, 5,872 at 64x32, 15,824 at 128x64, 67w + 16 for one hidden layer of
width w), the `sizes` and `lessons_sizes` tables (seed 0; at most 80 iterations in `sizes`, where imitation stopped at 80,
70 and 60, and the lessons in `lessons_sizes`), the
growth_grow champions' final widths from `docs/results/growth_grow/topology/growth_events.md` (REINFORCE 16 to 128
in fourteen widenings, PPO 16 to 96 in ten) against the fixed 64x32 learners of growth_fixed on the same seed and
lessons, and the three NEAT runs' hidden-node and enabled-connection counts from `docs/results/growth_neat/README.md`
('Where each run got to'). All tournaments here are six-copy, seed 0.

![complexity](figures/behaviour_complexity.png)

| experiment | learner | shape | parameters | wins of 75 | survival | kills |
| --- | --- | --- | --- | --- | --- | --- |
| sizes | imitation | 16 / 64x32 / 128x64 | 1,088 / 5,872 / 15,824 | 0 / 12 / 9 | 123 / 174 / 172 | 0.20 / 0.64 / 0.61 |
| sizes | warm PPO (80 iterations) | 16 / 64x32 / 128x64 | 1,088 / 5,872 / 15,824 | 18 / 13 / 10 | 215 / 217 / 157 | 0.30 / 0.37 / 0.67 |
| lessons_sizes | imitation | 16 / 64x32 / 128x64 | 1,088 / 5,872 / 15,824 | 8 / 12 / 9 | 155 / 174 / 172 | 0.55 / 0.64 / 0.61 |
| lessons_sizes | warm REINFORCE | 16 / 64x32 / 128x64 | 1,088 / 5,872 / 15,824 | 18 / 22 / 11 | 237 / 251 / 220 | 0.36 / 0.64 / 0.77 |
| growth_grow against growth_fixed | cold REINFORCE | 128 grown from 16 / 64x32 fixed | 8,592 / 5,872 | 7 / 17 | 237 / 264 | 0.04 / 0.04 |
| growth_grow against growth_fixed | cold PPO | 96 grown from 16 / 64x32 fixed | 6,448 / 5,872 | 12 / 8 | 289 / 272 | 0.06 / 0.03 |
| growth_neat | plain / interface / cascade | 185 / 235 / 138 hidden nodes | 423 / 483 / 1,823 enabled connections | 0 / 0 / 0 | 82 / 79 / 103 | 0.01 / 0.02 / 0.01 |

**Result.** Over the sixteen MLP rows, parameters and wins are uncorrelated (Spearman -0.24, p 0.37). Two rows
repeat: the imitation 64x32 and 128x64 champions of `lessons_sizes` are the `sizes` champions (criterion at 70 and
60 iterations, `docs/results/lessons_sizes/README.md` line 19), so there are 14 distinct champions, over which the
Spearman is -0.20 (p 0.49). The
16-unit networks won as many tournament games as any larger one for warm PPO (18 against 13 and 10) and nearly for
warm REINFORCE (18 against 22 and 11); 128x64 was last for every method. The grown networks ended wider than the
fixed ones (96 and 128 units in one layer against 64x32) and won 12 against 8 (PPO) and 7 against 17 (REINFORCE),
differences the growth page already calls one-seed noise (F-058). NEAT's champions grew to 138 to 235 hidden nodes
and 423 to 1,823 connections and won nothing, so structural growth without learning bought no performance (F-061).
Per parameter, the 16-unit networks are the best policies the project has measured; per sample, the budgets differ
(at most 80 iterations in sizes, lessons to graduation elsewhere), so the table says nothing about sample efficiency.

**Limitations.** Seed 0 only; fourteen distinct champions across three experiments with different budgets; six-copy
tournaments under the point-bar rules; the 16-unit imitation network of `sizes` never met the criterion in 80
iterations (0 of 75) and did at epoch 842 in `lessons_sizes` (8 of 75), which is a budget effect, not a size
effect. No run exists under the one-learner rules at any size but 64x32.

## What this changes, and what it suggests

**Registered findings.** None changes grade. F-070 (preliminary) is refined rather than contradicted: three of the
four 64-game champions, and the batch_e64 champion with them, are a kind the 16-game one-learner cells did not
produce, and that kind is the one experiment 4's six-copy PPO champions were (K4). That is the first evidence on
H-071 (RQ-050, untested): its 'distinct kind' half is supported for three of four champions, its 'ranks
differently' half is still untested and waits for the cross-tournament. F-052's kind, the frontier's cold PPO that
attack when hurt, is K6, and the legal-mask, bar-ablation and coward-field champions belong to it. F-041 (kills buy no wins) holds
within the six-copy sweeps and do not transfer to the one-learner rules, where kills and wins stay linked
among the fighting cells. F-063's reading of the population tournament (H-082) gains a mechanism to test: the
teacher's kind is a team kind and the frontier's kind is a solo kind.

**Hypotheses proposed** (for HYPOTHESES.yaml, numbered after the learning-dynamics page's H-083 and H-084; all from exploratory evidence):

- H-085 (RQ-050, RQ-048; the mechanism behind H-071's kind): the behavioural kind of a cold PPO champion is set by
  the number of learner trajectories per update (16 solo games against 64, against 16 games of six copies) rather than by the rule set or the reward
  setting. Test: a 16-game and a 64-game cell at the same seeds and rules, vectors taken for every champion
  (experiment 6A's cells may already provide this once their vectors are taken).
- H-086 (RQ-050, RQ-059): attacking rather than fleeing when hurt predicts solo tournament wins and not
  population wins; healthy combat decisions near the field predict population wins. Test: the cross-tournament of
  experiment 7 with both entrants' vectors, and the solo and population rates of every experiment-6 champion.
- H-087 (RQ-037, RQ-035): the link between kills and wins across settings holds under the one-learner rules and
  not among six-copy fighters. Test: the kill-reward sweep at the one-learner rules and several seeds, which
  experiment 5's kill_k2 and kill_k3 cells begin.
- H-088 (RQ-004, domain E): tournament strength per parameter is flat or falling from 1,088 to 15,824 parameters
  for the gradient methods. Test: the sizes block under the one-learner rules at four seeds.

**Research questions touched.** RQ-050 (the kinds and the cross-tournament): this analysis supplies the kind
labels and the entrant list; the round-robin remains to be run. RQ-059 (six-copy teams): the solo-team dissociation
by kind is a new sub-question. RQ-048 (batch size): H-085 is the behavioural half of it.

**Engineering notes.** Take the behaviour vector for every champion as part of the run, not for selected cells
(the frontier has it for 8 of 44 cells, plus the two fifth-seed cells); experiment 6's orchestrator should include it. Record the number of learner
trajectories per update in `config.json` so H-085 can be read off the archive. The vector should be taken under the
solo condition as well as the six-copy one if it is to explain solo wins.

## Figures

- [figures/behaviour_dendrogram.png](figures/behaviour_dendrogram.png): Ward clustering of 247 champions, rule-set strip.
- [figures/behaviour_embedding.png](figures/behaviour_embedding.png): the first two principal components, kinds and rule sets.
- [figures/behaviour_kind_profiles.png](figures/behaviour_kind_profiles.png): mean standardised descriptor by kind.
- [figures/behaviour_correlations.png](figures/behaviour_correlations.png): Spearman rho of each descriptor with the three win rates.
- [figures/behaviour_solo_vs_population.png](figures/behaviour_solo_vs_population.png): solo against population rate, 54 champions.
- [figures/behaviour_kills_vs_wins.png](figures/behaviour_kills_vs_wins.png): tournament kills against wins by cell, both rule sets.
- [figures/behaviour_complexity.png](figures/behaviour_complexity.png): parameters against wins, seed 0.

## Review

2026-12-07. Independent review applied by the editor. Verdict: the analysis stands; twelve findings corrected
figures, citations and counts, none reverses a conclusion. Every number below was re-checked against the named
CSV or page before the edit.

Fixes applied:

- F-055 dropped from the kill-reward citations (it is the small-network fine-tuning finding); F-041 alone is cited.
- The worst cold-PPO sweep cells recounted from `reward_sweeps_exp4.csv`: the two fastest-Gamemaker cells (4, 5)
  and no-survive (7); potential (11) removed from that list.
- The kind table's membership column recounted from `champions_clustered.csv` with the horizon and growth rows
  included (the script wrote their start as `n/a`, which the first count had dropped); a sentence places the
  horizon's champions by kind.
- Question 3's experiment-4 correlations now given over the 43 rows and over the 35 distinct runs, with the seven
  default-cell duplicates and the two shared ablation runs named.
- The four proposed hypotheses renumbered H-085 to H-088, after the learning-dynamics page's H-083 and H-084.
- H-071 cited as the registered hypothesis the clustering bears on; F-052 cited for the K6 kind.
- The six-copy breakdown corrected to unique counts (horizon 38, sweeps 142, growth 7, NEAT 3, evolution 3 = 193).
- "Every descriptor" corrected to fourteen of 18, the four exceptions named. The review named twelve of 18 and
  listed first attack and thirst among the exceptions; `descriptor_correlations.csv` has both larger in magnitude
  for the population rate (0.18 against 0.03, 0.08 against 0.05), so the count applied is fourteen.
- Frontier rows at 7 wins: eight, survival 191 to 248.
- By-learner averages labelled (all cold PPO against frontier-only; the 21 single-variant PPO rows against the 17 on
  0.11.1); the imitation control is five champions.
- Question 5: sizes ran at most 80 iterations (imitation 80, 70, 60); the two repeated imitation rows named and the
  Spearman given over the 14 distinct champions (-0.20, p 0.49) beside the 16-row figure.
- The frontier claim reduced to the five settings with a vector, with the K1, K2 and K4 exceptions named.

Findings declined: none.
