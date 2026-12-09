# Experiment 6A operations log

Evidence grade: operations record, written as cells finish; no inference is drawn here. The stage analysis follows
the pre-registered plan in [../designs/EXP6_DESIGN.md](../designs/EXP6_DESIGN.md) section 1.7 after the last cell,
with the additions proposed in [../designs/EXP6_STATS_REVIEW.md](../designs/EXP6_STATS_REVIEW.md) recorded in
RESEARCH_DECISIONS.md (2026-12-08). Manifest `experiments/manifests/exp6a_target_kl.yaml` on commit 02d787b
(0.12.1); ledger `results/exp6a_target_kl.ledger.json`. The control arm's seeds 16, 19, 20 and 21 are the archived
0.11.1 `batch64` cells ([../designs/EXP6_CONTROL_REUSE.md](../designs/EXP6_CONTROL_REUSE.md)); wall clock is
reported against `control_s22` only.

| Cell | Started | Finished | Hours | Iterations | Final lesson | Forced lessons | Criterion | Solo of 75 | Population | KL stop share, epochs | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control_s22 | 12-07 23:31 | 12-08 01:55 | 2.40 | 3,150 | beat 23 | beat 7 | no | 4 | 0.213 | no monitor | parallel-track agents shared the CPU until 01:00 |
| k_strong_s16 | 12-08 01:55 | 12-08 04:03 | 2.12 | 3,150 | beat 7 | hunt 1 passive, beat 1, beat 3 | no | 8 | 0.240 | 0.83, 2.5 of 4 | 0.12.2 lane tests shared the CPU 02:10 to 03:40 (niced) |
| k_strong_s19 | 12-08 04:03 | 12-08 05:43 | 1.67 | 3,150 | beat 3 | hunt 1 passive, beat 1 | no | 10 | 0.160 | 0.66, 2.7 of 4 | review agents shared the CPU (light) |
| k_strong_s20 | 12-08 05:43 | 12-08 07:23 | 1.67 | 3,150 | beat 3 | hunt 1 passive, beat 1 | no | 2 | 0.200 | 0.62, 2.9 of 4 | |
| k_strong_s21 | 12-08 07:23 | 12-08 09:00 | 1.62 | 3,150 | beat 3 | hunt 1 passive, beat 1 | no | 0 | 0.120 | 0.65, 2.7 of 4 | |
| k_strong_s22 | 12-08 09:00 | 12-08 10:55 | 1.91 | 2,102 | generalise | beat 23 | yes at 2102 | 7 | 0.227 | 0.86, 2.5 of 4 | |
| k_mild_s16 | 12-08 10:55 | 12-08 13:34 | 2.65 | 3,150 | generalise | beat 3 | no | 5 | 0.173 | 0.43, 3.4 of 4 | |
| k_mild_s19 | 12-08 13:34 | 12-08 15:22 | 1.79 | 2,691 | generalise | none | yes at 2691 | 12 | 0.307 | 0.43, 3.2 of 4 | |
| k_mild_s20 | 12-08 15:22 | 12-08 17:41 | 2.33 | 3,150 | beat 23 | hunt 1 passive, beat 1 | no | 11 | 0.213 | 0.51, 3.1 of 4 | |
| k_mild_s21 | 12-08 17:41 | 12-08 20:14 | 2.55 | 3,150 | generalise | none | no | 11 | 0.200 | 0.39, 3.5 of 4 | |
| k_mild_s22 | 12-08 20:15 | 12-08 21:51 | 1.61 | 3,150 | beat 3 | hunt 1 passive | no | 11 | 0.160 | 0.58, 2.8 of 4 | |

Perturbations: the machine also ran the session's review agents throughout; their CPU use is light and not
logged. `check_runs.py` in the manifest's `after_manifest` hook will list the four archived controls as incomplete
(TD-069); that report is cosmetic.

Stage complete 2026-12-08 21:51: 11 of 11 cells, 22.33 h against the manifest's 49.5 h estimate; no failure, stall
or retry; the orchestrator exited clean and `results/.workers` is empty. Condition 2 of the control-reuse
validation was discharged at 22:05: the four archived controls' tournaments, replayed through the 0.12.1 path on
scratch copies, reproduce the archived solo and population rates and the criterion columns exactly (scratchpad
`exp6a/replay/replay_comparison.csv`, four of four match). The frozen analysis script (commit a66e7b3) ran on the
complete stage at 22:00; the results page is [EXP6A_RESULTS.md](EXP6A_RESULTS.md).

Dirty-launch check (2026-12-08 23:05): `k_strong_s19` and `k_strong_s21` were launched while the main tree carried
uncommitted docs-only changes (the runner recorded `-dirty`). The first 300 iterations of `k_strong_s19` were
replayed from the clean tree at da17470 with the cell's own flags (extension and tournament shortened, which the
pilot showed does not touch the learning rows): 300 rows, 25 keys, zero mismatches, NaN-aware
(scratchpad `repro_dirty/`). The code the dirty cells ran is therefore the committed 0.12.1 code.
