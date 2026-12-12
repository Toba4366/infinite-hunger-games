# Experiment 7D design: the cross-tournament of the existing champions, first pass

Status: **draft for independent design review, then freeze**. Evidence grade: design. Written 2026-12-11 against main at
8cf2fbc (0.12.1 plus the program's documents) while experiment 6B runs. Nothing here has been run, and nothing here
trains anything: 7D plays saved champions on fresh seeds.

Authority: RESEARCH_DECISIONS.md 2026-12-11 item 8. Experiment 7D is authorised at up to four additional machine-hours,
tracked separately from experiment 6, to run between 6C and 6D once P2, P3 and P8 are independently validated and this
design is frozen and reviewed. Exploratory behavioural hypotheses are kept apart from confirmatory claims throughout.

What this document adds to the stage entry in [EXP7_DESIGN.md](EXP7_DESIGN.md) section 3.4: the member list counted
from `results/`, the structures the runner can play today against the ones that wait for P1, three pre-registered
confirmatory claims with their tests, correction, decision categories and power, the exploratory analyses labelled as
such, the hours with their band and the rule for what is cut, the data products, the freeze procedure and the stop
rules. Design standards follow [EXP6_DESIGN.md](EXP6_DESIGN.md) 1.2 to 1.6 (the run as the unit, pairing by seed kept
for control and not counted on for power, bootstrap over units, Holm within a family, a held-out bank no setting was
tuned against) and the five decision categories of [EXP6D_STATS_REVIEW.md](EXP6D_STATS_REVIEW.md) section 7. Chance
lines follow the erratum [../../../results/ERRATUM_2026-12.md](../../../results/ERRATUM_2026-12.md): one copy among 23
voters wins 1 in 24 by luck (0.0417); K copies in the 24-tribute field win K in 24, so six copies win 0.25.

## 0. The design in one table

| Item | First pass (this design) | Second pass (deferred to P1's heterogeneous-slots slice) |
| --- | --- | --- |
| Members | every champion under the one-learner rules (experiments 5, 5b, 6 as finished at the freeze), deduplicated by file hash; the pre-0.10 champions as a conditional exploratory tier | the same, plus the voting-brain references |
| Structures | solo (one copy among 23 voters) and team at K = 6 (six copies among 18 voters), both 150 games; a small archetype-field block for F-064 | panel round robin; pairwise outlast |
| Bank | `confirmatory_T2_60000` version 1, seeds 60000 to 60149 (P8); never the used 50000 bank | a bank to be declared in the second-pass design (section 8) |
| Confirmatory claims | C1 and C2 (H-071's ranking half: the 64-game kind L1 against the frontier kind L0, solo and team); C3 (which champions are statistically above their chance line, solo and team, Holm over every member and both lines) | H-098 (cycles), the empirical game, alpha-rank |
| Exploratory | legacy-against-fresh bank check; solo-against-team disagreement; kills, survival and wins; the kind clustering replicated on P2's fresh rows; champions against the imitation reference; the archetype-field anchor; the pre-0.10 tier | opponent-specific competence, non-transitivity, exploitability (7F) |
| Games and hours | 55,200 games for the confirmatory tier, 1.53 h at 10 games a second (1.02 to 3.07 h at 15 to 5); the only measurement of a tournament rate is a lower bound of 3.8 to 4.8 games a second (section 7), so the planning figure is the band's low end until the gate-3 replay measures it; up to 36,150 more for the exploratory tier if the measured rate leaves room (it needs about 7.3 games a second) | 49,875 games, 1.4 h at 10 a second, in a budget of its own |

## 1. Questions

### 1.1 Registry entries this pass serves

The registry (`RESEARCH_QUESTIONS.yaml`) assigns RQ-050, RQ-059 and RQ-066 to domain F; RQ-013 and RQ-058 are domain G
and are served as a side product.

| RQ | Domain | Question (abridged) | What the first pass does | What waits |
| --- | --- | --- | --- | --- |
| RQ-050 | F | How do the champions of different blocks rank; are the 64-game champions a new kind | the solo and team ranking of every member on one fresh bank; the test of H-071's "ranks differently" half (C1, C2) | the ranking against each other (pairwise) |
| RQ-059 | F | Do six copies of a solo-trained champion beat the voting brain | the team structure at the 6/24 line on fresh seeds, every member (C3's team half); status today `not_supported` (F-063) | nothing |
| RQ-066 | F | Is the empirical game among the champions transitive; where do the 64-game and archetype champions sit | **nothing**: transitivity needs cross-play games (section 8) | everything: the second pass |
| RQ-013 | G | Is any learner at least as strong as an equal voter; does any beat the imitation control by a corrected margin | C3's solo half answers the first clause per champion on fresh seeds; the imitation reference comparison is exploratory (E5) | a stronger control (RQ-058) |
| RQ-058 | G | Is a stronger control needed | the imitation controls' fresh-bank rates are measured; the tuned voter waits | the `teacher_genes` voter as a member (section 3.3) |
| F-064 (RQ-049) | F | A field of cowards against a field of brawlers, one seed | the archetype-field anchor block the statistical audit assigned to 7D's four hours ([../analyses/STATS_AUDIT.md](../analyses/STATS_AUDIT.md) section 4: "no new cells, within 7D's 4 h") | replication at more seeds (7C, 7E) |

### 1.2 Hypotheses

Registered, tested here: **H-071** (RQ-050; `HYPOTHESES.yaml` line 75): the 64-game champions are a distinct
behavioural kind that ranks differently against the frontier's champions. The "distinct kind" half has exploratory
support from [../analyses/RETRO_BEHAVIOUR.md](../analyses/RETRO_BEHAVIOUR.md) question 1 (three of the four batch64
champions cluster with experiment 4's six-copy PPO kind, K4, and four of five 64-game champions form the one-learner
cluster L1); the "ranks differently" half is untested and is what C1 and C2 test.

Registered, exploratory here: **H-086** (RQ-050, RQ-059): attacking rather than fleeing when hurt predicts solo wins
and not team wins; healthy combat decisions near the field predict team wins. The behaviour vectors are legacy-bank
measurements (30 replays of six copies on seeds 50000 to 50029); the fresh solo and team rates give the outcome side
of the correlation on new games (E2). **H-085** (the kind follows trajectories per update) is not tested by a
tournament and is not touched.

Registered, not testable in this pass: **H-098** (RQ-066; cyclic triples in the pairwise matrix).

No new hypothesis is registered by this design. The confirmatory claims below are operationalisations of H-071's
second half and of RQ-059's and RQ-013's questions; registering them as further hypothesis ids would double-count.

## 2. Members

### 2.1 The count, read from `results/` on 2026-12-11

Glob `results/*/runs/*/champion.json`, read only: **550 files**. Twelve sit in folders the project never published
(`smoke_grow`, `smoke_neat`, five `superseded*` folders) and are excluded. The remaining **538 published files are 400
distinct policies** by SHA-256 of the file: byte-identical files are the same champion saved into more than one run
folder (the imitation champion of a seed is written into every setting at that seed because imitation does not read
the reward; three bar-ablation cells are byte-identical, as their page says). The files by experiment and seed, with
the rule regime read from each run's `config.json` `code.describe`:

| Regime (code) | Experiments | Files | Distinct | Seeds | Folders by family |
| --- | --- | --- | --- | --- | --- |
| 0.10.3 `exp5-honest-bars*` (one-learner rules) | 5: frontier 11 settings x 4 seeds x 3 variants (132), baseline_s16 (5), batch_e4/8/16/32/64 (14), rewards2 farsighted and shaped (10), legal_on and legal_off at seed 16 (2), archetype coward and brawler (2) | 165 | 122 | 16, 19, 20, 21 | 23 families, 56 folders |
| 0.11.1 `v0.11.1` (one-learner rules) | 5b: batch64 (4), legal_on and legal_off at four seeds (8), bar_beat1 at five bars (5, three identical), frontier no_damage and no_placement at seed 22 (6) | 23 | 20 | 16, 19, 20, 21, 22 | 10 families, 19 folders |
| 0.12.x `v0.12.1-*` (one-learner rules) | 6A k_mild and k_strong (10), 6B linear (5) and cosine (1 so far), the 6A/6B control at seed 22 (1) | 17 | 17 | 16, 19, 20, 21, 22 | 5 families, 17 folders |
| **One-learner rules, tier 1** | | **205** | **159** | | **of which 49 imitation files are 5 distinct controls (seeds 16, 19, 20, 21, 22)** |
| pre-0.10 (`None`, `v0.9.0`, `exp3-*`, `exp4-*`; six-copy rules, point bars) | 1 to 4: full_methods, sensitivity, sizes, initializers, lessons_*, rewards_* (shaped, farsighted, evolution), the reward sweeps (ablations, pareto, kill, schedule, gamemaker, damage, placement), horizon, growth_* | 333 | 241 | 0, 1 | 79 families |
| **Published total** | | **538** | **400** | | |

Two notes on counts other documents carry. [P2_P8_P3_SPEC.md](P2_P8_P3_SPEC.md) 3.6 says `results/` holds 1,019
`champion.json` files: `find results -name 'champion*.json'` gives 1,021 today, of which 467 are under
`runs_first_budget/` (the experiment-1-to-4 first-budget champions, not final champions) and the rest are the 550
above plus a few renamed copies; the glob this design uses is the one P3's manifest resolves, and the manifest, not
the file system, decides who plays. EXP7_DESIGN.md 3.4 planned "about 100 members"; the honest count under the
one-learner rules is 159 distinct policies today.

**Projected count at the freeze.** 6B has four cells to go (cosine at seeds 19 to 22) and 6C has ten (decay_fast and
decay_slow at S1, from `experiments/manifests/exp6c_lesson_reset.yaml`), so tier 1 is expected to hold **219 files,
about 173 distinct policies** when the manifest is frozen in the gap before 6D. Every hour figure in section 7 uses
173; the manifest records the actual number.

### 2.2 Tiers and roles

- **Tier 1, confirmatory: every published champion trained under the one-learner rules** (0.10.3, 0.11.1, 0.12.x), one
  entry per distinct file hash, role `evaluated`. The imitation controls are tier-1 members with role `reference`:
  the five distinct controls are the project's "equal voter copied" reference (RQ-013), and their fresh-bank rates
  are the line E5 compares every champion against. Byte-identical files are played once and the rows attributed to
  every member id that shares the hash (`members.csv` carries the hash; the manifest lists every file so provenance
  is complete). **Decision**: tier 1 is defined by rule regime, not by the retrospective's hand-picked list, because
  C3 asks about every champion and because selecting members after looking at legacy results would make the
  fresh bank a second look at a chosen few.
- **Tier 2, exploratory and conditional: the 241 distinct pre-0.10 champions.** They were trained under the six-copy
  rules on 0.7 to 0.9 code and evaluated only in six-copy tournaments; their files load through `load_champion_spec`
  (`hunger_games/research/comparison.py` line 266: a flat weight list with its `neural` block, or a NEAT genome as a
  dictionary). The tier is not one file shape: of the 333 files, 44 lack the `input_mask`, `action_mask` and
  `legal_mask` keys and take the defaults, the sizes block holds 1,088-weight (`hidden_layers` [16]) and
  15,824-weight ([128, 64]) genomes beside the 5,872-weight default, nine are NEAT dictionaries and eight are GA files
  with a `generations` key (counted on 2026-12-11 from the files). All of them go through the same loader, but whether the observation
  vector's 50 inputs mean the same thing to a 0.9.0 network as to a 0.12 one is for the lane to state, not assume.
  The gate: each loads and plays a seeded game without error; a champion that fails is listed in `members.csv` with
  `status: load_failed` and no rows. Tier 2 plays only if the measured rate leaves room (section 7), at 75 games per
  structure, labelled "trained under the six-copy rules, played under the 0.11 rules", and is never pooled with tier 1.
  NEAT and GA champions are in this tier (their genomes load; experiments 5 onward trained none).
- **Flagged: the retrospective's eight candidates** (RETRO_BEHAVIOUR.md question 4), ten files. They are members like
  any other and are flagged in the manifest (`flag: retro_candidate`) so the results page can report them by name
  without any selection happening after the fresh games.

| # | Candidate | File (run folder / variant) | Tier | Legacy solo of 75 | Legacy team rate | Kind |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | batch64_s21 cold PPO | `batch64_s21_20261107_122812/ppo` | 1 | 12 | 0.280 | K4 / L1 |
| 2 | legal_on_s19 cold PPO | `legal_on_s19_20261108_004414/ppo` | 1 | 12 | 0.240 | K6 / L0 |
| 3 | archetype_coward cold PPO | `archetype_coward_20261028_193555/ppo` | 1 | 12 | 0.080 | K6 / L0 |
| 4 | batch64_s20 cold PPO | `batch64_s20_20261107_092533/ppo` | 1 | 5 | 0.240 | K6 / L0 |
| 5 | frontier kill_k2_s21 cold PPO | `frontier_kill_k2_s21_20261020_114506/ppo_cold` | 1 | 10 | 0.187 | K6 / L0 |
| 6 | rewards2_farsighted warm REINFORCE | `rewards2_farsighted_20261003_123505/reinforce_warm` | 1 | 7 | 0.280 | no vector |
| 7 | imitation controls, seeds 19 and 21 | any of the eleven identical files per seed, e.g. `frontier_decay2_kill2_g0.995_s19_20261011_013454/imitation`, `..._s21_20261019_083428/imitation` | 1 | 2, 5 | 0.213, 0.200 | K7 / L3 |
| 8 | experiment 4: schedule decay2_kill2 cold PPO; horizon 0.9975 cold PPO | `schedule_decay2_kill2_s0_20260918_230731/ppo_cold`; `horizon_g0.9975_s0_20260911_213934/ppo` | 2 | six-copy only: 29 of 75, 40 of 150 pooled over seeds | | K? / K3 |

The archetype block brains (coward, brawler) are fields in this design (section 3.2), not members, as the
retrospective recommends.

### 2.3 References that wait

The voting brain at default genes and at `teacher_genes`, and the three block presets as single tributes among voters,
are the `kind: voting` and `kind: blocks` references of P3's manifest. Playing one of them at one slot among 23
default voters puts two different brains in one game, which `play_rl_episode` cannot do today (every non-learner slot
is one `create_brain` call, `hunger_games/training/reinforce.py` lines 293 to 312; P2_P8_P3_SPEC.md 3.5). They are
therefore second-pass members. The default voter among default voters is in any case the exchangeable case whose
line is 1 in 24 by construction; the `teacher_genes` voter is the one that carries information (RQ-058).

## 3. Structures

### 3.1 First pass: what the runner plays today

Both structures play one `LearnerSpec` with K copies against a uniform field from the config, which is what
`_play_tournament` does; P3 adds the manifest, the bank, the P2 rows and the provenance.

| Structure | Roster | Games per member | Chance line | What it scores | Serves |
| --- | --- | --- | --- | --- | --- |
| `solo` | one copy of the member among 23 voting brains at default genes (`voters_default`) | 150 on T2 | 1/24 = 0.0417, 6.25 of 150 | one tribute's competence against the fixed reference: the standardised solo rate, the primary competitive outcome of the program | C1, C3 solo half, E1 to E5 |
| `team` at K = 6 | six copies among 18 voters, field held at 24 (`learner_ids(24, 6)`, EXP7 2.1) | 150 on T2 | 6/24 = 0.25, 37.5 of 150 | the six-copy shared-policy team's capture rate, the same roster and line as every legacy population tournament | C2, C3 team half, E1, E2 |

Why 150 and not 75: EXP7 3.1's reasoning holds here, with tournaments costing minutes. At 150 team games the binomial
sd of a team rate at 0.25 is 0.035 (0.050 at 75), and the legacy data show no overdispersion in the team rate
(EXP7 2.2 item 2: variance ratio about 0.96), so 150 games halve the variance of every team figure. At 150 solo games
the binomial sd of a rate at 0.08 is 0.022 (0.031 at 75). Both structures share the same 150 seeds, so every member
is paired with every other by seed.

### 3.2 The archetype-field anchor block (F-064)

The audit's replication row for F-064 reads "no new cells, within 7D's 4 h: 7D's cross-tournament puts a common
control among the fields". The archetype pages tournamented each archetype champion only against the field it
trained in, so no control exists in either field and the 1-in-24 line has no anchor there (the block field is not
exchangeable with a neural tribute). This block supplies the control:

- Members (11 distinct): the archetype coward and brawler champions; the five imitation controls; the four batch64
  champions (the strongest voter-trained kind, L1 and L0 both represented).
- Fields: `block_coward` and `block_brawler` (23 block-program tributes, `brain_name: blocks`, `block_program` set),
  uniform fields that run on today's episode code.
- Structure: solo, 150 games on T2, each field. 3,300 games.
- Reading: the imitation controls' rate in each field is the reference that F-064's 12 of 75 among cowards and 0 of
  75 among brawlers were missing. Exploratory and descriptive, one seed per archetype champion; it tells the next
  F-064 revision what a non-learning tribute wins there and does not raise F-064's grade on its own.

### 3.3 Second pass: what waits for P1's heterogeneous-slots slice

The panel round robin (one copy of the member among 18 voters and the five declared panel members) and the pairwise
outlast (A and B plus 22 voters) need two or more policies in one game and are refused by P3's script with
`NotImplementedError("requires the heterogeneous-slots slice of P1")` until the slice lands
(OPPONENT_POOL_ARCHITECTURE.md 2.2; P2_P8_P3_SPEC.md 3.5). With them wait the Bradley-Terry fit, the cyclic-triple
count, alpha-rank, the mean finishing rank, the voting and block references of 2.3, and 7E's league field. The second
pass gets its own design document; one point it must settle is raised in section 8 (the bank the pairwise subset is
chosen on).

## 4. Bank, field and what is held out

- **Bank.** `confirmatory_T2_60000`, version 1, category `confirmatory_test`, seeds 60000 to 60149, declared in
  EXP7_DESIGN.md section 4 on 2026-12-07 before any 7D game and shipped in P8's retroactive classification
  (P2_P8_P3_SPEC.md 2.3). It lives as a `contiguous(...)` record in `hunger_games/research/seeds.py` on the
  `dev-0.13.0` branch (commit 2dc1df2, status `fresh`, no `used_by`); only drawn banks are saved as files under
  `experiments/seed_banks/`, so the folder holds `robustness_T3_v1.json` and no T2 file, and that is as the module
  intends. Its name and version go into every row (`seed_bank` column), into `seed_bank.json` and into
  `provenance.json`. No member was selected or tuned on it. The used bank `legacy_tournament_50000` (seeds 50000 to
  50074, category `screening_selection`) is never played in this experiment; the legacy rates are read from the
  committed `cells_*.csv` and `results.csv` files for the bank check E1 and labelled legacy. P3 refuses a
  `screening_selection` bank without `--legacy`, and the manifest does not pass `--legacy`.
- **Status change.** After the run T2's `status` goes from `fresh` to `used` and its `used_by` gains `EXP-7D`, in the
  same reviewed commit as the results page. Because EXP7_DESIGN.md section 4 names T2 as "every evaluation in
  experiment 7", the design records here that 7D's confirmatory claims are the first use, that 7A to 7E's later use of
  the same bank is evaluation and not selection, and that nothing in 7D's results may be used to choose a member for
  a later structure on T2 (section 8).
- **Field.** `voters_default`: 23 voting brains at the default genes, the one reference field of every stage
  (EXP7 2.3). The two archetype fields of 3.2 are held-out fields for every member except the archetype champion
  that trained in them, which `members.csv` marks `in_distribution` for that field.
- **Training seeds** are not an axis here; every member is a finished champion. Where a group holds several
  champions from one training seed (cold and warm PPO of one frontier cell share the arena draws), they are not
  independent runs in the strict sense; section 5.5 names this.
- **Leakage check.** P8's `check_disjoint("confirmatory_T2_60000", "legacy_tournament_50000", "validation_90000",
  "retention_91000", "confirmation_190000", "criterion_confirmation_900000")` runs before the first game and stops
  the run on any overlap (the last name is the comparison criterion's own confirmation bank, which the first
  inventory missed and `seeds.py` now carries). The
  training games' seeds were drawn from the whole 31-bit range, so a training game of some run may have landed on a
  T2 seed by chance (expected 0.014 collisions per 64-game run, P2_P8_P3_SPEC.md 2.2); this is recorded, cannot be
  undone, and is negligible at 150 seeds.

## 5. Pre-registered confirmatory claims

Few, by instruction. Each claim names its unit, test, interval, correction, margin and the decision rule, before any
fresh game is played. The unit everywhere is the champion: one trained policy, one row, its 150-game rate as the
measurement. Every test is two-sided unless it says otherwise; the predicted direction is stated so a reversal is
read as a reversal.

### 5.1 The groups, fixed now from the legacy clustering

The kinds come from RETRO_BEHAVIOUR.md question 1, computed on the legacy behaviour vectors (30 six-copy replays on
seeds 50000 to 50029) and recorded in
[../analyses/scripts/retro_behaviour/champions_clustered.csv](../analyses/scripts/retro_behaviour/champions_clustered.csv),
column `kmeans_one` (the one-learner-only k-means at k = 5). The labels are frozen with this design; no fresh game
re-labels a member. The owner's phrasing "K4 against K6" names the all-champion kinds; in the one-learner set K4 has
four members and K6 thirty-five, and the one-learner clustering puts the same contrast as L1 (the 64-game kind, six
members) against L0 (the frontier kind, 34 members), which is the retrospective's own comparison (Mann-Whitney over
6 against 34: solo p 0.11, population p 0.009, uncorrected, legacy bank). **Decision**: C1 and C2 use L1 against L0,
because L1 is the cluster that holds four of the five 64-game champions and L0 is K6 exactly (34 of its 35
one-learner members; the 35th, batch64_s16, sits in L1), so the two framings differ by one champion, and the
one-learner clustering was fitted on the population the claim is about. Appendix A lists every member of both
groups by run folder and variant. Members of L2 (never fought), L3 (the imitation kind) and L4 take part in C3 and
the exploratory analyses and not in C1 or C2.

Legacy figures for the two groups (75 games, bank 50000; rates): L0 solo 0.073 (sd 0.046), team 0.115 (sd 0.056);
L1 solo 0.109 (sd 0.047), team 0.200 (sd 0.067). Differences L1 minus L0: solo +0.036 (5.4 wins of 150), team
+0.085. These are the effect sizes the fresh bank is asked to reproduce, and they are the only numbers from the legacy
bank that enter a confirmatory decision, as the predicted direction and as the basis of the power statement.

### 5.2 C1: the 64-game kind's solo rate against the frontier kind's (H-071, ranking half; RQ-050)

- **Statement.** On T2, the mean standardised solo rate of the six L1 champions exceeds that of the 34 L0 champions.
- **Test.** Welch's t over champions (6 against 34), two-sided, with its 95 percent interval on the difference of
  mean rates; Mann-Whitney beside it. Secondary check: a percentile bootstrap over the 150 shared seeds (resample
  seeds with replacement, recompute every champion's rate on the resampled seeds, then the group difference; 2,000
  draws, draw seed recorded in `provenance.json`), which is the by-seed pairing of EXP7 2.2 item 3; it is reported
  for control and does not decide.
- **Margin.** M_solo = 0.067, five wins of 75 scaled to 150 games (10 of 150), the program's practical threshold
  (EXP6_DESIGN.md 1.6).
- **Power, from the legacy sds reduced to 150 games** (between-champion component kept, binomial component recomputed
  at 150): sd about 0.041 in L0 and 0.040 in L1, Welch SE 0.018, df about 7, 95 percent half-width 0.043 (6.4 wins
  of 150); the difference detectable at power 0.80 is 0.058 (8.8 wins of 150) at the nominal 0.05 level and 0.067
  at the Holm first-step level of 0.025. The legacy point estimate, 0.036, is below both: the power to detect it is
  about 0.42 at 0.05 and 0.30 at 0.025 (noncentral t, checked by simulation in the review). **C1 is powered to
  confirm only a solo difference larger than the one seen on the legacy bank**; a legacy-sized difference will
  usually land in category 4a. The design keeps C1 because the owner asked for the solo
  rank order between the kinds, and says in advance what it can and cannot show.

### 5.3 C2: the 64-game kind's team rate against the frontier kind's (H-071, ranking half; RQ-050, RQ-059)

- **Statement.** On T2, the mean team capture rate at K = 6 of the six L1 champions exceeds that of the 34 L0
  champions.
- **Test.** As C1 (Welch over champions, Mann-Whitney beside, the by-seed bootstrap as the control).
- **Margin.** M_team = 0.05, the team-rate difference EXP7 3.1 sizes its stages to detect.
- **Power.** sd about 0.050 in L0 and 0.059 in L1 at 150 games. The Welch standard error is dominated by the
  six-member group: sqrt(0.050^2 / 34 + 0.059^2 / 6) = 0.026, df about 6, half-width 0.061 (9.2 captures of 150);
  the difference detectable at power 0.80 is 0.084 at the nominal 0.05 level and 0.098 at the Holm first-step level
  of 0.025. At the legacy difference of 0.085 the power is about 0.81 at 0.05 and 0.67 at 0.025 (noncentral t;
  40,000 simulated Welch tests give 0.80 and 0.66). An earlier draft of this section gave SE 0.023, half-width
  0.053, detectable 0.073 and power 0.92; those figures hold only if L1's sd were 0.050 like L0's, and the review
  replaced them. **C2 is the better-powered claim of this design, at about 0.8 when it is tested at 0.05 and about
  two thirds when Holm tests it first at 0.025.**

**Correction for C1 and C2.** They are two tests of one hypothesis (H-071's ranking half), so Holm over the two:
the smaller p is compared with 0.025, the larger with 0.05. H-071's ranking half is "supported" when both land in
category 1, "supported for the team structure only" when C2 alone does (the result the legacy data predict), and
"not supported" when neither does; a category-3 result on either (L1 below L0) is "contradicted" for that
structure.

**Decision categories for C1 and C2**, applied verbatim from EXP6D_STATS_REVIEW.md section 7 with E the group
difference L1 minus L0, (L, U) its Welch 95 percent interval, p_H the Holm-adjusted p and M the structure's margin:

| # | Category | Rule |
| --- | --- | --- |
| 1 | Evidence of a practically meaningful difference in the predicted direction | p_H < 0.05 and L > 0 and E >= M; sub-label "meaningful at the lower bound" when L >= M |
| 2 | A real difference smaller than the threshold | p_H < 0.05 and L > 0 and U < M |
| 3 | Reversal (L1 below L0) | p_H < 0.05 and U < 0; sub-label "of at least the threshold" when U <= -M |
| 4a | Inconclusive | L <= 0 <= U and U >= M, or the unadjusted interval excludes zero but p_H >= 0.05 |
| 4b | Inconclusive on size | p_H < 0.05 and L > 0 and E < M <= U |
| 4c | No meaningful difference; a reversal not excluded | L <= 0 <= U and U < M and L <= -M |
| 5 | Equivalence | L <= 0 <= U and -M < L and U < M (TOST at 0.025 each side; the 90 percent version reported beside, labelled, not the verdict) |

What the member counts make reachable (half-widths at the planning sds; the page recomputes them from the observed
ones). C1 (half-width 0.043, M 0.067): category 1 needs E >= 0.067 with L > 0; category 2 is unreachable (it needs
E > 0.043 and E < 0.024 at once); category 5 needs |E| < 0.024, which a legacy-sized fresh difference can produce;
category 4c needs E between -0.043 and -0.024; category 3 needs E < -0.043; the reachable outcomes are 1, 3, 4a, 4b,
4c and 5, and the likely ones are 4a and 5. C2 (half-width 0.061, M 0.05): category 1 needs E >= 0.061; category 2
is unreachable; category 5 needs U < 0.05 and L > -0.05 at once, which a half-width of 0.061 cannot give, so it is
unreachable too; category 4c needs E between -0.061 and -0.011; the reachable outcomes are 1, 3, 4a, 4b and 4c. The
page will say so beside the verdicts.

### 5.4 C3: which champions are statistically above their chance line (RQ-059 team; RQ-013 solo)

- **Statement.** For every tier-1 distinct member, the solo rate is above 1/24 and the team rate above 6/24 on T2;
  the design predicts that several champions clear the solo line and that no champion's team clears the team line
  (F-063's reading, now on fresh seeds).
- **Test.** Per member and per line, the exact one-sided binomial tail over 150 games (`binomial_tail` in
  `hunger_games/training/common.py`), the test the project's pages already use for a single champion against a
  line. A champion's 150 games are 150 looks at one policy; against a fixed line with the policy fixed this is the
  right null for that champion, and the independence it assumes is across the champion's own seeds, not across
  champions. The exact Clopper-Pearson 95 percent interval is reported with every rate.
- **Correction.** Holm over the whole family: every distinct tier-1 member at both lines, 2m tests (about 346 at
  m = 173). Nothing is reported as "statistically above" unless its Holm-adjusted p is under 0.05. Beside the
  corrected verdicts the page reports the uncorrected count of members observed above each line against the count
  expected under the null (at 0.25 a team is observed above 37.5 of 150 about half the time; at 1/24 a solo
  champion is above 6.25 of 150 about 44 percent of the time), the erratum's three-way distinction (observed
  above, statistically above, aggregate) applied once more.
- **Thresholds at m = 173 distinct members and 150 games** (exact): solo **18 of 150 (0.120)**; team **59 of 150
  (0.393)**. At the legacy top rate of 0.16 a solo champion clears the solo threshold with probability 0.93, at
  0.12 with 0.54. A team at a true 0.28 (the legacy maximum) clears the team threshold with probability under 0.01;
  at 0.34 with 0.10; at 0.38 with 0.40. **So C3's team half can confirm only a team far above the line; the F-063
  reading "no team is statistically above 6/24" is the expected outcome and is a replication of F-063, not a new
  result, unless a team reaches about 0.39.** The aggregate question (are the batch64 setting's four teams above the
  line as a group) is exploratory E1, because at four runs it has power 0.07 for a true 0.28 and would be reported
  as inconclusive almost whatever happens.
- **Decision rule.** RQ-059 keeps `not_supported` if no team is Holm-significant above 0.25; it moves to
  `supported` for the named champions whose teams are, with the count. RQ-013's first clause gains, per champion,
  "above the 1-in-24 line on 150 fresh games after correction over 346 tests" or not; the registry entry's status
  stays `inconclusive` until RQ-058's stronger control exists, because the second clause (beats the control by a
  corrected margin) is exploratory here (E5).

### 5.5 What the confirmatory analysis does not control

- Champions in one group share training seeds and settings (a frontier cell's cold and warm PPO share seed and
  arena draws; the legal_on and legal_off pairs share seeds). Welch treats the 34 L0 champions as independent; a
  sensitivity run with one champion per (setting, seed) pair, chosen by a rule fixed now (the cold variant, else
  the one listed first in Appendix A), is reported beside the primary. The rule treats a cell as one training run
  of one code version: `legal_on/ppo` (0.10.3, seed 16) and `legal_on_s16/ppo` (0.11.1, seed 16), and the matching
  `legal_off` pair, are separate runs on different code and both stay; only the cold and warm variants of one run
  folder are collapsed. The sensitivity run's power is the primary's (the L1 group, not the L0 count, sets the
  standard error: at 26 against 6 the C2 half-width is still 0.061).
- The kinds were defined on legacy-bank replays; the same seeds produced the solo and team legacy rates. The fresh
  bank breaks the outcome side of that circularity, not the labelling side; E3 asks whether the labels replicate.
- Six against 34 is unbalanced; Welch's df (about 6 to 7) carries that. No claim is made about the two members of
  L4 or the six of L2.
- Every rate is one champion's; a champion's 150 games on one map set are not 150 independent draws of "the
  setting". C1 to C3 are statements about these champions, not about their settings; the settings' claims belong
  to experiments 6 and 7A to 7C at eight seeds.

## 6. Exploratory analyses (labelled; they raise no grade)

- **E1. The bank check.** Every tier-1 file carries a legacy solo and team rate in its experiment's `summary.json`
  (205 files today, 159 distinct; 219 and about 173 at the freeze; the 188 of F-063 are experiments 5 and 5b
  alone, before 6A and 6B). The check runs over distinct champions, one row per hash, because the eleven copies of
  an imitation control at one seed are one policy and would otherwise be eleven agreeing points. The fresh rate
  against the legacy rate: Spearman over champions for each structure, the mean fresh-minus-legacy difference with
  its interval (the regression toward the mean a selection bank produces), and the four batch64 teams as a group
  against 0.25 (run-level one-sample t on four champions, 3 df; pooled 600 games as a labelled game-level figure).
  This is the comparison EXP7 3.4 calls a bank check; the legacy numbers are at the same 6/24 roster, as the erratum
  established, so the only thing that changes is the seeds.
- **E2. Solo against team disagreement, and H-086.** Spearman between the solo and team rankings over tier-1
  champions with a bootstrap interval; the champions whose two ranks differ most, named; the legacy behaviour
  descriptors (54 champions with a vector) correlated with the fresh solo and fresh team rates, with the attack-or-
  flee-when-hurt descriptor and the healthy-combat-decisions descriptor reported first because H-086 names them. No
  correction over 18 descriptors by two targets; the p-values are descriptive, as in the retrospective.
- **E3. The kind clustering replicated on fresh games through P2's rows.** P2's `solo_games.csv`, `team_games.csv` and
  the copies tables carry per game: kills, opponent kills and copy kills, placement, survival, cause and method of
  death, the attack and flee counts, the four injury-response counts, proximity by alive bin, entropy. From them a
  per-champion descriptor vector is built on T2 (a subset of the retrospective's 21, with the four columns that
  need the full telemetry tables omitted), standardised, and k-means at k = 5 is fitted on tier 1; the adjusted Rand
  index against the frozen `kmeans_one` labels, over the 54 champions that have both, is the replication statistic.
  Done for the team structure (the condition the legacy vectors were measured in) and for the solo structure (the
  condition the retrospective asked for and never had). The engineering note of RETRO_BEHAVIOUR.md ("the vector
  should be taken under the solo condition as well") is met here without a replay script.
- **E4. Kills, survival and wins.** Spearman of per-champion kills a game with wins and with survival, by structure,
  over tier 1, and again with the never-fighting champions (kills at or below 0.1) removed, the retrospective's
  question 3 on fresh games under one rule set. Per game, from P2's rows, the within-champion association of a kill
  with a win (a champion's games with and without a kill) is tabulated for the first time.
- **E5. Champions against the imitation reference.** Each tier-1 champion's 150 solo games against the five
  imitation controls' 750 pooled games: Fisher's exact test, Holm over members, labelled game-level, with the
  reminder that five champions at chance are a weak control (RQ-058). The imitation controls' fresh team rate against
  0.25 is reported beside F-063's 0.18.
- **E6. The archetype-field anchor** (section 3.2): rates of the eleven members in the two block fields, with the
  imitation controls as the field's reference; no between-field or between-run test.
- **E7. Tier 2**, if played: the pre-0.10 champions' solo and team rates at 75 games, by family, beside their
  six-copy legacy rates; the two experiment-4 candidates named; nothing pooled with tier 1.

## 7. Compute

**Basis.** 10 games a second on six workers, the midpoint EXP7_DESIGN.md section 5 takes (line 554: "5 to 15 games a
second ... taken as 10"; the release benchmark's 14.5 to 15.5 at the top, the frontier's implied rate near 5), as
P2_P8_P3_SPEC.md 3.6 uses it. Team games of six copies play the same 24 tributes and carry no surcharge. The band is
the rate's own, 5 to 15 games a second. The measured rate per structure goes into `provenance.json`, so the second
pass is estimated from a measurement.

**What has been measured (review, 2026-12-11).** The 14.5 to 15.5 games a second is the training loop's rate at
64 games a batch; no cross-tournament rate exists. The nearest measurement is in the 6A and 6B ledgers: the runner
writes a variant's run folder when training ends (`_finish_variant`, `comparison.py` line 603) and then plays the
75 solo and 75 population tournament games and writes the report (`run`, line 754), so the gap between the run
folder's stamp and the ledger's `end` bounds the tournament time from above. Over the 17 completed 6A and 6B cells
the gap is 31 to 39 s for 150 games plus the report, so the tournament rate on six workers is **at least 3.8 to 4.8
games a second**, and higher by whatever the report took. That is the band's low end, not its midpoint. Until the
gate-3 replay of P2_P8_P3_SPEC.md 4.4 (75 games of batch64_s21 on six workers, a launch precondition) records its
wall clock, the planning rate for the 4 h cap is 5 games a second: tier 1 at 3.07 h, which fits, with no room for
tier 2 (everything at 5 a second is 5.08 h). The replay's measured rate is written into the manifest's freeze
entry and rules A and B are evaluated with it before the first game.

| Block | Members | Games per member | Games | Hours at 10 a second | Band (15 to 5 a second) |
| --- | --- | --- | --- | --- | --- |
| Tier 1 solo | 173 distinct | 150 | 25,950 | 0.72 | 0.48 to 1.44 |
| Tier 1 team at K = 6 | 173 | 150 | 25,950 | 0.72 | 0.48 to 1.44 |
| Archetype-field anchor | 11 | 2 x 150 | 3,300 | 0.09 | 0.06 to 0.18 |
| **Tier 1 total (confirmatory)** | | | **55,200** | **1.53** | **1.02 to 3.07** |
| Tier 2 (exploratory, conditional) | 241 distinct | 75 solo + 75 team | 36,150 | 1.00 | 0.67 to 2.01 |
| Everything | | | 91,350 | 2.54 | 1.69 to 5.08 |

Without the hash deduplication tier 1 is 219 x 300 + 3,300 = 69,000 games, 1.92 h (1.28 to 3.83). The deduplication
is therefore not needed for the confirmatory tier to fit at any rate in the band; it is needed for tier 2 to have
room, and P3's lane is asked to implement it (play each distinct hash once; attribute rows to every member id with
that hash). If P3 ships without it, tier 1 is played in full and tier 2 is almost certainly cut.

**Order of play**, fixed so that the confirmatory work is complete before anything optional runs: tier 1 solo, tier 1
team, the anchor block, then tier 2 solo, then tier 2 team. `--resume` lets an interrupted run continue from the last
whole structure.

**Rule A, the conditional tier.** After the anchor block, with elapsed hours h and the measured rate r games a second
(from `provenance.json`'s per-structure wall clock): tier 2 team and solo both play if h + 36,150 / (3,600 r) <= 3.5;
tier 2 solo alone plays if h + 18,075 / (3,600 r) <= 3.5; otherwise tier 2 is skipped and the skip recorded. The
half hour kept back covers the ranking computations, the provenance and the results page's tables. Both tiers fit
in 3.5 h only above 91,350 / (3.5 x 3,600) = 7.3 games a second; tier 2 solo alone needs 73,275 games in 3.5 h,
5.8 a second. Against the measured lower bound of 3.8 to 4.8, tier 2 is expected to be skipped unless the gate-3
replay measures a rate well above it.

**Rule B, the cut if the member count grows.** If the distinct tier-1 count at the freeze exceeds 200 (it should not:
the projection is 173, and nothing else trains before 6D), games per structure drop from 150 to 100 for the whole of
tier 1, never for part of it. The power consequence: the team-rate binomial sd rises from 0.035 to 0.043; C2's
detectable difference rises from 0.084 to 0.091 (power at the legacy 0.085 falls from 0.81 to 0.75 at 0.05, from
0.67 to 0.60 at the Holm first step); C1's from 0.058 to 0.063; C3's thresholds become 14 of 100 solo and 43 of 100
team (exact, 400 tests), with the solo power at a true 0.16 falling from 0.93 to 0.75. The cut is recorded in the
manifest before the first game, never after.

**Disk.** P2's tables for tier 1: about 55,200 game rows (about 11 MB) and 173 x (150 + 900) = 181,650 copy rows (about
32 MB); with tier 2 about 70 MB in all, under the 100 MB at which P2_P8_P3_SPEC.md 1.5 revisits plain CSV. The run
needs the runner's 5 GB floor plus 1 GB; 6B was suspended on 2026-12-09 by other software filling the disk
([../analyses/EXP6B_LOG.md](../analyses/EXP6B_LOG.md)), so the free space is checked and written to the log before
launch. 65 GB were free on 2026-12-11.

**Tracking.** The hours are logged in `analyses/EXP7D_LOG.md` and in COMPUTE_BUDGET.md under a 7D heading of their own,
separate from experiment 6's 296 h, as item 8 requires.

## 8. What the first pass cannot answer

- **Opponent-specific competence.** Every game here is against one field of identical voters (or identical block
  programs in the anchor). Whether champion A does well against champion B, or against a mixed field, needs two
  policies in one game: the panel and pairwise structures of the second pass.
- **Non-transitivity and the empirical game (RQ-066, H-098).** Cycles, alpha-rank, Bradley-Terry and the cyclic-triple
  statistic are properties of the pairwise matrix, which does not exist after this pass. A solo ranking is one
  strength axis by construction and cannot show a cycle.
- **Exploitability (RQ-067).** Needs a learner trained against a frozen champion (7F, P1).
- **Whether the 64-game kind is a kind.** C1 and C2 test whether members of a frozen cluster rank differently; they do
  not test the clustering. E3 asks whether the clustering replicates and is exploratory.
- **Anything about a setting.** One champion per (setting, seed) at most; setting-level claims are experiment 6's and
  7A to 7C's.
- **The second pass's selection problem, raised now.** EXP7 3.4 chooses the pairwise subset as "the 30 members nearest
  the top of the solo benchmark", which would make T2 a selection bank for those members and the pairwise games a
  second look at champions chosen on T2. The second-pass design must either choose the subset on legacy-bank data
  (already used; the retrospective's eight candidates and the legacy top 30 are such a rule) or play the pairwise
  structure on a bank P8 draws for it. This design does not decide it; it records that the first pass's results may
  not be used for that choice without a recorded decision.

## 9. Data products and where they live

**Run folder** `results/exp7d_<stamp>/`, written by `experiments/cross_tournament.py experiments/manifests/exp7d_pass1.yaml
--out results/exp7d_<stamp>/`, each file atomically and `complete.json` last (P2_P8_P3_SPEC.md 3.3):

| File | Content |
| --- | --- |
| `manifest.yaml` | the frozen manifest as given, byte for byte |
| `members.csv` | one row per member file: id, path, SHA-256, tier, role, flag, experiment, run, run seed, method, start, setting, rule regime, code commit and describe of the run, training field, `in_distribution` per field, kind labels (`kind`, `kmeans_one`) where a vector exists, `status` (`played`, `duplicate_of:<id>`, `load_failed`, `skipped:budget`) |
| `solo_games.csv`, `solo_copies.csv` | P2's tables with `member_id`, `slots`, `field` (structure `solo`, field `voters_default`) |
| `team_games.csv`, `team_copies.csv` | the same for K = 6 |
| `coward_games.csv`, `coward_copies.csv`, `brawler_games.csv`, `brawler_copies.csv` | the anchor block |
| `tier2_solo_*.csv`, `tier2_team_*.csv` | if played |
| `ranking.csv` | one row per distinct member: solo wins of 150 and rate with the Clopper-Pearson interval, team captures and rate, excess over each line, the one-sided exact p at each line and its Holm-adjusted value over the C3 family, rank by solo and by team |
| `claims.json` | C1, C2, C3 as computed: E, L, U, p, p_H, the category, the sensitivity run of 5.5, the bootstrap draw seed |
| `exploratory/` | E1 to E7 tables (`bank_check.csv`, `solo_vs_team.csv`, `kind_replication.csv`, `kills_wins.csv`, `vs_imitation.csv`, `archetype_anchor.csv`, `tier2.csv`) |
| `seed_bank.json` | P8's record: the banks used, `BANK_VERSION`, commit |
| `provenance.json` | the manifest resolved; commit and describe of the running tree and the worktree it ran from; Python, numpy, pandas versions; workers; wall clock and measured games a second per structure; games played; the SHA-256 of every file written; the design file's SHA-256 and the manifest's (section 10) |
| `complete.json` | sizes and hashes through `write_complete_marker` |
| `README.md` | P3's stub |

**Published copy** `docs/results/exp7d/`, committed with the results page in one reviewed commit after the run:
`README.md` (the results page, in the project's page layout), `members.csv`, `ranking.csv`, `claims.json`, the
`*_games.csv` tables (about 11 MB for tier 1), `exploratory/`, `provenance.json`, `seed_bank.json`, and the figures.
**Decision for the owner**: the copies tables (about 32 MB for tier 1) stay under `results/` with their hashes in the
published `provenance.json`; a gzipped copy is published only if the owner wants the repository to carry it. A row is
added to `docs/results/README.md`, a line to CHANGELOG.md under Unreleased, the registry entry EXP-7D is updated, and
FINDINGS.md gains entries only for C1 to C3 (the exploratory results are annotations and hypotheses, not findings).
Every write-up passes the cross-check agent before it is committed.

## 10. Freeze procedure

1. This document is reviewed independently; the review's findings and verdict are appended under "Review" and the
   fixes applied. Nothing in sections 2 to 7 changes after step 3 except through a dated amendment above the Review
   section, written before the first game.
2. The manifest `experiments/manifests/exp7d_pass1.yaml` is generated from the glob of 2.1 at the freeze stamp,
   with every tier-1 and tier-2 file listed by path and expected SHA-256 (a `sha256` field per champion; a small
   addition to P3's manifest schema, so that the frozen member list is also a frozen set of bytes), the groups of
   Appendix A as `group:` tags, the flags, the bank `confirmatory_T2_60000`, the structures `solo` and `team` at
   150 games, the anchor block's two fields, the tier-2 structures at 75 games marked `conditional: rule_A`, and
   `copies: {solo: 1, team: 6}`.

   **What P3 accepts today (review, 2026-12-11, `experiments/cross_tournament.py` in the `lane-p3` worktree at
   2dc1df2, untracked).** The script refuses any key it does not know (`check_keys`, `hunger_games/research/manifest.py`
   line 126). A champion entry may carry only `id`, `path`, `experiment`, `run`, `commit`, `checkpoint`, `role`,
   `training_field`; a structure only `kind`, `name`, `games`, `learners`, `panel`, `reserves`,
   `seat_permutation_seed`, `members`, `requires`; and the manifest has one top-level `field`, so one manifest plays
   one opponent field. It does not deduplicate by hash, does not check for an experiment-6 lock, and has no disk
   or wall-clock stop. The manifest described above therefore needs these schema additions, which are open item 1
   in full: champion keys `sha256`, `tier`, `group`, `flag`; structure keys `field` (overriding the top-level one)
   and `conditional`; play-each-hash-once with rows attributed to every id of that hash. **Fallback if P3 is frozen
   without them**: the first pass is four manifests the current schema loads, `exp7d_tier1.yaml` (field
   `voters_default`, solo and team at 150), `exp7d_anchor_coward.yaml` and `exp7d_anchor_brawler.yaml` (the eleven
   anchor members, solo at 150, fields `block_coward` and `block_brawler`), and `exp7d_tier2.yaml` (solo and team at
   75); the tiers, groups, flags and expected hashes live in a sidecar `experiments/manifests/exp7d_members.csv`
   whose SHA-256 is recorded with the manifests' in step 3 and checked against `members.csv` before analysis; the
   duplicates are listed once per hash in the manifests (the first file by path) and the other ids are attributed
   from the sidecar; and the lock, ledger, disk and hours checks of section 11 run in a launch script
   `experiments/run_exp7d.sh` between manifests, since the tournament script does not run them. Either way the
   refusal message for `panel` and `pairwise` is the script's own wording, not the one quoted in 3.3.
3. The SHA-256 of this file and of the manifest are recorded in RESEARCH_DECISIONS.md under the day's lead entry,
   with the member counts (files, distinct, tier 1, tier 2) and the hours projection, and EXP-7D's registry entry
   moves to `frozen`. From then on the script refuses a manifest whose hash differs from the recorded one unless an
   amendment line names the new hash.
4. Champions finished between the freeze and the launch (6C's last cells, if the freeze precedes them) are added by
   one amendment line listing ids and hashes, before launch; after the first game the member list is closed.
5. Preconditions checked and logged at launch: P2, P8 and P3 validated by their independent reviews
   (P2_P8_P3_SPEC.md 4.4 gates 1 to 6, including the stored-numbers replay of batch64_s21's legacy tournament, which
   is the proof that a saved champion plays the same game through P3 as it did through the runner); the tree the
   script runs from (the `prereq-0.13` worktree or its merge) and its commit; the golden gate green on that tree; the
   stop-rule checks of section 11.

## 11. Stop rules

- **No interference with experiment 6.** 7D runs only in the gap between 6C's last cell and 6D's first, as item 8
  says. Before launch and before every structure the script checks that no `results/exp6*.lock` exists (the
  orchestrator writes `results/<manifest>.lock` while a manifest runs, `experiments/orchestrate.py` line 224) and
  that the 6C ledger `results/exp6c_lesson_reset.ledger.json` shows every cell complete; if a lock appears or 6D is
  about to be launched, the script finishes the game batch in flight, writes what it has with `complete.json`
  marking the folder partial, records the abort in `analyses/EXP7D_LOG.md` with the time and the structures done, and
  stops. `--resume` continues from the last whole structure in the next gap; the seeds make the rows identical.
- **Workers.** Six, the runner's count, and none while any experiment-6 cell runs; 7D never shares the machine with a
  training cell, because the shared-machine slowdown (the first batch64 cell at 12.8 h instead of 6) would corrupt
  6's wall-clock figures and 7D's rate measurement alike.
- **Disk.** At least 6 GB free at launch; the script stops before a structure if under 5 GB.
- **Hours.** The wall clock is checked after every structure; rule A governs tier 2; if tier 1 itself is projected
  to pass 4.0 h (rate under about 3.8 games a second, well below the band), the run stops after the structure in
  progress, records the shortfall, and the lead brings the question to the owner rather than running on.
- **Code.** No change to any file under `hunger_games/` or `experiments/` between the freeze and the end of the run.
  A bug found during the run stops the run; the fix is reviewed, the design amended, and the run restarted from an
  empty folder (the tournament is deterministic, so no partial result is lost in value, only in time).
- **No training, no benchmarks.** 7D plays tournaments only. The P2 overhead measurement (P2_P8_P3_SPEC.md 4.4 gate
  4) is not part of 7D and waits for its own window.

## 12. Limitations of the design

- The confirmatory claims are about these champions on one fresh bank and one reference field. They say nothing
  about settings, and C3 is dominated by its correction: a team would have to reach about 0.39 to be called above
  the line, so the team half of C3 confirms F-063 by construction unless something unexpected happens.
- C1 is underpowered for the legacy effect size (about 0.42 at 0.05, 0.30 under Holm) and says so; it is kept
  because it was asked for. Keeping it costs C2: under Holm over the two, C2 is tested at 0.025 whenever its p is
  the smaller, and its power at the legacy difference falls from about 0.81 to about 0.67.
- C2's power is about 0.8 at the nominal level, not the 0.92 an earlier draft stated; the six-member L1 group sets
  the standard error, and no number of L0 members changes that.
- The kinds are legacy-bank constructs; the labels are frozen, which is what makes C1 and C2 confirmatory, and it also
  means a wrong label stays wrong for this experiment. E3 measures how wrong.
- Tier 2's champions were trained on different code under different rules; their results are a curiosity about old
  policies in the new game, not a comparison with tier 1.
- The hours rest on a 10-games-a-second midpoint nobody has measured for a cross-tournament; the one measurement
  that exists is a lower bound of 3.8 to 4.8 games a second from the 6A and 6B tournaments (section 7), the band is
  wide, and rule A exists because of it. Tier 1 fits the cap at any rate from 3.8 a second up; tier 2 is unlikely.
- The archetype anchor has one seed per archetype champion and cannot change F-064's grade.
- All of RQ-066 waits.

## 13. Open items for the reviewer and the owner

1. Whether the hash deduplication and the per-champion `sha256` manifest field are accepted as additions to P3's
   schema (both are small; both are provenance), together with the other keys section 10 step 2 lists (`tier`,
   `group`, `flag`, a per-structure `field`, `conditional`), or whether the four-manifest fallback of that step is
   used instead.
2. Whether the copies tables are published (gzipped) or kept under `results/` with their hashes published.
3. Whether tier 2 is wanted at all; it costs nothing until rule A admits it, and can be struck from the manifest.
4. Whether C1 should be dropped as underpowered or kept with its stated power; this design keeps it.
5. The second-pass bank question of section 8, which needs a decision before the second-pass design is written.

## Appendix A. The confirmatory groups, by run folder and variant

Frozen from `champions_clustered.csv`, column `kmeans_one` (RETRO_BEHAVIOUR.md question 1). The run-folder stamps are
in section 2.1's glob; the manifest carries full paths and hashes.

**L1, the 64-game kind (6):** `batch64_s16/ppo`, `batch64_s19/ppo`, `batch64_s21/ppo`,
`batch_e64/ppo_episodes_per_epoch_64`, `baseline_s16/reinforce_warm`, `frontier_decay2_kill2_g0.995_s20/ppo_warm`.

**L0, the frontier kind (34), all K6:** `archetype_coward/ppo`; `bar_beat1_0.55/ppo`, `bar_beat1_0.60/ppo`,
`bar_beat1_0.67/ppo` (the 0.73 and 0.80 files are byte-identical to 0.67 and are attributed to it); `baseline_s16/ppo_cold`,
`baseline_s16/ppo_warm`; `batch64_s20/ppo`; `frontier_decay2_kill2_g0.995_s16/ppo_cold`,
`frontier_decay2_kill2_g0.995_s16/ppo_warm`, `frontier_decay2_kill2_g0.995_s19/ppo_cold`,
`frontier_decay2_kill2_g0.995_s19/ppo_warm`, `frontier_decay2_kill2_g0.995_s20/ppo_cold`,
`frontier_decay2_kill2_g0.995_s21/ppo_cold`, `frontier_decay2_kill2_g0.995_s21/ppo_warm`; `frontier_kill_k2_s21/ppo_cold`,
`frontier_kill_k2_s21/ppo_warm`; `frontier_no_damage_s19/ppo_cold`, `frontier_no_damage_s19/ppo_warm`,
`frontier_no_damage_s22/ppo_warm`; `frontier_no_placement_s20/ppo_cold`, `frontier_no_placement_s20/ppo_warm`,
`frontier_no_placement_s22/ppo_cold`, `frontier_no_placement_s22/ppo_warm`; `frontier_potential_s16/ppo_warm`;
`legal_off/ppo`, `legal_off_s16/ppo`, `legal_off_s19/ppo`, `legal_off_s20/ppo`, `legal_off_s21/ppo`; `legal_on/ppo`,
`legal_on_s16/ppo`, `legal_on_s19/ppo`, `legal_on_s20/ppo`, `legal_on_s21/ppo`.

**Sensitivity subset for 5.5 (one champion per setting and seed):** L0 drops the `ppo_warm` member wherever a
`ppo_cold` of the same cell is present (eight cells: baseline_s16, g0.995 at seeds 16, 19 and 21, kill_k2_s21,
no_damage_s19, no_placement_s20 and no_placement_s22), leaving 26; L1 is unchanged (no two members share a cell).

**Not in C1 or C2:** L2 (`archetype_brawler/ppo`, `baseline_s16/reinforce_cold`, `frontier_no_damage_s22/ppo_cold`,
`frontier_potential_s16/ppo_cold`, `rewards2_shaped/ppo_warm`, `rewards2_shaped/reinforce_cold`); L3 (the five
imitation controls and `rewards2_shaped/reinforce_warm`); L4 (`batch_e64/reinforce_episodes_per_epoch_64`,
`rewards2_shaped/ppo_cold`); every tier-1 champion without a legacy behaviour vector (the frontier cells the page
authors did not sample, the 6A and 6B cells, batch_e4 to batch_e32, rewards2_farsighted). All of them are in C3 and
in E1 to E5.

## Review

**Independent design and statistics review, 2026-12-11**, against main at 8cf2fbc, the `dev-0.13.0` worktree at
2dc1df2 and the `lane-p3` worktree's untracked `experiments/cross_tournament.py`. Read-only under `results/`; no
game played, nothing trained. Severity: high = a wrong number or an invalid method; medium = overstated certainty
or a missing caveat; low = clarity.

**Verdict: approve for freeze after the fixes below, which are applied in the text.** The inventory, the
compute arithmetic, the C3 thresholds and the decision categories check out; the C2 power statement was wrong and
is corrected; the manifest the freeze procedure describes cannot be loaded by P3 as built today, and the design now
says what P3 must accept or how the first pass is split so the current schema loads it.

### What was verified, with the evidence

1. **Inventory (2.1).** Recounted by glob and SHA-256: 550 files; 12 excluded (`smoke_grow`, `smoke_neat`, five
   `superseded*`); 538 published, 400 distinct. Regimes read from each experiment folder's `config.json`
   `code.describe` (the run-level `config.json` has no `code` key): 0.10.3 `exp5-honest-bars*` 165 files, 122
   distinct, 56 folders; 0.11.1 `v0.11.1` 23 files, 20 distinct, 19 folders; 0.12.x 17 files, 17 distinct; tier 1
   **205 files, 159 distinct**, of which 49 imitation files are 5 distinct controls (seeds 16, 19, 20, 21, 22); the
   only non-imitation duplicates are the three bar cells (0.67, 0.73, 0.80). Pre-0.10: 333 files, 241 distinct. No
   hash spans two regimes. `find` gives 1,021 `champion*.json`, 467 of them under `runs_first_budget/`. The
   projection of 219 files and 173 distinct at the freeze holds: 6B has cosine s19 running and s20 to s22 pending
   (`results/exp6b_lr_schedule.status.md`), 6C has decay_fast and decay_slow at five seeds. Fixes applied (high,
   wrong numbers): "about 128" distinct on 0.10.3 is 122 (the column must sum to 159); 0.11.1 has 19 folders, not
   17; 467, not 463, first-budget files.
2. **Compute (7).** Every product and quotient in the table reproduces (25,950; 3,300; 55,200 = 1.533 h; 36,150;
   91,350 = 2.54 h; 69,000 without deduplication; the 3.8-games-a-second stop threshold = 55,200 / 14,400). The
   anchor block is costed. The 10-games-a-second basis is **not** a tournament measurement: COMPUTE_BUDGET.md line
   19's 14.5 to 15.5 is the training loop at 64 games a batch, and EXP7_DESIGN.md 554 "taken as 10" is a planning
   midpoint. The 17 completed 6A and 6B cells bound the tournament rate from below at 3.8 to 4.8 games a second
   (150 games plus the report in 31 to 39 s between the run folder's stamp and the ledger's `end`). Fix applied
   (medium): the measurement is recorded, the planning rate is the band's low end until the gate-3 replay measures
   it, rule A's break-even rate (7.3 a second for both tiers) is stated, and tier 2 is called unlikely.
3. **Claims C1 to C3 (5).** Unit: one distinct policy per row; L0 = 34 and L1 = 6 confirmed from
   `champions_clustered.csv` `kmeans_one` (L2 6, L3 6, L4 2; 54 in all); L0 is K6 less batch64_s16, and the bar
   duplicates are already one row in L0, so no duplicate enters C1 or C2. Legacy figures reproduce exactly (L0 solo
   0.073 sd 0.046, team 0.115 sd 0.056; L1 0.109 sd 0.047, 0.200 sd 0.067; Mann-Whitney p 0.11 and 0.009; Welch p
   0.13 and 0.025). Margins: 0.067 is EXP6_DESIGN.md 1.6's five of 75; 0.05 is EXP7 3.1's team-rate sizing target.
   The Holm pair and the five categories match EXP6D_STATS_REVIEW.md section 7 rule for rule. **C1's power
   statement is right** (SE 0.018, df 7, half-width 0.042, detectable 0.057 at 0.80; power 0.42 at the legacy
   0.036). **C2's was wrong (high)**: with L1's sd 0.059 over six members the Welch SE is 0.026, not 0.023, the
   half-width 0.061, the detectable difference 0.084 (0.098 at the Holm first step), and the power at the legacy
   0.085 is 0.81 at 0.05 and 0.67 at 0.025 (noncentral t; 40,000 simulated Welch tests give 0.80 and 0.66). The
   0.92 holds only if L1's sd were 0.050. Fixed in 5.3, rule B, 12 and 0; the reachability lists in 5.3 are
   recomputed (C1 can also land in 3, 4c and 5; C2 in 4c). **C3's thresholds reproduce exactly**: Holm's first step
   at 0.05 / 346 gives 18 of 150 solo (power 0.54 at 0.12, 0.93 at 0.16) and 59 of 150 team (0.002 at 0.28, 0.10
   at 0.34, 0.40 at 0.38); at 100 games and 400 tests, 14 and 43 with solo power 0.75; the "observed above" null
   rates are 0.49 and 0.435. The one-sided exact binomial per champion against a fixed line is the right null for
   that champion and Holm needs no independence across the family. Medium fix applied to 5.5: the sensitivity rule
   now says the cross-regime legal pairs at seed 16 are separate runs, and that the L1 group, not the L0 count, sets
   the standard error.
4. **Seed bank (4).** `confirmatory_T2_60000` is a `contiguous(...)` record in `hunger_games/research/seeds.py` on
   `dev-0.13.0` (2dc1df2): category `confirmatory_test`, seeds 60000 to 60149, version 1 (the default), status
   `fresh`, no `used_by`; it is not a file under `experiments/seed_banks/` because only drawn banks are saved there
   (`robustness_T3_v1.json` is). The design nowhere plays the 50000 bank, and `cross_tournament.py` refuses a
   `screening_selection` bank without `--legacy` (its lines 393 to 402). The section 8 warning is right: EXP7 3.4
   (line 472) chooses the pairwise subset as "the 30 members nearest the top of the solo benchmark", which would make
   T2 a selection bank for them. Fixes applied (low): where T2 lives; `criterion_confirmation_900000` added to the
   leakage check.
5. **Exploratory analyses (6)** are labelled, carry no grade, and are separated from C1 to C3. One wrong number
   fixed (high): E1's "188 tier-1 champion rows" is F-063's experiments 5 and 5b count; every tier-1 file has both
   legacy rates (205 today, 159 distinct), and E1 now runs over distinct champions so eleven copies of one imitation
   control are not eleven points.
6. **Data products, freeze and stop (9 to 11) against P2_P8_P3_SPEC.md 3.2 to 3.3 and the P3 lane's script.** The
   outputs match the spec's list, and the script writes `games_per_second` per structure, `--resume` by whole
   structure, the manifest's hash and every file's. **High**: the script refuses unknown keys, so `sha256`, `tier`,
   `group`, `flag`, `conditional` and a per-structure `field` are all refused today, one manifest plays one field
   (the anchor block needs two), and there is no hash deduplication, lock check, disk check or wall-clock stop in
   the script. Step 10.2 now lists the additions in full and gives a four-manifest fallback with a hashed sidecar
   and a launch script carrying section 11's checks. Open item 1 is widened accordingly.
7. **Terminology** follows FINDINGS.md: the two rule regimes, "observed above / statistically above / aggregate",
   chance lines 1/24 solo and 6/24 team per the erratum, "team capture rate" for the K = 6 outcome. No change.

### Declined or left to the owner

- Dropping C1 (open item 4). Not applied: the confirmatory set is the owner's call. The recommendation is below.
- Re-labelling the kinds or the groups. The frozen `kmeans_one` labels are what make C1 and C2 confirmatory; E3
  measures their replication.
- The 10-games-a-second midpoint itself. Left in the text with the measurement beside it, because the spec and
  EXP7 use it and the gate-3 replay will replace it with a number.

### Recommendations on the open items

1. **Hash deduplication and the `sha256` field**: accept them, and the other keys with them, as one schema change
   to P3 (`schema_version` 2) before P3's own review closes; the deduplication saves 13,800 games (46 duplicate
   files x 300), which at the measured bound is 0.8 to 1.0 h, a quarter of the authorisation. If P3 is reviewed
   first, use the four-manifest fallback and do not reopen P3.
2. **Copies tables**: keep under `results/` with hashes in the published `provenance.json`; 32 MB of CSV is not
   for a teaching repository, and the games tables carry every per-champion figure the page uses.
3. **Tier 2**: keep it in the manifest as conditional. It costs nothing unless rule A admits it, and rule A will
   almost certainly not at the measured rate; if the owner prefers a clean first pass, strike it and give the
   pre-0.10 champions a later authorisation of their own.
4. **C1**: the honest choice is to make C2 the single confirmatory test of H-071's ranking half and move C1 to a
   pre-registered secondary with its interval reported and no verdict, which restores C2's power at the legacy
   difference from about 0.67 to about 0.81. If the owner keeps C1 confirmatory, the design as fixed states the
   cost. Either way C1 should not be sold as a test of the solo rank order; it is a reading of it.
5. **The second-pass bank**: choose the pairwise subset by a rule on legacy-bank data (the retrospective's eight
   candidates plus the legacy top 30 by solo wins of 75, fixed before 7D's results are read) and play the pairwise
   structure on T2, which keeps T2 an evaluation bank; only if the owner wants the subset chosen on 7D's fresh
   ranking should P8 draw a separate pairwise bank, and then 7D's T2 rows become screening data for those members
   and the page must say so.
