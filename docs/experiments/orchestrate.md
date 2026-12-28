# `orchestrate.py`

**Source:** [experiments/orchestrate.py](../../experiments/orchestrate.py)
**Depends on:** `argparse`, `datetime`, `hashlib`, `json`, `os`, `platform`, `re`, `shlex`, `shutil`, `signal`, `subprocess`, `sys`, `time`, `pathlib` (standard library); `psutil`; [../research/manifest.md](../research/manifest.md)
**Runs:** [run_comparison.md](run_comparison.md) once per cell, and the manifest's analysis hooks (for example [analyze_promotions.md](analyze_promotions.md))
**Used by:** `tests/test_orchestrator.py`; a person at the terminal

## Purpose

The launchers under [scripts.md](scripts.md) run their cells one after another, skip a cell whose `results.csv` exists, and append to a log. That is enough to run an experiment and not enough to know how it is going: nothing records which commit a cell ran on, a hung cell blocks the queue until someone notices, a crash is one line in a three-day log, and the only progress report is `ls results/`. This script runs a manifest ([../research/manifest.md](../research/manifest.md)) instead. Each cell is a subprocess of `run_comparison.py` in its own process group, its output in `results/<cell>.log`. A watchdog terminates a cell whose log has been silent for the budget's `progress_timeout` seconds (900 by default), after asking its process group for a stack dump, and a cell past the budget's `max_hours_per_cell`. A failed or stalled cell is retried once when the manifest allows. A disk refusal stops the queue. Ctrl-C terminates the running cells cleanly and writes the ledger before exiting, and a rerun resumes from the ledger and the folders. The ledger, `results/<manifest>.ledger.json`, records per cell the command, the merged configuration, the seed, the commit and whether the tree was dirty, the hardware, the start and end, the exit code, the classification, the attempts, the output folder and its checksums, and the log path. `--status` prints the same knowledge as a markdown table a person can read, also written to `results/<manifest>.status.md`.

It is one machine and subprocesses. There is no scheduler, no network, no database; the ledger is a JSON file and the queue is a list.

## Concepts you need

**Complete.** A cell is complete when its newest `results/<cell>_<stamp>/` folder holds `complete.json` (the marker the runner writes from 0.12.1) or, for runs from before the marker, both `results.csv` and `summary.json`. Completeness is read from disk every time, so a cell run by hand or by a launcher is recognised and skipped.

**Process group.** `subprocess.Popen(..., start_new_session=True)` puts the runner and every worker it spawns in a group whose id is the runner's pid. `os.killpg` then stops all of them at once, and nothing else: a hung cell is terminated without touching the orchestrator, the other running cells, or anything else on the machine.

**Classification.** Every finished attempt gets one word: `completed` (the folder carries the completion marker or both result files, whatever the exit code or any kill, because the marker is the runner's last write), `failed` (any other exit; the last line of the log, which after a traceback is the exception, is recorded as the error), `refused` (the runner's own disk check stopped it, recognised by its message `free on the disk holding`, or refused its thread count, message `thread check refused` (`--require-blas-threads`), which also stops the queue (under the once-from-scratch policy this is an implementation failure that uses the cell's one retry, although no training ran); or the orchestrator's `min_free_gb` check before launch), `stalled` (terminated by the watchdog, with the reason as the error: `no log output for 900 s` or `terminated after 18 h`), `interrupted` (terminated because the user stopped the orchestrator, or started by an orchestrator that died before recording an end), `blocked` (never started: a dependency did not complete, or was left out of this invocation with `--only` or `--skip`).

**Retry policy.** `retry.failed` and `retry.stalled` in the manifest each allow one second attempt in the same invocation (two attempts in all). A rerun that can resume a checkpoint does so as often as asked.

**Fresh restart.** Starting a cell from scratch after an attempt that left a run folder needs a decision. The manifest authorises one such restart per cell, over all invocations (never for a lost checkpoint or a completed cell), with `retry.failed: true` or `retry.stalled: true` (matching how the last attempt ended). Without that field (absent means false), after it is used up, after any other ending (interrupted, completed with its folder since removed), or when a saved checkpoint is lost (a `.saved` marker without its file; the message names it), the cell is recorded `refused` with `fresh restart not authorised`; `--allow-fresh-restart` (best with `--only`) is the person's decision. The restart is recorded in the ledger (`fresh_restarts`: time, attempt, old and new folder, reason, `authorised_by`) and in `<new folder>/fresh_restart.jsonl`. An attempt whose orchestrator died is never restarted silently, folder or not: without the policy below it needs `--allow-fresh-restart`. A first attempt, one that ended and left no folder, or a disk refusal whose folder shows no progress (no `.started` or `.saved` marker, nothing under `runs*/`) is not a restart. After a disk refusal of a thermal resume, a folder with progress is refused until `--allow-fresh-restart`, which starts a new folder. A folder a restart replaced is never resumed. `--allow-fresh-restart` never overrides a thermal resume: a thermally stopped cell is resumed first, and only if the runner refuses it can a later run restart it. The records are passed to the runner in `HG_FRESH_RESTART`.

**Retry once, from scratch** (`retry: {policy: once_from_scratch}`, opt-in, for experiment 6G design section 8a). It replaces the two switches above; a manifest without `policy` behaves as before. The two paragraphs above do not apply to it.

- An attempt ending `failed` (including a kill signal), `stalled` (the watchdog, including `max_hours_per_cell`), `refused` by the runner, or `interrupted` (Ctrl-C, or the orchestrator died) uses up the cell's one retry. The retry starts in a new folder, never with `--resume`, and is recorded in `fresh_restarts` and `fresh_restart.jsonl` (`old_folder` is `""` if no attempt made a folder).
- Attempts are counted from the ledger (`attempts` and `history`), not from folders. A second counted failure records the cell as `missing`; no rerun and no flag runs it again.
- A run the criterion, the scientific cap or the trainer's stall rule ended is `completed` and is never retried.
- `thermal_suspended` and `thermal_terminated` use up nothing. Only a `thermal_suspended` attempt is resumed from its checkpoint; a terminated one starts again from scratch. A suspended one whose checkpoint is lost is refused until `--allow-fresh-restart`.
- `thermal_critical_action: suspend` needs `retry.thermal_resume_validated: true`, the author's statement that a resumed run was shown to equal an uninterrupted one.
- A disk refusal by the runner counts, as the analysis counts it. The orchestrator's own `min_free_gb` refusal and `blocked` start no process and count nothing.
- A last attempt whose orchestrator died but whose folder is complete is recorded `completed`.

**Provenance.** `git rev-parse HEAD` and `git status --porcelain` on the repository (read-only; `dirty` is true when the porcelain listing is non-empty), the platform string, the machine, the Python version, the CPU count and the memory in gigabytes. Recorded at every launch, because a tree can change between attempts.

**Budget.** The estimate of the selected cells that are not yet complete (the manifest's `estimated_hours`, or the cost model) is compared with `budget.max_hours` before anything runs, in a dry run as in a real one; above it the script refuses. A complete cell counts zero, so a resume is never refused for work already finished. `hours_used` in the ledger is the wall-clock sum of every attempt; when it exceeds `max_hours`, the report (and so `--status`) ends with a warning line saying so.

**Enforced budget** (`budget.enforce_max_hours: true`, off by default, set by 6G). Before each launch the orchestrator refuses if the hours spent in the ledger have reached `max_hours`, or if spent hours plus the running cells' remaining estimates plus this cell's estimate would pass it. The estimate is included because spent hours alone would allow one more whole cell past the ceiling. It can still be passed by as much as a cell overruns its estimate (up to `max_hours_per_cell`), since a running cell is never killed by this rule. A first attempt, the owed retry and a thermal resume are all launches and are all charged a whole cell. A refusal is printed, added to the ledger's `budget_refusals`, stops the queue (exit 3) and leaves the cell's own classification and checkpoint alone. An attempt whose orchestrator died is charged from its start to its log's last write (at most `max_hours_per_cell`), kept as `lost_seconds` without a history item; a runner still orphaned and writing at the restart is undercounted by whatever it does afterwards. Cooldown and thermal holds are not counted. Refusals are also listed in the status report. Raising `max_hours` changes the manifest's hash, and a suspended cell's checkpoint refuses a changed manifest.

**Lock.** `results/<manifest>.lock` holds the pid of the orchestrator running the manifest. It is created with `O_CREAT | O_EXCL`, which makes create-if-absent a single step, so two orchestrators started in the same instant cannot both take it. A second invocation that finds a live pid in it is refused, so two queues never launch the same cells. The lock is removed when the run ends, by exit, Ctrl-C or an error; after a SIGKILL or a reboot a stale lock names a dead pid (or holds no integer at all, after a truncated write) and is renamed to `<manifest>.lock.stale.<timestamp>` (never deleted, so the record of the dead invocation stays; the rename is printed) and taken over.

## Flags

| Flag | Default | Meaning |
| --- | --- | --- |
| `manifest` | required | The YAML file |
| `--dry-run` | off | Print the cells, their commands, the dependency order, the estimate per cell and the total; run nothing |
| `--status` | off | Print the progress report and write `results/<manifest>.status.md`; run nothing |
| `--only NAME...` | all | Run only these cells or groups (a dependency left out is treated as blocked unless it is already complete) |
| `--skip NAME...` | none | Leave these cells or groups out |
| `--max-concurrent N` | the manifest's `budget.max_concurrent` | Cells running at once; at least 1, anything less is refused |
| `--results DIR` | `results` | Where the runs, the logs, the ledger and the report go; passed to each cell as `--results` |
| `--seconds-per-iteration S` | none | Cost model: estimate each cell as S x (iterations + extend_iterations) / 3600 instead of its `estimated_hours`. The profiler's warm medians (0.12.0 CHANGELOG): 1.65 at 16 games on 6 workers, 4.41 at 64, 8.05 at 128 |
| `--runner CMD` | `python3 -u experiments/run_comparison.py` | The command before each cell's flags; the tests pass a fake |

Exit code: 0 when every selected cell is complete, 1 when some are not, 3 when the queue stopped on a disk refusal, 130 when the user interrupted it.

Starting a long run, with the sleep guard bound to it, as the launchers did:

```bash
nohup python3 experiments/orchestrate.py experiments/manifests/exp6_pilot.yaml > results/exp6_pilot_log.txt 2>&1 &  caffeinate -s -i -w $! &
```

## Walkthrough

### Constants

`REPO` is the repository root (the cells run from it, so `experiments/run_comparison.py` resolves). `DEFAULT_RUNNER`, `POLL_SECONDS` (0.2), `GRACE_SECONDS` (5, between SIGTERM and SIGKILL, and between SIGUSR1 and SIGTERM for a stall), `PROGRESS_POLL_SECONDS` (60, between two looks at a cell log's modification time), `STAMP` (the `_YYYYmmdd_HHMMSS` suffix `make_run_dir` gives a folder), `MARKER` and `RESULT_FILES` (what makes a folder complete), `DISK_REFUSAL` (the runner's message).

### `now()`

An ISO timestamp to the second, for every date in the ledger.

### `find_folder(results, name)`, `is_complete(folder)`, `checksums(folder)`

The newest folder named `<name>_<stamp>` (the stamp sorts, so the last name is the newest; the whole remainder after the name must be one stamp, so `control` never claims `control_long_20250101_120000`, and the loader refuses a manifest where one cell's name is another's plus `_...`); whether it is complete; the sha256 of its `complete.json`, `results.csv` and `summary.json` where present, recorded so a later reader can tell the files were not replaced after the run.

### `git(*args)`, `provenance()`

One read-only git query, `None` when git or `.git` is unavailable; the provenance record described above.

### `signal_group(pid, signum)`, `terminate_group(proc)`, `stall_group(proc)`

Send one signal to a group, ignoring a group that is gone (macOS answers `EPERM` rather than `ESRCH` for a group of zombies, so both errors are ignored). `pid_alive(pid)` probes one process with signal 0 for the lock check. Terminate: SIGTERM to the group, wait up to the grace period for the leader, SIGKILL the group if it did not exit, then SIGKILL once more for any worker that outlived its parent. Stall: SIGUSR1 to the group first (the runner's `faulthandler` writes every thread's traceback to stderr, which is the cell's log; each worker writes its own to the run's diagnostics folder, see [../training/common.md](../training/common.md)), five seconds for the dumps to land, then terminate.

### `log_tail(path, start, size)`, `last_error_line(tail)`

The last 4,000 bytes of a log, but nothing before byte `start`, which is where the attempt being classified began; the log holds every attempt, and an earlier attempt's disk refusal must not classify a later one. And the tail's last non-empty line, which is the exception line after a Python traceback.

### `Orchestrator`

New in TD-080: `THERMAL_CLASSES`, `suspend_path(name)`, `request_suspend(run)`, the `thermal_suspended` branch in `watchdog()` and `finish()`, and the extra flags `launch()` appends under `"suspend"`; see "Cooldown and thermal gate".

Holds the manifest, the results folder, the runner words, the concurrency, the cost model, the lock path, the ledger (read from disk, or started), the running cells, the pending list, the signal flag and the per-invocation attempt counts.

- `record(cell)`: the cell's ledger entry, created on first use with its counters at zero (`command`, `attempts`, `history`, `classification`); the manifest's facts (args, config, seed, group, role, dependencies, estimate) are written on every call, so after an exploratory or pilot manifest is edited and rerun, the entry's `config` and `command` describe the same run.
- `save()`: writes the manifest's facts (name, path, sha256, status, metadata, time), the budget with `hours_used`, then the ledger to a temporary file renamed into place (a kill mid-write leaves the old ledger whole), then the status report. Called after every event.
- `hours_used()`: the wall-clock sum over every recorded attempt plus the running ones.
- `state(cell)`: `running` (in this process, or started and unfinished in the ledger, which `--status` and `--dry-run` see while another orchestrator holds the lock), `done` (complete on disk), `pending` (no entry) or the entry's classification.
- `report()`: the markdown table (cell, group, role, state, attempts, hours, estimate, note) and the totals line: done, running, pending, failed with names, hours used against the budget, and the ETA, which is the remaining estimate (an estimate less the time a running cell has already spent) divided by the concurrency. When the hours used exceed `max_hours`, a `**Warning**` line follows.
- `checkpointed_folder(results, name, abandoned)` and `lost_checkpoint(folder)`: the folder to resume (replaced ones skipped), and the first saved checkpoint that is gone.
- `resume_folder(cell)`: the unfinished folder the next attempt continues, or None.
- `fresh_restart(cell)`: the record of a from-scratch relaunch and what authorises it, or None when it is not one.
- `last_attempt(entry)`, `failures(entry)`: under `once_from_scratch`, how the newest attempt ended, and how many count against the one retry (the same arithmetic as the 6G analysis).
- `once`, `once_restart(...)`, `mark_missing(entry, name)`, `reconcile(name)`: the policy switch, its restart record, the `missing` mark, and the repair of a finished run whose orchestrator died.
- `launch(cell)`: increments the attempts, notes the log's size (where this attempt's text begins), appends a header line and starts the runner into `results/<cell>.log` with `--results` added, records the command, start, log and provenance and saves before the process starts, so a death during the start still counts as an attempt; the pid is added after. The running entry keeps the log path and offset, the start clock, the clock of the last silence check, and, once killed, the class and the reason.
- `finish(name)`: sends SIGKILL to the cell's process group first, so a worker pool a crashed runner left behind is gone before any retry; classifies as described above from the tail written after this attempt's offset (a folder that carries the completion marker is `completed` whatever the exit code or the kill, because the marker is the runner's last write; otherwise a killed cell takes the class and reason the kill recorded), records the end, exit code, error, folder and checksums, appends the attempt (with its pid) to `history`, runs the `after_cell` hooks on a completed cell (their exit codes are recorded under `analysis`; a failing hook never fails the cell), saves.
- `analyse(commands, values)`: runs each hook with `{run}`, `{cell}` and `{results}` filled in, output appended to `results/<manifest>.analysis.log`. The values are shell-quoted before the template is split into words, so a path with a space (this repository lives in one) is one word to the hook.
- `poll()`: for each running cell, hands it to `watchdog()` while it is still running (a cell that has exited is classified by its exit, never killed), reaps it when it has exited, stops the queue on `refused`, and re-queues it at the front when the retry policy allows a second attempt.
- `watchdog(run)`: nothing for a cell already being stopped. Past `max_hours_per_cell`: `terminate_group`, class `stalled`, reason `terminated after N h`. Otherwise, once every `PROGRESS_POLL_SECONDS`, the log's modification time against the clock: silent longer than `progress_timeout` and running at least that long means `stall_group`, class `stalled`, reason `no log output for N s`. The second condition keeps a slow start from counting as silence on a machine whose file clock disagrees with `time.time()`.
- `ready(cell)`: `ready` when every dependency is done, `wait` while one is queued or running, `blocked` otherwise.
- `launch_ready()`: walks the pending list in order, up to the concurrency limit, recording blocked cells, skipping waiting ones, refusing when the results disk is under `min_free_gb` (and stopping the queue), launching the rest.
- `take_lock()`: the atomic create described under Lock; on `FileExistsError` it reads the pid (anything that is not an integer counts as dead), refuses when the holder is alive, otherwise renames the stale file to `<name>.lock.stale.<timestamp>` with `os.rename` (a `FileNotFoundError`, another orchestrator having moved it first, is ignored and the retry settles who wins), prints the rename, and tries the create once more.
- `run(cells)`: makes the results folder, takes the lock with `take_lock()`, prints the two watchdog settings and the thermal settings it will use (so a run's log says what its cells could be killed by and how the queue is paced), marks every ledger entry with a start and no end `interrupted` with the error `orchestrator died` (it belonged to an orchestrator that was killed), drops the complete cells with a `skip` line, installs SIGINT and SIGTERM handlers that set a flag, loops (interrupt, launch, poll, sleep) until nothing is pending or running, restores the handlers and removes the lock, runs the `after_manifest` hooks once (the first invocation in which every cell of the manifest is complete and the ledger has no `analysis` yet), saves, prints the report and returns the exit code.
- `thermal_line()`, `count_sample(state, entry)`, `sample_thermal(run)`, `gate_open()`, `end_hold(current)`: the thermal policy, described under "Cooldown and thermal gate" below. `launch_ready()` calls `gate_open()` just before it starts a cell; `finish()` starts the cooldown; `watchdog()` calls `sample_thermal()`; `report()` adds the thermal line and the banners.
- `interrupt()`: terminates every running cell's group, records each as `interrupted`, saves.

### `dry_run(orchestrator, cells)`

Prints the plan: for each cell in dependency order its name, group, role, estimate, dependencies and current state, then the full command, then the total still to run (complete cells count zero) against the budget; returns that total. The real run prints the same plan first.

### `select(manifest, only, skip)`

The cells left by `--only` and `--skip`, either of which may name a cell or a group; an unknown name is an error.

### `main(argv)`

Parses the flags (refusing a `--max-concurrent` under 1), loads the manifest, builds the orchestrator. `--status` reports and returns. Otherwise the confirmatory check: when the ledger has recorded a sha256 and the file's differs, a confirmatory manifest is refused with both digests; any other status records the old digest under `manifest_changed_from`. Then the selection, the plan and the budget check, and either the dry run ends or the queue runs.

## The watchdog, in two paragraphs

The progress watchdog. The runner writes one line per iteration to the cell's log with `flush=True`, so the log's modification time is the cell's heartbeat even for a runner started without `python -u`. Once a minute `watchdog()` compares it with the clock (a log that was moved or deleted mid-run skips the check rather than crashing the queue); a cell silent longer than `budget.progress_timeout` seconds (default 900: a 64-game iteration with its confirmation batch takes under 30 s even on a shared machine, the final report about a minute, and the longest single iteration on record is 449 s under swap thrash, so the default is a two-fold margin over the worst case on record) that has also run at least that long is a stall. `stall_group` sends SIGUSR1 to the group first, so the runner and its workers dump every thread's stack (the runner's into the cell log, the workers' into `results/diagnostics/worker_<pid>.txt`), waits five seconds, then terminates the group as below. The cell is classed `stalled` with the error `no log output for N s`, and `retry.stalled` applies. The default applies to every manifest, including the frozen experiment-6 stage manifests, whose text and so whose sha256 do not change; the orchestrator prints the value it uses at the start of a run. `progress_timeout: null` turns the check off.

The outer bound. `budget.max_hours_per_cell` is in hours; `watchdog()` compares each running cell's wall clock against it every 0.2 seconds. Past it, `terminate_group` sends SIGTERM to the cell's group (the runner and its worker processes), waits up to five seconds for the runner, and sends SIGKILL if it is still there. The cell is classed `stalled` with the error `terminated after N h`, its folder (made at start by `make_run_dir`) stays incomplete, so a rerun treats the cell as not done. Set the limit to about twice the estimate: with the progress watchdog in front of it, this bound catches a run that is still writing but will never finish.

## Cooldown and thermal gate

The problem: a laptop that trains for days throttles when it is hot, and throttled timings are not comparable with cool ones. The orchestrator therefore paces the queue between cells. The policy comes from the owner's 2026-12-26 decision (item 22), and the knobs are in the manifest's `budget` (see [../research/manifest.md](../research/manifest.md)).

1. Cooldown. When a cell ends, whatever the outcome (completed, failed, stalled, killed, a retry's first attempt), `finish()` sets a clock `cooldown_seconds` ahead (default 210). `launch_ready()` starts nothing until it passes. The orchestrator does not block: it keeps polling running cells (at `max_concurrent` above 1 the others are still watched) and simply declines to launch. `cooldown_seconds: 0` turns it off, unless the gate is on and the thermal state cannot be read (then the 210 s minimum below applies).
2. Thermal gate. After the cooldown, and before every launch, `gate_open()` reads the state through [../research/thermal.md](../research/thermal.md). Nominal starts the cell. Fair, serious or critical begin a hold: no launch, a recheck every `thermal_recheck_seconds` (30). A hold ends only after two consecutive nominal readings (`STABLE_READINGS`), one recheck apart, so a single cool reading in a flapping machine does not release it. "unavailable" outside a hold means no reading protects the run, so the owner's cooldown policy (2026-12-27) applies: if less than `CONSERVATIVE_COOLDOWN_SECONDS` (210) has passed since the previous cell ended (wall clock, `thermal.last_end_epoch`, so a restart counts time already gone), the cooldown is extended by the difference and recorded as cooldown, not as a hold; otherwise it is logged and the cell starts. The owed time is never more than 210 s, even if the wall clock moved backwards. An attempt whose orchestrator died saved no end; `resume_cooldown()` recovers one (see "Restarts" below). A manifest may ask for a cooldown as short as 30 s for engineering benchmarks under 10 minutes, but only this fallback keeps it safe when the state cannot be read. Scientific training runs keep 210 s. `thermal_gate: false` skips the reading altogether (the cooldown stays). With no history at all (a fresh results folder, a lost or old ledger) and an unreadable state, the whole 210 s is owed before the first cell, as the owner asked on 2026-12-28; a remainder under 0.05 s counts as rounding.
3. Persistent heat. A hold longer than `thermal_hold_limit_seconds` (1800) pauses the queue: `stop` is set to `thermal`, running cells finish, nothing new starts, the ledger gets `thermal.paused`, the status file gets a `**QUEUE PAUSED FOR HEAT**` banner, and the exit code is 4. A rerun after the machine has cooled resumes (complete cells are skipped) and clears the flag. The lead is expected to read the banner and tell the owner.
4. Monitoring during a cell. Inside `watchdog()`, every `thermal_sample_seconds` (60; null turns it off) the state is read and counted. A critical reading never kills the cell: no mid-variant checkpoint exists (see below), so killing would discard the work and the next attempt would run in the same heat. It logs a line, writes `thermal.alert` into the ledger and a `**Thermal alert**` line into the status file, and the gate keeps new launches held.
5. Records. Each attempt's ledger entry (and its `history` item) has `thermal`: `cooldown_seconds` and `hold_seconds` waited before it started, `holds`, `samples` (a count per state, "unavailable" included) and `max_state`. The ledger's top-level `thermal` holds the run totals (summed over invocations), `alert` and `paused`. The report's thermal line gives cooldown and hold seconds, the latest and worst state and the sample counts. Old ledgers lack these keys; the constructor adds them, and every field is new, so readers of the existing fields (the 6F analysis and sleep scripts read `cells`, `start`, `end`, `history`) are unaffected.

Restarts and the end of the queue. `finish()` saves the wall-clock end of the last attempt in the ledger (`thermal.last_end_epoch`); a restarted orchestrator reads it in `resume_cooldown()` and owes only the part of the cooldown not yet paid, so stopping and restarting never skips the wait. If the orchestrator itself died during a cell (crash, kill -9, reboot), no end was saved. `resume_cooldown()` then takes the last write of that cell's log as the end, or the current time when there is no log, keeps the later of that and the saved value, and owes the cooldown (or the 210 s minimum when the state cannot be read) from there, never more than one whole cooldown. If the dead orchestrator's runner is still alive, `gate_open()` starts nothing until it ends, then owes the cooldown from that moment; a runner that never ends holds the queue until a person stops it (the watchdog does not watch it). A log written long before the death (a silent runner) gives an end that is too early by the length of the silence. A reboot takes the time it takes, and that time counts as cooling. There is no cooldown after the final cell (nothing follows it), and the report's ETA excludes cooldown and holds: add about `cooldown_seconds` per remaining cell by hand. The alert banner belongs to one invocation: it is cleared at startup, and earlier alerts stay in `thermal.alerts` (the last 50) in the ledger. The readers never raise: any failure inside pyobjc or pmset becomes "unavailable", so a broken reader cannot kill the queue and leave its lock.

How this stays apart from the other stopping rules. A hold is not a classification, not a stall and not a scientific stopping criterion: a cell never receives a class because of heat. Holds happen between cells, before `launch()` writes the log header and starts the cell's watchdog clock, so the progress watchdog (which looks at a running cell's log) cannot be tripped by a hold. The time in a hold or cooldown is not in `hours_used`, which sums attempts.

Suspend on critical (TD-080, `budget.thermal_critical_action`). The default, `"flag"`, is the behaviour above: a critical state during a cell is only reported. With `"suspend"` the orchestrator protects the hardware by stopping the cell safely instead. `sample_thermal()` calls `request_suspend()` on a critical reading: it writes the flag file `<results>/<cell>.suspend` (the cell was launched with `--suspend-file` pointing at it), marks the attempt `thermal_suspended`, records `thermal.interruption` (when, and the state) in the ledger, sets `stop` to `thermal` (nothing new starts, exit code 4) and raises the alert. The runner checkpoints at its next iteration boundary and exits with code 75 (`EXIT_SUSPENDED`). If it has not exited within `thermal_suspend_grace_seconds` (300), `watchdog()` terminates the process group and the attempt is `thermal_terminated`; the last checkpoint stays on disk. A runner that exits with any other code while a suspend was pending is an ordinary `failed`. These two classes are separate from `completed`, `failed`, `stalled` (watchdog), `interrupted` (user), `refused` and `blocked`, are never retried, and the report lists them under "Thermal interruptions". A rerun passes the usual cooldown and nominal-only gate, so a resume starts only when the machine is nominal; `launch()` then adds `--resume <the unfinished folder>` (it does so whenever an unfinished folder of the cell holds a checkpoint, also after a crash or an interruption, under either action; a refused resume is recorded `refused` with its reason and is never replaced by a fresh folder) and the runner continues from the checkpoint with byte-identical results ([../training/checkpoint.md](../training/checkpoint.md)). The orchestrator reads the state and stops its own child; it never alters a macOS protection.

Numerical settings. Each attempt's ledger entry records `numpy`, `blas` and `thread_env` (the five thread variables the cell was started with, null when unset). `budget.thread_env` sets some of them for every cell; without it the cell inherits the orchestrator's environment unchanged. Analysis hooks are not affected.\n\nBusy folders. If an unfinished run folder of a cell is locked (an orphaned runner of a crashed orchestrator), nothing is launched and the cell is `busy` ("folder locked"); a runner that exits 77 is `busy` too. It has its own report line, is not a failure, is not retried, and a rerun after the other process ends picks it up.

The orchestrator also treats a cell as `busy` while the process recorded in the ledger (same pid and arguments) is alive, which covers an orphan that has not taken its lock yet.\n\nRecovery. `--resume-from previous` (with `--only`) is passed to resumed cells so a damaged or missing latest checkpoint is replaced by the previous one; the run's `recovery.jsonl` is copied into the ledger entry. Every cell also gets `HG_MANIFEST_SHA256`, which ties its checkpoints to the manifest: after any manifest edit, or a numerical-environment change, the resume is refused.

With checkpointing on, a variant waiting for its extension keeps a checkpoint; without one a resume refuses it. The orchestrator does not add `--checkpoint-every`; put it in the cell's flags if you want periodic checkpoints.

Limitation: a run killed with no checkpoint (power loss, `SIGKILL`, a grace expiry before the first checkpoint) restarts that variant from its start, as before. Only PPO and REINFORCE variants checkpoint; a GA, NEAT or imitation cell ignores the flag file and is terminated at the grace expiry. The thermal reading is the system's state, not a temperature; no temperature is read (the sensors need `powermetrics` and root, or undocumented interfaces).

## How a confirmatory manifest is frozen

A pre-registered experiment must run the file that was registered. Set `metadata.status: confirmatory`. The first run writes the file's sha256 into the ledger. Every later invocation (a resume, a rerun of failed cells) compares the file's digest with the recorded one and refuses when they differ, before anything is selected or started. `--status` still works on a changed file, because reporting changes nothing. To change a confirmatory experiment, write a new manifest under a new name, which gets its own ledger.

## Gotchas

- **A failed cell with no checkpoint is retried from iteration 1 in a new run folder only when authorised** (see Fresh restart above). The orchestrator passes `--resume` when a checkpoint exists or the last attempt was a thermal suspension; a thermally stopped REINFORCE or PPO variant that started but never checkpointed is refused by the runner until `--allow-fresh-restart` is given. A cell whose checkpoint is refused keeps resuming that folder; to restart it, move the folder out of `results/`, pass `--allow-fresh-restart`, and note it in the experiment log.

- The orchestrator must stay running: the cells are its children. Use `nohup` and `caffeinate` as above, or a terminal multiplexer. If the orchestrator is killed outright (SIGKILL, a reboot), its cells keep running on their own; the lock then names a dead pid, so the next invocation proceeds, marks their ledger entries `interrupted` and resumes those with a checkpoint; starting the others again needs `--allow-fresh-restart`. Check `ps` for a surviving runner before resuming. The stale lock is kept as `<manifest>.lock.stale.<timestamp>`.
- One orchestrator per manifest. A second invocation on the same manifest and results folder is refused while the first is alive; `--status` and `--dry-run` work meanwhile and show the other invocation's cells as `running`.
- Concurrency multiplies workers: two cells at `--workers 6` want twelve cores. `max_concurrent` 1 is the default for a reason on an eight-core machine.
- The budget check uses the estimate, not the hours used so far: a rerun of a half-finished manifest compares the estimates of the cells still to run with the whole budget, so a manifest that overran can still be resumed.
- A stall kill blocks the poll loop for its five-second stack-dump wait, during which no other cell is reaped; a cell that exits in that window is classified by its exit on the next poll, never killed.
- The progress watchdog needs the runner to write something at least once per `progress_timeout`. A cell run with output buffered (a runner without `-u`) would look silent; the default runner is `python3 -u`.
- Hooks run synchronously inside the poll loop, so at `--max-concurrent` above 1 a slow `after_cell` hook delays the watchdog and the reaping of the other running cells by its duration. At the default concurrency 1 nothing else is running during the hook, and the shipped hooks (`analyze_promotions.py`) take seconds.
- The `after_manifest` hooks run once. Deleting a cell's folder and rerunning it runs that cell's `after_cell` hooks again but not the manifest's; remove `analysis` from the ledger to have them run once more.
- The ledger's `config` is the manifest's merged fields, not the runner's `config.json`: the full simulation configuration of a run is in its folder, as before.
- The cooldown applies to manifests that do not mention it, including the frozen ones: a queue of N cells spends about (N - 1) x 210 s idle, which counts as elapsed time for budgeting but not in `hours_used`. Add `cooldown_seconds: 0` to a new manifest only with the owner's agreement.
- `--only` on a cell whose dependency is not complete blocks the cell; name the dependency too, or let it finish first.

## Manifests shipped

| Manifest | What it runs | Status |
| --- | --- | --- |
| `experiments/manifests/experiment5b.yaml` | Experiment 5b's nineteen cells, reproducing the launcher's commands (a regression manifest; its cells are already saved) | exploratory |
| `experiments/manifests/exp6_pilot.yaml` | The experiment-6 pilot: four arms of cold PPO at 64 games, 150 + 150 iterations, seed 16 (run 2026-12-07; `docs/research/program/designs/EXP6_DESIGN.md` 5.1) | pilot |
| `experiments/manifests/exp6a_target_kl.yaml` | Stage 6A: target_kl at 0.011 and 0.0145 against the four-pass control, seeds 16, 19, 20, 21, 22 | confirmatory (frozen once its ledger exists) |
| `experiments/manifests/exp6b_lr_schedule.yaml` | Stage 6B: linear and cosine schedules to 1e-4 over the 3,150-iteration budget | confirmatory |
| `experiments/manifests/exp6c_lesson_reset.yaml` | Stage 6C: the lesson schedule at decay 0.005 and 0.001 | confirmatory |

The three stage manifests share the control group by name (`control_s22`, with the archived `batch64_s16` to `_s21`
cells standing in for the other seeds after the pilot's reproduction check), so a control cell finished by one stage
is found complete by the next. None of them runs before the owner approves `docs/research/program/COMPUTE_BUDGET.md`.

