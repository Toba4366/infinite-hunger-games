# Results page template

Copy to `analyses/<EXPERIMENT>_RESULTS.md`. Added 2026-12-25 (RESEARCH_DECISIONS.md 2026-12-25, item 5); applies to
results of designs registered from that date. Standard: [../designs/STATISTICAL_REPORTING_STANDARD.md](../designs/STATISTICAL_REPORTING_STANDARD.md).

Procedure registered in `<design file>`, frozen `<date>`, family of `<m>`, method `<Holm / BH / BY / none>`.

## Headline numbers
<what was measured, sample size, one paragraph>

## Statistical summary (one block per confirmatory comparison)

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
| Evidence classification | <one of the five readings>; registered category <n> |
| Scientific implication | <one or two sentences> |
| Operational implication | <one or two sentences> |
| Status | <confirmatory in family of m / secondary, unadjusted / exploratory> |

Established: `<non-zero effect / effect beyond the threshold / equivalence / none>`. Not established: `<what the
interval leaves open>`. Interval label: `<unadjusted or multiplicity-adjusted by method>`. Secondary and exploratory
results below carry no verdicts and are labelled unadjusted.

## Statistical assumptions
<assumptions of each method and whether they were checked>

## Sensitivity analyses
<second method, censoring or outlier check, alternative horizon; labelled sensitivity, never replacing the registered result>

## Interpretation
<what the result says and does not say; inconclusive is not zero>

## Scope and limitations
<which runs, settings and outcomes the estimate covers; what it does not>

## Secondary and exploratory results
<labelled, unadjusted, no verdicts>
