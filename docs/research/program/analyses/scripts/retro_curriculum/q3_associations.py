"""Q3: associations between the learning rate, KL, entropy and update size, using only what the runs recorded.

Recorded per update: the policy rate, the normalised entropy, the policy and value losses, the number of optimiser
passes completed and whether the target-KL stop fired, and (only in runs with a KL monitor) the approximate KL. Not
recorded: clip fraction, gradient norm, the size of the parameter change. The proxies used here for "update size" are
the update-to-update change in normalised entropy (the policy moved) and the absolute policy loss (weak).

Inside a lesson the schedule's rate is a fixed function of the updates since promotion, so the rate and the time in
lesson are perfectly collinear in schedule runs. The only way to separate them with existing data is to compare a
schedule arm with a constant-rate arm at the same time since entry (a difference of differences). That is what this
script does. Retrospective and exploratory; the two kinds of arm were not randomised against each other within every
experiment, and lessons are not independent within a run.

Usage: python3 -I q3_associations.py --tables OUT
Writes OUT/q3_entropy_slope.csv, q3_drift_by_band.csv, q3_kl_by_band.csv.
"""

import argparse  # command-line options
import importlib.util  # loads the sibling module without touching sys.path
import os  # path joins

import numpy as np  # arithmetic
import pandas as pd  # tables

# Load common.py from the folder of this script (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py")
)
common = importlib.util.module_from_spec(_spec)  # an empty module object
_spec.loader.exec_module(common)  # run common.py inside it

# Arm groups: decay-0.005 schedule at 64 games, constant at 64 games without a KL stop, and the two with a KL stop.
GROUPS = {
    "sched64": ["decay_fast", "d_sched", "f_s64"],
    "const64": ["control", "d_control", "f_c64"],
    "sched128": ["f_s128"],
    "const128": ["f_c128"],
    "sched64+KL": ["d_both"],
    "const64+KL": ["d_kl"],
}
# Time-since-entry bands (updates after entering the lesson) and the labels used in the tables.
EDGES = [-1, 99, 299, 459, 699, 999]
# Labels of the five bands, in the same order as the edges.
LABELS = ["0-99", "100-299", "300-459", "460-699", "700-999"]


def group_of(arm):
    """Return the group label of an arm, or None if the arm is not in GROUPS."""
    # Look through each group's list of arms.
    for name, arms in GROUPS.items():
        # Is this arm one of the arms in this group?
        if arm in arms:
            # Hand back the group's name.
            return name
    # The arm is in no group.
    return None


def lesson_frames(it, led):
    """Return a list of (group, run, lesson, DataFrame with t, lr, ent_norm, kl, ...) for every non-final lesson."""
    # Index the iteration table by run.
    by_run = {k: v.sort_values("iteration") for k, v in it.groupby("run")}
    # Start an empty list that will hold one entry per usable lesson.
    out = []
    # Go through every lesson entry of the ledger, in the order the trainer recorded them.
    for _, r in led.iterrows():
        # Group of this arm; skip other arms and the open-ended final lesson.
        g = group_of(r["arm"])
        # Skip arms outside the groups, and the open-ended final lesson (generalise).
        if g is None or r["lesson"] == "generalise":
            # Move on to the next lesson entry.
            continue
        # All update rows of this lesson's run, in time order.
        run_it = by_run[r["run"]]
        # Select this lesson's updates by iteration range; copy so the new columns do not touch the run table.
        x = run_it[(run_it["iteration"] >= r["entry"]) & (run_it["iteration"] < r["entry"] + r["length"])].copy()
        # Time since entry, and the change in normalised entropy from the previous update.
        x["t"] = x["iteration"] - r["entry"]
        # Change in normalised entropy since the previous update, a proxy for how far the policy moved.
        x["d_ent"] = x["ent_norm"].diff()
        # Store the group, run, lesson name and the lesson's updates.
        out.append((g, r["run"], r["lesson"], x))
    # Give the caller the list of lessons.
    return out


def entropy_slope(frames):
    """Per lesson, the least-squares slope of normalised entropy per 100 updates early (0-199) and late (460 on)."""
    # Start an empty list that will hold one row per lesson.
    rows = []
    # Go through every lesson.
    for g, run, lesson, x in frames:
        # Only lessons that lasted at least 560 updates have a late segment of 100 or more updates.
        if len(x) < 560:
            # Move on to the next lesson without a row.
            continue
        # Early and late segments.
        early, late = x[x["t"] < 200], x[x["t"] >= 460]
        # Slopes per 100 updates (np.polyfit returns slope first).
        s_e = np.polyfit(early["t"], early["ent_norm"], 1)[0] * 100
        # Slope of the late segment, also per 100 updates.
        s_l = np.polyfit(late["t"], late["ent_norm"], 1)[0] * 100
        # Record the slopes and the mean rate of each segment.
        rows.append(
            {
                "group": g,
                "run": run,
                "lesson": lesson,
                "length": len(x),
                "slope_early": s_e,
                "slope_late": s_l,
                "lr_early": early["lr"].mean(),
                "lr_late": late["lr"].mean(),
            }
        )
    # Turn the rows into a per-lesson table.
    per = pd.DataFrame(rows)
    # Late slope minus early slope: how much the entropy trend changed within the lesson.
    per["change"] = per["slope_late"] - per["slope_early"]
    # Summarise by group: lesson count, run count and medians.
    summ = (
        per.groupby("group")
        .agg(
            lessons=("run", "size"),
            runs=("run", "nunique"),
            median_slope_early=("slope_early", "median"),
            median_slope_late=("slope_late", "median"),
            median_change=("change", "median"),
            median_lr_late=("lr_late", "median"),
        )
        .reset_index()
    )
    # Give back the per-lesson table and the group summary.
    return per, summ


def drift_by_band(frames):
    """Median over lessons of mean |change in normalised entropy| and mean |policy loss|, by group and time band."""
    # Collected rows, one per (lesson, band).
    rows = []
    # Go through every lesson.
    for g, run, lesson, x in frames:
        # Assign each update to a time band by its time since entry.
        band = pd.cut(x["t"], EDGES, labels=LABELS)
        # Summaries per band within the lesson.
        for b, y in x.groupby(band, observed=True):
            # Require at least 20 updates for a stable mean.
            if len(y) >= 20:
                # Record this lesson-band's mean absolute entropy change, policy loss, rate and entropy.
                rows.append(
                    {
                        "group": g,
                        "run": run,
                        "lesson": lesson,
                        "band": b,
                        "drift": y["d_ent"].abs().mean(),
                        "abs_policy_loss": y["policy_loss"].abs().mean(),
                        "lr": y["lr"].mean(),
                        "ent_norm": y["ent_norm"].mean(),
                    }
                )
    # Turn the rows into a table with one row per lesson and band.
    per = pd.DataFrame(rows)
    # Medians over lessons, with the number of lessons contributing.
    return (
        per.groupby(["group", "band"], observed=True)
        .agg(
            lessons=("run", "size"),
            runs=("run", "nunique"),
            median_drift=("drift", "median"),
            median_abs_policy_loss=("abs_policy_loss", "median"),
            median_lr=("lr", "median"),
            median_ent_norm=("ent_norm", "median"),
        )
        .reset_index()
    )


def kl_by_band(frames):
    """For arms with a KL monitor: median KL, share of updates stopped early, mean passes done, by group and band."""
    # Start an empty list that will hold one row per lesson and band.
    rows = []
    # Walk the lessons of the KL arms only.
    for g, run, lesson, x in frames:
        # Keep only groups whose name contains KL, because only they recorded the KL.
        if "KL" not in g:
            # Move on to the next lesson.
            continue
        # Assign each update to a time band by its time since entry.
        band = pd.cut(x["t"], EDGES, labels=LABELS)
        # Summaries per band.
        for b, y in x.groupby(band, observed=True):
            # Require at least 20 updates.
            if len(y) >= 20:
                # Record the band's median KL, early-stop share, mean passes done and mean rate.
                rows.append(
                    {
                        "group": g,
                        "run": run,
                        "lesson": lesson,
                        "band": b,
                        "kl_median": y["kl"].median(),
                        "stop_share": y["early_stopped"].astype(float).mean(),
                        "epochs_mean": y["epochs_done"].mean(),
                        "lr": y["lr"].mean(),
                    }
                )
    # Turn the rows into a table with one row per lesson and band.
    per = pd.DataFrame(rows)
    # Medians over lessons.
    return (
        per.groupby(["group", "band"], observed=True)
        .agg(
            lessons=("run", "size"),
            runs=("run", "nunique"),
            median_kl=("kl_median", "median"),
            median_stop_share=("stop_share", "median"),
            median_epochs=("epochs_mean", "median"),
            median_lr=("lr", "median"),
        )
        .reset_index()
    )


def main():
    """Run the analysis and write the CSVs."""
    # Create the command-line parser.
    ap = argparse.ArgumentParser()
    # --tables is the folder that build_tables.py wrote its CSV files into.
    ap.add_argument("--tables", required=True)
    # Read what the user typed on the command line.
    args = ap.parse_args()
    # Read the iteration and lesson tables; the runs table is not needed here.
    it, led, _ = common.read_tables(args.tables)
    # Cut the tables into one frame per lesson, for the groups defined above.
    frames = lesson_frames(it, led)
    # Entropy slope per lesson, and summarised by group.
    per, summ = entropy_slope(frames)
    # Drift (entropy change and policy loss) by time band.
    drift = drift_by_band(frames)
    # KL by time band.
    kl = kl_by_band(frames)
    # Write the per-lesson entropy slopes.
    common.write_csv(per, os.path.join(args.tables, "q3_entropy_slope_per_lesson.csv"))
    # Write the group summary of the entropy slopes.
    common.write_csv(summ, os.path.join(args.tables, "q3_entropy_slope.csv"))
    # Write the drift table.
    common.write_csv(drift, os.path.join(args.tables, "q3_drift_by_band.csv"))
    # Write the KL table.
    common.write_csv(kl, os.path.join(args.tables, "q3_kl_by_band.csv"))
    # Widen the pandas print settings so wide tables are not wrapped.
    pd.set_option("display.width", 250)
    # Allow up to 40 columns to be shown.
    pd.set_option("display.max_columns", 40)
    # Go through the three summary tables.
    for tab in (summ, drift, kl):
        # Print this table.
        print(tab.to_string(index=False))


# Run main only when this file is executed directly, not when another script imports it.
if __name__ == "__main__":
    # Start the analysis.
    main()
