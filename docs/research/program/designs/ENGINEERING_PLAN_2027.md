# Engineering plan for the next maintenance cycle (the owner's item 15, 2026-12-25)

> **Superseded 2026-12-26.** The instrumentation, the thermal gate and the orthogonal-initialiser fix proposed or discussed here are merged into main (instrumentation d691004, thermal gate 77898c4, orthogonal fix 07ac5d8), and stage 2 has finished. The current plan is designs/ROADMAP_JUNE_2027.md. The body below is unchanged and describes the state of 2026-12-25.


Status: PROPOSAL. Nothing here is approved, and nothing in `hunger_games/` or `experiments/` was changed to write it.
Written while 6F stage 2 is about to run on 0.12.3, so no benchmark, profile or test run was made; every number
below is quoted from a file named beside it, and each estimate of effort or saving is marked as an estimate.

The owner's rules that bound this plan (RESEARCH_DECISIONS.md, 2026-12-25, items 6 and 15): nothing
behaviour-changing in an active confirmatory experiment, no contention while stage 2 runs, instrumentation only after
stage 2 and through the reviewed engineering process, optional diagnostics off by default.

"Behaviour-changing" is used here in one sense: the item could change a training trajectory, a timing outcome
that a registered analysis reads, or the files a registered analysis reads. "Behaviour-neutral" means the golden
baseline (`tests/golden/baseline.json`) and a seeded training run stay bit-identical.

One practical consequence applies to every code item. The 6F ledger records the commit and a `dirty` flag per cell
(`results/exp6f_stage1.ledger.json`, `dirty` false in stage 1), and the stage 1 lessons say the tree stays clean for
the whole stage. So no code item in this plan is merged into the checkout that stage 2 runs from until stage 2 and its
analysis are finished. Work in a separate worktree is fine; merging is not.

## 1. The debt backlog, triaged

Source: `docs/research/program/TECHNICAL_DEBT.yaml` (79 entries, TD-001 to TD-079) and `TECHNICAL_DEBT.md`. I read the
YAML for TD-029, TD-059, TD-070, TD-071, TD-075, TD-077, TD-078 and TD-079 in full and the rest through the
markdown summary; items I did not read in full are triaged from that summary only.

### 1.1 Triage by risk

Three risk axes, as asked: scientific validity (could a published number be wrong), reliability (could a run be lost
or silently damaged) and cost (machine hours or working days wasted). A maintenance release cannot fix most of the
scientific-validity items, because they are about past experiments' claims, not code. They are listed so the owner
sees which are research-lane work and which are code.

| Rank | Items | Axis | Why it ranks here | Kind of work |
| --- | --- | --- | --- | --- |
| 1 | TD-071 (chance line 0.25 by the code, 0.207 on every published page) | scientific | A wrong reference line in many pages and F-062, F-063; the owner's erratum decision is pending. First check whether the code or the pages are right, because 7D claims cite the line | docs and findings; owner decision; no code |
| 2 | TD-077 (wall-clock timers count sleep) | scientific, reliability | It already forced one external correction of the registered outcome O4 in stage 1 (f_s64_s45 carries 2,230.5 s of sleep in its wall timers). Stage 2's O4 has the same exposure | code, behaviour-neutral |
| 3 | New: the watchdog's silence test uses the wall clock (section 4.3) | reliability | A sleep longer than `progress_timeout` (900 s) could be read as a stall and kill a healthy cell | code, orchestrator only |
| 4 | TD-046 (goldens do not cover curriculum promotions, REINFORCE's own update, scenarios, other presets) | scientific, reliability | The instrumentation touches exactly the uncovered code (promotion record, confirmation, retention). Without a curriculum golden, the equivalence proof has a hole | tests only |
| 5 | TD-075 (a folder from another manifest taken as a cell's finished run) | scientific | It silently skipped a cell once (6B). A repeat would put a differently configured run into a stage | code, orchestrator and `complete.json` |
| 6 | TD-078 (gradient norm discarded) | scientific | Blocks RQ-084 to RQ-086; cannot be recovered for finished runs | code, with the instrumentation |
| 7 | TD-059 (no mid-variant checkpoint) | reliability, cost | A killed cell restarts from zero. Stage 1 cells ran up to about 12 h (`max_hours_per_cell` 12 h) | code, high effort; design first |
| 8 | TD-070, TD-025, TD-014, TD-076 | scientific | Real, but they are reanalyses of finished experiments, not maintenance | analysis lanes |
| 9 | TD-063 (the unexplained 0.12.0 stall) | reliability | Not recurred in 27 invocations; detection exists. Standing instruction only | no code |
| 10 | TD-029, TD-028, TD-019, TD-022 (launchers: sleep guard by hand, unconditional DONE line, six divergent sweep scripts) | reliability | Old launchers are not used by the manifest path. Cheapest fix is to mark them archived | docs, small code |
| 11 | TD-079, TD-073, TD-072, TD-074 and the low documentation items | documentation | Misleading label or lint noise; no effect on numbers | docs |

TD-079 note: the fix is a wording rule for new analysis scripts, not an edit to the frozen
`analyses/scripts/exp6f/analysis.py`.

### 1.2 Proposed contents of the next maintenance release

The version number is the owner's call (the instrumentation plan section 7 leaves it open between 0.12.4 and 0.13.0).
Two releases are proposed so that the instrumentation can be reviewed alone.

**Release A: "stage-gate hygiene" (0.12.4).** Orchestrator and test changes only. No trainer file changes.

| Item | Files touched | Tests | Docs pages | Behaviour change |
| --- | --- | --- | --- | --- |
| A1. Watchdog silence on a monotonic clock, or a sleep-aware check (new TD-080) | `experiments/orchestrate.py` | `tests/test_orchestrator.py`: a fake clock that jumps 1,000 s must not kill a cell whose log is live | `docs/experiments/orchestrate.md` | None to training. Changes when the orchestrator kills a cell, so it cannot land during a stage that uses the orchestrator |
| A2. Pre-launch power and sleep check (section 4.2) | `experiments/orchestrate.py`, `hunger_games/research/manifest.py` (a `preflight` budget key), `experiments/manifests/*.yaml` (new manifests only; frozen ones are never edited) | `tests/test_orchestrator.py` with `pmset` output faked | `docs/experiments/orchestrate.md`, `docs/research/manifest.md`, README launch section | None to training. Adds a refusal to start |
| A3. Per-cell sleep gap in the ledger (wall minus monotonic, with a `sleep_suspected` flag) | `experiments/orchestrate.py` | same file | same page | None. Adds ledger fields |
| A4. TD-075: `complete.json` names the manifest and its hash; `find_folder` refuses a mismatch | `experiments/orchestrate.py`, `hunger_games/research/artifacts.py`, `hunger_games/research/manifest.py` | `tests/test_orchestrator.py`, `tests/test_artifacts.py` | the three pages | Changes `complete.json` content. Old folders without the fields must still be accepted with a warning, or 6F's folders would be refused on resume |
| A5. TD-046: a curriculum-attached trainer golden record (promotion, confirmation, retention, patience), then REINFORCE's own update | `tests/golden/baseline.json` (new records only), `experiments/capture_golden.py`, `tests/test_golden.py` | the golden test itself, run on 0.12.3 first | `docs/tests/test_golden.md`, `docs/research/README.md` gap list | None. New records captured on 0.12.3 before any trainer change |
| A6. TD-073 and the E402 markers; TD-079 wording rule; archive notes on the old launchers (TD-019, TD-022, TD-028) | `pyproject.toml` (a `per-file-ignores` entry), `experiments/*.sh` headers | `ruff check` clean | the affected pages | None |

Estimate: A1 to A3 about 1.5 days, A4 about 1 day, A5 about 1.5 days (the capture is a few machine minutes
single-process), A6 about 0.5 day, review and cross-check about 1 day. About 5.5 working days.

**Release B: instrumentation schema 1 (0.12.5 or 0.13.0).** The trainer changes, default `"off"`, sequenced in section 5.
Contents: TD-077 (monotonic columns), TD-078 (gradient norms), the tier 1 fields of the instrumentation plan, the
schema key. About 4 working days plus about 1 machine hour (the instrumentation plan section 6).

**Deferred, with reasons.** TD-059 (mid-variant checkpointing): high effort, and RNG and optimiser-state restoration must
be exact or it becomes behaviour-changing; propose a one-day design note first and decide with the 33 h ceiling
experience in hand. TD-063: standing instruction. TD-071 and TD-070: owner decision and analysis lane. The numba
backend: section 2.

### 1.3 What can happen while stage 2 runs

Documentation edits made outside the stage 2 checkout, design notes, and reading. No test run, no benchmark, no
analysis script beyond a niced read. The golden capture in A5 and every overhead measurement wait.

## 2. The numba perception kernel, re-evaluated against the real workload

Source: `designs/NUMBA_FEASIBILITY.md` (2026-12-12). The prototype is exact on the machine it was tested on (Apple
arm64, numba 0.62.1, numpy 1.26.4, Python 3.11): 149 golden game rows and 7 single-process trainer records with zero
differing fields, 24 backend comparison tests, and 0 disagreements at any reachable position in the reviewer's
adversarial runs. End to end on an idle machine it measured 1.17 times faster at 64 games per iteration (3.53 s to
3.00 s, two rounds per arm, four warm iterations per round) and 1.10 times at 16 games. The study itself says the 1.17
is a point estimate with an uncertainty of several percent. The prototype is uncommitted in a separate worktree
and is not in this tree: `HG_PERCEPTION_BACKEND` does not appear in the main code.

### 2.1 Where the hours actually go (6F stage 1 evidence)

The feasibility study asked how much of experiment 7 numba could save. The better question is the real workload,
which stage 1 now documents.

- Training dominates. Across the 32 stage 1 cells, the share of a cell's wall time spent outside the trainer's
  `train_seconds` (the solo tournament, the final report and start-up) ranged from 0.5 to 2.4 percent, computed as
  one minus `train_seconds` in `summary.json` over the ledger's per-cell seconds
  (`results/exp6f_stage1.ledger.json`). f_s64_s45 is excluded because its sleep makes the two clocks disagree (4,282 s
  against 6,470 s). So the 75-game tournament and evaluation outside training are about 1 to 2 percent of the hours,
  and a faster perception kernel would barely move them.
- Inside training, the calibration profile (30 iterations at 64 games, main process, `analyses/EXP6F_CALIBRATION.md`)
  found about 1.42 s per iteration, of which about 0.78 s waited on the worker pool (23.4 s of 42.7 s) and 0.63 s was
  the main-process PPO update. Numba speeds the games the workers play (rollout and validation, and the confirmation
  and retention games that use the same pool), not the update.
- The feasibility study's phase split agrees: at 64 games the rollout fell 2.87 s to 2.37 s (1.21 times), validation
  0.374 s to 0.339 s, the update did not move.
- Per-phase timing is not recorded in the run logs: `learning.json` holds one `seconds` per iteration and no phase
  split (INSTRUMENTATION_PLAN.md item 15). The phase evidence above comes from profiler runs, not from the 32 cells.
  The instrumentation's phase timers would let the next stage report the true game-playing share.

### 2.2 What it would be worth

An estimate, not a measurement. If numba saves 9 to 15 percent of the iteration time (the 16-game and 64-game
figures; 128-game iterations are untested), then on stage 2's expected 17 h it would save about 1.5 to 2.6 h, and
on its 33 h ceiling about 3 to 5 h. Against the 135.92 h official remaining budget, a program that spent, say, 60 h
of it on training would save about 5 to 9 h. That is real but modest, and it is bought with permanent costs:

- **Comparability.** Wall-clock outcomes (O4) from a numba run cannot be compared with stage 1 or stage 2 cells on the
  Python path. The study's own rule is that a control reused from the Python path is not comparable on wall clock.
  Every new comparison would need fresh controls on the new backend, which costs hours that cancel the saving for
  any experiment shorter than a few dozen hours of training.
- **Exactness is shown on one platform.** The claim covers the wired integer and comparison kernels on this machine. A
  new numba, LLVM, numpy or macOS version needs the goldens and `tests/test_perception_backend.py` rerun with the
  backend on.
- **Dependency.** numba is not declared; it is present only because the shared environment holds it. Declaring it
  ties the project's numpy window to numba's.
- **Provenance.** No run folder records the backend or the numba version today.
- **Review debt not yet done.** The study lists the full suite and `tests/test_golden.py` on the default backend, and
  the 4- and 6-worker PPO and 2-worker genetic goldens with the backend on, as still to do.

### 2.3 Recommendation: defer, with conditions for adoption

Do not adopt for the 6F program or any experiment that compares against stage 1 or stage 2 timing. Adopt later, as an
optional backend that is off by default, only when all of these hold:

1. The experiment is new, and every arm including its control runs on the same backend, chosen before launch and fixed
   for the whole stage. The backend is never switched in the middle of a stage or a comparison, and never between a
   control and its treatment.
2. The exactness proof is repeated on the machine and software that will run it: the full goldens (including the
   worker-pool records) with the backend on and off, `tests/test_perception_backend.py`, and a seeded training
   prefix compared column by column (the calibration reproduction of 27 learning columns, 300 iterations, is the
   precedent).
3. numba, numpy and llvmlite versions are pinned (a lock file or exact pins in an optional extra) and recorded in
   each run's environment record together with the backend name. A cache folder tied to the CPU is recorded too.
4. A measured benefit on the real workload: the benchmark of section 3 repeated at 128 games with the instrumentation's phase
   timers on, showing at least about 10 percent of iteration time, with an interval that excludes zero. Below that, the
   permanent second implementation of two loops does not pay for a project whose purpose is readable code.
5. The owner decides whether a declared optional dependency is acceptable.

The candidate use is experiment 7's equal-episode training stages (the study's estimate is about 25 h of 220 h), where
fresh controls are already needed. Re-check the estimate when 7C's neural opponents exist, since perception's share of
an iteration may change. Effort when approved: about 2 days (the remaining reviewer items, pins, provenance), plus
about 2 machine hours of goldens and benchmarks on an idle machine.

## 3. Longitudinal benchmark tracking

### 3.1 What exists

- `experiments/profile_training.py` (tested by `tests/test_profile_training.py`) measures warm per-iteration phase
  medians at a given game count, worker count, repetitions and iterations.
- `ENGINEERING_HEALTH.md` section 11 holds a hand-written table: 0.11.1, 0.12.0, 0.12.1 and the 0.12.2 candidate, 16
  and 64 games at six workers (for example 4.41 s to 3.53 s at 64 games). Its own caveat: figures from different days
  are not comparable to the hundredth of a second because load differs.
- `analyses/EXP6F_CALIBRATION.md` has a 30-iteration quiet check (median 1.515 s against 6D's 1.470 s, ratio 1.03).
- Stage 1's design uses the survive lesson's seconds per iteration within each cell as a repeated light benchmark.
- `COMPUTE_BUDGET.md` holds the hour projections and the realised hours.

### 3.2 What is missing

There is no machine-readable history, no record of machine state (load before and after, power source, thermal state,
whether anything else was running), no fixed benchmark definition shared across releases, and no reference
measurement that would let a later reader separate a slower release from a slower machine. Of the sources above, only
the manual table in ENGINEERING_HEALTH.md is a series, and its rows were taken by different people with different
settings.

### 3.3 Proposal

A fixed benchmark run between releases, never beside an experiment, appended to a committed history file.

**The fixed benchmark ("bench-1", frozen once adopted).**
1. Pool benchmark: `experiments/profile_training.py` at 16 and 64 games, six workers, 3 repetitions, 3 iterations,
   the same as the 0.12.2 row, so the history continues the existing table.
2. Light-lesson benchmark: the 30-iteration, 128-game, lesson-schedule, seed-42 configuration of the calibration note
   (single configuration, so it is also the instrumentation overhead arm).
3. A machine canary: a fixed pure-numpy loop (a matrix multiply of fixed size, 20 repeats) with no game code, to separate
   a slow release from a slow or hot machine. Report the benchmark time divided by the canary time as well as seconds.
4. Order of repetitions randomised in blocks.

**Quiet gate.** The run records the one-minute load average before and after, the list of training processes
found, the power source (AC or battery), `pmset -g therm` output before and after, and refuses to start, or marks
the result `noisy`, if the load before exceeds a stated limit (proposal: 2.0, from the calibration note's contrast of
1.59 quiet against 28 loaded) or any training process is running.

**Cadence.** Each release candidate before tagging, and once per month on an idle machine while no stage is running.
First point: 0.12.3, immediately after stage 2 ends, so that it is the baseline for the instrumentation overhead and for
any numba decision.

**Schema** (`docs/research/program/benchmarks/history.jsonl`, one JSON object per line, committed, a few hundred bytes
per row; `results/` is git-ignored, so the history file lives outside it):

```
{
  "schema": 1,
  "recorded": "2027-01-10T09:12:00",       local time, ISO
  "code": {"version": "0.12.3", "commit": "<sha>", "dirty": false, "backend": "python",
           "instrument": null},
  "machine": {"chip": "...", "cores": 0, "memory_gb": 0, "os": "...", "python": "3.11.x",
              "numpy": "...", "numba": null},
  "state": {"load_before": [1m, 5m, 15m], "load_after": [1m, 5m, 15m], "power": "AC",
            "therm_before": "...", "therm_after": "...", "training_processes": 0,
            "sleep_gap_seconds": 0.0, "quiet": true, "notes": ""},
  "benchmark": {"name": "bench-1", "definition_hash": "<sha of the frozen command text>",
                "games": 64, "workers": 6, "iterations": 3, "reps": 3, "seed": 42},
  "canary": {"seconds_median": 0.0},
  "result": {"total_median": 0.0, "total_min": 0.0, "total_max": 0.0,
             "phases": {"rollout": 0.0, "validation": 0.0, "update": 0.0},
             "peak_rss_mb": 0, "per_rep": []},
  "ratio_to_canary": 0.0
}
```

A row with `quiet` false stays in the file and is excluded from trend statements by a rule written on the page, never by
deletion. A small reader script prints the series and the change against the previous quiet row with its spread; a
change smaller than the run-to-run spread is reported as "not distinguishable", not as zero. Effort: about 1.5 days
for the runner, reader, tests (a fake `pmset`) and page, plus about 1 machine hour per benchmark run. Add a table row to
ENGINEERING_HEALTH.md from the file, not by hand.

## 4. Reliability: lessons from 6F stage 1

### 4.1 What happened

From `analyses/EXP6F_LOG.md`, deviation 1: during f_s64_s45 the machine slept 15 times (14 "Maintenance Sleep" and one
"Dark Wake Thermal Emergency" of 199 s), 2,264 s in the power log against 2,230.5 s measured as the gap between the
cell's wall and monotonic clocks. The learner's wall-clock timers counted all of it. The response was a `caffeinate -i
-s -w <orchestrator pid>` wrapper started after the event, and no sleep entry appeared in the power log afterwards.
O4 then needed `sleep_adjust.py` and a wrapper script, and the stage carries two O4 readings (one corrected, one
uncorrected). A thermal question stayed open: the median iteration time was 6.0 s before the thermal event and 3.7 s
after, but the phases differ and the log says the evidence cannot separate a thermal slowdown from a change of
work per iteration. `pmset -g therm` recorded no warning level. The lid state was not recorded. The orchestrator
did not fail in any of the 32 runs and no operational stall occurred (TD-079).

### 4.2 Fixes (all proposals)

1. **Pre-launch check in the orchestrator** (release A, item A2). Before the first cell of a stage, in a `preflight`
   block of the manifest: AC power present (`pmset -g batt`); a sleep-preventing assertion held by the
   orchestrator itself (it starts `caffeinate` on its own pid, or reads `pmset -g assertions` and refuses if none
   is held); no other training process (`pgrep` against known entry points); free disk (already
   `min_free_gb`); recent sleep entries listed. It prints what it found and refuses with a clear message; an
   explicit flag can override, and the override goes in the ledger.
2. **Record the machine state per cell**: `pmset -g therm`, power source, load average, at start and end, into the
   ledger. Cost: a few shell calls per cell.
3. **Detect sleep from the two clocks the orchestrator already holds.** Per cell, wall span minus monotonic seconds
   above a small threshold sets `sleep_suspected` and writes the gap. The 6F log does this by hand ("wall span less
   monotonic seconds 0.2 s, no sleep").
4. **Monotonic timers in the trainers (TD-077, release B).** A `time.monotonic()` column beside each wall column; the
   wall column unchanged. A 60-second sleep test confirms the monotonic reading does not advance during sleep (not
   yet run; the plan says it expects this because the clock is `mach_absolute_time()`, and the orchestrator's use of
   it in stage 1 agreed with the power log to about 2.2 s per sleep, which is supporting evidence, not the test).
5. **Use one registered clock for any new time outcome**, written into the design, so no stage needs an external
   correction again.

### 4.3 A watchdog defect found while writing this plan (proposed new item TD-080)

`experiments/orchestrate.py` lines 526 to 548: the cell's age uses `time.monotonic()`, but the silence test is
`time.time() - run["log"].stat().st_mtime`, a wall clock compared with a file's modification time. A sleep adds its
whole length to the silence. The check runs once a minute and kills when silence exceeds `progress_timeout` (900 s) and the
cell's monotonic age exceeds 900 s. A single sleep of more than about 900 s in the middle of a cell, with the first
post-wake check landing before the cell's next log line, would classify a healthy cell as stalled and terminate it.
The longest sleep inside a stage 1 cell was 199 s, so it did not trigger; the 848 s sleep in the power log was
before launch. I read the code but did not run it, so this is a code-reading finding, not a reproduced failure. With
the pre-launch check holding system sleep off the risk falls, but a guard in the code is cheaper than relying on a
wrapper. Fix: accumulate silence on `time.monotonic()` by tracking when the log's size or mtime last changed.
Severity medium, effort low, release A item A1.

## 5. Instrumentation sequencing after stage 2

Source: `designs/INSTRUMENTATION_PLAN.md` (tiers, field names, schema 1, tests and the overhead plan). This section
orders the work and states the gates; it does not repeat the field list.

| Step | Work | Gate before the next step | Estimate |
| --- | --- | --- | --- |
| 0 | Stage 2 finished, its analysis frozen and reported; 0.12.3 tag and tree left untouched | Owner confirms stage 2 closed | none |
| 1 | Idle-machine baseline on 0.12.3: bench-1 (section 3), the golden suite, the calibration reproduction of 27 learning columns | Rows recorded in the history file; goldens green | about 0.5 day, about 1.5 machine hours |
| 2 | Release A items A5 (curriculum golden records captured on 0.12.3) and A1 to A4 | Reviewed, full suite green | per section 1.2 |
| 3 | Instrumentation tier 1 and the `instrument` switch (`"off"`, `"basic"`, `"full"`), TD-077 and TD-078 fields, schema key | Equivalence test below passes | about 1.5 days code, 1 day tests |
| 4 | Equivalence, compatibility and overhead tests below | All pass; overhead within the plan's lines | about 1 day plus about 1 machine hour |
| 5 | Tier 2 and 3 fields, per-pass KL and entropy | The same tests, repeated | about 0.5 day |
| 6 | Docs pages, README if a default changes, CHANGELOG, independent review, cross-check | Owner approves the default and the version | about 1 day |
| 7 | The H-083 probe | Separate approval | not scheduled |

**Equivalence tests** (INSTRUMENTATION_PLAN.md section 5, test 1 and 2): the same seed and a 12 to 20 iteration PPO run on
a small curriculum with `instrument` at `"off"`, `"basic"` and `"full"` must give an equal champion genome hash, equal final
genome, equal learning columns that exist under `"off"`, equal event text without timestamps and an equal random
state afterwards (`self.rng.bit_generator.state`). Include runs with `target_kl` set and with `lr_schedule="lesson"`,
and add one with a curriculum attached and a forced promotion, which only becomes testable after item A5. Every
extra read must be shown not to consume a random draw or reorder an optimiser step; the per-pass KL forward pass is the
riskiest, because it must not touch the training random generator or cached activations the update reads.

**Checkpoint and artifact compatibility tests** (to add to the plan's list):
1. A run folder written by 0.12.3 loads in the new code: `config.json` without the `instrumentation` key reads as schema 0, and
   the loader returns NaN or None for every new column.
2. A folder written with `"basic"` read by the frozen 6F analysis script and `analyses/scripts/retro_learning/load.py` without
   error (the plan notes the script's strictness on `config.json` keys was not verified; test it).
3. `--resume` and `complete.json` hashes behave on both kinds of folder; a variant checkpoint saved by 0.12.3 (weights only)
   restores identically.
4. A new key in `RLConfig` reconstructed from an old `config.json` takes its default, and a new `config.json` read by the
   old code is documented as unsupported (the old code would reject the unknown key); the page says so.
5. The manifest hash of frozen manifests, and the ledger's expansion, are unchanged.

**Overhead tests:** the plan's design (five runs per arm, randomised blocks, `"basic"` within 0.5 percent of `"off"`,
`"full"` within 3 percent, an interval over the runs) and the 60-second sleep test; plus a phase-timer sum check
(phases add up to the iteration's wall time within a tolerance) and the `learning.json` size growth, which the plan
estimates at 30 to 40 percent. Report "no overhead distinguishable from noise" when the interval spans zero.

Risk to name: stage 2 on 0.12.3 cannot record gradient norms, clip fractions or phase clocks, and that cannot be
recovered. That is the price of keeping O4 comparable, and it is the owner's accepted trade (item 6).

## 6. Architecture review notes: modules with the highest change risk

Line counts are from the tree; the reasons come from the debt registry and the files I opened for this plan.

1. `hunger_games/training/reinforce.py` (1,134 lines) and `ppo.py`. The trainer, the learning-rate schedule
   (`lr_lesson_decay`), the curriculum hooks and `_clip` live here, and a frozen confirmatory experiment depends on
   their exact arithmetic and random-draw order. Any edit needs the equivalence test and a golden. REINFORCE's own
   update and curriculum paths are not golden-covered (TD-046).
2. `hunger_games/training/common.py` (1,347 lines): `Curriculum`, `IterationStats`, confirmation and promotion logic
   (the patience rule that stopped two C128 runs, the window and batch rule). It defines the row schema every
   analysis reads, so a renamed field breaks readers silently.
3. `hunger_games/research/comparison.py` (1,263 lines): variants, tournaments, `--resume`. It holds the chance-line
   discrepancy (TD-071) and the resume limits (TD-059, TD-060). Wrong numbers here reach published pages.
4. `experiments/orchestrate.py` (816 lines) with `manifest.py` and `artifacts.py`: process lifecycle is the recurring
   debt category (eleven of sixteen items in 0.12.1), plus the new wall-clock watchdog finding. Mistakes here lose
   hours rather than corrupt numbers, but a false completion or a folder collision (TD-075) can corrupt a stage.
5. `hunger_games/training/runs.py` and the run folder shape: the shape is a contract with frozen analysis scripts and
   hashed manifests; additive changes only, with a schema number.
6. The golden baseline (`tests/golden/baseline.json`, `tests/test_golden.py`): the project's equivalence evidence is only
   as wide as its coverage, and it is exact on one platform (TD-057).
7. `hunger_games/game.py`, `player.py`, `perception.py` (simulator core): well protected by goldens, but the blast
   radius of a mistake is every result; the numba backend would add a second implementation here.
8. `hunger_games/config.py` defaults: the README defaults table makes them decisions for the owner; the
   instrumentation switch must not add a default that changes behaviour.
9. `docs/research/program/analyses/scripts/`: retrospective scripts kept outside the package's comment standard (TD-072),
   some frozen by hash. Treat any edit as a new file with a new hash.

## 7. Ordered plan with effort

Estimates are focused working time for one person, excluding waiting for stage 2, and are estimates, not
commitments.

| Order | Work | When | Estimate | Behaviour change |
| --- | --- | --- | --- | --- |
| 1 | Record TD-080 and propose registry changes below; docs-only items (TD-079 wording rule, launcher archive notes) | now, outside the stage 2 tree | 0.5 day | none |
| 2 | Owner decision and checks on TD-071 (code against pages) | now, no machine load | 0.5 day | none to code |
| 3 | After stage 2: idle baseline on 0.12.3 (bench-1, goldens, calibration reproduction) | stage 2 end | 0.5 day, 1.5 machine hours | none |
| 4 | Benchmark runner, schema and page (section 3) | after 3 | 1.5 days | none |
| 5 | Release A (A1 to A6) | after 3, before the next stage | 5.5 days | orchestrator behaviour only; not mid-stage |
| 6 | Release B instrumentation (section 5) | after 5 | 4 days, 1 machine hour | default `"off"`: none |
| 7 | TD-059 design note (mid-variant checkpoint) | after 6 | 1 day | none until built |
| 8 | Numba decision against the section 2.3 conditions, only if an experiment needs it | at experiment 7 planning | 2 days if approved | optional, off by default |

Total through item 6: about 12 working days and about 3 machine hours, all outside stage 2.

## Proposed registry changes (for the lead; not applied)

- TECHNICAL_DEBT.yaml and .md: add TD-080, "the watchdog's silence test compares the wall clock with a log's
  modification time, so one sleep of more than 900 s could kill a healthy cell"; category reliability, severity medium,
  likelihood low, effort low, files `experiments/orchestrate.py` (lines 543 to 548) and
  `tests/test_orchestrator.py`, found by code reading, not reproduced.
- TD-077: add the pre-launch sleep guard and the per-cell sleep gap (items A2 and A3) as related, not as resolution.
- TD-075: target release A (A4).
- RESEARCH_ROADMAP.md: maintenance items "Release A: stage-gate hygiene" and "Benchmark history (bench-1)", ahead of
  "Training instrumentation (schema 1)".
- COMPUTE_BUDGET.md: about 1.5 machine hours for the baseline and about 1 for the overhead plan, under exploratory.
- RESEARCH_DECISIONS.md: an entry "numba backend deferred; conditions in ENGINEERING_PLAN_2027.md section 2.3", marked
  for the owner.

## What was not verified

Per-phase timing for the 32 stage 1 cells (the logs record one `seconds` per iteration); the 128-game numba saving;
the monotonic clock's behaviour under sleep (the 60-second test); the watchdog defect by running it; whether the frozen
6F analysis script rejects a new `config.json` key; whether TD-071 is an error in the code or in the pages; and the
entries of TECHNICAL_DEBT.yaml I triaged from the markdown summary alone.
