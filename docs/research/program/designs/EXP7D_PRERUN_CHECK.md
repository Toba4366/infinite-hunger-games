# Experiment 7D pre-run check: counts, power and dependence between champions

Status: **pre-run check, written before any 7D game**. Evidence grade: design. Written 2026-12-12 by the independent
statistics agent on the owner's instruction (RESEARCH_DECISIONS.md, 2026-12-12 evening). This document does not edit
the frozen design. It checks the frozen design's confirmatory test against the frozen manifests and pre-specifies the
dependence-aware analyses that the results page reports beside the registered test. No game was played and nothing
was trained. The scripts are in the scratchpad (`exp7d_check/*.py`) and use pandas, numpy and scipy only, reading
`results/` read-only.

**Frozen inputs, hashes checked on 2026-12-12** (each matches the value recorded in RESEARCH_DECISIONS.md):

| File | sha256 (first 12) |
| --- | --- |
| `docs/research/program/designs/EXP7D_DESIGN.md` | 69eb4cd6d0b2 |
| `experiments/cross_manifests/exp7d_tier1.yaml` (0.13.0 branch) | 850b93ca7b9a |
| `experiments/cross_manifests/exp7d_anchor.yaml` | a3b710007017 |
| `experiments/cross_manifests/exp7d_tier2.yaml` | ca2076e0bc1f |
| `experiments/cross_manifests/exp7d_members.csv` | 56b2473c160b |

**Verdict in one line.** The frozen confirmatory test (C2, Welch over 6 against 34 champions at alpha 0.05) stands.
Its power statement holds at the frozen counts. Lineage dependence exists, and two L1 members share a run folder with
L0 members, but neither fact invalidates the test or moves its power far from the stated figure. The dependence-aware
analyses of section 3 are pre-specified here as sensitivity analyses reported beside the verdict.

## 1. The counts the tests actually use

Read from the frozen members table, `exp7d_members.csv` (552 rows: 219 tier 1, 333 tier 2).

| Quantity | Frozen value | Checked |
| --- | --- | --- |
| Tier-1 files | 219 | 219 rows, 219 entries in `exp7d_tier1.yaml` |
| Tier-1 distinct policies (SHA-256) | 173 | 173 distinct hashes; 173 rows with an empty `duplicate_of`; 46 duplicates |
| Roles among the 173 | 168 evaluated, 5 reference | the five imitation controls, seeds 16, 19, 20, 21, 22 |
| L0 over distinct files | 34 | 34 (36 over all files: the bar 0.73 and 0.80 copies of 0.67) |
| L1 over distinct files | 6 | 6 |
| L2, L3, L4, unassigned (distinct) | 6, 6, 2, 119 | not in C1 or C2 |
| Anchor members | 11 | 11 distinct hashes in `exp7d_anchor.yaml`: 2 archetype champions, 5 imitation controls, 4 batch64 champions |
| C3 family | 346 tests | 173 distinct members x 2 lines (solo 1/24, team 6/24) |
| C3 per-test level at Holm's first step | 0.05 / 346 = 1.445e-4 | |
| C3 solo threshold | 18 of 150 (0.120) | exact upper tail at 18 is 5.9e-5, at 17 above 1.445e-4 |
| C3 team threshold | 59 of 150 (0.393) | exact upper tail at 59 is 7.7e-5, at 58 above 1.445e-4 |

The 46 duplicates are the imitation champion written into every run at its seed (13 + 10 + 10 + 10 + 1 copies) and
the two bar-ablation copies. No duplicate enters C1, C2 or C3 as a second unit.

**The 400 figure.** The design's section 2.1 counted 538 published files, 400 distinct, across both tiers (159 tier-1
plus 241 pre-0.10) on 2026-12-11. That was an inventory. It never entered C1, C2 or C3. C1 and C2 use the 6 and 34
group members; C3 uses the 173 tier-1 distinct members at two lines, 346 tests. The tier-2 pool (241 distinct
pre-0.10 policies) is exploratory and conditional on rule A, and it is never part of a confirmatory family.

**C2's power, recomputed from the legacy sds.** The legacy rates are read from each run's `results.csv`
(`population_win_rate` for the team, `tournament_win_rate` for solo, 75 games each). The between-champion variance is
kept and the binomial part is recomputed at 150 games, as the design does.

| Claim | Group sd at 150 games (L0, L1) | Welch SE | df | 95 percent half-width | Effect | Power at alpha 0.05 | Difference detectable at power 0.80 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C2 team, 6 v 34 | 0.0495, 0.0588 | 0.0255 | 6.3 | 0.062 | legacy 0.085 | **0.80** | 0.085 |
| C1 solo, 6 v 34 (secondary, no verdict) | 0.0413, 0.0401 | 0.0179 | 7.0 | 0.042 | legacy 0.036 | 0.41 | 0.058 |

The legacy group means and sds reproduce the design exactly (L0 solo 0.073 sd 0.046, team 0.115 sd 0.056; L1 solo
0.109 sd 0.047, team 0.200 sd 0.067). The design states C2 power about 0.81 at alpha 0.05 (noncentral t; 0.80 by
simulation). The recomputation gives 0.80. **The stated figure holds.** Because the owner's decision of 2026-12-11
evening made C2 the single confirmatory test, it is tested at 0.05, not at Holm's 0.025, and the 0.67 figure no longer
applies. C1's 95 percent interval half-width is about 0.042 (6.3 wins of 150), as stated.

## 2. Dependence from shared lineages

A champion is not always an independent training run. The code makes the lineage precise:
`ComparisonRunner._build` (`hunger_games/research/comparison.py` lines 440 to 451) copies the comparison's seed into
every variant's trainer settings, and the trainer draws its initial network from `np.random.default_rng(seed)` before
anything else (`hunger_games/training/reinforce.py` lines 528 to 535). Every one of the 173 members has
`settings.seed` null in its run's `config.json`, so the trainer seed equals the run's seed. Two consequences follow.

- Cold learners at one training seed start from the same random network whenever their network shape is the same,
  and draw their first training-game seeds from the same random stream. This is read from the code at HEAD; it was not
  checked weight-by-weight for the 0.10.3 and 0.11.1 code.
- Warm learners (`warm_from: imitation`) start from the imitation champion of their seed. That file is byte-identical
  across every run at that seed (the 46 duplicates), so every warm learner at seed s starts from the same weights.

### 2.1 The groups of champions that are not independent

| Lineage | What is shared | Size among the 173 |
| --- | --- | --- |
| Byte-identical files | the same policy | 46 files folded into their originals before any test (imitation copies; bar 0.73 and 0.80 into 0.67) |
| Same run folder | setting, seed, arena draws of the first games; the imitation champion the warm variants start from | 104 run folders; 54 hold more than one distinct member (123 members): 46 pairs, 4 triples, 2 of 4, 1 of 5, 1 of 6 |
| Same training seed | initial weights (cold, same shape) or the imitation champion (warm) | five seeds: 16 (65 members), 19 (32), 20 (32), 21 (32), 22 (12) |
| Same initial weights (seed x start) | 10 lineages: cold and warm at each of the five seeds | cold 116, warm 52, imitation 5 |
| 6A to 6C arms | cold PPO at seeds 16 to 22 under 0.12.x, the same seeds as the batch64 cells and `control_s22` | 31 members (k_mild, k_strong, linear, cosine, decay_fast, decay_slow at five seeds; control_s22) |
| Regime pairs | `legal_on`/`legal_off` at seed 16 on 0.10.3 and again on 0.11.1 | separate runs on different code, same seed lineage |

The legacy data say how much these lineages matter. Intraclass correlations (one-way ANOVA, method of moments) over
the 168 evaluated tier-1 members, and over the 40 L0 and L1 members with the group mean removed:

| Population | Outcome | By training seed | By seed x start | By run folder |
| --- | --- | --- | --- | --- |
| 168 evaluated | team | 0.04 (5 clusters) | 0.05 (10) | 0.42 (104) |
| 168 evaluated | solo | 0.06 | 0.06 | 0.61 |
| L0 + L1, group removed | team | 0.00 | 0.07 | 0.55 (30) |
| L0 + L1, group removed | solo | 0.00 | 0.00 | 0.14 |

The training seed carries almost no shared variance; the run folder carries a great deal. A frontier cell's cold and
warm PPO tend to perform alike, which is what sharing a setting, a seed and arena draws would produce. These
correlations come from 75-game legacy rates and few clusters, so they are rough.

### 2.2 L1 and L0 by lineage

The six L1 members and their lineage partners in L0:

| L1 member | Seed, start | L0 members in the same run folder | L0 members with the same initial weights (seed x start) |
| --- | --- | --- | --- |
| `baseline_s16/reinforce_warm` | 16, warm | **`baseline_s16/ppo_cold`, `baseline_s16/ppo_warm`** | `baseline_s16/ppo_warm`, `frontier_decay2_kill2_g0.995_s16/ppo_warm`, `frontier_potential_s16/ppo_warm` |
| `frontier_decay2_kill2_g0.995_s20/ppo_warm` | 20, warm | **`frontier_decay2_kill2_g0.995_s20/ppo_cold`** | `frontier_no_placement_s20/ppo_warm` |
| `batch64_s16/ppo` | 16, cold | none | the 10 cold L0 members at seed 16 (archetype_coward, bar_beat1 0.55/0.60/0.67, baseline_s16/ppo_cold, g0.995_s16/ppo_cold, legal_off, legal_off_s16, legal_on, legal_on_s16) |
| `batch_e64/ppo_episodes_per_epoch_64` | 16, cold | none | the same 10; and it shares seed and initial weights with `batch64_s16/ppo` inside L1 |
| `batch64_s19/ppo` | 19, cold | none | the 4 cold L0 members at seed 19 |
| `batch64_s21/ppo` | 21, cold | none | the 4 cold L0 members at seed 21 |

Within L0, eight run folders hold a cold and a warm PPO (the design's Appendix A sensitivity list). Within L1, no two
members share a run folder; two share seed 16 and the cold start (`batch64_s16/ppo` on 0.11.1 and
`batch_e64/ppo_episodes_per_epoch_64` on 0.10.3, both 64 games per update).

**How the dependence enters C2.**

1. *Cross-group run folders (two L1 members, three L0 members).* A shared run-folder component adds the same amount
   to an L1 and an L0 member. It cancels in the difference of group means, so it makes Welch's standard error too large
   rather than too small. It is conservative and does not invalidate the test. The labels were assigned by behaviour,
   not by run folder, so the members of one run in different groups is a fact about the clustering, not a design
   fault.
2. *Within-L0 run folders (eight pairs).* These shrink L0's effective size from 34 toward about 28 at the legacy
   correlation. L1's six members set the standard error, so this costs almost nothing.
3. *Within-L1 lineage (`batch64_s16` and `batch_e64` share seed and initial weights).* This is the one dependence that
   enlarges the variance of L1's mean. At the estimated seed-x-start correlation (0.07) it is negligible; if the two
   behaved as one unit, L1 would effectively hold five champions.
4. *Shared seeds across groups.* Every L1 seed (16, 19, 20, 21) also appears in L0, so seed is crossed with group, not
   nested. A seed effect, if one existed, would also cancel in the difference.

The Welch test assumes independent champions. Its type I error under the lineage structure, and the power of the
dependence-aware alternatives, were simulated (section 3).

**C3.** Members of one run folder are correlated (run-folder correlation about 0.4 to 0.6 in the legacy rates). Each
C3 test is a one-sided exact binomial test of one champion's 150 games against a fixed line, and each is valid for its
own champion. Holm's procedure controls the familywise error rate under any dependence between the tests, so the 346
correlated tests need no change. The correlation does matter for how the results are read: several "statistically
above" champions from one run folder or one seed lineage are fewer independent findings than their count suggests,
and the results page should group them by run folder when it lists them.

## 3. The dependence-aware analyses, pre-specified

These run on the fresh T2 rates exactly as written here, beside the registered Welch test. They are sensitivity
analyses. They do not change the verdict category, which is decided by the registered test alone.

- **S1, one champion per run folder within a group** (the design's 5.5 rule): L0 keeps the cold variant where a
  cell has both, 26 against 6. Welch.
- **S2, one unit per initial-weight lineage within a group**: members averaged within (training seed, start) in each
  group, 10 L0 units against 5 L1 units (`batch64_s16` and `batch_e64` become one unit). Welch.
- **S3a, seed-paired**: for each seed holding both groups (16, 19, 20, 21), the L1 mean minus the L0 mean; a
  one-sample t on the four differences, df 3. The most conservative reading; reported as an interval.
- **S3b, seed means**: Welch on the seed means, 4 L1 seeds against 5 L0 seeds.

Each is reported with its estimate, 95 percent interval and p value. If the registered test lands in category 1 and
S1 or S2 does not exclude zero, the page says so beside the verdict.

**Simulation.** True rates were drawn as group mean plus shared seed, seed-x-start and run-folder components (one draw
per cluster, shared across groups) plus a member residual, matched to the legacy between-champion variances (L0
0.00178, L1 0.00240), then 150 binomial games per champion on the actual 40-member lineage structure. Shares of the
between-champion variance assigned to the shared components were varied around the legacy estimates; 6,000 draws per
cell, seed 20261212. Rejection rates at alpha 0.05:

| Shares of between-champion variance (seed, seed x start, run folder) | P: registered Welch 6 v 34, type I / power at 0.085 | S1 6 v 26 | S2 5 v 10 | S3a seed-paired, df 3 | S3b seed means 4 v 5 |
| --- | --- | --- | --- | --- | --- |
| 0, 0, 0 (independent champions) | 0.059 / 0.81 | 0.057 / 0.81 | 0.051 / 0.72 | 0.049 / 0.53 | 0.051 / 0.60 |
| 0, 0.10, 0.50 | 0.053 / 0.81 | 0.052 / 0.80 | 0.052 / 0.73 | 0.045 / 0.56 | 0.041 / 0.61 |
| 0.05, 0.10, 0.50 | 0.048 / 0.83 | 0.048 / 0.82 | 0.043 / 0.74 | 0.049 / 0.58 | 0.036 / 0.61 |
| 0.05, 0.10, 0.80 (near the legacy run-folder estimate) | 0.045 / 0.83 | 0.042 / 0.82 | 0.048 / 0.73 | 0.041 / 0.56 | 0.034 / 0.60 |
| 0.05, 0.15, 0.75 | 0.044 / 0.83 | 0.043 / 0.82 | 0.043 / 0.73 | 0.037 / 0.57 | 0.034 / 0.60 |

Monte Carlo standard error is about 0.003 on a type I rate and 0.005 on a power. What the table shows:

- The registered test keeps its power under every lineage structure tried (0.81 to 0.83 at the legacy difference of
  0.085). The shared components sit on both sides of the contrast and partly cancel.
- Its type I error is 0.059 when champions are independent, a small excess over 0.05. This comes from Welch's
  approximation with six members against 34 and skewed binomial rates, not from lineage. Under realistic lineage
  sharing it falls to 0.044 to 0.048. The page should state the 0.059 beside the verdict; it does not justify a
  change of test.
- S1 matches the registered test. S2 loses about 0.08 of power (five L1 units). The seed-collapsed analyses
  (S3a 0.53 to 0.58, S3b about 0.60) are valid but weak, because only four or five seeds exist; they are reported as
  intervals and are expected to be inconclusive even when the registered test is not.

## 4. The registered hypothesis and the limits of a C2 verdict

The registered hypothesis, verbatim from `HYPOTHESES.yaml` line 75:

> **H-071**: "The 64-game champions are a distinct behavioural kind that ranks differently against the frontier's
> champions."

The registered confirmatory claim is its ranking half, in the team structure only. C2 tests that half, operationalised in the frozen design section 5.3 as: on `confirmatory_T2_60000`
version 1, the mean team capture rate at K = 6 of the six L1 champions exceeds that of the 34 L0 champions, Welch
over champions, two-sided, alpha 0.05, margin 0.05, decided by the five categories of EXP6D_STATS_REVIEW.md section 7.

What a C2 verdict can claim:

- The team rank order of two behaviour kinds, as labelled from legacy replays (`kmeans_one`), on one fresh bank of
  150 seeds, against one opponent field (23 or 18 default voting brains), at K = 6 copies.
- It is a statement about these 40 champions, not about their settings or training recipes.

What it cannot claim:

- General competence. One field of identical voters is one opponent; the solo order (C1) is a secondary without a
  verdict, and opponent-specific strength waits for the second pass.
- Causation by batch size. L1 is defined by behaviour, not by treatment: it holds four 64-game champions and two
  others (a warm REINFORCE and a warm PPO from 16-game runs), and L0 holds one 64-game champion. H-085 (the kind is set
  by trajectories per update) is a separate, untested hypothesis.
- The "distinct kind" half of H-071. The labels are frozen inputs; E3 asks whether they replicate.

C3 stays what the design registered: a per-champion family (173 members x 2 lines, Holm over 346) answering RQ-059's
team question and RQ-013's first clause. It is not a test of H-071 and its verdicts are about named champions only.
Everything else in 7D is exploratory: C1 (secondary, interval, no verdict), E1 to E5, the anchor block, tier 2, and the
sensitivity analyses S1 to S3 above.

## 5. Recommendation

**The frozen test stands. Launch is not blocked by this check.**

- C2's power at the frozen counts (6 against 34, legacy sds at 150 games, alpha 0.05 as the single confirmatory test)
  is 0.80 analytically and 0.81 to 0.83 by simulation under lineage dependence. The design's "about 0.81" holds.
- L1 and L0 overlap in lineage: two L1 members share a run folder with three L0 members, and all four L1 seeds appear
  in L0. That overlap is crossed, not nested. It cancels in the difference and makes Welch slightly conservative, so it
  does not invalidate the test. The one dependence that works against the test, `batch64_s16` and `batch_e64` sharing
  seed 16 and the cold initial weights inside L1, is covered by S2.
- C3's Holm correction is valid under any dependence between its 346 tests. The results page groups C3 findings by
  run folder so that correlated champions are not counted as independent findings.
- The sensitivity analyses S1, S2, S3a and S3b in section 3 are pre-specified here, before any game. They are reported
  beside the registered verdict and do not change it.
- One caveat to carry onto the results page: the registered Welch test runs at about 0.059 rather than 0.05 if the
  champions were fully independent.

Not done in this check: the claim that cold learners at one seed start from identical weights is read from the code
at HEAD and was not verified weight-by-weight for the 0.10.3 and 0.11.1 champions. The intraclass correlations rest on
75-game legacy rates and few clusters.
