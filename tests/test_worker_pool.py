"""tests/test_worker_pool.py - the persistent worker pool every batch of games is played through.

Until 0.12.0 every batch of games started a fresh six-process pool, twice per training iteration, and each start
cost about 1.9 seconds. `run_jobs` in training/common.py keeps one pool per worker count for the life of the
process. These tests check what that pool promises: results in job order, the same results whatever the worker
count, one pool reused across calls, a dead worker retried exactly once, an ordinary error not retried at all,
no stale policy held in a worker, and a harmless shutdown. 0.12.1 added the reliability rules, each with a
test here: a stalled batch is reported, retried once and then raised; an ordinary error cancels the queued
jobs; threads share one pool; a dead launcher's workers exit on their own; shutdown is bounded with a hung
job, on an explicit call and on the interpreter-exit path; a thread discards only the pool it used; and
experiments/cleanup_workers.py removes stale registry entries without touching anything else.
"""

# The worker registry entries.
import json

# Process ids, the hard exit that kills a worker, and the signal that kills one from outside.
import os
import signal

# Child launchers and the cleanup script, run as separate processes.
import subprocess
import sys

# Threads asking for the same pool at once.
import threading

# The sleeps that make later jobs finish first.
import time

# The error a dead worker raises, and the one a future cancelled by another thread's cleanup raises.
from concurrent.futures import CancelledError
from concurrent.futures.process import BrokenProcessPool

# The repo root, for the child launcher and the cleanup script.
from pathlib import Path

# Random genomes.
import numpy as np

# The test framework.
import pytest

# The network that makes the genomes.
from hunger_games.brain.neural import NeuralBrain

# A tiny game.
from hunger_games.config import NeuralConfig, SimulationConfig

# The module under test, imported whole so the pool table can be inspected.
from hunger_games.training import common
from hunger_games.training.common import run_jobs, shutdown_pools

# The real episode job every trainer dispatches.
from hunger_games.training.reinforce import _run_episode_job

# A small arena and one day, so a game takes well under a second.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def sleepy(index: int) -> int:
    """Sleep longer for smaller indices, so a pool that returned results as they finished would reverse them."""
    # The last job finishes first.
    time.sleep(0.02 * (5 - index))
    return index


def pid_job(_: int) -> int:
    """Which worker process ran the job."""
    # The process id.
    return os.getpid()


def crash(args: tuple) -> int:
    """Job 0 writes a marker line and kills its worker outright; the others return their index."""
    # Unpack.
    path, index = args
    # The crashing job leaves one line per attempt behind before it dies.
    if index == 0:
        with open(path, "a") as handle:
            handle.write("ran\n")
        os._exit(1)
    return index


def boom(args: tuple) -> int:
    """Job 0 writes a marker line and raises an ordinary error; the others return their index."""
    # Unpack.
    path, index = args
    # The failing job leaves one line per attempt behind before it raises.
    if index == 0:
        with open(path, "a") as handle:
            handle.write("ran\n")
        raise ValueError("job 0 failed on purpose")
    return index


def genome(seed: int) -> np.ndarray:
    """A random genome for the tiny network."""
    # Fresh weights.
    return NeuralBrain(chaos=0.0, config=TINY.neural, rng=np.random.default_rng(seed)).genome()


def canonical(result: dict) -> tuple:
    """The parts of an episode result that can be compared with ==: who won, every trajectory and every outcome."""
    # Arrays become lists.
    trajectories = {
        pid: (result["indices"][pid].tolist(), result["rewards"][pid].tolist(), result["vectors"][pid].tolist())
        for pid in result["indices"]
    }
    return result["learner_won"], trajectories, result["outcomes"]


def test_results_keep_job_order_and_progress_counts_up():
    """Six jobs that finish in reverse order still come back in job order, with progress 1..6 in both paths."""
    # Parallel.
    seen = []
    assert run_jobs(sleepy, list(range(6)), 3, lambda done, total: seen.append((done, total))) == list(range(6))
    assert seen == [(i, 6) for i in range(1, 7)]
    # Sequential (one worker).
    seen = []
    assert run_jobs(sleepy, list(range(6)), 1, lambda done, total: seen.append((done, total))) == list(range(6))
    assert seen == [(i, 6) for i in range(1, 7)]
    # A single job never goes to the pool.
    assert run_jobs(sleepy, [5], 4) == [5]


def test_real_episodes_are_identical_for_one_two_and_four_workers():
    """The same seeded games give bit-identical trajectories whatever the worker count."""
    # Four seeded games of one learner.
    jobs = [(TINY, None, genome(1), [0], 100 + i, False, False) for i in range(4)]
    # One run per worker count.
    runs = [[canonical(r) for r in run_jobs(_run_episode_job, jobs, workers)] for workers in (1, 2, 4)]
    # All equal.
    assert runs[0] == runs[1] == runs[2]
    # And not trivially so: a game produced steps.
    assert all(len(trajectories[0][0]) > 0 for _, trajectories, _ in runs[0])


def test_pool_is_reused_and_each_worker_count_gets_its_own():
    """Two calls with two workers share one pool object; three workers make a second pool."""
    # A clean slate.
    shutdown_pools()
    # Two calls, one pool.
    run_jobs(pid_job, list(range(4)), 2)
    first = id(common._POOLS[2])
    run_jobs(pid_job, list(range(4)), 2)
    assert id(common._POOLS[2]) == first
    assert len(common._POOLS) == 1
    # A different count, a second pool.
    run_jobs(pid_job, list(range(4)), 3)
    assert len(common._POOLS) == 2
    assert id(common._POOLS[3]) != first


def test_two_hundred_batches_keep_one_pool_and_the_same_workers():
    """Over 200 small batches the pool count stays one and the jobs run in the same two worker processes."""
    # A clean slate.
    shutdown_pools()
    # Every pid seen.
    pids = set()
    for _ in range(200):
        pids.update(run_jobs(pid_job, list(range(6)), 2))
    # One pool, at most two workers for the whole run.
    assert len(common._POOLS) == 1
    assert len(pids) <= 2


def test_a_dead_worker_is_retried_once_then_raised(tmp_path):
    """A job that kills its worker runs exactly twice (one retry), then BrokenProcessPool reaches the caller."""
    # The marker file the crashing job appends to.
    marker = tmp_path / "attempts.txt"
    # Nothing comes back: no partial results.
    with pytest.raises(BrokenProcessPool, match="batch of 4 jobs"):
        run_jobs(crash, [(str(marker), i) for i in range(4)], 2)
    # Two attempts.
    assert marker.read_text().count("ran") == 2
    # The broken pool is gone, and the next call makes a fresh one that works.
    assert 2 not in common._POOLS
    assert run_jobs(pid_job, list(range(4)), 2) != []


def test_a_worker_killed_while_idle_is_replaced_on_the_next_batch():
    """Kill one idle worker between batches: the next batch still returns its results, on a fresh pool."""
    # A fresh two-worker pool that has run a batch, so both workers are up and idle.
    shutdown_pools()
    assert run_jobs(pid_job, list(range(4)), 2) != []
    first = common._POOLS[2]
    pids = [process.pid for process in common._processes(first)]
    assert len(pids) == 2
    # Kill one worker outright and give the executor a moment to notice (it then marks the pool broken, so the
    # next `submit` raises BrokenProcessPool before any job runs).
    os.kill(pids[0], signal.SIGKILL)
    assert wait_until_dead([pids[0]], 3)
    time.sleep(1)
    # The next batch comes back right, from a new pool whose workers are not the dead one.
    results = run_jobs(pid_job, list(range(4)), 2)
    assert len(results) == 4 and pids[0] not in results
    assert common._POOLS[2] is not first


def test_an_ordinary_error_propagates_without_a_retry(tmp_path):
    """A ValueError inside a job reaches the caller unchanged, and the job ran once."""
    # The marker file the failing job appends to.
    marker = tmp_path / "attempts.txt"
    # The error, unchanged.
    with pytest.raises(ValueError, match="on purpose"):
        run_jobs(boom, [(str(marker), i) for i in range(4)], 2)
    # One attempt.
    assert marker.read_text().count("ran") == 1
    # The pool is still healthy.
    assert 2 in common._POOLS


def test_a_policy_change_between_batches_reaches_the_workers():
    """Two genomes played on the same seed through the same pool give different action sequences."""
    # The same two games with two different genomes, greedy so the genome alone decides.
    first = run_jobs(_run_episode_job, [(TINY, None, genome(1), [0], 7, True, False)] * 2, 2)
    second = run_jobs(_run_episode_job, [(TINY, None, genome(2), [0], 7, True, False)] * 2, 2)
    # The second batch reflects the second genome.
    assert first[0]["indices"][0].tolist() != second[0]["indices"][0].tolist()
    # Within a batch the same job gives the same answer.
    assert canonical(first[0]) == canonical(first[1])


def test_shutdown_twice_is_harmless_and_a_later_call_recreates_a_pool():
    """shutdown_pools() twice in a row does nothing wrong; run_jobs afterwards starts afresh."""
    # Twice.
    shutdown_pools()
    shutdown_pools()
    assert common._POOLS == {}
    # Afresh.
    assert run_jobs(sleepy, list(range(6)), 2) == list(range(6))
    assert 2 in common._POOLS
    # Leave nothing behind for the next test file.
    shutdown_pools()


def stall(args: tuple) -> int:
    """Job 0 writes a marker line and then sleeps far longer than the stall window; the others return their index."""
    # Unpack.
    path, index = args
    # The stalling job leaves one line per attempt behind, then never answers.
    if index == 0:
        with open(path, "a") as handle:
            handle.write("ran\n")
        time.sleep(30)
    return index


def boom_or_sleep(args: tuple) -> int:
    """Job 0 raises at once; every other job sleeps briefly and then writes a marker line."""
    # Unpack.
    path, index = args
    # The error that should stop the batch.
    if index == 0:
        raise ValueError("job 0 failed on purpose")
    # A later job: slow enough that the queue is still full when job 0 fails.
    time.sleep(0.3)
    with open(path, "a") as handle:
        handle.write("ran\n")
    return index


def hang(index: int) -> int:
    """A job that outlives any shutdown bound a test would wait for."""
    # Half a minute.
    time.sleep(30)
    return index


def dead(pids: list) -> bool:
    """Whether every pid in the list is gone."""
    # Signal 0 probes without sending anything.
    for pid in pids:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            continue
        return False
    return True


def wait_until_dead(pids: list, seconds: float) -> bool:
    """Poll the pids for up to `seconds`; True as soon as all are gone."""
    # Ten times a second.
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if dead(pids):
            return True
        time.sleep(0.1)
    return dead(pids)


def test_a_stalled_batch_is_reported_retried_once_then_raised(tmp_path, monkeypatch):
    """Job 0 sleeps 30 s with a 2 s stall window: a diagnostics file names it, one retry, then StalledBatch."""
    # Diagnostics and the registry under the test folder, on a fresh pool so the workers' trace files land there too.
    monkeypatch.setattr(common, "RESULTS_DIR", tmp_path)
    shutdown_pools()
    marker = tmp_path / "attempts.txt"
    # The stall, twice, then the error naming the report.
    started = time.monotonic()
    with pytest.raises(common.StalledBatch, match="stalled twice; see") as caught:
        run_jobs(stall, [(str(marker), i) for i in range(4)], 2, stall_seconds=2)
    assert isinstance(caught.value, RuntimeError)
    # Two attempts, well under the 30 s the job wanted.
    assert marker.read_text().count("ran") == 2
    assert time.monotonic() - started < 20
    # The report names the stuck job and carries the worker's traceback, which is inside `stall`.
    reports = sorted((tmp_path / "diagnostics").glob("stall_*.txt"))
    text = "".join(report.read_text() for report in reports)
    assert 1 <= len(reports) <= 2
    assert text.count("stuck job indices: [0]") == 2
    assert "in stall" in text
    assert str(reports[-1]) in str(caught.value)
    # Both pools are gone, their workers dead, and the next call makes a fresh pool that works.
    assert 2 not in common._POOLS
    pids = [int(line.split()[2]) for line in text.splitlines() if line.startswith("--- worker")]
    assert len(pids) == 4 and wait_until_dead(pids, 5)
    assert run_jobs(pid_job, list(range(4)), 2) != []


def test_an_ordinary_error_cancels_the_queued_jobs(tmp_path):
    """A ValueError in job 0 of twelve reaches the caller, and the jobs still queued behind it never run."""
    # The marker file every slow job appends to.
    marker = tmp_path / "ran.txt"
    # The error, unchanged.
    with pytest.raises(ValueError, match="on purpose"):
        run_jobs(boom_or_sleep, [(str(marker), i) for i in range(12)], 2)
    # Let the jobs that were already in flight finish.
    time.sleep(2)
    # Two workers and a queue of one more: at most a handful of the eleven slow jobs ran, not all of them.
    ran = marker.read_text().count("ran") if marker.exists() else 0
    assert ran < 8
    # The pool is still healthy.
    assert run_jobs(pid_job, list(range(4)), 2) != []


def test_eight_threads_asking_for_a_six_worker_pool_share_one():
    """Eight threads calling `_pool(6)` at the same moment get the same pool object."""
    # A clean slate.
    shutdown_pools()
    pools = []
    # All eight at once.
    threads = [threading.Thread(target=lambda: pools.append(common._pool(6))) for _ in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    # One object, one table entry.
    assert len(pools) == 8 and len({id(pool) for pool in pools}) == 1
    assert list(common._POOLS) == [6]
    shutdown_pools()


# The launcher a child process runs: open a two-worker pool, then die the hard way, without any shutdown.
CHILD = """
import os, sys
sys.path.insert(0, {root!r})
from hunger_games.training import common
# The guard matters: with spawn, every worker re-imports this script as __mp_main__.
if __name__ == "__main__":
    common.run_jobs(abs, [-1, -2, -3, -4], 2)
    print(os.getpid(), flush=True)
    os._exit(1)
"""


def test_a_launcher_that_dies_leaves_no_workers_behind(tmp_path):
    """A child process opens a pool and os._exit(1)s: its recorded workers are gone within a few seconds."""
    # The child, run from the test folder so its registry lands there.
    script = tmp_path / "launcher.py"
    script.write_text(CHILD.format(root=str(Path(__file__).resolve().parent.parent)))
    result = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=60)
    assert result.returncode == 1 and result.stdout.strip(), result.stderr
    # The registry entry the child could not remove.
    entry = json.loads((tmp_path / "results" / ".workers" / f"{result.stdout.strip()}.json").read_text())
    assert len(entry["workers"]) == 2
    # The parent-death watcher in each worker exits it within about half a second of the parent going.
    assert wait_until_dead(entry["workers"], 3)


def test_shutdown_with_a_hung_job_returns_within_its_bound():
    """shutdown_pools(wait_seconds=1) with a 30 s job running comes back in a few seconds and kills the workers."""
    # A fresh two-worker pool with both workers busy for 30 s.
    shutdown_pools()
    pool = common._pool(2)
    for index in range(2):
        pool.submit(hang, index)
    pids = [process.pid for process in common._processes(pool)]
    assert len(pids) == 2
    # Bounded.
    started = time.monotonic()
    shutdown_pools(wait_seconds=1)
    assert time.monotonic() - started < 5
    # Dead, gone from the table, and a second call is harmless.
    assert wait_until_dead(pids, 3)
    assert common._POOLS == {}
    shutdown_pools(wait_seconds=1)


def test_cleanup_workers_removes_a_stale_entry_and_touches_nothing_else(tmp_path):
    """A dead launcher's entry and its empty traceback file go; a live entry, a non-worker pid and a real traceback stay."""
    registry = tmp_path / "results" / ".workers"
    registry.mkdir(parents=True)
    # The stale entry: an impossible launcher pid, with this test's own pid (alive, but not a worker) and an
    # impossible worker pid.
    stale = registry / "dead_launcher.json"
    stale.write_text(json.dumps({"parent": 99_999_999, "workers": [os.getpid(), 99_999_998]}))
    # The traceback files those two workers would have left: one empty, one with a traceback in it.
    diagnostics = tmp_path / "results" / "diagnostics"
    diagnostics.mkdir()
    (diagnostics / "worker_99999998.txt").write_text("")
    (diagnostics / f"worker_{os.getpid()}.txt").write_text("Fatal Python error\n")
    # A live launcher's entry.
    live = registry / f"{os.getpid()}.json"
    live.write_text(json.dumps({"parent": os.getpid(), "workers": [os.getpid()]}))
    # The script, from the test folder.
    script = Path(__file__).resolve().parent.parent / "experiments" / "cleanup_workers.py"
    result = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    # What it said and what it did.
    assert f"pid {os.getpid()}: not a worker any more" in result.stdout
    assert "worker 99999998: already gone" in result.stdout
    assert "is running, left alone" in result.stdout
    assert not stale.exists() and live.exists()
    # The empty traceback file went with the entry; the one holding a traceback stayed.
    assert "worker_99999998.txt: empty traceback file removed" in result.stdout
    assert not (diagnostics / "worker_99999998.txt").exists()
    assert (diagnostics / f"worker_{os.getpid()}.txt").exists()
    # Nothing to do on an empty folder either.
    live.unlink()
    result = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0 and "nothing to do" in result.stdout


# A launcher that opens a pool, leaves two 30 s jobs running, and exits normally: the exit hooks must bound the wait.
HUNG_EXIT = """
import os, sys, time
sys.path.insert(0, {root!r})
from hunger_games.training import common


def hang(index):
    time.sleep(30)
    return index


# The guard matters: with spawn, every worker re-imports this script as __mp_main__.
if __name__ == "__main__":
    pool = common._pool(2)
    for index in range(2):
        pool.submit(hang, index)
    time.sleep(1)
    print(os.getpid(), *[process.pid for process in common._processes(pool)], flush=True)
    sys.exit(0)
"""


def test_a_normal_exit_with_a_hung_job_is_bounded_by_the_shutdown_wait(tmp_path):
    """A child that leaves two 30 s jobs running and calls sys.exit(0) is gone within wait_seconds (10) plus a margin."""
    # The child, run from the test folder so its registry lands there.
    script = tmp_path / "launcher.py"
    script.write_text(HUNG_EXIT.format(root=str(Path(__file__).resolve().parent.parent)))
    started = time.monotonic()
    result = subprocess.run([sys.executable, str(script)], cwd=tmp_path, capture_output=True, text=True, timeout=60)
    elapsed = time.monotonic() - started
    assert result.returncode == 0 and result.stdout.strip(), result.stderr
    # Interpreter start, one second of settling, and `shutdown_pools` giving the jobs its default ten seconds: an
    # `atexit` handler would have waited the full 30 s for the jobs, because concurrent.futures joins its threads first.
    assert elapsed < 16, f"the child took {elapsed:.1f} s to exit"
    # Its workers were terminated, and the clean shutdown removed the registry entry.
    pids = [int(word) for word in result.stdout.split()[1:]]
    assert len(pids) == 2 and wait_until_dead(pids, 3)
    assert not (tmp_path / "results" / ".workers").exists() or not list((tmp_path / "results" / ".workers").iterdir())


def test_discarding_a_stale_pool_leaves_the_current_one_alone():
    """`_discard` of a pool that is no longer the table's entry closes that pool and keeps the current one."""
    # A pool, discarded, and a fresh one in its place.
    shutdown_pools()
    stale = common._pool(2)
    assert run_jobs(pid_job, list(range(4)), 2) != []
    common._discard(2, stale, wait_seconds=1)
    current = common._pool(2)
    assert current is not stale
    # Discarding the stale pool again does not touch the current one.
    common._discard(2, stale, wait_seconds=1)
    assert common._POOLS[2] is current
    assert run_jobs(pid_job, list(range(4)), 2) != []
    assert common._POOLS[2] is current
    shutdown_pools()


def test_a_stall_on_one_thread_does_not_discard_the_other_threads_pool(tmp_path, monkeypatch):
    """Thread A stalls twice on a shared two-worker pool; thread B keeps getting right answers and A's retry pool is its own."""
    # Diagnostics under the test folder, on a fresh pool.
    monkeypatch.setattr(common, "RESULTS_DIR", tmp_path)
    shutdown_pools()
    # At every stall report, whether the stalled pool is still the table's entry (the other thread did not pop it).
    in_table = []
    real_report = common._stall_report

    def report(pool, futures, workers):
        in_table.append(common._POOLS.get(workers) is pool)
        return real_report(pool, futures, workers)

    monkeypatch.setattr(common, "_stall_report", report)
    # Thread A: the stalling batch, its outcome kept for the assertions.
    marker = tmp_path / "attempts.txt"
    outcome = {}

    def staller():
        try:
            run_jobs(stall, [(str(marker), i) for i in range(4)], 2, stall_seconds=2)
        except Exception as error:
            outcome["error"] = error

    thread = threading.Thread(target=staller)
    thread.start()
    # Thread B (this one): short batches on the same pool for as long as A runs, then one more.
    successes, failures = [], []
    while thread.is_alive():
        try:
            successes.append(run_jobs(sleepy, list(range(4)), 2))
        except Exception as error:
            failures.append(error)
    thread.join()
    successes.append(run_jobs(sleepy, list(range(4)), 2))
    # A stalled twice and got StalledBatch, not a broken pool or a cancelled future from B's cleanup.
    assert isinstance(outcome.get("error"), common.StalledBatch), outcome
    assert marker.read_text().count("ran") == 2
    # Both of A's attempts stalled on a pool that was still in the table: B never popped A's pool.
    assert in_table == [True, True]
    # Every batch B completed is right, and B kept completing batches while A was failing.
    assert len(successes) >= 2 and all(result == list(range(4)) for result in successes)
    # A batch of B's that A's cleanup killed fails one of the documented ways; nothing else.
    assert all(isinstance(error, (BrokenProcessPool, CancelledError, RuntimeError)) for error in failures), failures
    assert not any(isinstance(error, common.StalledBatch) for error in failures)
    shutdown_pools()
