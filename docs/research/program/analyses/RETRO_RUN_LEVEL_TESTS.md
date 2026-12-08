# Retrospective: the experiment-5 and 5b tests redone with the run as the unit

Status: exploratory, 2026-12-08, track D round 2. Answers TD-036 (RQ-054). Nothing was trained or
rerun; every number comes from `docs/results/batch64/cells_batch64.csv`,
`docs/results/frontier/cells_frontier.csv`, `cells_frontier_s22.csv`,
`docs/results/legal_mask/cells_legal_mask_seeds.csv` and the fifth 64-game control
`results/control_s22_20261207_233152/results.csv` (4 of 75). Script and full tables:
[scripts/retro_run_level/run_level_tests.py](scripts/retro_run_level/run_level_tests.py),
[run_level_tests.csv](scripts/retro_run_level/run_level_tests.csv) (243 test rows),
[runs.csv](scripts/retro_run_level/runs.csv) (one row per champion). The script reproduces every published
figure it corrects (5.4e-9, 0.001036, 0.001095, 7.2e-5, 0.1491, 0.0405) before correcting it.

## 0. The problem, and what "run level" means here

The published tests pool four 75-game tournaments into 300 games and treat the games as independent
Bernoulli trials. One trained policy plays all 75 games of a tournament, and the tournament is
deterministic given the champion (`EXP6_STATS_REVIEW.md` 2.3), so the 75 games are 75 looks at one
champion, not 75 draws. The unit is the run (`EXP6_DESIGN.md` 1.2). A pooled test is anti-conservative
exactly when champions differ more than binomial sampling allows (overdispersion); if they do not, the
pooled p is right and the run-level t-test is merely underpowered.

So each comparison below is reported four ways, and the reader needs all four:

1. **Run-level tests, runs as units.** One-sample or paired t (3 df at four runs), exact sign-flip
   permutation and Wilcoxon for paired data, Welch and Mann-Whitney for unpaired. With four pairs the exact
   permutation and Wilcoxon cannot go below p 0.125 two-sided (2 of 16 sign patterns), and with five pairs
   not below 0.0625. These tests are honest about the unit and weak about everything else.
2. **The published pooled test** (binomial or Fisher on games).
3. **A dispersion check**: is the between-run variance of wins larger than binomial 75 p (1 - p)?
   Reported as phi = Pearson chi-square / df (1 is binomial) with its chi-square p. On 3 df phi is badly
   estimated: the 95 percent interval for a true phi, given an observed 1.18, runs from 0.4 to 16.
4. **Corrected pooled tests**: quasi-binomial (the pooled z divided by sqrt(phi), left as published when
   phi is at or under 1) and a beta-binomial likelihood-ratio test (rate free against the null rate, with
   the intra-run correlation rho fitted). Because phi from four runs is unreliable, each pooled z is also
   shown at two external anchors from `EXP6_STATS_REVIEW.md` 1.1: phi 1.74 (the five known 64-game
   controls) and phi 2.0 (the frontier's cold residual). The corrected figures are normal approximations, and at
   these rates the normal tail is far smaller than the exact binomial (37 of 300 against 1 in 24: normal 7e-13,
   exact 5.4e-9; 28 of 300: 4e-6 against 7e-5), so a corrected p at an anchor is optimistic by about that factor.
   Where that changes a conclusion the text also gives an effective-sample-size exact binomial (wins and games
   both divided by phi), which is a cruder correction in the conservative direction.

Chance for the solo tournament is 1 in 24 (3.125 of 75; the binomial at this rate reproduces the
page's 5.4e-9). "Default-like" frontier settings are my choice of the six that keep every default reward
term and change only a weight or the discount (decay1_kill2, the three decay2_kill2 discounts, kill_k2,
kill_k3; 24 cold runs); the other five remove a term or restructure the reward.

## 1. Cold PPO at 64 games per update: solo wins 11, 9, 5, 12 (mean 9.25, sd 3.10)

| Comparison | Run-level tests | Published pooled | Dispersion | Corrected pooled |
| --- | --- | --- | --- | --- |
| Against chance 3.125 | t 3.96, p 0.029, mean 95 percent interval 4.3 to 14.2 (4 runs); sign-flip p 0.125 (the floor); Wilcoxon p 0.125 | binomial 37 of 300, p 5.4e-9 | phi 1.18, p 0.31 (var 9.6 against binomial 8.1) | quasi z 6.5, p 4e-11; beta-binomial LRT 12.1, p 5e-4, rho 0; at phi 1.74 p 4e-8, at 2.0 p 3e-7 |
| Against the criterion null 0.072 (5.4 of 75) | t 2.49, p 0.089; sign-flip p 0.25 (one run, 5, is under 5.4); Wilcoxon p 0.25 | p 0.0010 | as above | quasi z 3.2, p 8e-4; beta-binomial p 0.015; at phi 1.74 p 0.005, at 2.0 p 0.008 |
| Against the imitation control 4, 2, 3, 5 (same seeds; diffs +7, +7, +2, +7) | paired t 4.60, p 0.019, diff 5.75, interval 1.8 to 9.7; sign-flip p 0.125 (floor); Wilcoxon p 0.125; Welch t 3.43, p 0.026, interval 1.1 to 10.4 (4+4); Mann-Whitney U 15.5, p 0.057 | Fisher 37 against 14, p 0.0011 | pooled phi 0.84 (control phi 0.50) | no correction (phi under 1): Fisher stands; beta-binomial LRT 8.6, p 0.0033; at phi 1.74 p 0.011, at 2.0 p 0.017 |
| Against the frontier's 44 cold runs (mean 3.25, sd 2.80) | Welch t 3.74, p 0.026, diff 6.0, interval 1.3 to 10.7 (4+44, df 3.5); Mann-Whitney U 163.5, p 0.0047 | Fisher 37 against 143 of 3,300, p 1e-7 | frontier phi 2.52 around its pooled rate, p 2e-7 (between settings, expected) | quasi z 3.9, p 9e-5; beta-binomial p 0.0020, rho 0.023; at phi 1.74 p 4e-6 |
| Against the 24 default-like cold runs (mean 3.67) | Welch t 3.41, p 0.030, interval 0.9 to 10.2 (4+24); Mann-Whitney U 89, p 0.0072 | Fisher 37 against 88 of 1,800, p 4e-6 | pooled phi 1.92 | quasi p 3e-4; beta-binomial p 0.0019 |
| Against cold PPO at discount 0.995, 10, 5, 2, 4 (same seeds, the closest single setting) | paired t 2.72, p 0.073 (diffs +1, +4, +3, +8); sign-flip 0.125; Welch p 0.13; Mann-Whitney p 0.20 | Fisher 37 against 21, p 0.037 | pooled phi 1.78 | quasi p 0.097; beta-binomial p 0.070 |
| Against no_damage cold 7, 9, 5, 4 (the frontier's best cold, same seeds) | paired t 1.57, p 0.22 (diffs +4, 0, 0, +8); sign-flip 0.50; Welch p 0.17; Mann-Whitney p 0.20 | Fisher 37 against 25, p 0.14 | pooled phi 1.02 | quasi p 0.11; beta-binomial p 0.11 |
| Five runs with `control_s22` (4 of 75; run on 0.12.1 with the configuration field for field identical to the 0.11.1 cells, `EXP6_CONTROL_REUSE.md`): 11, 9, 5, 12, 4, mean 8.2, sd 3.56 | against chance t 3.18, p 0.033, interval 3.8 to 12.6 (5 runs); sign-flip p 0.0625 (floor). Against the 44 frontier cold: Welch t 3.00, p 0.034; Mann-Whitney p 0.0075 | 41 of 375, p 3e-8 | phi 1.74 (the stats review's anchor, recovered) | quasi p 3e-7; beta-binomial p 0.001 |

What this says. The four 64-game champions are above chance and above the control by every run-level test
that is not bounded at 0.125, at the 0.05 level and no better: the p-values against the control run from
0.019 (paired t) to 0.057 (Mann-Whitney), against chance 0.029, and against the 44 frontier cold champions
0.005 to 0.026. Nothing at the run level approaches the experiment-wide line of 0.00104 that the page
measured its Fisher p 0.0011 against; with four runs nothing could. The claim "p 0.001 against the
criterion's own null of 0.072" does not hold at the run level (t p 0.089): one of the four champions
(5 of 75) is under that null and the mean's interval, 4.3 to 14.2, contains 5.4.

The dispersion check is the surprise. The four 64-game runs vary 1.18 times binomial (p 0.31) and the four
control runs 0.50 times; the data from these eight runs do not show the overdispersion that would make the
pooled Fisher p wrong, and the beta-binomial fits rho at 0. The published p 0.0011 is therefore not refuted
by these runs; it rests on a dispersion estimate with 3 df. At the external anchors the same comparison is
p 0.011 (phi 1.74) and 0.017 (phi 2.0), which is where I would put the honest figure: the five-run
64-game set itself has phi 1.74, and the frontier's 44 cold champions, the largest same-method set, have
phi 2.5 (though part of that is between settings).

The comparison that matters for "best cold setting" is against the frontier's cold runs, and it is the
one that holds best at the run level: mean 9.25 against 3.25 of 75 over 44 runs, Mann-Whitney p 0.005,
Welch p 0.026, and it survives any phi up to 2.5 (quasi p 9e-5). Against the single closest frontier
setting, or against the frontier's best, four pairs cannot separate them (p 0.07 to 0.22). TD-039's point
stands on top of all this: those 44 runs were trained under 0.10.3 and the 64-game runs under 0.11.1.

## 2. The population (six-copy) rates: 21, 15, 18, 21 of 75 (0.28, 0.20, 0.24, 0.28; mean 18.75, sd 2.87)

| Comparison | Run-level tests | Published pooled | Dispersion | Corrected pooled |
| --- | --- | --- | --- | --- |
| Against the documented line 0.207 (15.5 of 75) | t 2.25, p 0.11, interval 14.2 to 23.3 (4 runs); sign-flip p 0.25 (one run at 15 is under); Wilcoxon 0.25 | 75 of 300, p 0.040 one-sided | phi 0.59, p 0.62 | no correction; beta-binomial p 0.075; at phi 1.74 p 0.081 |
| Against the line the code plays, 0.25 (18.75 of 75; TD-071) | t 0.00, p 1.0; mean exactly 18.75 | p 0.52 | as above | p 0.5 |
| Against the imitation teams 10, 16, 13, 15 (same seeds; diffs +11, -1, +5, +6) | paired t 2.13, p 0.12, interval -2.6 to 13.1; sign-flip p 0.25; Wilcoxon 0.25; Welch t 2.69, p 0.036, interval 0.5 to 10.0 (4+4); Mann-Whitney p 0.11 | Fisher 75 against 54, p 0.047 | pooled phi 0.61 | no correction; beta-binomial p 0.037; at phi 1.74 p 0.11 |
| Against the frontier's 44 cold teams (mean 6.3 of 75, sd 4.1) | Welch t 7.96, p 0.0011, diff 12.4, interval 8.2 to 16.7 (4+44, df 4.2); Mann-Whitney U 176, p 0.0010 | Fisher 75 against 278 of 3,300, p 7e-16 | pooled phi 2.70 (the 44 frontier teams alone 2.84) | quasi z 5.6, p 2e-8; beta-binomial LRT 14.1, p 2e-4; at phi 2.0 p 6e-11 |
| Against the 24 default-like cold teams (mean 7.3) | Welch t 7.24, p 0.0014, interval 7.2 to 15.7 (4+24); Mann-Whitney p 0.0017 | p 8e-12 | pooled phi 1.42 | quasi p 3e-10; beta-binomial p 3e-6 |

What this says. "At or above the population chance line" falls at the run level against the documented
line (t p 0.11; one of four teams under it) and was already exactly at the line the code plays (0.25,
F-063's annotation and TD-071). Against the imitation teams it is weak (paired t p 0.12, Welch 0.036,
Mann-Whitney 0.11): one seed (19) went the other way. The one population result that holds at the run
level by a wide margin is new to this page: the four 64-game teams win 12.4 more of 75 than the frontier's
cold teams (Welch p 0.001, Mann-Whitney p 0.001; every 64-game team, 15 to 21 of 75, is above every one of the 44 frontier
cold teams, at most 14, so U is at its maximum of 176). The 64-game teams are the only cold teams at the code's chance line; every frontier
cold team is under it. That is consistent with F-070 (a different kind of champion) and is exploratory:
the comparison crosses the 0.10/0.11 rule change (TD-039).

## 3. The frontier's three Bonferroni survivors (F-047), at the run level

Control at the same seeds: 4, 2, 3, 5 (phi 0.50).

| Cell, wins by seed 16, 19, 20, 21 | Against chance, run level | Bonferroni over 22 (the page's count) | Against the control, run level | Published | Dispersion |
| --- | --- | --- | --- | --- | --- |
| no_placement warm 4, 8, 9, 7 (mean 7.0, sd 2.16) | t 3.59, p 0.037, interval 3.6 to 10.4; sign-flip 0.125 (floor) | t p x 22 = 0.82; the permutation floor 0.125 x 22 exceeds 1 | diffs 0, +6, +6, +2: paired t 2.33, p 0.10; sign-flip 0.25; Welch p 0.040; Mann-Whitney p 0.11 | binomial p 7e-5 (Bonferroni-significant); Fisher against control p 0.036 | phi 0.74, p 0.53; corrected pooled p unchanged; at phi 1.74 p 3e-4 against chance, 0.089 against control |
| decay2_kill2_g0.995 warm 5, 8, 7, 7 (mean 6.75, sd 1.26) | t 5.76, p 0.010, interval 4.7 to 8.8; sign-flip 0.125 | p x 22 = 0.23 | diffs +1, +6, +4, +2: paired t 2.93, p 0.061; sign-flip 0.125; Welch t 3.61, p 0.011, interval 1.0 to 5.5; Mann-Whitney p 0.057 | p 1.7e-4; Fisher p 0.051 | phi 0.26, p 0.86; at phi 1.74 p 7e-4 against chance, 0.11 against control |
| no_damage cold 7, 9, 5, 4 (mean 6.25, sd 2.22) | t 2.82, p 0.067; sign-flip 0.125 | p x 22 = 1 | diffs +3, +7, +2, -1: paired t 1.66, p 0.19; sign-flip 0.25; Welch p 0.087; Mann-Whitney p 0.11 | p 9.1e-4; Fisher p 0.097 | phi 0.86, p 0.46; at phi 1.74 p 0.003 against chance, 0.17 against control |
| no_placement warm with the fifth seed, 4, 8, 9, 7, 5 (F-049; seed 22 under 0.11) | t 3.75, p 0.020, interval 4.0 to 9.2 (5 runs); sign-flip p 0.0625 (floor) | p x 22 = 0.44 | diffs 0, +6, +6, +2, +2: paired t 2.67, p 0.056; Welch p 0.022; Mann-Whitney p 0.032 | 33 of 375, p 6e-5; Fisher against 17 p 0.027 | phi 0.71 |
| no_damage cold with the fifth seed, 7, 9, 5, 4, 1 | t 1.53, p 0.20; sign-flip 0.25 | 1 | diffs +3, +7, +2, -1, -2: paired t p 0.32; Welch p 0.27 | 26 of 375, p 0.0086 | phi 1.90, p 0.11; quasi p 0.026; beta-binomial p 0.080 |

What this says. "Beat chance after Bonferroni" does not survive the run level in any of the three cells:
with four runs the smallest corrected p available is 0.23, and that is the endgame-bonus cell, whose four
champions are the most uniform in the whole frontier (5, 8, 7, 7; phi 0.26). The direction survives
without exception: all 12 champions of the three cells, and the 13th and 14th at seed 22, are above 3.125
except the no_damage seed-22 champion (1). "None beats the imitation control" stands and is now stronger:
the paired tests give p 0.06 to 0.19 and the permutation floor is 0.125. The dispersion checks are at or
under binomial in all three cells, so the published binomial p-values are not shown to be inflated by
these data; they are shown to rest on four champions whose spread has 3 df. At the five-control anchor
(phi 1.74) the normal-approximation figures keep the first two under the page's Bonferroni line of 0.0023 (3e-4,
7e-4) and not the third (0.003); the effective-sample-size exact binomial at the same phi puts all three over it
(0.0024, 0.0059, 0.013), so whether any survivor clears the line at that anchor depends on the approximation.

## 4. The legality mask (F-059, F-060): on 10, 12, 2, 2 against off 0, 5, 9, 2

| Comparison | Run level | Published | Dispersion | Corrected pooled |
| --- | --- | --- | --- | --- |
| Mask on against chance | t 1.28, p 0.29, interval -1.9 to 14.9 (4 runs; sd 5.26); sign-flip p 0.50; Wilcoxon 0.63 | 26 of 300, p 0.0004 | **phi 4.66, p 0.0029** (var 27.7 against binomial 5.9) | quasi z 1.81, p 0.035; beta-binomial LRT 3.0, p 0.082, rho 0.040; at phi 1.74 p 0.0016 |
| Mask off against chance | t 0.45, p 0.69; sign-flip 0.75 | 16 of 300, p 0.19 | **phi 4.05, p 0.0069** | quasi p 0.31; beta-binomial p 0.64 |
| On against off (same seeds; diffs +10, +7, -7, 0) | paired t 0.66, p 0.56, interval -9.6 to 14.6; sign-flip p 0.75; Wilcoxon p 0.75 (3 non-zero pairs, floor 0.25); Welch t 0.76, p 0.48, interval -5.7 to 10.7; Mann-Whitney U 11, p 0.49 | Fisher 26 against 16, p 0.149 | pooled phi 4.35 | quasi z 0.77, p 0.44; beta-binomial LRT 0.78, p 0.38; at phi 1.74 p 0.23 |

What this says. This is the one block where the dispersion check fires: both arms vary four to five times
binomial (p 0.003 and 0.007), which is what the +10, +7, -7, 0 pattern already said. F-060's headline
(same direction, not significant) stands and is weaker at the run level (p 0.44 to 0.75, against the
published 0.149). The one published figure that falls is the clause "mask-on p 0.0004 against chance":
with the observed dispersion it is p 0.035 (quasi-binomial, normal approximation), 0.13 (effective-sample-size
exact binomial), 0.08 (beta-binomial) or 0.29 (t on four runs); two of the four masked champions are at chance (2 of 75). F-059 (one seed, preliminary) is
untouched by this page.

## 5. Verdicts, proposed regrades, and TD-036

Every verdict is exploratory and rests on four runs (five where stated). "Stands" means the direction
and the published grade survive the run-level tests; "weakens" means the direction survives at the 0.05
level but a stated p-value or corrected claim does not; "falls" means the stated claim is not supported
with the run as the unit.

| Published claim | Verdict | Run-level figure that decides it |
| --- | --- | --- |
| F-018: 64-game cold PPO is the best cold setting of 5 and 5b at four seeds; "p 0.0011 against the control at the experiment-wide line"; "p 0.001 against the 0.072 null" | **weakens** | best cold setting stands (mean 9.25 against 3.25 over 44 frontier cold runs, Mann-Whitney p 0.005, Welch p 0.026); against the control p 0.019 to 0.057 (4+4), not 0.0011, and nothing reaches 0.00104; against the 0.072 null t p 0.089 |
| F-063: the batch64 teams are the first at or above the population chance line (p 0.04 uncorrected) | **falls** against the documented line (t p 0.11; one of four teams under) and was already exactly at the code's line (0.25); new exploratory observation: 12.4 more of 75 than the 44 frontier cold teams (Welch p 0.001, Mann-Whitney 0.001) | |
| F-047: three of 22 pairs beat chance after Bonferroni; none beats the control | **weakens**: "after Bonferroni" falls (run-level corrected p 0.23, 0.82, 1.0; permutation floor 0.125 x 22); direction stands (12 of 12 champions above chance; uncorrected t p 0.010, 0.037, 0.067); "none beats the control" stands and is stronger (paired p 0.06 to 0.19) | |
| F-060: the mask's four-seed gap is in the same direction and not significant; mask-on p 0.0004 against chance | **stands** (paired t p 0.56, sign-flip 0.75); the "p 0.0004 against chance" clause **falls** (phi 4.66, p 0.003; corrected p 0.035 to 0.29) | |
| F-069: the pooled tests treat games as independent | **stands** as a methods fact; the data of the four-run groups show no overdispersion (phi 0.26 to 1.18) except the legality block (4.1 to 4.7), so the pooled p-values of blocks 1 to 3 are not shown to be inflated, only to rest on 3 df | |

Proposed regrade text for `FINDINGS.md` (a proposal; not applied):

- F-018, Grade: supported, for "best cold setting at four seeds" (run level: Mann-Whitney p 0.005 and
  Welch p 0.026 against the frontier's 44 cold runs; against the control paired t p 0.019, Welch 0.026,
  Mann-Whitney 0.057, 4+4). Limitations, add: "the pooled p 0.0011 against the control and p 0.001 against
  the 0.072 null are game-level figures; with the run as the unit they are 0.02 to 0.06 and 0.09
  (`analyses/RETRO_RUN_LEVEL_TESTS.md` section 1), and no run-level test at four runs can reach the
  experiment-wide line."
- F-063, Grade: preliminary, and Numbers, replace "75 of 300, 0.25, p 0.04 uncorrected" with "75 of 300,
  0.25, exactly the line the code plays (TD-071); against the documented 0.207 line t p 0.11 over four
  teams; the teams are 12.4 of 75 above the frontier's 44 cold teams (Welch p 0.001, exploratory, crosses
  the 0.10/0.11 rule change)". `designs/ERRATUM_POPULATION_CHANCE.md` 5.2 proposes a fuller rewrite of F-063 at
  grade supported (188 champion rows under the 0.25 line); if the erratum lands first, this page's text is a
  Numbers addition to that rewrite, and the grade is the erratum's call.
- F-047, Grade: supported for the direction and "none beats the control"; retitle "Three of 22 pairs beat
  chance by the pooled binomial after Bonferroni; at the run level none clears the correction (t p x 22
  0.23, 0.82, 1.0 over four runs) and none beats the imitation control (paired p 0.06 to 0.19)". Limitations,
  replace "games pooled across seeds as independent" with "within-cell dispersion at or under binomial
  (phi 0.26 to 0.86, 3 df), so the pooled p is not refuted but rests on four champions".
- F-060, Numbers: replace "mask-on p 0.0004 against chance" with "mask-on 26 of 300 is p 0.29 by t over
  four runs and 0.035 to 0.13 with the observed dispersion (phi 4.7, p 0.003)"; add "paired t p 0.56,
  exact sign-flip p 0.75 (diffs +10, +7, -7, 0)".
- F-069, Limitations: replace "no seed-level or random-effects analysis exists in scope" with "see
  `analyses/RETRO_RUN_LEVEL_TESTS.md`; the four-run groups of blocks 1 to 3 show no overdispersion and the
  legality block shows phi 4 to 5".

TD-036. Its proposed resolution is "reanalyse with the seed as unit (exact tests on per-seed rates or a
beta-binomial) and add the result beside the pooled numbers". The first half is done here for every test
the item names (`pooled_tests.csv`, the batch64 page, the legality page). The second half is an owner edit
of three pages and five findings, listed above. I recommend closing TD-036 on that edit, with this note:
the reanalysis changes the grade of no finding from supported to contradicted; it qualifies two stated
p-values as game-level figures (0.0011 and 0.001 on the batch64 page, kept with the run-level figures beside them),
replaces one (0.0004 on the legality page), and removes one "after Bonferroni" and one "at or above the line". What it cannot do is settle whether the 64-game setting beats the control by a
corrected margin: four pairs bottom out at p 0.125, phi has 3 df, and the comparator runs were trained
under the other rule set. That is TD-039 and experiment 6E (eight against eight under one rule set, which
the stats review powers at 5.4 wins for sd 3.56), and it stays open.

## 6. Gotchas

- Chance is 1 in 24 (3.125 of 75), as the result pages state it.
- The quasi-binomial correction is one-sided for the chance tests (as the pages report them) and two-sided
  for the between-arm tests. When the estimated phi is at or under 1 the published exact p is shown
  unchanged rather than a normal approximation, which at these small rates would be anti-conservative.
- The beta-binomial fits rho by maximum likelihood with four or eight runs; a rho of 0.000 means the fit
  sat at the boundary, where the LRT reduces to the pooled binomial LRT. Treat its p as a pooled figure
  then, not an independent one.
- The 44-run frontier comparison pools eleven settings, so its phi of 2.5 is partly between-setting
  variance; the 24-run default-like subset (phi 1.9) and the stats review's two-way residual (ratio 2.0)
  are the fairer anchors, and the conclusions in section 1 do not change between them.
- Welch's t with 4 against 44 has 3.5 df: its p is driven by the four, as it should be.
- `control_s22` is a 64-game cold PPO run on 0.12.1 (configuration identical to the 0.11.1 cells,
  `EXP6_CONTROL_REUSE.md`) and was added as a fifth run only in the rows that say so. The five-seed frontier rows cross the 0.10/0.11 rule change (F-049's limitation).

## 7. Review (2026-12-08, independent cross-check)

Verdict: the numbers stand. The script was rerun (`MPLBACKEND=Agg`, 243 rows, no change to the committed CSVs)
and every figure in sections 1 to 4 matches its row; the six published figures it reproduces are the ones on
`docs/results/batch64/README.md` (5 x 10^-9, 0.001, 0.0011, 0.04), `docs/results/frontier/pooled_tests.csv`
and `paper.md` (7e-5) and `docs/results/legal_mask/README.md` (0.149). Recomputed independently with pandas and
scipy: Mann-Whitney U 163.5 p 0.0047 and Welch t 3.74 p 0.026 (4 against 44, means 9.25 and 3.25); paired t
p 0.0193 and exact sign-flip 2 of 16 = 0.125 on diffs +7, +7, +2, +7; t against 5.4 of 75 p 0.0887; phi 1.18,
4.66 and 4.05; the control comparison at phi 1.74 and 2.0 p 0.0107 and 0.0173; t p x 22 = 0.82, 0.23, 1.0; the
phi interval 0.38 to 16.4 on 3 df. Every F- and TD- id cited exists with the meaning used; every regrade is
labelled a proposal; no grade is proposed as contradicted; the solo line is 1 in 24 and the population line is
tested at both 0.207 and 0.25.

Fixes applied to this page:

- High. Section 2: the frontier cold teams' sd is 4.1 (4.06 from the CSV), not 4.6; and no frontier cold team
  reaches a 64-game team (maximum 14 against minimum 15, U 176 of 176), where the text said "except four".
- High. Section 1 row 8 and gotchas: `control_s22` ran on 0.12.1 (`complete.json`, `EXP6_CONTROL_REUSE.md`),
  not 0.11.1; the configuration is identical, so the substance of "crosses no rule set" stands.
- Medium. Section 0 item 4, section 3, section 4 and the F-060 proposal: the quasi-binomial anchor figures are
  normal approximations that are optimistic by two to four orders of magnitude at these rates; with an
  effective-sample-size exact binomial none of the three survivors clears 0.0023 at phi 1.74 (0.0024, 0.0059,
  0.013) and mask-on against chance is p 0.13 rather than 0.035. The sentences now say so.
- Medium. Section 5: "removes three stated p-values" overstated the F-018 proposal, which keeps the two batch64
  figures as game-level numbers; now "qualifies two, replaces one".
- Medium. Section 5: the F-063 proposal (grade preliminary) conflicted with the erratum's 5.2 rewrite (grade
  supported); a sentence defers the grade to the erratum.
- Low. Section 2 row 4: "frontier teams phi 2.70" was the pooled phi; the frontier teams alone are 2.84.
- Low. Gotchas: the "design's 1 in 32" clause was dropped; that figure appears nowhere in `EXP6_DESIGN.md` or
  the result pages.

Declined: no change to the tables' corrected-pooled columns (they are what the script computes and are now
caveated), and no change to the verdicts, which rest on the run-level tests.

Script defects, reported and not fixed: `run_level_tests.py` line 477 hard-codes `control_s22` at 4 of 75 after
checking only that `results.csv` exists (it should read `tournament_win_rate` x 75); the external-anchor and
phi-over-1 quasi-binomial rows use the normal tail while the phi-at-or-under-1 rows keep the exact binomial, so
the two kinds of row are not on one scale (an effective-sample-size exact binomial, or the normal tail in every
row with the exact beside it, would be); the "overdispersion" row for the 44 frontier teams is not emitted, so
the population table's dispersion column had only the pooled phi to cite.
