"""Q1 and Q4a: how long the lesson schedule's rate sat below 1e-4, 3e-5 and 1e-5, and where a floor would bind.

For each candidate floor F, a floor would replace the recorded rate lr with max(lr, F). The floor binds on an update
when lr < F. This script counts those updates by arm, by lesson and by run, and measures how much the total step-size
exposure (the sum of the rates over the updates) would change. Retrospective and exploratory: the counts say how often
the floor would have been active in runs that did not have it; they do not say what training with a floor would do.

Usage: python3 -I q1_floors.py --tables OUT
Writes OUT/q1_arm.csv, q1_lesson.csv, q1_run.csv, q1_analytic.csv.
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

# Arms whose rate falls with time since a promotion (the lesson schedule) or over the run (linear, cosine).
SCHEDULED = ["decay_fast", "d_sched", "d_both", "f_s64", "f_s128", "decay_slow", "linear", "cosine"]


def floor_columns(it):
    """Add one flag column per floor (1 where the recorded rate is below the floor) and the floored rate."""
    # Go through each candidate floor (1e-4, 3e-5, 1e-5).
    for f in common.FLOORS:
        # Build the column name from the floor in scientific notation, such as below_1e-04.
        name = f"below_{f:.0e}"
        # 1 when the recorded rate is strictly below the floor, else 0.
        it[name] = (it["lr"] < f).astype(int)
        # The rate the same update would have used with the floor in place.
        it[f"floored_{f:.0e}"] = np.maximum(it["lr"], f)
    # Return the table with the new columns.
    return it


def by_run(it, runs):
    """One row per scheduled run: updates and games below each floor, and the exposure change with each floor."""
    # Start an empty list that will hold one summary row per run.
    out = []
    # Keep only the schedule arms, because the floor question is about runs whose rate falls over time.
    for run, sub in it[it["arm"].isin(SCHEDULED)].groupby("run"):
        # Read how many games this run played per update.
        g = int(runs.loc[runs["run"] == run, "games_per_update"].iloc[0])
        # Start the row with the run's identity and size.
        row = {
            "run": run,
            "arm": sub["arm"].iloc[0],
            "seed": sub["seed"].iloc[0],
            "updates": len(sub),
            "games_per_update": g,
        }
        # Lowest rate this run ever reached.
        row["lr_min"] = sub["lr"].min()
        # Repeat the counts for each candidate floor.
        for f in common.FLOORS:
            # Count the updates whose recorded rate is below this floor.
            n = int(sub[f"below_{f:.0e}"].sum())
            # Store that count in the row.
            row[f"n_below_{f:.0e}"] = n
            # Store the count as a share of all the run's updates.
            row[f"share_below_{f:.0e}"] = n / len(sub)
            # Multiply by games per update to turn updates into training games.
            row[f"games_below_{f:.0e}"] = n * g
            # Relative change in the sum of the rates if the floor had been applied.
            row[f"exposure_gain_{f:.0e}"] = sub[f"floored_{f:.0e}"].sum() / sub["lr"].sum() - 1.0
        # Add this run's row to the list.
        out.append(row)
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def by_arm(run_tab):
    """Summarise the run table by arm: number of runs touched by each floor, share of updates, exposure gain."""
    # Start an empty list that will hold one summary row per arm.
    out = []
    # Go through each arm (experimental condition) and its runs.
    for arm, sub in run_tab.groupby("arm"):
        # Start the row with the run count, the update count and the lowest rate any run reached.
        row = {"arm": arm, "runs": len(sub), "updates": int(sub["updates"].sum()), "lr_min_lowest": sub["lr_min"].min()}
        # Repeat the summary for each candidate floor.
        for f in common.FLOORS:
            # Number of runs with at least one update below the floor.
            row[f"runs_touched_{f:.0e}"] = int((sub[f"n_below_{f:.0e}"] > 0).sum())
            # Pooled share of updates below the floor.
            row[f"pooled_share_{f:.0e}"] = sub[f"n_below_{f:.0e}"].sum() / sub["updates"].sum()
            # Per-run median share (the typical run).
            row[f"median_run_share_{f:.0e}"] = sub[f"share_below_{f:.0e}"].median()
            # Largest per-run share.
            row[f"max_run_share_{f:.0e}"] = sub[f"share_below_{f:.0e}"].max()
            # Median exposure gain.
            row[f"median_exposure_gain_{f:.0e}"] = sub[f"exposure_gain_{f:.0e}"].median()
        # Add this arm's row to the list.
        out.append(row)
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def by_lesson(it, led):
    """For the decay-0.005 lesson-schedule arms pooled: per lesson, how many lessons would meet each floor."""
    # The arms with the same per-update decay of 0.005 (their rate path inside a lesson is identical).
    arms = ["decay_fast", "d_sched", "d_both", "f_s64", "f_s128"]
    # Keep only the lesson entries of those arms.
    sub = led[led["arm"].isin(arms)]
    # Start an empty list that will hold one row per lesson name.
    out = []
    # Per lesson name in curriculum order.
    for lesson in common.LESSON_ORDER:
        # Lesson entries of this lesson name, one per run that entered it.
        ls = sub[sub["lesson"] == lesson]
        # Skip lessons never entered.
        if len(ls) == 0:
            # Move on to the next lesson name.
            continue
        # Start the row with the lesson's counts, its lengths, and how many ended by patience or by the run's end.
        row = {
            "lesson": lesson,
            "lessons_entered": len(ls),
            "runs": ls["run"].nunique(),
            "median_length": ls["length"].median(),
            "max_length": ls["length"].max(),
            "forced": int(ls["forced"].sum()),
            "censored": int(ls["censored"].sum()),
        }
        # For each floor, count lessons with any update below it, and the share of the lesson's updates below it.
        for f in common.FLOORS:
            # Two lists, one entry per lesson entry: updates below the floor, and that count as a share of the lesson.
            counts, shares = [], []
            # Go through each lesson entry of this lesson, one per run.
            for _, r in ls.iterrows():
                # Select the iteration rows of this run that fall inside this lesson.
                x = it[
                    (it["run"] == r["run"])
                    & (it["iteration"] >= r["entry"])
                    & (it["iteration"] < r["entry"] + r["length"])
                ]
                # Count the updates of the lesson whose rate is below the floor.
                n = int((x["lr"] < f).sum())
                # Store the count.
                counts.append(n)
                # Store the count as a share of the lesson's updates (max with 1 avoids dividing by zero).
                shares.append(n / max(1, len(x)))
            # Number of lesson entries with at least one update below the floor.
            row[f"lessons_touched_{f:.0e}"] = int(sum(c > 0 for c in counts))
            # Mean share of the lesson's updates below the floor.
            row[f"mean_share_{f:.0e}"] = float(np.mean(shares))
            # Total updates below the floor across these lessons.
            row[f"updates_below_{f:.0e}"] = int(sum(counts))
        # Add this lesson's row to the list.
        out.append(row)
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def binding_lessons(it, led):
    """List every lesson (any scheduled arm) whose rate fell below 1e-4, with its run, seed, length and exit."""
    # Start an empty list that will hold one row per binding lesson.
    out = []
    # Walk the lessons of the scheduled arms.
    for _, r in led[led["arm"].isin(SCHEDULED)].iterrows():
        # The updates of this lesson in this run.
        x = it[(it["run"] == r["run"]) & (it["iteration"] >= r["entry"]) & (it["iteration"] < r["entry"] + r["length"])]
        # Count the updates below each of the three floors: 1e-4, 3e-5 and 1e-5.
        n4, n45, n5 = int((x["lr"] < 1e-4).sum()), int((x["lr"] < 3e-5).sum()), int((x["lr"] < 1e-5).sum())
        # Keep only lessons where the weakest floor would bind.
        if n4 > 0:
            # Record the lesson with its counts.
            out.append(
                {
                    "arm": r["arm"],
                    "seed": r["seed"],
                    "lesson": r["lesson"],
                    "length": r["length"],
                    "exit": r["exit_kind"],
                    "n_below_1e-4": n4,
                    "n_below_3e-5": n45,
                    "n_below_1e-5": n5,
                }
            )
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def analytic():
    """Time since promotion at which exp(-d t) x 1e-3 first falls below each floor, for the decays used."""
    # Start an empty list that will hold one row per (decay, floor) pair.
    out = []
    # Go through the two decays: 0.005 (6C fast, 6D, 6F) and 0.001 (6C slow).
    for d in (0.005, 0.001):
        # Go through each candidate floor.
        for f in common.FLOORS:
            # Solve 1e-3 exp(-d t) = f for t.
            t = np.log(1e-3 / f) / d
            # Store the time, with a flag for whether it fits inside the 1000-update patience limit.
            out.append({"decay": d, "floor": f, "updates_after_promotion": t, "within_patience_1000": t < 1000})
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def main():
    """Run the floor-binding analysis and write the CSVs."""
    # Create the command-line parser.
    ap = argparse.ArgumentParser()
    # --tables is the folder that build_tables.py wrote its CSV files into.
    ap.add_argument("--tables", required=True)
    # Read what the user typed on the command line.
    args = ap.parse_args()
    # Read the iterations, lessons and runs tables that build_tables.py wrote.
    it, led, runs = common.read_tables(args.tables)
    # Add the below-floor flags and floored rates to the iteration table.
    it = floor_columns(it)
    # Count updates below each floor for every scheduled run.
    run_tab = by_run(it, runs)
    # Summarise those run rows by arm.
    arm_tab = by_arm(run_tab)
    # Summarise the decay-0.005 lessons by lesson name.
    les_tab = by_lesson(it, led)
    # Compute the analytic times at which the schedule crosses each floor.
    ana = analytic()
    # List every lesson where the weakest floor (1e-4) would have bound.
    bind = binding_lessons(it, led)
    # Write the binding-lessons table.
    common.write_csv(bind, os.path.join(args.tables, "q1_binding.csv"))
    # Write the per-run table.
    common.write_csv(run_tab, os.path.join(args.tables, "q1_run.csv"))
    # Write the per-arm table.
    common.write_csv(arm_tab, os.path.join(args.tables, "q1_arm.csv"))
    # Write the per-lesson table.
    common.write_csv(les_tab, os.path.join(args.tables, "q1_lesson.csv"))
    # Write the analytic table.
    common.write_csv(ana, os.path.join(args.tables, "q1_analytic.csv"))
    # Widen the pandas print settings so wide tables are not wrapped.
    pd.set_option("display.width", 250)
    # Allow up to 40 columns to be shown.
    pd.set_option("display.max_columns", 40)
    # Print the analytic table.
    print(ana.to_string(index=False))
    # Print the per-arm table.
    print(arm_tab.to_string(index=False))
    # Print the per-lesson table.
    print(les_tab.to_string(index=False))
    # Print the binding-lessons table.
    print(bind.to_string(index=False))


# Run main only when this file is executed directly, not when another script imports it.
if __name__ == "__main__":
    # Start the analysis.
    main()
