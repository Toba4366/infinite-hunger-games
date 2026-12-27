"""Shared helpers for the hunt 1 passive and stagnation-metric analyses (lane L2).

Everything here is read-only. It reuses the tables written by the retro_curriculum lane
(iterations.csv, lessons.csv, runs.csv) so the 99 runs are not parsed twice, and adds one reader for the extra
per-update fields (return, episode length) that those tables did not keep.
Status: retrospective and exploratory. Nothing computed with these helpers is a confirmatory result.
"""

import glob  # finds the learning.json file inside a run folder
import json  # reads learning.json
import os  # builds file paths

import numpy as np  # arrays and rolling-window arithmetic
import pandas as pd  # tables

# The experiment that produced each run, in the order the owner names them; used for the develop/check split.
DEVELOP_EXPERIMENTS = ("6A", "6B", "6C", "6D")  # the runs on which candidate parameters may be chosen
CHECK_EXPERIMENTS = ("6F",)  # the runs that are only looked at after the parameters are chosen


def read_tables(folder):
    """Read the three retro_curriculum tables from `folder` and return (iterations, lessons, runs)."""
    # The per-update table is large, so let pandas infer the column types in one pass.
    it = pd.read_csv(os.path.join(folder, "iterations.csv"), low_memory=False)
    # The per-lesson table: one row per lesson a run entered.
    led = pd.read_csv(os.path.join(folder, "lessons.csv"), low_memory=False)
    # The per-run table: arm, seed, batch size, schedule, outcome.
    runs = pd.read_csv(os.path.join(folder, "runs.csv"))
    # Attach the experiment name (6A to 6F) to every lesson row so lessons can be split by experiment.
    led = led.merge(runs[["run", "exp", "games_per_update", "schedule", "target_kl"]], on="run", how="left")
    # Hand the three tables back.
    return it, led, runs


def lesson_slice(it_by_run, run, entry, length):
    """Return the update rows of one lesson, in order, from a dictionary of per-run tables."""
    # The per-run table, already sorted by update number.
    table = it_by_run[run]
    # Keep the updates from the lesson's entry for `length` updates (the ledger counts them this way).
    mask = (table["iteration"] >= entry) & (table["iteration"] < entry + length)
    # Return the lesson's rows with a fresh 0..n-1 index, so position equals "updates since entry".
    return table[mask].reset_index(drop=True)


def split_by_run(it):
    """Split the big per-update table into a dictionary {run name: that run's rows sorted by update}."""
    # Group once, instead of filtering the big table for every lesson.
    return {name: grp.sort_values("iteration") for name, grp in it.groupby("run")}


def read_extra_fields(results, run):
    """Read the return, episode length, kills and validation win rate of every update of one run.

    The retro_curriculum tables kept the window statistic, entropy, the losses and the rate, but not the mean
    return or the mean episode length; both are in learning.json and are needed to ask whether a learner that does
    not hunt is still surviving and winning.
    """
    # The PPO folder sits one level below runs/ and its name starts with ppo.
    path = glob.glob(os.path.join(results, run, "runs", "ppo*", "learning.json"))[0]
    # Load the list of per-update dictionaries.
    rows = json.load(open(path))
    # Pull the four fields into a table indexed by the same update number the other tables use.
    return pd.DataFrame(
        {
            "iteration": [r["iteration"] for r in rows],  # update number counted from 0
            "mean_score": [r.get("mean_score") for r in rows],  # mean episode return of the training games
            "mean_length": [r.get("mean_length") for r in rows],  # mean ticks survived in the training games
            "kills": [r.get("kills") for r in rows],  # kills per learner copy per game
            "val_win_rate": [r.get("val_win_rate") for r in rows],  # win rate on the six validation games
        }
    )


def rolling_mean(values, width):
    """Mean of each trailing window of `width` values; the first `width - 1` entries are NaN."""
    # Not enough values for even one window: all NaN.
    if len(values) < width:
        # A NaN array of the right length.
        return np.full(len(values), np.nan)
    # A running sum lets every window mean be found with one subtraction.
    csum = np.cumsum(np.insert(np.asarray(values, dtype=float), 0, 0.0))
    # Window sums are differences of the running sum `width` apart; dividing gives means.
    means = (csum[width:] - csum[:-width]) / width
    # Pad the front with NaN so the output lines up with the input.
    return np.concatenate([np.full(width - 1, np.nan), means])


def safe_mean(values):
    """Mean that ignores NaN and returns NaN for an empty selection (no warning)."""
    # Turn into a float array so NaN is understood.
    arr = np.asarray(values, dtype=float)
    # Drop the missing values.
    arr = arr[~np.isnan(arr)]
    # An empty selection has no mean.
    return float(arr.mean()) if len(arr) else float("nan")
