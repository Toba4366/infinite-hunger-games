# Experiment 6B operations log

Evidence grade: operations record. Manifest `experiments/manifests/exp6b_lr_schedule.yaml` on main at 563928f
(0.12.1 code, identical to 02d787b under hunger_games/ and experiments/); launched 2026-12-08 22:28 after 6A's
write-up; orchestrator pid 12075, caffeinate bound; log `results/exp6b_orchestrator.log`, ledger
`results/exp6b_lr_schedule.ledger.json`. Control arm: the archived batch64 cells at seeds 16, 19, 20, 21 and 6A's
`control_s22` (shared with 6A and 6C; the stages' contrasts are correlated, EXP6_STATS_REVIEW.md). Wall clock is
reported against `control_s22` only.

Launch incident: the orchestrator skipped `cosine_s16` as complete because the pilot's 300-iteration
`cosine_s16_20261207_212528` matched the cell's folder pattern (TD-075). The four pilot folders were moved unchanged
to `results/exp6_pilot/` at 22:40; the frozen manifest is rerun after the queue finishes so the cell runs. Estimated
total printed at launch: 40.5 h for nine cells at 4.5 h each; the measured 6A pace suggests about 18 to 22 h for all
ten.

| Cell | Started | Finished | Hours | Iterations | Final lesson | Forced lessons | Criterion | Solo of 75 | Population | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linear_s16 | 12-08 22:28 | | | | | | | | | |
