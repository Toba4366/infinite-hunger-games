"""tests/test_worker_pool.py - the persistent worker pool every batch of games is played through.

Until 0.12.0 every batch of games started a fresh six-process pool, twice per training iteration, and each start
cost about 1.9 seconds. `run_jobs` in training/common.py keeps one pool per worker count for the life of the
process. These tests check what that pool promises: results in job order, the same results whatever the worker
count, one pool reused across calls, a dead worker retried exactly once, an ordinary error not retried at all,
no stale policy held in a worker, and a harmless shutdown.
"""

# Process ids and the hard exit that kills a worker.
import os

# The sleeps that make later jobs finish first.
import time

# The error a dead worker raises.
from concurrent.futures.process import BrokenProcessPool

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
