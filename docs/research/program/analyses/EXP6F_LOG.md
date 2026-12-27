# Experiment 6F stage 1: run log

The operational record of stage 1, kept while it runs. The frozen design is
`designs/EXP6F_DESIGN.md`; nothing here changes it. Deviations are recorded as
they are found and left for the analysis and the owner to rule on.

## 2026-12-21

- 13:53:39. Launched from the freeze commit a06797a with a clean tree:
  `python3 experiments/orchestrate.py experiments/manifests/exp6f_stage1.yaml`,
  32 cells, estimate 91.20 h against the 95 h cap. First cell f_s64_s45.
- 15:02. Deviation 1, system sleep during f_s64_s45. The macOS power log shows
  15 sleep entries between launch and the wake at 15:13:02 (14 "Maintenance
  Sleep", one "Dark Wake Thermal Emergency" at 14:39:35 for 199 s; their
  recorded durations sum to 2,264 s), the longest of the first 14 being 489 s
  from 14:53:53 to 15:02:02 (the 15th, 615 s, is the longest overall), while
  on AC power. At 15:02 only the first 14 had been seen; the
  15th began at 15:02:47. The run log shows the matching stall: iteration 939 took 491.2 s
  against about 3.8 s for its neighbours. A suspended process resumes exactly
  where it stopped, so the training trajectory, the criterion iteration and the
  tournament are unaffected; the run's wall-clock time (outcome O4) is
  inflated by the time asleep. Response: `caffeinate -i -s -w <orchestrator
  pid>`, holding the system-sleep assertions for the life of the orchestrator
  (confirmed in `pmset -g assertions`). Correction made on 2026-12-22: the
  process start time (`ps -o lstart`) is 15:13:22, not 15:05 as first written;
  the machine was asleep again from 15:02:47 to 15:13:02, and that sleep is one
  of the 15 already counted. No experiment file
  was edited and the cell was not stopped. The power-log extract is kept
  beside the results. How O4 treats this run (as recorded, adjusted by the
  logged sleep intervals, or a timing-only rerun after the stage) is put to
  the owner; the analysis will report it either way.
- 15:42:12. f_s64_s45 completed: criterion met at iteration 1,316, solo
  tournament win rate 0.200. Two clocks disagree because of deviation 1. The
  runner's `train_seconds` is 6,469.7 s (1.80 h), taken from `time.time()`,
  which counts the time asleep; the orchestrator reports 1.19 h, taken from
  `time.monotonic()`, which on macOS does not advance during sleep. The gap,
  about 0.6 h, agrees with the 2,264 s of logged sleep. So a sleep-excluded
  figure for this run already exists in the ledger. The two clocks do not
  necessarily time the same span of work, so the exact comparison is left
  for the analysis.
  No sleep entries in the power log since the wake at 15:13:02.
  15:42:18 f_c64_s45 started.
- 17:26:20. f_c64_s45 completed, censored at 3,150 iterations without the
  criterion, solo tournament win rate 0.107. With no sleep during this run the
  two clocks agree: `train_seconds` 6,193.8 s (1.72 h), orchestrator 1.73 h.
  This supports reading the 0.6 h gap in f_s64_s45 as the time asleep.
  17:26:25 f_c128_s45 started.
- 19:28:29. f_c128_s45 completed: criterion met at iteration 2,261, solo
  tournament win rate 0.133, `train_seconds` 7,278.6 s (2.02 h), orchestrator
  2.03 h. 19:28:34 f_s128_s45 started, the last cell of block 1 (seed 45).
- 20:55:12. f_s128_s45 completed: criterion met at iteration 1,167, solo
  tournament win rate 0.227, `train_seconds` 5,153.7 s (1.43 h), orchestrator
  1.44 h. Block 1 (seed 45) complete: 7.02 h elapsed over its four cells (7.03 h
  from first start to last end, counting the gaps between cells), 6.40 h of
  active compute by the orchestrator's clock. 20:55:18 f_s64_s43 started, block 2 (seed 43).
- 21:53:44. f_s64_s43 completed: criterion met at iteration 1,341, solo
  tournament win rate 0.147, `train_seconds` 3,461.7 s (0.96 h), orchestrator
  0.97 h. 21:53:50 f_c128_s43 started.

## 2026-12-22

- 00:21:23. f_c128_s43 completed: criterion met at iteration 1,555, solo
  tournament win rate 0.200, `train_seconds` 8,808.0 s (2.45 h), orchestrator
  2.46 h. 00:21:29 f_c64_s43 started.
- 02:11:27. f_c64_s43 completed, censored at 3,150 iterations without the
  criterion, solo tournament win rate 0.093, `train_seconds` 6,550.2 s
  (1.82 h), orchestrator 1.83 h. 02:11:33 f_s128_s43 started, the last cell of
  block 2 (seed 43).
- 2026-12-22. The owner's ruling on deviation 1 (RESEARCH_DECISIONS.md,
  2026-12-22): O4 uses sleep-adjusted training time, with the recorded time
  kept as a sensitivity analysis. Verification for f_s64_s45:
  - Training window, defined here once: the span the runner's
    `train_seconds` times, that is, from the first iteration to the criterion
    less the first-budget save. `train_seconds` runs from the first iteration (13:53:40)
    to the criterion (15:41:44), less the save of the first-budget folder
    between iterations 149 (13:58:22) and 150 (13:58:38), which the runner
    restarts its clock around: 6,484 s of span less about 15 s, against the
    recorded 6,469.7 s.
  - Every one of the 15 sleeps, 13:58:37 to 15:13:02, lies inside that window.
    The first, logged 13:58:37 for 13 s, shows up inside iteration 151, which
    took 13.4 s against 0.6 s for iterations 149 and 150, so it fell after the
    save, not during it. The last wake is 28 minutes before the criterion.
    None falls in setup, the save, or the final tournament.
  - Reconciliation. The cell's wall span is 6,513 s and its monotonic span
    4,282.5 s, so it was suspended 2,230.5 s. The power log's sleep durations
    sum to 2,264 s, 33.5 s more, about 2.2 s per sleep: the run log shows the
    process finishing an iteration 1 to 2 s after each "Entering Sleep" line,
    so the log's entry stamp precedes the actual suspension. Because no sleep
    falls outside the training window, the monotonic figure is the suspended
    time within it.
  - Corrected O4: 6,469.7 - 2,230.5 = 4,239.2 s (1.178 h); with the power-log
    sum instead, 4,205.7 s (1.168 h). The two differ by 0.008 on the log
    scale, against the practical margin log 1.25 = 0.223. Recorded: 6,469.7 s
    (1.797 h).
  - Every other completed cell: suspended within about 1.3 s either way
    (-0.4 to 1.3 s), the rounding of the ledger's whole-second stamps; no
    correction.
  The rule is applied by `analyses/scripts/exp6f/sleep_adjust.py`, which
  reads the ledger and run summaries and writes a table; it changes no run
  folder and no frozen file. The power-log check is done by hand for each
  flagged cell; the script only flags them. After the owner's second ruling
  the correction touches O4 alone: `analyses/scripts/exp6f/analysis_o4_sleep.py`
  wraps the frozen `read_run` and replaces only the O4 field of verified
  cells, so O1 to O3, the per-step time rates (which for f_s64_s45 still
  include the sleep) and the curves stay as the frozen script computes them.
  Tested on f_s64_s45's real run folder: against the frozen row only O4
  differs (1.7971 h to 1.1776 h), and a request to correct an unflagged cell
  is refused.
- Deviation 1, potential performance confound: thermal emergency. One of the
  15 sleeps (14:39:35, 199 s) was entered for "Dark Wake Thermal Emergency",
  and the power log has five "Ignored DarkWake thermal emergency signal"
  entries from 14:44:55 to 14:53:44. Heat can lower clock speed, which would
  slow the cell beyond the time asleep and would not be removed by the sleep
  correction. Check on the 23-opponent lesson, which covers its "beat 23"
  and "generalise" phases (iterations 792 to 1,315), counting iterations under
  30 s as not interrupted by sleep: median 6.0 s before 14:39:35 (78 of 79
  iterations), 3.7 s in the thermal window 14:39:35 to 15:13:02 (71 of 77)
  and 3.6 s after the wake (367 of 368). The window is not slower than the
  period after the wake, and faster than the period before it, so no extra
  slowdown is detectable at that resolution. Caveat: some iterations under
  30 s may still contain a short sleep, and the phases differ in work per
  iteration. `pmset -g
  therm` reports no thermal or performance warning level recorded. The lid
  state was not recorded. The power log also shows an earlier thermal
  emergency sleep at 12:56:51 (848 s), before launch and near the end of the
  calibration rerun; its bearing on the calibration timing is not assessed
  here. The confound is reported with the O4 results.

- Note for readers of runs.csv: `cumsec_over_result_seconds` is a frozen
  diagnostic computed from the trainer's cumulative clock over the recorded
  hours. Both include the sleep for f_s64_s45, and the wrapper leaves the
  diagnostic as the frozen script computes it, so for that run it sits beside
  a corrected O4 of 1.1776 h while being a ratio against 1.797 h. That is by
  design, not an inconsistency.
- 03:47:51. f_s128_s43 completed: criterion met at iteration 1,101, solo
  tournament win rate 0.133, `train_seconds` 5,733.8 s (1.59 h), orchestrator
  1.60 h. Block 2 (seed 43) is complete: 6.87 h active, 6.87 h elapsed.
  03:47:56 f_s64_s44 started, block 3 (seed 44).
- Block 2 sleep check. The power log shows no sleep entry since the wake at
  15:13:02 on 2026-12-21. Its one wake line in block 2, at 02:03:30
  ("DarkWake to FullWake ... due to UserActivity"), is user input (a keypress or similar) turning the
  display on while the system was already awake, not a return from sleep. The
  ledger agrees: wall span less monotonic seconds is 1.0, 1.2, -0.4 and 0.2 s
  for the four block 2 cells, all inside the 2 s rounding band, so there is no
  sub-threshold sleep (2 to 60 s) to record. `sleep_adjust.py`, rerun over the
  eight completed cells, flags only f_s64_s45.
- 04:53:23. f_s64_s44 completed: criterion met at iteration 1,406, solo
  tournament win rate 0.093, `train_seconds` 3,884.7 s (1.08 h), orchestrator
  1.09 h; wall span less monotonic seconds 0.2 s, no sleep. 04:53:29
  f_c128_s44 started.
- 10:56:14. f_c128_s44 completed, censored at 3,060 iterations: it stopped
  after two patience windows on the final lesson without the criterion. Solo
  tournament win rate 0.160, `train_seconds` 21,718.2 s (6.03 h), orchestrator
  6.05 h; wall span less monotonic seconds 1.2 s, no sleep. The length is the
  run's course, not a slowdown: 2,000 of its iterations were on the
  23-opponent lesson (median 6.9 s each, against 6.7 and 6.8 s for f_c128_s45
  and f_c128_s43, which spent 26 and 22 iterations there). Within the 12 h
  per-cell limit. 10:56:19 f_s128_s44 started.
- 13:28:53. f_s128_s44 completed: criterion met at iteration 2,372, solo
  tournament win rate 0.107, `train_seconds` 9,109.0 s (2.53 h), orchestrator
  2.54 h; wall span less monotonic seconds 0.5 s, no sleep. 13:29:00
  f_c64_s44 started, the last cell of block 3 (seed 44).
- 15:32:27. f_c64_s44 completed: criterion met at iteration 3,123, the first
  C64 run of the stage to meet it; solo tournament win rate 0.120,
  `train_seconds` 7,358.6 s (2.04 h), orchestrator 2.06 h; wall span less
  monotonic seconds 1.0 s, no sleep. Block 3 (seed 44) is complete: 11.74 h
  active, 11.74 h elapsed, the slowest block so far, mostly from f_c128_s44's
  6.05 h. The power log's last sleep entry is 15:02:47 on 2026-12-21, ended by
  the wake at 15:13:02 (the later user-activity wake at 02:03:30 on 2026-12-22
  has no sleep before it), and all four block 3 cells sit inside the 2 s rounding band, so there is no
  sub-threshold sleep to record. 15:32:32 f_s128_s39 started, block 4 (seed 39).
- 17:15:54. f_s128_s39 completed: criterion met at iteration 1,141, solo
  tournament win rate 0.160, `train_seconds` 6,159.0 s (1.71 h), orchestrator
  1.72 h; wall span less monotonic seconds 0.1 s, no sleep. 17:16:00
  f_s64_s39 started.
- 18:01:01. f_s64_s39 completed: criterion met at iteration 1,023, solo
  tournament win rate 0.040, `train_seconds` 2,661.0 s (0.74 h), orchestrator
  0.75 h; wall span less monotonic seconds 0.3 s, no sleep. 18:01:06
  f_c64_s39 started.
- 19:23:12. f_c64_s39 completed: criterion met at iteration 1,971, solo
  tournament win rate 0.053, `train_seconds` 4,879.8 s (1.36 h), orchestrator
  1.37 h; wall span less monotonic seconds 0.2 s, no sleep. 19:23:18
  f_c128_s39 started, the last cell of block 4 (seed 39).

## 2026-12-23

- 00:30:48. f_c128_s39 completed, censored at 2,650 iterations: it stopped
  after two patience windows on the final lesson without the criterion. Solo
  tournament win rate 0.133, `train_seconds` 18,403.6 s (5.11 h), orchestrator
  5.12 h; wall span less monotonic seconds 0.9 s, no sleep. As with
  f_c128_s44, 2,000 of its iterations were on the 23-opponent lesson, at a
  normal median of 7.0 s each. Block 4 (seed 39) is complete: 8.97 h active,
  8.97 h elapsed. The power log's last sleep entry is still 15:02:47 on
  2026-12-21, and all four block 4 cells sit inside the 2 s rounding band, so
  there is no sub-threshold sleep to record. 00:30:53 f_s64_s46 started,
  block 5 (seed 46).
- 01:00:10. f_s64_s46 completed: criterion met at iteration 730, the fewest of
  the stage so far; solo tournament win rate 0.120, `train_seconds` 1,714.4 s
  (0.48 h), orchestrator 0.49 h; wall span less monotonic seconds 0.6 s, no
  sleep. 01:00:15 f_c128_s46 started.
- 06:25:55. f_c128_s46 completed, censored at the 3,150-iteration cap without
  the criterion (no patience stop, unlike f_c128_s44 and f_c128_s39). Solo
  tournament win rate 0.107, `train_seconds` 19,490.9 s (5.41 h), orchestrator
  5.43 h; wall span less monotonic seconds 1.3 s, no sleep. 1,116 of its
  iterations were on the 23-opponent lesson, at a normal median of 6.8 s each.
  06:26:01 f_s128_s46 started.
- 07:28:28. f_s128_s46 completed: criterion met at iteration 830, solo
  tournament win rate 0.160, `train_seconds` 3,706.5 s (1.03 h), orchestrator
  1.04 h; wall span less monotonic seconds 1.2 s, no sleep. 07:28:33
  f_c64_s46 started, the last cell of block 5 (seed 46).
- 09:21:28. f_c64_s46 completed, censored at the 3,150-iteration cap without
  the criterion; solo tournament win rate 0.147, `train_seconds` 6,727.1 s
  (1.87 h), orchestrator 1.88 h; wall span less monotonic seconds 0.3 s, no
  sleep. Block 5 (seed 46) is complete: 8.84 h active, 8.84 h elapsed. The
  power log's last sleep entry is still 15:02:47 on 2026-12-21, and all four
  block 5 cells sit inside the 2 s rounding band, so there is no sub-threshold
  sleep to record. 09:21:34 f_c128_s41 started, block 6 (seed 41).
- 12:54:36. f_c128_s41 completed: criterion met at iteration 2,171, solo
  tournament win rate 0.160, `train_seconds` 12,734.5 s (3.54 h), orchestrator
  3.55 h; wall span less monotonic seconds 0.2 s, no sleep. 12:54:42
  f_s128_s41 started.
- 14:10:09. f_s128_s41 completed: criterion met at iteration 1,033, solo
  tournament win rate 0.160, `train_seconds` 4,484.0 s (1.25 h), orchestrator
  1.26 h; wall span less monotonic seconds 0.4 s, no sleep. 14:10:15
  f_c64_s41 started.
- 16:33:00. f_c64_s41 completed, censored at the 3,150-iteration cap without
  the criterion; solo tournament win rate 0.107, `train_seconds` 8,518.3 s
  (2.37 h), orchestrator 2.38 h; wall span less monotonic seconds -0.3 s, no
  sleep. 16:33:06 f_s64_s41 started, the last cell of block 6 (seed 41).
- 17:15:02. f_s64_s41 completed: criterion met at iteration 1,297, solo
  tournament win rate 0.107, `train_seconds` 2,473.0 s (0.69 h), orchestrator
  0.70 h; wall span less monotonic seconds 0.4 s, no sleep. Block 6 (seed 41)
  is complete: 7.89 h active, 7.89 h elapsed. The power log's last sleep entry
  is still 15:02:47 on 2026-12-21, and all four block 6 cells sit inside the
  2 s rounding band, so there is no sub-threshold sleep to record. 17:15:07
  f_c64_s40 started, block 7 (seed 40).
- 19:07:04. f_c64_s40 completed: criterion met at iteration 2,168, solo
  tournament win rate 0.133, `train_seconds` 6,670.5 s (1.85 h), orchestrator
  1.87 h; wall span less monotonic seconds 0.1 s, no sleep. 19:07:10
  f_s64_s40 started.
- 20:02:55. f_s64_s40 completed: criterion met at iteration 1,510, solo
  tournament win rate 0.080, `train_seconds` 3,300.0 s (0.92 h), orchestrator
  0.93 h; wall span less monotonic seconds 0.6 s, no sleep. 20:03:00
  f_c128_s40 started.
- 22:00:42. f_c128_s40 completed: criterion met at iteration 1,714, solo
  tournament win rate 0.147, `train_seconds` 7,016.3 s (1.95 h), orchestrator
  1.96 h; wall span less monotonic seconds 0.2 s, no sleep. 22:00:48
  f_s128_s40 started, the last cell of block 7 (seed 40).
- 22:35:57. f_s128_s40 completed: criterion met at iteration 646, the fewest
  of the stage so far; solo tournament win rate 0.080, `train_seconds`
  2,069.2 s (0.57 h), orchestrator 0.59 h; wall span less monotonic seconds
  0.3 s, no sleep. Block 7 (seed 40) is complete: 5.34 h active, 5.34 h
  elapsed, the fastest block so far. The power log's last sleep entry is still
  15:02:47 on 2026-12-21, and all four block 7 cells sit inside the 2 s
  rounding band, so there is no sub-threshold sleep to record. 22:36:02
  f_s64_s42 started, block 8 (seed 42), the last block.
- 2026-12-23, during block 8. Independent code review of the two correction
  scripts, before either is run on the full stage. No defect that changes a
  result: the frozen `main()` looks `read_run` up in its module at call time,
  so it calls the wrapper; tau_4 is computed by the frozen `horizons()` from
  the substituted rows; for cells not listed with `--verified` the wrapper
  returns the frozen row untouched; `sec_per_iteration`, `sec_per_env_step`
  and `cumsec_over_result_seconds` keep the recorded time, as noted above.
  Four hardening gaps were fixed:
  - The wrapper now checks that the table's recorded O4 matches the frozen
    row's O4 within 0.5 s, and that the corrected value is finite, positive,
    no larger than the recorded one, and smaller by the suspended time within
    0.2 s. A stale table or a different attempt is refused.
  - Its "fields other than O4 changed" check could never fire (it compared the
    row with a copy taken one line earlier) and was removed; O4 is the only
    field the wrapper assigns.
  - Listed cells are now looked up with the frozen `find_runs()` before the
    analysis writes anything, so a missing cell no longer leaves a
    complete-looking output folder.
  - `sleep_adjust.py` finds each run folder by name under `--results`, as the
    frozen script does, refuses an empty ledger, and its docstring now states
    that for a run that met the criterion the window ends at the criterion
    iteration, so a sleep in the final tournament or the saving afterwards
    fails the manual check.
  Tested on the 28 completed cells: the table's recorded O4 for f_s64_s45
  (6,469.7 s) matches the frozen row (6,469.71 s); NaN, negative and
  inconsistent corrections and an unflagged cell are refused; a listed cell
  with no finished run stops the wrapper with exit code 1 before any output
  folder is created. The full analysis was not run. Hashes (sha256) of the
  versions to be used:
  - `analysis_o4_sleep.py`
    f5c94dafceabe17f481390a3acb7620819a6c1099a82b9e87446a4b5da849b24
  - `sleep_adjust.py`
    96607c58d45db0a423fb42895e7a7e34c100ab7ee073be934d6d065420a95f25
  - `analysis.py`, unchanged since the freeze,
    cb516d2ede2ad75221bec5adb37b5e51d72fcbf1bd64116d6f2517b8891c78d5
- 23:22:42. f_s64_s42 completed: criterion met at iteration 1,416, solo
  tournament win rate 0.120, `train_seconds` 2,757.1 s (0.77 h), orchestrator
  0.78 h; wall span less monotonic seconds 0.6 s, no sleep. 23:22:47
  f_c64_s42 started.
- 01:57:41 (2026-12-24). f_c64_s42 completed: censored at the 3,150-iteration
  cap, solo tournament win rate 0.067, `train_seconds` 9,247.0 s (2.57 h),
  orchestrator 2.58 h; wall span less monotonic seconds 0.6 s, no sleep. The
  longest C64 run so far because 1,713 of its iterations were on the 23-opponent
  lesson; no thermal or performance warning in `pmset -g therm`. 01:57:46
  f_s128_s42 started.
- 03:05:22. f_s128_s42 completed: criterion met at iteration 990, solo
  tournament win rate 0.107, `train_seconds` 4,012.2 s (1.11 h), orchestrator
  1.13 h; wall span less monotonic seconds 0.9 s, no sleep. 03:05:27 f_c128_s42
  started, the last cell of the stage.
- 06:40:41. f_c128_s42 completed: censored at the 3,150-iteration cap (643
  iterations on the 23-opponent lesson, no patience stop), solo tournament win
  rate 0.120, `train_seconds` 12,866.3 s (3.57 h), orchestrator 3.59 h; wall
  span less monotonic seconds 0.6 s, no sleep. The orchestrator reported 32 of
  32 done, 0 failed, and exited; caffeinate exited with it. Block 8 and stage 1
  complete.
- Stage 1 summary of the run (not the analysis): criterion met by S64 8 of 8,
  S128 8 of 8, C128 4 of 8, C64 3 of 8. Totals 64.11 h active, 64.74 h elapsed
  (COMPUTE_BUDGET.md section 6.7). No cell failed, stalled or was rerun. The
  power log's only sleep inside a cell is f_s64_s45's (deviation 1); a 252 s
  idle sleep began at 06:40:58, 17 s after the last cell ended, outside every
  training window.
- Sleep check over all 32 cells (`sleep_adjust.py`, sha256
  96607c58d45db0a423fb42895e7a7e34c100ab7ee073be934d6d065420a95f25): only
  f_s64_s45 flagged (2,230.5 s, deviation 1); no cell in the 2 to 60 s
  sub-threshold band; the largest gap among the other 31 cells is 1.3 s,
  rounding.
- Post-stage analyses, both with `--require-ledger` over 32 of 32 runs, outputs
  kept in the git-ignored `results/exp6f_analysis/`: the frozen `analysis.py`
  unchanged (sha256 cb516d2e...c78d5, the uncorrected sensitivity analysis) and
  `analysis_o4_sleep.py` (primary for O4), which applied one correction,
  f_s64_s45 O4 1.7971 h to 1.1776 h. tau_4 is 1.7205 h in both (the smallest
  censored O4, f_c64_s45), so f_s64_s45 moves from censored to an event at tau_4
  (S64 O4 events 7 to 8 of 8). Only O4 quantities differ between the two
  outputs. Classifications that change: the confirmatory O4 interaction, 4c to
  4a inconclusive; the stage-2 stop-a O4 S128-S64 category, 4c to 3 harm. The
  stage-2 aggregate is the same in both: criteria 1 to 4 met, no stop rule
  firing. The results page interprets these.

## Stage 2

- 2026-12-26, freeze. Plan `designs/EXP6F_STAGE2_FROZEN_PLAN.md` sha256
  f919e432af6c0044527b74eb7391c8c61a1865850977f026ca8890fe9420863c; manifest
  `exp6f_stage2.yaml` sha256 db645275...e668370; analysis script sha256
  a150936f...d4634c; sleep tool sha256 2baeb9d4...fd10. Twelve cells: eight
  g_s128g (128 games, lesson schedule, decay 0.010, seeds 39 to 46) and four
  g_ref128 reference reruns (seeds 39, 44, 40, 42, drawn with
  `numpy.random.default_rng(20261225)`), in the registered order. Ceiling 33
  elapsed machine-hours; the dry run estimates 31.2 h. The worktree had been
  damaged by the macOS temporary-folder cleaner at midnight (tracked files
  under `docs/results/` and the worktree's `.git` link deleted); it was moved
  to the home folder and restored from git before the freeze, and the full
  suite then passed. The pre-commit quality review asked for two refusals in
  the analysis script, which change no result for valid input: a corrections
  table given with no verified cell, and a category label the rules do not
  define, are now errors rather than silent defaults (both tested). Full
  suite after that: 305 passed, 1 skipped; ruff clean.

- 2026-12-26 17:28:41, stage 2 complete: 12 of 12 runs, none failed, stalled
  or retried; 16.95 machine-hours on the ledger (launch 00:30:24, end
  17:28:41, 16.97 h elapsed). Run hours: g_ref128_s42 1.06, g_ref128_s39
  1.58, g_s128g_s43 1.65, g_s128g_s39 1.33, g_ref128_s40 0.61, g_s128g_s44
  1.06, g_s128g_s46 0.81, g_s128g_s40 2.13, g_ref128_s44 2.70, g_s128g_s45
  1.32, g_s128g_s42 1.74, g_s128g_s41 0.96. No g_s128g outcome was read
  before the analysis; the four reference reruns were each compared with
  stage 1 on finishing, as the determinism stop rule requires.
- Sleep check (`sleep_adjust_stage2.py`, output
  `results/exp6f_sleep_stage2.csv`): no stage 2 cell flagged; the largest
  gap is 1.4 s (g_s128g_s45), rounding. The power log has no sleep entry
  between 00:30:24 and 17:28:41.
- Verified list, fixed before the analysis runs: `--verified f_s64_s45`
  (stage 1's only flagged cell, deviation 1). No stage 2 cell needs a
  correction.
