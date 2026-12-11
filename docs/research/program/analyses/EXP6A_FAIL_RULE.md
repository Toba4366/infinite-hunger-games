# The 6A fail rule: wording, ambiguity, reading, timing and sensitivity

Evidence grade: methods record, written 2026-12-11 at the owner's request (RESEARCH_DECISIONS.md 2026-12-11, item 10).

## The registered wording

[../designs/EXP6_DESIGN.md](../designs/EXP6_DESIGN.md) section 1.7, item 5, pre-registered 2026-12-07 before any
6A data, defines the verdicts on an arm's run-level solo-win difference against the control (five paired seeds):
success is a Holm-adjusted Welch p below 0.05, a difference of at least 5 wins of 75, and a restricted mean
criterion time not worse than the control's; and an arm "fails" when its 95 percent interval for the difference
"excludes +5", which the design glosses as "evidence of a negligible effect". The text is preserved unchanged.

## The ambiguity

"Excludes +5" is satisfied by an interval that lies entirely below +5 (the arm cannot have the practically
meaningful improvement) and also by an interval that lies entirely above +5 (the arm is clearly better than the
threshold). The second case would label a large improvement as a failure, which no reading of the gloss intends.

## The reading adopted

An arm fails when its whole interval lies below +5 wins (`win_ci_hi < 5` in the frozen analysis script,
[scripts/exp6a/stage_analysis.py](scripts/exp6a/stage_analysis.py)). An interval entirely above +5 that misses the
success rule for another reason (a slower ladder, or Holm p at or above 0.05) is "inconclusive", not "fails".

## When, and what had been seen

The reading was proposed by the independent reviewer of the analysis script and adopted by the lead on 2026-12-08
at about 05:30, recorded the same morning in RESEARCH_DECISIONS.md (2026-12-08) and in the script's README. At that
time the five control outcomes (11, 9, 5, 12, 4 of 75) and one treatment cell's raw outcome (`k_strong_s16`, 8 of
75, logged at 04:03 in [EXP6A_LOG.md](EXP6A_LOG.md)) were visible to the lead; the other nine treatment cells had
not run. The script was frozen by commit a66e7b3 at about 05:45, before any further treatment outcome existed.

## Sensitivity: does the literal reading change anything?

| Arm | Interval for the win difference | Literal "excludes +5" | Adopted "entirely below +5" | Verdict under either |
| --- | --- | --- | --- | --- |
| k_strong 0.011 | -8.5 to +2.9 | excludes (below) | yes | fails |
| k_mild 0.0145 | -2.9 to +6.5 | includes +5 | no | inconclusive |

Neither classification changes under the literal reading, because no 6A interval lies entirely above +5. The two
readings would differ only for an arm whose interval sits wholly above +5 while failing the success rule, which did
not occur. The sensitivity is therefore nil for 6A; it is recorded so the question does not have to be reopened.

## For later designs

The owner asks for prospective, unambiguous categories: evidence of practically meaningful improvement; improvement
smaller than the threshold; harm; inconclusive; equivalence or negligible effect under a stated test. The 6D
statistics review ([../designs/EXP6D_STATS_REVIEW.md](../designs/EXP6D_STATS_REVIEW.md)) proposes them as
interval rules on the run-level difference, to be frozen with 6D's manifest. 6B and 6C keep the 6A reading, stated
on their pages, since their manifests and analysis script are already frozen.
