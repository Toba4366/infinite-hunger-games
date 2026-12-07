# `test_worker_pool.py`

**Source:** [tests/test_worker_pool.py](../../tests/test_worker_pool.py)
**Tests:** [../training/common.md](../training/common.md) (`run_jobs`, `shutdown_pools`, the `_POOLS` table)

## Purpose

Until 0.12.0 every batch of games opened a fresh `ProcessPoolExecutor`, twice per training iteration, at about 1.5 to 1.9 seconds a time. `run_jobs` in `training/common.py` replaces that with one persistent pool per worker count. A pool that lives for a whole run has to make promises a throwaway pool never had to: results in job order, the same results whatever the worker count, no policy left behind in a worker from an earlier batch, a sensible answer when a worker dies, and a clean shutdown. These tests check each promise, on trivial jobs where the property is about the pool and on real `play_rl_episode` games where it is about the simulation.

## Concepts you need

**A job.** One tuple with everything a game needs: the config, the scenario, the genome or `LearnerSpec`, the learner slots, the seed and two flags. A worker rebuilds the brain from the tuple every time, so it holds nothing between jobs.

**`BrokenProcessPool`.** The exception `concurrent.futures` raises when a worker process dies instead of returning. The pool is unusable after that. `run_jobs` discards it and retries the whole batch once on a fresh pool; a second death raises.

**Marker files.** A job runs in another process, so a Python counter in the test cannot see it. The crashing and failing jobs append one line to a file under `tmp_path` every time they run; counting the lines afterwards counts the attempts.

**`spawn`.** On macOS a new worker is a fresh interpreter that imports the test module by name to find the job function. That is why every job function here is a top-level function of the module, not a lambda or a closure.

**Running it.** `MPLBACKEND=Agg python -m pytest tests/test_worker_pool.py -q`. About 14 seconds, most of it starting pools (each test that needs a new worker count or a fresh pool after a crash pays one spawn of about a second).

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

### `test_an_ordinary_error_propagates_without_a_retry(tmp_path)`

`boom` writes a marker line and raises `ValueError` for job 0. The same `ValueError` reaches the caller, the marker file has one line, and the pool is still in the table, healthy.

### `test_a_policy_change_between_batches_reaches_the_workers()`

Two batches on the same two-worker pool, the same seed, greedy play, two different random genomes. The learner's action sequence differs between the batches (the second genome is what the workers played), and within a batch the two identical jobs give identical results.

### `test_shutdown_twice_is_harmless_and_a_later_call_recreates_a_pool()`

`shutdown_pools()` twice leaves an empty table and raises nothing. A `run_jobs` call afterwards works and leaves one pool, which the test shuts down again so nothing is left for the next test file.

## Gotchas

- The job functions must stay at module level. Moving one inside a test function makes it unpicklable and every parallel test fails with a `PicklingError` from inside `concurrent.futures`.
- The crash test leaves the two-worker pool discarded. Tests that follow make a new one; that is by design, and it is why the test checks `2 not in common._POOLS` rather than the pool's `id`.
- The identical-results test compares `indices`, `rewards`, `vectors` and `outcomes` but not the telemetry summary, which is derived from them.
