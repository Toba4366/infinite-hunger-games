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
| linear_s16 | 12-08 22:28 | 12-08 23:25 | 0.94 | 1,880 | generalise | none | yes at 1880 | 10 | 0.267 | learning rate 0.001 to 0.00046 |
| linear_s19 | 12-08 23:25 | 12-09 00:59 | 1.58 | 2,326 | generalise | beat 1 | yes at 2326 | 13 | 0.227 | learning rate 0.001 to 0.00034 |
| linear_s20 | 12-09 00:59 | 12-09 02:44 | 1.75 | 2,405 | generalise | none | yes at 2405 | 11 | 0.160 | learning rate 0.001 to 0.00031 |
| linear_s21 | 12-09 02:44 | 12-09 03:40 | 0.93 | 1,570 | generalise | none | yes at 1570 | 10 | 0.253 | learning rate 0.001 to 0.00055 |
| linear_s22 | 12-09 03:40 | 12-09 04:48 | 1.13 | 1,679 | generalise | none | yes at 1679 | 10 | 0.187 | learning rate 0.001 to 0.00052 |
| cosine_s16 | 12-11 13:09 | 12-11 17:58 | 4.80 (about 1.4 awake) | 2,233 | generalise | none | yes at 2,233 | 13 | 0.187 | the pilot-collision rerun; wall clock includes 3.5 h of sleep |
| cosine_s19 | 12-11 17:58 | 12-11 19:22 | 1.41 | 2,123 | generalise | beat 1 | yes at 2123 | 12 | 0.267 | learning rate 0.001 to 0.00032 |
| cosine_s20 | 12-11 19:22 | 12-11 20:43 | 1.34 | 2,336 | generalise | beat 1 | yes at 2336 | 6 | 0.240 | learning rate 0.001 to 0.00024 |
| cosine_s21 | 12-11 20:43 | 12-11 21:31 | 0.80 | 1,568 | generalise | hunt 1 passive | yes at 1568 | 10 | 0.267 | learning rate 0.001 to 0.00055 |
| cosine_s22 | 12-11 21:31 | 12-11 22:40 | 1.16 | 1,661 | generalise | none | yes at 1661 | 5 | 0.267 | learning rate 0.001 to 0.00051 |

Operational suspension, 2026-12-09 04:48: the runner refused `cosine_s19` with under 5 GB free on the results disk
and the orchestrator halted the queue (six cells done, 6.32 h; four cosine cells pending plus the `cosine_s16`
rerun). The disk went from 14 GB free at 02:44 to 3 GB at 04:50 because macOS staged a system update
(`/System/Volumes/Update`, 12.7 GB) and Chrome's cache holds 6.3 GB, and Docker Desktop is running with a 9.4 GB VM disk (`Docker.raw`, still being written at 06:16 by another project's session), which is the live consumer behind the swings between 3 and 14 GB free; the project's own data did not grow (results/
8.7 GB, the session scratchpad under 0.5 GB, the pip cache purged, 76 MB of scratch CSVs deleted). Neither the
update staging nor the browser cache is the lead's to delete, so the stage waits for the owner to free space (install
the update or clear the cache); it resumes with the same command, `python3 experiments/orchestrate.py
experiments/manifests/exp6b_lr_schedule.yaml`, which treats the refusal as not run. This is an operational event,
not a scientific outcome: no cell was lost, nothing in the design changes.

Resumed 2026-12-11 13:09 after the owner restarted the machine (the macOS update installed; 79 GB free; the browser
cache and Docker untouched). Same command, same frozen manifest (hash unchanged), main at f4d2d63 (docs-only commits
since 02d787b; hunger_games/ and experiments/ identical). The orchestrator skipped the six complete cells and
started `cosine_s16`, then runs cosine_s19 to cosine_s22; about 10 h remain. The restart cleared the harness temp
folder, which held the symlink and the release worktree; both were recreated (the release branch was never at risk).

Sleep incident, 2026-12-11 14:06 to 17:34 (first recorded as a contention incident; corrected the same evening from
`pmset -g log`): the laptop's lid was closed at 14:06, the machine switched to battery and entered clamshell sleep,
which `caffeinate -s -i` cannot prevent, and stayed asleep apart from short maintenance wakes until the lid opened
at 17:34. `cosine_s16` was suspended for about 3.5 h: its wall clock (`train_seconds` 4.8 h) includes the sleep,
its iterations and games are unaffected, and the 6B page reports its wall clock as perturbed. The lead's earlier
reading, that engineering lanes' test runs starved the cell, was wrong: those agents were suspended with the
machine (their API calls failed with network errors on wake). The precaution adopted stays as a rule because it is
cheap, but it is not evidenced by this incident: while a stage runs, agents do not run test files that spawn worker
pools, concurrent test runs or benchmarks; integration gates wait for gaps between stages. Operational lesson for
the owner: a running stage needs the lid open (or clamshell mode with an external display) and power connected.

Stage complete 2026-12-11 22:40: 11 of 11 cells; the ledger's hours_used is 12.43 h for the ten schedule cells
(control_s22's 2.40 h is in 6A's ledger; the ledger sums each cell's recorded training time: cosine_s16's entry is 1.40 h, its training clock across the sleep; the wall clock of the stage was
2026-12-08 22:28 to 2026-12-09 04:48 and 2026-12-11 13:09 to 22:40). Pre-registered result from the frozen script
(run 22:45): linear inconclusive (+2.6 wins, Holm p 0.37), cosine inconclusive (+1.0, Holm p 0.67); every schedule
run met the criterion (10 of 10 against 2 of 5 controls), restricted mean about 840 iterations sooner, log-rank p
0.0197. The results page is [EXP6B_RESULTS.md](EXP6B_RESULTS.md). The orchestrator exited clean; no lock, no
workers left. The gap is used for the 0.13.0 branch's heavy gates before 6C launches.

Dirty-launch note: linear_s20, linear_s21, cosine_s19, cosine_s20 and cosine_s22 were launched while main carried
uncommitted docs-only changes (the runner records `-dirty`); `git diff 02d787b e192be9 -- hunger_games experiments` is
empty, and 6A's replay check already showed such cells run the committed code.
