# Experiment 6D operations log

Evidence grade: operations record. Manifest `experiments/manifests/exp6d_interaction.yaml` (frozen, sha256 f22724c3...)
on main at 44ad934, release 0.12.2; launched 2026-12-12 21:57 after 7D and the numba benchmark; orchestrator pid 49225,
caffeinate bound (lid open required); log `results/exp6d_orchestrator.log`, ledger
`results/exp6d_interaction.ledger.json`; progress watchdog 900 s. Arms d_control, d_kl (target_kl 0.0145), d_sched
(lesson decay 0.005), d_both, at seeds 23 to 30, 32 cells with a fresh control. Wall clock is 0.12.2's and is not
compared with 0.12.1 stages except as labelled estimates. No analysis before the last cell.

| Cell | Started | Finished | Hours | Iterations | Final lesson | Forced lessons | Criterion | Solo of 75 | Population | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| d_control_s23 | 12-12 21:57 | 12-13 00:16 | 2.32 | 3,150 | generalise | beat 23 | no | 9 | 0.253 | learning rate 0.001 to 0.001 |
| d_control_s24 | 12-13 00:16 | 12-13 01:43 | 1.46 | 3,150 | beat 23 | beat 1, beat 7 | no | 12 | 0.267 | learning rate 0.001 to 0.001 |
| d_control_s25 | 12-13 01:43 | 12-13 03:19 | 1.59 | 3,150 | beat 23 | beat 1, beat 3 | no | 10 | 0.187 | learning rate 0.001 to 0.001 |
| d_control_s26 | 12-13 03:19 | 12-13 04:17 | 0.97 | 1,743 | generalise | none | yes at 1743 | 6 | 0.200 | learning rate 0.001 to 0.001 |
| d_control_s27 | 12-13 04:17 | 12-13 05:36 | 1.32 | 3,113 | generalise | beat 1, beat 3 | yes at 3113 | 6 | 0.227 | learning rate 0.001 to 0.001 |
| d_control_s28 | 12-13 05:36 | 12-13 07:53 | 2.28 | 3,150 | generalise | beat 23 | no | 5 | 0.307 | learning rate 0.001 to 0.001 |
| d_control_s29 | 12-13 07:53 | 12-13 10:01 | 2.13 | 3,150 | generalise | none | no | 6 | 0.387 | learning rate 0.001 to 0.001 |
| d_control_s30 | 12-13 10:01 | 12-13 11:31 | 1.50 | 3,150 | beat 23 | hunt 1 passive, beat 1 | no | 15 | 0.253 | learning rate 0.001 to 0.001 |
| d_kl_s23 | 12-13 11:31 | 12-13 13:51 | 2.33 | 3,150 | generalise | none | no | 9 | 0.253 | learning rate 0.001 to 0.001 |
| d_kl_s24 | 12-13 13:51 | 12-13 15:07 | 1.27 | 3,150 | beat 3 | hunt 1 passive, beat 1 | no | 9 | 0.133 | learning rate 0.001 to 0.001 |
| d_kl_s25 | 12-13 15:07 | 12-13 16:34 | 1.44 | 3,150 | beat 1 | survive the rules, hunt 1 passive | no | 1 | 0.147 | learning rate 0.001 to 0.001 |
| d_kl_s26 | 12-13 16:34 | 12-13 17:51 | 1.28 | 3,150 | beat 1 | hunt 1 passive | no | 0 | 0.107 | learning rate 0.001 to 0.001 |
| d_kl_s27 | 12-13 17:52 | 12-13 20:05 | 2.23 | 3,150 | generalise | beat 1 | no | 4 | 0.187 | learning rate 0.001 to 0.001 |
| d_kl_s28 | 12-13 20:05 | 12-13 21:32 | 1.44 | 3,150 | beat 3 | hunt 1 passive, beat 1 | no | 7 | 0.160 | learning rate 0.001 to 0.001 |
| d_kl_s29 | 12-13 21:32 | 12-13 23:05 | 1.56 | 3,150 | beat 7 | beat 1, beat 3 | no | 7 | 0.160 | learning rate 0.001 to 0.001 |
| d_kl_s30 | 12-13 23:05 | 12-14 00:21 | 1.25 | 2,593 | generalise | hunt 1 passive, beat 1 | yes at 2593 | 9 | 0.187 | learning rate 0.001 to 0.001 |
| d_sched_s23 | 12-14 00:21 | 12-14 01:12 | 0.85 | 1,294 | generalise | none | yes at 1294 | 15 | 0.360 | learning rate 0.001 to 0.0009 |
| d_sched_s24 | 12-14 01:12 | 12-14 02:26 | 1.22 | 1,768 | generalise | none | yes at 1768 | 13 | 0.320 | learning rate 0.001 to 3.2e-05 |
| d_sched_s25 | 12-14 02:26 | 12-14 03:29 | 1.05 | 1,828 | generalise | none | yes at 1828 | 13 | 0.213 | learning rate 0.001 to 0.00028 |
| d_sched_s26 | 12-14 03:29 | 12-14 04:12 | 0.72 | 1,380 | generalise | none | yes at 1380 | 11 | 0.240 | learning rate 0.001 to 0.00094 |
| d_sched_s27 | 12-14 04:12 | 12-14 05:02 | 0.82 | 1,283 | generalise | none | yes at 1283 | 9 | 0.147 | learning rate 0.001 to 0.00017 |
| d_sched_s28 | 12-14 05:02 | 12-14 05:29 | 0.46 | 858 | generalise | none | yes at 858 | 8 | 0.293 | learning rate 0.001 to 0.00052 |
| d_sched_s29 | 12-14 05:30 | 12-14 06:05 | 0.59 | 1,304 | generalise | hunt 1 passive | yes at 1304 | 10 | 0.280 | learning rate 0.001 to 0.00098 |
| d_sched_s30 | 12-14 06:05 | 12-14 07:05 | 1.00 | 1,529 | generalise | none | yes at 1529 | 17 | 0.293 | learning rate 0.001 to 0.00095 |
| d_both_s23 | 12-14 07:05 | 12-14 08:22 | 1.28 | 1,875 | generalise | hunt 1 passive | yes at 1875 | 14 | 0.213 | learning rate 0.001 to 0.00032 |
| d_both_s24 | 12-14 08:22 | 12-14 09:39 | 1.29 | 2,414 | generalise | hunt 1 passive, beat 1 | yes at 2414 | 14 | 0.267 | learning rate 0.001 to 0.00098 |
| d_both_s25 | 12-14 09:40 | 12-14 10:38 | 0.97 | 1,527 | generalise | none | yes at 1527 | 10 | 0.187 | learning rate 0.001 to 0.00033 |
| d_both_s26 | 12-14 10:38 | 12-14 11:24 | 0.77 | 1,192 | generalise | none | yes at 1192 | 7 | 0.240 | learning rate 0.001 to 0.00061 |
| d_both_s27 | 12-14 11:24 | 12-14 12:15 | 0.86 | 1,286 | generalise | none | yes at 1286 | 13 | 0.213 | learning rate 0.001 to 0.00038 |
| d_both_s28 | 12-14 12:16 | 12-14 13:05 | 0.82 | 1,267 | generalise | none | yes at 1267 | 10 | 0.253 | learning rate 0.001 to 0.00066 |
| d_both_s29 | 12-14 13:05 | 12-14 14:20 | 1.26 | 2,396 | generalise | hunt 1 passive, beat 1 | yes at 2396 | 14 | 0.160 | learning rate 0.001 to 0.00093 |
| d_both_s30 | 12-14 14:20 | 12-14 15:29 | 1.14 | 1,911 | generalise | hunt 1 passive | yes at 1911 | 14 | 0.213 | learning rate 0.001 to 0.00095 |
