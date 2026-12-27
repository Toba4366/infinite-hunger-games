# Confirmation of the six-copy champion with 63 of 150: a fresh-panel evaluation

Status: **design; launches after independent review under the standing mandate (RESEARCH_DECISIONS.md 2026-12-26; budget in ROADMAP_JUNE_2027.md section 4, work package W03).** Nothing here
has been run. Evidence grade: design. Written 2026-12-25 under the owner's item 10 of the approvals of that date
([../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)): "an independent fresh-panel evaluation of the six-copy champion
with 63 of 150, accounting for the winner's curse, prepared for authorisation from the replication reserve" (a 2026-12-25 framing the 2026-12-26 mandate replaced). The plan is independently reviewed first, then launched without a separate approval, and its cost is below.

## 0. In one paragraph

One trained policy, `decay_slow_s22/ppo`, won 63 of 150 team games on the 7D bank (0.420). It was the highest of 173
distinct champions, so 0.420 is probably too high. This design plays the same file on a new bank of 1,500 games it has
never been scored on, and decides by a rule written here before any new game. At about 19 games a second the
confirmation costs about three minutes of play and about a quarter of a machine-hour in all, before the cooldown described in section 7.
It tests **one trained policy**. A pass or a fail says nothing about the learning-rate schedule, about 6C's setting, or
about any training algorithm.

## 1. The champion and where it came from

| Item | Value | Source |
| --- | --- | --- |
| Member id | `decay_slow_s22/ppo` | `results/exp7d_20261212_185235/members.csv` |
| File | `results/decay_slow_s22_20261212_121018/runs/ppo_20261212_135446/champion.json` | same |
| SHA-256 of the file | `411d1e87a5bad779d3732c65523a7f13e52d9c466f9cd918660b3e5b7ec694ae` | same |
| Experiment, run, seed | EXP-6C, run folder `decay_slow_s22_20261212_121018`, training seed 22 | EXPERIMENT_REGISTRY.yaml, EXP-6C |
| Recipe | cold PPO, one learner a game, lesson learning-rate schedule with decay 0.001 (half-life 693 iterations), rule regime 0.11.1, code commit 040483c (release 0.12.1) | EXP-6C entry |
| Training outcome | reached the criterion at iteration 2,030 of a 3,150 cap | `summary.json` of the run |
| Own end-of-run tournament, legacy bank 50000 (75 games) | solo 16 of 75 (0.213), six-copy team 20 of 75 (0.267) | `summary.json` of the run |
| 7D tier 1, bank `confirmatory_T2_60000`, 150 games | team 63 (0.420, Clopper-Pearson 0.344 to 0.500), rank 1 of 173; solo 27 (0.180, 0.127 to 0.249), rank 13.5 | `ranking.csv` of the 7D folder |
| Holm result | one-sided p 3.9e-6, Holm p 0.0013 over 346 tests; the next team, `decay_slow_s21/ppo`, had 50 of 150 and Holm p 1.0 | EXP7D_RESULTS.md section 3, reproduced by the independent review |

The next seven teams on T2 were 50, 49, 48, 48, 46, 44 and 44 of 150 (`decay_slow_s21/ppo`, `batch64_s21/ppo`,
`decay_fast_s20/ppo`, `frontier_no_damage_s16/ppo_warm`, `k_strong_s22/ppo`, `decay_fast_s22/ppo`,
`decay_slow_s16/ppo`; computed from the same `ranking.csv` for this page).

The six-copy **team capture rate** is the share of games in which any of six copies, among 18 default voting brains in
the 24-tribute field, wins. Its chance line is 6/24 = 0.25. Wins are exclusive, so the team rate is six times the mean
win rate of one copy: 0.420 means each copy won about 0.070 of the games, against 0.180 for the same policy alone among
23 voters. Six copies of this policy take wins from each other. This is the quantity RQ-059 and H-082 ask about.

## 2. The winner's curse, with numbers

A **winner's curse** is the bias in the best of many noisy estimates: the winner was chosen partly because its noise
was favourable, so a fresh measurement of the same policy is expected to be lower. Four numbers describe how much.
Items (a) and (b) are exact or simulated from the binomial; (c) and (d) rest on a model and are labelled as such.
Computed for this page from `results/exp7d_20261212_185235/ranking.csv` and `members.csv`, 173 distinct files, script
in the session scratchpad (a few seconds of one core; nothing written under `results/`).

**(a) How many were screened.** The 7D team structure scored 173 distinct champions on one bank, and this is the highest
of them. That is the selection: 1 of 173. (7D's tier 2 held 241 more pre-0.10 champions at 75 games; it is a separate,
exploratory family and is not counted. Counting it would raise the number screened and make the curse larger, not
smaller. The 173 are themselves the saved champions of experiments 5, 5b and 6, so the true number of policies the
program has trained and looked at is larger still.)

**(b) What the best of 173 would score if every champion sat exactly on the line.** Simulated, 200,000 repetitions of
173 binomial draws of 150 games at 0.25: the expected maximum is **52.3 wins** (median 52, 95th percentile 56), that is
0.349. A maximum of 63 or more occurred in 0.07 percent of repetitions, in line with the Holm p of 0.0013 from 346 tests.
So the champion is well above what selection alone would produce from champions all at the line. Two cautions. Most
champions are not at 0.25: the 173 have a mean of 19.9 wins (0.133) and a standard deviation of 13.1, so a null at the
pooled rate gives an expected maximum near 32, and the null at 0.25 is the generous one. And the next seven teams, at
44 to 50, sit about where the all-at-0.25 maximum sits, which is what a population with a real upper tail of 64-game
policies looks like.

**(c) How far the estimate should shrink (model-based).** Fit a beta-binomial model to the 173 win counts (each
champion's true rate drawn from a beta distribution, wins binomial in 150 games; maximum likelihood gives a beta with
parameters 1.31 and 8.77, mean 0.130, standard deviation 0.101). Then the champion's posterior mean is **0.40** from its
63 of 150 alone (95 percent credible interval 0.33 to 0.48), and **0.36** (0.30 to 0.42) when its own 20 of 75 on the
legacy bank is added. The legacy games were not used to pick it, so they carry no selection. Simulating the whole
selection under the fitted prior gives an average over-statement of the top champion's rate of about 0.025. The model
treats the 173 champions as independent draws from one beta distribution, which they are not (they share training
seeds and recipes, EXP7D_PRERUN_CHECK.md section 2), and the beta shape is an assumption in the tail that matters. It
is used here to choose a sample size and an expected value, not to correct anything in a verdict.

**(d) Consistency with the champion's own earlier figure.** 20 of 75 on the legacy bank is 0.267. If its true team rate
were 0.36, 20 or fewer of 75 would occur with probability 0.057; at 0.40, 0.011; at 0.30, 0.31; at 0.25, 0.69. The two
measurements agree with a true rate between about 0.28 and 0.38 and sit uneasily with 0.42 or more.

**Planning range.** The true team rate is plausibly 0.30 to 0.42, with 0.34 to 0.36 the central guess. The design is
sized for 0.34 and must still give a clean answer at 0.30.

## 3. The question and the single claim

**Claim (single, pre-registered).** On a fresh bank of 1,500 games the six-copy team capture rate of
`decay_slow_s22/ppo` exceeds 0.25 by at least the practical margin M = 0.05, as in the 7D test C2 (M_team).

This is one test of one policy. It gives no verdict on RQ-059 as a question about methods, and none on H-082 beyond the
named file. Whether this team also beats its own earlier measurement is a description, not a test.

**Reference rate and threshold.** Reference 0.25 (6/24, the erratum line, `docs/results/ERRATUM_2026-12.md`).
Practical margin M = 0.05, so the practical threshold is 0.30. The 7D first Holm step of 59 of 150 (0.393) belongs to a
family of 346 tests and does not apply to a single test; it is not used here.

## 4. Design

**Fresh panel.** A new tournament seed bank, `confirmatory_T4`, category `confirmatory_test`, declared and saved before
any game: 1,500 seeds drawn by P8's `draw_bank` from a range clear of every registered bank (proposal: 20,000,000 to
30,000,000, above the validation and confirmation banks' envelopes in `hunger_games/research/seeds.py` on the
`dev-0.13.0` branch), by a generator seeded with the date of the decision, with `check_disjoint` run against
`legacy_tournament_50000`, `confirmatory_T2_60000`, `robustness_T3`, `validation_90000`, `retention_91000`,
`confirmation_190000` and `criterion_confirmation_900000`. Nothing about any champion is used in the draw. The bank is
used for this evaluation only and its status goes to `used` in the results commit. The robustness bank
`robustness_T3` is left for 7E, which the seeds module reserves it for.

**Why fresh seeds are needed and sufficient.** The champion plays greedy, so a game is a deterministic function of the
seed and the file. Replaying the T2 seeds can only return 63 again. A new bank is the only way to get a new measurement,
and a bank that was never used to pick this champion has no selection in it, so the fresh rate is an unbiased estimate
of the team rate on this field and this arena distribution. That removes the need to correct the interval: the
winner's-curse correction of section 2 plays no part in the decision. (The 1,500 games are 1,500 arenas, not 1,500
independent champions; the claim is about this champion only.)

**Games and field.** The `team` structure of `experiments/cross_tournament.py` on the `dev-0.13.0` branch (commit
557eae6 or a later commit that passes 7D's gates, with the golden baseline unchanged): six copies of the champion among 18
voting brains at default genes, `voters_default`, 24 tributes, greedy, six workers. 1,500 games. In the same manifest, as
a descriptive secondary with no verdict: the `solo` structure on the same seeds, 1,500 games (chance 1/24).

**Gate 0, replay.** Before the fresh games, play the first 150 T2 seeds, 60000 to 60149, with the same file on the
launch commit. It must return 63 of 150 exactly, and the solo replay 27 of 150. If either differs the launch code is not
the 7D code in a way that matters, the run stops and the difference is reported, and no fresh game is played until it is
explained. Cost: about 8 seconds of team play and 7 seconds of solo.

**Optional secondary, a measured winner's curse.** Play the other seven teams of section 1 (all at 44 to 50 on T2) on the
same fresh bank, 1,500 team games each. Their mean fresh rate against their mean T2 rate (46.6 of 150, 0.311) is a
direct, model-free measurement of regression to the mean for the top of this family. It is descriptive: eight champions
from overlapping lineages are not a sample of anything. It is listed with its own cost in section 7 and is run only if
the owner approves it in the same authorisation.

## 5. Precision and power

Exact Clopper-Pearson intervals for a binomial rate, computed for this page. Half-width at an observed 0.36:

| Games | Half-width of the 95 percent interval | Wins needed for L > 0.25 | Wins needed for category 1 (rate at least 0.30 and L > 0.25) | Wins needed for L at least 0.30 |
| --- | --- | --- | --- | --- |
| 300 | 0.056 | 91 | 91 | 107 |
| 600 | 0.039 | 172 | 180 | 203 |
| 1,000 | 0.030 | 278 | 300 | 330 |
| **1,500** | **0.025** | **409** | **450** | **486** |
| 2,000 | 0.021 | 539 | 600 | 641 |

Probability, at 1,500 games, of each reading for a few true rates:

| True team rate | L > 0.25 | Category 1 (E at least 0.05, L > 0.25) | L at least 0.30 |
| --- | --- | --- | --- |
| 0.25 | 0.024 | 0.000 | 0.000 |
| 0.30 | 0.991 | 0.487 | 0.023 |
| 0.34 | 1.000 | 0.999 | 0.910 |
| 0.36 | 1.000 | 1.000 | 0.998 |
| 0.40 | 1.000 | 1.000 | 1.000 |

Reading: 1,500 games separate a team at 0.34 or above from the 0.30 threshold with probability at least 0.999 for
category 1, and a team on the line is declared above it 2.4 percent of the time (the exact one-sided level of an
interval at 95 percent two-sided). A team whose true rate is exactly 0.30 lands in category 1 about half the time by
construction; that is the cost of a rule with a margin, and the result would then read as "just at the threshold", which
the interval states. 600 games would also answer the question at the planning value (category 1 at 0.34 with probability
0.98) but with a half-width of 0.039; the games cost about a minute, so the larger panel is chosen.

## 6. Pre-registered decision rule

Let X be wins of 1,500 team games on `confirmatory_T4`, E = X/1,500 - 0.25, (L, U) the exact 95 percent
Clopper-Pearson interval for X/1,500, M = 0.05. One test, so no multiplicity correction (p_H = p, one-sided
exact binomial against 0.25). Categories are those of EXP6D_STATS_REVIEW.md section 7, with the rule on the rate scale:

| Category | Rule | Reading for this policy |
| --- | --- | --- |
| 1 | L > 0.25 and E >= 0.05 (X >= 450); sub-label "meaningful at the lower bound" when L >= 0.30 (X >= 486) | confirmed: the named team captures at least 5 points above the line |
| 2 | L > 0.25 and U < 0.30 | a real advantage, smaller than the margin |
| 3 | U < 0.25 | the team is below the line |
| 4a | L <= 0.25 and U >= 0.30 | inconclusive |
| 4b | L > 0.25 and E < 0.05 <= U | above the line; a meaningful size neither shown nor excluded |
| 4c | L <= 0.25 <= U, U < 0.30 and L <= 0.20 | no meaningful advantage; harm not excluded |
| 5 | L > 0.20, L <= 0.25 <= U and U < 0.30 | equivalent to within the margin, no detectable advantage |

Statements fixed in advance:

1. The headline is the category. A category 1 result is reported as "confirmed for this one policy on a fresh bank" with
   the rate and interval, never as "the training method works". Categories 4a to 5 are reported as "not confirmed at
   this size"; 4a is not evidence against the team.
2. The estimate reported is the fresh rate alone, with its interval. It is not pooled with the 63 of 150 (selected) and
   not averaged with the legacy 20 of 75. A pooled figure with the legacy games, if wanted, is labelled exploratory and
   follows section 2(c).
3. A fresh rate under 0.36 is the expected outcome under the model of section 2 and is not a failure; the pre-set
   failure is a category outside 1 and 2.
4. If the replay gate fails, the verdict is "not run".
5. The solo structure and the optional top-seven panel carry no verdict and no test.

## 7. Cost in machine-hours

Rates measured in 7D on a free machine at six workers (EXP7D_RESULTS.md section 0): team 18.7 games a second, solo 22.6.

| Block | Games | Seconds | Hours |
| --- | --- | --- | --- |
| Gate 0 replay (team 150, solo 150) | 300 | 15 | 0.004 |
| Primary: team, 1,500 | 1,500 | 80 | 0.022 |
| Secondary: solo, 1,500 | 1,500 | 66 | 0.018 |
| Optional: seven neighbouring teams, 1,500 each | 10,500 | 561 | 0.156 |
| **Primary, secondary and gate** | 3,300 | about 160 | **0.04** |
| **With the optional panel** | 13,800 | about 720 | **0.20** |

Every run is followed by a 210 s cooldown. Counting each block above as one run, the primary, secondary and gate blocks are 3 runs, so 3 x 210 s = 630 s = 0.175 h; with the optional panel (seven more blocks) it is 10 runs, 10 x 210 s = 2,100 s = 0.583 h. Add start-up, hash checks of the manifest, the bank draw and writing the tables: a few minutes. **Elapsed cost: 0.25 + 0.583 = about 0.83 machine-hours with the optional panel, and 0.1 + 0.175 = about 0.28 h without it** (the 0.1 h for play and start-up without the panel is an estimate, not derived above) (play plus start-up, then cooldowns). 6F stage 2 has finished, so there is no overlap to avoid; the run still waits for its own independent review. Prerequisite: the `dev-0.13.0` branch tooling (P2, P8, P3) on whatever
checkout runs it; that branch is not merged to main (see EXP7_READINESS.md).

## 8. What this does and does not test

It tests whether **one trained policy**, one file with the hash in section 1, is above 0.25 as a six-copy team by at
least 0.05 on fresh arenas against the default voting field. It does not test:

- a training-algorithm effect. The file is one cold PPO run at one seed under one schedule. Setting-level claims about
  the lesson schedule belong to 6D and 6F, which use eight seeds a cell, and to 7A to 7C;
- a field other than 18 default voters;
- the other champions. 7D's own 20 teams observed above the line, 85 expected at chance, are not re-tested here;
- solo competence, which is a different measure (this team's solo rate is 0.180, in the middle of the top of the family);
- the mechanism: whether six copies of this policy do well because of what each does alone or because of how they play
  together is a question for the individual-against-population design (EXP7_READINESS.md section 2).

A category 1 result would move RQ-059's "supported for the named champion only" (EXP7D_RESULTS.md section 6) from one
bank to two, the first of which selected it. A category 4a or lower result would leave RQ-059 where F-063 had it, with
7D's single observation recorded as probably inflated.

## 9. Proposed registry changes (nothing here edits a registry)

- **New experiment entry, EXP-7D-CONF.** Name: fresh-panel confirmation of `decay_slow_s22/ppo`; status `designed`;
  charged to work package W03 of ROADMAP_JUNE_2027.md; seed bank `confirmatory_T4` (to be registered).
- **RQ-059 evidence line** after the run: the fresh rate and category, worded as one policy.
- **H-082** carries the qualifier "named champion only" whichever way the result falls.
- **Seed bank** `confirmatory_T4`: category `confirmatory_test`, status `fresh` until used.
- **Not proposed:** a new finding before the run. If it runs, the finding follows the reporting standard, with the
  experimental unit (one policy; 1,500 games), the reference and threshold, method, evidence class `confirmatory,
  single policy`, and the statement of section 8.

## 10. Approval needed

1. Independent review of this design (the launch gate under the standing mandate); expected cost about 0.28 h, or 0.83 h with the optional panel, cooldowns included.
2. Whether to include the optional seven-champion panel (0.16 h).
3. The bank's range and size (proposal in section 4), or the owner's own.
4. (Removed: stage 2 has finished, so no window is needed.)
5. Which checkout runs the 0.13.0 branch tooling.

Independent review of this design before the bank is drawn is expected, as for 7D, and has not been done.
