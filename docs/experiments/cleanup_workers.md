# `cleanup_workers.py`

**Source:** [experiments/cleanup_workers.py](../../experiments/cleanup_workers.py)
**Depends on:** `json`, `os`, `signal`, `subprocess`, `pathlib` (standard library); the `ps` command
**Used by:** a person, after a launcher died hard; `tests/test_worker_pool.py`

## Purpose

`run_jobs` in [training/common.py](../training/common.md) keeps one pool of worker processes per worker count for the life of a launcher (a training script, a sweep, the dashboard). Since 0.12.1 every worker watches its parent and exits on its own when the parent is gone, and every pool records its worker pids in `results/.workers/<parent pid>.json`, a file the launcher removes on a clean shutdown. Two things can still leave a mess: a launcher killed in the half second before its workers notice, or a run from before the watcher existed. This script is the one sanctioned way to clean that up. It reads the registry, and for every entry whose launcher is dead it terminates the recorded worker pids that are still alive and still look like workers, removes the empty traceback files those workers left under `results/diagnostics/`, then deletes the entry. It prints every decision and never looks at a process it did not find in the registry.

**Killing by name is forbidden in this project.** `pkill -f python`, `killall Python` and `pkill -f multiprocessing.spawn` take down every other Python program on the machine: other training runs, the dashboard, unrelated projects. Clean up with this script, or by a pid this project recorded.

## Concepts you need

**The registry.** `results/.workers/` under the folder the launcher ran from, one JSON file per launcher: `{"parent": <launcher pid>, "workers": [<pid>, ...]}`. Written by `_record_workers` in `training/common.py` whenever a pool's worker set changes, removed by `shutdown_pools` when the last pool is gone.

**Signal 0.** `os.kill(pid, 0)` sends nothing; it only asks whether the process exists. `ProcessLookupError` means gone, `PermissionError` means it exists but belongs to another user, no error means it exists and is ours.

**Pid reuse.** When a process exits its pid number becomes free and the system hands it to a new process eventually. A registry entry written minutes ago can therefore name a pid that now belongs to something unrelated. The script asks `ps -o command= -p <pid>` for the command line and only terminates a pid whose command contains `multiprocessing`, the word every `spawn` worker carries (`from multiprocessing.spawn import spawn_main; ...`).

**SIGTERM.** The polite kill: the default action ends the process. A worker stuck inside C code dies to it as readily as an idle one.

**Running it.**

```bash
python experiments/cleanup_workers.py      # from the repo root, so results/.workers/ is the launchers' folder
```

## Walkthrough

### `REGISTRY`

`Path("results") / ".workers"`, relative to the current folder: the same path `training/common.py` writes, so the script must run from the folder the launchers ran from (the repo root, for every script in this project).

### `DIAGNOSTICS`

`Path("results") / "diagnostics"`: where every worker opens its `worker_<pid>.txt` traceback file at start (`_worker_setup` in `training/common.py`). A worker that exits through the parent-death watcher's `os._exit` skips `atexit`, so it cannot remove its own empty file.

### `alive(pid) -> bool`

Probes with signal 0 and turns the three outcomes into True or False as described above.

### `command_line(pid) -> str`

Runs `ps -o command= -p <pid>` and returns the trimmed output; empty when the process is gone.

### `main()`

Lists the registry's `*.json` files (none when the folder was never made) and prints `nothing to do` if there are none. For each file: load it; if the launcher is alive, print that and move on (a running launcher owns its workers). Otherwise, for each recorded worker: already gone, print and skip; alive but its command line does not contain `multiprocessing`, print `not a worker any more` and leave it alone; otherwise `os.kill(pid, SIGTERM)` and print `terminated`. Then, for every recorded pid, delete `results/diagnostics/worker_<pid>.txt` if it exists and is empty (a file with a traceback in it is kept for the reader), delete the registry file and print `removed`.

## How to use it / experiment

A launcher was killed and `ps` still shows `multiprocessing.spawn` processes: run the script from the repo root and read what it printed. To see what it would do first, read `results/.workers/*.json` and `ps -o pid,ppid,command -p <pids>`; a worker whose `ppid` is 1 has been orphaned.

The test (`test_cleanup_workers_removes_a_stale_entry_and_touches_nothing_else` in [../tests/test_worker_pool.md](../tests/test_worker_pool.md)) fabricates a registry under a temporary folder: a dead launcher whose worker list holds the test's own pid and an impossible pid, plus a live launcher's entry, and two traceback files for the dead launcher's workers, one empty and one with text. The script leaves the test process alone (its command line is pytest, not a worker), reports the impossible pid as already gone, removes the stale entry and the empty traceback file, and keeps the live entry and the traceback that had content.

## Gotchas

- Relative path. Run it from the folder the launchers ran from; from anywhere else it finds no registry and does nothing.
- It only sends SIGTERM once and does not wait. A worker that ignored SIGTERM (none in this project does) would still be there afterwards; a second run would then find its entry already deleted. Kill such a pid by hand with `kill -9 <pid>`.
- The `multiprocessing` check is defensive, not a proof: a recycled pid that landed on another project's spawn worker would pass it. The window is small (a pid has to be reused and land on a worker between the crash and the cleanup), and the alternative, killing nothing, would leave real orphans.
- Only empty traceback files are removed, and only for the entries it deletes. After a stall the non-empty `worker_<pid>.txt` files stay beside the `stall_*.txt` report that already quotes them; delete those by hand when they are no longer wanted.
- A launcher whose pid was itself recycled by an unrelated process reads as alive, and its entry is left in place with its workers. Delete the file by hand once you have checked the pids.
