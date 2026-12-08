# `test_worker_pool.py`

**Source:** [tests/test_worker_pool.py](../../tests/test_worker_pool.py)
**Tests:** [../training/common.md](../training/common.md) (`run_jobs`, `shutdown_pools`, `StalledBatch`, the `_POOLS` table, `_pool`, `_processes`, `RESULTS_DIR`); [../experiments/cleanup_workers.md](../experiments/cleanup_workers.md)

## Purpose

Until 0.12.0 every batch of games opened a fresh `ProcessPoolExecutor`, twice per training iteration, at about 1.5 to 1.9 seconds a time. `run_jobs` in `training/common.py` replaces that with one persistent pool per worker count. A pool that lives for a whole run has to make promises a throwaway pool never had to: results in job order, the same results whatever the worker count, no policy left behind in a worker from an earlier batch, a sensible answer when a worker dies, and a clean shutdown. 0.12.1 added the reliability rules a long-lived pool needs in practice: a stalled batch is reported, retried once and then raised; an ordinary error cancels the jobs still queued; two threads get one pool; a dead launcher's workers exit on their own; a shutdown with a hung job is bounded, on an explicit call and when the interpreter exits; a thread discards only the pool it used; and `experiments/cleanup_workers.py` removes stale registry entries without touching anything else. These tests check each promise, on trivial jobs where the property is about the pool and on real `play_rl_episode` games where it is about the simulation.

## Concepts you need

**A job.** One tuple with everything a game needs: the config, the scenario, the genome or `LearnerSpec`, the learner slots, the seed and two flags. A worker rebuilds the brain from the tuple every time, so it holds nothing between jobs.

**`BrokenProcessPool`.** The exception `concurrent.futures` raises when a worker process dies instead of returning. The pool is unusable after that. `run_jobs` discards it and retries the whole batch once on a fresh pool; a second death raises.

**A stall.** No job finishing for `stall_seconds` (600 by default, 2 in the test). `run_jobs` writes `results/diagnostics/stall_<timestamp>.txt`, kills the pool's workers, retries once on a fresh pool, and raises `StalledBatch` (a `RuntimeError`) the second time. The test points `common.RESULTS_DIR` at `tmp_path` so the report and the workers' traceback files land in the test folder.

**Marker files.** A job runs in another process, so a Python counter in the test cannot see it. The crashing, failing, stalling and slow jobs append one line to a file under `tmp_path` every time they run; counting the lines afterwards counts the attempts.

**Pid polling.** `os.kill(pid, 0)` asks whether a process exists without signalling it (`ProcessLookupError` means gone). `wait_until_dead` polls a pid list ten times a second up to a deadline; the tests use it to show workers really died rather than trusting the executor's word.

**`spawn`.** On macOS a new worker is a fresh interpreter that imports the test module by name to find the job function. That is why every job function here is a top-level function of the module, not a lambda or a closure, and why the child launcher script guards its body with `if __name__ == "__main__"`: every worker re-imports the script as `__mp_main__`.

**Running it.** `MPLBACKEND=Agg python -m pytest tests/test_worker_pool.py -q`. About 46 seconds for the eighteen tests (one run: 46.2 s), most of it pool spawns and the deliberate waits: two 2-second stall windows in each of the two stall tests, a 2-second settle after the cancellation, a 1-second shutdown bound, and the ten-second default shutdown wait the exit test lets the child spend (11.6 s, the slowest test).

## Walkthrough

### `test_results_keep_job_order_and_progress_counts_up()`

`sleepy(index)` sleeps `0.02 * (5 - index)` seconds, so on three workers the last job finishes first. `run_jobs` still returns `[0, 1, 2, 3, 4, 5]`, and the progress callback saw `(1, 6)` to `(6, 6)` in order. The same two checks hold on the sequential path (`workers=1`), and a single job never goes to a pool.

### `test_real_episodes_are_identical_for_one_two_and_four_workers()`

Four seeded games of one learner on `TINY` (a 40 by 40 arena, one day, an 8-unit hidden layer), played with 1, 2 and 4 workers. `canonical` turns each result into comparable Python values (who won, every learner's action indices, rewards and perception vectors, the outcomes), and the three runs are equal, element for element. The games are not empty: every trajectory has at least one step. This is the reproducibility guarantee: scheduling never reaches the simulation.

### `test_pool_is_reused_and_each_worker_count_gets_its_own()`

After `shutdown_pools()`, two calls with two workers leave one pool in `common._POOLS` with the same `id` after both calls. A call with three workers adds a second, different pool.

### `test_two_hundred_batches_keep_one_pool_and_the_same_workers()`

200 batches of six `pid_job` jobs on a two-worker pool. The pool count stays one and at most two distinct process ids appear across all 1200 jobs, so the same two workers served the whole run. (The RSS numbers in [common.md](../training/common.md) were measured with the same loop in a script, not asserted here, because memory readings differ between machines.)

### `test_a_dead_worker_is_retried_once_then_raised(tmp_path)`

`crash` writes a marker line and calls `os._exit(1)` for job 0. `run_jobs` raises `BrokenProcessPool` with "batch of 4 jobs" in the message, the marker file has exactly two lines (one attempt, one retry), the broken pool is gone from the table, and a following call on two workers works on a fresh pool. Because the exception is raised, no partial results reach the caller.

### `test_a_worker_killed_while_idle_is_replaced_on_the_next_batch()`

A fresh two-worker pool runs one batch, so both workers are up and idle. The test reads their pids from the executor's table, sends `SIGKILL` to the first, waits for it to be gone and sleeps one second so the executor marks the pool broken. The next `run_jobs` on two workers then has its first `submit` raise `BrokenProcessPool`, before any job runs. The test checks the batch still returns four pids, none of them the dead one, and that `common._POOLS[2]` is a new object. This is the case the 0.12.1 review found: before the fix the submissions sat outside the `try`, the exception reached the caller with no retry, and the broken pool stayed in the table for every later call.

### `test_an_ordinary_error_propagates_without_a_retry(tmp_path)`

`boom` writes a marker line and raises `ValueError` for job 0. The same `ValueError` reaches the caller, the marker file has one line, and the pool is still in the table, healthy.

### `test_a_policy_change_between_batches_reaches_the_workers()`

Two batches on the same two-worker pool, the same seed, greedy play, two different random genomes. The learner's action sequence differs between the batches (the second genome is what the workers played), and within a batch the two identical jobs give identical results.

### `test_shutdown_twice_is_harmless_and_a_later_call_recreates_a_pool()`

`shutdown_pools()` twice leaves an empty table and raises nothing. A `run_jobs` call afterwards works and leaves one pool, which the test shuts down again so nothing is left for the next test file.

### `test_a_stalled_batch_is_reported_retried_once_then_raised(tmp_path, monkeypatch)`

`stall` writes a marker line and sleeps 30 s for job 0; the other three return at once. With `stall_seconds=2`, `run_jobs` raises `StalledBatch` (checked to be a `RuntimeError`) with "stalled twice; see" and the report path in its message, in well under 20 s. The marker file has two lines (one attempt, one retry). The reports under `tmp_path/diagnostics/stall_*.txt` (one or two files, depending on whether both stalls fell in the same second) together say `stuck job indices: [0]` twice and contain `in stall`: the worker's traceback, dumped by `faulthandler` on the parent's SIGUSR1, shows it inside the test's own job function. The four worker pids named in the reports are all dead within five seconds, the two-worker pool is gone from the table, and a fresh two-worker call works.

### `test_an_ordinary_error_cancels_the_queued_jobs(tmp_path)`

Twelve jobs on two workers: `boom_or_sleep` raises `ValueError` at once for job 0 and makes every other job sleep 0.3 s and then write a marker line. The `ValueError` reaches the caller. After a 2-second settle, fewer than eight of the eleven slow jobs wrote a line: the ones the executor had already handed out (two workers plus a queue of one) finished, the rest were cancelled. The pool is still usable afterwards.

### `test_eight_threads_asking_for_a_six_worker_pool_share_one()`

Eight threads call `common._pool(6)` at once and append what they got to a list. All eight entries are the same object and the table holds exactly `[6]`. Without the lock a second thread could find the table empty and start a second six-worker pool. The pool is shut down at the end.

### `test_a_launcher_that_dies_leaves_no_workers_behind(tmp_path)`

`CHILD` is a small launcher script written to `tmp_path`: it imports `training.common` from the repo, runs four `abs` jobs on two workers, prints its pid and calls `os._exit(1)`, which skips `atexit` and so skips `shutdown_pools`, like a launcher killed by SIGKILL. The test runs it with `cwd=tmp_path`, so its registry lands in `tmp_path/results/.workers/<pid>.json`, reads the two worker pids from that file, and polls them: both are gone within three seconds, because the parent-death watcher in each worker saw the parent disappear. This test found the one real defect in the first draft: the second worker was often still importing the package when the launcher died, so reading `os.getppid()` in the worker gave the pid it had been reparented to; the parent's pid is now passed through `initargs`.

### `test_shutdown_with_a_hung_job_returns_within_its_bound()`

A fresh two-worker pool gets two `hang` jobs (30 s sleeps) submitted directly, so both workers are busy. `shutdown_pools(wait_seconds=1)` returns in under five seconds, both worker pids are dead within three, the table is empty, and a second `shutdown_pools` is harmless.

### `test_a_normal_exit_with_a_hung_job_is_bounded_by_the_shutdown_wait(tmp_path)`

`HUNG_EXIT` is a child launcher that opens a two-worker pool, submits two 30 s `hang` jobs directly, prints its pid and its worker pids, and calls `sys.exit(0)`: a normal exit, the path the 0.12.0 report complained about. The test times the child and requires it gone in under 16 seconds (interpreter start, one second of settling, and the ten-second default `wait_seconds` of `shutdown_pools`), then polls the worker pids dead and checks the registry folder is empty. With the hook moved back to `atexit.register` the same child took 32 seconds and with the threading hook 11 seconds (one run each, the lane's scratch probe), because `concurrent.futures` joins its manager thread, and so waits for the jobs, before any `atexit` handler runs; `shutdown_pools` is registered through `threading._register_atexit` so it runs before that join.

### `test_discarding_a_stale_pool_leaves_the_current_one_alone()`

A two-worker pool runs a batch and is discarded by `_discard(2, stale, wait_seconds=1)`; `_pool(2)` then makes a fresh one. Discarding the stale pool a second time must not touch the fresh one: `_POOLS[2]` is still the fresh pool afterwards and a batch runs on it. This is the direct test of the identity check in `_discard`, which pops the table entry only while it is the pool being discarded.

### `test_a_stall_on_one_thread_does_not_discard_the_other_threads_pool(tmp_path, monkeypatch)`

Thread A runs the `stall` batch with `stall_seconds=2` on a two-worker pool while this thread (B) runs four-job `sleepy` batches on the same pool for as long as A is alive, then one more. `_stall_report` is wrapped to record, at each of A's two stalls, whether the stalled pool was still the table's entry. The assertions: A got `StalledBatch` (not `BrokenProcessPool` or a cancelled future caused by B's cleanup) and its job ran twice; both recordings are `True`, so B never popped A's pool; every batch B completed came back as `[0, 1, 2, 3]` and B completed at least two; and any batch of B's that A's cleanup killed failed in one of the documented ways (`BrokenProcessPool`, `CancelledError` or the executor's `RuntimeError`), never with `StalledBatch`. Before the identity check B's `BrokenProcessPool` cleanup could pop A's fresh retry pool, and A's one retry would run on a pool being shut down. Four runs: 7.9, 8.2, 8.4 and 8.1 s.

### `test_cleanup_workers_removes_a_stale_entry_and_touches_nothing_else(tmp_path)`

A registry under `tmp_path/results/.workers/` with two entries: `dead_launcher.json`, whose launcher pid is 99,999,999 (no such process) and whose workers are the test's own pid and 99,999,998; and a live one whose launcher is the test process itself. Beside it, under `tmp_path/results/diagnostics/`, two traceback files for those two workers: `worker_99999998.txt` empty, and `worker_<test pid>.txt` holding a line of text. `cleanup_workers.py` runs with `cwd=tmp_path` and exits 0. Its output says the test's pid is `not a worker any more` (its command line is pytest, not `multiprocessing`), 99999998 is `already gone`, the empty traceback file was removed, and the live launcher `is running, left alone`. The stale file and the empty traceback file are deleted; the live entry and the traceback that had content are kept. A second run on the emptied folder prints `nothing to do`. Nothing was signalled: the test is still running to make the assertions.

## Gotchas

- The job functions must stay at module level. Moving one inside a test function makes it unpicklable and every parallel test fails with a `PicklingError` from inside `concurrent.futures`.
- The crash and stall tests leave the two-worker pool discarded. Tests that follow make a new one; that is by design, and it is why those tests check `2 not in common._POOLS` rather than the pool's `id`.
- The identical-results test compares `indices`, `rewards`, `vectors` and `outcomes` but not the telemetry summary, which is derived from them.
- The stall test monkeypatches `common.RESULTS_DIR` and calls `shutdown_pools()` first, because the workers' traceback path is fixed when a pool is made; an existing two-worker pool would write its files under the real `results/diagnostics/`.
- The idle-kill test sleeps one second after the kill so the executor's management thread has marked the pool broken before the next `submit`. Without the sleep the submit can succeed and the death surfaces from `result()` instead; `run_jobs` handles both the same way, but the test is about the `submit` path.
- The two-thread stall test records B's failed batches rather than forbidding them: A's cleanup kills B's in-flight jobs, which is the documented limitation of a shared pool. What the test forbids is a wrong result, a `StalledBatch` on B, or A losing its retry pool.
- The exit test depends on the default `wait_seconds` of `shutdown_pools` (10 s); shortening or lengthening that default moves the 16 s bound with it.
- The cancellation test's bound (`ran < 8` of 11) is loose on purpose: how many jobs the executor had already handed out when job 0 failed depends on timing. The claim is that not all of them ran, not an exact count.
