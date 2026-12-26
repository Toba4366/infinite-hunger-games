# Statistical reporting standard (proposed, for the owner's approval)

Status: **proposal, 2026-12-25, Lane E of the 6F logging work.** Nothing here changes a registered verdict, a frozen
design or a graded finding. It applies to designs written after the owner approves it. Section 8 holds the exact text
proposed for RESEARCH_CHARTER.md, the FINDINGS.md grading rules and the results-page template; those files are not
edited by this page.

Sources read: RESEARCH_CHARTER.md (Standards), FINDINGS.md "Evidence-grading rules", analyses/STATS_AUDIT.md,
designs/EXP6_STATS_REVIEW.md, designs/EXP6D_STATS_REVIEW.md (section 7, the categories), designs/EXP6F_DESIGN.md
(sections 3 to 5), and the 6F stage 1 outputs in `results/exp6f_analysis/an_corrected/` (`contrasts.csv`,
`resampling.csv`, `cells.csv`, `summary.md`). Numbers quoted from the outputs were checked against those files.

## 1. Why a standard

Three habits recur in the program's write-ups and cause confusion.

1. A p value is reported without the size of the effect, or a size without an interval.
2. An ordinary 95 percent interval sits beside a Holm-adjusted p value. The two answer different questions, and a
   reader can take the interval to carry the multiplicity adjustment when it does not.
3. "Significant" is read as "large enough to matter". Detecting that an effect is not zero and showing that it is at
   least as large as a stated practical threshold are different statements.

The standard fixes the fields every confirmatory comparison reports, a five-word vocabulary that keeps the second and
third habits apart, and the rule that every procedure is fixed before the data are read.

## 2. Terms, each explained once

- **Experimental unit.** The thing that is independent. Here it is one independently trained run (one training seed in
  one condition). A game, an iteration or a tournament is not a unit. RESEARCH_CHARTER.md, Standards.
- **Effect estimate.** The difference (or ratio) between conditions, in the outcome's own units, for example wins of
  75 or log environment interactions.
- **Confidence interval (CI).** A range computed so that, over many repetitions of the experiment, 95 percent of such
  ranges would contain the true effect. It is a statement about the procedure, not about one range.
- **Unadjusted interval.** The ordinary 95 percent interval for one comparison, ignoring that other comparisons were
  made.
- **Multiplicity.** Making several tests raises the chance that at least one looks significant by luck.
- **Family.** The set of tests an adjustment treats together. It is named in the design, before data.
- **FWER (family-wise error rate).** The chance of at least one false positive in the family. Holm and Bonferroni
  control it.
- **FDR (false discovery rate).** The expected share of false positives among the results called discoveries.
  Benjamini-Hochberg controls it. It is a weaker, more permissive guarantee than FWER.
- **Raw p.** The p value of one test, unadjusted.
- **Adjusted p.** The p value after the family's procedure. For Holm it is the smallest significance level at which the
  procedure would still reject that test.
- **Practical threshold (margin, M).** The smallest effect worth acting on, stated in the design before the data. The
  program already calls it the margin.
- **Reference hypothesis.** The effect value the test is set against. Usually zero. For a threshold claim it is the
  margin.
- **Censoring.** A run stopped (at the cap) before the event (the win criterion) happened. Its true time is only
  known to be larger than its stop.
- **Restricted value.** Each run's time capped at a common horizon tau, so every run is observed up to tau.
- **Restricted geometric mean.** The geometric mean (the exponential of the mean of the logs) of restricted values.

## 3. The reporting standard

### 3.1 Required fields

Every substantive confirmatory comparison (a member of a registered family, or a comparison a finding's grade rests
on) reports all fourteen fields (the fill-in table has 15 rows: the 14 fields plus a first row naming the comparison). A field that does not apply is written "not applicable" with the reason; it is
never left out.

| # | Field | What goes in it |
| --- | --- | --- |
| 1 | Effect estimate | Point estimate in the outcome's own units, with the sign convention in words ("positive means fewer interactions") |
| 2 | Relative effect | Ratio or percent change, where it means something. Back-transformed from a log scale; not for wins of 75 or rates near zero |
| 3 | Interval | The interval, its level, and a **label**: "unadjusted 95%" or "multiplicity-adjusted 95%, by method X" (section 5) |
| 4 | Raw p | The unadjusted p of the registered test |
| 5 | Adjusted p | The family's adjusted p and the method ("Holm over 8"), or "none: outside the family" |
| 6 | Reference hypothesis and practical threshold | The null value tested and the margin M with its units, and where the margin was registered |
| 7 | Independent training runs | Number of runs, per condition and in total, and the number lost, censored or at the horizon |
| 8 | Experimental unit | Named explicitly (normally one training run) and, for blocked designs, the block (the seed) |
| 9 | Statistical method | Model, degrees of freedom, test, and any resampling check beside it |
| 10 | Power or precision limitation | What size of effect the design could resolve (interval half-width against M), written before reading the result |
| 11 | Evidence classification | One of the five words in section 4, and the registered category (1 to 5) where one exists |
| 12 | Scientific implication | What the result says about the mechanism or the question, and what it does not |
| 13 | Operational implication | What the project does or does not change as a result (a default, a next experiment, nothing) |
| 14 | Status | Confirmatory, secondary, or exploratory (section 7), and the design the registration lives in |

### 3.2 Fill-in table

Copy this block into a results page and fill every cell.

```
| Field | Entry |
| --- | --- |
| Comparison and outcome | <factor level A versus B, on outcome Ox> |
| Effect estimate (own units, sign) | <value> <units>; positive means <direction> |
| Relative effect | <ratio or percent, with how it was back-transformed> |
| Interval | <L> to <U>, <unadjusted 95% / multiplicity-adjusted 95% by method> |
| Raw p | <value> (<test>) |
| Adjusted p | <value> (<method> over <m> tests) |
| Reference hypothesis, threshold | H0: <value>; practical threshold M = <value> <units>, registered in <file, date> |
| Independent training runs | <n per condition>, <n total>; <n censored / lost> |
| Experimental unit, block | <training run>; block = <seed> |
| Method | <model, df, resampling checks and their p> |
| Power or precision | half-width <h> against M = <M>: the design could resolve <size> |
| Evidence classification | <one of: non-zero effect established / effect beyond the practical threshold established / equivalence within margin / inconclusive / unsupported>; registered category <n> |
| Scientific implication | <one or two sentences> |
| Operational implication | <one or two sentences> |
| Status | <confirmatory in family of m / secondary, unadjusted / exploratory> |
```

### 3.3 Prose template

> In `<experiment>`, `<contrast>` on `<outcome>` was `<estimate>` `<units>` (`<relative effect>`; positive means
> `<direction>`), with a `<label>` 95 percent interval of `<L>` to `<U>`. The raw p was `<p>` and the `<method>`
> adjusted p over `<m>` tests was `<p_adj>`. The practical threshold, registered before the data in `<file>`, was
> `<M>`. The estimate is based on `<n>` independently trained runs (`<n per condition>` per condition, blocked by
> seed), analysed by `<method>`. The interval `<does / does not>` exclude zero and `<does / does not>` exclude the
> threshold, so the result is classified as `<word>` (registered category `<n>`). With a half-width of `<h>` against
> a threshold of `<M>`, the design `<could / could not>` resolve an effect of that size. `<One sentence on what it
> means scientifically.>` `<One sentence on what the project does because of it.>`

### 3.4 Worked example: 6F, O3, batch main effect

Source: `results/exp6f_analysis/an_corrected/contrasts.csv`, row `family, O3, batch main effect (128 - 64)`. Every
number below was checked against that row, and the back-transformed percentages were recomputed.

| Field | Entry |
| --- | --- |
| Comparison and outcome | 128 against 64 training games per update (main effect, averaged over the constant and scheduled learning rate), on O3, training learner interactions to the win criterion |
| Effect estimate (own units, sign) | -0.2832 on the natural-log scale (se 0.06618, 21 df). The sign convention is O3's: **positive means fewer interactions** (EXP6F_DESIGN.md section 3, outcome table: O3 "log ratio; positive = fewer"). The estimate is the log of (64-game geometric mean) over (128-game geometric mean), so a negative value means the 128-game runs needed **more** |
| Relative effect | The 128-game runs needed exp(0.2832) = 1.327 times the restricted geometric-mean interactions of the 64-game runs: **32.7 percent more** |
| Interval | -0.4209 to -0.1456 on the log scale, **unadjusted 95 percent**. Back-transformed, the 128-game runs needed **15.7 percent to 52.3 percent more** (exp(0.1456) = 1.157, exp(0.4209) = 1.523) |
| Raw p | 0.000333 (blocked two-way ANOVA contrast, 21 df) |
| Adjusted p | 0.00266 (Holm over the family of eight; the smallest p of the family takes the full factor of 8: 8 x 0.000333 = 0.00266) |
| Reference hypothesis, threshold | H0: no difference (0). Practical threshold M = log 1.25 = 0.2231, that is 25 percent more or fewer interactions, registered in designs/EXP6F_DESIGN.md section 3 |
| Independent training runs | 32 runs, 8 per cell, 16 per level of the factor, over seeds 39 to 46 (4 cells per seed). 17 of the 32 reached the criterion before the horizon tau_3 = 4.75e7 interactions; the other 15 sit at tau_3, so the estimate compares restricted values |
| Experimental unit, block | One independently trained run; block = training seed |
| Method | Two-way blocked ANOVA on log restricted interactions, seed as block. Caveat: the C128 cell has 0 of 8 runs at the criterion (all 8 at tau_3), so its residual variance is zero and the pooled residual is optimistic (design section 4). The exact within-pair permutation (p 0.0059, `resampling.csv`) and the seed-cluster bootstrap (studentised interval -0.4487 to -0.1441) agree with the registered test; they are labelled separately |
| Power or precision | Half-width 0.138 log units, 0.62 of the margin. The design could resolve effects of about 0.14 log units (about 15 percent), and could establish "beyond 25 percent" only for a true effect near 0.36 log units (43 percent) or larger |
| Evidence classification | **Non-zero effect established (harm: 128 games needs more interactions).** Effect beyond the practical threshold: **not established.** Registered category 3 (harm), with neither sub-label |
| Scientific implication | Doubling the games per update raised the data the learner consumed before passing the criterion, under the existing curriculum rules (the curriculum counts in iterations, so it is part of the treatment, design section 3). This is a total effect, not the isolated effect of batch size. |
| Operational implication | Does not satisfy the registered adoption rule for 128 games (design section 6 requires category 1 in favour of 128 on O3 or O4). The default stays 64 |
| Status | Confirmatory, member of the registered Holm family of eight |

Prose version:

> In 6F stage 1, running 128 games per update instead of 64 raised the training interactions to the win criterion by
> a factor of 1.33 (32.7 percent more; log-scale estimate -0.283, se 0.066, 21 df; positive means fewer
> interactions). The unadjusted 95 percent interval is 15.7 to 52.3 percent more. The raw p was 0.00033 and the Holm
> adjusted p over eight tests was 0.0027, so a harm is established: the interval excludes zero and the result stays
> significant after the adjustment. A harm of at least the 25 percent threshold is **not** established: the interval
> runs from 15.7 percent, which is below 25 percent, up to 52.3 percent. The data are compatible with a harm anywhere
> from moderate to large. The estimate rests on 32 independently trained runs (8 seeds by 4 cells), with 15 of them
> capped at the common horizon, and it is a ratio of restricted geometric means (section 6.4). It is classified
> category 3 and, in the standard's words, non-zero effect established, beyond-threshold not established.

Arithmetic and sign checks:

- Threshold: log 1.25 = 0.22314. The upper end of the harm interval on the log scale is -0.14560, whose magnitude
  0.1456 is less than 0.2231. A harm beyond the threshold would need the interval's end nearest zero to lie at or
  beyond -0.2231.
- This is the registered category 3 rule: sub-label "harm of at least the threshold" needs U <= -M. Here
  U = -0.1456 > -0.2231, so the sub-label is not earned. The sub-label "equivalent to within the margin" needs
  -M < L; here L = -0.4209, so it is not earned either. The `contrasts.csv` flags agree: `interval_beyond_margin`
  False, `interval_within_margin` False, `nonzero_detected_holm` True.
- The registered sub-labels are read on the registered, unadjusted interval, as frozen. The new rule of section 4 that
  a beyond-threshold claim also needs the adjusted interval applies to future designs only and is not applied to this
  6F verdict.
- Additional information only, computed for this page and not a registered output: a Bonferroni-width 95 percent
  interval (alpha 0.05/8, t = 3.038 on 21 df) is -0.4843 to -0.0822, that is 8.6 to 62.3 percent more. It points the
  same way: harm established, harm beyond 25 percent not.
- The same arithmetic applies to the interaction on O3 (estimate -0.4229, interval -0.6982 to -0.1476, Holm p
  0.0305; category 3, interference established): its end nearest zero is also inside the margin
  (-0.1476 > -0.2231).

## 4. The five-way evidence vocabulary

Five terms, each a statement about one comparison. They answer four separate questions, so a result can carry more
than one of the first three (a small established effect is both "non-zero" and "equivalent within the margin"). The
report names every term the data earn. The defaults of each rule are for a confirmatory comparison in a registered
family; M is the registered margin, (L, U) the registered interval, E the estimate, p_H the family-adjusted p.

| Term | Definition | Decision rule |
| --- | --- | --- |
| **Non-zero effect established** | The data exclude zero, in a stated direction, after the family's adjustment | p_H < 0.05 (so the unadjusted interval also excludes zero). The direction is the sign of E |
| **Effect beyond the practical threshold established** | The data exclude every effect smaller than the margin, in a stated direction | The interval's end nearest zero is at or beyond M in that direction (L >= M, or U <= -M), **and** p_H < 0.05. For designs registered after this standard is approved, the multiplicity-adjusted interval (section 5) must also meet it. Frozen designs use their registered sub-labels (category 1 "meaningful at the lower bound", category 3 "harm of at least the threshold") on the unadjusted interval, as registered |
| **Equivalence within margin** | The data exclude every effect as large as the margin, in both directions | The whole interval lies inside (-M, M): -M < L and U < M. This is two one-sided tests (TOST, "two one-sided tests") at 0.025 each. Equivalence is to the margin, never to zero. It is earned only by category 2, category 5, or an explicitly registered sub-label (category 3 "equivalent to within the margin"). A row whose registered verdict is 4a, including 4a's "within the margin" sub-label, does not earn it |
| **Inconclusive** | A valid, registered test was run and the interval is too wide to settle the question asked | None of the three rules above is met. Report which sides are excluded ("benefit beyond M excluded, harm not excluded") and the half-width against M |
| **Unsupported** | The evidence cannot bear the claim, whatever its p value | No valid registered test exists for the claim: not estimable (every run at the horizon, or no variation), exploratory or post hoc only, a game-level p standing in for a run-level one, the design cannot separate the factor from a confound. "Unsupported" is a statement about the evidence, never about the effect |

The registered verdict always takes precedence over the vocabulary: a term is never given to a row that its registered category withholds. Two guardrails, both already in the rubric: **inconclusive is not zero**, and **unsupported is never evidence of no
effect, of equivalence or of harm** (FINDINGS.md, grades). An interval that covers zero and is wide is inconclusive;
only an interval inside the margin is equivalence.

### 4.1 Mapping of the existing categories (no registered verdict changes)

The registered categories are defined in designs/EXP6D_STATS_REVIEW.md section 7 and applied in 6F by designs/
EXP6F_DESIGN.md section 5. The map below only adds the standard's vocabulary beside them. "Beyond threshold" in the
table means the interval end nearest zero reaches M, which the registered categories test with sub-labels.

| Category (registered name) | Registered rule (E, L, U, p_H, M) | Standard's terms | Notes |
| --- | --- | --- | --- |
| 1 Practically meaningful improvement (synergy, for an interaction) | p_H < 0.05, L > 0, E >= M | **Non-zero effect established** (favourable). **Beyond threshold established only with the sub-label "meaningful at the lower bound" (L >= M).** Otherwise the size is at or above M at the point estimate only | Category 1 is a point-estimate threshold rule, so the word "beyond threshold established" is stronger than the category when L < M. Reports must say which. 6D's "lever confirmed" statement adds a clause: restricted mean criterion time not worse on the point estimate (EXP6D_STATS_REVIEW section 7); without it the lever is not called confirmed |
| 2 Improvement smaller than the threshold | p_H < 0.05, L > 0, U < M | **Non-zero effect established** and **equivalence within margin** (the whole interval is inside the margin) | A real effect too small to matter. At eight seeds it is almost unreachable on wins (EXP6D_STATS_REVIEW section 7) |
| 3 Harm (interference, for an interaction) | p_H < 0.05, U < 0 | **Non-zero effect established** (harm). Beyond threshold only with sub-label "harm of at least the threshold" (U <= -M). Equivalence to the margin only with sub-label "equivalent to within the margin" (-M < L) | The 6F O3 example is category 3 with neither sub-label: harm established, harm beyond the threshold not |
| 4a Inconclusive | L <= 0 <= U and U >= M; or unadjusted interval excludes zero but p_H >= 0.05 | **Inconclusive.** In the second clause the additional note "unadjusted interval excludes zero, not after Holm", with no non-zero claim | Registered verdict "inconclusive" unchanged. The second clause, including its "within the margin" sub-label, is **not** equivalence and not a non-zero claim: the registered verdict takes precedence, and it must never be written as "significant" or "equivalent" |
| 4b Inconclusive on size | p_H < 0.05, L > 0, E < M <= U | **Non-zero effect established** (favourable); size **inconclusive**: neither beyond the threshold nor within the margin | Two terms at once, by design: the effect is real, its size undecided |
| 4c No meaningful improvement; harm not excluded | L <= 0 <= U, U < M, L <= -M | **Inconclusive**, with the note "benefit beyond the threshold excluded; harm beyond the threshold not excluded" | Registered verdict "fails" unchanged; it fails as a lever, not as proof of no harm |
| 5 Equivalence (negligible effect) | L <= 0 <= U, -M < L, U < M | **Equivalence within margin** | TOST at 0.025 each; the 90 percent TOST at 0.05 is reported beside it, labelled, and is not the verdict |
| (no category: not estimable, degenerate, exploratory) | all runs at the horizon, no variation, or no registered test | **Unsupported** | 6F design section 4: "not estimable, never negligible" |

Reading the table: the registered verdicts keep their meaning (category 1 "beats"; categories 2, 3, 4c and 5 "fails";
categories 4a and 4b "inconclusive"). The standard adds a second tag, in the way 6F already adds "non-zero
detected at Holm" or "zero not excluded" to every family contrast (design section 5). The second tag is one of the
five terms.

## 5. Interval labelling beside Holm p values

### 5.1 The rule

An interval is never printed without its label. Two labels exist.

- **Unadjusted 95 percent interval**: the ordinary interval for one comparison. It has 95 percent coverage for that
  comparison alone.
- **Multiplicity-adjusted 95 percent interval, by method**: an interval widened so that all intervals in the family
  contain their true effects together, with at least 95 percent probability. The method is named.

6F's category intervals are unadjusted (design section 5: "Holm adjusts the p values only"). That is consistent, but
the table then pairs an unadjusted interval with an adjusted p value. A reader can wrongly take the interval to be
adjusted. Rule for results pages from now on: the column heading says "unadjusted 95% interval" next to every "Holm
p", and the prose says that the interval's exclusion of zero is not the adjusted decision. Registered verdicts
already handle this correctly: a Holm-significant contrast always has an unadjusted interval that excludes zero, but
the reverse does not hold (EXP6D_STATS_REVIEW section 5), and category 4a's second clause records that case.

### 5.2 Options for multiplicity-adjusted intervals (future designs only)

| Option | Construction | Properties | When to use |
| --- | --- | --- | --- |
| Bonferroni-width | Use level 1 - 0.05/m for each interval (m = family size) | Simultaneous coverage at least 95 percent under any dependence; simple; conservative. Matches the Holm adjusted p only for the smallest p of the family | The only adjusted interval this standard recommends for a future confirmatory family, because it is easy to explain and to verify. It can cover zero for a contrast that Holm rejects at a later step, since Holm's later thresholds are looser than alpha/m |
| Holm-consistent (step-down) | Intervals built by a step-down construction (Strassburger and Bretz 2008, to be verified, section 10): an interval excludes zero exactly when Holm rejects | Exact agreement with the Holm decisions; simultaneous coverage; more complex and one-sided in part (the non-rejected hypotheses get wider, unbounded intervals can occur) | Named option for a reviewed future design only. The construction could not be verified in this session and is not recommended until checked against its source and reviewed |
| Max-t simultaneous | Critical value from the joint distribution of the contrast statistics (here a multivariate t) | Tighter than Bonferroni when contrasts are correlated, as outcomes on the same runs are | Named option for a reviewed future design only. Not recommended here |
| Per-category (the 6F practice) | Report unadjusted intervals, with Holm p | Honest only when labelled; the registered category rules use it | Existing frozen designs. Not for a new design without the label |

Worked comparison on the 6F O3 batch main effect (computed for this page, not a registered output): unadjusted 95
percent, -0.4209 to -0.1456, which is 15.7 to 52.3 percent more interactions; Bonferroni-width over eight (level
0.00625 each side, t = 3.038 on 21 df), -0.4843 to -0.0822, which is 8.6 to 62.3 percent more. The adjusted interval is
wider by 0.063 log units on each side. It still excludes zero (agreeing with Holm p 0.00266) and still does not reach
the 25 percent threshold.

### 5.3 Proposed rule for new designs

1. The design registers which interval carries the **category** (and which carries the "beyond threshold"
   statement). Proposed default: the category interval is the multiplicity-adjusted one for members of the confirmatory
   family, and the unadjusted interval is reported beside it, labelled.
2. The design says in advance that "effect beyond the practical threshold established" needs the adjusted interval.
   This closes the gap between the statement a Holm p supports (non-zero) and the one an unadjusted interval would
   appear to support. Consequence: because a Bonferroni-width interval can cover zero for a contrast that Holm rejects,
   such a contrast is "non-zero effect established" by its Holm p, but its adjusted interval cannot support a
   beyond-threshold claim, and the report shows both rather than hiding the difference.
3. A design that keeps the 6F convention (unadjusted category interval) says so and still uses the labels.
4. This rule is for future designs. It does not reclassify 6F, 6D or earlier results, and it does not revisit any grade.

## 6. Method rules

### 6.1 Testing families

**Confirmatory registered families: Holm stays.** Holm's step-down procedure controls the family-wise error under any
dependence and is uniformly more powerful than Bonferroni (EXP6D_STATS_REVIEW section 5). 6F's family is eight tests:
the batch main effect and the batch-by-schedule interaction on each of O1 to O4. The family is named in the design
and does not change after data. The 6D to 6F practice of treating the interaction as a family member although it has
little power stays as registered; for a new design only the powered tests go in the confirmatory family (6D review,
section 5, noted for experiment 7).

**Large exploratory families: Benjamini-Hochberg (BH), with Benjamini-Yekutieli (BY) under dependence.**

What problem it solves. When a screen runs dozens of tests (for example a sweep of many hyperparameters, or many
behaviour descriptors against one outcome), Holm over all of them can leave little power, and no adjustment lets chance
finds through. BH accepts a stated share of false leads among the leads followed up, in return for finding more real
ones.

What it controls. BH controls the **false discovery rate (FDR)**: the expected proportion of false positives among the
tests it rejects, at level q. It does not control FWER. The expected share of false discoveries is at most q (precisely
q times m0/m, where m0 of the m tests have a true null), and any single discovery may be false. Its guarantee holds for independent tests and for tests with
positive regression dependence (PRDS), which covers many correlated test statistics. BY divides the thresholds by
c(m), the sum of 1/i for i = 1 to m (about 5.2 for m = 100, 3.6 for m = 20), and holds under any dependence; it is
considerably more conservative.

How the procedure runs (BH). Sort the m raw p values from smallest, p(1) to p(m). Find the largest rank k with
p(k) <= (k/m) q. Declare tests 1 to k discoveries. The adjusted "q-value" of each is the smallest q at which it would
be declared.

When it is appropriate. All of the following:

- the family is exploratory or a screen, and the output is a list of leads to confirm, not claims;
- the family has many tests, a size set by the design (an illustrative figure is a few dozen; the design justifies its own);
- a false lead costs a follow-up experiment, not a wrong conclusion in the findings;
- the dependence structure is argued in the design. **BY is the default for two-sided families**; BH is used only when
  the design argues that positive regression dependence (PRDS) holds. In this program, outcomes computed on the same
  training runs are dependent, and two-sided statistics do not clearly satisfy PRDS.

When it is not appropriate. Never for a registered confirmatory family; never for a claim a grade of "supported" or
"confirmed" rests on; never as the only adjustment when a single member of the family will be promoted to a finding
on its own (the selected test then needs a confirmatory run).

How the family is defined in advance. The design lists: every test in the family (or the rule that generates them, with
the count m fixed), the outcome, the contrast, the method that makes each raw p, the level q (set by the design; for example 0.10, shown only as an illustration), the dependence assumption and the procedure that follows from it (BH or BY),
the tie rule, and what is done with the output. It records the sha256 of the analysis script, as 6F does.

How results are labelled. "Exploratory, FDR-adjusted (BH, q = 0.10, family of m)". The adjusted value is a q-value,
never called p or FWER-adjusted. A result is "a discovery at FDR 0.10" and never "significant" or "confirmed". It
carries no category and no verdict; its operational implication is "candidate for a confirmatory experiment". The
interval, when shown, is unadjusted unless the design registers a false-coverage-rate interval (Benjamini and Yekutieli
2005), and the label says which.

**The prospective rule (stated once, applies to every section).** A procedure, a family, a level, a margin, a method for
the interval and a resampling check are chosen in the design and recorded before any result that the choice could affect
is read. A procedure is never picked, swapped or dropped because of what the data show. If the registered one fails
(for example it is not defined for a degenerate contrast) the report states that, gives the registered outcome as
"not estimable", and may add a clearly labelled sensitivity analysis; the sensitivity analysis never replaces it.
Changing a confirmatory procedure after seeing results is escalated to the owner (RESEARCH_CHARTER.md, Autonomy and
escalation).

### 6.2 Seed-blocked designs and resampling

When the same seeds are used across conditions (as in 6D and 6F: every seed trains every cell), the seed is a block, and
analysing without the block ignores the pairing. Ignoring it is not automatically conservative (EXP6F_DESIGN section
5): shared seed variance makes an unblocked error too large, small or negative within-seed covariance can make it too
small.

| Situation | Method | Notes |
| --- | --- | --- |
| Registered primary, factorial with seed block | Blocked two-way ANOVA (pooled residual, df = 21 at 8 seeds and 4 cells) | The registered test. Pooled residual is optimistic when a cell has all runs at the horizon; then read the exact tests first |
| One paired comparison across seeds | Paired t over per-seed differences (df = seeds - 1) | Used for simple effects; does not pool variance across cells, so it is wider and has fewer df (7 at eight seeds) |
| Main effect in a blocked factorial, small-sample check | Exact within-pair permutation: swap the tested label within each seed-and-other-factor pair (2^16 = 65,536 arrangements for 6F) | Beside the registered test, never in place of it. 6F O1 batch main effect: exact p 0.0064 against the registered p 0.0133 |
| Interaction or any contrast of per-seed differences | Exact sign flip of the per-seed contrasts (2^8 = 256 arrangements at eight seeds) | Smallest two-sided p is 2/256 = 0.0078, which is larger than the first Holm step for eight tests (0.05/8 = 0.00625). A sign-flip p can therefore never clear the first Holm step at eight seeds; it is a robustness check, not a family test |
| Interval without distributional assumptions | Seed-cluster bootstrap: resample whole seed blocks with replacement, studentised (6F: B = 5,000, generator seed 20261221) | Whole blocks are resampled, never runs or games. At eight blocks the bootstrap is rough; read it as a check on the shape of the interval, not as a tighter one |
| Many games from one run | Not independent units. Aggregate to the run first, or label the p "game-level" | FINDINGS rule 7 |

Rules:

1. The unit of every resample is the independent run or the seed block, never the game.
2. The resampling number of arrangements is stated, with the smallest attainable p.
3. A resampling check agrees or it does not. If a registered test is significant and the exact check is not (or the
   reverse), the report states both and the classification takes the registered test, with a note on the disagreement
   in the precision field. It does not choose between them after the fact.
4. All checks are named in the design. Checks added after the data are labelled "added after data" and are exploratory.

### 6.3 Censored outcomes

Training stops at the criterion, at the iteration cap, or on the stall rule. A run that stops without the criterion is
right-censored; its time is not missing and not infinite. Rules:

1. **Primary, confirmatory scale: restricted value at a common horizon.** Each run's value is the smaller of its time
   to criterion and tau. The horizon rule is written in the design (6F: tau is the smallest observed stop among censored
   runs), and tau is reported with the share of runs at tau per condition. Because tau is set by data, a sensitivity
   analysis without the run that sets it is required (6F does this: tau_3 changes from 4.752e7 to 4.796e7, and the O3
   batch estimate moves from -0.2832 to -0.2861).
2. **Log-rank test and Kaplan-Meier curves are descriptive** when the censoring is heavy or the hazard is not
   proportional (EXP6_STATS_REVIEW section 3). The log-rank asks "does the event rate differ", the restricted value asks
   "how much of the time budget was used". They are not substitutes. Neither is stratified by the design's blocking
   unless the design registers that.
3. **Heavy censoring.** When most runs of a condition sit at tau, the restricted comparison approaches a comparison of
   the share of runs that reached the criterion. The report states the share. A contrast whose runs are all at tau is
   "not estimable", classified unsupported, never negligible.
4. **Failures are not censoring.** A crashed or stalled run is missing data, handled by the design's missing-data rule,
   with a labelled sensitivity analysis that censors it at its last logged row.
5. **Nothing is extrapolated** beyond a run's observed training. No parametric survival model is fitted to fill in
   censored times unless the design registers it.

### 6.4 The restricted geometric-mean wording rule

For O3 and O4 style outcomes analysed as log restricted values, the quantity estimated is a **ratio of restricted
geometric means**, not a ratio of times to criterion and not a ratio of means. Required wording:

> "ratio of restricted geometric means of `<outcome>`, with each run's value capped at the common horizon tau =
> `<value>`"

Required companions in the same paragraph: the horizon tau and the share of runs at tau per condition; the sign
convention; the back-transformed relative effect with the same label as its interval (section 5); and the sentence "this
is the effect on restricted values, and so it understates the true difference for any condition with many capped runs".
Forbidden wording: "X needed 33 percent more time to reach the criterion" (implies uncensored times), "33 percent more
on average" (implies an arithmetic mean), "the median run" (no median is estimated), and any statement about what would
have happened beyond tau.

Example in the required form (6F O3, 32 runs, 15 at tau_3 = 4.75e7 interactions): "On restricted values, capped at
4.75e7 learner interactions, 128-game runs used 1.33 times the geometric-mean interactions of 64-game runs (unadjusted
95 percent interval 1.16 to 1.52)."

## 7. Secondary and exploratory results

| Class | Definition | Label | What may be said |
| --- | --- | --- | --- |
| Confirmatory | A member of a registered family, fixed in a frozen design before data | "Confirmatory, family of m, <method>" | Evidence classification (section 4), category, verdict, grade |
| Secondary | Registered in the design, outside the family (6F: the schedule main effect, the four simple effects, training games, environment steps, evaluation share, forced promotions) | "Secondary, unadjusted" | Estimate, unadjusted interval, raw p, all labelled. **No verdict, no category, no classification word beyond "non-zero detected, unadjusted"**, and no use in an adoption rule |
| Exploratory | Anything not registered in the design before the data: post hoc contrasts, subgroup looks, added resampling checks, screening of many tests | "Exploratory", plus "FDR-adjusted (BH or BY, q, m)" when section 6.1 applied | Hypothesis-generating. No verdicts. Wording such as "suggests" or "motivates", never "shows" or "confirms" |

Rules:

1. A secondary or exploratory result never changes a registered verdict, a category or an adoption decision.
2. If a secondary result is surprising, the proper step is a registered follow-up. The finding that records it is
   graded "preliminary" at most, and says "exploratory".
3. The count of secondary and exploratory tests actually run is stated, so a reader can judge how many were looked at.
4. Retrospective association is not causal evidence. Runs not assigned by the investigator (old runs read afterwards) can
   show association; a causal statement needs a design that randomised the factor.
5. An unadjusted p below 0.05 in a secondary row is written "unadjusted p 0.03" and never "significant".
6. Inconclusive is distinguished from zero: a secondary interval that covers zero is "not detected, interval L to U",
   never "no effect".

## 8. Proposed changes to permanent documents

These are proposals. The owner decides, and a lead then edits the named files. Nothing below has been applied.

### 8.1 RESEARCH_CHARTER.md, Standards section: add one bullet after the effect-size bullet

> - Confirmatory comparisons are reported by the statistical reporting standard (designs/STATISTICAL_REPORTING_STANDARD.md):
>   every substantive comparison gives the estimate in its own units, a relative effect where meaningful, an interval
>   labelled unadjusted or multiplicity-adjusted (and by which method), the raw and adjusted p, the practical threshold,
>   the number of independent training runs, the experimental unit, the method, the precision limitation, one of five
>   evidence terms (non-zero effect established, effect beyond the practical threshold established, equivalence within
>   margin, inconclusive, unsupported) and the scientific and operational implications. Procedures, families, margins and
>   adjustment methods are fixed in the design before the data are read and are never chosen after seeing results.
>   Secondary and exploratory results are labelled as such and carry no verdicts.

And one sentence added to the Escalation list under "Autonomy and escalation": "a change to the testing family, the
adjustment method or the interval label of a registered confirmatory analysis after results are seen" (this is already
covered by "changes to confirmatory hypotheses or stopping rules after seeing results"; the proposal makes it explicit).

### 8.2 FINDINGS.md, "Evidence-grading rules": add rules 13 to 16 and a second sentence under "unsupported"

Add after rule 12:

> 13. **Five evidence terms.** Each claim states which of five terms its comparison earned: non-zero effect established,
>     effect beyond the practical threshold established, equivalence within margin, inconclusive, unsupported. The terms
>     are defined, with their decision rules and their mapping onto categories 1 to 5, in designs/STATISTICAL_REPORTING_STANDARD.md
>     section 4. A grade of "supported" or "confirmed" for a claim of practical size needs "beyond the practical threshold
>     established" (or "equivalence within margin" for a negligible-effect claim), not "non-zero established" alone.
> 14. **Interval labels.** Every interval in an entry is labelled "unadjusted" or "multiplicity-adjusted, by method". An
>     unadjusted interval beside a Holm p is not a multiplicity-adjusted decision.
> 15. **Multiplicity families.** Registered confirmatory families use Holm and control the family-wise error. Large
>     exploratory families may use Benjamini-Hochberg (Benjamini-Yekutieli under dependence), which controls the false
>     discovery rate and is labelled "FDR-adjusted, exploratory"; it never supports a grade of supported or confirmed. The
>     procedure is registered before data and never chosen after results.
> 16. **Restricted values.** An efficiency claim analysed on log restricted values is worded as a ratio of restricted
>     geometric means at a stated horizon, with the share of runs at the horizon, and never as a ratio of times to
>     criterion.

Add to the "unsupported" grade definition: "It is also the evidence term for a comparison that is not estimable or has no
registered test."

These rules are prospective. They do not re-grade any existing entry. A re-grade of an existing entry that the new
vocabulary would affect (for example one whose "supported" rests on non-zero evidence alone for a practical-size claim)
is a separate audit, listed in Proposed registry changes below.

### 8.3 Results-page template: add a "Statistical summary" block to each confirmatory result

Insert, after the headline numbers and before the interpretation, the 15-row table of section 3.2 for every confirmatory
comparison, and the following sentence stems after the table:

> Established: `<non-zero effect / effect beyond the threshold / equivalence / none>`. Not established: `<what the
> interval leaves open>`. Interval label: `<unadjusted or multiplicity-adjusted by method>`. Secondary and exploratory results
> below carry no verdicts and are labelled unadjusted.

Add a required line to the page header: "Procedure registered in `<design file>`, frozen `<date>`, family of `<m>`, method
`<Holm / BH / BY / none>`."

## 9. Proposed registry changes

None applied here. Proposals for the lead:

1. RESEARCH_DECISIONS.md: an entry recording the owner's decision on this standard (adopt, adopt with changes, decline),
   its start date (new designs only), and the decision on the default for section 5.3 (adjusted category interval for
   future confirmatory families).
2. FINDINGS.md: the grading-rule text of section 8.2, after approval. No finding is re-graded by this change.
3. A follow-up audit task (not scheduled here): list the entries graded "supported" or "confirmed" whose evidence is
   "non-zero effect established" but whose claim is of practical size, so the owner can see which ones need an interval
   or a threshold statement. This would be a read of the registry, not a rerun.
4. A script check (frozen scripts are untouched): future analysis scripts for new designs should print the labelled
   interval, the adjusted interval of section 5 and the five-term classification, so the table of section 3.2 is built
   from the output and not typed by hand.

## 10. What this page did not do

- The Holm-consistent simultaneous interval construction (Strassburger and Bretz 2008) could not be verified here; it is
  named from memory and is not recommended until checked against the source and reviewed.
- It did not recompute any frozen analysis. The only new numbers are the back-transformations and the Bonferroni-width
  interval of section 3.4, computed from the `contrasts.csv` row with the t distribution on 21 df; they are labelled
  "for this page" and are not registered outputs.
- The values of q and the family-size threshold in section 6.1 are illustrative only; each design sets and justifies its own.
- It did not audit existing findings against the new vocabulary (section 9, item 3).
