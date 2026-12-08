# Experiment 6: statistics re-evaluation during 6A

*Written 2026-12-08 by the experimental design and statistics role, at the owner's request, against main `5989356`
while stage 6A was running (1 of 11 cells done, `results/exp6a_target_kl.status.md`). Nothing was trained, no
process was touched, nothing under `results/` or `docs/results/` was modified. Every number below was recomputed in
this session from the files named next to it; where a figure is quoted from another document, that document is
named. Evidence grade of this page: a design re-analysis of finished data (no new run); the five control runs it
leans on are four 0.11.1 archived cells and one 0.12.1 cell (`EXP6_CONTROL_REUSE.md`). It changes no frozen
manifest and proposes no change to a hypothesis, a level or a stopping rule; it proposes additions to what the stage
analysis computes (sections 4 and 5) and says how the write-up must word its claims. The additions were written during
6A, after the control arm's five outcomes were known and before any treatment cell was analysed, so they are
proposals recorded during the stage, not part of the plan pre-registered in `EXP6_DESIGN.md` 1.7; they are to be
entered as a dated line in `RESEARCH_DECISIONS.md`.*

**What the owner asked:** re-evaluate the design's power, the dependence introduced by the shared control and the
shared tournament panel, the censoring of the time-to-criterion outcome, the historical-control questions, and
produce a decision-ready list for the 6A analysis script.

**In one paragraph.** The design's solo-win standard deviation of 3.1 (four runs) is now 3.56 over the five known
control runs (11, 9, 5, 12, 4 of 75; chi-square 95 percent interval 2.14 to 10.24), under the 4.0 that triggers rule
4 of the design's section 3, so no frozen sample size changes, but every detectable difference in section 1.6 moves
up by about 15 percent: five seeds detect 7.2 wins at alpha 0.05 and 8.3 at Holm's first step, not 6.3 and 7.3. The
frontier's lower anchor (residual sd 2.49 at 30 df, recomputed and confirmed) does not transfer: it was measured on
learners at 3.25 wins of 75, where the binomial floor is 1.76, and the same overdispersion at the control's rate of
0.109 gives 3.8. The three screening stages share one control arm, so their primary contrasts are correlated 0.50
(exact under equal variances; 0.501 by simulation), a control that lands low lifts all six treatment arms at once,
and the stages are not three independent pieces of evidence; Holm within a stage stays valid, and any campaign-level
"some lever helps" claim needs Dunnett over six against the common control (critical |t| 2.72 at 28 df). The
time-to-criterion outcome is censored in three of five controls; at five against five the log-rank has power 0.13 at
a hazard ratio of 2 and 0.25 at 3, and Fisher's exact test cannot reach 0.05 even when all five treatment runs pass
(p 0.083 one-sided), so no within-stage claim about the criterion time is possible and the powered efficiency
statement must rest on the ladder climb (iterations to enter beat 23: uncensored in all five controls, sd 430,
detectable difference 871 iterations). The window over-reads the fresh-seed batch by a median 0.22 to 0.28 on the
beat lessons in all five controls, a selection artefact that a lever changing the step size could itself change, so
this page proposes that the stage analysis's progression measure be the confirmation batch (merit exits and the
iteration of the passed batch), with the window-based measures reported as diagnostics.

## 1. Power

### 1.1 The standard-deviation anchors, recomputed

| Anchor | Source | sd of solo wins | df | Note |
| --- | --- | --- | --- | --- |
| Design, 64-game control | `EXP6_DESIGN.md` 1.5: 11, 9, 5, 12 | 3.10 | 3 | the figure the frozen sample sizes used |
| Five known controls | the four above plus `results/control_s22_20261207_233152/results.csv` (4 of 75) | **3.56** | 4 | mean 8.2; chi-square 95 percent interval 2.14 to 10.24 |
| Frontier cold, one-way within setting | `docs/results/frontier/cells_frontier.csv`, 44 `ppo_cold` rows, 11 settings x 4 seeds | 2.41 | 33 | the design's lower anchor; confirmed |
| Frontier cold, two-way residual (setting + seed) | same file | 2.49 | 30 | `RETRO_LEARNING_DYNAMICS.md` section 2 confirmed; seed F 0.33, p 0.81, seed variance component 0 |
| The six shared-trajectory settings alone (24 learners) | same file, settings listed in `analyses/scripts/retro_learning/q3_identical_groups.csv` | 2.81 | 15 | two-way residual; their within-seed sd pooled over the four seeds is 2.77 (20 df) |
| The other five settings alone (20 learners) | same file | 1.97 | 12 | two-way residual |
| Collapsed 6 x 4, one representative of the shared six kept | same file | 1.84 to 2.51 (mean 2.14) | 15 | range over the six choices of representative |
| Collapsed 6 x 4, the shared six averaged per seed | same file | 1.88 | 15 | not a fair anchor: a mean of six runs has less variance than one run |

**The collapse does not matter for the win outcome.** The six shared settings diverge at iterations 555, 312,
1,158 and 501 for the cold learner at seeds 16, 19, 20 and 21 (`q3_identical_groups.csv`), all inside hunt 1
passive, so by the tournament every one of the 44 champions is a distinct learner. Collapsing is right for the
survival-lesson timings (where F-028's seed count was duplication) and wrong for the tournament, where the six
shared-start learners show the largest spread of any subset (2.77 to 2.81). Whichever subset is taken, the frontier's
cold anchor sits between 1.9 and 2.8 wins.

**The frontier anchor does not transfer to the control's rate.** The frontier's 44 cold learners average 3.25 wins
of 75 (rate 0.043), where a binomial sd is 1.76; a residual sd of 2.49 is a variance ratio of 2.0 against that floor.
The control runs average 8.2 of 75 (rate 0.109), binomial sd 2.70; the five-control sd of 3.56 is a variance ratio
of 1.74, the same order of overdispersion. Carrying the frontier's ratio to the control's rate gives
sqrt(2.0) x 2.70 = 3.8. So the design's "2.41 anchors the lower side" was a comparison across rates: the lower side
at the control's own rate is about 3.5 to 3.8, and the five controls say 3.56. Note also that the tournament is
deterministic given the champion (section 2.3), so this spread is entirely between champions and none of it is
tournament sampling noise that more games per champion would remove.

### 1.2 Detectable differences, recomputed

Two-sided two-sample t-test (equal variances; Welch at equal n gives the same figures), power 0.80, exact
noncentral t. Columns are the comparisons the design makes: 6A to 6C at five seeds against the shared control (two
arms, Holm's first step at 0.025), 6D's 2 x 2 factorial on seeds 23 to 30 (main effects pool 16 against 16; the
interaction contrast has twice a main effect's standard error; Holm over three tests, first step 0.0167), and 6E's
eight against eight.

| sd | 5 v 5, alpha 0.05 | 5 v 5, alpha 0.025 | 5 v 5, alpha 0.0083 (Holm over six) | 6D main, 0.05 | 6D main, 0.0167 | 6D interaction, 0.0167 | 6E 8 v 8, 0.05 | 6E 8 v 8, 0.025 | 10 v 5 (both arms pooled), 0.05 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.41 | 4.9 | 5.6 | 6.8 | 2.5 | 2.9 | 5.8 | 3.6 | 4.1 | 4.0 |
| 2.49 | 5.0 | 5.8 | 7.1 | 2.6 | 3.0 | 6.0 | 3.8 | 4.2 | 4.1 |
| 3.10 (design) | 6.3 | 7.2 | 8.8 | 3.2 | 3.7 | 7.5 | 4.7 | 5.3 | 5.2 |
| **3.56 (five controls)** | **7.2** | **8.3** | 10.1 | **3.6** | **4.3** | **8.6** | **5.4** | **6.0** | 5.9 |

Power for the pre-stated threshold of 5 wins at five against five: 0.61 at alpha 0.05 and 0.46 at 0.025 under
sd 3.1; 0.50 and 0.36 under 3.56. Seeds per arm for 5 wins at power 0.8 and alpha 0.025: 9 under 3.1 (the design's
figure), 11 under 3.56.

Paired by seed, five pairs (4 df), sd 3.56: with the seed correlation at 0 (the retrospective's variance component)
the paired test detects 8.5 wins at 0.05 and 10.3 at 0.025; at the legality pair's -0.36 it detects 9.9 and 12.0;
only at a correlation of 0.5 would it beat the two-sample test (6.0 and 7.3). The design's position that pairing is
for control, not for variance reduction, is confirmed; the paired bootstrap is a secondary display, not the test.

Ladder climb (iterations to enter beat 23): the five controls entered at 2,362; 2,566; 1,710; 1,745
(`docs/results/batch64/cells/batch64_s*/promotions/promotions.csv`) and 2,566 (`control_s22`, its ledger), mean
2,190, sd 430, so the design's 434 stands. Detectable at five against five: 871 iterations at 0.05 and 1,001 at
0.025; 648 at eight against eight. The design's corrected 879 and 654 stand.

### 1.3 Which claims of section 1.6 change and which stand

| Claim in `EXP6_DESIGN.md` 1.6 | Status | Now |
| --- | --- | --- |
| "What five seeds detect: 6.3 wins at alpha 0.05 and 7.3 at 0.025" | **changes** | 7.2 and 8.3 at sd 3.56; the design's figures hold only if the sd is 3.1 |
| "Eight seeds detect 4.7 (0.05) and 5.3 (0.025)" | **changes** | 5.4 and 6.0 at sd 3.56; 6E at eight seeds no longer reaches the 5-win threshold at 0.025 with power 0.8 (power there is 0.62 by exact noncentral t, 14 df) |
| "A 6D main effect detects about 3.2 wins at 0.05 and 3.6 at 0.0167" | changes in figure, stands in substance | 3.6 and 4.3; power for a 5-win main effect at eight seeds and 0.0167 is 0.92, so 6D remains powered for its H1 |
| "The interaction contrast detects about 7.1 to 7.5 at 0.0167" | changes in figure, stands in substance | 8.6; "a small interaction will be inconclusive" stands and now covers interactions up to about 8 wins |
| "Ladder climb: five seeds detect about 879 iterations and eight about 654" | **stands** | 871 and 648 with the five-control sd of 430 |
| "Within a stage the criterion time is exploratory" | **stands, and is stronger** | section 3: power 0.13 at HR 2 at five against five; Fisher cannot reach 0.05 |
| "Over the whole campaign the pooled test can detect a hazard ratio of about 2.7" | not tested here; a narrower pooling is | the design's figure covers 6A to 6E (60 to 70 runs, 6D and 6E on fresh S2 controls) and was not recomputed. What was simulated is the three screening stages pooled, 30 treatment runs against the shared five-run control: power 0.27 at HR 2.7 and 0.72 at HR 5 (section 3.2). Whether the campaign figure holds needs the full 6A to 6E pooling (five shared plus eight fresh control runs) simulated |
| "The frontier's within-setting sd of 2.41 anchors the lower side" | **changes** | the anchor is at a rate of 0.043; at the control's rate the lower side is about 3.5 to 3.8 (section 1.1) |
| Decision: screen at five seeds, confirm 6D and 6E at eight, with rule 4's escalation at sd above 4.0 | **stands** | 3.56 is under 4.0; rule 4 is not triggered; the honest consequence is that the screening stages can now miss a lever of up to about 7 wins, not 6 |

Two arithmetic consequences for the success rule of section 1.7, to be stated on the 6A page. Both are conditional
on the observed pooled sd of the two arms being 3.56, because Welch's t uses the sample sds, not the five-control
figure. At an observed pooled sd of 3.56 and five against five the smallest observed difference that is significant
at Holm's first step (0.025, 8 df) is 2.752 x 3.56 x sqrt(2/5) = 6.2 wins, so the clause "at least 5 wins" is
implied by significance; it binds when the observed pooled sd is under about 2.9 (5 / (2.752 x sqrt(2/5)) = 2.87),
which the frontier anchors of 1.97 to 2.81 say is plausible for a pair of five-run arms. The 95 percent interval's
half-width is 2.306 x s x sqrt(2/5), 5.2 wins at s 3.56, so at that sd the "fails" verdict (interval excludes +5)
requires the arm to be observed at or below the control; a smaller observed sd narrows the band. At sd 3.56, between
an observed difference of about 0 and about 6 wins every outcome is "inconclusive" by the pre-stated rule, and that
band is where most screening results will fall.

**Rule 4 (design section 3).** The re-estimate the rule asks for, from "all control runs" after the first stage's
control, is 3.56 (five runs). It does not exceed 4.0, so the 6D seed count is not escalated by the rule. The 6A
analysis should also report the pooled within-arm residual sd over all fifteen 6A runs (12 df) as a second estimate,
since the treatment arms are the first runs of this configuration beyond the five controls; if that pooled figure
exceeds 4.0 the rule's escalation applies before 6D.

## 2. Dependence

### 2.1 The shared control across 6A, 6B and 6C

All five control runs, not only the four archived ones, are shared: the 6B and 6C manifests say "its control cells
are shared by name: control_s22 and the archived batch64 cells" (`experiments/manifests/exp6b_lr_schedule.yaml`,
`exp6c_lesson_reset.yaml`, their `description`). `EXP6_CONTROL_REUSE.md` section 4's "24 of 30 paired contrasts"
counts the archived share; for dependence between stages the whole control arm is one draw used three times.

Each stage's primary contrast is a treatment mean minus the control mean, five runs each. Two such contrasts from
different stages share the control term: covariance Var(control mean) = sd²/5, variance of each contrast 2 sd²/5,
so their correlation is **0.50** exactly under equal variances; the two arms within a stage are correlated 0.50
with each other for the same reason. A simulation of six null treatment arms against one shared five-run control
(200,000 replicates, Welch's t, Holm over two within a stage) gives:

| Quantity | Shared control | Three independent controls |
| --- | --- | --- |
| Correlation between the 6A and 6B primary contrasts | 0.501 | 0 |
| Family-wise error within a stage (Holm over two) | 0.046 | 0.046 |
| P(at least one of the three stages falsely declares an arm) | 0.112 | 0.133 (analytic 0.143) |
| P(two or more stages falsely declare) | 0.022 | 0.006 |
| P(all three stages falsely declare) | 0.0037 | 0.0001 |
| P(any of six unadjusted tests at 0.05 rejects) | 0.206 | 0.265 |

Reading: the shared control makes a false claim in *some* stage slightly less likely (positive dependence lowers the
union) and a false claim in *several* stages three to thirty times more likely. That is the failure the design
must word against: if the control arm happens to sit low, every lever "works" at once and the three stages look
like three replications of the same good news when they are one draw of the control. The five controls already show
how much one run moves the arm: `control_s22` at 4 wins pulled the control mean from 9.25 to 8.2, which is 1.05 wins
of credit handed to every treatment arm in every stage. The standard error of the control mean is 3.56 / sqrt(5) =
1.59 wins, so a two-standard-error control draw moves all six contrasts by about 3 wins together.

**Within a stage: no change.** Holm is valid under any dependence; the screening claims of 6A, 6B and 6C at Holm
over two stand as designed.

**Across stages: a correction or an honest statement, both recommended.**

1. *Correction for any campaign-level claim.* A sentence such as "at least one lever beats the control" or "the
   levers that beat the control were ..." across 6A to 6C is a many-to-one comparison of six treatments against one
   control, which is Dunnett's setting. By simulation the critical |t| for a family-wise 0.05 (two-sided) over six
   contrasts at 28 pooled df is **2.72**, against Bonferroni's 2.84 and the unadjusted 2.05; `scipy.stats.dunnett`
   (SciPy 1.16 on this machine) computes it from the thirty-five runs of 6A to 6C directly. At sd 3.56, with the
   variance pooled over all 35 runs (28 df, equal variances assumed), the detectable difference under Dunnett is 8.1
   wins and under Bonferroni-six 8.4 (exact noncentral t, power 0.8, se 3.56 x sqrt(2/5) = 2.25); Holm's first step
   within a stage at 8 df detects 8.3. So the campaign-level sentence costs almost no power when the variance is
   pooled across stages; what it costs is the equal-variance assumption over six arms. The 10.1 of the 1.2 table is a
   different test (Welch at 8 df, alpha 0.05/6) and is not the Dunnett figure. The design's own position that the
   stages are screening and never confirmed means this correction is needed only if the write-up ever makes the
   campaign-level sentence; the recommendation is to make the sentence only through Dunnett, or not at all.
2. *The honest statement, in every stage page and the registry entry.* "The control arm of 6A, 6B and 6C is one set
   of five runs. The stages' primary contrasts are correlated 0.5 through it, so a low or high control draw moves all
   six treatment contrasts together, and the three stages are not independent replications; a lever's screening
   result is confirmed only by 6D's fresh control on seeds 23 to 30."
3. *Selection for 6D.* The ranking statistic's proviso (an arm's mean beats the control's point estimate) is passed
   under the null by at least one of a stage's two arms with probability 0.67, and the probability that both an A*
   and an S* are selected under the null is 0.61 with the shared control against 0.54 if the controls were
   independent. The cost of that dependence is compute, not validity: 6D runs 32 cells instead of 16 on two null
   levers more often; its own test is on S2 and leans on nothing from S1.

### 2.2 The two arms within a stage share the control too

The same 0.5 correlation holds between k_strong and k_mild against the control in 6A. Holm handles the error rate;
what it does not handle is interpretation: if both arms beat the control by similar amounts the natural reading is
"two levels agree", but half of their agreement is the control they share. The page should show the control's five
values beside each arm's five so the reader can see which side moved.

### 2.3 The common tournament panel

Every champion of every arm and seed plays the same 75 solo games: `comparison.py` line 733 passes game seed
`50000 + i` and `greedy=True` to `play_rl_episode`, which builds the brain at chaos 0 (argmax,
`training/reinforce.py` line 296) and seeds the game from the job (line 277). A champion's 75-game result is
therefore a deterministic function of the champion and the panel: no tournament sampling noise, and the between-run
sd of 3.56 is entirely between champions.

What the pairing by tournament seed gains:

- Every arm faces the same 75 games, so a difference between arms cannot be a difference of panels. The panel's own
  draw is removed from every contrast; the only noise is training noise. This is the strongest possible test design
  for "which training procedure produced the stronger champion on this panel".
- Within a seed pair (say `k_strong_s16` against `batch64_s16`) the per-game outcomes are paired exactly, and the
  exact binomial test on discordant games (McNemar) is available as a descriptive statistic. It is sharp when the
  wins nest: 9 against 14 of 75 with full overlap is 5 discordant games against 0 (p 0.062 two-sided); 4 against 11
  is 7 against 0 (p 0.016). It is a statement about one champion pair on these games, not about the lever.
- A panel-level secondary that uses the pairing across all runs of an arm: for each of the 75 games, the share of
  the arm's five champions that win it against the control's five; a Cochran-Mantel-Haenszel test over the 75 game
  strata, bootstrapped over runs for its interval. It asks "on this panel, does the arm's champion population win
  more games", with the games as fixed strata.

What it cannot claim:

- Anything about games outside the panel. A pooled Wilson interval on 375 games treats the games as a random
  sample; they are 75 fixed games seen five times. The design already relegates the pooled count to a secondary
  with Fisher; this page adds that it is a panel-level description, and that the interval's width is not the
  uncertainty of the lever's effect on new games. Generalisation to new games is experiment 7's fresh bank T2
  (seeds 60000 to 60149, `EXP7_DESIGN.md`).
- Independence from the panel's history: seeds 50000 to 50074 have been the selection set since experiment 1
  (`EXP7_DESIGN.md`, "the legacy bank"). Nothing in experiment 6 is tuned against them, so the stage comparison is
  clean, but a champion's absolute rate on this panel is not an unbiased estimate of its rate elsewhere.
- Independence between arms' pooled counts: a game that a hider wins is won by every hider, so the pooled counts of
  two arms are positively dependent through the panel and Fisher's test on them is conservative or anti-conservative
  depending on the direction. The run-level Welch test is unaffected.

## 3. Censoring of the time-to-criterion outcome

### 3.1 What the five controls show

| Control | Criterion met at | Status at 3,150 | Entered beat 23 at | Forced promotions |
| --- | --- | --- | --- | --- |
| `batch64_s16` | never | censored | 2,362 | beat 7 |
| `batch64_s19` | never | censored | 2,566 | beat 1, beat 7 |
| `batch64_s20` | 1,808 | event | 1,710 | beat 3 |
| `batch64_s21` | 2,836 | event | 1,745 | beat 23 |
| `control_s22` | never | censored | 2,566 | beat 7 |

(`results/batch64_s*/results.csv` and `promotions/promotions.csv`; `results/control_s22_20261207_233152/`.) Three of
five censored: a control event rate of 0.40 by the cap, under the 0.50 the design assumed. The Kaplan-Meier
survival at 3,150 is 0.60 and the restricted mean time to criterion at 3,150 is 2,819 iterations. Two features
matter for the analysis: the two events sit late (1,808 and 2,836), consistent with a hazard that is zero until the
ladder reaches its top, so a proportional-hazards summary fits the mechanism poorly even where the log-rank test
stays valid; and `batch64_s21` met the criterion *after* being forced through beat 23 by the patience, so the
runner's criterion is reachable from a forced ladder, and the ladder record and the criterion are different
outcomes, as the design says.

The patience is not censoring of the criterion time: a forced promotion moves the learner on, and the criterion
clock keeps running. It is censoring of the per-lesson durations at 1,000, and that censoring is not independent of
what follows (a learner forced through beat 7 enters beat 11 weaker), so the stratified log-rank over lessons is a
screening descriptive, bootstrapped over runs as the design says, and not a test whose p-value should be read at
face value.

### 3.2 Power that remains

Simulated with exponential criterion times at the control's 40 percent event rate by the cap, right-censoring at
3,150, `statsmodels.duration.survfunc.survdiff` (log-rank), alpha 0.05, 3,000 to 4,000 replicates per cell:

| Comparison | HR 2 | HR 3 | HR 5 | HR 10 | Mean events |
| --- | --- | --- | --- | --- | --- |
| One arm against the control, 5 v 5 | 0.13 | 0.25 | 0.50 | 0.81 | 5 to 7 |
| Both arms pooled against the control, 10 v 5 | 0.11 | 0.28 | 0.61 | | 8 to 11 |
| Three screening stages pooled, 30 treatment runs against the shared 5 | 0.11 | 0.30 (0.27 at HR 2.7) | 0.72 | | 21 to 30 |

Schoenfeld's count for power 0.8 is 65 events at HR 2, 32 at HR 2.7 and 26 at HR 3; a stage produces five to seven.
The design's campaign figure (HR 2.7 detectable from 30 to 40 events over 6A to 6E) assumed those events were split
between two balanced arms and includes 6D's eight-run and 6E's fresh controls; it was not recomputed here. For the
three screening stages alone, with one five-run control, the log-rank's variance is dominated by the control arm and
the pooled test has power 0.27 at HR 2.7. Fisher's exact test on criterion-met counts: 2 of 5 against 5 of 5 gives p 0.083
one-sided (0.167 two-sided); against 4 of 5, 0.26; only the two arms pooled at 10 of 10 against 2 of 5 reaches 0.022.
So at five seeds **no arrangement of the criterion outcome can produce a significant within-stage result at 0.05
unless both arms pass at every seed**, and no single arm can.

### 3.3 Recommendation for the efficiency outcome

1. Keep the Kaplan-Meier curves, the log-rank p and the restricted mean difference at 3,150 (bootstrap over runs,
   percentile, 10,000 resamples) as the design asks, and label them "descriptive at this n: power 0.13 at HR 2".
   The restricted mean is the right summary statistic among the censored ones: it is defined under heavy censoring,
   it does not need proportional hazards, and its unit (iterations lost to not meeting the criterion by the cap) is
   the one the budget is paid in. Report it with the criterion-met count beside it.
2. Make the **ladder climb** the powered efficiency statement, as section 1.3 of the design already allows: iterations
   to enter beat 23, uncensored in all five controls (a run that never enters is set to 3,150 and flagged, which has
   not happened in any 64-game run), sd 430, Welch's t, Holm over the two arms, detectable 871 iterations at 0.05.
   Its reading is "earned or timed-out progress", because three of the five controls reached beat 23 only after the
   patience forced them through beat 7; so report alongside it the **count of merit exits** on the ladder (7, 6, 8,
   8, 7 for the five controls, from the ledgers' `exit` column; Mann-Whitney over runs), which the patience cannot
   inflate. A lever that shortens the climb without adding merit exits has moved the clock, not the learner.
3. State on the page that the criterion time is a screening descriptive in 6A to 6C and that the log-rank pooled
   over the three screening stages (30 against 5) will detect only a hazard ratio of about 5 with power 0.7; a confirmatory statement about
   samples to the criterion needs 6D's fresh control and, realistically, more events than eight seeds produce.

## 4. Historical controls and the progression measure

The wall-clock exclusion is settled (`EXP6_CONTROL_REUSE.md` section 5; `RESEARCH_DECISIONS.md` 2026-12-07 late) and
nothing here reopens it. Two additions.

**The window against the batch in the five controls.** At every confirmation-batch row the learning row carries the
window's judged value and the batch's fresh-seed result (`extra_confirmation.wins`, a share on survival and hunting
metrics, a count of `games` on win metrics). Window minus batch, median over the five controls' batch rows:
survive 0.14 (61 rows), hunt 1 passive 0.15 (56), beat 1 0.22 (110), beat 3 0.28 (54), beat 7 0.22 (185), beat 11
0.22 (12), beat 23 0.23 (79); hunt 1 aggressive -0.03 (5), the one lesson whose bar sits below what the learner
already does. Per control the beat-lesson medians run 0.07 to 0.49 with the same centre. This is the retrospective's
finding (section 6; H-083) in the 64-game controls under rotation: the window that triggers a batch is the maximum
of a running stream of panel means crossing a bar, and a maximum over-reads.

**What H-083 implies for the stage analysis.** The size of the over-read depends on how fast the policy moves
between updates: a stream of nearly identical policies has a smaller running maximum than a stream of policies that
jump. Target-KL early stopping (6A) and learning-rate decay (6B, 6C) exist to make the policy move less per update.
So the window-based measures of progress (`val_win_rate`, `judged`, the ledger's `first_candidate` and
`skill_at_exit`, which is a five-row window mean) carry a bias whose size the lever itself may change, and a
comparison of them between arms confounds "learned more" with "over-read less". The confirmation batch is a test on
fresh seeds at a fixed alpha-spending schedule in every arm; its outcome (passed or not; the batch's share) does not
depend on how smooth the stream was. Therefore:

- **Proposed: the stage analysis's progression measure is the confirmation batch**: the exit type per lesson (merit against
  patience against still there), the iteration of the first passed batch per lesson (a merit exit's promotion is the
  iteration after it, 450 of 450 in the retrospective), and the merit-exit count. The ladder-climb outcome of
  section 3.3 is defined by these.
- **The window-based measures are reported as diagnostics, labelled window-based**, and the window-to-batch gap per
  arm and lesson is proposed as a secondary, registered during 6A after the control arm and before any treatment
  cell was analysed (not pre-registered: `EXP6_DESIGN.md` 1.7 was fixed before any run and does not contain it):
  does the lever shrink it? That is a direct test of the
  mechanism H-083 names, and it is free, since every row needed is already recorded. Mann-Whitney over runs per
  lesson, descriptive, no correction.
- H-084 (`skill_at_exit` predicts wins better than the exit type) is proposed, on the same footing, to be tested on experiment 6's runs with both
  the window-based `skill_at_exit` and a batch-based twin, the best batch share on the lesson, so that the hypothesis
  is not settled by the over-read.
- For the historical controls specifically: the window and batch rules are identical across 0.11.1 and 0.12.1
  (`EXP6_CONTROL_REUSE.md` section 2, "Curriculum and promotion criteria"), and all five controls rotate the panel,
  so the choice of progression measure does not interact with the reuse. The over-read is a property of the rule,
  shared by archived and new runs.

Reporting both: one table per lesson and arm with three columns, window value at the first passed window
(`first_candidate` row), batch share at the first passed batch, and their gap; the ladder figure drawn on batch
events; the validation curve drawn as the diagnostic it is, with the batch rows marked on it.

## 5. Decision-ready list: proposed computations for the 6A analysis script

Rows 1 to 7, 10, 11, 14 and 16 restate the plan of `EXP6_DESIGN.md` 1.7 and `EXP6_CONTROL_REUSE.md`. Rows 8 (the
merit-exit count), 12 and 13 (the batch-based twin) are additions proposed during 6A after the control's five
outcomes were seen and before any treatment cell was analysed; they are secondaries under the charter's standing
authorisation for design and power analysis, to be recorded as a dated entry in `RESEARCH_DECISIONS.md`, and are not
pre-registered. Row 15's correction is a wording rule, not a new outcome.

Inputs: the fifteen 6A run folders (four archived `results/batch64_s*`, `results/control_s22_*`, ten treatment
cells from `results/exp6a_target_kl.ledger.json`), each folder's `results.csv`, `promotions/promotions.csv` and
`runs/ppo_*/learning.json`. The archived rows lack `extra_kl`, `extra_learning_rate`, `extra_update_epochs` and
`extra_early_stopped` (read as NaN; `EXP6_CONTROL_REUSE.md` condition 5). Gate: condition 2's tournament replay of
the four archived champions passes before any figure is reported (TD-068).

| # | Outcome | Statistic | Exact test | Correction | Label on the page |
| --- | --- | --- | --- | --- | --- |
| 1 | Solo wins, per run (primary, competence) | mean difference arm minus control, 95 percent t-interval, Hedges' g | Welch's t, two-sided, per arm against the control (5 v 5) | Holm over the two arms (smaller p against 0.025, then 0.05) | screening; detectable 7.2 at 0.05, 8.3 at 0.025 (sd 3.56); smallest significant observed difference 6.2 |
| 2 | Solo wins, robustness | same | exact Mann-Whitney U, two-sided | none (a check, not a second claim) | alongside 1 |
| 3 | Solo wins, paired display | per-seed differences, percentile bootstrap over the five pairs (10,000) | none as a test | none | secondary; paired detects 8.5 at r 0 |
| 4 | Solo wins, pooled | 375-game count, Wilson 95 percent interval; per-game paired shares across the 75 games | Fisher's exact (descriptive); Cochran-Mantel-Haenszel over the 75 game strata, bootstrap over runs | none | panel-level description; "on these 75 games" |
| 5 | Verdict per arm | the section 1.7 rule | from 1 | Holm as in 1 | state, conditional on the observed pooled sd (at 3.56): "fails" requires an observed difference at or below about 0 and 0 to 6 wins is inconclusive by construction; the 5-win clause binds when the observed pooled sd is under about 2.9 |
| 6 | Variance re-estimate (rule 4) | sd over the five controls (3.56) and the pooled within-arm residual over fifteen runs (12 df) | none | none | written to `RESEARCH_DECISIONS.md`; escalate 6D's seed count if either exceeds 4.0 |
| 7 | Samples to the criterion (primary, efficiency) | Kaplan-Meier by arm, restricted mean at 3,150 and its difference, criterion-met count | log-rank (`survdiff`); Fisher's exact on counts, one-sided greater; restricted-mean difference with a percentile bootstrap over runs (10,000) | none | descriptive: power 0.13 at HR 2, 0.25 at HR 3; Fisher cannot reach 0.05 for one arm |
| 8 | Ladder climb (powered efficiency proxy) | iterations to enter beat 23 (3,150 and a flag if never); merit-exit count (proposed addition, registered during 6A) | Welch's t for the iterations; Mann-Whitney for the count | Holm over the two arms, iterations only | screening; detectable 871 at 0.05 |
| 9 | Per-lesson durations | time from entry to the first passed batch, censored at the 1,000 patience, per lesson | stratified log-rank over lessons; interval by bootstrap over runs | none | descriptive; the patience censoring is informative |
| 10 | Wall clock | hours to criterion and total hours against `control_s22` only; iterations times the launch-week per-iteration cost (`COMPUTE_BUDGET.md` 6.1) for the archived seeds | none | none | descriptive; CPU sharing during 6A stated |
| 11 | Mechanism | share of updates early-stopped, mean `extra_update_epochs`, `extra_kl` quantiles (treatment only), entropy by lesson, forced promotions per run, confirmation attempts per run | Mann-Whitney over runs where a comparison is drawn | none | descriptive |
| 12 | Window-to-batch gap (proposed secondary registered during 6A, H-083) | judged minus batch share at every batch row, median per run and lesson. Share by lesson, as `analyses/scripts/retro_learning/q6_window_batch.py` does: on survive and survive the rules `extra_confirmation.wins` is already a share and is used as is; on every other lesson it is a count of `games` (60) and is divided by `games`. Do not infer from the value's size: a beat 23 batch with 0 or 1 wins of 60 is a share of 0 or 0.017, not 0 or 1.0 | Mann-Whitney over runs per lesson | none | descriptive; the progression measures of 7 to 9 are batch-based for the reason stated in section 4 |
| 13 | H-084 (batch-based twin is a proposed addition registered during 6A) | Spearman of solo wins with `skill_at_exit` on beat 1 and beat 3, and with the best batch share on the same lesson, over the fifteen runs | bootstrap interval over runs | none | exploratory at n 15; pooled with 6B and 6C later |
| 14 | Ranking statistic for 6D | mean solo wins over S1 per arm, tie-break by restricted mean criterion time; the proviso against the control's point estimate (8.2) | none | none | selection only; under the null some arm of a two-arm stage passes the proviso with probability 0.67 |
| 15 | Dependence statement | the paragraph of section 2.1 item 2, with the control's five values shown beside each arm's five | none | Dunnett over six (`scipy.stats.dunnett`, critical about 2.72 at 28 df, variance pooled over the 35 runs; detectable 8.1 wins at sd 3.56, against 8.3 for Holm's first step within a stage) if and only if a campaign-level sentence is made after 6C | required on the page and in `EXPERIMENT_REGISTRY.yaml` EXP-6A |
| 16 | Reuse statement | `EXP6_CONTROL_REUSE.md` condition 3 verbatim: four 0.11.1 runs plus one 0.12.1 run; the reproduction scope; the replay result; the control's outcomes were known when the arms were frozen | none | none | required |

Every figure carries its n and its interval; the page's grade is "screening (6A)"; nothing in it is reported as
confirmed. Any change to the arms, the rule or the levels after these data are seen is the owner's decision
(`RESEARCH_CHARTER.md`, Autonomy and escalation); this list changes none of them.

## Files read

`RESEARCH_CHARTER.md`; `designs/EXP6_DESIGN.md` (whole); `designs/EXP6_CONTROL_REUSE.md` (whole);
`analyses/RETRO_LEARNING_DYNAMICS.md` (whole) and its scripts `q2_variance.py`, `q3_identical_groups.csv`,
`q2_anova.csv`, `q6_window_vs_batch.csv`, `load.py`; `analyses/RETRO_BEHAVIOUR.md` (the panel and solo-rate
sections); `THEORY_NOTES.md` section 2; `FINDINGS.md` (F-077 and the index); `HYPOTHESES.yaml` (H-074 to H-077,
H-083 to H-088); `RESEARCH_DECISIONS.md` (2026-12-07 and 2026-12-07 late); `COMPUTE_BUDGET.md` section 6;
`EXPERIMENT_REGISTRY.yaml` (EXP-6-pilot, EXP-6A); `TECHNICAL_DEBT.yaml` (TD-068, TD-069); the three stage manifests
and `exp6_pilot.yaml`; `results/exp6a_target_kl.status.md` and `.ledger.json`; `docs/results/frontier/cells_frontier.csv`
and `cells_frontier_s22.csv`; the five control folders' `results.csv`, `promotions/promotions.csv` and
`runs/ppo_*/learning.json`; `hunger_games/research/comparison.py` lines 725 to 760 and `training/reinforce.py` lines
267 to 310 and 486 to 489. Libraries: SciPy 1.16.2, NumPy 1.26.4, pandas 1.5.3, statsmodels 0.14.0 (`survfunc`);
`lifelines` is not installed on this machine.

## Review

*2026-12-08, independent review applied by the editor role. Verdict: the page stands with corrected figures and
relabelled claims; no primary outcome, level, success rule or stopping rule changed. Every corrected figure was
recomputed here with SciPy 1.16.2 (exact noncentral t) before it was written.*

Fixes applied:

1. Section 2.1 item 1 and section 5 row 15: the Dunnett detectable difference was 9.6 wins (not reproducible) and
   was compared with 10.1, which is the Welch 8-df figure at alpha 0.05/6 from the 1.2 table. Replaced with 8.1
   (Dunnett, critical 2.72 at 28 df) and 8.4 (Bonferroni-six, 2.84 at 28 df), both with the variance pooled over the
   35 runs and equal variances stated. The reading reverses: pooled-variance Dunnett costs almost no power against
   Holm's first step within a stage (8.3 at 8 df).
2. Section 1.3, 6E row: power for a 5-win difference at alpha 0.025, 8 v 8, sd 3.56 is 0.62 (14 df, se 1.78), not
   0.68. The conclusion that 6E no longer reaches 0.8 stands.
3. Section 1.3 paragraph and section 5 row 5: the "never binds" and "fails requires at or below the control"
   statements are conditional on the observed pooled sd being 3.56 and are now stated so, with the breakpoint (the
   5-win clause binds when the observed pooled sd is under about 2.9).
4. Section 1.3 campaign row, section 3.2 table and text, section 3.3 item 3: the 30-against-5 simulation covers the
   three screening stages pooled, not the design's whole-campaign claim (6A to 6E with fresh S2 controls). Relabelled;
   the design's figure is marked as not recomputed rather than changed.
5. Header paragraph, summary paragraph, section 4 and section 5 title and rows 8, 12, 13: the batch-based
   progression measure, the window-to-batch gap, the H-084 batch twin and the merit-exit count are now labelled as
   proposals registered during 6A after the control arm and before any treatment cell was analysed, to be entered as
   a dated line in `RESEARCH_DECISIONS.md`; "pre-registered" removed.
6. Section 5 row 12: the share rule "`wins` when at most 1, else `wins / games`" was fragile (a beat 23 batch with 0
   or 1 wins of 60 would read as 0 or 1.0). Replaced with the lesson-based rule of
   `analyses/scripts/retro_learning/q6_window_batch.py`. The controls' eight medians in section 4 are unaffected
   because no control has a win-lesson batch at 0 or 1 wins.

Findings declined: none.
