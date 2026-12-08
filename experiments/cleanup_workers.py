"""cleanup_workers.py - terminate the worker processes a dead launcher left behind, and nothing else.

Every pool `run_jobs` (training/common.py) opens records its worker pids in results/.workers/<parent pid>.json
and removes the file on a clean shutdown. A launcher killed by SIGKILL, or one that died before 0.12.1 added the
parent-death watcher to every worker, leaves the file and sometimes the workers. This script reads the folder
and, for every file whose parent pid no longer exists, terminates the recorded worker pids that are still alive
and whose command line still says `multiprocessing` (a pid number can be reused by an unrelated process after
the worker is gone; one that no longer looks like a worker is left alone), removes the empty traceback files those
workers left under results/diagnostics/, then deletes the file. It prints every decision. It never looks at any process it did not find in the registry.

Killing by name (`pkill -f python`, `killall Python`, `pkill -f multiprocessing.spawn`) is forbidden in this
project: it takes down every other Python program on the machine, including other training runs, the dashboard
and unrelated projects. Clean up with this script, or by pid.

    python experiments/cleanup_workers.py            # reads results/.workers/ under the current folder
"""

# The registry entries are JSON.
import json

# Probing a pid (signal 0) and terminating one (SIGTERM).
import os
import signal

# `ps`, for the command line of a pid.
import subprocess

# The registry folder.
from pathlib import Path

# Where `run_jobs` writes its entries, relative to the folder the launcher ran from.
REGISTRY = Path("results") / ".workers"

# Where every worker keeps its traceback file (`_worker_setup` in training/common.py).
DIAGNOSTICS = Path("results") / "diagnostics"


def alive(pid: int) -> bool:
    """Whether a process with this pid exists (signal 0 probes without sending anything)."""
    # Ask the kernel; the answer is in which error, if any, comes back.
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        # No such process.
        return False
    except PermissionError:
        # Exists, but belongs to another user: alive.
        return True
    # No error: alive and ours.
    return True


def command_line(pid: int) -> str:
    """The command line of a running process, from `ps`; empty when it is gone."""
    # `command=` prints the command column without a header line.
    return subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()


def main() -> None:
    """Terminate the orphaned workers of every dead launcher in the registry, and remove their entries."""
    # Every entry, in name order; none when the folder was never made.
    files = sorted(REGISTRY.glob("*.json")) if REGISTRY.exists() else []
    # Nothing recorded: say so and stop.
    if not files:
        print(f"nothing to do: no entries under {REGISTRY}")
        return
    # One launcher per file.
    for file in files:
        # The launcher pid and its worker pids, as `_record_workers` wrote them.
        entry = json.loads(file.read_text())
        parent = entry["parent"]
        # A running launcher owns its workers; leave both alone.
        if alive(parent):
            print(f"{file.name}: launcher {parent} is running, left alone")
            continue
        # Dead launcher: look at each worker it recorded.
        print(f"{file.name}: launcher {parent} is dead")
        for pid in entry["workers"]:
            # Already gone (the parent-death watcher did its job): nothing to do.
            if not alive(pid):
                print(f"  worker {pid}: already gone")
                continue
            # The pid may have been reused by something that is not a worker: never touch such a process.
            command = command_line(pid)
            if "multiprocessing" not in command:
                print(f"  pid {pid}: not a worker any more ({command[:60]}), left alone")
                continue
            # A real orphaned worker: ask it to stop.
            os.kill(pid, signal.SIGTERM)
            print(f"  worker {pid}: terminated")
        # A worker that left through the parent-death watcher skipped `atexit`, so its empty traceback file stayed
        # behind; take it with the entry. A file with a traceback in it is kept for the reader.
        for pid in entry["workers"]:
            trace = DIAGNOSTICS / f"worker_{pid}.txt"
            if trace.exists() and trace.stat().st_size == 0:
                trace.unlink()
                print(f"  {trace}: empty traceback file removed")
        # The entry has been dealt with, whatever was found.
        file.unlink()
        print(f"{file.name}: removed")


# Run as a script.
if __name__ == "__main__":
    main()
