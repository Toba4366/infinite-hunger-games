# Research-wide statistical audit of FINDINGS.md F-001 to F-078

Evidence grade: methodology audit (proposals). Nothing here has been applied to FINDINGS.md, to any results page
or to the README; every regrade and every text in sections 2 and 6 is a proposal for the owner, to be applied by the
knowledge-management agent after review. Date: 2026-12-11. Mandate: RESEARCH_DECISIONS.md, 2026-12-11, item 5
("TD-036 becomes a research-wide statistical audit by an independent methodology agent, classifying every finding").

Who did what. Five auditors took disjoint ranges (A: F-001 to F-016; B: F-017 to F-032; C: F-033 to F-048;
D: F-049 to F-064; E: F-065 to F-078) and returned structured results; none wrote the findings it audited. This page
synthesises them. Auditor E's structured return reached the synthesiser only through F-065 and the first half of
F-066; its scripts (`the session scratchpad` and
`audit_6a.py`) were rerun read-only by the synthesiser to recover its numbers, and the entries for F-066 to F-078
in sections 2 and 6 are the synthesiser's reconstruction from that output, marked as such. Auditor E's narrative
issues, classifications and data limits for those thirteen findings were not received. Experiment 6B was running
throughout; nothing was trained, benchmarked or tested, no run folder was modified and no git state changed.

Critic's review: section 8 (2026-12-11) recomputes 24 of the statistics below, confirms 20, and corrects two numbers
(F-046's Mann-Whitney p, F-069's median phi), one label (F-038's quadratic), one power figure (F-076) and four
classifications (F-004, F-016, F-045, F-056). The corrections of 8.2 and 8.3 were carried into sections 2 to 6 on
2026-12-11 by the editor; each carried correction is marked "(corrected per 8.3 item N)" where it stands, section 8
is left as the critic wrote it, and section 9 records the status.

## 1. The brief and the method

The owner's list (RESEARCH_DECISIONS.md 2026-12-11, item 5, with items 4 and 6 for the chance lines): classify
every finding as unchanged, strengthened, weakened, regraded, retracted, requires additional data, requires
replication or insufficient data; put the run-level reanalysis beside the published figure; distinguish what was
observed above chance from what is statistically supported above chance; derive chance lines from the
configuration, not from the pages.

The unit principle (RESEARCH_CHARTER.md, Standards; EXP6_DESIGN.md 1.2). The experimental unit is one training
run: one seed, one trainer, one ladder, one champion, one deterministic 75-game tournament. The 75 games measure
*evaluation uncertainty*, the spread a fixed policy shows across the shared seed panel 50000 to 50074. The variation
between independently trained policies is *training-run uncertainty*. Three hundred games pooled from four
champions are therefore 300 looks at four policies, not 300 training replications, and a pooled binomial or Fisher
test is anti-conservative exactly when the four champions differ by more than binomial sampling allows
(overdispersion, measured as phi = Pearson chi-square / df against 75 p (1 - p)). The within-run information is not
thrown away: it is kept through run-level tests with the champion as the unit (one-sample, paired and Welch t,
exact sign-flip permutation, Wilcoxon, Mann-Whitney, with the exact floor stated: 0.125 at four pairs, 0.0625 at
five), through dispersion-corrected pooled tests (quasi-binomial, effective-sample-size exact binomial,
beta-binomial likelihood ratio), and through hierarchical readings where repeated measurements nest in learners
(cluster bootstrap, learner-level shares). Where a finding has one run per cell, no between-run test exists, none
was manufactured, and the finding is classified by its unit rather than by its p-value. The worked example of the
method is `analyses/RETRO_RUN_LEVEL_TESTS.md` (sections 0 and 5), whose figures for F-018, F-047, F-060 and F-063
auditors B, C and D cited or independently reproduced rather than re-derived.

Chance lines, by the code (designs/ERRATUM_POPULATION_CHANCE.md section 2): solo tournament 1 in 24 (3.125 of 75);
six-copy population tournament 6/24 = 0.25 (18.75 of 75), for every experiment-1-to-4 tournament and every
experiment-5 population column (each run's `config.json` has `tournament_learners` 6 and `num_players` 24); the
documented 0.207 = 6/29 is the line of the six-copy beat-23 *lesson* only (29 tributes). Every auditor applied these
three lines, and where a page used 0.207 for a tournament the audit says so.

Other recurring checks: reproduction of every published Fisher, binomial and Wilson figure before correcting it;
multiple-comparison adjustments (Holm, Bonferroni, Sidak) over the tests actually made on a page; the
winner's-curse arithmetic for a selected maximum; the luck arithmetic of sequential criteria; the residual
autocorrelation of learning-curve slope fits; power for one-run-per-arm nulls; and the unit of behaviour shares
(decisions cluster within replayed games; intervals computed as if independent are labelled optimistic).

Vocabulary mapping. The auditors used "insufficient data to reanalyse"; this page writes it as "insufficient
data". No auditor used "retracted" or "requires additional data": where an auditor recommended withdrawing a claim
(F-014's claim 5 of docs/results/full_methods/README.md; F-008's README row 1) the finding is classified as the
auditor classified it and the recommendation is recorded in the table.

## 2. Every finding, classified

Columns: classification; the main issue; the reanalysis in one line with its n and unit; the proposed grade. Source
scripts: A `the session scratchpad` (output `audit_output.md`);
B `audit_B/audit_b.py` (`audit_b_output.txt`); C `audit_C/reanalysis.py` (`reanalysis_output.txt`);
D `audit_D/reanalyse.py` (`reanalyse_output.txt`); E `audit_E/audit_small.py` and `audit_6a.py`
(`audit_small_output.txt`, `audit_6a_output.txt`, rerun by the synthesiser). "n" is the number of independently
trained policies unless stated. "Floor" is the smallest p an exact permutation can reach at that n.

Tally: unchanged 30; strengthened 5; weakened 15; regraded 8; requires replication 16; insufficient data 4;
retracted 0; requires additional data 0. Total 78. (Corrected per 8.3 item 10 from 28 / 5 / 18 / 9 / 14 / 4: F-016
regraded to unchanged, F-056 weakened to unchanged, F-004 and F-045 weakened to requires replication.) Every
"requires replication" row names its replication cost from section 4 or says "unmeasured".

### Domain A. Comparative learning algorithms (auditor A, F-001 to F-010)

| id | classification | main issue | reanalysis (n, unit) | proposed grade |
| --- | --- | --- | --- | --- |
| F-001 | requires replication | Fisher on 75 games of one policy a side; both warm teams under the 0.25 six-copy line (p 0.14, 0.42) | p 0.0001 and 0.003 reproduced; quasi-binomial at borrowed phi 1.74 to 2.84 (anchors from experiment 5/5b under the 0.10 rules, section 7 auditor A; they bound, they do not measure) gives 0.004 to 0.025 and 0.019 to 0.066; n = 1 run per arm per experiment, no run-level test possible | preliminary (unchanged grade; text qualified; replication at two or more seeds before "supported"); replication cost: unmeasured (section 4 does not cost the seed-0 six-copy cells; the question is re-asked under the 0.11 rules by experiments 6 and 7) |
| F-002 | unchanged | "strongest" is the maximum of 16 single-run champions (winner's curse) | P(best of 16 reaches 22 of 75) 0.04 if all at 0.16, 0.43 at 0.20; 22 of 75 against 0.25 p 0.42; 22 against 13 (same seeds) p 0.12; n = 16 single runs | preliminary |
| F-003 | unchanged | one run per variant (sweep's 14 variants are 10 distinct runs); trends.csv slope p-values are OLS on autocorrelated series | entropy 2.69 to 2.41 reproduced from the learning rows (last-100 mean 2.44 against ln 16 = 2.77); n = 1 per variant | preliminary |
| F-004 | requires replication (corrected per 8.3 item 10; was weakened) | one run a side, so no run-level test exists; the one significant cell is confounded with settings (already in the published Limitations); the 0.10-rule frontier count (warm PPO out-won cold PPO in 7 of 11 settings pooled at four seeds) is cross-regime context, not grounds for weakening: FINDINGS.md's preamble says counts across the two rule regimes are not comparable, and the audit reads the same kind of evidence as "cross-regime non-replication, stated as such" for F-040 and F-048 | Fisher 0.44, 0.009, 1.0 reproduced (three seed-0 cells, +3, +10, -1; n = 1 run a side); cold PPO 12 of 75 under 0.25 (p 0.08); frontier pooled counts from docs/results/frontier/pooled_tests.csv recorded as context | preliminary (unchanged grade), retitled and scoped to the tuned cold settings and the 0.7/0.8 rules; replication cost: unmeasured (section 4 does not cost the seed-0 six-copy cells) |
| F-005 | unchanged | none (deterministic count) | counts reproduced from both results.csv; ordering holds at both code versions | supported (or confirmed as a design fact) |
| F-006 | weakened | "at every setting" false on the finding's own numbers (REINFORCE's slope exceeds PPO's at lr 3e-3 and 1e-2); five sweep runs share seed 0 | paired PPO minus REINFORCE survival-slope diffs +22.0, +11.9, +16.6, -1.9, -3.3 (sign-flip p 0.25); levels p 0.125; batch block PPO ahead on lessons 5 of 5 cells, wins 4 of 5 (floor 0.125); n = 5 settings at seed 0, 5 cells at seed 16 | supported for the direction, retitled; magnitude single-run |
| F-007 | unchanged | n = 1 per arm; both GA teams far below 0.25 | p 0.50 and 1.0 reproduced; 0 and 2 of 75 against 0.25 p < 1e-4 | unsupported |
| F-008 | unchanged | the experiment-5 comparisons cited are pooled; the teacher deficit rests on one seed | imitation teams 10, 16, 13, 15 of 75 against 18.75: t -3.97, 3 df, p 0.029; learners against the control at the run level paired p 0.06 to 0.19 (n = 4 seeds); 12 of 75 against 0.25 p 0.082 | unsupported; README row 1 to be withdrawn or marked |
| F-009 | unchanged | speed ratio of two medians of three repetitions without an interval | 5.16 / 1.65 = 3.13, min-max bounds 2.4 to 4.0; exactness is a deterministic replay (n = 3 repetitions per cell) | confirmed for exactness, supported for the speed figure |
| F-010 | unchanged | one seed; five cells differ in batch, not seed | 0 of 375 pooled against 1 in 24 p 1e-7 but all at seed 16; against cold PPO (0, 2, 1, 6, 8) sign-flip at the floor 0.125; n = 5 cells | preliminary |

### Domain B. Reinforcement-learning optimisation (auditors A and B, F-011 to F-019, F-078)

| id | classification | main issue | reanalysis (n, unit) | proposed grade |
| --- | --- | --- | --- | --- |
| F-011 | strengthened | "slope +0.06 per 100, p 2e-288" is an OLS fit with lag-1 residual autocorrelation 0.90 (effective n about 63 of 1,150); the Limitation "all cells seed 0" is out of date | entropy rose from the first iteration to the final 200-iteration window in 56 of 56 warm PPO runs (8 seed-0 runs in docs/results plus 48 experiment-5/5b runs at seeds 16, 19, 20, 21, 22 under results/), sign test p 3e-17; n = 56 runs, six seeds | confirmed |
| F-012 | unchanged | dose-response over five one-seed cells; sweep tournament evidence nil | Spearman rho of wins on batch 0.90, p 0.037 (n = 5 cells at seed 16; exact minimum 0.017); lessons strictly monotone; sweep 4 against 0 Fisher p 0.12; batch64 against the 44 frontier cold runs Welch p 0.026, Mann-Whitney p 0.005 (RETRO section 1, crosses the rule change) | supported for the direction, preliminary for the magnitude and for "strongest" |
| F-013 | requires replication | one run per setting at seed 0 (sweep) and seed 16 (six-variant cell) | Fisher 4 against 0 p 0.12; endpoint contrasts reproduced (PPO entropy 1.63 against 2.09; survival 197 against 184); lr 1e-2 "poor policy" holds for PPO, not shown for REINFORCE (129 against 132); n = 1 per setting | preliminary; replication cost (section 4): 10 cells, about 20 h, with F-012 at 64 games against the existing S1 controls |
| F-014 | weakened | no dispersion statistic was ever computed; the available one does not favour PPO | sd of training score over the final 200 iterations of experiment 1: cold PPO 0.44, warm PPO 0.54, cold REINFORCE 0.45, GA and NEAT 0.06; n = 1 run per method | unsupported; recommend withdrawing claim 5 of docs/results/full_methods/README.md or restating as "PPO reached the highest training score" |
| F-015 | requires replication | checkpoint selection (best of 1,150 validation scores against best of 80) is confounded with fine-tuning length | Fisher 13 against 2 p 0.0049; both below 0.25; n = 1 trajectory read at two lengths | preliminary, type speculation; replication cost: no training (section 4's second cheaper item, re-rank the saved checkpoint histories by stage); hours unmeasured |
| F-016 | unchanged (text qualified; corrected per 8.3 item 10; was regraded) | pooled 150-game Fisher rests on 2 runs a side; phi 3.9 at 0.98 on 1 df, so the two runs differ by more than binomial sampling allows and the pooled p-values are game-level (corrected per 8.3 item 5); 28 uncorrected contrasts with a post-hoc cut | both seeds agree in direction at every long discount (17 against 4 and 7 at seed 0; 8 against 3 and 2 at seed 1), which is the rubric's route to "supported" at two seeds and the reading auditor C applied to F-038 on the same file; run-level trend of wins over 16 runs Spearman rho -0.34, p 0.19 (seed-blocked permutation 0.18; slope on log half-life -0.92 wins, CI -2.5 to +0.7); Welch 2+2 p 0.29 sits at a floor of 0.33 that no data can pass, so it is not evidence against the finding; additional support at the run level, not grounds for a regrade: criterion 4 of 6 runs at 0.98 and below against 1 of 10 above (Fisher p 0.036, post hoc), need-death share rho 0.62, p 0.010 (n = 16 runs) | supported (unchanged grade, for the direction); pooled p-values labelled game-level; "0.98 and 0.995 indistinguishable" kept; owner's alternative (8.2 item 1): require a run-level test at two seeds, in which case F-016 and F-038 fall to preliminary together |
| F-017 | requires replication | one run per cell at seed 16; the 812-update pass did not recur at the same seed under 0.11.1 | Spearman of ladder rank on log2 batch rho 0.97, exact p 0.033; wins rho 0.90, p 0.083 (n = 5 cells); criterion met in 3 of the 5 64-game cold PPO runs the program holds (812, 1,808, 2,836), two censored | preliminary; replication cost: unmeasured (not costed in section 4; 6E supplies the run-level test, section 5) |
| F-018 | weakened (not re-audited; RETRO sections 1 and 5) | "p 0.0011 against the control" and "p 0.001 against 0.072" are game-level | run level: against the control paired t p 0.019, Welch 0.026, Mann-Whitney 0.057 (4+4); against 0.072 t p 0.089; against the 44 frontier cold runs Mann-Whitney p 0.005 | supported for "best cold setting at four seeds" (RETRO section 5 text) |
| F-019 | unchanged | two nulls (1 in 24 at the fixed 8 of 60; 0.072 at the rising bars) mixed in one sentence; per-batch counts not in committed ledgers | ledgers verified (17 and 20 attempts, 0 confirmed, exit 0.200 and 0.133 against bar 0.233); bars 11, 12, 13 of 60 at null 0.072 reproduced; tournaments 11 and 9 of 75 against 0.072 one-sided p 0.018, 0.089 (n = 2 learners) | supported |
| F-078 | unchanged (synthesiser's reconstruction from auditor E's script) | none that changes the verdict; sensitivity: the strong arm's deficit is carried by seed 21 | k_strong 8, 10, 2, 0, 7 against control 11, 9, 5, 12, 4: diff -2.8, Welch p 0.291, 95% CI -8.52 to +2.92, Holm 0.581, sign-flip 0.50 (floor 0.0625), Mann-Whitney 0.31, Hedges g -0.65, arm phi 3.55 (4 df), leave-one-seed-out diff -0.5 (p 0.84) without seed 21; k_mild 5, 12, 11, 11, 11: +1.8, CI -2.93 to +6.53, Holm 0.581, sign-flip 0.56, phi 0.92 (4 df); control phi 1.74 (4 df; corrected per 8.3 item 5); detectable at 80% power 7.2 wins; ladder: strong entered beat 23 in 1 of 5 against 5 of 5 (Fisher p 0.048, log-rank 0.043), forced hunt 1 passive 4 of 5 against 0 (p 0.048); n = 5 runs per arm | supported as a screening null (unchanged); the fail-rule reading (interval entirely below +5) reproduces for k_strong and not for k_mild |

### Domain C. Curriculum learning and scaffolding (auditors B and C, F-020 to F-035, F-076)

| id | classification | main issue | reanalysis (n, unit) | proposed grade |
| --- | --- | --- | --- | --- |
| F-020 | weakened | the 0.25 six-copy line is absent: every "graduate" team is under it | 7 of 75 P(X <= 7 \| 0.25) 0.0005; 12 of 75 0.043; experiment 1's 0 of 75 4e-10; Fisher 7 against 0 p 0.0135, 12 against 2 p 0.0092 reproduced; cold REINFORCE's generalise win rate under about 0.12 against the lesson's 0.207 (zero passes in about 700 windows); n = 1 per learner | preliminary |
| F-021 | regraded | every cell is seed 0; the rubric's "several cells that share one training seed" is preliminary | descriptive figures confirmed (criterion 52 and 1,761; generalise at 45 and 912); 45 against 32 iterations is two single runs with no variance estimate (PPO's time to criterion spans 381 to 2,704 across horizon cells) | preliminary (from supported) |
| F-022 | strengthened | the arithmetic that makes it a design fact was absent; CHANGELOG citation drifted (line 717, not 491) | per-window pass probability at 5 of 10: 0.038 at 0.207, 0.078 at 0.25, 0.249 at 0.35, 0.623 at 0.5; expected windows to first pass 27, 13, 4 | confirmed (design fact with the arithmetic) |
| F-023 | unchanged | none of substance; the 0.49 is from learning rows, not a committed CSV | 1/6 = 0.167 against a bar of 0.5 verified; ladder table consistent with results.csv | confirmed |
| F-024 | regraded | "every reinforcement learner reaches the field" is true only by counting forced promotions | docs/results/horizon/cells.csv: cold PPO forced on neither hunting lesson in 16 of 16 cells (seeds 0 and 1); cold REINFORCE forced on hunt 1 passive 3 of 16 (all seed 0) and in growth_fixed; side observation: 16 cold PPO teams average 12.6 of 75 under the 0.25 line (t p 0.0006, two seeds) | split: supported (cold PPO earned both hunt lessons, two seeds, six-copy regime); preliminary (every learner, by patience); confirmed (patience bound, design fact) |
| F-025 | weakened | 17 of 75 is at the 0.25 line, not a gain above it; one of eight uncorrected tests | Fisher 17 against 7 p 0.043 reproduced (x 8 = 0.34); 17 of 75 against 0.25 P(<=) 0.38, P(>=) 0.72; 7 of 75 below (0.0005); n = 1 | preliminary; behaviour count (0 attacks in 47,869 decisions) kept |
| F-026 | requires replication | one pair at seed 0; both 8 of 75 under 0.25 | P(X <= 8 \| 0.25) 0.0016 for both; the 491-iteration saving is within PPO's 381 to 2,704 spread | preliminary; replication cost: unmeasured (section 4 does not cost the seed-0 six-copy cells) |
| F-027 | unchanged | an expectation (8.0) reported without the range of the realised count | recomputed exactly from 88 ledgers: 9,502 windows, 362 batches, 8.01 expected (beat 1 5.74, beat 3 1.29, beat 7 0.69, beat 11 0.24, beat 23 0.05; survival and hunting 0.000); realised count 95% range 3 to 14 (0.8 to 3.9 per hundred); P(under one per hundred) 0.04 | supported |
| F-028 | weakened | by count the cold learner's most-forced lesson is hunt 1 passive (32 of 44), not beat 1 (22 of 44); the seed is the replication unit | warm minus cold forced at beat 3 +5, +5, +5, +2 of 11 per seed (paired t p 0.011, floor 0.125); cold minus warm at beat 1 +4, +2, -1, +4 (p 0.15, reversed at seed 20); all counts reproduced from cells_frontier.csv (n = 4 seeds) | supported (warm beat-3 wall; cold hunt-1-passive count), preliminary (cold beat 1 against warm); retitled |
| F-029 | unchanged | selected heterogeneous sample of four passers; "one in nine" is 0.111 where 36 of 300 is 0.12 | run level mean 9.0 of 75, sd 2.58, t against 3.125 p 0.020 (3 df), 95% interval 4.9 to 13.1; pooled Wilson 0.088 to 0.162; phi 0.84 (3 df; corrected per 8.3 item 5); the 6-of-75 passer alone p 0.093 (n = 4 passers; seeds per the run folders: three of the four cells CSVs carry no seed column, so auditor B's "three seeds" is unverified from committed data; corrected per 8.3 item 9) | supported ("about one in eight") |
| F-030 | requires replication | one seed, three distinct runs; the 0.55 pass is a luck leak by construction | 7 against 3 of 75 Fisher p 0.33; 7 of 75 one-sided p 0.037 against 1 in 24; gate arithmetic verified (1.8 expected lucky passes over seven attempts; passing batch p 0.12 against one half) | preliminary; replication cost: unmeasured (not costed in section 4) |
| F-031 | strengthened | 498 checkpoints nest in 88 learners; no cluster interval; the "at the level of the bars" reading had no arithmetic | learner-level slip share mean 0.676, sd 0.118, t interval 0.651 to 0.701; cluster bootstrap on the pooled share 0.666 to 0.711 (design effect about 1.0); by seed 0.667 to 0.703; implied true rates near 0.66 (beat 1, bar 0.733), 0.41 (hunt 1 passive, bar 0.44), 0.53 (beat 3, bar 0.467); n = 88 learners | supported |
| F-032 | strengthened | the panel's resolution argument lacked its arithmetic | a learner exactly at a 0.6 bar reads below it on 32% of five-game panels, at 0.5 on 50%; the collapses caught are single runs at seed 0 | supported (design fact illustrated by one run) |
| F-033 | requires replication | one run per size; fine-tune size confounded with the imitation copy's size; three uncorrected size pairs | Fisher 22 against 11 p 0.048 (Holm 0.14), 22 against 18 p 0.58; 22 and 18 of 75 at the 0.25 line, 11 below (P 0.022); n = 1 per size | preliminary; replication cost (section 4): 12 short cells with F-054 and F-055, hours unmeasured |
| F-034 | weakened | 219/100 is untraceable (TD-049) and counts the default cell seven times (12 duplicate passes); the two regimes differ in bars, batch, copies, budget and learner mix | 118 learners and 4 passes reproduced from the 0.10.3 cells CSVs; experiment-4 cells CSVs hold 172 RL rows with 71 passes; no inferential test is appropriate across regimes | split: supported (0.10 side), preliminary (pre-0.10 count and the inference) |
| F-035 | insufficient data | no rotate-off arm exists | none possible | unsupported (unchanged) |
| F-076 | weakened (synthesiser's reconstruction from auditor E's script) | "matched" is absence of evidence at power 0.27 to 0.42, by direction; both teams under the 0.25 line | Fisher 10 against 12 of 75 p 0.818; Newcombe difference -0.027 (-0.142 to +0.089; -10.7 to +6.7 wins); 10 of 75 against 0.25 P(<=) 0.010, 12 of 75 0.043; power 0.27 to detect a 7.5-win increase from 12 of 75 (to 19.5), 0.42 to detect a 7.5-win decrease (to 4.5), 4,000 draws each (corrected per 8.3 item 4); n = 1 per champion | preliminary; reword "matched" as "could not be distinguished from" |

### Domain D. Reward design (auditor C, F-036 to F-048, plus F-053 by auditor D)

| id | classification | main issue | reanalysis (n, unit) | proposed grade |
| --- | --- | --- | --- | --- |
| F-036 | weakened | "18 to 41 points for every learner" is the within-run rise, not the shaped-against-sparse difference; cold PPO reached 0.78 without the term | shaped minus far-sighted end-of-lesson survival +22, -3, +17, +33 (docs/results/rewards_farsighted/paper.md 3.3); Fisher 15 against 2 p 0.0013; 15 of 75 below 0.25 (P(>=) 0.87) and not above imitation (p 0.67); seed-16 rerun under 0.10 rules 0 of 75; n = 1 per block | preliminary |
| F-037 | insufficient data | one run per arm, confounded with the lesson change | Fisher 12 against 22 p 0.078; 12 of 75 below 0.25 (P 0.043) where 22 is at it | unsupported (unchanged) |
| F-038 | weakened | pooled 300-game Fisher over 2 runs a side; the peak among eight discounts was chosen post hoc and carried into every later sweep | per-seed cold PPO wins from docs/results/horizon/cells.csv; long (0.995, 0.9975: 22, 15, 18, 22) against short (0.95 to 0.98: 9, 9, 7, 6, 8, 6) Welch t 6.56, p 0.004, Mann-Whitney p 0.0095 (4 against 6, the floor); wins depend on the discount (two-term model of wins on log(1 - g) and its square against a constant, F(2, 13) 4.97, p 0.025), but the curvature that makes it a hump is not itself significant at 16 runs (square term t -1.72, p 0.11); fitted peak 0.9968 (corrected per 8.3 item 3); long-horizon rates at the 0.25 line, default far below (P 1e-6); phi 9.1 at 0.99 on 1 df: the two runs differ by more than binomial sampling allows (corrected per 8.3 item 5) | supported (two seeds, same direction), scoped: the horizon brings cold PPO up to six-voter parity, not above it; falls to preliminary with F-016 only if the owner requires a run-level test at two seeds (8.2 item 1) |
| F-039 | regraded | the lambda-0.98 effect is one run (1 of 75 at seed 0, phi 13.7 on 1 df, so the two runs differ by more than binomial sampling allows, corrected per 8.3 item 5; the 37.3-hour cell under CPU contention); lambda 0.99 holds at the run level | lambda 0.99 (0, 2, 8, 1) below every paired lambda-0.95 run (22, 15, 11, 12): Welch p 0.009, Mann-Whitney p 0.029 (floor 4 against 4), sign-flip 0.125 (floor); lambda 0.98 diffs -21, 0, +6, +6, Welch p 0.65 | supported for lambda 0.99; unsupported for lambda 0.98 (stated without the evidence to bear it; preliminary if the owner reads the four pairs as mixed rather than null) (corrected per 8.3 item 8); retitled |
| F-040 | unchanged | the pooled 63 against 42 pools three configurations (phi 4.2 on 2 df, three configurations of one seed; corrected per 8.3 item 5); 29 of 75 is the maximum of 61 single-seed cells | run level 3 against 3 Welch p 0.27, Mann-Whitney 0.20; 29 of 75 against 0.25 p 0.006 uncorrected, Sidak over 61 cells 0.32; frontier population 0.093, 0.133, 0.080, 0.027 (mean 0.083, t against 0.25 p 0.005, n = 4) against the original 0.387 | contradicted (on the like-for-like population measure; cross-regime) |
| F-041 | requires replication | a one-run-per-arm null read as "no more wins" | pooled 29 against 28 p 1.0 with power 0.51 for a 15-point effect and 0.13 for six wins; all six cells at or under 0.25; frontier kill_k2 and kill_k3 cold kills 0.37 and 0.27 against 0.19 for the other 36 cold runs (Mann-Whitney 8 against 36 p 0.041, exploratory) | preliminary; replication cost: unmeasured (not costed in section 4) |
| F-042 | requires replication | draw shares are over 180 dependent copies; "drew more" and "did not miss it" are nulls without power | Fisher 5 against 21 p 0.0009; 5 of 75 against 0.25 P 4e-5; cold 22 against 18 p 0.58; draws 34 against 24 of 180 p 0.20 even if independent; n = 1 per bonus | preliminary; retitled; replication cost: unmeasured (not costed in section 4) |
| F-043 | requires replication | seven ablation tests against one shared baseline run; 7 and 8 of 75 under 0.25 | Holm over seven: smallest 0.19; Bonferroni over 21: 0.57; P(X <= 7) 0.0005, P(X <= 8) 0.0016 against 0.25 | preliminary; replication cost: unmeasured (not costed in section 4) |
| F-044 | requires replication | a null over four single cells and a step from one cell to one cell rest on the same evidence quality | warm REINFORCE's ten pairwise Fisher p 0.022 to 1.0 (two under 0.05, as chance expects); cold PPO kills 0.14 against 0.04 (about 25 against 7 of 180 copy-games, Poisson p 0.001 if independent); frontier no_damage cold kills 0.27, 0.44, 0.41, 0.13 against 0.19 (exploratory) | preliminary; replication cost: unmeasured (not costed in section 4) |
| F-045 | requires replication (corrected per 8.3 item 10; was weakened) | each pooled 300 is four survival-tick configurations of one seed, not replicates (phi 2.3 to 6.9 on 3 df, over configurations; corrected per 8.3 item 5), so the published pooled p-values are anti-conservative; a tick is a configuration, not a replicate, so no run-level test exists and a block analysis over ticks is descriptive, not inferential | descriptive table by tick (one seed; the paired t, Friedman and ANOVA below are over configuration cells and carry no inferential weight): warm REINFORCE w20 minus w5 -19, -7, -15, -6, fewer wins at the larger bonus in every tick (paired t p 0.033, Welch 0.022, Mann-Whitney 0.029 at the floor); cold PPO w10 minus w5 +15, +4, +8, -4, no consistent direction (Friedman p 0.78, ANOVA F(2,6) 0.94, p 0.44); cold rates 0.173, 0.250, 0.237 run from below 0.25 to it, warm 0.263, 0.177, 0.107 from it to below; n = 12 cells, one seed | preliminary (unchanged grade); pooled p-values labelled game-level and overdispersed; retitled: across four survival ticks at one seed the warm REINFORCE team won fewer games at the larger win bonus in every tick, and cold PPO showed no consistent direction; replication cost: unmeasured (not costed in section 4) |
| F-046 | strengthened | the pooled 0 of 600 understates run-level support; title overgeneralises past PPO; need_gain 0 confound | eight PPO runs each 0 of 75: 8.1e-12 under a per-run chance null; asymptotic Mann-Whitney with the tie correction against the other 80 frontier PPO runs p 1.5e-5, exact permutation p 4.7e-8 one-sided, 9.3e-8 two-sided (the eight potential runs are eight of the fourteen zeros among the 88 frontier PPO runs; corrected per 8.3 item 1); 8 of 8 below the paired control; experiment-4 warm REINFORCE under the term 26 against 21 (p 0.48, opposite direction, one run) | confirmed for PPO with need_gain 0; retitled and scoped |
| F-047 | weakened (confirms RETRO section 3) | Bonferroni applied at the game level; direction stands | run-level t against 3.125 two-sided p 0.037, 0.010, 0.067 (x 22 = 0.82, 0.23, 1.0); paired against the control p 0.102, 0.061, 0.195; phi 0.74, 0.26, 0.86 on 3 df (n = 4 per cell; corrected per 8.3 item 5) | supported for the direction and for "none beats the control"; retitled per RETRO section 5 |
| F-048 | unchanged | compares solo counts with the original six-copy count; the population column is the like-for-like measure | population 0.093, 0.133, 0.080, 0.027 (mean 0.083, every team under 0.25, t p 0.005) against 0.387; solo 0, 4, 1, 0 (pooled 5 of 300, P 0.013 below 1 in 24); paired 0.9975 minus 0.995 -10, -1, -1, -4 (floor 0.125); n = 4 | supported (cross-regime non-replication, stated as such) |
| F-053 | weakened | p 0.08 is against the documented 0.207; against the code's 0.25 the 21 of 75 is p 0.31 | one-sided binomial 21 of 75: 0.081 (0.207, reproduces the page), 0.314 (0.25), Wilson 0.19 to 0.39; solo 7 of 75 p 0.037 unadjusted among ten cells, Fisher against imitation's 4 p 0.53; n = 1 per cell | preliminary (unchanged grade; "0.28 of population games" at the line, not above it) |

### Domain E. Architecture, growth, generalisation, behaviour, evolution, infrastructure (auditors D and E, F-049 to F-075, F-077)

| id | classification | main issue | reanalysis (n, unit) | proposed grade |
| --- | --- | --- | --- | --- |
| F-049 | weakened | pooled 375 games of five champions; selection for the fifth seed (both regressed at 22: 5 and 1 against four-seed means 7.0 and 6.25); the limitation "no control at five seeds" is wrong (seed-22 control 3 of 75) | no_placement 4, 8, 9, 7, 5: t against 3.125 p 0.020, mean 6.6 (4.0 to 9.2), sign-flip 0.0625 (floor); against the control 4, 2, 3, 5, 3: paired t 0.056, Welch 0.022, Mann-Whitney 0.032 exact (0.035 asymptotic; corrected per 8.3 item 6); no_damage 7, 9, 5, 4, 1: t p 0.20, phi 1.90 on 4 df (p 0.107; corrected per 8.3 item 5), quasi-binomial 0.052 two-sided (0.026 one-sided; corrected per 8.3 item 6); n = 5 runs per arm | supported for the direction of warm PPO without placement; preliminary for cold PPO without the injury penalty; neither clears a 22-way correction at the run level |
| F-050 | regraded | pooled Fisher with both arms overdispersed (phi 2.37, 2.92 on 3 df; corrected per 8.3 item 5); seed 16 carries the gap; the discount with the most wins was chosen after seeing three | cold 0.995 (10, 5, 2, 4) against 0.9975 (0, 4, 1, 0): paired t p 0.16, sign-flip 0.125 (floor), Welch 0.099, Mann-Whitney 0.114 exact (0.080 asymptotic; corrected per 8.3 item 6); against 0.98 (2, 3, 6, 2) Fisher 0.22, paired t 0.47; per-seed hump contrast t p 0.27; warm PPO 0.995 (5, 8, 7, 7) against 0.9975 (3, 4, 4, 4) paired t p 0.005 and against 0.98 (1, 3, 2, 2) p 0.0005 (exploratory, floor 0.125); n = 4 per discount | preliminary (from supported); retitled |
| F-051 | regraded | every six-copy cell shares seed 0; the imitation champion is one network measured repeatedly; "0.03 to 0.08 repeatedly" in experiments 3 to 5 is not borne out by cells_frontier.csv (44 cold PPO kills 0.01 to 0.53, 36 of 44 above 0.08); mixed units | kill rates reproduced (0.029, 0.056 cold; 0.64, 0.642 imitation and warm REINFORCE; kills per copy, six copies, seed 0); no interval possible without per-game data | preliminary for the generalisation across runs (from confirmed); "supported" at most if differently configured seed-0 cells are read as replication |
| F-052 | weakened | the eight sampled cells are weighted to winners; the same page's cells hold a hider (no_damage s22: 0 hurt decisions, 0.011 kills) | ten behaviour vectors: eight attack-when-hurt kind (shares 0.86 to 1.00 of 32 to 67 hurt decisions, Wilson 0.76 to 0.93 and 0.89 to 1.00, unclustered), potential s16 no combat decision, no_damage s22 a hider | preliminary (unchanged); retitled; "the fourth paper's hider does not appear" removed or qualified |
| F-054 | unchanged | which fact carries "contradicted" is not said | Fisher 12 against 0 p 0.0003 and 12 against 8 p 0.47 reproduced; 8 of 75 against 1 in 24 p 0.013; imitation_16 met the criterion at 842 epochs (validation win 1.0); the 64x32 champion is the same network in both experiments; n = 1 per cell | contradicted, on the within-run criterion fact (the tournament half is same-direction non-significant) |
| F-055 | requires replication | three single policies; ppo_16 warm-started from a 0-of-75 imitation copy | 18 against 13 p 0.42, 18 against 10 p 0.14, 3x2 chi-square p 0.23, linear trend p 0.09; Wilson intervals overlap throughout | preliminary; retitled as a non-significant one-seed ordering; replication cost (section 4): 12 short cells with F-033 and F-054, hours unmeasured |
| F-056 | unchanged (numbers corrected; corrected per 8.3 item 10; was weakened) | the quoted "PPO 4 against 13 (p 0.06)" is the He PPO champion against the Xavier *imitation* champion (4 against 12); the right Fisher p for PPO He against PPO Xavier, 0.037, is smaller than the one quoted, so the correction does not weaken the finding; the direction is unchanged, the design-fact half is deterministic, the comparison half is one seed | PPO He 4 against PPO Xavier 13 Fisher p 0.037; imitation He 1 against Xavier 12 p 0.0023; zeros deterministic (0 of 75 both, entropy 2.77 to 2.52) | supported for "all-zero weights never learn" (design fact); preliminary for "Xavier over He" (one seed; "requires replication" if the owner wants every one-seed comparison under that word) |
| F-057 | unchanged | 24 within-run KL checks of a property that holds by construction | KL 7.5e-08 to 8.5e-07 over 24 widenings (14 REINFORCE, 10 PPO) reproduced from growth_events.md; retention trend one run per method on five-game panels | supported (design fact); retention half preliminary |
| F-058 | requires replication | two uncorrected tests; grown REINFORCE trained 4,385 iterations against 2,680 | Fisher 12 against 8 p 0.47, 7 against 17 p 0.043 (Holm 0.087); Wilson intervals overlap | preliminary; replication cost: unmeasured (not costed in section 4) |
| F-059 | unchanged | one run per arm at seed 16 | Fisher 11 against 2 p 0.017; 11 of 75 against 1 in 24 one-sided p 0.00027 (one champion) | preliminary |
| F-060 | weakened (not re-audited; RETRO section 4) | "mask-on p 0.0004 against chance" at phi 4.66 (3 df; mask-off 4.05 on 3 df; corrected per 8.3 item 5) | paired t p 0.56, sign-flip 0.75 (diffs +10, +7, -7, 0); mask-on against chance corrected p 0.035 to 0.29; n = 4 per arm | supported for "not confirmed" (RETRO section 5 text) |
| F-061 | unchanged | two claims of different kinds fused (speciation collapse is a configuration fact; the learning failure is under a known defect) | nothing testable at n = 1 per configuration; Wilson 0 to 0.049 for each 0 of 75 | preliminary (learning failure); supported, split out (speciation collapse) |
| F-062 | unchanged | already reads against 0.25; 75 games detect only a team rate of 0.35 or more | one-sided against 0.25: 22 of 75 p 0.23, 18 of 75 p 0.62, 13 of 75 p 0.96 | supported |
| F-063 | regraded (not re-audited; ERRATUM 4 and 5.2, RETRO section 2) | 0.207 line; the batch64 teams are exactly at 0.25 | 75 of 300, interval 0.202 to 0.303, t against 0.25 p 1.0; 185 of 188 champion rows under 0.25; 12.4 of 75 above the 44 frontier cold teams (Welch p 0.001, exploratory, crosses the rule change) | supported for "185 of 188 rows under the line" (the erratum's rewrite); the batch64 exception goes |
| F-064 | requires replication | two tournaments against different fields; no control policy among archetypes, so the 1 in 24 line has no anchor there | 12 of 75 among cowards Wilson 0.09 to 0.26; 0 of 75 among brawlers; at seed 16 the frontier's cold learners spanned 0 to 10; no valid between-field or between-run test | preliminary; retitled without the causal "let"; replication cost (section 4): no new cells, within 7D's 4 h |
| F-065 | unchanged | the entry does not state the line a six-copy capture rate should be read against | against 0.25 the seed-0 imitation champion's 12 of 75 is one-sided p 0.043 at or below; the far-sighted cold PPO's 10 of 75 p 0.010; lesson line 6/29 confirmed from common.py line 394 | supported (design fact); Reinterpretation extended |
| F-066 | unchanged (reconstruction) | none; the limitation about between-seed variance stays prominent | seven experiment-4 cells with imitation 12, cold PPO 18, warm REINFORCE 21 found in seven cells CSVs; three byte-identical bar_ablation rows; the pilot control's 300 rows equal batch64_s16's first 300 on 12 keys across 0.11.1 and 0.12.1 | confirmed |
| F-067 | unchanged (reconstruction) | one seed for the learner effects; the imitation comparison is one fixed network under two rule sets (evaluation-level, no training variance) | Fisher 0 against 12 of 75 p 0.0003; 0 of 75 against 0.25 p 4.3e-10; team wins summed over five learners by cell 5, 49, 42, 63 of 375 (q0.5_d3, q0.5_d6, q1.0_d3, q1.0_d6; chance 93.75) | preliminary |
| F-068 | unchanged (reconstruction) | one seed; the population column was not read against its line | solo 4, 0, 2, 4, 5 of 75: two-sided binomial against 1 in 24 p 0.556, 0.078, 0.772, 0.556, 0.244 (all at chance); population 10, 0, 10, 6, 4 of 75 all below 0.25 (P(<=) 0.0103 or smaller); imitation's best batch of 35 at 5 of 60 is what chance gives (P(best >= 5) 0.979, 0.117 lucky passes expected at 8 of 60) | preliminary |
| F-069 | unchanged (reconstruction) | none (a methods fact); RETRO's "phi 0.26 to 1.18" covered only blocks 1 to 3; the first version of this row counted the imitation control eleven times, once under each setting (corrected per 8.3 item 2) | 22 distinct (setting, variant) groups of four seeds plus the one imitation control group (4, 2, 3, 5; phi 0.50; the same four champions appear under all eleven settings); two groups (potential, cold and warm, all 0 of 75) have no phi; over the 21 distinct groups with a phi, 10 are above 1 and 11 at or below, median 1.00, maximum 3.51 (no_placement cold 0, 1, 5, 7), then 2.94 (kill_k2 cold), 2.92 (0.9975 cold), 2.86 (pareto win-20 cold), 2.37 (0.995 cold), 2.04 (pareto win-10 cold), each on 3 df (corrected per 8.3 items 2 and 5); the 44 cold PPO runs phi 2.52 on 43 df around the pooled rate; the imitation control (4, 2, 3, 5) reused in all 22 comparisons | supported; Limitations replaced per RETRO section 5 with the by-setting table; half of the distinct groups sit above binomial and the five largest are all cold PPO |
| F-070 | insufficient data (reconstruction) | three champions, 30 replayed games each, decisions cluster within games; no cross-tournament | not reanalysed by the synthesiser; auditor E's narrative not received | preliminary (unchanged) |
| F-071 | regraded (reconstruction) | all eleven evolution runs are at seed 0; the rubric's shared-seed clause gives preliminary | eleven GA and NEAT champions across four experiments: 2 team wins of 825 games; P(0 of 75 \| 0.25) 4.3e-10 per run; survival peaks are maxima over thousands of generations | preliminary by the rubric's letter (from confirmed); the owner may read eleven differently configured seed-0 runs, each p 4e-10 below the line, as replication across experiments and keep "confirmed"; the synthesiser flags the choice rather than makes it |
| F-072 | regraded (reconstruction) | follows F-071 (one seed, one block) | none beyond F-071 | as F-071 |
| F-073 | insufficient data (reconstruction) | one run; five-game panels in steps of 0.2; rows written before a crash | none possible | preliminary (unchanged) |
| F-074 | unchanged | none (infrastructure, deterministic) | none applies | confirmed |
| F-075 | unchanged | none (descriptive timing) | none applies | supported |
| F-077 | unchanged (reconstruction) | none | check 2 reproduced (300 rows equal on mean_score, best_score, entropy, mean_length, win_rate, val_score, val_win_rate, stage, opponents, lesson, kills, judged); KL percentiles 0.0108, 0.0125, 0.0144, maximum 0.053 and the by-lesson table reproduced; 0 early stops | supported (instrument check) |

Where auditors overlap or differ. (i) F-018, F-047, F-060, F-063: B and D deferred to RETRO_RUN_LEVEL_TESTS.md
and the erratum; C independently recomputed F-047 and confirmed RETRO's figures. (ii) F-069: RETRO reported phi
0.26 to 1.18 for the three Bonferroni survivors and 4.1 to 4.7 for the legality block; auditor E's full table, over the
21 distinct groups with a phi, finds ten above 1 (median 1.00) and a maximum of 3.51, the five largest all cold PPO
(corrected per 8.3 item 2), so the sentence "no overdispersion except the legality block" in
RETRO section 5 is too narrow and the F-069 Limitation should cite the full table. (iii) Discount peak for cold
PPO: C (F-038, two seeds) finds 0.995 and 0.9975 indistinguishable and the 0.9975 choice resting on a 0.003 mean
difference; D (F-050, four seeds) finds the 0.995-over-0.9975 gap carried by seed 16 and not a hump above 0.98. The
two agree that the location of the peak is unresolved at both sample sizes; the curvature term of C's 16-run
quadratic is not itself significant (square term p 0.11; corrected per 8.3 item 3). (iv) The ladder's contribution to
tournament strength: B (F-029, four passers mean 9.0 of 75) and E (F-076, an ungraduated six-copy team not
distinguishable from a graduate at power 0.27 to 0.42, by direction; corrected per 8.3 item 4) agree that nothing compares passers with matched non-passers.
(v) F-051's clause "experiments 3 to 5 measured cold PPO at 0.03 to 0.08" could not be traced by D; E's F-068
script reads the baseline_lessons tournament counts but not its kill column, so the clause stays untraced.
(vi) F-004 (A) and F-049 (D) agree that the warm-against-cold PPO direction is regime- and setting-specific.
(vii) Grades for shared-seed replication (F-051 by D; F-071 and F-072 by the synthesiser) apply the same rubric
clause the same way; F-024 (B) and F-021 (B) likewise.

## 3. The systematic problems, with counts

Counts are over the 78 findings. A finding can appear in several categories. Lists are given so the counts are
checkable against section 2.

**3.1 One trained policy per cell, so no between-run inference exists.** 42 findings rest wholly on one run per
cell (one training seed): F-001, F-002, F-003, F-004, F-006, F-007, F-010, F-013, F-014, F-015, F-017, F-020, F-021,
F-025, F-026, F-030, F-033, F-036, F-037, F-041, F-042, F-043, F-044, F-045, F-051, F-053, F-054, F-055, F-056,
F-057, F-058, F-059, F-061, F-062, F-064, F-067, F-068, F-070, F-071, F-072, F-073, F-076. Four more do in part
(F-008's experiment-1-and-2 half; F-012's magnitude; F-024's growth_fixed half; F-040's original cell). Four have
two seeds (F-016, F-024's horizon half, F-038, F-039), where the paired floor is 0.5 and the 2+2 Welch cannot pass
0.29. Fifteen have four or more independently trained policies per arm (F-011 with 56, F-018, F-027, F-028, F-029,
F-031, F-046, F-047, F-048, F-049, F-050, F-060, F-063, F-069, F-078). Thirteen are design facts, deterministic
measurements or infrastructure records with no sampled quantity (F-005, F-009, F-019, F-022, F-023, F-032, F-034's
counts, F-035, F-065, F-066, F-074, F-075, F-077). F-052 is a descriptive sample of eight champions.
Appropriate method: for one run per cell, report the evaluation interval of each policy (Wilson over 75 games),
label every Fisher between two champions as a comparison of two single policies, read each six-copy count against
0.25 and each solo count against 1 in 24, and grade preliminary by the rubric; do not compute a run-level test.
For two seeds, report the per-seed values and the paired differences and state the floor. For four or more, the
RETRO four-way report (run-level test, pooled test, phi, corrected pooled test).

**3.2 Games pooled across trained policies as independent trials.** 13 findings carry a headline p-value that
pools 150 to 600 games from two to eight champions: F-016, F-018, F-038, F-039, F-040, F-041, F-045, F-047, F-048,
F-049, F-050, F-060, F-063 (F-069 names the practice; F-010's "0 of 375" and F-034's regime counts are pooled
descriptions, not tests). The dispersion check fires (phi above about 2) in eight of them, with F-049's no_damage arm borderline
(corrected per 8.3 item 7): F-016 (3.9 at 0.98, 1 df), F-038 (9.1 at 0.99, 1 df; the pooled within-discount 1.48
needs its df stated by auditor C, whose grouping the critic could not identify), F-039 (13.7 for lambda 0.98 at
0.995, 1 df), F-040 (4.2 for the kill-2 triple, 2 df, three configurations of one seed), F-045 (2.3 to 6.9, 3 df,
four configurations of one seed), F-050 (2.37, 2.92, 3 df), F-060 (4.7, 4.1, 3 df) and F-078's strong arm (3.55,
4 df); it does not fire for F-047 (0.26 to 0.86, 3 df), F-049's no_placement arm (0.71, 4 df) and no_damage arm
(1.90, 4 df, p 0.107, borderline) or F-029 (0.84, 3 df), where the pooled p is not refuted but rests on four or
five champions (degrees of freedom added per 8.3 item 5). A phi on 1 df is not an estimate (given an observed 9.1
the 95 percent interval for the true phi runs from 1.8 to about 9,000), so the two-run phis say only that the two
runs differ by more than binomial sampling allows. In F-040 and F-045 the pooled groups are different
configurations of one seed, not replicates, which no dispersion correction repairs. Appropriate method: run-level
tests first; the published pooled figure kept beside them and labelled game-level; quasi-binomial or
effective-sample-size exact binomial at the observed phi, with the caveat that phi on 3 df spans roughly 0.4 to 16
(RETRO section 0); beta-binomial where the fit does not sit at rho 0; randomised-block analysis only where the
blocks are replicated seeds; at one seed (F-045) a block analysis over configurations is descriptive, not a run-level
test (corrected per 8.3 item 10).

**3.3 The chance line.** Three findings or their pages used the documented 0.207 for a tournament where the code
plays 0.25: F-053 (p 0.08 becomes p 0.31), F-063 (the batch64 teams move from "above the line" to exactly at it)
and the batch_size page clause under F-017. Twenty-one findings quote six-copy tournament counts with no line at
all, and against 0.25 most of the teams are under it: F-001, F-002, F-004, F-007, F-008, F-015, F-020, F-025, F-026,
F-033, F-036, F-037, F-038, F-040, F-041, F-042, F-043, F-045, F-065, F-067, F-068, F-076 (22 with F-065's own
omission). Two findings used the right line already (F-062; F-022 and F-020 for the lesson's 0.207). One finding
has no anchored line (F-064: no control policy was tournamented among archetypes). Appropriate method: derive the
line from `num_players` and the copy count in each run's configuration (decision item 6), report exact binomial
tails in the direction the claim needs ("at or below" for "under the line"), and keep observed-above-chance,
supported-above-chance and aggregate performance apart.

**3.4 Multiple comparisons uncorrected or corrected at the wrong level.** 16 findings: F-001 (20 Fisher tests
over two experiments), F-002, F-008, F-016 (28 pairwise contrasts, post-hoc cut), F-025 (8), F-030 (2), F-033 (8 on
the page), F-038 (eight discounts, post-hoc peak), F-040 (maximum of 61 cells), F-043 (7 and 21), F-044 (10 per
learner), F-047 and F-049 (Bonferroni applied to pooled game-level p; no run-level test at four or five runs can
clear it), F-050 (22 chance tests and 11 cold-against-warm tests on the page), F-053 (10 cells), F-058 (2).
Appropriate method: Holm over the tests actually made on a page; Sidak for a selected maximum; the correction
applied to the run-level p, with the statement that the exact floor times the number of tests exceeds 1 at four or
five pairs.

**3.5 Learning-curve slope p-values on autocorrelated series.** Five findings cite or rest on OLS slope p-values
over per-iteration series (p 2e-288, 2e-143, 1e-25, 6e-17, 3e-125): F-003, F-006, F-011 (lag-1 residual
autocorrelation 0.90, Durbin-Watson 0.20), F-033, F-036. Appropriate method: use the sign of the trend only, or a
first-to-final-window change per run with the run as the unit (as F-011's 56-of-56 does); block bootstrap if a p is
wanted.

**3.6 Sequential criteria and luck-passable gates read as skill.** Eight findings: F-017, F-019, F-020, F-022,
F-027, F-030, F-053, F-064. In F-022 and F-027 the luck accounting is the finding and is right; in F-017, F-020,
F-030, F-053 and F-064 a criterion pass is one stopping time of one run. Appropriate method: the per-attempt and
cumulative luck probability of the gate beside every pass; time-to-criterion as right-censored with Kaplan-Meier
and restricted mean, log-rank only with enough events (EXP6_DESIGN 1.6: 26 to 65).

**3.7 Selection and winner's curse.** Eight findings: F-002 (best of 16 champions), F-015 (best validation
checkpoint over histories of different length), F-029 (passers selected by passing), F-038 and F-050 (peak
discount chosen after seeing the table), F-040 (maximum of 61 cells), F-049 (fifth seed given to Bonferroni
survivors; both regressed), F-052 (behaviour sample weighted to winners). Appropriate method: state the selection
and give its arithmetic (P(max of k reaches x)), or use a held-out seed set for the confirmation (P8).

**3.8 Absence of evidence read as evidence of absence.** Nine findings assert "no effect", "did not shorten",
"unchanged" or "matched" from one run per arm or from a test with stated power under 0.5: F-021, F-026, F-041
(power 0.51 for 15 points), F-042, F-044, F-050 ("0.98 at chance"), F-058, F-076 (power 0.27 for an increase, 0.42 for a decrease; corrected per 8.3 item 4), F-078 (stated
correctly as a screening null bounding the effect). Appropriate method: report the interval on the difference and
the detectable effect at 80 percent power; say "not distinguished" rather than "no difference".

**3.9 A shared comparator reused across tests.** The experiment-4 default cell (imitation 12, cold PPO 18, warm
REINFORCE 21, one run at seed 0) is the control in every sweep of F-040 to F-045 (seven scripts, F-066 and F-034);
the imitation control 4, 2, 3, 5 is reused in all 22 frontier comparisons (F-047, F-049, F-069); the seed-0
imitation champion (12 of 75) is the teacher and the comparator in F-002, F-008, F-051, F-054. Appropriate method:
state the reuse; prefer paired-by-seed differences; a fresh control per stage (as 6D and 6E have).

**3.10 Dependence inside a tournament or a replay.** Six copies share one network and kill one another (F-065),
so copy-level counts (draw shares in F-042, kills per copy in F-041, F-044, F-051) have at most 30 to 75 independent
games, not 180 or 450 copy-outcomes; combat decisions cluster within replayed games (F-052, F-070), so their Wilson
intervals are optimistic; every champion plays the same 75 tournament seeds, so between-champion Fisher tests
ignore a pairing that no per-game file allows one to exploit (every experiment; P2). Appropriate method: game as
the within-run unit; McNemar once P2 exists; cluster-robust intervals for decision shares.

## 4. What the data cannot settle, and what replication would

**Cannot be settled from the committed data.** (a) Any between-run claim of experiments 1 to 4 at seed 0 (section
3.1's 42 findings): no variance exists. (b) The paired structure of champions on the shared 75-seed panel: no
per-game outcome file exists for any finished tournament (summary.json stores counts only), so no McNemar test is
possible for the past, and the dependence between two champions' samples cannot be measured. (c) Whether the
64-game setting beats the control by a corrected margin (F-018): four pairs bottom out at 0.125 and the comparators
were trained under the other rule set (TD-039; 6E). (d) The location of cold PPO's discount peak (F-038, F-050): the
0.995-against-0.9975 gap is carried by seed 16 at four seeds and by nothing at two. (e) The legality mask (F-059,
F-060): the paired differences +10, +7, -7, 0 have sd 7.6 and phi 4 to 5. (f) The pre-0.10 count of 219 variants and
100 passes (F-034): untraceable (TD-049). (g) What a non-learning tribute wins among cowards or brawlers (F-064):
no control was tournamented there. (h) The kill-rate interval of any six-copy champion (F-051): copy outcomes were
not recorded. (i) The dispersion phi of any four-run group: 3 df, interval roughly 0.4 to 16.

**What replication would settle, with cells, seeds and hours.** The reference cost is the one measured on 0.12.1:
2.03 h a cell for a 64-game cold PPO run to 3,150 iterations under the 0.11.1 rules (6A's eleven cells, 22.33 h,
`results/exp6a_target_kl.ledger.json`; COMPUTE_BUDGET.md section 6.1), 1.62 h standardised on 0.12.2 (the 1.25x
of the release candidate). Cells at 16 games, with warm starts, with REINFORCE or with evolution have no measured
cost on 0.12.1 and are marked "unmeasured". Seeds: S1 (16, 19, 20, 21, 22) has been looked at and ranks levers only;
S2 (23 to 30) is reserved for 6D and 6E (EXP6_DESIGN 1.2), so replication seeds must be 31 and above or come from
the P8 held-out bank. Every line below is a costing, not a request: the owner's rule is that no new campaign is
authorised beyond the existing ones (RESEARCH_DECISIONS.md 2026-12-11, item 12).

| finding | cells | seeds | hours at 2.03 h a cell | what it would decide |
| --- | --- | --- | --- | --- |
| F-050, F-038 (cold PPO discount) | 0.98, 0.995, 0.9975 at 64 games: 3 arms | 4 new (to 8 per arm) | 12 cells, about 24 h | 8 against 8 detects 4.7 wins at sd 3.1 (EXP6_DESIGN 1.6); the observed sd at 0.995 is 3.4 |
| F-049 (no_placement warm PPO against control) | 2 arms | 3 new (to 8 per arm) | 6 cells, about 12 h | the paired floor falls to 0.0078 at 8 pairs; the imitation control at the new seeds is cheap (not trained) |
| F-012, F-013 (entropy 0.001; lr) at 64 games | 2 levels against the existing 64-game controls | 5 (S1 controls exist) | 10 cells, about 20 h | a run-level test of the two sweep levers that 6A to 6C do not cover |
| F-006, F-010 (cold REINFORCE at 64 games) | 1 arm | 5 (S1 PPO controls exist) | 5 cells, about 10 h, REINFORCE cost unmeasured | whether "learned nothing at any batch size" holds at 64 games across seeds |
| F-016 (cold REINFORCE discount) | 0.98 against 0.999 at the horizon block's settings | 4 new (to 6 per arm) | 8 cells, unmeasured (16-game, seed-0 regime settings) | the paired floor falls to 0.03 at 6 pairs; the two-seed sd at 0.98 is 6.4 (17, 8) |
| F-059, F-060 (legality mask) | 2 arms | about 14 new per arm (to 18) for 5 wins at paired sd 7.6 | 28 cells, about 57 h | probably not worth it at this effect size; recorded so the cost is known |
| F-033, F-054, F-055 (network size) | 3 sizes, imitation plus one fine-tune | 4 | 12 short cells, unmeasured | separates size from teacher-copy quality only if the fine-tunes share one teacher |
| F-051, F-071, F-072 (evolution, six-copy regime) | one GA and one NEAT cell | 1 (seed 1) | 2 cells, unmeasured (3,000 generations) | whether the shared-seed clause is the only reason the grade falls |
| F-064 (archetype fields) | none new | - | within 7D's 4 h | 7D's cross-tournament puts a common control among the fields |
| F-001 to F-008, F-020 to F-026 (seed-0 six-copy cells) | - | - | - | not costed: the 0.7 to 0.9 regime is retired, and the questions are re-asked under the 0.11 rules by experiments 6 and 7 |

Two cheaper items. First, P2 cannot recover per-game outcomes for the past, but a champion whose weights are
retained under results/ can be re-tournamented through the P2 path in minutes (the four 6A controls were replayed
through 0.12.1 for their tournaments, so at least those are retained); that would make the paired-by-game McNemar
test available retrospectively for every retained champion on the shared panel, at tournament cost only. Second,
F-015's question (does the longer warm PPO history pick a worse champion) is answered by re-ranking the saved
checkpoint histories by stage, with no training.

## 5. Consequences for the roadmap

Planned experiments inherit premises from findings whose classification changed. None of the changes below alters
a frozen manifest or a registered rule; they change what the design documents may say the premise is.

- **6B and 6C (schedules), 6D (2 x 2 with k_mild).** Premise F-011 (entropy rises under warm PPO) is strengthened
  (56 of 56 runs) but is about warm starts; the 64-game cold learner is the subject of 6B to 6D, whose premises are
  F-012, F-017 and F-018. F-018 is weakened to "best cold setting at the run level" (supported); F-017's one-seed
  curve requires replication; F-012's direction stands at the run level. 6D's selection of k_mild rests on F-078,
  unchanged, with the sensitivity note that the strong arm's deficit is carried by seed 21 (decision item 10 asks
  for exactly this sensitivity analysis).
- **6E (128 against 64 games).** Inherits F-017 (requires replication) and F-012 (preliminary for magnitude) as
  the dose-response premise; it is the experiment that supplies the missing run-level test, so the weakened premise
  is its motivation, not a flaw. EXP6_DESIGN 1.5's variance anchors (sd 3.10 at four runs) are unchanged; auditor
  E's control phi 1.74 at five runs matches the design review's anchor.
- **7D (cross-tournament of existing champions).** Inherits F-064 (requires replication; no control among
  archetypes), F-052 and F-070 (behaviour kinds from a sample weighted to winners; one hider in the unsampled
  cells) and F-062/F-063 (regraded; 185 of 188 teams under 0.25). 7D's design should include the imitation control
  and a voting-brain tribute in every field so a chance line exists per field.
- **Experiment 7 (copy counts, self-play, opponent pools).** Inherits F-065 (unchanged; the 0.25 line now stated),
  F-063 (regraded), F-029 (one in eight, selected passers) and F-076 (weakened: the ladder's contribution to
  tournament strength is unshown at power 0.27 to 0.42, by direction; corrected per 8.3 item 4). The copy-count arm should pre-register the team line for each copy
  count from the configuration (decision item 6).
- **v0.15 curriculum.** Inherits F-021 (regraded to preliminary: whether the curriculum shortens the warm path is
  untested across seeds), F-028 (weakened: the cold wall is hunt 1 passive by count, beat 1 second; the warm beat-3
  wall holds at every seed), F-031 and F-032 (strengthened), F-022 and F-027 (the gate arithmetic), F-024 (split).
  RQ-071 and RQ-074's retrospective reads should use the seed as the unit (F-028's seed-blocked contrasts).
- **v0.16 reward.** Inherits the weakest block: F-036 to F-045 are one run per cell (requires replication or
  weakened), F-040 and F-048 stand as a cross-regime non-replication, F-046 is strengthened (confirmed for PPO with
  need_gain 0, with the need-gain confound named), F-039 is regraded (lambda 0.99 breaks cold PPO; lambda 0.98 is
  one run), F-050 is regraded (no cold hump at the run level). Every experiment-4 sweep shares one seed-0 control;
  a reward programme at seeds needs its own control per stage.
- **v0.17 architecture and v0.18 constructive learning.** Inherit F-033, F-054, F-055, F-056, F-057, F-058: all one
  seed, three requiring replication; F-056's misattributed p-value is a correction that makes the p smaller, not a change
  of direction (classification unchanged; corrected per 8.3 item 10).
- **v0.22 evolution.** Inherits F-071 and F-072 regraded by the rubric's shared-seed clause (owner's call) and F-061
  split (speciation collapse a design fact).
- **README claims table.** Auditor A flags rows 1 (F-002, F-008: fine-tuning beats the teacher, unsupported), 3
  (F-007: warm beats cold for the GA, not significant), 4 (F-006: "every PPO variant survived longer" fails on its
  own table at lr 1e-2) and 5 (F-014: stability, unsupported); the erratum already covers rows for 0.207.
- **The 6D statistics review (decision item 1).** Section 3's categories are the checklist: run as unit, fresh
  control, dispersion reported, correction at the run level, interval on the difference with the 5-win threshold,
  censoring of the criterion time, selection separated from efficacy.

## 6. Proposed registry edits

All proposals; none applied. Format: id; field; old (the published fragment the auditor quoted or the grade line);
new (the auditor's proposed text, condensed where long; the full proposed texts are in the auditors' returns and
their reanalysis scripts). Where the field is "Title" the old is the current heading of the FINDINGS.md entry. For
F-018, F-060 and F-063 the edits are those of RETRO_RUN_LEVEL_TESTS.md section 5 and ERRATUM_POPULATION_CHANCE.md
5.2 and are not repeated. Entries for F-066 to F-078 are the synthesiser's, derived from auditor E's recovered
numbers.

| id | field | old | new |
| --- | --- | --- | --- |
| F-001 | Grade | preliminary (two cells, one training seed) | preliminary (two cells, one training seed, one warm start; no run-level inference possible) |
| F-001 | Numbers | 13 against 0 of 75 (Fisher p 0.0001); 22 against 7 (p 0.003) | six-copy team captures of 75 games on seeds 50000 to 50074, chance line 0.25: 13 (Wilson 0.10 to 0.27) against 0 (0 to 0.05), Fisher p 0.0001; 22 (0.20 to 0.40) against 7 (0.05 to 0.18), p 0.003; both p-values are game-level figures for one trained policy a side; under between-run dispersion at phi 1.74 to 2.84 the first cell stays under 0.05 (0.004 to 0.025) and the second does not at phi 2.84 (0.066); neither warm team is above the 0.25 line (p 0.14 and 0.42) |
| F-001 | Limitations | (add) | the second cell's settings confound is conservative (cold REINFORCE had the tuned cold settings and still lost); per-game outcomes were not saved, so a seed-paired game-level test cannot be run; replication at two or more training seeds is required before "supported" |
| F-002 | Grade | preliminary | preliminary (one training seed; "strongest" is the maximum of 16 single-run champions) |
| F-002 | Numbers | (add) | 22 of 75 is at the 0.25 line (p 0.42), not above it; if all 16 champions played at 0.16 the best would reach 22 of 75 with probability 0.04, at 0.20 with 0.43 (winner's curse); the two warm REINFORCE cells (22 and 13) are not distinguishable (p 0.12); p 0.078 is uncorrected |
| F-003 | Grade | preliminary (one training seed) | preliminary (one training seed; one run per variant, the sweep's 14 variants being 10 distinct runs) |
| F-003 | Numbers | entropy 2.69 to 2.41 | entropy 2.69 to 2.41 (mean of the last 100 iterations 2.44, against a maximum of 2.77 for 16 actions); cold PPO reached 7 opponents at iterations 304 and 322 counted from 1 |
| F-003 | Limitations | (add) | the slope p-values in trends.csv are least-squares fits to autocorrelated per-iteration series and are not evidence beyond the sign of the trend in that one run |
| F-004 | Title | Cold PPO ends stronger than warm PPO | Cold PPO on the tuned cold settings ended stronger than warm PPO on the defaults, at seed 0 under the 0.7 and 0.8 rules |
| F-004 | Grade | preliminary (two cells, one training seed) | preliminary (three seed-0 cells, +3, +10, -1 wins; the one significant cell is confounded with settings; one run a side, so no run-level inference is possible; replication at two or more training seeds is required before "supported") (corrected per 8.3 item 10) |
| F-004 | Numbers | 5 against 2 (p 0.44); 12 against 2 (p 0.009) | 5 against 2 of 75 (p 0.44); 12 against 2 (p 0.009, game-level, n = 1 run a side); 1 against 2 in the killed run's first budget (p 1.0); both teams at or below the 0.25 six-copy line (12 of 75, p 0.08) |
| F-004 | Limitations | (add) | under the 0.10 rules at four seeds warm PPO out-won cold PPO in 7 of 11 frontier settings pooled (docs/results/frontier/pooled_tests.csv), recorded as cross-regime context only (counts across the two rule regimes are not comparable, FINDINGS.md preamble), so the direction is not shown to carry beyond these settings and rules (corrected per 8.3 item 10) |
| F-005 | Limitations | (add) | a lines-of-code proxy, not a controlled comparison; paper 2 section 3.6's "unchanged" is a documentation error to correct |
| F-006 | Title | From a cold start PPO learns faster than REINFORCE at every setting tried | From a cold start PPO climbs the ladder faster than REINFORCE at the default and the helpful cold settings, at two seeds; not at every learning rate |
| F-006 | Grade | supported | supported for the direction (seed 0 in the sweep and experiment 2, seed 16 in the batch block, two rule regimes); the magnitude is single-run |
| F-006 | Numbers | PPO survival slopes 16.4 to 50.2 against REINFORCE's 19.7 to 37.8 | survival slope per 100 iterations PPO 42.9, 50.2, 49.7 against REINFORCE 26.3, 28.2, 37.8 at the default, entropy 0.001 and 16 episodes; REINFORCE ahead at lr 3e-3 (37.7 against 35.9) and lr 1e-2 (19.7 against 16.4); paired over the five settings slopes p 0.25, survival levels p 0.125 (exact sign-flip, floor 0.0625, same seed); 912 against 3,798 iterations one run each; batch block PPO ahead on lessons in 5 of 5 cells and on wins in 4 (floor p 0.125) |
| F-006 | Limitations | (replace) | slope p-values are fits to autocorrelated iteration series and are not evidence; the sweep's five runs per method share seed 0 |
| F-007 | Numbers | 2 against 0 of 75 (p 0.50); 0 against 0 (p 1.0) | 2 against 0 of 75 (p 0.50); 0 against 0 (p 1.0); both GA teams below the 0.25 six-copy line (p < 1e-4), Wilson 0 to 0.05 and 0.01 to 0.09 |
| F-007 | Limitations | (add) | README claims row 3 should drop "warm beats cold for the GA" or add "not significant" |
| F-008 | Numbers | in experiment 5 no learner beat the imitation control after correction (p_vs_imitation 0.036 to 0.097); the imitation copy is itself below the teacher | experiment 5: no learner beat the control at the pooled level after correction (p 0.036 to 0.097) and none does at the run level (paired p 0.06 to 0.19 at four seeds, analyses/RETRO_RUN_LEVEL_TESTS.md section 3); the imitation copy is below the teacher: 12 of 75 at seed 0 (p 0.08 against 0.25) and the four experiment-5 imitation teams average 13.5 of 75 against 18.75 (t -3.97, 3 df, p 0.03) |
| F-008 | Scope | (add) | README row 1 should be withdrawn or marked unsupported |
| F-009 | Grade | confirmed | confirmed for exactness (two independent captures, 0 differing fields); supported for the speed figure |
| F-009 | Numbers | 3.13x (5.16 [4.89-5.73] to 1.65 [1.45-2.01] s) | 3.13x (medians of three repetitions; the min-max bounds give a ratio between 2.4 and 4.0); 64-game 2.10x |
| F-009 | Limitations | (add) | one machine, three repetitions, background load |
| F-010 | Numbers | 0 of 75 in every cell | 0 of 75 in each of five cells (0 of 375 pooled, below the 1-in-24 line at p 1e-7 if games are independent, but all at seed 16); against cold PPO in the same cells (0, 2, 1, 6, 8) the paired exact test is at its floor, p 0.125 |
| F-010 | Limitations | (add) | replication at other seeds is required before "supported" |
| F-011 | Grade | confirmed | confirmed (replicated across 56 independently trained warm PPO runs, six training seeds, both rule regimes) |
| F-011 | Numbers | 0.45 to 1.82 (slope +0.06 per 100, p 2e-288) | entropy rose from the first iteration to the final 200-iteration window in 56 of 56 warm PPO runs (sign test p 3e-17): the eight seed-0 runs of experiments 1 to 4 (0.44 to 0.97 at the start, 1.17 to 1.85 at the end) and the 48 experiment-5 and 5b runs at seeds 16, 19, 20, 21, 22 (0.31 to 0.47 to 0.99 to 1.76; results/frontier_*/summary.json and results/*_s22_*/summary.json); remove "slope +0.06 per 100, p 2e-288" (residual lag-1 autocorrelation 0.90) |
| F-011 | Scope | (add) | PPO at lr 1e-3, entropy bonus 0.01, four update epochs, clip 0.2, warm-started from an imitation copy |
| F-011 | Limitations | all cells seed 0 and the same warm start | every warm start is an imitation copy of the voting brain (different copies at different seeds); the mechanism is inference; no warm-PPO settings sweep tested the remedy; the rise is not monotone within a run |
| F-012 | Grade | supported (direction replicated; magnitude and "strongest" single-seed) | supported for the direction (ladder rises with batch at seed 0 and seed 16; 64-game runs at four seeds above the frontier's 16-game runs at the run level, Welch p 0.026, Mann-Whitney p 0.005, across the rule change); preliminary for the magnitude and for "strongest" |
| F-012 | Numbers | at equal wall clock the ladder is monotone in batch (0, 2, 1, 6, 8 of 75) | 16 episodes reached 7 opponents at iteration 72 against 322 (one run each); tournament 4 against 0 (Fisher p 0.12); equal-wall-clock cells 0, 2, 1, 6, 8 of 75 and 5, 6, 6, 8, 9 lessons (Spearman rho on wins 0.90, p 0.04, five one-seed runs); batch64 37 of 300 at four seeds (mean 9.25, sd 3.10) |
| F-012 | Limitations | (add) | no run-level test of batch at a fixed seed set exists until 6E |
| F-013 | Grade | preliminary | preliminary (one run per setting; seed 0 for the sweep, seed 16 for the one post-0.10 cell) |
| F-013 | Numbers | lr 1e-2 sharpens both methods into poor policies | lr 1e-2 entropy 1.45 (REINFORCE) and 1.86 (PPO) with survival 129 and 144 against 132 and 202 at the defaults: the "poor policy" reading holds for PPO and is not shown for REINFORCE; six-variant cell 4 against 0 of 75 (Fisher p 0.12) |
| F-013 | Limitations | (add) | no between-run variance exists for any contrast; replication at two or more seeds is required |
| F-014 | Numbers | none; no dispersion statistic in the folder | sd of the training score over the final 200 iterations of experiment 1 (one run per method, seed 0): cold PPO 0.44, warm PPO 0.54, cold REINFORCE 0.45, GA and NEAT 0.06; it does not show PPO as the most stable |
| F-014 | Reading | (add) | recommend withdrawing claim 5 of docs/results/full_methods/README.md or restating it as "PPO reached the highest training score" (1.08 and 0.60 against -0.08) |
| F-015 | Numbers | 13 of 75 against 2 of 75 | 13 of 75 at 80 iterations against 2 of 75 at 1,150 (Fisher p 0.005, game-level, one trajectory, two champions; both below the 0.25 six-copy line) |
| F-015 | Limitations | (add) | the champion rule (best validation score over all checkpoints, six games each) gives the longer history more opportunities to select on validation noise; resolve by re-ranking the saved histories by stage and, for a run-level answer, by stopping warm PPO at several lengths across seeds |
| F-016 | Grade | supported | supported (unchanged, for the direction: both seeds agree at every long discount, the rubric's two agreeing cells at different training seeds; the pooled p-values are game-level at phi 3.9 on 1 df; the run-level trend over 16 runs, Spearman rho -0.34, p 0.19, and the 2+2 Welch at its 0.33 floor are not evidence against; if the owner requires a run-level test at two seeds, F-016 and F-038 fall to preliminary together) (corrected per 8.3 item 10) |
| F-016 | Numbers | 25 of 150 at 0.98; 7 at 0.9979 (p 0.001); 9 at 0.999 (p 0.006) | wins of 75 by seed 0 and 1: 17 and 8 at 0.98, 4 and 3 at 0.9979, 7 and 2 at 0.999; pooled 25, 7 and 9 of 150 (Fisher p 0.001 and 0.006, game-level, phi 3.9 at 0.98 on 1 df: the two runs differ by more than binomial sampling allows); run-level Welch p 0.29 for both contrasts (permutation floor 0.33, which no data can pass; not evidence against the direction) (corrected per 8.3 items 5 and 10); what holds at the run level: criterion met in 4 of 6 runs at 0.98 and below against 1 of 10 above (Fisher p 0.036, cut post hoc); need-death share rises with the discount (Spearman rho 0.62 over 16 runs, p 0.010); both seeds at 0.9979 and 0.999 forced through beat 1 or beat 3 |
| F-016 | Limitations | (add) | 28 uncorrected pairwise contrasts; pooled.csv rounds 0.9975 and 0.9979 to one key; confirming the direction needs 0.98 against a long horizon at four or more seeds |
| F-017 | Grade | preliminary | preliminary (one run per cell, seed 16) |
| F-017 | Numbers | tournament 0, 2, 1, 6, 8 of 75 | ladder beat 1, beat 3, beat 3, beat 11, criterion at 4, 8, 16, 32, 64 games; Spearman rho 0.97, exact permutation p 0.033 for the ladder and rho 0.90, p 0.083 for the tournament (0, 2, 1, 6, 8, not itself monotone); 8 of 75 is p 0.013 against 1 in 24 (Wilson 0.055 to 0.197) |
| F-017 | Limitations | (add) | the 812-update pass is one stopping time at a bar that certifies only "above 1 in 24" (0.010 lucky passes expected over three runner batches) and did not recur at the same seed under 0.11.1 (batch64_s16, 3,150 iterations, no criterion); among the five 64-game cold PPO runs the criterion was met in 3 of 5 (812, 1,808, 2,836) and 812 is the fastest |
| F-019 | Numbers | 16 of 37 batches would have passed a fixed 8 of 60 and none passed the rising bar | 16 of their 37 batches cleared the 0.10.3 bar of 8 of 60, which tests luck (1 in 24) at alpha 0.01; none cleared the 0.11 bars, which test 0.072 at alpha / (k (k + 1)) and stood at 11, 12, 13 of 60 on the first three attempts and higher after |
| F-019 | Limitations | (add) | the per-batch counts are not in the committed ledgers; the tournaments put the seed-16 learner above 0.072 (11 of 75, one-sided p 0.018) and leave seed 19 undetermined (9 of 75, p 0.089) |
| F-020 | Numbers | (append) | the tournament seated six copies in the 24-tribute field, so a team of random tributes wins 0.25 (18.75 of 75); cold REINFORCE's 7 (p 0.0005 below) and cold PPO's 12 (p 0.043 below) are below it, experiment 1's 0 far below (p 4e-10); the p-values are Fisher tests between two single champions' tournaments and say nothing about the methods across training runs |
| F-020 | Reinterpretation | (add) | graduation under the point-bar criterion produced champions whose six-copy teams were below a random team's rate; cold REINFORCE's generalise win rate was under about 0.12 against the lesson's 0.207 line (zero passes in about 700 windows) |
| F-021 | Grade | supported | preliminary (one run per learner, all at seed 0; the warm REINFORCE path repeats in direction across experiments 1, 2 and 4, but at the same seed) |
| F-021 | Limitations | (add) | the 45-against-32 difference is between two single runs with no variance estimate; whether the curriculum shortens or lengthens the warm path is untested across seeds |
| F-022 | Numbers | (add) | the criterion is at least 5 wins of 10 validation games; a learner at the lesson's chance rate passes a window with probability 0.038 (0.207) to 0.078 (0.25), one at 0.35 with 0.249, so an extension of thousands of iterations passes by luck with near certainty |
| F-022 | Citation | CHANGELOG.md line 491 | CHANGELOG.md line 717 |
| F-023 | Limitations | (add, optional) | the 0.49 is read from the run's learning rows, not from a committed CSV |
| F-024 | Title and Grade | one entry, preliminary | split: "Cold PPO earned both hunt-rate lessons in 16 of 16 horizon cells (eight discounts, seeds 0 and 1) and all nine promotions in growth_fixed", supported within the six-copy regime; "every learner reached the field, cold REINFORCE by the patience in 3 of 16 horizon cells and in growth_fixed", preliminary; "the patience bounds a lesson's cost to 1,000 iterations", a design fact |
| F-025 | Numbers | 17 of 75 (0.227, interval 0.147 to 0.333); against its experiment-2 champion's 7, p 0.043 | 17 of 75 (0.227, Wilson 0.147 to 0.333), at the six-copy chance line of 0.25 (binomial p 0.38 below, 0.72 above); the experiment-2 champion's 7 was below that line (p 0.0005); the Fisher p 0.043 is one of eight uncorrected game-level tests on the page and compares two single trained policies |
| F-026 | Numbers | (add) | both champions' six-copy teams are under the 0.25 line (8 of 75, p 0.002) |
| F-026 | Limitations | (add) | no between-run inference is possible; the 491-iteration saving is within the 381 to 2,704 spread of PPO's time to criterion across horizon cells |
| F-027 | Numbers | (add) | the realised number of lucky passes has a 95 percent range of about 3 to 14 (0.8 to 3.9 per hundred), so the one-per-hundred threshold is in the lower tail (p 0.04) rather than excluded; the point estimate of 2.2 per hundred stands |
| F-028 | Title | The ladder's wall is beat 1 for the cold learner and beat 3 for the warm one | The cold learner is forced most often on hunt 1 passive (32 of 44, 6 to 10 of 11 at every seed) and then on beat 1 (22 of 44); the warm learner is forced most often on beat 3 (22 of 44), which exceeds the cold learner's beat-3 count at every seed (+5, +5, +5, +2 of 11; paired t p 0.011, sign-flip floor 0.125) |
| F-028 | Grade | supported | supported for the warm beat-3 wall and the cold hunt-1-passive count; preliminary for the cold-beat-1 contrast against warm (reversed at seed 20, paired t p 0.15) |
| F-028 | Limitations | (add) | the 44 cells share four seeds and six settings share early trajectories, so the seed is the replication unit |
| F-029 | Title and Numbers | worth about one win in nine | about one win in eight: 36 of 300 pooled (0.12, Wilson 0.088 to 0.162); run level mean 9.0 of 75, 95 percent interval 4.9 to 13.1, t p 0.020 against 1 in 24; the 6-of-75 passer is not individually above chance (p 0.093) |
| F-029 | Limitations | (add) | the four are a selected, heterogeneous sample; nothing here compares passers with matched non-passers; seed count per the run folders (three of the four cells CSVs carry no seed column, so "three seeds" is unverified from committed data) (corrected per 8.3 item 9) |
| F-030 | Numbers | (add) | 7 against the control's 3 of 75, Fisher p 0.33; the 0.55 pass is a luck leak by construction (1.8 expected lucky passes over seven attempts; the passing batch is p 0.12 against one half) |
| F-030 | Limitations | (replace) | one run per bar and no between-run estimate; the direction needs the same bars at two or more seeds before it is a result |
| F-031 | Numbers | (add) | with the learner as the unit the share is 0.68 (88 learners, sd 0.12, interval 0.65 to 0.70; cluster bootstrap 0.67 to 0.71), the same at every seed (0.67 to 0.70); a learner exactly at a beat lesson's panel bar slips on half of five-game panels; the observed slip shares imply true rates near 0.66 on beat 1 (bar 0.733), 0.41 on hunt 1 passive (0.44) and 0.53 on beat 3 (0.467) |
| F-032 | Numbers | (add) | a learner exactly at a 0.6 bar reads below it on 32 percent of five-game panels, at a 0.5 bar on 50 percent; the collapses caught are single runs at seed 0 |
| F-033 | Numbers | 22 against 11 at 128x64 (p = 0.048), against 18 at 16 nodes (p = 0.58) | 22, 18 and 11 of 75 six-copy games (Wilson 0.20 to 0.40, 0.16 to 0.35, 0.08 to 0.24); the 22-against-11 Fisher p 0.048 compares two single policies and is 0.14 after Holm over the three size pairs; 22 and 18 are at the 0.25 line and 11 below it (P 0.022); criterion at 52, 301, 102 iterations, one observation each |
| F-033 | Limitations | (add) | the fine-tune size is confounded with the size of the imitation copy it starts from |
| F-034 | Grade and text | inference, supported | split: measurement, supported for the 0.10 side (118 learners, four passes, reproduced), preliminary for the pre-0.10 side (219/100 not reproducible, TD-049; the default cell counted seven times, at least 12 of the 100 passes one run's two passes repeated); inference, preliminary (the regimes differ in budget, bars, confirmation batch and learner composition, so the counts alone cannot apportion the drop) |
| F-035 | Limitations | (add) | the window counts are sequential-test tallies over a ladder and are not comparable across runs without a paired rotate-off arm at the same seeds (EXP6_DESIGN.md 1.2) |
| F-036 | Numbers | survival on the hunting lesson up 18 to 41 points for every learner | on the shaped block each learner's survival share rose during training by 18 to 41 points; against the far-sighted block's end state the shaped end state is +22, -3, +17, +33 for cold REINFORCE, cold PPO, warm REINFORCE, warm PPO (three of four); warm PPO 15 of 75 against 2 (p 0.001, two single policies), below the 0.25 line and not above imitation (12, p 0.67) |
| F-036 | Reinterpretation | (add) | at seed 16 under the 0.10 rules warm PPO won 0 of 75 under the term; copies, bars and rules changed with the seed, so this is a non-repeat, not a controlled replication failure |
| F-037 | Numbers | (add) | 12 of 75 is below the 0.25 line (P 0.043) where the default-reward 22 is at it; the p 0.08 compares two single policies trained on different curricula |
| F-038 | Grade | supported | supported (two seeds, same direction; run-level p 0.004 to 0.01 for the long-against-short grouping); falls to preliminary with F-016 only if the owner requires a run-level test at two seeds (8.2 item 1) |
| F-038 | Numbers | 14 of 150 at 0.98, 37 at 0.995, 40 at 0.9975, 23 at 0.999; 40 against 14, p 0.0001 | per seed 8, 6 at 0.98; 22, 15 at 0.995; 18, 22 at 0.9975; 11, 12 at 0.999; runs at 0.995 and 0.9975 (mean 19.25) against 0.95 to 0.98 (mean 7.5): Welch t 6.56, p 0.004, Mann-Whitney p 0.0095 (floor); wins depend on the discount (model F p 0.025); the curvature that makes it a hump is not itself significant at 16 runs (p 0.11); fitted peak 0.9968 (corrected per 8.3 item 3); the pooled 40-against-14 p 0.0001 is game-level; the long-horizon rates sit at the 0.25 line, the default far below it |
| F-038 | Limitations | (add) | eight discounts with the peak chosen post hoc; 0.995 against 0.9975 unresolved at two seeds (paired +4, -7); seed 0 at 0.99 won 20 against seed 1's 6 (phi 9.1 on 1 df: the two runs differ by more than binomial sampling allows; corrected per 8.3 item 5) |
| F-039 | Title | PPO's hump depends on the short advantage horizon | GAE lambda 0.99 breaks cold PPO at both long discounts; lambda 0.98 has no run-level effect |
| F-039 | Grade | supported | supported for lambda 0.99 (0, 2, 8, 1 below every paired 22, 15, 11, 12; Welch p 0.009, Mann-Whitney p 0.029 at the floor); unsupported for lambda 0.98 (stated without the evidence to bear it: paired diffs -21, 0, +6, +6; Welch p 0.65; the pooled p 0.002 at 0.995 is one run's 1 of 75, phi 13.7 on 1 df; preliminary if the owner reads the four pairs as mixed rather than null) (corrected per 8.3 items 5 and 8) |
| F-040 | Numbers | (add) | 29 of 75 is the best of 61 single-seed cold PPO cells (Sidak 0.32); the pooled 63-against-42 pools three configurations varying 4.2 times binomial (phi on 2 df, three configurations of one seed; corrected per 8.3 item 5), run level Welch p 0.27; at seeds 16 to 21 the six-copy population rate 0.093, 0.133, 0.080, 0.027 (mean 0.083, t against 0.25 p 0.005) against the original 0.387 |
| F-041 | Numbers | pooled 29 against 28 of 150, p 1.0 | the pooled 29-against-28 (p 1.0) is a one-run-per-arm null with about 0.5 power for a 15-point effect and cannot support "no more wins"; all six cells at or under 0.25; at seeds 16 to 21 kill-2 and kill-3 cold champions kill 0.37 and 0.27 a game against 0.19 for the other 36 frontier cold runs (Mann-Whitney p 0.04, exploratory) |
| F-042 | Title | The placement bonus keeps a warm REINFORCE start winning; cold PPO did not miss it but drew more | Without the placement bonus the warm REINFORCE team fell below six-voter parity; cold PPO was unchanged |
| F-042 | Numbers | draws 19 against 13 percent | 5 of 75 is below the 0.25 line at P 4e-5; draw share of copies 19, 20, 17, 13 percent at bonuses 0, 0.5, 1, 2 (180 copies in 30 games, copies dependent; 34 against 24 is p 0.20 even if independent), a direction in four single cells, not a finding |
| F-043 | Numbers | 7 wins without the tick (p 0.027); 8 without need gain (p 0.051) | 7 and 8 of 75 against the baseline run's 18 (Fisher p 0.027 and 0.051 on single policies; 0.19 after Holm over the seven ablations); both below the 0.25 line where the baseline is at it |
| F-043 | Limitations | (add) | seven ablations tested against one shared baseline run; the no-need-gain champion was forced through the ladder |
| F-044 | Numbers | (add) | both halves rest on one run per cell: the flat stretch is a null with no power and the 0-to-0.5 step is one cell against one cell; at four seeds the no-injury-penalty cold champions kill 0.27, 0.44, 0.41, 0.13 against 0.19 (exploratory, same direction) |
| F-045 | Title | A bigger win bonus helps cold PPO and hurts warm REINFORCE | Across four survival ticks at one seed the warm REINFORCE team won fewer games at the larger win bonus in every tick, and cold PPO showed no consistent direction (corrected per 8.3 item 10) |
| F-045 | Numbers | cold PPO 52, 75 (p 0.028), 71 of 300; warm REINFORCE 79, 53 (p 0.014), 32 (p 1e-6) | the pooled 300-game figures are game-level and overdispersed (four configurations of one seed, phi 2.3 to 6.9 on 3 df), so their p-values are anti-conservative; by tick, descriptively (one seed, so no run-level test exists): warm REINFORCE win 20 against win 5 -19, -7, -15, -6, fewer at the larger bonus in every tick; cold PPO win 10 against win 5 +15, +4, +8, -4, no consistent direction; cold pooled rates run from below the 0.25 line to it, warm from the line to below it (corrected per 8.3 item 10) |
| F-045 | Limitations | (add) | twelve cells of one seed (four survival ticks by three win bonuses); a tick is a configuration, not a replicate, so no between-run test exists and none is proposed; replication at training seeds is required before "supported" (corrected per 8.3 item 10) |
| F-046 | Title | Health-potential shaping is robustly bad under the 0.10 rules | Health-potential shaping in place of the need-gain term is robustly bad for PPO under the 0.10 rules |
| F-046 | Grade | supported | confirmed for PPO (eight independently trained policies, each 0 of 75; 8e-12 under a per-run chance null; asymptotic Mann-Whitney with the tie correction against the other 80 frontier PPO runs p 1.5e-5, exact permutation p 4.7e-8 one-sided, 9.3e-8 two-sided, the eight potential runs being eight of the fourteen zeros among the 88 frontier PPO runs; every run below its paired control) (corrected per 8.3 item 1) |
| F-046 | Scope and Limitations | (add) | PPO learners with need_gain 0; the single warm REINFORCE run under the term won 26 of 75 against 21 (p 0.48), so the finding does not extend to warm REINFORCE; the no-need-gain ablation alone gave cold PPO 8 of 75, so the potential term and the missing need-gain term are not separated |
| F-047 | Title, Grade, Limitations | as published | RETRO_RUN_LEVEL_TESTS.md section 5's F-047 proposal (confirmed independently by auditor C) |
| F-048 | Numbers | 0, 4, 1, 0 of 75 at 0.9975; pooled 5 of 300 | add the population column: 0.093, 0.133, 0.080, 0.027 (mean 0.083, every team under the 0.25 line, t p 0.005) against the original 0.387; 5 of 300 below the 1-in-24 line (P 0.013) |
| F-048 | Limitations | (add) | a cross-regime non-replication (rules 0.10.3, budget 3,000, solo tournament added); the population column is the like-for-like measure |
| F-049 | Title | One frontier survivor held at a fifth seed and one dropped out | At a fifth seed warm PPO without the placement bonus stays above chance by run-level tests and cold PPO without the injury penalty does not; neither clears a 22-way correction at the run level |
| F-049 | Grade | supported | supported for the direction of warm PPO without placement (5 of 5 above 3.125; t p 0.020, mean 6.6, 95 percent 4.0 to 9.2; against the control paired t p 0.056, Welch 0.022, Mann-Whitney 0.032 exact, sign-flip floor 0.0625); preliminary for cold PPO without the injury penalty (t p 0.20, phi 1.90 on 4 df) (corrected per 8.3 items 5 and 6) |
| F-049 | Numbers | 33 of 375 (p 6e-5); 26 of 375 (p 0.009) | 33 of 375 (game-level p 6e-5, a pooled evaluation figure over five champions; run-level t p 0.020; the permutation floor 0.0625 x 22 exceeds 1); 26 of 375 (game-level p 0.009; quasi-binomial 0.052 two-sided, 0.026 one-sided, at phi 1.90 on 4 df; run-level t p 0.20) (corrected per 8.3 items 5 and 6) |
| F-049 | Limitations | no control comparison at five seeds | the imitation control at seed 22 is 3 of 75 (five-seed control 4, 2, 3, 5, 3); the two settings were given a fifth seed because they were the Bonferroni survivors, and both regressed at seed 22 (5 and 1 against four-seed means 7.0 and 6.25); seed 22 ran under 0.11 and seeds 16 to 21 under 0.10 |
| F-050 | Title | For cold PPO the discount hump is at 0.995, not 0.9975 | For cold PPO the discount hump at 0.995 is a pooled-count result that does not hold at the run level; for warm PPO 0.995 beats both neighbours at the run level (exploratory) |
| F-050 | Grade | supported | preliminary (four seeds, one seed carries the gap; overdispersed arms) |
| F-050 | Numbers | 21 against 5 of 300, Fisher p 0.002 | cold 0.995 10, 5, 2, 4 against 0.9975 0, 4, 1, 0: pooled Fisher p 0.002 (game level; phi 2.4 and 2.9 on 3 df); run level paired t p 0.16, sign-flip 0.125 (floor), Welch 0.10, Mann-Whitney 0.114 exact (0.08 asymptotic) (corrected per 8.3 items 5 and 6); against 0.98 (2, 3, 6, 2) Fisher 0.22, paired t 0.47; warm 0.995 (5, 8, 7, 7) against 0.9975 (3, 4, 4, 4) paired t p 0.005, against 0.98 (1, 3, 2, 2) p 0.0005 (exploratory) |
| F-051 | Grade | confirmed | preliminary for the generalisation across training runs (every six-copy cell shares seed 0; the imitation champion is one network measured repeatedly); the within-run contrast (0.03 and 0.06 against 0.64 kills per copy) is large and has no interval because per-game outcomes were not recorded |
| F-051 | Numbers | experiments 3 to 5 measured cold PPO at 0.03 to 0.08 repeatedly | experiments 3 and 4 at seed 0 measured cold PPO at 0.03 to 0.06 kills per copy; experiment 5's 44 solo cold PPO champions kill 0.01 to 0.53 a game (cells_frontier.csv), so the hider description is specific to the six-copy regime |
| F-052 | Title | The cold PPO champions among voters under the 0.10 rules are one kind | Seven of the eight sampled 0.10-rule cold PPO champions attack when hurt (86 to 100 percent of 32 to 67 hurt decisions) and kill 0.24 to 0.63 a game; the eighth made no combat decision, and a ninth cold champion with a behaviour vector (no_damage, seed 22, 0.11 rules, 1 of 75) is a hider |
| F-052 | Limitations | post hoc selection of 8 of 44 frontier cells | post hoc selection of 8 of 44 cells weighted toward winners (four 0.995 cells, the criterion passer, a 9-win and a 5-win champion), so the sample cannot show whether weaker cold champions are hiders; remove or qualify "the fourth paper's hider does not appear" |
| F-053 | Numbers | 0.28 of population games (p 0.08) | six copies 21 of 75 population games, 0.28, interval 0.19 to 0.39, one-sided p 0.31 against the line the code plays (0.25; p 0.08 against the documented 0.207); solo 7 of 75 (p 0.037 unadjusted among ten cells; Fisher p 0.53 against the control's 4) |
| F-053 | Title | (drop or qualify) | "won 0.28 of population games" followed by "at the 0.25 chance line" |
| F-054 | Numbers | (add) | all four cells are one run at seed 0, and the 64x32 champion is the same network in both experiments; the grade rests on the within-run fact that the 16-node copy met the criterion at 842 epochs, not on the tournament half (8 against 12, p 0.47) |
| F-055 | Title | PPO fine-tuning does best on the smallest network | On one seed the PPO fine-tuning champion's tournament wins fell with network size (18, 13, 10 of 75), not significantly (trend p 0.09, 18 against 10 Fisher p 0.14), and the ordering reversed for warm REINFORCE on the lessons (18, 22, 11) |
| F-055 | Limitations | (add) | the ppo_16 champion was warm-started from a 16-node imitation copy that won 0 of 75, so size and teacher quality are confounded |
| F-056 | Grade | supported | supported for "all-zero weights never learn" (design fact, two deterministic cells); preliminary for "Xavier over He" (one seed) |
| F-056 | Numbers | PPO 4 against 13 (p 0.06) | PPO He 4 against PPO Xavier 13 (Fisher p 0.037); the previously quoted p 0.06 is the He PPO champion against the Xavier imitation champion (4 against 12); the corrected p is smaller than the one quoted, so the correction does not weaken the comparison (classification unchanged; corrected per 8.3 item 10) |
| F-057 | Limitations | "no lesson lost" rests on one seed of five-game replays | the retention trend (survive 0.15 to 0.71 and 0.20 to 0.79) is one run per method on five-game panels in steps of 0.2 with no counterfactual; preliminary, and silent on whether growth caused it |
| F-058 | Numbers | 7 against 17 (p 0.043) | grown REINFORCE 7 against fixed 17 (p 0.043, Holm over the two comparisons 0.087); the REINFORCE pair also differs in training length (4,385 against 2,680 iterations) |
| F-059 | Numbers | 11 against 2 of 75 (p 0.017) | 11 against 2 of 75 (Fisher p 0.017, one trained policy against another on the same 75 seeds; 11 of 75 is p 0.0003 against chance for that champion); cross-reference RETRO_RUN_LEVEL_TESTS.md section 4 |
| F-061 | Grade | preliminary | preliminary for the learning failure; split out "speciation collapsed to one species (compatibility threshold at its floor 0.5)" as a design fact, supported |
| F-061 | Limitations | (add) | the survival peaks (0.17, 0.17, 0.20) are maxima over thousands of generations, not rates |
| F-062 | Annotation and Numbers | 2026-12-07 annotation | replace with the erratum note (ERRATUM_POPULATION_CHANCE.md 5.1); add one-sided binomial against 0.25: 22 of 75 p 0.23, 18 of 75 p 0.62, 13 of 75 p 0.96; 75 games detect only a team rate of 0.35 or more; the per-copy reading treats six copies of one network as exchangeable with voters |
| F-064 | Title | A field of cowards let cold PPO meet the criterion; a field of brawlers never let it hunt | On one seed cold PPO met the criterion against a coward field and never met a hunting bar against a brawler field |
| F-064 | Numbers | 12 of 75 | 12 of 75 among cowards (Wilson 0.09 to 0.26; no control policy was tournamented among cowards, so no chance line is established for that field) |
| F-064 | Limitations | (add) | the two tournaments are against different fields and do not compare; at seed 16 the frontier's cold learners spanned 0 to 10 of 75, so the field effect cannot be separated from seed noise without replication and a common control (7D) |
| F-065 | Reinterpretation | (add) | read every six-copy tournament figure against the population chance line 6/24 = 0.25 (ERRATUM section 2), not 1/24 and not the lesson's 6/29; against 0.25 the experiment-1-to-4 six-copy champions are mostly under chance (the seed-0 imitation champion's 12 of 75 one-sided p 0.043; the far-sighted cold PPO's 10 of 75 p 0.010) |
| F-067 | Numbers | (add; synthesiser) | 0 of 75 is below the 0.25 six-copy line (p 4e-10); team wins summed over the five learners by cell 5, 49, 42, 63 of 375 (q0.5_d3, q0.5_d6, q1.0_d3, q1.0_d6); the imitation contrast is one fixed network under two rule sets (evaluation-level), the learner effects one seed |
| F-068 | Numbers | 0 to 5 of 75 | solo 4, 0, 2, 4, 5 of 75, each at chance (two-sided binomial p 0.078 to 0.77); the six-copy population rates 10, 0, 10, 6, 4 of 75 are all below the 0.25 line (P at or below 0.0103 or smaller); imitation's best batch of 35 at 5 of 60 is what chance gives (P(best of 35 >= 5) 0.98) |
| F-069 | Limitations | no seed-level or random-effects analysis exists in scope | see analyses/RETRO_RUN_LEVEL_TESTS.md and this audit section 3.2: 22 distinct (setting, variant) groups of four seeds plus the one imitation control group (4, 2, 3, 5; phi 0.50; the same four champions appear under all eleven settings and were counted eleven times in the first version of this table); two groups (potential, cold and warm, all 0 of 75) have no phi; over the 21 distinct groups with a phi, 10 are above 1 and 11 at or below, median 1.00, maximum 3.51 (no_placement cold 0, 1, 5, 7), then 2.94 (kill_k2 cold), 2.92 (0.9975 cold), 2.86 (pareto win-20 cold), 2.37 (0.995 cold), 2.04 (pareto win-10 cold); each on 3 df; the 44 cold PPO runs have phi 2.52 on 43 df around the pooled rate; the imitation control is one set of four champions reused in all 22 comparisons (corrected per 8.3 items 2 and 5) |
| F-071, F-072 | Grade | confirmed | preliminary by the rubric's shared-seed clause (all eleven GA and NEAT runs are at seed 0; 2 team wins of 825 games, each run p 4e-10 below the 0.25 line); the owner may keep "confirmed" if differently configured seed-0 runs across four experiments count as replication; the choice is flagged, not made |
| F-076 | Title and Numbers | matched the graduated cold PPO | could not be distinguished from the graduated cold PPO at 75 games: 10 against 12 of 75 (Fisher p 0.82; difference -0.027, Newcombe -0.142 to +0.089, i.e. -10.7 to +6.7 wins; power 0.27 to detect a 7.5-win increase from 12 of 75, to 19.5, and 0.42 to detect a 7.5-win decrease, to 4.5, 4,000 draws each; corrected per 8.3 item 4); both teams under the 0.25 line (P 0.010 and 0.043) |
| F-078 | Limitations | (add; synthesiser) | sensitivity: the strong arm's mean deficit (-2.8) is carried by seed 21 (0 of 75); without it the difference is -0.5 (Welch p 0.84); the strong arm's between-run dispersion is phi 3.55 against the control's 1.74 (each on 4 df; corrected per 8.3 item 5); the ladder-stall half holds at the run level (entered beat 23 in 1 of 5 against 5 of 5, Fisher p 0.048; forced hunt 1 passive 4 of 5 against 0 of 5, p 0.048) |
| F-018, F-060, F-063 | all | as published | the texts of RETRO_RUN_LEVEL_TESTS.md section 5 and ERRATUM_POPULATION_CHANCE.md 5.2 (pending the owner) |
| README claims table | rows 1, 3, 4, 5 | as published | row 1 (fine-tuning beats the teacher): withdraw or mark unsupported; row 3 (warm beats cold for the GA): drop or add "not significant"; row 4 ("every PPO variant survived longer"): fails at lr 1e-2 on the sweep's own table; row 5 (PPO most stable): withdraw |
| TD-036 | status | open | close on the application of RETRO section 5 and this audit's section 6, with the note that no grade moves from supported to contradicted by reanalysis alone; the regrades from supported to preliminary are F-021, F-050, F-051 (from confirmed), F-071 and F-072 (from confirmed, owner's call); F-016 is no longer among them (corrected per 8.3 item 10) |

## 7. The auditors' data limits, verbatim

**Auditor A (F-001 to F-016).**

- Experiments 1 and 2 (F-001 to F-008, F-013 to F-015) have one trained policy per cell at seed 0; no between-run variance exists for any contrast, so no run-level test is possible and the 75-game intervals measure evaluation noise of one policy only.
- No per-game tournament outcome file exists for experiments 1 to 4 (summary.json stores the count 75; results/full_methods_20260903_025758 has only aggregates), so the shared 75 tournament seeds cannot be exploited by a paired game-level test (McNemar) and dependence between champions' samples cannot be measured.
- Dispersion anchors used in the F-001 sensitivity (phi 1.74, 2.0, 2.84) come from experiment 5/5b under the 0.10 rules and are not estimates for the 0.7/0.8 six-copy tournaments; they bound, they do not measure.
- F-016 has two runs per discount; the per-discount phi estimates have 1 df each and the 2+2 contrasts cannot fall below p 0.33 by exact permutation; the run-level trend test over 16 runs is the only run-level test with usable power and it is not significant for wins.
- F-011's 48 additional warm PPO runs are read from results/ (git-ignored, read-only) raw summary.json files, not from committed pages; they are all under the 0.10 rules with varied reward terms and share lr 1e-3, entropy 0.01, 4 update epochs; the eight seed-0 runs are the only warm PPO runs on the 0.7 to 0.9 rules.
- The experiment-1 slope p-values in trends.csv are least-squares fits to autocorrelated iteration series (lag-1 autocorrelation 0.90 for the warm PPO entropy series) and were not reanalysed beyond showing that; a block-bootstrap of trends was not attempted because the trend sign, not its p, is all the findings use.
- Experiment 6B is running, so nothing was trained or rerun; no validation or confirmation-batch data were reanalysed for F-001 to F-016 because those findings cite only tournament and ladder outcomes.

**Auditor B (F-017 to F-032).**

- Experiments 2, 3 and 4 (F-020 to F-026, F-032) have one training run per cell at seed 0 (the horizon block adds seed 1 for F-024); no between-run inference is possible for those findings and none was manufactured; their 75-game intervals are evaluation uncertainty of one champion each.
- No per-game tournament outcome file exists for any run (P2 is unbuilt), so the paired structure of two champions on the same 75 tournament seeds could not be exploited (McNemar-type tests), and every between-champion Fisher test remains unpaired.
- The per-batch confirmation counts behind F-019's '16 of 37 would have passed 8 of 60' and 'best batches 12 and 11' are not in the committed ledgers (promotions.csv carries aggregates), so that figure was not re-verified; results/ was not opened for it.
- F-023's 'best five-iteration mean 0.49' and F-028's judged values at exit (0.62, 0.26) are from the papers' learning rows, not from committed CSVs, and were not recomputed.
- Every run-level test at four units (F-028, F-029) has an exact permutation floor of 0.125; p-values below that come from the t distribution's normality assumption on 3 df.
- The F-017 trend test treats the five batch-size runs as units, but they share seed 16 (same initial weights and arena draws); it is a blocked trend at one seed.
- The F-027 Poisson range for the realised lucky count approximates a Poisson-binomial sum and inherits the ledger's assumptions (null tail at every attempt, independence across the attempts of a changing policy, window stage excluded).
- Six of the eleven frontier settings share byte-identical trajectories until inside hunt 1 passive (RETRO_LEARNING_DYNAMICS.md 3), so the F-028 hunt-1-passive count of 32 of 44 is partly duplicated; the distinct-trajectory count was not recomputed here.
- F-018 was not re-audited; its reanalysis is analyses/RETRO_RUN_LEVEL_TESTS.md.
- Scratch script and output: the session scratchpad and the session scratchpad; nothing under the repository was edited.

**Auditor C (F-033 to F-048).**

- Experiments 1 to 4 have one training run per cell (seed 0) except the horizon and lambda sweeps (seeds 0 and 1); for F-033, F-036, F-037, F-041, F-042, F-043, F-044 no between-run inference is possible and only within-evaluation intervals (75 games of one deterministic champion) are reported.
- All experiment-4 tournaments are six-copy population tournaments: a win is a population capture (F-065), the chance line is 0.25 (ERRATUM_POPULATION_CHANCE.md), and most of the cells the findings compare are at or below that line; solo-tournament numbers from experiment 5 are not comparable with them.
- The experiment-4 default cell (warm REINFORCE 21, cold PPO 18, warm PPO 12) is one run reused as the comparator by seven sweep scripts; every ablation and sweep p-value shares that single control.
- Pooled tests on the experiment-4 pages (pareto, schedules, kill) pool different configurations of one seed, not replicates; the dispersion among those cells is 2 to 7 times binomial where checked, so their pooled p-values are anti-conservative.
- No per-game or per-copy outcome data exist in the committed CSVs (P2 is being built), so within-run bootstraps and copy-level dependence corrections could not be computed; kill rates and draw shares are reported as published, from 30 replayed games of six dependent copies.
- The pre-0.10 count of 219 variants and 100 passes (F-034) cannot be reproduced from docs/results (TD-049); only the 0.10 side (118 learners, 4 passes) was verified.
- Learning-curve slope p-values on the result pages are OLS on autocorrelated training series and were not re-derived; they are flagged as non-inferential.
- Run-level tests at two runs per arm (horizon paired by seed) or four pairs have exact floors of 0.5 and 0.125; where a reported run-level p sits at its floor this is stated.
- F-047 was reanalysed independently in analyses/RETRO_RUN_LEVEL_TESTS.md; this audit recomputed and confirmed its figures rather than extending them.
- F-076 sits between F-035 and F-036 in FINDINGS.md but is outside the F-033 to F-048 brief and was not audited.
- Nothing was trained, run or edited; experiment 6B was running throughout.

**Auditor D (F-049 to F-064).**

- No per-game or per-copy outcome data exist for any finished tournament (P2 is not built), so no paired-by-game test (McNemar) across the shared seed panel 50000 to 50074, no interval on kills per copy, and no clustering correction for behaviour shares within replayed games is possible; every Fisher test on the pages treats paired evaluations as independent.
- Experiments 1 to 4 (F-051, F-054 to F-058, F-061, F-062) are one training run per cell at comparison seed 0; between-run inference is impossible and nothing in this audit changes that. Grades there rest on the rubric, not on tests.
- Four (five) runs per arm in experiments 5 and 5b (F-049, F-050, F-060, F-063): the exact permutation floor is 0.125 (0.0625), phi has 3 (4) degrees of freedom and its 95 percent interval spans roughly 0.4 to 16, so dispersion is poorly determined; the external anchors (phi 1.74, 2.0) from RETRO_RUN_LEVEL_TESTS.md were not re-derived here.
- Beta-binomial fits with four or five runs often sit at rho 0, where the LRT reduces to the pooled binomial LRT and is not an independent figure (flagged where it occurred: F-049 no_placement, F-050 0.98 arm).
- The quasi-binomial corrections are normal approximations and are optimistic at these small rates by one to three orders of magnitude relative to the exact binomial (RETRO section 0 item 4); the effective-sample-size exact binomial is given beside them where it mattered (F-049 no_damage).
- Seed 22 (F-049) ran under the 0.11 rules and seeds 16 to 21 under 0.10; the five-run tests pool champions selected by different procedures, which no test here corrects.
- F-051's clause 'experiments 3 to 5 measured cold PPO at 0.03 to 0.08 repeatedly' could not be traced to a frontier source (the frontier's 44 cold champions kill 0.01 to 0.53 a game); baseline_lessons was not read and may be the intended source.
- F-064's chance line among an archetype field has no control policy to anchor it; the audit could not estimate what a voting brain or the imitation champion wins among cowards or brawlers.
- F-060 and F-063 were not re-analysed, per the brief; their classifications and texts are those of RETRO_RUN_LEVEL_TESTS.md and ERRATUM_POPULATION_CHANCE.md, cited.
- Experiment 6B was running; no run folder under results/ was opened and nothing was trained, benchmarked or tested; all numbers come from the committed CSVs and pages under docs/.

**Auditor E (F-065 to F-078).** The structured return was truncated after F-065 and the reanalysis of F-066; its
data-limits list was not received. What its scripts state and what the synthesiser observed in rerunning them:
`audit_6a.py` is "read-only over results/; nothing is written into the repository" and reads the eleven 6A folders,
the four archived `batch64_s*` folders and `control_s22_*`, their `results.csv`, `promotions/promotions.csv` and
`runs/ppo_*/learning.json`; the archived controls lack the `extra_early_stopped` column, so the control's
early-stop share is undefined (NaN in `exp6a_runs.csv`) and only seed 22's is 0. `audit_small.py` reads committed
CSVs under docs/results only; its F-068 population counts are rounded from three-decimal rates (exact, since 1/75
exceeds the rounding); its F-069 phi table has 3 df per group; its F-071 list omits the three growth_neat NEAT runs
(0 of 75 each, from the README) and its F-076 power figure is a 4,000-draw simulation. F-070 and F-073 were not
scripted. The synthesiser did not open any other file under results/.

## 8. Critic's review (2026-12-11, adversarial, independent of the five auditors and the synthesiser)

Mandate: the owner's item 5 brief, read against RESEARCH_CHARTER.md, EXP6_DESIGN.md 1.2 to 1.6,
`analyses/RETRO_RUN_LEVEL_TESTS.md` section 0 and `designs/ERRATUM_POPULATION_CHANCE.md` section 2. Method: the
whole page was read; 24 reanalysed statistics spanning all five auditors were recomputed from the committed CSVs
with pandas 1.5.3 and scipy 1.16.2 (scripts `the session scratchpad`,
`part2.py`, `part3.py`; nothing under `results/` was opened; F-078's five-by-three table was taken from
`analyses/EXP6A_RESULTS.md` section 1.1, which the audit itself cites). Nothing but this file was edited; no git state
changed; 6B was running throughout. Sections 1 to 7 are left as the synthesiser wrote them, so that the corrections
below can be read against them; the knowledge-management agent should apply 8.3 together with section 6.

**Verdict.** The audit is sound in its method and in most of its arithmetic, and it can go to the owner with the
corrections in 8.3 applied. Twenty of the 24 recomputed statistics reproduce to the stated precision. Two numbers are
wrong as printed (F-046's Mann-Whitney p; F-069's median phi), one is mislabelled (F-038's "quadratic p 0.025"), one
is direction-dependent and the direction is not stated (F-076's power). Four classifications do not follow from the
rule the audit sets itself in sections 1 and 3.1: F-045 and F-016 are weakened or regraded by run-level tests that
the data cannot support, F-056 is "weakened" by a correction that makes its p smaller, and F-004 is weakened partly
by a cross-regime count. The chance lines, the permutation floors, the tally and the section-3 list counts are right.
Negative and inconclusive findings are kept. The audit does not overgeneralise in its prose, with one exception
(8.2, item 5) where it does to a single finding what section 3.2 says cannot be done.

### 8.1 Recomputed sample, by auditor

Every figure below was recomputed from the named file. "Match" means the audit's figure reproduces to its stated
precision.

| auditor | finding | statistic | audit | recomputed | source | match |
| --- | --- | --- | --- | --- | --- | --- |
| A | F-001 | Fisher 13 against 0; 22 against 7 (n = 1 run a side) | 0.0001; 0.003 | 0.00014; 0.0033 | `full_methods/results.csv`, `lessons_methods/results.csv` (`tournament_win_rate` x 75) | yes |
| A | F-001 | 13 and 22 of 75 against 0.25, two-sided | 0.14; 0.42 | 0.143; 0.423 | arithmetic | yes |
| A | F-002 | P(best of 16 reaches 22 of 75) at 0.16, 0.20; 22 against 13 | 0.04; 0.43; 0.12 | 0.042; 0.43; 0.122 | arithmetic | yes |
| A | F-008 | imitation six-copy teams 10, 16, 13, 15 of 75 against 18.75 (n = 4 seeds) | t -3.97, p 0.029 | t -3.97, p 0.029 | `frontier/cells_frontier.csv`, `pop_win` x 75 | yes |
| A | F-016 | per-seed REINFORCE wins at 0.98, 0.9979, 0.999; phi at 0.98 | 17, 8; 4, 3; 7, 2; 3.9 | same; 3.89 (1 df) | `horizon/cells.csv` | yes (df missing) |
| B | F-025 | Fisher 17 against 7; 17 of 75 P(<=) and P(>=) at 0.25 | 0.043; 0.38; 0.72 | 0.043; 0.38; 0.72 | arithmetic | yes |
| B | F-028 | warm minus cold forced at beat 3 by seed; paired t; cold minus warm at beat 1 | +5, +5, +5, +2, p 0.011; +4, +2, -1, +4, p 0.15 | same, p 0.011; same, p 0.153 | `frontier/cells_frontier.csv`, `forced` (whole-token match; a substring match for "beat 1" also catches "beat 11" and gives -2 at seed 20) | yes |
| B | F-029 | four passers 6, 8, 10, 12 of 75: mean, sd, t against 3.125 | 9.0, 2.58, p 0.020 | 9.0, 2.58, p 0.020 | FINDINGS.md F-029 Numbers; `crit` columns of the cells CSVs | yes; "three seeds" not verifiable (the three CSVs carry no seed column) |
| C | F-038 | long (0.995, 0.9975) against short (0.95 to 0.98) cold PPO: Welch, Mann-Whitney (4 against 6) | t 6.56, p 0.004; 0.0095 | t 6.56, p 0.0038; 0.0095 (the exact floor) | `horizon/cells.csv` | yes |
| C | F-038 | "quadratic over 16 runs p 0.025, peak 0.9968" | p 0.025 | model F(2, 13) 4.97, p 0.025 for wins on log(1 - g) and its square against a constant; the square term alone t -1.72, p 0.11; peak 0.9968 | `horizon/cells.csv` | number yes, label no (8.2 item 3) |
| C | F-038, F-039 | phi for two-run cells: PPO at 0.99 (20, 6); lambda 0.98 at 0.995 (1, 15) | 9.1; 13.7 | 9.12; 13.7, both 1 df | `horizon/cells.csv`, `horizon/lambda_cells.csv` | yes (df missing) |
| C | F-039 | lambda 0.99 (0, 2, 8, 1) against paired lambda 0.95 (22, 15, 11, 12): Welch, Mann-Whitney, sign-flip; lambda 0.98 diffs and Welch | 0.009; 0.029; 0.125; -21, 0, +6, +6; 0.65 | 0.009; 0.029; 0.125; same; 0.65 | `horizon/lambda_cells.csv`, `horizon/cells.csv` | yes |
| C | F-045 | warm REINFORCE win 20 minus win 5 by tick; paired t, Welch, Mann-Whitney; cold PPO win 10 minus win 5; paired t; Friedman; ANOVA | -19, -7, -15, -6; 0.033, 0.022, 0.029; +15, +4, +8, -4; 0.24; 0.78; F(2,6) 0.94, p 0.44 | all the same | `rewards_pareto/cells_pareto.csv` (runs `s<tick>_w<bonus>`) | yes (classification contested, 8.2 item 5) |
| C | F-045 | phi within a win-bonus column over the four ticks | 2.3 to 6.9 | cold 2.25, 2.43, 2.67; warm 0.52, 6.87, 5.13 (3 df each, over configurations) | same file | yes (df missing) |
| C | F-046 | eight potential PPO runs 0 of 75; Mann-Whitney against the other 80 frontier PPO runs; per-run chance null | 8 of 8; p 1.5e-7 (table), 2e-7 (section 6); 8.1e-12 | 8 of 8; asymptotic with ties 1.5e-5; exact permutation (14 zeros among 88; P(all eight drawn are zeros) = C(14,8)/C(88,8)) 4.7e-8 one-sided, 9.3e-8 two-sided; 8.1e-12 | `frontier/cells_frontier.csv` | p no (8.3 item 1) |
| D | F-049 | no_placement warm PPO 4, 8, 9, 7, 5: t against 3.125, interval, sign-flip; against the control 4, 2, 3, 5, 3 paired t, Welch, Mann-Whitney; no_damage cold 7, 9, 5, 4, 1: t, phi | 0.020, 4.0 to 9.2, 0.0625; 0.056, 0.022, 0.035; 0.20, 1.90 (p 0.107) | 0.020, 4.0 to 9.2, 0.0625; 0.056, 0.022, 0.032 exact; 0.20, 1.90 on 4 df (p 0.107) | `frontier/cells_frontier.csv`, `frontier/cells_frontier_s22.csv` | yes (Mann-Whitney 0.035 is the asymptotic value) |
| D | F-049 | no_damage "quasi-binomial 0.026" | 0.026 | pooled z 2.68; z / sqrt(1.90) gives 0.026 one-sided, 0.052 two-sided | arithmetic | one-sided among two-sided neighbours (8.3 item 6) |
| D | F-050 | cold 0.995 (10, 5, 2, 4) against 0.9975 (0, 4, 1, 0): paired t, sign-flip, Welch, Mann-Whitney, phi; pooled Fisher; warm paired t against 0.9975 and 0.98 | 0.16, 0.125, 0.099, 0.080, 2.37 and 2.92; 0.002; 0.005, 0.0005 | 0.156, 0.125, 0.099, 0.114 exact (0.080 asymptotic), 2.37 and 2.92 on 3 df; 0.002; 0.0052, 0.0003 | `frontier/cells_frontier.csv` | yes |
| D | F-053 | 21 of 75 one-sided against 0.25 and 0.207; Wilson; solo 7 of 75 against 1 in 24; Fisher 7 against 4 | 0.314, 0.081, 0.19 to 0.39; 0.037; 0.53 | 0.314, 0.082, 0.19 to 0.39; 0.037; 0.53 | `rewards2/cells_rewards2.csv` (`pop_win` 0.280 = 21 of 75) | yes |
| D | F-060 | mask on 10, 12, 2, 2 against off 0, 5, 9, 2: paired t, sign-flip, phi | 0.56, 0.75, 4.66 and 4.05 | 0.56, 0.75, 4.66 and 4.05 on 3 df | `legal_mask/cells_legal_mask_seeds.csv` | yes |
| E | F-078 | k_strong 8, 10, 2, 0, 7 against control 11, 9, 5, 12, 4: difference, Welch p, 95% interval, sign-flip, Mann-Whitney, Hedges g, phi (strong, control, mild), leave-one-seed-out; k_mild +1.8, interval, Holm; ladder Fisher tests | -2.8, 0.291, -8.52 to +2.92, 0.50, 0.31, -0.65, 3.55 / 1.74 / 0.92, -0.5 (p 0.84); +1.8, -2.93 to +6.53, 0.581; 0.048, 0.048 | every figure the same; phi on 4 df | `analyses/EXP6A_RESULTS.md` 1.1 (built from `results/exp6a_*`) | yes |
| E | F-076 | Fisher 10 against 12; Newcombe; 10 and 12 of 75 P(<=) at 0.25; power to detect 7.5 wins | 0.818; -0.142 to +0.089; 0.010, 0.043; 0.28 | 0.818; -0.142 to +0.089; 0.010, 0.043; 0.27 for 12 against 19.5 (an increase), 0.42 for 12 against 4.5 (a decrease), 4,000 draws each | `rewards2/cells_rewards2.csv`, `baseline_lessons`; simulation | yes, with the direction unstated (8.3 item 4) |
| E | F-069 | four-run frontier groups: count, phi above 1, median, maximum; 44 cold PPO phi | 31; 10; 0.69; 3.51; 2.52 | 33 (setting, variant) groups, of which the eleven imitation groups are the same four champions 4, 2, 3, 5 (phi 0.50) and two (potential cold and warm, all zeros) have no phi; over the 21 distinct groups with a phi: 10 above 1, 11 at or below, median 1.00, maximum 3.51 (no_placement cold 0, 1, 5, 7); 44 cold runs 2.52 on 43 df | `frontier/cells_frontier.csv` | median no (8.3 item 2) |
| E, synth. | F-071 | eleven GA and NEAT champions, team wins | 2 of 825 | 11 champions, 2 of 825; P(0 of 75 at 0.25) 4.3e-10 | the four `results.csv` of full_methods, lessons_methods, rewards_evolution, growth_evolution | yes |
| synth. | F-063 | champion rows under 0.25 | 185 of 188 | 188 rows with `pop_win`; 185 under, 0 at, 3 above | the ten cells CSVs with a `pop_win` column | yes |
| B | F-022 | P(at least 5 of 10) at 0.207, 0.25, 0.35, 0.5 | 0.038, 0.078, 0.249, 0.623 | 0.038, 0.078, 0.249, 0.623 | arithmetic | yes |
| D | F-056 | PPO He against PPO Xavier; imitation He against imitation Xavier | 4 against 13, p 0.037; 1 against 12, p 0.0023 | 4 against 13, 0.037; 1 against 12, 0.0023 | `initializers/results.csv` | yes (classification contested, 8.2 item 4) |
| synth. | tally; section 3 lists | 28 / 5 / 18 / 9 / 14 / 4; 3.1 has 42; 3.2 has 13; 3.3 has 22 distinct; 3.4 has 16 | same | parsed from this page's tables | yes |

Checked and right without a table row: the chance lines (0.25 for every six-copy tournament figure the audit reads;
0.207 only for the six-copy beat-23 lesson in F-020, F-022 and F-065, which is what the erratum's section 2 says;
1 in 24 for every solo figure); the permutation floors (0.125 at four pairs, 0.0625 at five, 0.029 for 4 against 4
unpaired, 0.0095 for 4 against 6, 0.33 for 2 against 2, each stated where it binds); F-049's "0.0625 x 22 exceeds
1"; F-078's fail-rule reading (the strong arm's interval -8.52 to +2.92 lies entirely below +5, the mild arm's
-2.93 to +6.53 does not).

### 8.2 Classifications that do not follow from the evidence, with the rule they break

The audit's own rule (section 1, last sentences; section 3.1, "Appropriate method"): where a finding has one run
per cell, no between-run test exists, none is manufactured, and the finding is classified by its unit. The owner's
vocabulary then gives "requires replication" with the within-run interval preserved. Four entries break this or an
adjacent rule.

1. **F-016 (auditor A): "regraded, supported to preliminary" rests on a test that cannot be run.** The regrade reason
   is "the tournament contrasts are significant only when games are pooled across the two runs, and the run-level
   trend in wins over 16 runs is not" and "Welch 2+2 p 0.29 (floor 0.33)". A 2-against-2 test has an exact floor of
   0.33 and cannot show significance whatever the data; its failure is not evidence against the finding. The
   rubric's own route to "supported" at two seeds is "two agreeing cells at different training seeds", and both
   seeds agree in direction at every long discount (17 against 4 and 7 at seed 0; 8 against 3 and 2 at seed 1;
   `horizon/cells.csv`). Auditor C applied exactly that reading to F-038 on the same file, the same two seeds and
   the same design and kept "supported (two seeds, same direction)". The two verdicts cannot both be right. The
   consistent classification is **unchanged** for F-016 (grade supported, for the direction), with the audit's
   text corrections kept: the pooled p-values labelled game-level at phi 3.9 on 1 df; the 28 uncorrected contrasts
   named; "0.98 and 0.995 indistinguishable" kept. If the owner prefers to require a run-level test at two seeds,
   F-038 falls to preliminary with it, and section 6's F-038 row and TD-036 row change accordingly. What the audit
   adds about F-016 at the run level (criterion met in 4 of 6 runs at 0.98 and below against 1 of 10 above; need-death
   share rho 0.62 over 16 runs) is additional support, not a reason to lower the grade.
2. **F-004 (auditor A): "weakened" is partly for a cross-regime reason.** Its two grounds are the settings confound,
   which the published entry already states under Limitations, and "under the 0.10 rules at four seeds warm PPO
   out-won cold PPO in 7 of 11 frontier settings pooled" (reproduced: 7 of 11, `frontier/cells_frontier.csv`,
   `frontier/pooled_tests.csv`). FINDINGS.md's preamble says counts across the two rule regimes are not comparable,
   and the audit treats the same kind of evidence as "cross-regime non-replication, stated as such" for F-040 and
   F-048 without weakening either. The within-regime evidence of F-004 is unchanged (Fisher 0.44, 0.009, 1.0
   reproduced; one run a side). The consistent classification is **requires replication**, with the frontier count
   recorded in Limitations as cross-regime context, exactly as the section 6 row already words it.
3. **F-038 (auditor C): "quadratic over 16 runs p 0.025" is the wrong label for the right number.** The 0.025 is the
   F-test of the two-term model (wins on log(1 - g) and its square) against a constant, F(2, 13) = 4.97: it says
   wins depend on the discount, which the long-against-short contrast already says. The hump itself is the square
   term, t = -1.72, p 0.11; the fitted peak 0.9968 reproduces. The classification "weakened" and the grade
   "supported, scoped" stand; the sentence in sections 2 and 6 should read "wins depend on the discount (model F
   p 0.025); the curvature that makes it a hump is not itself significant at 16 runs (p 0.11); fitted peak 0.9968",
   which also sharpens the audit's own point (iii) in section 2 that the peak's location is unresolved.
4. **F-056 (auditor D): "weakened" is the wrong label for a correction that strengthens the number.** The published
   "PPO 4 against 13 (p 0.06)" misattributes a p-value; the right Fisher p for PPO He against PPO Xavier is 0.037
   (reproduced), smaller than the one quoted. The direction is unchanged, the design-fact half is deterministic, and
   the comparison half is one seed. The classification is **unchanged (numbers corrected)**, or **requires
   replication** if the owner wants every one-seed comparison under that word; the proposed grade split (design
   fact supported; Xavier over He preliminary) is right either way.
5. **F-045 (auditor C): "weakened" by a blocked run-level analysis over cells that section 3.2 says are not
   replicates.** The twelve cells are one seed at four survival ticks and three win bonuses. Section 3.2 says of
   this finding "the pooled groups are different configurations of one seed, not replicates, which no dispersion
   correction repairs". The reanalysis then treats the four ticks as blocks and uses paired t, Friedman and a
   repeated-measures ANOVA across them to conclude "no run-level cold effect" and to retitle the finding. A tick is a
   configuration, not a replicate, so the "run-level" reading is manufactured from the same evidence that section
   3.1 says cannot support one; and the warm half's paired t p 0.033 rests on the same four configuration cells, with
   phi within the win-10 and win-20 columns at 6.9 and 5.1 on 3 df. The figures reproduce (8.1); their status is
   descriptive. What legitimately weakens F-045 is that the pooled 300-game Fisher tests treat four configurations
   as 300 independent trials at phi 2.3 to 6.9, so the published p-values are anti-conservative; that is a statement
   about the published test, not a new test. The consistent classification is **requires replication**, grade
   preliminary (already the grade), with the pooled p-values labelled game-level and overdispersed, the per-tick
   differences shown as the descriptive table they are, and the retitle softened to "across four survival ticks at
   one seed the warm REINFORCE team won fewer games at the larger win bonus in every tick, and cold PPO showed no
   consistent direction". The 0.25 reading of the pooled rates (cold from below the line to it, warm from the line
   to below it) stands.

Applying 1, 2, 4 and 5 changes the tally to: unchanged 30; strengthened 5; weakened 15; regraded 8; requires
replication 16; insufficient data 4; retracted 0; requires additional data 0. Section 6's TD-036 row then lists the
regrades from supported to preliminary as F-021, F-050, F-051 (from confirmed), F-071 and F-072 (from confirmed,
owner's call), without F-016.

Classifications checked and found to follow from the evidence: F-001, F-013, F-015, F-017, F-026, F-030, F-033,
F-041 to F-044, F-055, F-058, F-064 (requires replication, one run per cell, within-run intervals kept); F-006,
F-014, F-020, F-025, F-036, F-053, F-076 (weakened for a reason internal to the finding's own numbers: a false
"every", a missing statistic, a chance line, a within-run rise read as a difference, a power statement); F-021,
F-051, F-071, F-072 (regraded by the rubric's shared-seed clause, with F-071 and F-072 rightly left to the owner);
F-011, F-022, F-031, F-032, F-046 (strengthened by evidence that is in the files); F-035, F-037, F-070, F-073
(insufficient data). No finding was kept for a favourable reason: the unchanged entries in the one-run block
(F-002, F-003, F-007, F-010, F-054, F-059, F-061, F-062, F-067, F-068) all carry preliminary or unsupported grades
already, and the audit adds the chance-line reading rather than a new test.

### 8.3 Corrections applied (to be carried into sections 2, 3 and 6 by the knowledge-management agent)

1. **F-046, Mann-Whitney p.** Replace "p 1.5e-7" (section 2) and "p 2e-7" (section 6) with: "asymptotic Mann-Whitney
   with the tie correction p 1.5e-5; exact permutation p 4.7e-8 one-sided, 9.3e-8 two-sided (the eight potential
   runs are eight of the fourteen zeros among the 88 frontier PPO runs)". The verdict "confirmed for PPO with
   need_gain 0" is untouched; the per-run null 8.1e-12 reproduces.
2. **F-069, the phi table.** Replace "all 31 four-run frontier groups: 10 with phi > 1, median 0.69" with: "22
   distinct (setting, variant) groups of four seeds plus the one imitation control group (4, 2, 3, 5; phi 0.50; the
   same four champions appear under all eleven settings and were counted eleven times in the first version of this
   table); two groups (potential, cold and warm, all 0 of 75) have no phi; over the 21 distinct groups with a phi,
   10 are above 1 and 11 at or below, median 1.00, maximum 3.51 (no_placement cold 0, 1, 5, 7), then 2.94 (kill_k2
   cold), 2.92 (0.9975 cold), 2.86 (pareto win-20 cold), 2.37 (0.995 cold), 2.04 (pareto win-10 cold); each on 3
   df". The point of section 2 (ii), that RETRO's "no overdispersion except the legality block" is too narrow,
   becomes stronger: half of the distinct groups sit above binomial, and the five largest are all cold PPO.
3. **F-038, the quadratic.** Reword as in 8.2 item 3 in sections 2 and 6.
4. **F-076, power.** "power of 75 against 75 to detect 7.5 wins 0.28" becomes "power 0.27 to detect a 7.5-win
   increase from 12 of 75 (to 19.5), 0.42 to detect a 7.5-win decrease (to 4.5); 4,000 draws each". The
   classification and the "could not be distinguished from" wording stand.
5. **Degrees of freedom on every phi.** Section 2 prints phi without its df. Add them: F-016 3.9 (1 df); F-038 9.1 at
   0.99 (1 df; the "pooled within-discount 1.48" needs its df stated by auditor C, this review could not identify its
   grouping); F-039 13.7 (1 df); F-040 4.2 (2 df, three configurations of one seed); F-045 2.3 to 6.9 (3 df, four
   configurations of one seed); F-047 0.26 to 0.86 (3 df); F-029 0.84 (3 df); F-049 1.90 and 0.71 (4 df); F-050
   2.37 and 2.92 (3 df); F-060 4.66 and 4.05 (3 df); F-069 (3 df each, 43 df for the 44 cold runs); F-078 3.55, 1.74,
   0.92 (4 df). A phi on 1 df is not an estimate: given an observed 9.1 the 95 percent interval for the true phi
   runs from 1.8 to about 9,000, given 3.9 from 0.8 to about 4,000, given 13.7 from 2.7 to about 14,000. The two-run
   phis should be printed as "the two runs differ by more than binomial sampling allows" and nothing more
   quantitative. On 3 df an observed 2.9 spans 0.9 to 40; on 4 df an observed 1.9 spans 0.7 to 16 (RETRO section 0
   item 3 gives the same order for 1.18).
6. **Sidedness and method, stated once.** F-049's "quasi-binomial 0.026" is one-sided (two-sided 0.052) in a row
   whose other p-values are two-sided; print 0.052 or mark it one-sided. F-049's Mann-Whitney 0.035 and F-050's 0.080
   are asymptotic; the exact values are 0.032 and 0.114. Neither changes a verdict; the page should say which
   method each Mann-Whitney uses, since the exact one is what RETRO section 0 describes.
7. **Section 3.2's count of nine.** F-049's no_damage phi 1.90 (p 0.107 on 4 df) is listed among the nine where
   "the dispersion check fires (phi above about 2)". Move it to the non-firing list with F-047, F-049's
   no_placement arm and F-029, or change "nine" to "eight and one borderline".
8. **Vocabulary.** F-039's proposed grade "not supported for lambda 0.98" is not a FINDINGS.md grade. The rubric's
   words are confirmed, supported, preliminary, contradicted, unsupported. For the lambda-0.98 half (one run's 1 of
   75 against paired diffs -21, 0, +6, +6, Welch p 0.65) the fitting word is **unsupported** (stated without the
   evidence to bear it), or **preliminary** if the owner reads the four pairs as mixed rather than null. The other
   proposed grades use the rubric's words, with the qualifiers "for the direction", "for exactness", "as a screening
   null" and "split" that FINDINGS.md already uses.
9. **F-029, "three seeds".** The four passers are in `rewards2`, `batch_size`, `frontier` (kill_k2 s21) and
   `archetypes`; the first, second and fourth cells CSVs have no seed column, so the seed count could not be verified
   here and should be marked "(seeds per the run folders)" until auditor B's source is named. The arithmetic
   reproduces.
10. **Classifications.** F-016 to unchanged (text qualified); F-004 to requires replication; F-056 to unchanged
    (numbers corrected); F-045 to requires replication, with the retitle softened; tally and the TD-036 row as in
    8.2. The owner's alternative for F-016 and F-038 together is stated in 8.2 item 1.

### 8.4 What this review did not do

It did not recompute auditor A's F-011 (56 of 56 runs, which reads git-ignored `results/` summary files), B's
F-027 and F-031 (88 ledgers and 498 checkpoints), C's F-040 cross-regime means beyond the values printed, D's
beta-binomial fits, or E's F-066, F-067, F-068 and F-077 reproductions; those are accepted as reported with the
synthesiser's reconstruction caveat for F-066 onward. It did not open `results/`. It did not test the auditors'
narrative claims about which pages carry 0.207 beyond the erratum's list. It applied no change to FINDINGS.md, to
any results page or to sections 1 to 7 of this page.

## 9. Status

Body corrected 2026-12-11 against the critic's review (section 8). Every correction in 8.2 and 8.3 has been carried
into sections 1 to 6: the four classifications (F-004 and F-045 to requires replication; F-016 and F-056 to
unchanged), the tally (unchanged 30; strengthened 5; weakened 15; regraded 8; requires replication 16;
insufficient data 4; retracted 0; requires additional data 0; total 78), the two wrong numbers (F-046's Mann-Whitney
p, F-069's phi table), the F-038 label, the F-076 power by direction, the degrees of freedom on every phi in
section 2 (two-run phis on 1 df printed as "differ by more than binomial sampling allows"), the sidedness and
method of F-049's and F-050's figures, section 3.2's count, F-039's grade word and F-029's seed count. Each is
marked "(corrected per 8.3 item N)" where it stands. Section 8 is left as the critic wrote it; its 8.1 table and
8.2 tally describe the body as it stood before these edits.

Every classification and every proposed text in sections 2 and 6 is a proposal until the knowledge-management
agent applies it to FINDINGS.md with the original text preserved beside the change. Nothing in FINDINGS.md, in any
results page or in the README has been changed by this audit, its critic or this correction pass. The owner's open
choices are recorded where they arise: F-016 with F-038 (run-level test at two seeds or the rubric's two agreeing
cells, 8.2 item 1), F-056 (unchanged or requires replication for one-seed comparisons, 8.2 item 4), F-039's
lambda-0.98 half (unsupported or preliminary, 8.3 item 8), F-071 and F-072 (shared-seed clause, section 2).

What the audit does not cover (8.4, verbatim):

It did not recompute auditor A's F-011 (56 of 56 runs, which reads git-ignored `results/` summary files), B's
F-027 and F-031 (88 ledgers and 498 checkpoints), C's F-040 cross-regime means beyond the values printed, D's
beta-binomial fits, or E's F-066, F-067, F-068 and F-077 reproductions; those are accepted as reported with the
synthesiser's reconstruction caveat for F-066 onward. It did not open `results/`. It did not test the auditors'
narrative claims about which pages carry 0.207 beyond the erratum's list. It applied no change to FINDINGS.md, to
any results page or to sections 1 to 7 of this page.
