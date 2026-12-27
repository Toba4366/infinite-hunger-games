# Design template

Copy this file to `designs/<EXPERIMENT>_DESIGN.md` and fill every field. A field that does not apply is written "not
applicable" with the reason. Added 2026-12-25 (RESEARCH_DECISIONS.md 2026-12-25, item 5); applies to designs registered
from that date. Standard: [STATISTICAL_REPORTING_STANDARD.md](STATISTICAL_REPORTING_STANDARD.md).

1. **Question.** <one sentence>. Type: <exploratory / pilot / confirmatory / replication / sensitivity>.
2. **Hypotheses.** H0 and H1 for each confirmatory hypothesis, with the direction. Number of confirmatory hypotheses: <m>.
3. **Experimental unit.** <independent training run>; block: <seed>. What is not independent: <copies, games, shared seeds>.
4. **Outcomes.** Primary: <outcome, units, sign convention>. Secondary: <list>. Each labelled confirmatory, secondary or exploratory.
5. **Practical margins.** M per outcome, with units and the reason for the value. Equivalence margin if different.
6. **Families and multiplicity.** Which tests share a family; method (Holm for confirmatory, BH or BY only for exploratory families defined here); interval label to be used (unadjusted or multiplicity-adjusted, by method).
7. **Methods and assumptions.** Model, test, resampling checks; the assumptions of each and how they will be checked; sensitivity analyses planned (labelled as sensitivity).
8. **Power or precision.** Pilot variability used, the effect size the design can resolve (half-width against M), computed before the data.
9. **Censoring.** Cap or horizon, how censored runs enter each outcome (restricted values, log-rank), what happens if every run is censored.
10. **Decision rules.** For each comparison, the rule for each of the five readings (non-zero, beyond threshold, equivalence, inconclusive, unsupported) and the registered category.
11. **Scope and limitations.** What the design covers and does not; known confounds.
12. **Freeze and hashes.** Freeze date, git commit, SHA-256 of the design, manifest and analysis script, independent reviewer and date.
13. **Budget.** Runs, machine-hours (elapsed and active), expected and ceiling; escalation point.
