"""Run an experiment manifest: a queue of `run_comparison.py` cells with a ledger, a watchdog and a progress report.

    python3 experiments/orchestrate.py experiments/manifests/exp6_pilot.yaml --dry-run
    python3 experiments/orchestrate.py experiments/manifests/exp6_pilot.yaml
    python3 experiments/orchestrate.py experiments/manifests/exp6_pilot.yaml --status

The manifest format is `hunger_games/research/manifest.py`. This script expands it into cells, skips the ones whose
results folder is already complete, runs the rest as subprocesses (each in its own process group, its output in
`results/<cell>.log`), kills a cell that runs past the budget's `max_hours_per_cell` or whose log has been silent for
`progress_timeout` seconds (after asking its process group for a stack dump), retries a failed or stalled cell once
when the manifest's retry policy allows, stops the queue when the runner refuses for lack of disk, and
writes everything it knows to `results/<manifest>.ledger.json` after every event, so Ctrl-C and a rerun resume where
it stopped. One machine, subprocesses; nothing distributed.
"""

# Flags.
import argparse

# Timestamps in the ledger.
import datetime

# File fingerprints for the ledger.
import hashlib

# The ledger is JSON.
import json

# Process groups and CPU counts.
import os

# Hardware description.
import platform

# Results folders are matched by a name and a timestamp.
import re

# Splitting and joining command lines the way a shell does.
import shlex

# Free disk space for the budget's min_free_gb check.
import shutil

# Signals: the watchdog and Ctrl-C terminate process groups.
import signal

# The cells are subprocesses.
import subprocess

# The project root goes on the import path.
import sys

# Polling and the watchdog clock.
import time

# Paths.
from pathlib import Path

# Memory size for the hardware record.
import psutil

# The repository root (this file is experiments/orchestrate.py).
REPO = Path(__file__).resolve().parents[1]
# Importable from any working directory.
sys.path.insert(0, str(REPO))

# Whether another process is writing a run folder.
from hunger_games.research.artifacts import folder_is_locked

# The manifest loader and its cost estimate.
from hunger_games.research.manifest import RETRY_ONCE, Cell, Manifest, estimate_hours, load_manifest

# The thermal reader and the order of the states.
from hunger_games.research.thermal import UNAVAILABLE, read_state, severity

# The owner's cooldown policy of 2026-12-27: a manifest may ask for a shorter cooldown (30 s for short engineering
# benchmarks), but only while the thermal state can be read. When it cannot, at least this many seconds must pass
# between the end of one cell and the start of the next.
CONSERVATIVE_COOLDOWN_SECONDS = 210.0

# The runner's exit code after a suspend request (checkpoint written; try again later).
from hunger_games.training.checkpoint import (
    EXIT_FOLDER_LOCKED,
    EXIT_SUSPENDED,
    FRESH_RESTART_ENV,
    MANIFEST_ENV,
    RESUME_REFUSED,
    # The words a runner prints when its thread count is wrong.
    THREAD_REFUSAL,
    numerics,
)

# The command every cell runs, before its own arguments (the launchers use the same words).
DEFAULT_RUNNER = "python3 -u experiments/run_comparison.py"
# How often the queue looks at its running cells.
POLL_SECONDS = 0.2
# Seconds between SIGTERM and SIGKILL when a process group must go, and between SIGUSR1 and SIGTERM for a stall.
GRACE_SECONDS = 5.0
# How often the progress watchdog compares a cell's log modification time with the clock.
PROGRESS_POLL_SECONDS = 60.0
# Consecutive nominal readings, one recheck apart, that end a thermal hold.
STABLE_READINGS = 2
# The exit code when the queue paused because the machine stayed too hot (3 is the disk refusal).
EXIT_THERMAL = 4
# The ledger's class and reason for a cell another process is still writing: not a failure, never retried.
BUSY = "busy"
# Under retry.policy once_from_scratch: the class of a cell that used its retry and still has no result.
MISSING = "missing"
FOLDER_LOCKED = "folder locked"
# The classifications of a cell a critical thermal state interrupted (TD-080): it checkpointed and exited, or it was
# terminated after the grace period. Kept apart from completed, failed, stalled, refused, blocked and interrupted.
THERMAL_CLASSES = ("thermal_suspended", "thermal_terminated")
# A results folder is `<name>_YYYYmmdd_HHMMSS` (research/experiments.py's make_run_dir).
STAMP = re.compile(r"_\d{8}_\d{6}")
# The files whose presence means a run is complete: the runner's marker, or the two files it has always written.
MARKER = "complete.json"
RESULT_FILES = ("results.csv", "summary.json")
# The runner's own message when it refuses for lack of disk (run_comparison.py main).
DISK_REFUSAL = "free on the disk holding"


def now() -> str:
    """The current local time as an ISO string, to the second."""
    # One format everywhere in the ledger.
    return datetime.datetime.now().isoformat(timespec="seconds")


def find_folder(results: Path, name: str, abandoned: frozenset[str] = frozenset()) -> Path | None:
    """The newest `results/<name>_<stamp>` folder, or None (the stamp sorts, so the last name is the newest)."""
    # Every folder starting with the name whose whole remainder is a timestamp (fullmatch, so `a` never claims `a_b_*`).
    folders = [p for p in results.glob(f"{name}_*") if p.is_dir() and STAMP.fullmatch(p.name[len(name) :])]
    # Without the folders a fresh restart replaced, when the caller names them.
    folders = [p for p in folders if str(p) not in abandoned]
    # The newest, or nothing.
    return max(folders, key=lambda p: p.name) if folders else None


def checkpointed_folder(results: Path, name: str, abandoned: frozenset[str] = frozenset()) -> Path | None:
    """The newest unfinished `results/<name>_<stamp>` folder that holds a checkpoint, or None."""
    folders = [
        p
        for p in results.glob(f"{name}_*")
        if STAMP.fullmatch(p.name[len(name) :])
        and any(p.glob("checkpoints/*.ckpt*"))
        and not is_complete(p)
        # A folder a fresh restart replaced is history: it is never picked up again.
        and str(p) not in abandoned
    ]
    return max(folders, key=lambda p: p.name) if folders else None


def holds_progress(folder: Path) -> bool:
    """Whether a run folder shows training: a started or saved marker, or anything under a `runs*` folder."""
    # The markers a variant leaves, then whatever finished or first-budget variants saved.
    patterns = ("checkpoints/*.started", "checkpoints/*.saved", "runs*/*")
    # Any one of them is enough.
    return any(any(folder.glob(pattern)) for pattern in patterns)


def lost_checkpoint(folder: Path | None) -> Path | None:
    """The first checkpoint the folder should hold and does not, or None.

    A `<variant>.saved` marker is written after each checkpoint and removed when the finished variant deletes its
    files, so a marker with neither the latest nor the previous file means the checkpoint was lost.
    """
    # No folder, nothing to lose.
    if folder is None:
        return None
    # Every variant that has saved a checkpoint and not finished.
    for marker in sorted(folder.glob("checkpoints/*.saved")):
        # The file that marker stands for.
        path = marker.with_suffix(".ckpt")
        # Neither it nor the one before it is left.
        if not path.exists() and not Path(f"{path}.prev").exists():
            return path
    # Every saved checkpoint is still there.
    return None


def last_attempt(entry: dict) -> dict | None:
    """The history item of the newest attempt that did anything, or None before the first one.

    An attempt with no history item died with the orchestrator, so it is returned as "interrupted". A "busy" one only
    found the folder locked and is passed over.
    """
    # History items by attempt number.
    items = {item["attempt"]: item for item in entry.get("history", [])}
    # Newest first.
    for number in range(entry.get("attempts", 0), 0, -1):
        # A gap is an attempt nobody lived to record.
        item = items.get(number, {"classification": "interrupted", "error": "orchestrator died"})
        # The first one that was not just a locked folder.
        if item["classification"] != BUSY:
            return item
    # No attempt yet.
    return None


def failures(entry: dict) -> int:
    """The attempts that count against the one retry: operational and implementation failures.

    The same arithmetic as the 6G analysis script's `interruptions`: completed, busy and thermal attempts are free,
    and every counted attempt without a history item died with the orchestrator.
    """
    # One item per attempt that ended while the orchestrator was alive.
    history = entry.get("history", [])
    # The classes that cost nothing.
    free = ("completed", BUSY, *THERMAL_CLASSES)
    # Recorded failures, plus the attempts that left no item.
    recorded = sum(item["classification"] not in free for item in history)
    return recorded + max(0, entry.get("attempts", 0) - len(history))


def orphan_alive(entry: dict) -> bool:
    """Whether the runner of the cell's last attempt still exists, even before it has taken its folder lock.

    The recorded pid must be running the recorded arguments, so a reused pid is not mistaken for it.
    """
    if not entry.get("pid") or not entry.get("command"):
        return False
    try:
        return psutil.Process(entry["pid"]).cmdline()[1:] == entry["command"][1:]
    except (psutil.Error, OSError):
        return False


def locked_folder(results: Path, name: str) -> Path | None:
    """An unfinished run folder of the cell that a live process (an orphaned runner) still holds, or None."""
    for folder in results.glob(f"{name}_*"):
        if STAMP.fullmatch(folder.name[len(name) :]) and not is_complete(folder) and folder_is_locked(folder):
            return folder
    return None


def is_complete(folder: Path | None) -> bool:
    """True when the folder holds the runner's completion marker or its results table and summary."""
    # No folder, not complete.
    if folder is None:
        return False
    # The marker (written by the runner since release 0.12.1) or the two files every finished run has.
    return (folder / MARKER).exists() or all((folder / f).exists() for f in RESULT_FILES)


def checksums(folder: Path | None) -> dict[str, str]:
    """The sha256 of the completion files present in the folder, so a later reader can tell they were not replaced."""
    # Nothing without a folder.
    if folder is None:
        return {}
    # Each completion file that exists.
    return {
        f: hashlib.sha256((folder / f).read_bytes()).hexdigest()
        for f in (MARKER, *RESULT_FILES)
        if (folder / f).exists()
    }


def git(*args: str) -> str | None:
    """One read-only git query on the repository, or None when git or the repository is unavailable."""
    # Never raise: a copy of the code without .git still runs experiments.
    try:
        return subprocess.run(
            ["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def provenance() -> dict:
    """Where and on what this cell ran: the commit, whether the tree had uncommitted changes, the hardware."""
    # The working tree's status; a non-empty porcelain listing means dirty.
    status = git("status", "--porcelain")
    # The record.
    return {
        "commit": git("rev-parse", "HEAD"),
        "dirty": None if status is None else bool(status),
        "hardware": {
            "platform": platform.platform(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "cpus": os.cpu_count(),
            "memory_gb": round(psutil.virtual_memory().total / 1e9, 1),
        },
    }


def signal_group(pid: int, signum: int) -> None:
    """Send one signal to a process group, ignoring a group that is already gone or cannot be signalled."""
    # The group id equals the leader's pid because the cell was started with its own session. macOS answers EPERM
    # for a group whose members are all zombies, which is as gone as it gets.
    try:
        os.killpg(pid, signum)
    except (ProcessLookupError, PermissionError):
        pass


def pid_alive(pid: int) -> bool:
    """True when a process with this id exists (signal 0 probes without delivering anything)."""
    # Pid 0 or negative would address a group, never a lock holder.
    if pid <= 0:
        return False
    # ESRCH means gone; EPERM means alive but owned by someone else.
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def terminate_group(proc: subprocess.Popen) -> None:
    """Stop a cell's whole process group: SIGTERM, a grace period for the leader, then SIGKILL for whatever is left."""
    # Ask the runner and its workers to stop.
    signal_group(proc.pid, signal.SIGTERM)
    # Give the leader the grace period; kill the group if it does not take it.
    try:
        proc.wait(timeout=GRACE_SECONDS)
    except subprocess.TimeoutExpired:
        signal_group(proc.pid, signal.SIGKILL)
        proc.wait()
    # A worker that outlived its parent gets the kill too.
    signal_group(proc.pid, signal.SIGKILL)


def stall_group(proc: subprocess.Popen) -> None:
    """Stop a stalled cell: SIGUSR1 first, so every process in its group dumps its stacks, then terminate it."""
    # The runner's faulthandler answers SIGUSR1 with its threads' tracebacks on stderr, which is the cell's log;
    # each worker writes its own to results/diagnostics/worker_<pid>.txt (training/common.py's _worker_setup).
    signal_group(proc.pid, signal.SIGUSR1)
    # A moment for the dumps to land before the group is asked to stop.
    time.sleep(GRACE_SECONDS)
    terminate_group(proc)


def log_tail(path: Path, start: int = 0, size: int = 4000) -> str:
    """The last `size` bytes of a log, never from before byte `start`, for failure classification."""
    # No log, no text.
    if not path.exists():
        return ""
    # Read the tail only (a run's log can be large), and nothing written before this attempt began: the log
    # holds every attempt, and an earlier one's disk refusal must not classify this one.
    with path.open("rb") as handle:
        handle.seek(max(start, path.stat().st_size - size))
        return handle.read().decode("utf-8", errors="replace")


def last_error_line(tail: str) -> str:
    """The last non-empty line of a log tail: the exception line after a traceback, or the runner's last word."""
    # The non-empty lines.
    lines = [line.strip() for line in tail.splitlines() if line.strip()]
    # The last one, or nothing.
    return lines[-1] if lines else ""


class Orchestrator:
    """The queue, the ledger and the report for one manifest."""

    def __init__(
        self, manifest: Manifest, results: Path, runner: str, max_concurrent: int, seconds_per_iteration, reader=None
    ):
        """Load the ledger (or start one) and remember the settings of this invocation."""
        # Set by `--resume-from previous`: resumed cells may recover from the checkpoint before an unusable latest one.
        self.resume_previous = False
        # Set by `--allow-fresh-restart`: a person's decision to start a cell from scratch again.
        self.allow_fresh_restart = False
        # The manifest and where results go.
        self.manifest = manifest
        self.results = results
        # The runner words before each cell's arguments.
        self.runner = shlex.split(runner)
        # Cells running at once.
        self.max_concurrent = max_concurrent
        # The cost model, when one was given.
        self.seconds_per_iteration = seconds_per_iteration
        # The ledger and the status report.
        self.ledger_path = results / f"{manifest.name}.ledger.json"
        self.status_path = results / f"{manifest.name}.status.md"
        # The pidfile that keeps two orchestrators off the same manifest.
        self.lock_path = results / f"{manifest.name}.lock"
        # Read the ledger of an earlier invocation, or start one.
        self.ledger = json.loads(self.ledger_path.read_text()) if self.ledger_path.exists() else {"cells": {}}
        # The cells running right now: name -> {cell, proc, log, log_offset, started, checked, killed, reason}.
        self.running: dict[str, dict] = {}
        # The cells still to start, in dependency order (filled by run()).
        self.pending: list[Cell] = []
        # Set by a signal handler; the loop acts on it.
        self.signalled: int | None = None
        # "refused" once the queue must stop launching.
        self.stop: str | None = None
        # Attempts made in this invocation, per cell (the retry policy counts these, not the ledger's total).
        self.attempts_here: dict[str, int] = {}
        # The thermal reader: a callable returning a state name or "unavailable" (tests inject a fake).
        self.reader = reader or read_state
        # Run-wide thermal totals, kept in the ledger under "thermal" (an old ledger simply lacks the key).
        self.totals = self.ledger.setdefault(
            "thermal",
            {"cooldown_seconds": 0.0, "hold_seconds": 0.0, "holds": 0, "samples": {}, "max_state": None, "alert": None},
        )
        # Why the queue paused for heat, or None; a fresh invocation starts unpaused and without a stale alert
        # (earlier alerts stay in the "alerts" history).
        self.totals["paused"] = None
        self.totals["alert"] = None
        self.totals.setdefault("alerts", [])
        # The most recent state read, shown in the status report.
        self.last_state: str | None = None
        # Monotonic time before which no new cell starts (the cooldown), and when that cooldown began.
        self.cooldown_until = 0.0
        self.cooling_started: float | None = None
        # Ledger entries whose runner outlived its orchestrator (filled by run()); nothing starts while one is alive.
        self.orphans: list[dict] = []
        # True once the thermal gate has passed for the next launch; every launch and every cell end resets it.
        self.cleared = False
        # The thermal hold in progress: when it began, when to look again, and how many good readings in a row.
        self.hold_started: float | None = None
        self.next_check = 0.0
        self.streak = 0
        # The caffeinate process holding the sleep assertion (None until run() starts it), and when to check it next.
        self.caffeinate: subprocess.Popen | None = None
        self.next_awake_check = 0.0
        # The wall-clock minus monotonic offset, to detect sleep between loop passes.
        self.clock_offset = time.time() - time.monotonic()
        # Cooldown and hold time waited since the last launch, charged to the next attempt's thermal record.
        self.waited = {"cooldown_seconds": 0.0, "hold_seconds": 0.0, "holds": 0}

    # ---- the ledger -------------------------------------------------------------------------------------------

    @property
    def once(self) -> bool:
        """Whether the manifest asks for the once_from_scratch retry policy."""
        # Every older manifest has no `policy` key.
        return self.manifest.retry.get("policy") == RETRY_ONCE

    def record(self, cell: Cell) -> dict:
        """The ledger entry of a cell, created on first use."""
        # The existing entry, or a fresh one with the counters at zero.
        entry = self.ledger["cells"].setdefault(
            cell.name, {"command": None, "attempts": 0, "history": [], "classification": None}
        )
        # The manifest's facts are written every time, so an edited pilot's rerun records what it actually ran with.
        entry.update(
            {
                "args": cell.args,
                "config": cell.fields,
                "seed": cell.seed,
                "group": cell.group,
                "role": cell.role,
                "depends_on": cell.depends_on,
                "estimated_hours": cell.estimated_hours,
            }
        )
        return entry

    def save(self) -> None:
        """Write the ledger and the status report (after every event, so a kill loses at most one poll interval)."""
        # The manifest's facts and the budget used.
        self.ledger["manifest"] = {
            "name": self.manifest.name,
            "path": str(self.manifest.path),
            "sha256": self.manifest.sha256,
            "status": self.manifest.status,
            "metadata": self.manifest.metadata,
            "updated": now(),
        }
        self.ledger["budget"] = {**self.manifest.budget, "hours_used": self.hours_used()}
        # The folder exists before the first cell writes to it.
        self.results.mkdir(parents=True, exist_ok=True)
        # Dates and paths become strings; written to a sibling then renamed, so a kill mid-write leaves the old ledger.
        temporary = self.ledger_path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.ledger, indent=2, default=str))
        os.replace(temporary, self.ledger_path)
        # The human-readable twin.
        self.status_path.write_text(self.report())

    def hours_used(self) -> float:
        """Wall-clock hours spent in every attempt recorded, including the ones running now."""
        # Finished attempts.
        seconds = sum(a.get("seconds", 0) for entry in self.ledger["cells"].values() for a in entry["history"])
        # Attempts whose orchestrator died, measured from their logs.
        seconds += sum(entry.get("lost_seconds", 0.0) for entry in self.ledger["cells"].values())
        # Running ones.
        seconds += sum(time.monotonic() - run["started"] for run in self.running.values())
        # Hours.
        return seconds / 3600

    def forecast(self, cell: Cell) -> tuple[float, float, float]:
        """Hours spent so far, hours the running cells still owe, and this cell's estimated hours."""
        # The ledger's finished attempts and the running ones so far.
        used = self.hours_used()
        # What the running cells are still expected to take (nothing at max_concurrent 1).
        owed = sum(
            max(estimate_hours(other, self.seconds_per_iteration) - (time.monotonic() - run["started"]) / 3600, 0)
            for other in self.manifest.cells
            if (run := self.running.get(other.name)) is not None
        )
        # A retry or a resume is charged a whole cell again: the cautious reading.
        estimate = estimate_hours(cell, self.seconds_per_iteration)
        return used, owed, estimate

    def escalate(self, cell: Cell | None = None) -> None:
        """Alert the lead once when the hours spent, or a launch's forecast, pass budget.escalate_hours."""
        # No line set, or already crossed: nothing to say.
        line = self.manifest.budget["escalate_hours"]
        if line is None or self.totals.get("escalated"):
            return
        # The forecast at a launch, or only the hours spent between launches.
        used, owed, estimate = self.forecast(cell) if cell is not None else (self.hours_used(), 0.0, 0.0)
        if used + owed + estimate <= line:
            return
        # Recorded once, with the numbers; the queue goes on (max_hours is still the limit that refuses).
        message = (
            f"escalation: {used:.2f} h spent + {owed:.2f} h running + {estimate:.2f} h estimated passes "
            f"budget.escalate_hours {line:g} (the queue continues; budget.max_hours "
            f"{self.manifest.budget['max_hours']} still decides refusals)"
        )
        self.totals["escalated"] = now()
        self.alert(message)
        print(f"{now()} {message}", flush=True)
        self.save()

    def keep_awake(self) -> None:
        """Start, or restart, the sleep assertion if the manifest asks for one and macOS provides caffeinate."""
        # Asked for, on a machine that has the tool, and not already alive.
        if not self.manifest.budget["prevent_sleep"] or shutil.which("caffeinate") is None:
            return
        if self.caffeinate is not None and self.caffeinate.poll() is None:
            # Alive: every 10 minutes also ask macOS whether the assertion is really held, and on what power.
            if time.monotonic() >= self.next_awake_check:
                self.verify_awake()
            return
        # A restart at most every 10 s, so a caffeinate that dies at once cannot flood the log and the alerts.
        if time.monotonic() < self.next_awake_check and self.caffeinate is not None:
            return
        # A dead assertion is an event the lead must see; the first start is not.
        if self.caffeinate is not None:
            self.totals["caffeinate_restarts"] = self.totals.get("caffeinate_restarts", 0) + 1
            self.alert(f"{now()} caffeinate had exited; restarted")
            print(f"{now()} caffeinate had exited; restarted", flush=True)
            self.save()
        # -i idle sleep, -s system sleep on mains power, -w: exits by itself when this orchestrator exits. Its own
        # session, so Ctrl-C reaches the cells without ending the assertion before they have stopped.
        self.caffeinate = subprocess.Popen(
            ["caffeinate", "-i", "-s", "-w", str(os.getpid())],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        print(f"{now()} sleep prevention on: caffeinate pid {self.caffeinate.pid}", flush=True)
        # The first check of the assertion comes a few seconds later, once macOS has registered it.
        self.next_awake_check = time.monotonic() + 10.0

    def verify_awake(self) -> None:
        """Ask macOS (pmset) whether our caffeinate holds its assertion and whether the machine is on mains power."""
        # Look again in 10 minutes.
        self.next_awake_check = time.monotonic() + 600.0
        try:
            # The list of power assertions and the power source; both are read-only queries.
            held = subprocess.run(["pmset", "-g", "assertions"], capture_output=True, text=True, timeout=10).stdout
            power = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True, timeout=10).stdout
        except (OSError, subprocess.SubprocessError):
            # pmset missing or stuck: say so once per check, and keep going (caffeinate itself is alive).
            self.totals["awake_unverified"] = now()
            return
        # Our assertion is listed under our caffeinate's pid.
        ok = f"pid {self.caffeinate.pid}(caffeinate)" in held
        # -s only prevents system sleep on mains power; on battery only idle sleep is prevented.
        on_ac = "AC Power" in power
        self.totals["awake_checked"] = {"time": now(), "assertion_held": ok, "ac_power": on_ac}
        if not ok or not on_ac:
            message = f"{now()} sleep prevention check: assertion held {ok}, mains power {on_ac}"
            self.alert(message)
            print(message, flush=True)
        self.save()

    def note_sleep(self) -> None:
        """Count time the machine slept: wall-clock time moves on during sleep, the monotonic clock does not (macOS)."""
        # The gap between the two clocks; it grows only by the time spent asleep (or a wall-clock change).
        offset = time.time() - time.monotonic()
        jump = offset - self.clock_offset
        self.clock_offset = offset
        # Ignore clock grain; a jump over 2 s is downtime by sleep, recorded apart from every other cause.
        if jump > 2.0:
            self.totals["sleep_seconds"] = self.totals.get("sleep_seconds", 0.0) + jump
            self.totals["sleeps"] = self.totals.get("sleeps", 0) + 1
            self.alert(f"{now()} the machine slept or the clock moved: {jump:.0f} s")
            print(f"{now()} the machine slept or the clock moved: {jump:.0f} s", flush=True)
            self.save()

    def over_budget(self, cell: Cell) -> str | None:
        """Why starting this cell would pass an enforced `budget.max_hours` (None: it may start)."""
        # The budget section, defaults filled in.
        budget = self.manifest.budget
        # Off unless the manifest asks; frozen manifests keep the warning alone.
        if not budget["enforce_max_hours"]:
            # Nothing to refuse.
            return None
        # Hours spent, still owed by running cells, and this cell's estimate.
        used, owed, estimate = self.forecast(cell)
        # Refused when the budget is already spent, or this cell's estimate would pass it.
        if used < budget["max_hours"] and used + owed + estimate <= budget["max_hours"]:
            return None
        return (
            # The three numbers that were added up, and the limit.
            f"experiment budget: {used:.2f} h spent + {owed:.2f} h running + {estimate:.2f} h estimated "
            f"reaches budget.max_hours {budget['max_hours']:g}"
        )

    def state(self, cell: Cell) -> str:
        """done, running, pending or a failure class, from the ledger and the results folders."""
        # Running right now in this process.
        if cell.name in self.running:
            return "running"
        # Complete on disk is done regardless of what the ledger says (a cell may have been run by hand).
        if is_complete(find_folder(self.results, cell.name)):
            return "done"
        # What the ledger recorded.
        entry = self.ledger["cells"].get(cell.name)
        if entry is None:
            return "pending"
        # Started by another invocation and not finished: running elsewhere (or killed without a ledger write).
        if entry.get("start") and not entry.get("end"):
            return "running"
        # Its last classification, else pending.
        return entry.get("classification") or "pending"

    # ---- the report -------------------------------------------------------------------------------------------

    def report(self) -> str:
        """The progress report as markdown: one row per cell, then the totals, the budget and the ETA."""
        # Each cell's row.
        rows = [
            "| Cell | Group | Role | State | Attempts | Hours | Estimate | Note |",
            "| --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        # Counts and the remaining work.
        counts: dict[str, int] = {}
        remaining = 0.0
        # Every cell of the manifest.
        for cell in self.manifest.cells:
            # Its state and ledger entry.
            state = self.state(cell)
            entry = self.ledger["cells"].get(cell.name, {})
            counts[state] = counts.get(state, 0) + 1
            # Hours spent on it so far.
            spent = (sum(a.get("seconds", 0) for a in entry.get("history", [])) + entry.get("lost_seconds", 0)) / 3600
            if cell.name in self.running:
                spent += (time.monotonic() - self.running[cell.name]["started"]) / 3600
            # Its estimate, and what is left of it.
            estimate = estimate_hours(cell, self.seconds_per_iteration)
            if state != "done":
                remaining += max(estimate - spent, 0.0) if state == "running" else estimate
            # The note: the error of a failed cell, the folder of a finished one.
            note = entry.get("error") or (Path(entry["folder"]).name if entry.get("folder") else "")
            rows.append(
                f"| {cell.name} | {cell.group} | {cell.role} | {state} | {entry.get('attempts', 0)} | {spent:.2f} | "
                f"{estimate:.2f} | {note} |"
            )
        # The totals line.
        bad = ("failed", "stalled", "refused", "blocked", MISSING)
        failed = [c.name for c in self.manifest.cells if self.state(c) in bad]
        budget = self.manifest.budget["max_hours"]
        used = self.hours_used()
        summary = (
            f"**Done** {counts.get('done', 0)} of {len(self.manifest.cells)}, **running** {counts.get('running', 0)}, "
            f"**pending** {counts.get('pending', 0)}, **failed** {len(failed)}"
            + (f" ({', '.join(failed)})" if failed else "")
            + f". Hours used {used:.2f}"
            + (f" of budget {budget:g}" if budget is not None else "")
            + f"; ETA {remaining / self.max_concurrent:.2f} h at concurrency {self.max_concurrent}."
        )
        # Over the budget (the estimate check runs before a start; this is what actually happened): say so.
        # Cooldown and thermal time, and a banner when the queue paused for heat or a critical state was seen.
        summary += "\n\n" + self.thermal_line()
        # Cells that used their one retry: listed apart, because no rerun will touch them.
        missing = [c.name for c in self.manifest.cells if self.state(c) == MISSING]
        if missing:
            summary += f"\n\n**Missing** (the one retry is used; never run again): {', '.join(missing)}."
        # Cells another process was writing: also listed apart, with what to do.
        busy = [c.name for c in self.manifest.cells if self.state(c) == BUSY]
        if busy:
            summary += f"\n\n**Busy** (another process holds the run folder; rerun when it ends): {', '.join(busy)}."
        # Cells a critical thermal state interrupted: counted on their own line, not among the failures.
        interrupted = [c.name for c in self.manifest.cells if self.state(c) in THERMAL_CLASSES]
        if interrupted:
            summary += f"\n\n**Thermal interruptions** (resume by rerunning when nominal): {', '.join(interrupted)}."
        # Every launch the enforced budget turned down, oldest first.
        refusals = self.ledger.get("budget_refusals", [])
        # Listed in the status file too, because the console line is soon gone.
        if refusals:
            # One bullet a refusal.
            lines = "\n".join(f"- {r['time']} {r['cell']}: {r['reason']}" for r in refusals)
            # Under its own heading.
            summary += f"\n\n**Budget refusals** (no new attempt was started):\n\n{lines}"
        if self.totals.get("paused"):
            summary += f"\n\n**QUEUE PAUSED FOR HEAT**: {self.totals['paused']}"
        elif self.totals.get("alert"):
            summary += f"\n\n**Thermal alert**: {self.totals['alert']}"
        if budget is not None and used > budget:
            summary += f"\n\n**Warning**: hours used {used:.2f} exceeds budget.max_hours {budget:g}."
        # The page.
        head = (
            f"# {self.manifest.name}: progress\n\n"
            f"Manifest `{self.manifest.path}` (status {self.manifest.status}, sha256 {self.manifest.sha256[:12]}). "
            f"Written {now()}.\n\n"
        )
        return head + "\n".join(rows) + "\n\n" + summary + "\n"

    # ---- running cells ----------------------------------------------------------------------------------------

    def thermal_line(self) -> str:
        """One report line: time spent cooling and holding, the latest and the worst state, sample counts."""
        # The run totals (a ledger from before this feature has none, and the constructor made them).
        totals = self.totals
        # The counts per state, in a stable order.
        samples = ", ".join(f"{state} {n}" for state, n in sorted(totals["samples"].items())) or "none"
        return (
            f"Thermal: cooldown {totals['cooldown_seconds']:.0f} s, hold {totals['hold_seconds']:.0f} s "
            f"({totals['holds']} hold(s)); latest {self.last_state or 'not read'}, "
            f"worst {totals['max_state'] or 'none'}; samples: {samples}. "
            # Downtime by sleep, and the sleep assertion, kept apart from the cooldowns and holds above.
            f"Sleep or forward clock jumps {totals.get('sleep_seconds', 0.0):.0f} s ({totals.get('sleeps', 0)} event(s)); "
            f"caffeinate {'on' if self.caffeinate is not None and self.caffeinate.poll() is None else 'off'}, "
            f"{totals.get('caffeinate_restarts', 0)} restart(s)."
        )

    def count_sample(self, state: str, entry: dict | None) -> None:
        """Record one thermal reading in the run totals and, when a cell is running, in that cell's record."""
        # Remember it for the report.
        self.last_state = state
        # The run totals, and the cell's own record when there is one.
        for record in (self.totals, entry):
            if record is None:
                continue
            # One more reading in this state.
            record["samples"][state] = record["samples"].get(state, 0) + 1
            # The worst real state so far ("unavailable" never counts as a maximum).
            if severity(state) > severity(record["max_state"] or ""):
                record["max_state"] = state

    def sample_thermal(self, run: dict) -> None:
        """Read the thermal state for a running cell about every `thermal_sample_seconds` and record it."""
        # The sampling interval, or None for no sampling; sampling follows the gate switch.
        every = self.manifest.budget["thermal_sample_seconds"]
        if every is None or not self.manifest.budget["thermal_gate"]:
            return
        # Not yet time.
        if time.monotonic() - run["thermal_checked"] < every:
            return
        run["thermal_checked"] = time.monotonic()
        # Read and record against this cell.
        state = self.reader()
        name = run["cell"].name
        self.count_sample(state, self.ledger["cells"][name]["thermal"])
        # Under "suspend" a critical reading asks the cell to checkpoint and exit (TD-080). Not for a cell that is
        # already being stopped; the cell then is no longer sampled (the watchdog returns early for it).
        if state == "critical" and self.manifest.budget["thermal_critical_action"] == "suspend":
            self.request_suspend(run)
            return
        # Under "flag" (the default) a critical reading never kills a scientific run: it is logged, new launches
        # stay held, and the status file carries a banner for the lead.
        if state == "critical":
            message = f"{now()} thermal state critical while {name} runs; the run was left alone, launches are held"
            self.alert(message)
            print(message, flush=True)
            self.save()

    def suspend_path(self, name: str) -> Path:
        """The flag file that asks cell `name` to checkpoint and exit; the cell polls it at every iteration."""
        return self.results / f"{name}.suspend"

    def request_suspend(self, run: dict) -> None:
        """Ask a running cell to checkpoint and exit: create its flag file, start the grace clock, hold the queue."""
        name = run["cell"].name
        # The flag file; the runner reads its existence, never its content.
        self.suspend_path(name).write_text(now())
        # Marked as ours: `finish` reads this to classify the exit as a thermal suspension, not a failure.
        run["killed"] = "thermal_suspended"
        run["reason"] = "thermal state critical: checkpoint requested, cell asked to exit"
        run["suspend_deadline"] = time.monotonic() + self.manifest.budget["thermal_suspend_grace_seconds"]
        # The attempt's thermal record says when and why, apart from every scientific or infrastructure stop reason.
        self.ledger["cells"][name]["thermal"]["interruption"] = {"requested": now(), "state": "critical"}
        # No new launches this invocation; the exit code is the thermal one and a rerun resumes the cell.
        self.stop = "thermal"
        self.totals["paused"] = f"thermal state critical while {name} ran; it was asked to checkpoint and exit"
        message = f"{now()} thermal state critical while {name} runs; checkpoint requested ({self.suspend_path(name)})"
        self.alert(message)
        print(message, flush=True)
        self.save()

    def gate_open(self) -> bool:
        """Whether the next cell may start: the cooldown is over and the thermal state has been acceptable."""
        budget = self.manifest.budget
        # A runner that outlived its orchestrator is still working, so the machine has not started to cool.
        if self.orphans:
            if any(orphan_alive(entry) for entry in self.orphans):
                return False
            # It has gone: its end is now, and the cooldown is owed from here.
            self.orphans = []
            self.totals["last_end_epoch"] = time.time()
            self.resume_cooldown()
        current = time.monotonic()
        # The mandatory cooldown after the previous cell: nothing starts, the loop just keeps polling.
        if current < self.cooldown_until:
            return False
        # The cooldown just ended: account for it once.
        if self.cooling_started is not None:
            seconds = self.cooldown_until - self.cooling_started
            self.waited["cooldown_seconds"] += seconds
            self.totals["cooldown_seconds"] += seconds
            self.cooling_started = None
            print(f"{now()} cooldown over after {seconds:.0f} s", flush=True)
        # The gate is switched off in the manifest, or already passed for this launch.
        if not budget["thermal_gate"] or self.cleared:
            return True
        # During a hold, wait for the next recheck time.
        if self.hold_started is not None and current < self.next_check:
            return False
        # A fresh reading.
        state = self.reader()
        self.count_sample(state, None)
        # Outside a hold, nominal lets the cell go, and so does "unavailable" (the fixed cooldown is all there is).
        if self.hold_started is None and state in ("nominal", UNAVAILABLE):
            if state == UNAVAILABLE:
                # Without a reading, a short manifest cooldown is not enough: wait until the conservative cooldown
                # has passed since the previous cell ended (wall clock, so a restart counts the time already gone).
                last_end = self.totals.get("last_end_epoch")
                if last_end:
                    # Seconds still owed since the previous cell ended; nothing once enough time has passed.
                    owed = CONSERVATIVE_COOLDOWN_SECONDS - (time.time() - last_end)
                else:
                    # No history (a fresh folder, a lost or old ledger): the owner's rule prefers a conservative wait to
                    # an immediate launch, so the whole minimum is owed, less any cooldown already waited this time.
                    owed = CONSERVATIVE_COOLDOWN_SECONDS - self.waited["cooldown_seconds"]
                # Never more than the whole minimum less what was already waited, even if the clock moved backwards.
                owed = min(CONSERVATIVE_COOLDOWN_SECONDS - self.waited["cooldown_seconds"], owed)
                # A remainder under 0.05 s is rounding, not a real debt (without this, float error could extend
                # the cooldown by a vanishing amount for ever).
                if owed > 0.05:
                    # Extend the cooldown by what is owed; gate_open accounts for it as cooldown when it ends.
                    self.cooling_started = time.monotonic()
                    self.cooldown_until = self.cooling_started + owed
                    print(f"{now()} thermal state unavailable; cooldown extended by {owed:.0f} s", flush=True)
                    return False
                print(f"{now()} thermal state unavailable; the fixed cooldown is the only protection", flush=True)
            self.cleared = True
            return True
        # Otherwise a hold starts, or continues.
        if self.hold_started is None:
            self.hold_started, self.streak = current, 0
            self.waited["holds"] += 1
            self.totals["holds"] += 1
            print(
                f"{now()} thermal state {state}: holding new launches, "
                f"rechecking every {budget['thermal_recheck_seconds']:g} s",
                flush=True,
            )
        else:
            # Only nominal counts toward the stable return; fair, serious, critical or unreadable reset it.
            self.streak = self.streak + 1 if state == "nominal" else 0
            print(f"{now()} thermal recheck: {state} ({self.streak} of {STABLE_READINGS} good readings)", flush=True)
        # Look again after the recheck interval.
        self.next_check = current + budget["thermal_recheck_seconds"]
        # A critical state is flagged for the lead even when no cell is running.
        if state == "critical":
            self.alert(f"{now()} thermal state critical with no cell starting; launches are held")
        # Stable return: release the hold.
        if self.streak >= STABLE_READINGS:
            self.end_hold(current)
            self.cleared = True
            print(f"{now()} thermal state stable; the hold is over", flush=True)
            return True
        # Held too long: pause the queue. Running cells finish, nothing new starts, the exit code is 4.
        if current - self.hold_started > budget["thermal_hold_limit_seconds"]:
            held = current - self.hold_started
            self.end_hold(current)
            self.totals["paused"] = (
                f"thermal hold lasted {held:.0f} s (limit {budget['thermal_hold_limit_seconds']:g} s), last state "
                f"{state}; rerun the orchestrator after the machine has cooled to resume"
            )
            self.stop = "thermal"
            print(f"{now()} PAUSED: {self.totals['paused']}", flush=True)
            self.save()
        return False

    def alert(self, message: str) -> None:
        """Show a thermal alert in this invocation's report and keep it in the ledger's history of alerts."""
        # The current banner, and the permanent record (the last 50 alerts, so a long run cannot grow the ledger).
        self.totals["alert"] = message
        self.totals["alerts"] = [*self.totals["alerts"], message][-50:]

    def resume_cooldown(self) -> None:
        """After a restart, owe the part of the cooldown the previous cell's end has not yet paid."""
        # An attempt whose orchestrator died saved no end, so look for the last sign it was working.
        for name, entry in self.ledger["cells"].items():
            attempts, history = entry.get("attempts", 0), entry.get("history", [])
            # Never started, or its newest attempt has a recorded end (an old item without a number counts).
            if not attempts or (history and history[-1].get("attempt", attempts) == attempts):
                continue
            # The log's last write; this still works on later restarts, after the entry has been marked ended.
            log = self.results / f"{name}.log"
            if log.exists():
                seen = log.stat().st_mtime
            elif not entry.get("end"):
                # Nothing to go by: assume it was working until this moment.
                seen = time.time()
            else:
                continue
            # Keep whichever end is later, and save it with the rest of the ledger.
            self.totals["last_end_epoch"] = max(self.totals.get("last_end_epoch") or 0.0, seen)
        # The wall-clock end of the last attempt, saved by finish() or found above; an old ledger may have none.
        last_end = self.totals.get("last_end_epoch")
        cooldown = self.manifest.budget["cooldown_seconds"]
        if not last_end or not cooldown:
            return
        # Never more than a whole cooldown, even if the clock moved backwards.
        remaining = min(cooldown, cooldown - (time.time() - last_end))
        if remaining > 0:
            self.cooling_started = time.monotonic()
            self.cooldown_until = self.cooling_started + remaining
            print(f"{now()} restart: {remaining:.0f} s of the cooldown after the last cell remain", flush=True)

    def end_hold(self, current: float) -> None:
        """Close the hold in progress and add its length to the waited and total hold seconds."""
        # Length of the hold (zero when none was in progress).
        seconds = 0.0 if self.hold_started is None else current - self.hold_started
        self.waited["hold_seconds"] += seconds
        self.totals["hold_seconds"] += seconds
        self.hold_started = None

    def resume_folder(self, cell: Cell) -> Path | None:
        """The unfinished run folder the cell's next attempt continues, or None for a start in a new folder."""
        # What the ledger knows about earlier attempts.
        entry = self.ledger["cells"].get(cell.name, {})
        # The folders earlier fresh restarts replaced.
        abandoned = frozenset(record["old_folder"] for record in entry.get("fresh_restarts", []))
        # Under once_from_scratch only a thermal suspension continues a folder; everything else starts again.
        if self.once and (last_attempt(entry) or {}).get("classification") != "thermal_suspended":
            return None
        # A cell with a checkpoint continues that run folder, however it stopped (the runner validates the file and
        # refuses rather than starting over).
        folder = checkpointed_folder(self.results, cell.name, abandoned)
        # Under once_from_scratch a suspension whose checkpoint is gone is not continued: a person decides.
        if self.once:
            return None if folder is None or lost_checkpoint(folder) else folder
        # A thermally stopped cell without one continues too, keeping the variants it finished. No flag changes this.
        if folder is None and entry.get("classification") in THERMAL_CLASSES:
            folder = find_folder(self.results, cell.name, abandoned)
        # A finished folder is not resumed.
        return None if folder is None or is_complete(folder) else folder

    def fresh_restart(self, cell: Cell) -> dict | None:
        """The record of a restart from scratch, or None when the next attempt is not one.

        It is one when an earlier attempt left a run folder and nothing is resumed. `authorised_by` is the manifest
        field (`retry.failed` or `retry.stalled`, one restart per cell), the command-line flag, or None. A lost
        checkpoint and a completed cell whose folder is gone are authorised by the flag alone.
        """
        # What the ledger knows about earlier attempts.
        entry = self.ledger["cells"].get(cell.name, {})
        # A first attempt, or one that resumes, is not a restart.
        if not entry.get("attempts") or self.resume_folder(cell) is not None:
            return None
        # The folder left behind: on disk, else the one the ledger recorded.
        found = find_folder(self.results, cell.name)
        old = str(found) if found else entry.get("folder")
        # Under once_from_scratch every new start is recorded, with or without a folder to replace.
        if self.once:
            return self.once_restart(entry, cell, found, old)
        # Whether the newest attempt left no history item: its orchestrator died before recording an end.
        history = entry.get("history") or []
        died = not history or history[-1].get("attempt", entry["attempts"]) != entry["attempts"]
        # No attempt ever made a folder, so there is nothing to start over; a dead attempt is still never silent.
        if old is None and not died:
            return None
        # How the last attempt ended.
        ended, error = entry.get("classification"), entry.get("error")
        # A refused restart keeps the reason the attempt before it ended.
        if ended == "refused" and entry.get("history"):
            ended, error = entry["history"][-1]["classification"], entry["history"][-1]["error"]
        # A dead attempt is an interruption, whatever an earlier one or a later refusal left behind.
        if died:
            ended, error = "interrupted", "orchestrator died"
        # A disk refusal loses nothing only when the folder is there to show that nothing was trained in it.
        if DISK_REFUSAL in (error or "") and found is not None and not holds_progress(found):
            return None
        # A checkpoint that was written and is gone.
        lost = lost_checkpoint(found)
        # The reason names it, so both the refusal and the record say what was lost.
        reason = f"{ended}: {error}" + (f"; checkpoint lost: {lost}" if lost else "")
        # Who decided: the person first, then the manifest (which never covers a lost checkpoint).
        by = None
        if self.allow_fresh_restart:
            by = "--allow-fresh-restart"
        elif lost is None and self.manifest.retry.get(ended) and not entry.get("fresh_restarts"):
            by = f"retry.{ended}"
        # The record for the ledger and the new folder.
        return {
            "time": now(),
            "cell": cell.name,
            "attempt": entry["attempts"] + 1,
            # "" when no attempt ever made a folder.
            "old_folder": old or "",
            "reason": reason,
            "authorised_by": by,
        }

    def once_restart(self, entry: dict, cell: Cell, found: Path | None, old: str | None) -> dict:
        """The restart record under once_from_scratch (the caller has already ruled out a resume).

        `old_folder` is "" when no attempt ever made a folder. A failure, an interruption or a thermal termination is
        authorised by the policy; a suspension whose checkpoint is lost and a completed cell whose folder is gone need
        the command-line flag. Whether the
        retry is used up is `failures`' question, asked before the cell gets here.
        """
        # How the newest attempt ended (None when every attempt only found a locked folder).
        last = last_attempt(entry) or {"classification": BUSY, "error": entry.get("error")}
        ended = last["classification"]
        # Why, and whether a saved checkpoint is gone too.
        reason = f"{ended}: {last.get('error')}"
        if lost := lost_checkpoint(found):
            reason += f"; checkpoint lost: {lost}"
        # A suspension gets here only when there is nothing left to resume.
        elif ended == "thermal_suspended":
            reason += "; checkpoint lost: none to resume"
        # The policy covers failures, interruptions and terminations; a lost suspension is a person's decision.
        by = None if ended in ("completed", BUSY, "thermal_suspended") else f"retry.policy {RETRY_ONCE}"
        # The person's decision comes first.
        if self.allow_fresh_restart:
            by = "--allow-fresh-restart"
        # The same shape as the other restart records.
        return {
            "time": now(),
            "cell": cell.name,
            "attempt": entry["attempts"] + 1,
            "old_folder": old or "",
            "reason": reason,
            "authorised_by": by,
        }

    def mark_missing(self, entry: dict, name: str) -> None:
        """Record that the cell used its one retry: it is missing and is never run again."""
        # The entry's class only; the history keeps what each attempt really was.
        entry["classification"] = MISSING
        # The note in the status report.
        entry["error"] = f"{failures(entry)} failed or interrupted attempts; the one retry is used"
        print(f"{now()} missing {name}: {entry['error']}", flush=True)

    def reconcile(self, name: str) -> None:
        """Record as completed a last attempt that finished its folder after its orchestrator died.

        Without this the ledger would call a finished cell interrupted, and the analysis would refuse it.
        """
        # Nothing to do for a cell the ledger does not know.
        entry = self.ledger["cells"].get(name)
        if entry is None or not entry.get("attempts"):
            return
        # Only the newest attempt, and only when nobody recorded its end.
        if any(item["attempt"] == entry["attempts"] for item in entry["history"]):
            return
        # The caller has checked that this folder is complete.
        folder = find_folder(self.results, name)
        # The same facts `finish` records, as far as they are known.
        entry.update(classification="completed", error=None, folder=str(folder), checksums=checksums(folder))
        entry["history"].append(
            {"attempt": entry["attempts"], "classification": "completed", "error": "orchestrator died after the run"}
        )

    def launch(self, cell: Cell) -> None:
        """Start one cell in its own process group, its output appended to `results/<cell>.log`."""
        # Judged before the attempt is counted.
        restart = self.fresh_restart(cell)
        # A folder to continue, or None for a new one; also judged before the attempt is counted.
        folder = self.resume_folder(cell)
        # The ledger entry and this attempt's number.
        entry = self.record(cell)
        entry["attempts"] += 1
        self.attempts_here[cell.name] = self.attempts_here.get(cell.name, 0) + 1
        # The full command: the runner, the cell's words, and where to save.
        command = [*self.runner, *cell.args, "--results", str(self.results)]
        # Continuing a folder.
        if folder is not None:
            command += ["--resume", str(folder)]
            if self.resume_previous:
                command += ["--resume-from", "previous"]
        # Under "suspend" the cell is told where its flag file is.
        if self.manifest.budget["thermal_critical_action"] == "suspend":
            self.suspend_path(cell.name).unlink(missing_ok=True)
            command += ["--suspend-file", str(self.suspend_path(cell.name))]
        # The cell's environment: this one, with the manifest's thread settings on top (none: unchanged).
        threads = self.manifest.budget["thread_env"] or {}
        env = {**os.environ, **{name: str(value) for name, value in threads.items()}}
        # A registered run: its checkpoints carry this and refuse to resume under another manifest or environment.
        env[MANIFEST_ENV] = self.manifest.sha256
        # A restart from scratch is written to the ledger here and by the runner into its new folder.
        env.pop(FRESH_RESTART_ENV, None)
        if restart is not None:
            entry.setdefault("fresh_restarts", []).append(restart)
            env[FRESH_RESTART_ENV] = json.dumps(restart)
        # What the ledger records at start.
        entry.update(
            {
                "command": command,
                # No process yet; an old pid must not be taken for this attempt's.
                "pid": None,
                "start": now(),
                "end": None,
                "exit_code": None,
                "classification": None,
                "error": None,
                "log": str(self.results / f"{cell.name}.log"),
                # What the thermal policy did before this attempt, then the samples taken while it runs.
                "thermal": {**self.waited, "samples": {}, "max_state": None},
                **provenance(),
                # Versions, BLAS and the thread variables the cell was started with (the effective counts are the
                # cell's own, copied from its config.json when it ends).
                **{key: value for key, value in numerics(env).items() if key != "threads_effective"},
            }
        )
        # Written before the process exists: a death from here on leaves a counted attempt with no end, which the next
        # invocation records as "orchestrator died". A start that never happened then costs the retry, never the reverse.
        self.save()
        # The log, appended so every attempt is kept, with a header line.
        log_path = self.results / f"{cell.name}.log"
        with log_path.open("a") as log:
            # Where this attempt's text begins; its exit is classified from what comes after (an earlier attempt's
            # refusal or traceback above it belongs to that attempt).
            offset = log.tell()
            log.write(f"=== {now()} attempt {entry['attempts']}: {shlex.join(command)}\n")
            log.flush()
            # Its own session, so the watchdog can terminate the runner and its worker processes together.
            proc = subprocess.Popen(
                command, cwd=REPO, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True
            )
        # The pid, so a later invocation can recognise a runner that outlived this one.
        entry["pid"] = proc.pid
        # The waiting is charged to this attempt now; the next launch starts counting afresh.
        self.waited = {"cooldown_seconds": 0.0, "hold_seconds": 0.0, "holds": 0}
        # The next launch must pass the gate again.
        self.cleared = False
        # Remember the process, with what the watchdog and the classifier need: the log and where this attempt starts
        # in it, the clock at start and at the last silence check, and (once killed) the class and the reason.
        self.running[cell.name] = {
            "cell": cell,
            "proc": proc,
            "log": log_path,
            "log_offset": offset,
            "started": time.monotonic(),
            "checked": time.monotonic(),
            "killed": None,
            "reason": None,
            # When the thermal state was last sampled for this cell.
            "thermal_checked": time.monotonic(),
        }
        print(f"{now()} start {cell.name} (attempt {entry['attempts']}, pid {proc.pid})", flush=True)
        self.save()

    def finish(self, name: str) -> str:
        """Classify a cell whose process has exited, record it, run its analysis hooks, and return the class."""
        # The run and its entry.
        run = self.running.pop(name)
        proc = run["proc"]
        entry = self.ledger["cells"][name]
        # Whatever the runner left in its process group (a worker pool after a crash) goes before the next attempt.
        signal_group(proc.pid, signal.SIGKILL)
        # Its folder on disk and the log's tail.
        folder = find_folder(self.results, name)
        tail = log_tail(run["log"], run["log_offset"])
        # The class: complete on disk (the marker is the last thing the runner writes, so a kill that landed during
        # the final report still left a whole run; the exit code or the kill reason does not change that), killed by
        # us (the kill recorded its reason), refused by the disk check, or failed.
        if is_complete(folder):
            classification, error = "completed", None
        elif proc.returncode == EXIT_FOLDER_LOCKED:
            classification, error = BUSY, f"{FOLDER_LOCKED}: {last_error_line(tail)}"
        elif run["killed"] == "thermal_suspended" and proc.returncode != EXIT_SUSPENDED:
            # Asked to suspend but it exited some other way: an ordinary failure, not a thermal suspension.
            classification = "failed"
            error = last_error_line(tail) or f"exit code {proc.returncode} while a thermal suspend was pending"
        elif run["killed"]:
            classification, error = run["killed"], run["reason"]
        # A wrong thread count would fail every cell alike, so it is a refusal, which stops the queue.
        elif DISK_REFUSAL in tail or RESUME_REFUSED in tail or THREAD_REFUSAL in tail:
            classification, error = "refused", last_error_line(tail)
        else:
            classification, error = "failed", last_error_line(tail) or f"exit code {proc.returncode}, no results"
        # What the cell itself recorded: its effective thread counts, and any recovery from a previous checkpoint.
        if folder is not None and classification != BUSY:
            config, recovery = folder / "config.json", folder / "recovery.jsonl"
            if config.exists():
                numbers = json.loads(config.read_text()).get("numerics", {})
                entry["threads_effective"] = numbers.get("threads_effective")
            if recovery.exists():
                entry["recovery"] = [json.loads(line) for line in recovery.read_text().splitlines()]
        # The folder a restart from scratch ran in, beside the one it replaced.
        for restart in entry.get("fresh_restarts", []):
            if restart["attempt"] == entry["attempts"] and folder is not None and str(folder) != restart["old_folder"]:
                # Only a folder other than the replaced one is the new one.
                restart["new_folder"] = str(folder)
        # Record the attempt.
        seconds = time.monotonic() - run["started"]
        entry.update(
            {
                "end": now(),
                "exit_code": proc.returncode,
                "classification": classification,
                "error": error,
                "folder": None if folder is None else str(folder),
                "checksums": checksums(folder) if classification == "completed" else {},
            }
        )
        entry["history"].append(
            {
                "attempt": entry["attempts"],
                "pid": proc.pid,
                "start": entry["start"],
                "end": entry["end"],
                "seconds": seconds,
                "exit_code": proc.returncode,
                "classification": classification,
                "error": error,
                # This attempt's thermal record, kept with the attempt.
                "thermal": dict(entry["thermal"]),
            }
        )
        # Under once_from_scratch the second failure ends the cell at once.
        if self.once and classification not in ("completed", BUSY) and failures(entry) >= 2:
            self.mark_missing(entry, name)
        # The mandatory cooldown starts now, whatever the outcome: no cell starts until it is over.
        cooldown = self.manifest.budget["cooldown_seconds"]
        # The wall-clock end is saved so a restarted orchestrator can finish the cooldown.
        self.totals["last_end_epoch"] = time.time()
        if cooldown:
            self.cooling_started = time.monotonic()
            self.cooldown_until = self.cooling_started + cooldown
        # The gate must be passed again before the next launch.
        self.cleared = False
        print(
            f"{now()} {classification} {name} after {seconds / 3600:.2f} h" + (f": {error}" if error else ""),
            flush=True,
        )
        # The analysis hooks, on a completed cell only.
        if classification == "completed":
            entry["analysis"] = self.analyse(self.manifest.analysis["after_cell"], {"run": str(folder), "cell": name})
        # Written.
        self.save()
        return classification

    def analyse(self, commands: list[str], values: dict) -> list[dict]:
        """Run analysis commands with `{run}`, `{cell}` and `{results}` filled in; a failing hook never fails the cell."""
        # What each returned.
        outcomes = []
        # Each command, logged to the manifest's analysis log.
        for template in commands:
            # Each value shell-quoted first, so a path with a space stays one word after the split.
            filled = {key: shlex.quote(str(value)) for key, value in {"results": self.results, **values}.items()}
            command = shlex.split(template.format(**filled))
            # Run it, appending to the analysis log.
            with (self.results / f"{self.manifest.name}.analysis.log").open("a") as log:
                log.write(f"=== {now()} {shlex.join(command)}\n")
                log.flush()
                code = subprocess.run(command, cwd=REPO, stdout=log, stderr=subprocess.STDOUT).returncode
            outcomes.append({"command": command, "exit_code": code})
        # Done.
        return outcomes

    def poll(self) -> None:
        """Look at every running cell: reap the finished ones, terminate the ones past the watchdog, retry if allowed."""
        # Each running cell (a copy: finish() removes entries).
        for name, run in list(self.running.items()):
            # Still running: the watchdog looks at it (a cell that has exited is classified by its exit, never killed).
            if run["proc"].poll() is None:
                self.watchdog(run)
                continue
            # Finished: classify.
            classification = self.finish(name)
            # A disk refusal stops the queue: every later cell would be refused too.
            # A refused resume or a locked folder concerns that cell only.
            error = self.ledger["cells"][name]["error"] or ""
            if classification == "refused" and RESUME_REFUSED not in error:
                self.stop = "refused"
            # Under once_from_scratch an ordinary failure is queued again while the retry is unused. `finish` has
            # already marked a second one missing; thermal and busy cells wait for a rerun.
            if self.once:
                if classification in ("failed", "stalled", "refused") and failures(self.ledger["cells"][name]) < 2:
                    print(f"{now()} retry {name}", flush=True)
                    self.pending.insert(0, run["cell"])
            # Otherwise one retry when the per-class switches allow it.
            elif (
                classification in ("failed", "stalled")
                and self.manifest.retry[classification]
                and self.attempts_here[name] < 2
            ):
                print(f"{now()} retry {name}", flush=True)
                self.pending.insert(0, run["cell"])

    def watchdog(self, run: dict) -> None:
        """Terminate a running cell past the wall-clock limit, or one whose log has been silent past the progress timeout."""
        # Asked to suspend: past the grace period the group is terminated; the last checkpoint is kept.
        if run["killed"] == "thermal_suspended" and time.monotonic() > run["suspend_deadline"]:
            run["killed"], run["reason"] = "thermal_terminated", "no checkpoint exit within the suspend grace period"
            terminate_group(run["proc"])
            return
        # Already being stopped.
        if run["killed"] is not None:
            return
        # Thermal samples are only recorded: they never count as log activity and never kill a cell.
        self.sample_thermal(run)
        # The outer bound in hours, the silence bound in seconds, and how long the cell has run.
        limit = self.manifest.budget["max_hours_per_cell"]
        timeout = self.manifest.budget["progress_timeout"]
        elapsed = time.monotonic() - run["started"]
        # Past the wall-clock limit: terminate its group and mark it stalled.
        if limit is not None and elapsed > limit * 3600:
            run["killed"], run["reason"] = "stalled", f"terminated after {limit} h"
            terminate_group(run["proc"])
            return
        # The silence check runs once a minute, not every poll: a stat per 0.2 s would be needless.
        if timeout is None or time.monotonic() - run["checked"] < PROGRESS_POLL_SECONDS:
            return
        run["checked"] = time.monotonic()
        # The runner writes a line per iteration, so the log's modification time is its heartbeat. A log that someone
        # moved or deleted mid-run is no reason to crash a three-day queue: skip the check until it is back.
        try:
            silent = time.time() - run["log"].stat().st_mtime
        except FileNotFoundError:
            return
        # Silent that long, and running at least that long: a stall. Stacks first, then the kill.
        if silent > timeout and elapsed > timeout:
            run["killed"], run["reason"] = "stalled", f"no log output for {timeout:g} s"
            stall_group(run["proc"])

    def ready(self, cell: Cell) -> str:
        """Whether a cell may start.

        "ready" when every dependency is done, "wait" while one is queued or running, "blocked" when one is neither
        (it failed for good, or was left out of this invocation).
        """
        # Each dependency.
        verdict = "ready"
        for dependency in [c for c in self.manifest.cells if c.name in cell.depends_on]:
            # Done is what we want.
            if self.state(dependency) == "done":
                continue
            # Still to come: wait for it.
            if dependency.name in self.running or dependency in self.pending:
                verdict = "wait"
            # Not coming: this cell cannot run.
            else:
                return "blocked"
        # Done.
        return verdict

    def take_lock(self) -> None:
        """Create the lock file atomically with this pid in it, or refuse when a live pid already holds it."""
        # Two tries: the first may meet a stale lock, which is renamed aside; the second must succeed.
        for _attempt in range(2):
            try:
                # O_EXCL makes create-if-absent one step, so two orchestrators started together cannot both win.
                descriptor = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            except FileExistsError:
                # Someone holds it: read the pid, treating anything that is not an integer as a dead holder.
                text = self.lock_path.read_text().strip()
                try:
                    holder = int(text)
                except ValueError:
                    holder = 0
                if pid_alive(holder):
                    raise SystemExit(f"{self.lock_path} says pid {text} is running {self.manifest.name}") from None
                # Stale: rename it aside (never delete, so the record of the dead invocation stays) and try again. The
                # rename can find the file gone when another orchestrator moved it first; the retry then settles it.
                aside = self.lock_path.with_name(f"{self.lock_path.name}.stale.{datetime.datetime.now():%Y%m%d_%H%M%S}")
                try:
                    os.rename(self.lock_path, aside)
                    print(f"{now()} stale lock (pid {text!r}) renamed to {aside}", flush=True)
                except FileNotFoundError:
                    pass
                continue
            # Ours: write the pid and stop.
            with os.fdopen(descriptor, "w") as handle:
                handle.write(str(os.getpid()))
            return
        # Lost the race twice (another orchestrator took it between the removal and the retry).
        raise SystemExit(f"{self.lock_path} could not be taken for {self.manifest.name}")

    def run(self, cells: list[Cell]) -> int:
        """Run the queue until every selected cell is done, blocked or failed; the exit code says which."""
        # The folder the logs, the ledger and the runs go to.
        self.results.mkdir(parents=True, exist_ok=True)
        # One orchestrator per manifest: a lock naming a live pid means another invocation owns these cells.
        self.take_lock()
        # The watchdog's settings, printed once so the log of a run says what its cells could be killed by.
        budget = self.manifest.budget
        print(
            f"watchdog: progress_timeout {budget['progress_timeout']} s of log silence, "
            f"max_hours_per_cell {budget['max_hours_per_cell']} h",
            flush=True,
        )
        # The thermal settings in use, so the run log says how the queue is paced.
        print(
            f"thermal: cooldown {budget['cooldown_seconds']:g} s after every cell, "
            f"gate {'on' if budget['thermal_gate'] else 'off'}, recheck {budget['thermal_recheck_seconds']:g} s, "
            f"sample {budget['thermal_sample_seconds']} s, hold limit {budget['thermal_hold_limit_seconds']:g} s",
            flush=True,
        )
        # Keep the machine awake for the whole queue: training, cooldowns and the moves between cells.
        self.keep_awake()
        # With the lock held, pay off any cooldown the previous invocation left unfinished.
        self.resume_cooldown()
        # Nothing of ours is running yet, so a recorded runner that is still alive is an orphan.
        self.orphans = [entry for entry in self.ledger["cells"].values() if orphan_alive(entry)]
        if self.orphans:
            pids = ", ".join(str(entry["pid"]) for entry in self.orphans)
            print(f"{now()} restart: orphaned runner(s) alive (pid {pids}); nothing starts until they end", flush=True)
        # With the lock held, a cell started by an earlier invocation that never ended died with its orchestrator.
        for name, entry in self.ledger["cells"].items():
            if entry.get("start") and not entry.get("end"):
                # The dead attempt left no duration; its log's last write is the last sign it was alive.
                log = self.results / f"{name}.log"
                # Without a log there is nothing to measure from.
                if log.exists():
                    # Seconds from the recorded start to that last write.
                    lost = log.stat().st_mtime - datetime.datetime.fromisoformat(entry["start"]).timestamp()
                    # The safety stop bounds any one attempt (none: no upper bound).
                    limit = self.manifest.budget["max_hours_per_cell"]
                    # Never negative, never more than the safety stop.
                    lost = max(lost, 0.0) if limit is None else min(max(lost, 0.0), limit * 3600)
                    # Kept beside the history: an extra history item would hide the interruption from the analysis.
                    entry["lost_seconds"] = entry.get("lost_seconds", 0.0) + lost
                entry.update({"end": entry["start"], "classification": "interrupted", "error": "orchestrator died"})
        # The cells still to run, in dependency order, minus the complete ones.
        self.pending = []
        for cell in cells:
            if self.state(cell) == "done":
                # A run that outlived its orchestrator is finished, so the ledger must say so.
                if self.once:
                    self.reconcile(cell.name)
                print(f"skip {cell.name}: complete", flush=True)
            else:
                self.pending.append(cell)
        # Ctrl-C and SIGTERM set a flag; the loop terminates the cells and writes the ledger before exiting.
        previous = {
            sig: signal.signal(sig, lambda signum, _frame: setattr(self, "signalled", signum))
            for sig in (signal.SIGINT, signal.SIGTERM)
        }
        # The loop.
        try:
            while self.pending or self.running:
                # The user asked to stop.
                if self.signalled is not None:
                    self.interrupt()
                    raise SystemExit(130)
                # Launch what fits, unless the queue has been stopped.
                self.launch_ready()
                # Nothing running and nothing launchable: the rest waits on cells that will never run.
                if not self.running and (self.stop or not self.pending):
                    break
                # Look at the running cells.
                self.poll()
                # The sleep assertion still alive, any sleep counted, and the escalation line watched.
                self.keep_awake()
                self.note_sleep()
                self.escalate()
                # Rest.
                time.sleep(POLL_SECONDS)
        finally:
            # The previous handlers back, and the lock released.
            for sig, handler in previous.items():
                signal.signal(sig, handler)
            # The sleep assertion ends with the queue (it would also end with this process, through -w).
            if self.caffeinate is not None and self.caffeinate.poll() is None:
                self.caffeinate.terminate()
                # Wait for it, so the final report says "off" for certain.
                self.caffeinate.wait(timeout=10)
            self.lock_path.unlink(missing_ok=True)
        # The manifest's own hooks, once: the first invocation in which everything is complete.
        if self.ledger.get("analysis") is None and all(self.state(cell) == "done" for cell in self.manifest.cells):
            self.ledger["analysis"] = self.analyse(
                self.manifest.analysis["after_manifest"], {"run": str(self.results), "cell": ""}
            )
        self.save()
        # The outcome.
        print(self.report(), flush=True)
        if self.stop == "refused":
            return 3
        # Paused for heat: some cells are still pending, and a rerun resumes them.
        if self.stop == "thermal":
            return EXIT_THERMAL
        return 0 if all(self.state(cell) == "done" for cell in cells) else 1

    def launch_ready(self) -> None:
        """Start pending cells whose dependencies are done, up to the concurrency limit, in order."""
        # Each pending cell, in order (a copy: launching removes entries).
        for cell in list(self.pending):
            # The queue is full or stopped.
            if self.stop or len(self.running) >= self.max_concurrent:
                return
            # Its dependencies.
            readiness = self.ready(cell)
            # A dependency failed for good: this cell cannot run.
            if readiness == "blocked":
                self.pending.remove(cell)
                entry = self.record(cell)
                entry.update({"classification": "blocked", "error": "a dependency did not complete", "end": now()})
                print(f"{now()} blocked {cell.name}", flush=True)
                self.save()
                continue
            # Waiting on a running dependency.
            if readiness == "wait":
                continue
            # An orphaned runner (its orchestrator died) still writing: record it and start nothing beside it.
            held = locked_folder(self.results, cell.name)
            previous = self.ledger["cells"].get(cell.name, {})
            if held is None and orphan_alive(previous):
                held = f"pid {previous['pid']}"
            if held is not None:
                self.pending.remove(cell)
                entry = self.record(cell)
                entry.update({"classification": BUSY, "error": f"{FOLDER_LOCKED}: {held}", "end": now()})
                print(f"{now()} busy {cell.name}: {held} is in use by another process", flush=True)
                self.save()
                continue
            # The one retry is used: the cell is missing, whatever flag was passed.
            if self.once and failures(previous) >= 2:
                self.pending.remove(cell)
                self.mark_missing(self.record(cell), cell.name)
                self.save()
                continue
            # A start from scratch after an earlier attempt needs a decision: the manifest's or the person's.
            restart = self.fresh_restart(cell)
            if restart is not None and restart["authorised_by"] is None:
                self.pending.remove(cell)
                # The old folder and why the last attempt ended (a lost checkpoint is named there).
                error = (
                    f"fresh restart not authorised ({restart['old_folder']}; {restart['reason']}); "
                    "pass --allow-fresh-restart"
                )
                self.record(cell).update({"classification": "refused", "error": error, "end": now()})
                print(f"{now()} refused {cell.name}: {error}", flush=True)
                self.save()
                continue
            # The orchestrator's own disk check, before the runner's.
            minimum = self.manifest.budget["min_free_gb"]
            if minimum is not None and shutil.disk_usage(self.results).free / 1e9 < minimum:
                self.pending.remove(cell)
                entry = self.record(cell)
                entry.update({"classification": "refused", "error": f"under {minimum} GB free", "end": now()})
                self.stop = "refused"
                print(f"{now()} refused {cell.name}: under {minimum} GB free", flush=True)
                self.save()
                return
            # The escalation line first (an alert only), then the experiment's budget, at the launch boundary only.
            self.escalate(cell)
            over = self.over_budget(cell)
            if over is not None:
                # Kept beside the cells, so a retry or a suspension the cell owes keeps its own classification.
                record = {"time": now(), "cell": cell.name, "reason": over}
                self.ledger.setdefault("budget_refusals", []).append(record)
                # The whole queue stops: a later, cheaper cell must not jump the registered order.
                self.stop = "refused"
                # Said on the console too.
                print(f"{now()} refused {cell.name}: {over}", flush=True)
                # The ledger and the status file are written at once.
                self.save()
                # Nothing more is launched in this pass.
                return
            # The cooldown and the thermal gate stand between a ready cell and its start.
            if not self.gate_open():
                return
            # Go.
            self.pending.remove(cell)
            self.launch(cell)

    def interrupt(self) -> None:
        """Terminate every running cell's process group, record them as interrupted, write the ledger."""
        print(f"{now()} interrupted: stopping {len(self.running)} running cell(s)", flush=True)
        # Each running cell.
        for name, run in list(self.running.items()):
            run["killed"], run["reason"] = "interrupted", "stopped by the user"
            terminate_group(run["proc"])
            self.finish(name)
        # Written by finish(); once more in case nothing was running.
        self.save()


def dry_run(orchestrator: Orchestrator, cells: list[Cell]) -> float:
    """Print the cells, their commands, the order and the estimates; return the total estimated hours."""
    # The manifest.
    manifest = orchestrator.manifest
    print(f"{manifest.name}: {len(cells)} cell(s), status {manifest.status}, sha256 {manifest.sha256[:12]}")
    # The total.
    total = 0.0
    # Each cell in dependency order.
    for index, cell in enumerate(cells, 1):
        hours = estimate_hours(cell, orchestrator.seconds_per_iteration)
        state = orchestrator.state(cell)
        # A complete cell costs nothing more, so a resume is never refused for work already finished.
        total += 0.0 if state == "done" else hours
        after = f" after {', '.join(cell.depends_on)}" if cell.depends_on else ""
        print(f"\n{index}. {cell.name} [{cell.group} {cell.role}] {hours:.2f} h{after} ({state})")
        print("   " + shlex.join([*orchestrator.runner, *cell.args]))
    # The total against the budget.
    budget = manifest.budget["max_hours"]
    print(f"\nEstimated total {total:.2f} h to run" + (f" of budget {budget:g} h" if budget is not None else ""))
    return total


def select(manifest: Manifest, only: list[str], skip: list[str]) -> list[Cell]:
    """The cells --only and --skip leave (either may name a cell or a group); unknown names are an error."""
    # Every name that exists.
    known = {c.name for c in manifest.cells} | {c.group for c in manifest.cells}
    for name in [*only, *skip]:
        if name not in known:
            raise SystemExit(f"{name!r} is neither a cell nor a group of {manifest.name}")
    # Filter.
    chosen = [c for c in manifest.cells if not only or c.name in only or c.group in only]
    return [c for c in chosen if c.name not in skip and c.group not in skip]


def main(argv: list[str] | None = None) -> int:
    """Parse the flags, load the manifest, then report, dry-run or run."""
    # The flags.
    parser = argparse.ArgumentParser(description="Run an experiment manifest as a queue of run_comparison.py cells")
    parser.add_argument("manifest", help="the manifest YAML file")
    parser.add_argument(
        "--dry-run", action="store_true", help="print the cells, commands, order and estimates; run nothing"
    )
    parser.add_argument(
        "--status", action="store_true", help="print the progress report and write it next to the ledger"
    )
    parser.add_argument("--only", nargs="+", default=[], metavar="NAME", help="run only these cells or groups")
    parser.add_argument("--skip", nargs="+", default=[], metavar="NAME", help="leave these cells or groups out")
    parser.add_argument(
        "--max-concurrent", type=int, default=None, help="cells at once (default: the manifest's budget)"
    )
    parser.add_argument("--results", default="results", help="where runs, logs, the ledger and the report go")
    parser.add_argument(
        "--seconds-per-iteration",
        type=float,
        default=None,
        help="cost model: estimate each cell as this times its iterations plus its extension cap (the profiler's warm "
        "median, e.g. 4.41 for 64 games on 6 workers) instead of the manifest's estimated_hours",
    )
    parser.add_argument(
        "--runner", default=DEFAULT_RUNNER, help=f"the command before each cell's flags (default: {DEFAULT_RUNNER!r})"
    )
    parser.add_argument(
        # The person's decision, for this invocation.
        "--allow-fresh-restart",
        action="store_true",
        help="start a cell from scratch again (new run folder) when it has nothing to resume and the manifest's "
        "retry policy does not authorise it",
    )
    parser.add_argument(
        "--resume-from",
        choices=("latest", "previous"),
        default="latest",
        help="previous: let resumed cells recover from the checkpoint before a damaged or missing latest one "
        "(recorded in the run folder and the ledger; select cells with --only)",
    )
    args = parser.parse_args(argv)
    # The manifest, validated and expanded.
    manifest = load_manifest(args.manifest)
    # Where everything goes (absolute, because the cells run from the repository root).
    results = Path(args.results).resolve()
    # The queue.
    concurrent = manifest.budget["max_concurrent"] if args.max_concurrent is None else args.max_concurrent
    # Zero or fewer cells at once would spin forever launching nothing.
    if concurrent < 1:
        raise SystemExit("--max-concurrent must be at least 1")
    orchestrator = Orchestrator(manifest, results, args.runner, concurrent, args.seconds_per_iteration)
    orchestrator.resume_previous = args.resume_from == "previous"
    orchestrator.allow_fresh_restart = args.allow_fresh_restart
    # The report alone.
    if args.status:
        orchestrator.results.mkdir(parents=True, exist_ok=True)
        orchestrator.status_path.write_text(orchestrator.report())
        print(orchestrator.report())
        return 0
    # A confirmatory manifest is frozen once its ledger exists: a changed file is refused, not silently run.
    recorded = orchestrator.ledger.get("manifest", {}).get("sha256")
    if recorded is not None and recorded != manifest.sha256:
        if manifest.status == "confirmatory":
            raise SystemExit(
                f"{manifest.path} is confirmatory and has changed since its ledger recorded sha256 {recorded[:12]} "
                f"(now {manifest.sha256[:12]}); a confirmatory manifest is frozen once it has started"
            )
        orchestrator.ledger["manifest_changed_from"] = recorded
    # The cells asked for.
    cells = select(manifest, args.only, args.skip)
    # The plan and its cost.
    total = dry_run(orchestrator, cells)
    budget = manifest.budget["max_hours"]
    if budget is not None and total > budget:
        raise SystemExit(f"refused: the estimate {total:.2f} h exceeds budget.max_hours {budget:g}")
    # A dry run stops here.
    if args.dry_run:
        return 0
    # Run.
    return orchestrator.run(cells)


# The script's entry point.
if __name__ == "__main__":
    raise SystemExit(main())
