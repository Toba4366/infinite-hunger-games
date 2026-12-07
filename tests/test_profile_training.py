"""Tests for the benchmark instrument: the --quick run writes its two files with the expected columns, in time."""

# The environment the subprocess inherits.
import os

# The script runs as a subprocess, the way a person runs it (spawned workers need a real __main__).
import subprocess

# The same interpreter pytest runs under.
import sys

# Timing the run.
import time

# Paths.
from pathlib import Path

# Reading the table back.
import pandas as pd

# The repo root and the script.
ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "experiments" / "profile_training.py"
# Every column a row of profile.csv carries, in order: the cell, the pool, the phases, throughput, resources, machine.
COLUMNS = (
    "games workers rep iteration phase pool_init_s pool_timer rollout_s validation_s update_s total_s games_per_s "
    "env_steps env_steps_per_s steps_method peak_rss_mb cpu_util machine cpus python numpy"
).split()


def test_quick_profile_writes_csv_and_md_in_under_a_minute(tmp_path):
    """`--quick` (16 games, 2 workers, 1 rep, 2 iterations) finishes inside 60 s and writes both files."""
    # The run, with the repo root importable and no plot windows.
    env = {**os.environ, "PYTHONPATH": str(ROOT), "MPLBACKEND": "Agg"}
    # Time it from the outside.
    start = time.perf_counter()
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--quick", "--out", str(tmp_path)],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )
    elapsed = time.perf_counter() - start
    # It ran, in time, and said so in one line.
    assert result.returncode == 0, result.stderr
    assert elapsed < 60
    assert result.stdout.strip().splitlines()[-1].startswith("profile: 16 games x 2 workers")
    # The table: one row per iteration of the one cell, every column, cold then warm.
    frame = pd.read_csv(tmp_path / "profile.csv")
    assert list(frame.columns) == COLUMNS
    assert len(frame) == 2
    assert list(frame["phase"]) == ["cold", "warm"]
    # The cell is the quick one.
    assert (frame["games"] == 16).all() and (frame["workers"] == 2).all()
    # The phases add up to less than the total, and the throughput figures are positive.
    assert ((frame["rollout_s"] + frame["validation_s"] + frame["update_s"]) <= frame["total_s"]).all()
    assert (frame["games_per_s"] > 0).all() and (frame["env_steps"] > 0).all()
    # The steps were counted per tick in the workers, not estimated.
    assert (frame["steps_method"] == "ticks x alive tributes").all()
    # The pool start-up was timed once, on the cold row.
    assert frame.loc[0, "pool_init_s"] > 0 and frame.loc[1, "pool_init_s"] == 0
    # The page has its sections.
    page = (tmp_path / "profile.md").read_text()
    assert "## Warm iterations" in page and "## Cold iterations" in page and "## Pool start-up" in page
