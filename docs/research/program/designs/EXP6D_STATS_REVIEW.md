# Experiment 6D: statistics review before the freeze

**Evidence grade: design review.** Written 2026-12-11 by the statistics role against main `f4d2d63`, at the owner's
request (RESEARCH_DECISIONS.md, 2026-12-11, item 1: a statistics review of 6D's main effects, interaction, seed
blocking, interaction power, minimum meaningful effects, interval precision, corrections, outcomes and the
superiority-against-no-benefit distinction precedes the freeze). Nothing was trained, no process was touched and
nothing under `results/` was modified; stage 6B's cosine arm was running while this was written and its cells were
not waited for. Every power, interval and simulation figure below was computed in this session (SciPy, exact
noncentral t; `statsmodels` `survdiff` for the log-rank) from the inputs named next to it. The review changes no
hypothesis, level, seed set, outcome or success rule of 6A to 6D; where it proposes something, the paragraph says
**proposal**. Its one request of the lead is in section 10: what to write into the decision entry before the first
S2 cell.

Inputs: [EXP6_DESIGN.md](EXP6_DESIGN.md) sections 1.2 to 1.7 and 2.4; [EXP6_DE_PLAN.md](EXP6_DE_PLAN.md) (the
2 x 2 on S2 seeds 23 to 30: `d_control`, `d_kl` with `target_kl` 0.0145, `d_sched` with the schedule 6B or 6C
selects, `d_both`); [EXP6_STATS_REVIEW.md](EXP6_STATS_REVIEW.md) (the five-control sd 3.56, the frontier residual
2.49); [../analyses/EXP6A_RESULTS.md](../analyses/EXP6A_RESULTS.md) (k_mild +1.8 wins, interval -2.9 to +6.5,
restricted mean +239 iterations; k_strong fails); [../analyses/EXP6B_LOG.md](../analyses/EXP6B_LOG.md) and the five
finished 6B cells `results/linear_s{16,19,20,21,22}_2026*/results.csv`; [../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md)
sections 3.1, 6.1 (measured on 0.12.1) and 6.2 (the 2026-12-11 revision: standardised estimates on 0.12.2, the
version 6D is approved to run on).

**In one paragraph.** With eight seeds a cell and every arm at every seed, 6D's two main effects are adequately
powered for the pre-stated threshold of 5 wins of 75 (power 0.90 at the Holm first step, 0.97 unadjusted, at the
control's sd of 3.56; residual df 21 with seed as a block), and each main effect comes with a 95 percent interval
about plus or minus 2.6 wins wide. The interaction is not adequately powered: its contrast has twice a main effect's
standard error, so at sd 3.56 it detects about 8.7 wins at the Holm level (7.4 unadjusted) and has power 0.29 for a
5-win interaction and 0.58 for 7; its 95 percent interval is about plus or minus 5.2 wins, wider than the threshold
itself, so additivity (H2) can be neither shown nor contradicted to a 5-win margin at eight seeds. Fixing that would
take 17 to 23 seeds a cell for a 5-win interaction, which the budget does not hold, and 12 seeds a cell buys only a
move from 8.7 to 7.0 detectable wins for about 26 to 64 more hours (COMPUTE_BUDGET.md 6.2's standardised 0.12.2
estimate at the low end, the 4.0 h cap figure at the high end; 38 h at the measured 0.12.1 cost). The recommendation
is to accept the limitation, label the interaction test exploratory prospectively in the decision entry, and spend
no seeds on it; added seeds would be new spending, which the owner's rule on savings does not authorise. The restricted mean
criterion time is better placed than in 6A to 6C: with a fresh eight-run control and 16 against 16 on a main
effect, the log-rank has power 0.66 at a hazard ratio of 3 and 0.96 at 5, and the five finished `linear` cells met
the criterion in 5 of 5 runs against 2 of 5 controls, so the schedule main effect on the criterion is the one
efficiency test in the campaign that may carry weight. Five prospective decision categories are written in section 7
as rules on the run-level interval; at sd 3.56 the category "improvement smaller than the threshold" is unreachable
for a main effect (it needs the interval's half-width under 2.5, that is an observed sd under about 3.4), and
"equivalence" is unreachable for the interaction, which the page must say before the data are seen. Section 9
proposes a stronger screening rule for experiment 7 and shows what it costs in missed true effects.

## 1. The layout, the three tests and the seed block

### 1.1 The model

Thirty-two runs: four arms (`d_control`, `d_kl`, `d_sched`, `d_both`) at each of eight seeds (S2 = 23 to 30), one
run a cell (EXP6_DE_PLAN.md 2.1). The unit is the run; the response is the run's solo tournament wins of 75 against
23 voting brains (design 1.2, 1.3). The two-way layout with seed as a block is

    wins = mean + KL effect + schedule effect + interaction + seed + residual,

a randomised complete block design with four treatments and eight blocks. Degrees of freedom: treatments 3 (two
main effects and the interaction, 1 each), blocks 7, residual 32 - 1 - 3 - 7 = **21**. Without the block the
residual has 28 df. The design's section 2.4 says "two-way ANOVA on per-run solo wins (main effects and interaction;
Holm over three tests)" and does not say whether seed enters; since every arm sits at every seed, the blocked form
is the natural reading and is the one assumed here. The three tests are orthogonal contrasts in a balanced design,
so they are uncorrelated under the model; Holm needs no such thing, but it means the three p-values are not
redundant copies of one another.

### 1.2 The three contrasts, in wins

With cell means C (control), K (KL alone), S (schedule alone) and B (both):

| Test | Contrast | Runs on each side | Standard error | At sd 3.56 | At sd 2.49 |
| --- | --- | --- | --- | --- | --- |
| Target-KL main effect | (K + B)/2 - (C + S)/2 | 16 against 16 | sd x sqrt(2/16) = 0.354 sd | 1.26 | 0.88 |
| Schedule main effect | (S + B)/2 - (C + K)/2 | 16 against 16 | 0.354 sd | 1.26 | 0.88 |
| Interaction (difference of differences) | (B - S) - (K - C) | four cells of 8 | sd x sqrt(4/8) = 0.707 sd | 2.52 | 1.76 |

The interaction is defined here as the **difference of differences**: how much the gain from adding target-KL on top
of the schedule differs from the gain of adding it to the plain control. Negative is interference (the design's
over-damping alternative), positive is synergy, zero is additivity (H2). Its standard error is exactly twice a main
effect's, which is the design's "four times the variance" (section 1.6). Some software reports the ANOVA interaction
coefficient as half this quantity; the page must state which it uses. Every figure below is in difference-of-
differences units.

### 1.3 The equivalent paired contrasts

Because every arm sits at every seed, each contrast can be formed **within a seed** and then averaged:

- KL main effect at seed s: (K_s + B_s)/2 - (C_s + S_s)/2; eight values; a one-sample t on them has 7 df.
- Schedule main effect at seed s: (S_s + B_s)/2 - (C_s + K_s)/2; eight values, 7 df.
- Interaction at seed s: (B_s - S_s) - (K_s - C_s); eight values, 7 df.

The blocked ANOVA's F for a contrast and the paired t on the eight per-seed values test the same null and give the
same point estimate; they differ in the variance they use. The ANOVA pools the residual over all three contrasts (21
df), which assumes the three contrasts have equal variance across seeds (sphericity); the paired t uses only that
contrast's own spread (7 df) and needs no such assumption. The cost of the paired form is the df: its 95 percent
half-width is 2.98 wins for a main effect against the ANOVA's 2.62 at sd 3.56 (section 4). **Proposal:** the
blocked ANOVA with Holm over three is the registered test, as the design says; the paired per-seed contrasts are
reported beside it as the robustness check, and a disagreement between them (one significant, the other not) is
reported as such, not resolved by picking one.

### 1.4 What the block buys, and what it costs

The seed block removes between-seed variance from the residual only if seeds differ systematically. The finished data
say they barely do: the frontier's two-way fit found a seed F of 0.33 (p 0.81) and a seed variance component of zero
(EXP6_STATS_REVIEW.md 1.1), and the legality pair's seed correlation was -0.36 at four seeds (design 1.2). If the
component is zero at S2 too, blocking costs 7 df for nothing: power for a 5-win main effect at the Holm level falls
from 0.92 (28 df) to 0.90 (21 df), and the detectable main effect rises from 4.3 to 4.4 wins. That is the whole
price, and it buys protection against a seed effect that would otherwise sit in the residual. **Proposal:** block by
seed as the registered analysis, report the seed variance component and the unblocked ANOVA as a sensitivity, and
say which way they differ. Both are computed from the same 32 numbers; neither is a second look at the data.

### 1.5 Assumptions, and the checks proposed

The ANOVA on counts of 75 assumes roughly normal residuals with one variance across cells. Normality is a mild
concern at counts around 8 of 75. Equal variance is the real one: the control's sd is 3.56 over five runs (interval
2.14 to 10.24) and 6A's pooled within-arm residual 3.58 over fifteen runs (EXP6A_RESULTS.md 1.5), but the five
finished `linear` cells have an sd of **1.30** (10, 13, 11, 10, 10 wins; chi-square 95 percent interval 0.78 to
3.75), a hint that a treatment arm may be tighter than the control. Three checks, all **proposals** and none a
second test: (i) report each cell's sd and the pooled residual; (ii) a Welch-type version of each 16-against-16 main
effect (Welch-Satterthwaite df) beside the ANOVA's; (iii) a within-seed permutation test, which reassigns the four
arm labels within each seed (24 arrangements a seed, 24^8 in all, sampled 10,000 times) and recomputes the three
contrasts, giving exact p-values under exchangeability within a seed and no variance assumption. If the permutation
and ANOVA p-values disagree on which side of 0.05 they fall, the page says so and the verdict follows the registered
test.

## 2. Power for the main effects and for the interaction

Two-sided tests, exact noncentral t, residual df 21 (blocked). The Holm first step over three tests is alpha
0.05/3 = 0.0167. Effects are in wins of 75; "detectable" is the effect found with power 0.80.

| sd anchor | Test | alpha | Power at 3 wins | Power at 5 wins | Power at 7 wins | Detectable at 0.80 |
| --- | --- | --- | --- | --- | --- | --- |
| 3.56 (five S1 controls) | main effect | 0.05 | 0.62 | 0.97 | 1.00 | 3.7 |
| 3.56 | main effect | 0.0167 | 0.43 | **0.90** | 1.00 | 4.4 |
| 3.56 | interaction | 0.05 | 0.21 | 0.47 | 0.76 | 7.4 |
| 3.56 | interaction | 0.0167 | 0.10 | **0.29** | **0.58** | **8.7** |
| 2.49 (frontier residual) | main effect | 0.05 | 0.90 | 1.00 | 1.00 | 2.6 |
| 2.49 | main effect | 0.0167 | 0.78 | 1.00 | 1.00 | 3.1 |
| 2.49 | interaction | 0.05 | 0.37 | 0.77 | 0.97 | 5.2 |
| 2.49 | interaction | 0.0167 | 0.21 | 0.60 | 0.90 | 6.1 |
| 4.0 (the design's rule-4 trigger) | main effect | 0.0167 | 0.34 | 0.82 | 0.99 | 4.9 |
| 4.0 | interaction | 0.0167 | 0.08 | 0.23 | 0.47 | 9.8 |

Which anchor to believe. The 3.56 is the control's own between-run sd at the control's win rate and is the planning
figure (EXP6_DE_PLAN.md section 0; the design's rule 4 was checked against it and did not fire). The 2.49 is the
frontier's residual at 30 df, measured on learners averaging 3.25 wins of 75, and EXP6_STATS_REVIEW.md 1.1 showed it
does not transfer to the control's rate: the same overdispersion at 0.109 gives about 3.8. The 2.49 rows are the
optimistic bound and nothing in 6D should be sized on them. The 4.0 rows show how little margin there is: if S2's
control comes out at the upper half of the five-control interval, the interaction is undetectable at any plausible
size and even a 5-win main effect drops to power 0.82.

Reading the table against the design's own words. Design 2.4: "Eight seeds a cell detect main effects of about 3.5
wins and an interaction only above 6"; EXP6_DE_PLAN.md section 0 corrected that to 3.6 and 8.6 at sd 3.56 and 28 df.
With the block (21 df) the Holm-level figures are 4.4 for a main effect and 8.7 for the interaction, as shown; the
substance is unchanged: **6D is
powered for its H1 (main effects of 5 wins) and is not powered for H2 (the interaction) at any size under about 8
wins.** Section 8 says what to do about that.

## 3. The minimum practically meaningful effect

The design fixes the threshold at **5 wins of 75**, which is 6.7 percentage points of solo win rate (design 1.6).
Its justification there is empirical: it is about the size of the one lever the project has confirmed (16 to 64
games per update moved cold PPO from 3.25 to 9.25 wins, 6.0 wins), and it is the gap between the 64-game control's
rate (0.123 there, 0.109 over five controls) and the imitation control (0.047) that experiment 5b could not clear
after correction. A lever that moves the arm by less than the batch size did was judged not to justify a default
change on its own.

Against the control's own between-seed sd the threshold reads as follows:

- 5 wins is **1.4 control sds** (5 / 3.56): a large standardised effect, which is why 16 against 16 reaches power
  0.90 for it even at the Holm level. It is 1.85 binomial sds of a single 75-game tournament at the control's rate
  (sqrt(75 x 0.109 x 0.891) = 2.70), so a single run's tournament is almost sharp enough to see it; the between-run
  spread, not the tournament, is what the seeds are paying for.
- The control wins 8.2 of 75 against a solo chance line of 75/24 = 3.1; a 5-win gain would take it from 2.6 times
  chance to 4.2 times. In relative terms it is a 60 percent improvement in the solo rate.
- 3 wins (4.0 percentage points, 0.84 control sds) is the effect the main-effect test has power 0.43 to 0.62 for. It
  is not a trivial effect scientifically; it is simply not what the campaign was sized to confirm, and the design's
  item 5 ("no evidence" when the interval covers both 0 and the threshold) already handles it.

Judgement. For the **main effects** the 5-win threshold is justified and should stand: it is tied to a measured
lever, it is a large effect in the control's own units, and eight seeds are sized to it. Two cautions are worth
writing into the decision entry. First, the sd the threshold is compared against is itself uncertain (2.14 to 10.24
from five runs); the S2 control's eight runs will give a better one, and the page should report the threshold in
S2-sd units once they are in, descriptively. Second, for the **interaction** the same 5-win margin is a different
proposition: an interaction of 5 wins means the combined arm gains 5 wins more (or less) than the sum of the two
single-lever gains. The campaign has no measured interaction to anchor that on, and eight seeds cannot test it
(section 2). The honest statement is that H2 ("the effects add") is a hypothesis 6D can refute only if the
interference is about 8 wins or larger, and can never confirm to a 5-win margin. The threshold is not wrong for the
interaction; the stage is simply not sized to it, and the entry should say so rather than imply an equivalence test
will be run.

## 4. The interval precision eight seeds buy

95 percent two-sided t intervals, half-widths in wins. The Holm-consistent interval (1 - 0.0167 = 98.3 percent) is
shown because a Holm-significant contrast at the first step is one whose 98.3 percent interval excludes zero.

| Contrast | df | At sd 3.56: 95 percent | 98.3 percent | At sd 2.49: 95 percent | 98.3 percent |
| --- | --- | --- | --- | --- | --- |
| Main effect, blocked ANOVA | 21 | **+/- 2.6** | +/- 3.3 | +/- 1.8 | +/- 2.3 |
| Main effect, paired per seed | 7 | +/- 3.0 | +/- 3.9 | +/- 2.1 | +/- 2.8 |
| Interaction, blocked ANOVA | 21 | **+/- 5.2** | +/- 6.6 | +/- 3.7 | +/- 4.6 |
| Interaction, paired per seed | 7 | +/- 6.0 | +/- 7.9 | +/- 4.2 | +/- 5.5 |

What that precision can and cannot do, at sd 3.56:

- A main effect observed at +5 would be reported as +5 (interval +2.4 to +7.6): clearly above zero, clearly not
  "whole interval above the threshold". For the lower bound to clear 5 the observed effect must be at least 7.6.
- A main effect observed at 0 would be reported as 0 (-2.6 to +2.6): inside (-5, +5), so equivalence to within the
  threshold is declarable (section 7). Equivalence is possible whenever the observed main effect is within +/- 2.4.
- The interaction's half-width, 5.2, exceeds the 5-win margin. **No observed interaction, not even exactly zero, can
  produce an interval inside (-5, +5) at eight seeds and sd 3.56.** Additivity cannot be declared; it can only be
  "not contradicted". The interaction interval shrinks inside the margin only if the observed residual sd is under
  about 3.4.

Compare the screening stages: a 6A contrast at five against five had a half-width of 5.2 (EXP6_STATS_REVIEW.md 1.3).
6D's main effects are twice as precise as any screening contrast; its interaction is exactly as precise as a
screening contrast, which is the plain reason it belongs in the same exploratory class.

## 5. The multiple-comparison procedure and its cost

The design fixes Holm over the three tests (two main effects, one interaction). Holm's first step is 0.0167, the
second 0.025, the third 0.05; it controls the family-wise error at 0.05 under any dependence and is uniformly more
powerful than Bonferroni. Its cost at eight seeds, sd 3.56, main effect: power for 5 wins falls from 0.97 to 0.90;
the detectable effect rises from 3.7 to 4.4 wins; the smallest observed main effect that is significant at the first
step is 3.3 wins against 2.6 unadjusted. For the interaction the cost is from 7.4 to 8.7 detectable wins. If one main
effect is clearly significant, the other two tests are judged at 0.025 and 0.05 in turn, so the cost is paid in full
only by the smallest p-value.

Should the interaction be in the Holm family at all, given it has no power? Taking it out (Holm over two main
effects at 0.025; the interaction unadjusted and labelled exploratory) would raise main-effect power at 5 wins from
0.90 to about 0.93 and lower the detectable main effect from 4.4 to 4.1. That is a small gain, and it would change a
pre-registered analysis plan (design 2.4) before launch. The owner's instruction is that 6A to 6D are not changed.
**Recommendation: keep Holm over three as registered**; the cost is 0.03 of power for H1, and the interaction's
exploratory label (section 8) is a statement about its power, not about its place in the family. Noted for
experiment 7's design, where the choice is still open: put only the powered tests in the confirmatory family.

The design's "fails" verdict uses the 95 percent interval (unadjusted); the "beats" verdict uses the Holm p. That is
consistent in one direction (a Holm-significant contrast has an unadjusted interval excluding zero) and not in the
other (an interval excluding zero does not imply Holm significance). The categories in section 7 are written so the
two cannot contradict each other.

## 6. Outcomes: what each test can carry at eight seeds

### 6.1 Primary, competence: solo wins of 75 per run

The three contrasts of section 1.2 on the 32 runs; the blocked ANOVA with Holm; the per-seed paired contrasts and
the permutation check beside it (1.3, 1.5); the pooled 600-game counts per cell with Wilson intervals and Fisher's
exact against `d_control` as a panel-level description, not a test (design 1.5; EXP6_STATS_REVIEW.md 2.3: all 32
champions play the same 75 games, seeds 50000 to 50074, so the run-level sd is entirely between champions). The
DE plan's confirmation rule (3.4) maps the tests to arms: `d_kl` is confirmed by the KL main effect, `d_sched` by the
schedule main effect, `d_both` only when both pass and the interaction is not significantly negative; no fourth test
is added. Power and precision: sections 2 and 4.

### 6.2 Primary, efficiency: samples to the win criterion

Per run, iterations to the criterion, right-censored at 3,150. Two facts set the expectation for 6D. The S1 control
met the criterion in 2 of 5 runs (1,808 and 2,836; three censored; restricted mean at 3,150 of 2,819 iterations,
EXP6_STATS_REVIEW.md 3.1), so a fresh eight-run control at the same rate yields about three events. The five
finished `linear` cells of 6B met it in **5 of 5** runs, at 1,880; 2,326; 2,405; 1,570; 1,679 iterations (mean
1,972; `results/linear_s*_2026*/results.csv`, columns `reached_criterion` and `iterations_to_criterion`), which is
847 iterations sooner than the control's restricted mean on the point estimate. Fisher's exact on 5 of 5 against 2
of 5 is p 0.083 one-sided, the most five seeds can say (EXP6_STATS_REVIEW.md 3.2). Those five cells are read here
only to set a planning assumption; the 6B analysis is the frozen script's, after the cosine arm finishes, and this
page makes no 6B claim.

What 16 against 16 can do, simulated with exponential criterion times at the control's 0.40 event rate by the cap,
right-censoring at 3,150, 2,000 replicates:

| Comparison | HR 2 (treatment event rate 0.64) | HR 3 (0.78) | HR 5 (0.92) |
| --- | --- | --- | --- |
| Main effect, 16 v 16, log-rank at 0.05 | 0.29 | **0.66** | **0.96** |
| Main effect, 16 v 16, Fisher one-sided on event counts | 0.28 | 0.61 | 0.92 |
| One arm against `d_control`, 8 v 8, log-rank | 0.17 | 0.38 | 0.73 |

If a schedule arm keeps anything like 5 of 5, the schedule main effect on the criterion is a hazard ratio well above
3 and the log-rank will see it (6 of 16 events against 14 of 16 is Fisher p 0.005). That makes 6D the first stage in
the campaign where an efficiency claim can be confirmatory rather than descriptive. The **registered analysis** is
the design's: section 2.4 names "the same two-way ANOVA on the restricted mean criterion time" (main effects and
interaction, Holm over three), and section 1.7 item 2 names the Kaplan-Meier curves with right-censoring at 3,150,
the log-rank test and the difference in restricted mean time to criterion at 3,150 with a bootstrap interval over
runs. Neither says the log-rank is stratified, and neither ranks it above the restricted-mean ANOVA. The restricted
mean is exactly the mean of min(time, 3,150) over the runs, so the registered ANOVA is a two-way layout on that
per-run variable; its sd is unknown (the five controls' bootstrap half-width was about 480 iterations), so no power
figure is given for it here, and the log-rank power table above is the planning figure for the stage, not the
registered test's own power. **Proposal:** the main-effect log-rank is run stratified by the other factor (16 against
16 within each level of the other lever, which is the form the simulation above assumed) and reported beside the
registered ANOVA as a robustness check, with the restricted mean difference and its bootstrap interval over runs as
the effect size; if the stratified log-rank and the registered ANOVA disagree on which side of 0.05 they fall, the
page says so and the verdict follows the registered test, as section 1.3 does for the wins outcome. The interaction
on the criterion time is exploratory for the same reason as on wins. Censoring is treated as censoring: a run at the
cap contributes 3,150 and a censoring flag, never a dropped row.

The ladder climb (iterations to enter beat 23) is the efficiency proxy the design names (1.7 item 2: Welch's t on
iterations to enter beat 23). It is uncensored in the five S1 controls, whose sd is the 430 used below
(EXP6_STATS_REVIEW.md, summary and 1.2), but it is **not uncensored in every 64-game run so far**: 5 of the 10 6A
treatment runs never entered beat 23 (k_strong seeds 16, 19, 20, 21 and k_mild seed 22; EXP6A_RESULTS.md 1.1, and
1.3: "1 of 5 (four never) | 4 of 5 (one never)"), and 6A set each at 3,150 and flagged it. The outcome is therefore
right-censored at the cap in the same way as the criterion time, the charter's Standards require that to be treated
as censoring, and the 2026-12-08 decision entry already adopted "the restricted mean and the exact test on the
censored ladder-climb outcome". For 6D the ladder climb is treated as a censored outcome: the restricted mean of
min(time, 3,150) per arm with a bootstrap interval over runs, the main-effect contrast on it, and a log-rank beside
it, on the same footing as the criterion-time analysis above. The t figures that follow are **conditional on no
censoring in the 6D arms** and on the five-control sd: a 16-against-16 main effect has se 152 iterations and detects
447 at 0.05 and 528 at the Holm level; power for the design's 500-iteration difference is 0.88 and 0.75; the
interaction detects about 1,050 at the Holm level and is exploratory. A treatment arm that stalls below beat 23 in
any run breaks that assumption: the censored values sit at 3,150, the arm's spread is no longer the controls' 430
(k_strong had four of five at the cap), and the Welch/ANOVA t on the raw values is then a description of the
min(time, 3,150) numbers, not the test that carries the verdict. If every S2 run enters beat 23, the design's Welch t
is reported as named and the restricted mean agrees with it by construction. The merit-exit count
(EXP6_STATS_REVIEW.md 3.3) travels with it.

### 6.3 Secondary: population rate under the corrected 0.25 line

Per run, the six-copy team's share of 75 population games; the same two-way layout, descriptive. The chance line is
**0.25** (six copies in a 24-tribute field; ERRATUM_POPULATION_CHANCE.md; EXP6_DE_PLAN.md 2.3 says the 6D page must
not repeat 0.207). Each cell's mean against 0.25 by a one-sample t over its eight runs is a reference, not a test of
the lever. For orientation, the S1 control's rates were 0.280, 0.200, 0.240, 0.280, 0.213 (mean 0.243;
EXP6A_RESULTS.md 1.1) and the five `linear` cells' 0.267, 0.227, 0.160, 0.253, 0.187 (mean 0.219), all consistent
with the line. No arm's team is expected above it, and the page should distinguish observed-above-chance from
statistically-supported-above-chance as the owner's item 4 requires.

### 6.4 Secondary: the H-083 batch share and the window-to-batch gap

H-083 (HYPOTHESES.yaml: the window-to-batch gap is dominated by the running maximum of six-game means) motivated the
proposal, recorded during 6A, that progression be measured on the confirmation batch rather than the window
(EXP6_STATS_REVIEW.md 4; EXP6A_RESULTS.md 3 found the gap in all three arms, median 0.15 to 0.22 on the beat
lessons). For 6D, per run: the median window-to-batch gap over the beat lessons, the best confirmation-batch share on
beat 1 and beat 3 (H-084's batch twin), and the merit-exit count; each in the two-way layout with Mann-Whitney over
runs per main effect; all descriptive, no correction, labelled exploratory. The mechanism question is whether a
lever that makes the policy move less per update (target-KL, a decaying rate) shrinks the gap; 6A's mild arm did not
(EXP6A_RESULTS.md 3). The share rule is the lesson-based one of row 12 (a share as recorded on the survival lessons,
`wins / games` elsewhere).

### 6.5 Secondary: wall clock

All 32 cells run on one code version (the owner's decision 3: 0.12.2 after 6C, with fresh controls), so hours are
comparable within the stage and `d_control`'s hours need no blanking. Descriptive, with the launch-day
`profile_training.py --quick` figure on record (design 1.7) and any CPU sharing logged.

## 7. The decision categories, as prospective rules on the run-level interval

The owner's item 10 asks for explicit categories: evidence of practically meaningful improvement, improvement
smaller than the threshold, harm, inconclusive, and equivalence. They are written here for the **competence
primary**, per main effect; the same rules apply to the interaction with the words synergy and interference in place
of improvement and harm, and to the restricted mean criterion time with the sign reversed (sooner is better) and a
margin stated by the lead before launch (section 10). Notation: the contrast's point estimate E, its two-sided 95
percent interval (L, U) from the registered blocked ANOVA, its Holm-adjusted p over the three tests p_H, and the
margin M = 5 wins. Positive E favours the lever.

| # | Category | Rule | Design 1.7 verdict it maps to |
| --- | --- | --- | --- |
| 1 | Evidence of practically meaningful improvement | p_H < 0.05 and L > 0 and E >= M. For the "lever confirmed" statement the design adds: restricted mean criterion time not worse on the point estimate. Sub-label "meaningful at the lower bound" when L >= M. | **beats the control** |
| 2 | Improvement smaller than the threshold | p_H < 0.05 and L > 0 and U < M. The interval is inside the margin by construction, so the row carries the sub-label "and equivalent to within the margin". | fails (as a lever); a real, small gain |
| 3 | Harm | p_H < 0.05 and U < 0. Sub-label "harm of at least the threshold" when U <= -M; sub-label "and equivalent to within the margin" when -M < L. | fails |
| 4a | Inconclusive | L <= 0 <= U and U >= M (the interval covers zero and the threshold), or the unadjusted interval excludes zero but p_H >= 0.05 (sub-label "within the margin" when -M < L and U < M) | inconclusive |
| 4b | Inconclusive on size | p_H < 0.05 and L > 0 and E < M <= U (improvement shown; a meaningful size neither shown nor excluded) | inconclusive |
| 4c | No meaningful improvement; harm not excluded | L <= 0 <= U and U < M and L <= -M | fails |
| 5 | Equivalence (negligible effect) | L <= 0 <= U and -M < L and U < M: the whole 95 percent interval inside the margin **and covering zero**. This is TOST with two one-sided tests at alpha 0.025 each; the 90 percent version (TOST at 0.05) is reported beside it, labelled, and is not the verdict. | fails; and the design's "evidence of a negligible effect" |

Precedence. Category 5 applies only to an interval that covers zero; an interval inside the margin that excludes
zero is category 2 (or 3, or 4a's second clause when Holm does not reach 0.05) and carries the "equivalent to within
the margin" sub-label instead, so "a real gain too small to matter" and "no detectable effect" stay distinct
sentences. With that rule the categories are exhaustive and mutually exclusive given (E, L, U, p_H): a Holm-
significant contrast (p_H < 0.05) has an unadjusted interval that excludes zero, so rows 1, 2, 3 and 4b cover that
case (L > 0 with U < M, with E < M <= U, or with E >= M; or U < 0) and rows 4a, 4c and 5 cover p_H >= 0.05 (the
interval excludes zero, or covers zero with U >= M, or covers zero with U < M and L <= -M, or covers zero with
-M < L and U < M). The categories refine rather than replace the design's three verdicts: category 1 is "beats",
categories 2, 3, 4c and 5 are the cases the design calls "fails" (the interval excludes +5), and 4a and 4b are
"inconclusive". Nothing in the design's rule changes.

What eight seeds make reachable, at sd 3.56 (half-width 2.6, Holm-first-step significance at |E| > 3.3):

- Category 1 needs E >= 5 (the 5-win clause binds, because 3.3 < 5); "meaningful at the lower bound" needs E > 7.6.
- **Category 2 is unreachable**: it needs L > 0 (E > 2.6) and U < 5 (E < 2.4) at once. It becomes reachable only if
  the observed residual sd is under about 3.4 (half-width under 2.5), and then only for E in a band a few tenths of
  a win wide. The page should say prospectively that at eight seeds a real improvement smaller than the threshold
  will almost always land in 4a or 4b, not in 2.
- Category 3 needs E < -2.6; category 5 needs |E| < 2.4; 4c needs E in (-2.6, -2.4), a sliver.
- For the **interaction** (half-width 5.2): category 5 is unreachable at any E; categories 1 to 3 need |E| > 6.6 at
  the Holm level; everything else is 4a. The interaction's realistic outcomes are "inconclusive" or "interference /
  synergy of 7 wins or more", and the entry should say so (section 8).

At sd 2.49 the bands open (half-width 1.8; category 2 for E in (1.8, 3.2); interaction equivalence for |E| < 1.3),
but that anchor is not expected to hold at the control's rate.

Superiority against no-benefit, the owner's distinction. "No evidence of improvement" (4a, 4c) and "evidence of no
meaningful improvement" (5, and 2 for the threshold) are different sentences, and the categories keep them apart.
6A's k_mild, read under these rules with its five-seed interval (-2.9 to +6.5), is 4a: the interval covers zero and
the threshold. 6D's main effects will land in 2, 4b, 4c or 5 far less often than in 1, 3 or 4a, because the
half-width is about half the margin; that is the precision eight seeds buy, no more.

## 8. Does eight seeds give adequate interaction power? No. What to do

**Plainly, prospectively:** at the control's sd of 3.56, eight seeds a cell detect an interaction of about 8.7 wins
at the Holm level and 7.4 unadjusted, with power 0.29 for a 5-win interaction and 0.58 for 7. The interaction's 95
percent interval will be about plus or minus 5.2 wins, wider than the practical threshold. An interaction under
about 8 wins, in either direction, will be reported as inconclusive by construction, and additivity cannot be
declared. This is what the design (2.4, Limitations) and the DE plan (section 0) already say in fewer figures; it is
restated here so it is on record before any S2 run, and so that no reading of a null interaction as "the effects
add" appears in the 6D page.

Seeds that would fix it, blocked design, power 0.80:

| Target interaction | alpha 0.05 | alpha 0.0167 (Holm first step) |
| --- | --- | --- |
| 5 wins at sd 3.56 | 17 seeds a cell (68 runs) | 23 seeds a cell (92 runs) |
| 7 wins at sd 3.56 | 9 (36 runs) | 12 (48 runs) |
| 8 wins at sd 3.56 | 7 (28 runs) | 10 (40 runs) |
| 5 wins at sd 2.49 | 9 (36 runs) | 12 (48 runs) |

And what adding seeds within plan A would buy. COMPUTE_BUDGET.md carries three per-cell figures and they are kept
apart here as it labels them. The cap figure is 4.0 h a cell (section 3.1). The **measured 0.12.1** figure is 2.40 h
for a cell that reaches the cap (control_s22, section 6.1); on that basis 6D is 77 h (128 at the cap) and 6E 38 h
(58 at the cap), 6C about 20 h (40), 6B about 16 h, and the 273.0 h that remained after 6A leaves about **120 h at
measured 0.12.1 costs and about 7 h at the cap figures** before any addition. The **standardised 0.12.2 estimate**
of section 6.2, the revision the owner's item 3 required and the version 6D is approved to run on, is 6A's mean
2.03 h a cell divided by the measured 1.25x, **1.62 h a cell**: 6D about 52 h, 6E about 26 h, 6B to 6E about 113 h
in all, and about 160 h of the authorisation unspent if the projection holds (6.2 notes the rows may understate by
up to about a tenth, 6D 57 h, if the speedup is 1.14x on the whole run). 7D's four hours are tracked separately.

| Addition to 6D | Cells | Hours, measured 0.12.1 (6.1) | Hours, 0.12.2 estimate (6.2) | Hours, cap (3.1) | Interaction detectable at 0.0167, sd 3.56 | Main effect detectable |
| --- | --- | --- | --- | --- | --- | --- |
| None (eight seeds) | 32 | 77 | 52 | 128 | 8.7 | 4.4 |
| Four seeds (31 to 34) | +16 | +38 | +26 | +64 | 7.0 | 3.5 |
| Eight seeds (31 to 38) | +32 | +77 | +52 | +128 | 6.0 | 3.0 |

Four more seeds move the detectable interaction from 8.7 to 7.0 wins for about 26 to 64 h (26 at the 0.12.2
estimate, 38 at the measured 0.12.1 cost, 64 at the cap) and would consume half of S3 = {31 to 38}, which
EXP7_DESIGN.md 2.2 holds as experiment 7's reserve confirmatory set. Eight more seeds reach 6.0, still above the
threshold, and do not fit at the cap figures. No affordable addition makes the interaction test confirmatory at the
5-win margin on any of the three bases. And the hours 6.2 projects as unspent are not available for it anyway: the
owner's rule (RESEARCH_DECISIONS.md 2026-12-11, items 3 and 12; COMPUTE_BUDGET.md 6.2) is that savings against the
authorisation are not authorisation for new spending, and seeds added to an approved stage are new spending under
that rule as much as a new campaign is.

**Recommendation: accept the limitation.** Run 6D at eight seeds as approved; write into the decision entry, before
the first S2 cell, that the interaction test is **exploratory** (powered only above about 8 wins; its interval cannot
declare additivity), that H2 can be refuted only by an interference of that size, and that the `d_both` confirmation
rule of EXP6_DE_PLAN.md 3.4 ("not significantly negative") is therefore a weak guard, not a test of additivity. Spend
no seeds on the interaction. If the lead nevertheless wants a stronger interaction reading, the only addition worth
costing is the four-seed one, at about 26 to 64 h (0.12.2 estimate to cap) and half of experiment 7's reserve, its
gain is 8.7 to 7.0, and it would need the owner's separate authorisation.

## 9. A stronger screening and selection rule for experiment 7 (proposal; 6A to 6D unchanged)

The registered rule picks a level for confirmation on the point estimate alone: the better ranking statistic,
provided it exceeds the control's mean (design 1.7, 2.4; EXP6_DE_PLAN.md 1). Its weakness is known and documented,
not rewritten (owner's item 1): under the null a single arm passes with probability 0.50 and at least one of a
stage's two arms with 0.67 (EXP6_STATS_REVIEW.md 2.1, row 14), so a confirmatory stage is launched on noise two
times in three when nothing works. The cost is compute, not validity, because S2 leans on nothing from S1. For
experiment 7, whose stages also screen on S1 and confirm on S2 (EXP7_DESIGN.md 2.2), the following is proposed; the
numbers are from a simulation of 5 against 5 at sd 3.56 with the shared control, 200,000 replicates.

**Proposed rule (two conditions, both required):**

1. **A minimum posterior probability of any benefit.** Under a flat prior the posterior P(delta > 0) is one minus the
   one-sided Welch p; require **P(delta > 0) >= 0.85**. Equivalently, the arm's mean exceeds the control's by at least
   about 1.1 standard errors (t_{0.85} at 8 df is 1.11).
2. **Non-inferiority on the ladder outcome.** The arm's restricted mean criterion time at the cap (or the stage's
   named ladder outcome) is not worse than the control's by more than a stated margin on the point estimate; a
   quarter of a patience window, **250 iterations**, is proposed as the margin, and the bootstrap interval of the
   difference is reported beside it.

What it trades, per arm, at sd 3.56 and five seeds:

| Rule on competence | Selected under the null (one arm) | At least one of two null arms selected | Selected when the true effect is 5 wins |
| --- | --- | --- | --- |
| Point estimate above the control (registered) | 0.50 | 0.67 | 0.99 |
| P(delta > 0) >= 0.80 | 0.20 | 0.33 | 0.91 |
| **P(delta > 0) >= 0.85** | **0.15** | **0.24** | **0.87** |
| P(delta > 0) >= 0.90 | 0.10 | 0.17 | 0.80 |
| P(delta > 0) >= 0.95 (a one-sided test at 0.05) | 0.05 | 0.09 | 0.65 |

At 0.85 the rule cuts null launches from two in three to one in four while keeping 87 percent of true 5-win levers.
Setting it at 0.95 would make screening a significance test and lose a third of the true levers, which is the
objection the DE plan raised to requiring significance at five seeds; 0.85 is the proposed compromise and the owner
may move it. An alternative second condition, simpler and with the same intent, is a point estimate of at least half
the practical threshold (E >= 2.5 wins); it is reported here as the fallback form.

Calibration against the screening results already seen, for information and not as a change: k_mild's five-seed
contrast gives P(delta > 0) = 0.80 (se 2.05 from its interval), P(delta > 2.5) = 0.37, P(delta > 5) = 0.08, and its
restricted mean is +239 iterations, inside the 250 margin; under the proposed rule it would not have been selected
on condition 1 and would have passed condition 2. The five finished `linear` cells give P(delta > 0) = 0.91 on
+2.6 wins (interval -1.75 to +6.95, Welch df 5.05) and -847 iterations on the criterion, which pass both. These are
calibration points; the 6D selection stands as registered.

Why "selection for investigation" and "evidence of efficacy" stay apart under either rule: selection is a decision
about where to spend S2 hours and tolerates a high false-selection rate; efficacy is 6D's own test on S2 with its own
control. The page for any stage that selects a level should print the selection probability under the null beside
the choice, as EXP6A_RESULTS.md 6.3 does.

## 10. What this review asks the lead to write into the decision entry

Nothing below changes a registered element; each is a sentence recorded before the first S2 cell so that the 6D
page cannot be accused of reading its limits off the data.

1. The analysis is the two-way ANOVA on per-run solo wins **with seed as a block** (21 residual df), Holm over the
   three tests; the per-seed paired contrasts, the Welch-type main effects and the within-seed permutation test are
   reported as robustness checks (sections 1.3 to 1.5, proposals).
2. The interaction is defined as the difference of differences, (B - S) - (K - C), in wins (section 1.2).
3. The interaction test is exploratory: detectable about 8.7 wins at the Holm level at sd 3.56; interval about
   plus or minus 5.2; additivity cannot be declared; H2 is refutable only by an interference of about 8 wins
   (section 8).
4. The five decision categories of section 7, with the note that category 2 is unreachable and category 5
   unreachable for the interaction at sd 3.56.
5. The efficiency primary's registered test is the design's two-way ANOVA on the restricted mean criterion time
   (EXP6_DESIGN.md 2.4), with the Kaplan-Meier curves, log-rank and restricted mean difference with a bootstrap
   interval over runs of 1.7 item 2 beside it, treating runs at the cap as censored (entered at 3,150 and flagged).
   The stratified main-effect log-rank of section 6.2 is a **proposal**, reported as a robustness check, and the
   verdict follows the registered test if they disagree. The ladder climb (iterations to enter beat 23) is
   right-censored in the same way (5 of 10 6A treatment runs never entered) and is analysed as a censored outcome
   (section 6.2). A non-inferiority margin for the criterion time (250 iterations is proposed) is stated now so that
   category rules apply to it (sections 6.2, 7).
6. The population chance line is 0.25 (section 6.3).
7. The planning sd is 3.56; the S2 control's sd and the pooled residual are reported when in, descriptively, and
   do not change any rule (section 3).

## 11. Sources

Every figure above traces to: [EXP6_DESIGN.md](EXP6_DESIGN.md) 1.2 to 1.7 and 2.4 (the unit, S2, outcomes, the
5-win threshold, the analysis plan and verdict rule, "Holm over three"); [EXP6_DE_PLAN.md](EXP6_DE_PLAN.md) 0, 1,
2.1 to 2.3, 3.4, 4.3 (the arms, the 3.6 / 4.3 / 8.6 figures at 28 df, the confirmation mapping, the hours);
[EXP6_STATS_REVIEW.md](EXP6_STATS_REVIEW.md) 1.1 to 1.3, 2.1, 2.3, 3.1 to 3.3, 4, 5 (sd 3.56 and its interval, the
2.49 anchor and why it does not transfer, the 0.67 selection probability, the deterministic panel, the control's 2 of
5 events and restricted mean 2,819, the ladder sd 430 over the five controls only, H-083);
[../analyses/EXP6A_RESULTS.md](../analyses/EXP6A_RESULTS.md) 1.1 to 1.5, 3, 6.3 (k_mild and k_strong, the five
treatment runs that never entered beat 23 and were set at 3,150, the pooled residual 3.58, the population rates, the
selection-rule reading);
[../analyses/EXP6B_LOG.md](../analyses/EXP6B_LOG.md) and `results/linear_s{16,19,20,21,22}_2026*/results.csv`
(`tournament_win_rate` x 75 = 10, 13, 11, 10, 10; `iterations_to_criterion`; `population_win_rate`);
[../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) 3.1, 6.1 and 6.2 (4.0 h cap; 2.40 h measured on 0.12.1 and 273.0 h
remaining after 6A; the standardised 0.12.2 estimate of 1.62 h a cell, 6D about 52 h, 6E about 26 h, 6B to 6E about
113 h, about 160 h unspent, and the owner's rule on savings);
[ERRATUM_POPULATION_CHANCE.md](ERRATUM_POPULATION_CHANCE.md) (0.25); [EXP7_DESIGN.md](EXP7_DESIGN.md) 2.2 (S3 = 31
to 38); `HYPOTHESES.yaml` (H-083, H-084); [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) 2026-12-11 and
2026-12-08; [../RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md) (Standards). Computations: SciPy exact noncentral t for
power and detectable effects; t quantiles for half-widths; `statsmodels.duration.survfunc.survdiff` and
`scipy.stats.fisher_exact` for the survival simulation (exponential times, 0.40 control event rate by 3,150, 2,000
replicates a cell); a 200,000-replicate normal simulation for the selection rules. The scripts are session scratch
files and are not part of the repository.

## Review

**Date:** 2026-12-11. **Reviewer:** an independent editor applying the verified findings of a second statistics
reading of this page against main `f4d2d63`; the reviewer did not write the page. **Verdict:** the page's power,
precision and seed-count figures for the wins outcome stand; four findings required correction and were applied
above, none of which changes a registered element of 6A to 6D. The scope of this review is the four findings; no
other claim on the page was re-derived.

Fixes applied:

1. **Ladder climb censoring (high).** Section 6.2 said the ladder climb was "uncensored in every 64-game run so far".
   EXP6A_RESULTS.md 1.1 and 1.3 show 5 of the 10 6A treatment runs never entered beat 23 (k_strong seeds 16, 19, 20,
   21; k_mild seed 22), each set at 3,150 and flagged; the sd 430 is the five controls' alone (EXP6_STATS_REVIEW.md
   summary, 1.2). The paragraph now states the censoring, treats the ladder climb as a censored outcome for 6D
   (restricted mean with a bootstrap over runs, log-rank beside it), keeps the t figures labelled as conditional on
   no censoring in the 6D arms, and says that a treatment arm stalling below beat 23 breaks that assumption. Section
   10 item 5 and section 11 carry the same correction.
2. **Category overlap (medium).** As printed, category 2 was a strict subset of category 5, category 3 with L > -M
   also met 5, and 4a's second clause met 5 whenever the interval sat inside the margin, so the "exhaustive and
   mutually exclusive" sentence was false. Category 5 now requires L <= 0 <= U, 4c's boundary is L <= -M, rows 2, 3
   and 4a carry an "equivalent to within the margin" sub-label where the interval lies inside the margin, and a
   precedence paragraph shows the partition. The reachability statements of section 7 are unchanged by the fix.
3. **Hours basis (medium).** Section 8, the summary paragraph and the sources cited COMPUTE_BUDGET.md 6.1 only (2.40
   h a cell measured on 0.12.1: 6D 77 h, 6E 38 h, about 120 h left) and ignored 6.2, the 2026-12-11 revision the
   owner's item 3 required (1.62 h a cell on 0.12.2: 6D about 52 h, 6E about 26 h, 6B to 6E about 113 h, about 160 h
   unspent). Both bases are now given and labelled as 6.2 labels them; the four-seed addition is 26 h at the 0.12.2
   estimate, 38 h measured, 64 h at the cap. The recommendation does not change, and the section now states the
   owner's rule that savings are not authorisation for new spending, including added seeds.
4. **Registered efficiency test (medium).** Section 6.2 and section 10 item 5 presented a stratified main-effect
   log-rank as "the pre-stated test" for the efficiency primary. The registered analysis is EXP6_DESIGN.md 2.4's
   two-way ANOVA on the restricted mean criterion time with 1.7 item 2's Kaplan-Meier, unstratified log-rank and
   restricted mean difference beside it; neither names stratification. The stratified log-rank is now marked as a
   proposal reported as a robustness check, and the verdict follows the registered test if they disagree, as
   section 1.3 does for wins.

Declined: none. Each finding was checked against the named source lines and held.

Files written: this page only. Nothing under `results/` was read for the review beyond what the page already cites,
nothing was trained, and no git state changed.
