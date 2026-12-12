# Experiment 6C operations log

Evidence grade: operations record. Manifest `experiments/manifests/exp6c_lesson_reset.yaml` (frozen by hash) on main at
e438e06 (0.12.1 code, identical to 02d787b under hunger_games/ and experiments/); launched 2026-12-11 23:24 after 6B's
write-up and review; orchestrator pid 78351, caffeinate bound (the lid must stay open: clamshell sleep is not
prevented); log `results/exp6c_orchestrator.log`, ledger `results/exp6c_lesson_reset.ledger.json`. Arms: `decay_fast`
(lr_schedule lesson, lr_lesson_decay 0.005) and `decay_slow` (0.001) at seeds 16, 19, 20, 21, 22; control arm: the
archived batch64 cells plus 6A's `control_s22` (shared with 6A and 6B). Estimated total printed at launch 45.0 h for
ten cells; the 6A and 6B pace suggests 12 to 20 h. Wall clock is reported against `control_s22` only. The manifest's
`after_manifest` hook runs `check_runs.py` without `--legacy` (TD-069, cosmetic) and names RQ-048 and RQ-032 (TD-074).

| Cell | Started | Finished | Hours | Iterations | Final lesson | Forced lessons | Criterion | Solo of 75 | Population | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| decay_fast_s16 | 12-11 23:24 | 12-12 00:22 | 0.97 | 1,904 | generalise | hunt 1 passive | yes at 1904 | 8 | 0.173 | learning rate 0.001 to 0.00084 |
| decay_fast_s19 | 12-12 00:22 | 12-12 01:10 | 0.80 | 1,555 | generalise | hunt 1 passive | yes at 1555 | 7 | 0.200 | learning rate 0.001 to 0.00084 |
| decay_fast_s20 | 12-12 01:10 | 12-12 02:12 | 1.03 | 1,806 | generalise | none | yes at 1806 | 13 | 0.320 | learning rate 0.001 to 0.00087 |
| decay_fast_s21 | 12-12 02:12 | 12-12 03:13 | 1.02 | 1,826 | generalise | hunt 1 passive | yes at 1826 | 16 | 0.280 | learning rate 0.001 to 0.00097 |
| decay_fast_s22 | 12-12 03:13 | 12-12 04:34 | 1.35 | 1,636 | generalise | none | yes at 1636 | 13 | 0.227 | learning rate 0.001 to 0.00025 |
| decay_slow_s16 | 12-12 04:34 | | | | | | | | | |
