# Experiment 6A stage analysis script

`stage_analysis.py` computes the stage analysis of experiment 6A (target-KL early stopping) from the run folders.
It was written on 2026-12-08 before the treatment outcomes were seen: at that time `control_s22` and `k_strong_s16`
were finished and `k_strong_s19` was running, and no treatment number was interpreted. The pre-registered plan it
follows is [../../../designs/EXP6_DESIGN.md](../../../designs/EXP6_DESIGN.md) section 1.7 (including the verdict
rule); the exact test and correction per outcome, and the lesson-based rule for the confirmation batch's share, come
from [../../../designs/EXP6_STATS_REVIEW.md](../../../designs/EXP6_STATS_REVIEW.md) section 5 (row 12 for the
share); conditions 1 and 5 of [../../../designs/EXP6_CONTROL_REUSE.md](../../../designs/EXP6_CONTROL_REUSE.md)
keep every hours-based figure away from the four archived controls and every KL figure treatment-only.

Usage, from the repository root (read-only over `results/`):

```
MPLBACKEND=Agg python3 docs/research/program/analyses/scripts/exp6a/stage_analysis.py \
    --results results --control control --arms k_strong,k_mild --legacy-control batch64 --out <folder> [--self-check]
```

Outputs under `--out`: `cells.csv` (one row per run), `by_lesson.csv` (one row per run and lesson), `contrasts.csv`
(one row per arm against the control, with the verdict), `summary.md` (the tables and the verdict rule applied) and
`wins_by_seed.png`. A folder without a `results.csv` is a running cell and is skipped; the pilot's 300-iteration
`control_s16` is not allowed to shadow the archived `batch64_s16`. While cells are missing the script prints
`preliminary: N of 11 cells`. Two readings fixed at the 2026-12-08 review: Holm is applied to the Welch p of
the solo wins and of the ladder climb only (STATS_REVIEW rows 1 and 8; the paired display is not a test, row 3),
and the fail rule's "interval excludes +5" is read as the interval's upper bound below +5 (design 1.7 item 5,
"evidence of a negligible effect"), so an arm whose interval lies wholly above +5 but misses "beats" is
inconclusive. Libraries: pandas, numpy, scipy, matplotlib; statsmodels for the log-rank p only
(NaN if absent).

Honesty note (2026-12-08 05:30): the script was written and reviewed while 6A was running; at that time the control
arm's five outcomes and ONE treatment cell's raw outcome (`k_strong_s16`, 8 of 75, logged in
[../../EXP6A_LOG.md](../../EXP6A_LOG.md)) were visible to the lead. No rule in the script was chosen after looking
at that cell; the one reading of the design's fail rule (an arm fails when its interval lies entirely below +5 wins,
not when the interval merely excludes +5 from above) is recorded in RESEARCH_DECISIONS.md and is the owner's to
confirm. The archived controls' hours are blanked (condition 1 of the control-reuse validation).
