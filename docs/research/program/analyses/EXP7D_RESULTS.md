# Experiment 7D results, first pass, tier 1 and the anchor block

Status: **draft for independent review**. Written 2026-12-12 at about 21:10, while tier 2 was still running on the
machine. Section 1 is the single pre-registered confirmatory test (C2). Section 3 is the pre-registered per-champion
family (C3). Section 2 (C1) is a pre-registered secondary reported with its interval and no verdict. Sections 4 and
the sensitivity analyses of section 1 are **exploratory** or **sensitivity** and are labelled so; none of them changes
a verdict or raises a grade. Section 6 proposes registry text and changes nothing by itself.

Authority and plan: the frozen design [../designs/EXP7D_DESIGN.md](../designs/EXP7D_DESIGN.md) (sha256 69eb4cd6...,
sections 5 and 6), the owner's decisions of 2026-12-11 evening (C2 the single confirmatory test, C1 a secondary with
interval and no verdict, C3 the per-champion family), and the pre-run check
[../designs/EXP7D_PRERUN_CHECK.md](../designs/EXP7D_PRERUN_CHECK.md) (sha256 b1183525..., the counts, the dependence
structure, and the sensitivity analyses S1, S2, S3a and S3b, which never decide the verdict).

Inputs, read only: `results/exp7d_20261212_185235/` (tier 1) and `results/exp7d_20261212_185235_anchor/` (the
archetype-field anchor block). Tier 2 (`results/exp7d_20261212_185235_tier2/`) was not complete when sections 0 to 7
were written and is excluded from them; it is reported, exploratory, in the appendix at the end.
Scripts, pandas, numpy, scipy, scikit-learn and matplotlib only, in the session scratchpad
`exp7d_analysis/`: `common.py` (loaders, Welch, the decision categories, Holm), `provenance_check.py` (section 0),
`confirmatory.py` (C2, S1 to S3b, C1, C3), `exploratory.py` (E1 to E6), `figures.py`. The legacy rates and lineage
labels come from the pre-run check's own tables (`exp7d_check/lineage_rates.csv`, `groups.csv`). Nothing was trained,
benchmarked or tested, nothing was written under `results/`, and git state was not touched.

Terms. The **solo rate** is the share of 150 games won by one copy of a champion among 23 default voting brains;
its chance line is 1/24 = 0.0417. The **team capture rate** is the share of 150 games won by any of six copies among
18 voters in the 24-tribute field; its chance line is 6/24 = 0.25 (erratum, `docs/results/ERRATUM_2026-12.md`). A
**distinct member** is one file by SHA-256; byte-identical files were played once and their rows attributed. **L0**
(the frontier kind, 34 distinct members) and **L1** (the 64-game kind, 6) are the frozen `kmeans_one` labels of
RETRO_BEHAVIOUR.md question 1, listed in the design's Appendix A. **Observed above** a line means the rate is above
it; **statistically above** means the Holm-adjusted p is under 0.05; the **aggregate** is the pooled or mean figure
over a set of champions. The three are kept apart throughout.

## 0. Provenance check

| Item | Tier 1 | Anchor block |
| --- | --- | --- |
| `complete.json` present | yes, 13 files listed, every sha256 recomputed and matching | yes, 11 files, every sha256 matching |
| Manifest sha256 in `provenance.json` | `850b93ca7b9ad960d488bab43f42aa47ed20a9a1bca5cde775002885bcc4e7ae`, equal to the frozen value in RESEARCH_DECISIONS.md 2026-12-12 | `a3b710007017d89b69fafa0ad4e182a1174350ff88e2c0eddb04d491300cb68c`, equal to the frozen value |
| Frozen members table | `exp7d_members.csv` on the 0.13.0 checkout hashes to `56b2473c160b...`, the frozen value; all 219 tier-1 champion hashes in the run's `members.csv` and in `provenance.json` agree with it (0 mismatches); `sha256_verified` true for every row | 11 of 11 verified |
| Seed bank | `confirmatory_T2_60000@1`, category `confirmatory_test`, seeds 60000 to 60149 (150 distinct seeds in every games table); `legacy` false | the same bank |
| Code | commit 557eae6 (`v0.12.1-10-g557eae6`, the 0.13.0 branch), six workers, 67.9 GB free at start | the same commit |
| Played against attributed | solo: 173 distinct files played, 25,950 games; 46 member ids attributed the rows of a byte-identical file; 32,850 rows (219 x 150). Team: the same, 25,950 games played, 32,850 rows. 51,900 games played in all | 11 files, 2 fields x 1,650 games = 3,300 games, no attribution |
| Wall clock | 19:48:16 to 20:39:20, 3,064 s (0.85 h); solo 1,150 s at 22.6 games a second, team 1,387 s at 18.7; 16.9 games a second over the whole tier | 20:39:21 to 21:00:20, 1,259 s (0.35 h); 2.6 to 2.7 games a second (the block-program fields are about seven times slower than the voting field) |
| Resumed | no | no |

The run is the one the frozen manifests describe, on the declared bank, with no file altered after `complete.json`
was written. Two small record defects, neither affecting a number: the anchor folder's `README.md` names
`voters_default` as the field in its header line while its structure lines and `provenance.json` correctly name
`block_coward` and `block_brawler`; and the seed bank record inside `provenance.json` still reads `status: fresh`,
because the status change to `used` (design section 4) is to be made in the results commit, not by the runner.

## 1. C2, the confirmatory test: the 64-game kind's team capture rate against the frontier kind's

Pre-registered (design 5.3, the owner's decision of 2026-12-11 evening): on T2, the mean team capture rate at K = 6
of the six L1 champions exceeds that of the 34 L0 champions; Welch over champions, two-sided, alpha 0.05 (single
confirmatory test, so p_H = p), margin M_team = 0.05, decided by the five categories of EXP6D_STATS_REVIEW.md
section 7.

| Group | Champions | Mean team capture rate | sd over champions |
| --- | --- | --- | --- |
| L1, the 64-game kind | 6 | 0.198 (29.7 of 150) | 0.096 |
| L0, the frontier kind | 34 | 0.126 (18.9 of 150) | 0.047 |

The L1 members' team wins of 150: `batch64_s21/ppo` 49, `batch64_s16/ppo` 39, `batch64_s19/ppo` 38,
`batch_e64/ppo_episodes_per_epoch_64` 23, `baseline_s16/reinforce_warm` 17, `frontier_decay2_kill2_g0.995_s20/ppo_warm` 12.

| Statistic | Value |
| --- | --- |
| Difference L1 minus L0 | **+0.072** (10.8 captures of 150) |
| Welch 95 percent interval | **-0.029 to +0.173** (SE 0.040, df 5.4) |
| Welch p, two-sided | **0.13** |
| Mann-Whitney (beside) | U 146, p 0.099 |
| By-seed bootstrap (control, does not decide; 2,000 draws, seed 20261211) | 0.042 to 0.101 |
| TOST against plus or minus 0.05 (reported) | p 0.70; 90 percent interval -0.008 to +0.152 |

**Verdict: category 4a, inconclusive.** The interval contains zero (L = -0.029 <= 0) and reaches past the margin
(U = 0.173 >= 0.05). The fresh difference points the way the legacy data predicted (legacy +0.085; fresh +0.072), but
the registered test cannot distinguish it from zero. This is not evidence that the two kinds' teams capture alike:
the interval also admits a difference of more than three times the margin.

**False-positive note, stated beside the verdict as the pre-run check requires.** If the 40 champions were fully
independent, the registered Welch test at 6 against 34 rejects a true null about 0.059 of the time rather than 0.05
(simulation in the pre-run check, 6,000 draws a cell); under the lineage sharing the legacy data suggest it is 0.044
to 0.048. The verdict here is a non-rejection, so the excess does not bear on it.

**Why the test was weaker than planned.** The design planned an L1 sd of 0.059 at 150 games and a half-width of 0.061
(power about 0.80 at the legacy difference). The fresh L1 sd is 0.096, so the half-width is 0.101. The spread inside L1
is wide: three batch64 teams at or above 38 of 150 and two warm-started members and `batch_e64` between 12 and 23.
The by-seed bootstrap interval excludes zero because it resamples only the 150 seeds, holding the 40 champions fixed;
it measures game-to-game noise and not the between-champion variation the registered test is about, which is why the
design made it a control and not the decision.

**Dependence statement.** Welch treats the 40 champions as independent. They are not (pre-run check section 2): two
L1 members share a run folder with three L0 members, eight L0 run folders hold a cold and a warm PPO, every L1 seed
(16, 19, 20, 21) also appears in L0, and `batch64_s16/ppo` and `batch_e64/ppo_episodes_per_epoch_64` share seed 16 and
the cold initial weights inside L1. The shared parts that span both groups cancel in the difference; the within-L1
lineage is the one dependence that would make Welch anticonservative, and S2 addresses it.

**Sensitivity analyses, pre-specified in the pre-run check section 3. They do not decide the verdict.**

| Label | Units | Difference | 95 percent interval | p |
| --- | --- | --- | --- | --- |
| P, registered | 6 L1 against 34 L0 champions, Welch | +0.072 | -0.029 to +0.173 | 0.13 |
| S1, one champion per run folder | 6 against 26 (the eight `ppo_warm` members with a `ppo_cold` in the same run folder dropped), Welch | +0.070 | -0.031 to +0.171 | 0.14 |
| S2, one unit per initial-weight lineage | 5 L1 against 10 L0 (training seed x start), Welch | +0.076 | -0.049 to +0.200 | 0.17 |
| S3a, seed-paired | 4 seeds (16, 19, 20, 21): L1 minus L0 +0.047, +0.120, -0.068, +0.223; one-sample t, df 3 | +0.081 | -0.114 to +0.276 | 0.28 |
| S3b, seed means | 4 L1 seed means against 5 L0 seed means, Welch | +0.086 | -0.080 to +0.252 | 0.20 |

All four agree with the registered test: a positive point estimate between +0.070 and +0.086 and an interval that
contains zero. None of them would have produced a different reading. S3a shows the difference changing sign by seed
(seed 20: L1 below L0, from the warm `g0.995_s20/ppo_warm` member at 12 of 150).

![C2 and C1 by kind](figures/exp7d_c1_c2_kinds.png)

*Figure 1. Each dot is one distinct champion's rate over 150 games on T2; the bar is the group mean. Left: team
capture rate (C2, confirmatory), dashed line 6/24. Right: solo rate (C1, secondary), dashed line 1/24.*

## 2. C1, the secondary: the solo difference (interval, no verdict)

Pre-registered secondary (the owner's decision of 2026-12-11 evening): the solo rate of L1 against L0, Welch over
champions, reported with its interval and no verdict.

| Statistic | Value |
| --- | --- |
| L1 mean solo rate (6) | 0.101 (15.2 of 150), sd 0.041 |
| L0 mean solo rate (34) | 0.072 (10.8 of 150), sd 0.038 |
| Difference | +0.029 (4.4 wins of 150) |
| Welch 95 percent interval | -0.014 to +0.072 (SE 0.018, df 6.6), p 0.15 |
| Mann-Whitney | U 144, p 0.11 |
| By-seed bootstrap (control) | 0.013 to 0.047 |

The legacy difference was +0.036; the fresh one is +0.029, with an interval that runs from a small reversal to about
the solo margin of 0.067. As the design said in advance, C1 was powered only for a difference larger than the legacy
one. The solo versions of S1 to S3b are in `confirmatory.json` as a display; S3a and S3b (four and five seed units)
give +0.024 (0.006 to 0.043) and +0.029 (0.004 to 0.055). Both of those intervals exclude zero while the registered
C1 interval does not; they average away the between-champion spread within a seed, rest on four and five seed units,
and are labelled sensitivity displays of a secondary that carry no verdict.

## 3. C3: which champions are statistically above their chance line

Pre-registered (design 5.4): every distinct tier-1 member (173) against 1/24 solo and 6/24 team, the exact one-sided
binomial tail over 150 games, Holm over the 346 tests. The first Holm step needs 18 of 150 solo and 59 of 150 team,
the frozen thresholds, recomputed here and unchanged. Each test is game-level: it is evidence about that one policy
against that one field, not about its setting or training method. Holm controls the familywise error under any
dependence among the tests.

| | Solo, line 1/24 | Team, line 6/24 |
| --- | --- | --- |
| Members tested | 173 | 173 |
| **Observed above** the line (rate above it) | 115 | 20 |
| Expected observed above if every champion sat exactly on the line | 75.2 (probability 0.435 each) | 85.4 (probability 0.494 each) |
| **Statistically above** (Holm p < 0.05) | **35**, in 35 run folders | **1**, in 1 run folder |
| **Aggregate**, pooled over all 173 | 1,931 of 25,950 = 0.074 | 3,441 of 25,950 = 0.133 |
| Highest | 38 of 150 (`cosine_s19/ppo`) | 63 of 150 (`decay_slow_s22/ppo`) |
| Below the line at an uncorrected one-sided 0.05 (display) | 32 | 134 |

**The team result.** One team is statistically above 6/24: `decay_slow_s22/ppo` (experiment 6C, decay 0.001, seed
22), 63 of 150 = 0.420, 95 percent interval 0.340 to 0.503, one-sided p 3.9e-6, Holm p 0.0013. The design expected no
team to clear the line unless its true rate was about 0.39; this one cleared it. What Holm confirms is that this
team's rate is above 0.25; the 0.420 itself is the largest of 173 observed rates, so as an estimate of the team's
true rate it is likely to be too high, and its interval is not adjusted for that selection. Its legacy team rate on the 50000 bank was 20 of 75
(0.267), so the fresh figure is well above its own earlier measurement, and it is the only one of 173 teams over the
59-of-150 threshold; the next is `decay_slow_s21/ppo` at 50 of 150 (Holm p 1.0). It is one policy from one training
run, and the reading should stay that narrow. Of the 20 teams observed above the line, 19 are 0.11.1 and 0.12.x
64-game cold PPO champions (batch64 seeds 16, 19, 21 and 16 of the 31 experiment-6 champions) and one is a 0.10.3 warm
PPO (`frontier_no_damage_s16/ppo_warm`, 48 of 150).

**The solo results, grouped by run folder and lineage** so that linked champions are not read as separate findings.
Every one of the 35 sits in its own run folder (35 folders), but they share training seeds (16: 10 members; 19: 7;
20: 7; 21: 6; 22: 5) and most share a recipe.

| Family (experiment, rule regime) | Statistically above / tested | Members (wins of 150) |
| --- | --- | --- |
| 6B learning-rate schedules, 0.12.x | 10 / 10 | cosine s16 34, s19 38, s20 31, s21 30, s22 31; linear s16 30, s19 31, s20 27, s21 23, s22 31 |
| 6C lesson-reset schedules, 0.12.x | 10 / 10 | decay_fast s16 25, s19 25, s20 25, s21 30, s22 26; decay_slow s16 31, s19 24, s20 19, s21 30, s22 27 |
| 6A target-KL, 0.12.x | 3 / 10 (control_s22 0 / 1) | k_mild s19 35, s20 26; k_strong s22 18 |
| 5b batch64, 0.11.1 | 2 / 4 | batch64_s16 24, batch64_s20 18 |
| 5b legal_on, 0.11.1 | 1 / 4 | legal_on_s16 24 |
| 5 batch-size cells, 0.10.3 | 2 / 14 | batch_e32 PPO 20, batch_e64 PPO 18 |
| 5 frontier, 0.10.3 | 6 / 91 distinct | g0.995 s19 ppo_cold 23, s21 ppo_cold 18; decay1_kill2 s19 ppo_warm 18, s20 ppo_warm 20; no_damage s21 ppo_cold 18; no_placement s16 ppo_warm 18 |
| 5 archetype, 0.10.3 | 1 / 2 | archetype_coward 20 |

Twenty-three of the 35 are 0.12.x 64-game cold PPO champions trained at seeds 16 to 22 in experiments 6A to 6C. Under
the grading rules (rule 8) configurations sharing a training seed count as one replication, so these 23 policies are
replications over five training seeds, not 23 independent ones. Thirty-two of the 35 are cold-started and three warm.
No imitation control is statistically above either line (solo 3, 8, 3, 9, 3 of 150; team 24 to 31 of 150).

![Solo against team, C3](figures/exp7d_solo_team_c3.png)

*Figure 2. Each dot is one of the 173 distinct champions. Dashed lines: the chance lines; dotted lines: the first Holm
step (18 of 150 solo, 59 of 150 team). Orange: statistically above at least one line.*

## 4. Exploratory analyses (labelled; they raise no grade)

**E1, the bank check (exploratory).** Fresh T2 rates against the legacy 75-game rates on bank 50000, one row per
distinct champion (173). Spearman solo 0.81 (bootstrap over champions 0.74 to 0.86), team 0.85 (0.79 to 0.89). The
mean fresh minus legacy difference is **positive**, not the fall toward the mean a selection bank would produce:
solo +0.013 (0.007 to 0.018), team +0.013 (0.006 to 0.020), n 173. By experiment, solo: 5 +0.008 (n 122), 5b 0.000
(20), 6A +0.014 (11), 6B +0.071 (10), 6C +0.035 (10); team: +0.010, +0.011, +0.022, +0.013, +0.041. The legacy top
decile shows no fall either (solo 25 champions: legacy 0.155, fresh 0.159; team 19: 0.273, 0.264). The four batch64
teams: 39, 38, 36, 49 of 150 (legacy 0.28, 0.20, 0.24, 0.28); as a group against 0.25, run-level one-sample t on four
champions +0.020 (-0.042 to +0.082), p 0.38, 3 df; pooled 162 of 600 = 0.270, game-level two-sided p 0.26. F-063's
reading "at the line, neither above nor below" holds on fresh seeds. Why the 6B arms in particular gained about 10 solo
wins of 150 over their legacy figure is not known; the legacy figures were each run's own 75-game tournament at the
end of training.

![Bank check](figures/exp7d_bank_check.png)

*Figure 3. Legacy rate (bank 50000, 75 games) against fresh rate (T2, 150 games), 173 distinct champions; solid line
equality, dashed lines the chance lines.*

**E2, solo against team, and H-086 (exploratory).** Spearman between the fresh solo and team rates over 173 distinct
champions 0.80 (0.72 to 0.86). (The runner's `solo_vs_population.json` gives 0.61 over all 219 member ids, which
counts the eleven-fold imitation copies many times; the distinct figure is the one to use.) Largest disagreements:
team well above solo for the imitation controls (`frontier_decay1_kill2_s20/imitation` solo 3, team 31;
`frontier_no_damage_s22/imitation` 3 and 26), `rewards2_farsighted/reinforce_warm` (7 and 29) and
`frontier_no_damage_s16/ppo_warm` (12 and 48); solo well above team for `frontier_decay2_kill2_g0.995_s21/ppo_cold`
(18 and 12), `..._g0.9975_s20/ppo_warm` (17 and 14) and `..._g0.995_s19/ppo_cold` (23 and 16). Against the legacy
behaviour vectors (54 champions, 30 six-copy replays on seeds 50000 to 50029), the two descriptors H-086 names: the
attack-or-flee-when-hurt share correlates with the fresh solo rate (Spearman 0.42, p 0.0015) and not with the team
rate (0.14, p 0.31); healthy combat decisions a game correlate with the team rate (0.51, p 0.0001) more than with the
solo rate (0.32, p 0.017). That is the pattern H-086 states. No correction over 18 descriptors by two targets; the
p-values are descriptive.

**E3, the kind clustering replicated on fresh games (exploratory).** Twelve per-champion descriptors were built from
P2's games and copies tables on T2 (kills per copy, survival, placement, attack and flee shares, attack-versus-flee
when hurt and when healthy, hurt and healthy combat decisions a copy a game on a log scale, proximity at most alive and
in the final few, entropy), standardised, and k-means at k = 5 fitted on the 173 distinct champions (50 starts, seed
20261211). The adjusted Rand index against the frozen `kmeans_one` labels over the 54 champions with both: team
structure 0.55, solo structure 0.67; under 2,000 label permutations the 95th percentile is about 0.10 and no
permutation reached the observed value. In the team fit, one fresh cluster holds 25 L0 members and no member of
another labelled group (it also holds 46 unassigned champions), and all six L3 members (the five imitation controls
and `rewards2_shaped/reinforce_warm`) share one cluster, with two L1 members and six unassigned; L1 splits across
three clusters (2, 2, 2). In the solo fit, 28 L0 members form one cluster with no other labelled member (and 50
unassigned), the six L3 members another with nothing else, and four of the six L1 members share a cluster with two
L0 members (and 29 unassigned). On fresh games the L1 members still flee more when hurt (team attack share when hurt 0.36
against L0's 0.87; solo 0.46 against 0.89) and make more healthy combat decisions (team 2.22 against 0.80 on the log
scale). The descriptor set is a subset of the retrospective's and the transforms differ, so this is a replication of
the grouping in direction, not of the exact clusters. It is the "distinct kind" half of H-071, exploratory.

**E4, kills, survival and wins (exploratory).** Over 173 distinct champions, kills per copy correlate with the win rate
(solo Spearman 0.54, 0.41 to 0.67; team 0.47, 0.32 to 0.60) and, in the solo structure, with survival (0.50) but not in
the team structure (-0.04). With the near-never-fighting champions removed (kills per copy at or below 0.1), solo 0.23
(n 136, p 0.006), team 0.19 (n 140, p 0.03). Per game, for the first time: in the solo structure the learner won 1,501
of 4,797 games in which it killed at least once (0.313) and 430 of 21,153 in which it did not (0.020); the
Mantel-Haenszel odds ratio within champions is 24. In the team structure (any copy killing) 3,074 of 18,078 against 367
of 7,872 (0.170 against 0.047), odds ratio 3.8. A winner has usually fought by the end, so this association is partly
built in: it does not say that killing causes winning.

**E5, champions against the imitation reference (exploratory, game-level).** The five imitation controls won 26 of 750
solo games (0.035; against 1/24 two-sided p 0.41) and 134 of 750 team games (0.179; against 0.25 two-sided p 3e-6),
beside F-063's 0.18 on the legacy bank. Each of the 168 evaluated champions' 150 solo games against the controls' 750
pooled, Fisher's exact test, Holm over 168: **38 above the reference, 0 below**, in 38 run folders. The 38 are the 35 of
C3 plus `frontier_no_placement_s21/ppo_cold`, `frontier_decay2_kill2_g0.9975_s20/ppo_warm` and `control_s22/ppo`
(17 wins each). As the design warns, five controls at chance are a weak reference (RQ-058); this does not answer
RQ-013's second clause at run level.

**E6, the archetype-field anchor (exploratory, descriptive; one training seed per archetype champion).** Solo rates
over 150 games in fields of 23 block-program tributes:

| Member | Coward field | Brawler field |
| --- | --- | --- |
| Imitation controls, five pooled (reference) | 55 of 750 = 0.073 (each 8 to 17 of 150) | 53 of 750 = 0.071 (each 6 to 14) |
| `archetype_coward/ppo` | 24 (0.160), in its training field | 25 (0.167) |
| `archetype_brawler/ppo` | 5 (0.033) | 1 (0.007), in its training field |
| `batch64_s16/ppo` (L1) | 26 (0.173) | 22 (0.147) |
| `batch64_s19/ppo` (L1) | 19 (0.127) | 16 (0.107) |
| `batch64_s20/ppo` (L0) | 30 (0.200) | 28 (0.187) |
| `batch64_s21/ppo` (L1) | 24 (0.160) | 24 (0.160) |

This is the anchor F-064 was missing. A non-learning tribute (the imitation controls) wins about 0.07 in either block
field, above 1/24 (pooled two-sided p 7e-5 coward, 2e-4 brawler): neither block field is exchangeable with a neural
tribute, as the design said. Against that anchor the coward champion's 24 of 150 in its own field is about twice the
reference, and the brawler champion's 1 of 150 in its own field is far below it. The coward champion does as well
among brawlers as among cowards. The four batch64 champions, never trained against a block field, all win more than
the brawler champion in both fields; against the coward champion only `batch64_s20/ppo` is above it in both fields
(30 and 28 against 24 and 25), and the other three are within a few wins of it (19 to 26 against 24 among cowards,
16 to 24 against 25 among brawlers). No between-field or between-run test is made.

![Anchor fields](figures/exp7d_anchor_fields.png)

*Figure 4. Solo rate and 95 percent Clopper-Pearson interval of the eleven anchor members in each block field, 150
games each; orange the imitation controls, dashed line 1/24.*

**E7, tier 2 (complete; reported in the appendix).** Tier 2 (333 pre-0.10 champions, 241 distinct, 75 solo and 75
team games each, admitted by rule A) ran 21:00:45 to 21:49:41 and wrote its `complete.json`. It is exploratory, is
never pooled with tier 1, and is reported in the appendix "Tier 2 (exploratory, conditional by rule A)" at the end of
this page. It changes no verdict above.

## 5. What 7D's first pass cannot answer

- **Head-to-head strength.** Every game here is one champion's copies against a field of identical default voters
  (or identical block programs). `pairwise.csv` compares champions paired by seed on those separate games; it is not a
  game between them. Whether champion A beats champion B needs two policies in one game, P1's heterogeneous-slots
  slice.
- **Non-transitivity and the empirical game (RQ-066, H-098).** Cycles, alpha-rank and the cyclic-triple count are
  properties of a pairwise matrix that does not exist yet. A solo ranking against one field is one column of that
  game, and a transitive-looking order within it says nothing about cycles.
- **Exploitability.** How much a best response could gain against any champion needs trained responders (7F), not
  fixed opponents.
- **Causation by batch size or recipe.** L1 is defined by behaviour, not by treatment; it holds four 64-game champions
  and two 16-game warm-started ones. C3's grouping by family is descriptive.
- **Settings.** Every rate is one trained policy's. Claims about a setting or method belong to the run-level
  experiments (6, 7A to 7C).

## 6. Proposed registry changes (proposals; nothing is edited by this page)

**H-071, ranking half.** Status from C2 only. The design's rule (5.3, as amended by the owner's decision): supported
when C2 lands in category 1; not supported otherwise; contradicted on category 3. C2 landed in 4a. Proposed: H-071's
ranking half `not_supported` at this test, note "EXP-7D C2 (pre-registered, single confirmatory test): L1 minus L0
team capture rate +0.072, Welch 95 percent interval -0.029 to +0.173, p 0.13, 6 against 34 champions, category 4a
inconclusive; not evidence that the kinds rank alike; S1 to S3b agree (all intervals contain zero)". The "distinct
kind" half stays exploratory, with E3 added (fresh-game ARI 0.55 team, 0.67 solo, over 54 champions). The entry as a
whole stays `untested` or moves to a split entry, H-071a (kind) and H-071b (ranking), by the owner's choice; the
registry has split multi-claim entries before (rule 11).

**F-081 (new), proposed text.**

> ### F-081 On 150 fresh seeds the 64-game kind's teams were not shown to capture more than the frontier kind's; 35 champions are statistically above 1/24 solo and one team above 6/24
> - Type: measurement. Split (rule 11).
> - **F-081a** (C2, H-071's ranking half). Grade: **unsupported** (pre-registered confirmatory test, inconclusive).
>   On `confirmatory_T2_60000` version 1, the six L1 champions' mean team capture rate was 0.198 (sd 0.096) and the
>   34 L0 champions' 0.126 (sd 0.047): difference +0.072, Welch 95 percent interval -0.029 to +0.173, p 0.13, df 5.4,
>   category 4a (EXP6D_STATS_REVIEW.md section 7, margin 0.05). The legacy difference was +0.085. The test's
>   false-positive rate is about 0.059 if champions are independent (pre-run check). The four pre-specified sensitivity
>   analyses (one champion per run folder; one unit per initial-weight lineage; seed-paired; seed means) give +0.070
>   to +0.086 with every interval containing zero. The solo difference (C1, secondary, no verdict) was +0.029
>   (-0.014 to +0.072). Insufficient evidence for "ranks differently" in the team structure; not evidence of no
>   difference.
> - **F-081b** (C3, per champion, game-level). Grade: **supported** as a statement about the named policies against
>   the default voting field (pre-registered, fresh bank, exact test, Holm over 346); it bears on no setting or method.
>   Solo: 35 of 173 distinct champions are statistically above 1/24 (18 to 38 wins of 150), 115 observed above
>   (75 expected at chance), aggregate 0.074; 23 of the 35 are 0.12.x 64-game cold PPO champions of experiments 6A to
>   6C at five training seeds. Team: one champion, `decay_slow_s22/ppo`, is statistically above 6/24 (63 of 150,
>   0.42, interval 0.34 to 0.50, Holm p 0.0013); 20 observed above (85 expected at chance); aggregate 0.133. No
>   imitation control is above either line.
> - Experiment 7D first pass, tier 1 (`results/exp7d_20261212_185235`, manifest sha256 850b93ca...); analysis
>   `analyses/EXP7D_RESULTS.md`.
> - Limitations: one opponent field; the L0 and L1 labels are legacy-bank behaviour clusters, not treatments;
>   champions share run folders and seeds (pre-run check section 2); the team rate is a capture rate of six copies
>   sharing one network (F-065).
> - Bears on: RQ-050, RQ-059, RQ-013, H-071, H-082, F-063, F-070.

**RQ-050, evidence line.** "EXP-7D (2026-12-12): C2, the registered team-rank test of L1 against L0, inconclusive
(+0.072, -0.029 to +0.173, p 0.13; F-081a); C1 secondary +0.029 (-0.014 to +0.072); fresh solo and team ranks of all
173 distinct champions in `results/exp7d_20261212_185235/ranking.csv`; the kinds re-emerge on fresh descriptors (E3,
exploratory); head-to-head ranking waits for P1." Evidence gap "no cross-tournament run" is replaced by "no
head-to-head games".

**RQ-059, evidence line and status.** Under the design's decision rule (5.4) RQ-059 moves from `not_supported` to
`supported` **for the named champion only**: "EXP-7D C3: one of 173 distinct champions' teams is statistically above
6/24 after Holm over 346 tests, `decay_slow_s22/ppo` (63 of 150, 0.42; F-081b); 20 observed above against 85 expected
at chance; aggregate 0.133; the batch64 four as a group 0.270, run-level p 0.38 against 0.25 (E1)." The owner may
prefer a status that says "one champion" in its name (for example `supported_single`), because a single trained policy
is the narrowest form of yes; H-082 (six copies of a solo champion beat the voting brain) should carry the same
qualifier rather than move to `supported` unqualified. A replay of that team on a further fresh bank would test it.

**RQ-013, evidence line.** "EXP-7D C3 solo half: 35 of 173 distinct one-learner champions are above the 1-in-24 line
on 150 fresh games after correction over 346 tests (35 run folders, five training seeds; F-081b); E5 (exploratory,
game-level): 38 of 168 above the pooled imitation controls (26 of 750) by Fisher after Holm, none below." Status stays
`inconclusive` until RQ-058's stronger control exists, as the design rule says.

**Seed bank.** `confirmatory_T2_60000` status `fresh` to `used`, `used_by` gains `EXP-7D`, in the commit that carries
this page (design section 4).

## 7. Machine-hours

| Block | Start | End | Hours |
| --- | --- | --- | --- |
| Tier 1 (solo and team, 51,900 games) | 19:48:16 | 20:39:20 | 0.85 |
| Anchor block (3,300 games) | 20:39:21 | 21:00:20 | 0.35 |
| **Used, tier 1 and anchor** | | | **1.20 of the 4 h** |
| Tier 2 (exploratory, admitted by rule A; 36,150 games) | 21:00:45 | 21:49:41 | 0.82 |
| **Used, all of 7D's first pass** | | | **2.0 of the 4 h** |

The measured rates (22.6 and 18.7 games a second for the voting field) were three to four times the planning rate of
5 games a second; the block-program fields ran at 2.6 to 2.7. The analysis on this page used a few minutes of one core
and is not counted. The gate-3 replay before launch is not counted here; its time, if any, belongs in the 7D log.

## Not done

Tier 2 is excluded from sections 0 to 7 (it was not complete when they were written); its appendix below has not
had an independent review. The independent statistical review is below; it did not re-derive E2's or E3's descriptors. The E3 descriptors do not
reproduce the retrospective's exact vector or transforms. E2's behaviour correlations rest on legacy-bank vectors
for 54 champions. No leave-one-out or other post hoc analysis of C2 is reported, because none was pre-specified.

## Review (2026-12-12)

Independent statistical review of tier 1 and the anchor block, recomputed in a separate script from the raw tables
in `results/exp7d_20261212_185235/` and `results/exp7d_20261212_185235_anchor/` (members, games, copies), not from the
analyst's outputs except where noted. Tier 2 was still running and is excluded. Nothing was trained, benchmarked or
tested, nothing was written under `results/`, and git state was not touched.

**Verdict: the page stands; four corrections applied.** The confirmatory reading (C2, category 4a, inconclusive) and
the C3 counts reproduce exactly.

What was reproduced, each from the raw tables:

- Memberships. 173 distinct files (rows where `played_as` equals `member_id`; 173 distinct sha256). Over distinct
  files L0 holds 34 and L1 6, the pre-run check's frozen counts (L0 is 36 over all 219 rows).
- C2. L1 team mean 0.198 (sd 0.096, n 6) against L0 0.126 (sd 0.047, n 34); difference +0.072, Welch 95 percent
  interval -0.029 to +0.173, SE 0.040, df 5.43, p 0.129; Mann-Whitney U 146, p 0.099. L <= 0 <= U and U >= 0.05, so
  category 4a under EXP6D_STATS_REVIEW.md section 7. TOST 90 percent interval -0.008 to +0.152, p 0.70. The by-seed
  bootstrap (2,000 draws, seed 20261211) gives 0.042 to 0.101.
- Sensitivity. S1 +0.070 (-0.031 to +0.171, 6 against 26), S2 +0.076 (-0.049 to +0.200, 5 against 10), S3a +0.081
  (-0.114 to +0.276, df 3; seed differences +0.047, +0.120, -0.068, +0.223), S3b +0.086 (-0.080 to +0.252, 4 against
  5). All match.
- C1. +0.029 (-0.014 to +0.072), df 6.6, p 0.149; Mann-Whitney p 0.11; bootstrap 0.013 to 0.047; solo S3a and S3b as
  stated.
- C3. The Holm first-step thresholds over 346 exact one-sided binomial tests at 150 games are 18 solo and 59 team.
  Solo: 35 statistically above, in 35 run folders, smallest 18 wins; 115 observed above against 75.2 expected
  (probability 0.435 each); aggregate 1,931 of 25,950 = 0.074; 32 below at uncorrected 0.05. Team: 1 statistically
  above (`decay_slow_s22/ppo`, 63 of 150, one-sided p 3.9e-6, Holm p 0.0013, Clopper-Pearson 0.340 to 0.503; next
  `decay_slow_s21/ppo` 50, Holm p 1.0); 20 observed above against 85.4 expected; aggregate 3,441 of 25,950 = 0.133;
  134 below. The seed breakdown of the 35 (16: 10, 19: 7, 20: 7, 21: 6, 22: 5), the 23 experiment-6 cold PPO members
  at five seeds, the 32 cold and 3 warm, and the imitation controls' rates all match.
- Provenance. Every file listed in both `complete.json` files (13 and 11) matches its sha256 and size; both name
  commit 557eae6. The manifest sha256 values in both `provenance.json` files equal the values frozen in
  RESEARCH_DECISIONS.md 2026-12-12, and the manifest files themselves hash to those values, as does the members table
  (`56b2473c...`). All 219 member hashes in `provenance.json` equal those in `members.csv`. Timings, worker count and
  game counts (51,900 and 3,300) match `provenance.json`.
- Exploratory. E1 (Spearman 0.81 and 0.85; mean differences +0.013 and +0.013; per-experiment figures; top deciles;
  the batch64 four, t p 0.38 and 162 of 600), E2 (0.80 over 173; 0.61 over 219 in the runner's file; the named
  disagreements), E4 (correlations, the n 136 and 140 subsets, the per-game counts, Mantel-Haenszel odds ratios 24.1
  and 3.8), E5 (26 and 134 of 750; 38 of 168 by Fisher with Holm, 0 below, 38 run folders) and E6 (all 22 counts,
  imitation pooled 55 and 53 of 750, p 7e-5 and 2e-4) reproduce. E3's adjusted Rand indices (0.55 team, 0.67 solo
  over 54) reproduce from the analyst's descriptor tables (`out/e3_*_descriptors.csv`); the descriptors were not
  rebuilt from the copies tables and the permutation null was not rerun. E2's legacy-vector correlations were not
  recomputed.

Scope checks. The confirmatory claim stays inside H-071's ranking half, team structure, as the pre-run check states;
C1, E1 to E6, the anchor block and S1 to S3b are labelled secondary, exploratory or sensitivity; the C3 solo findings
are grouped by run folder and training seed, and the 23 experiment-6 policies are described as replications over five
seeds, not 23 (grading rule 8). The three distinctions are stated correctly in the Terms paragraph and the C3 table.
The proposed H-071 ranking-half status (`not_supported` at category 4a) follows the design's rule as amended by the
owner's decision.

Corrections applied to the text above:

1. (Medium, E6.) The page said the four batch64 champions "do as well or better than either archetype champion in
   both" fields. False for the coward champion: `batch64_s19/ppo` won 19 and 16 against its 24 and 25, and
   `batch64_s16` and `batch64_s21` won 22 and 24 among brawlers against its 25. Rewritten to the counts.
2. (Medium, E3.) "One fresh cluster holds 25 L0 members and nothing else" omitted the 46 unassigned champions in that
   cluster (50 in the solo case), and "all six L3 (imitation) members" mislabels L3, which holds the five imitation
   controls and `rewards2_shaped/reinforce_warm`. Rewritten.
3. (Medium, C3 team.) 0.420 is the largest of 173 observed team rates; Holm confirms the rate is above 0.25, not that
   it is near 0.42. A sentence now says the estimate is likely too high under selection and its interval is not
   adjusted for it. The proposed F-081b and RQ-059 text in section 6 quote 0.42 and should carry the same caveat if
   adopted; that text was left as the analyst's proposal.
4. (Low, C1.) The solo S3a and S3b intervals exclude zero while the registered C1 interval does not; this is now said
   in words beside the numbers, with why it carries no verdict.

Not changed, for the owner: the RQ-059 move to `supported` on one champion and F-081b's `supported` grade are
proposals the design's rule permits; a replay of `decay_slow_s22/ppo` on a further fresh bank remains the way to test
whether its team rate is as high as observed.


## Appendix. Tier 2 (exploratory, conditional by rule A)

Written 2026-12-12 at about 22:10, after `complete.json` was written, with experiment 6D running on the machine.
**Everything in this appendix is exploratory.** Tier 2 was conditional by design (section 7, rule A), carries no
hypothesis, and its tests form their own family: nothing here changes C2, C1 or C3, nothing is pooled with tier 1,
and nothing raises a grade. The design's label applies to every number: these champions were **trained under the
six-copy rules on 0.7 to 0.9 code and played under the 0.11 rules** (design section 2.2), so they are old policies in
a new game, not a comparison with tier 1 (design section 12). Input, read only: `results/exp7d_20261212_185235_tier2/`.
Script: `exp7d_analysis/tier2.py` in the session scratchpad (output `out/tier2.json`, `out/tier2.csv`). This appendix
has not had an independent review.

**A.0 Provenance.**

| Item | Tier 2 |
| --- | --- |
| `complete.json` present | yes, 13 files listed, every sha256 recomputed and matching; commit 557eae6; finished 21:49:41 |
| Manifest sha256 in `provenance.json` | `ca2076e0bc1f8d5ef24ff1f898761d5ad9fefe8a06ffd4996e64bae514125eb8`, equal to the tier-2 value frozen in RESEARCH_DECISIONS.md 2026-12-12; the manifest file `exp7d_tier2.yaml` on the 0.13.0 checkout hashes to the same value |
| Members | 333 member ids, 241 distinct sha256; all 333 hashes agree with the frozen members table (`56b2473c...`, 0 mismatches) and with `provenance.json` (0 mismatches); `sha256_verified` true for every row. Experiments: 189 distinct files from experiment 4, 41 from experiments 1 and 2, 11 from experiment 3; 230 evaluated champions and 11 imitation references |
| Load gate | no member failed to load: each of the 241 distinct files has 75 rows in each structure, and `members.csv` lists no `load_failed` row |
| Seed bank | `confirmatory_T2_60000@1`, category `confirmatory_test`, seeds 60000 to 60074 (75 distinct seeds in each games table), `legacy` false; the same first 75 seeds tier 1 played |
| Played against attributed | solo: 241 files played, 18,075 games; 92 member ids attributed the rows of a byte-identical file; 24,975 rows (333 x 75). Team: the same, 18,075 games, 24,975 rows. 36,150 games played in all, the number rule A was applied to |
| Wall clock | 21:00:45 to 21:49:41, 2,936 s (0.82 h); solo 858 s at 21.1 games a second, team 1,113 s at 16.2; six workers; 67.8 GB free at start; 1.5 h cap not reached |
| Resumed or partial | no; `partial` null |

The seed bank record inside this `provenance.json` also reads `status: fresh`, for the reason given in section 0.

**A.1 Solo and team rates against the chance lines, per champion.** For each of the 241 distinct files, the exact
one-sided binomial tail of its wins of 75 against 1/24 (solo) and 6/24 (team), Holm over tier 2's own 482 tests (241
x 2), not over tier 1's. The first Holm step needs 12 of 75 solo and 34 of 75 team. Each test is game-level: evidence
about one policy against one field, not about its setting or method (grading rule 7).

| | Solo, line 1/24 | Team, line 6/24 |
| --- | --- | --- |
| Members tested (distinct files) | 241 | 241 |
| **Observed above** the line | 74 | 45 |
| Expected observed above if every champion sat exactly on the line | 91.9 (probability 0.381 each) | 124.8 (probability 0.518 each) |
| **Statistically above** (Holm p < 0.05, exploratory family) | **9**, in 9 run folders | **0** |
| **Aggregate**, pooled over all 241 | 684 of 18,075 = 0.038 (Clopper-Pearson 0.035 to 0.041) | 2,150 of 18,075 = 0.119 (0.114 to 0.124) |
| Median wins of 75 | 1 | 7 |
| Highest | 17 of 75 (`ablation_no_damage_s0/ppo_cold`) | 30 of 75, three champions (below) |
| Below the line at an uncorrected one-sided 0.05 (display) | 91 (every one of them at 0 wins) | 158 |

**The solo results, grouped by run folder.** The nine are each in their own run folder; eight are experiment-4
cold PPO champions and one is an experiment-1/2 REINFORCE champion.

| Run folder (experiment) | Member | Solo wins of 75 | Holm p | Team wins of 75 |
| --- | --- | --- | --- | --- |
| `ablation_no_damage_s0` (4) | `ppo_cold` | 17 (0.227, interval 0.138 to 0.338) | 5e-6 | 17 |
| `horizon_g0.9979_s0` (4) | `ppo` | 16 | 3e-5 | 22 |
| `kill_k0.5_s0` (4) | `ppo_cold` | 15 | 2e-4 | 21 |
| `horizon_g0.999_lam0.98_s1` (4) | `ppo` | 13 | 0.006 | 18 |
| `schedule_decay2_kill0_s0` (4) | `ppo_cold` | 13 | 0.006 | 17 |
| `ablation_baseline_s0` (4) | `ppo_cold` | 12 | 0.029 | 21 |
| `horizon_g0.995_s1` (4) | `ppo` | 12 | 0.029 | 20 |
| `pareto_s0.01_w10_s0` (4) | `ppo_cold` | 12 | 0.029 | 24 |
| `growth_fixed` (1/2) | `reinforce_cold` | 12 | 0.029 | 12 |

Six of the eight experiment-4 members were trained at seed 0 and two at seed 1; under grading rule 8 they are two
training-seed replications, not eight (seeds read from the run names), and the experiment-4 sweeps compare their
cells against one shared seed-0 control. The training
seed of `growth_fixed` was not checked here. Six of the nine sit at 12 or 13 wins, at or just over the first Holm
step: the counts that clear the line are close to the counts that do not. `ablation_baseline_s0/ppo_cold`'s rows are
attributed to six byte-identical files, among them the second of the retrospective's experiment-4 candidates,
`horizon_g0.9975_s0/ppo` (design section 2.2, row 8), which is therefore statistically above 1/24 in this family with the same 12 of 75. The other
experiment-4 candidate, `schedule_decay2_kill2_s0/ppo_cold`, won 9 of 75 solo (Holm p 1.0) and 27 of 75 team (0.36;
one-sided p 0.022 unadjusted, Holm p 1.0).

**The team result.** No tier-2 team is statistically above 6/24. The highest are 30 of 75 (0.40, interval 0.289 to
0.520; one-sided p 0.003 unadjusted, Holm p 1.0): `pareto_s0_w10_s0/reinforce_warm`,
`schedule_decay2_kill2_s0/reinforce_warm` and `pareto_s0.001_w10_s0/ppo_cold`. At 75 games a team needed 34 wins
(0.45) to clear the first Holm step, so a team whose true rate was 0.40 would have cleared it about one time in five
(binomial, 75 games): the tier was not powered to find a team modestly above the line, and "none statistically above" is not "none above".

**By method and experiment (display).** PPO, 114 distinct files: solo 437 of 8,550 = 0.051, team 0.147. REINFORCE,
103: solo 0.031, team 0.104. The 11 imitation references: solo 10 of 825 = 0.012, team 87 of 825 = 0.105. The 13
evolutionary champions (6 NEAT, 7 genetic): 0 solo wins in 975 games and 2 team wins in 975. By experiment
(evaluated champions only): experiment 4 (185) solo 0.042, team 0.129; experiments 1 and 2 (35) 0.028 and 0.080;
experiment 3 (10) 0.025 and 0.088. Spearman between the solo and team wins over the 241 is 0.86.

**A.2 Observed above against statistically above against the aggregate.** The three readings differ, and they are
kept apart. Solo: 74 of 241 are observed above 1/24, fewer than the 92 expected if every one sat exactly on the line;
9 are statistically above; the aggregate, 0.038, is at or slightly under 1/24 = 0.042 (its interval, 0.035 to 0.041,
lies just under the line, a game-level display over correlated games, not a test). Team: 45 of 241 are observed above
6/24 against 125 expected on the line; none is statistically above; the aggregate is 0.119, about half the line.
So a few pre-0.10 policies beat one equal voting tribute on fresh seeds, while the tier as a whole does not, alone or
as six copies.

**A.3 Tier 2's pre-0.10 champions beside tier 1 (descriptive only).** The two tiers were trained under different
rule sets (six copies a game, 0.7 to 0.9 code, against one learner a game, 0.10 to 0.12 code), so no test is made and
no difference is attributed to anything. To compare like with like, tier 1 is restricted here to the same 75 seeds
(60000 to 60074) that tier 2 played.

| On seeds 60000 to 60074 | Tier 1 (173 distinct) | Tier 2 (241 distinct) |
| --- | --- | --- |
| Solo aggregate | 0.074 | 0.038 |
| Solo observed above 1/24 | 109 (0.63 of the tier) | 74 (0.31) |
| Solo highest, wins of 75 | 21 | 17 |
| Champions at or above 12 of 75 solo | 21 | 9 |
| Team aggregate | 0.129 | 0.119 |
| Team observed above 6/24 | 17 (0.10) | 45 (0.19) |
| Team highest, wins of 75 | 33 | 30 |

The one-learner champions of tier 1 win about twice as often alone as tier 2's six-copy champions. As teams of six the
two tiers' aggregates are close (0.129 against 0.119), and a larger share of tier 2's teams is observed above the
team line (0.19 against 0.10), though tier 2 has no team statistically above it and tier 1 has one at 150 games
(section 3). Tier 2's champions were trained as six copies, which may be why their team rates hold up better than
their solo rates; this reading is not tested here.

**A.4 7D's hours.** Tier 1 0.85 h, the anchor block 0.35 h, tier 2 0.82 h: **2.0 machine-hours of the separate 4 h
authorisation** (section 7), none of it against experiment 6's 296 h.

**Not done in this appendix.** The design's E7 asks for tier 2's rates "by family, beside their six-copy legacy
rates"; the legacy six-copy tournament rates of the 241 were not assembled, so no fresh-against-legacy comparison is
made for tier 2 (only the experiment-level display above). No behaviour descriptors were built for tier 2, and the
observation vector's meaning to a 0.9.0 network (design section 2.2) is not examined. No independent review.
