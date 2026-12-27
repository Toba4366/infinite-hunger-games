"""Descriptive counts from the retention records, to ground a definition of catastrophic forgetting (lane L2).

After every promotion the trainer replays RETENTION games (5) of every lesson passed so far and records the metric
that lesson is judged on, next to its bar (`extra_retention` in learning.json). A cell is "below bar" when the replay
scored under the bar. Five games are very few: a learner at exactly the bar scores below it about half the time. This
script therefore compares the below-bar share of the lesson just passed (age 0, which cannot have been forgotten yet)
with the share for older lessons (age 1, 2, 3 or more). Only a share that rises with age could be forgetting.

Usage: nice -n 19 python3 -I retention_counts.py --tables TABLES --results results --out OUT
Status: retrospective, exploratory.
"""

import argparse  # command-line options
import glob  # finds each run's learning.json
import importlib.util  # loads the sibling module without touching sys.path
import json  # reads learning.json
import os  # path joins

import pandas as pd  # tables

# Load h1_common.py from this script's folder (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "h1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "h1_common.py")
)
# An empty module object built from that specification.
h1 = importlib.util.module_from_spec(_spec)
# Execute the file's code into the module object.
_spec.loader.exec_module(h1)


def retention_cells(path, run):
    """Return one dict per (promotion row, earlier lesson) cell of one run's retention records."""
    # Load the per-update records.
    rows = json.load(open(path))
    # The cells to return.
    cells = []
    # Only the updates at which a promotion happened carry a retention record.
    for r in rows:
        # The record: lesson name -> {judged, threshold, games, ...}.
        ret = r.get("extra_retention")
        # Skip updates without one.
        if not ret:
            # Next update.
            continue
        # The lessons in ladder order; the last one is the lesson just passed.
        names = list(ret.keys())
        # Walk them with their position.
        for pos, name in enumerate(names):
            # Age 0 is the lesson just passed; larger is older.
            age = len(names) - 1 - pos
            # Record the cell.
            cells.append(
                {
                    "run": run,  # run folder name
                    "update": r["iteration"],  # the update at which the retention check ran
                    "lesson": name,  # the lesson replayed
                    "age": age,  # promotions since that lesson was passed
                    "judged": ret[name]["judged"],  # the replayed score
                    "threshold": ret[name]["threshold"],  # the bar it is compared with
                    "games": ret[name].get("games", 5),  # games replayed
                }
            )
    # Hand back the cells.
    return cells


def main():
    """Read every run's retention records and write the below-bar share by age and by schedule kind."""
    # Options.
    ap = argparse.ArgumentParser()
    # Folder with the retro_curriculum tables (for the run list and schedule kind).
    ap.add_argument("--tables", required=True)
    # The results/ folder.
    ap.add_argument("--results", required=True)
    # Output folder.
    ap.add_argument("--out", required=True)
    # Parse.
    args = ap.parse_args()
    # Make sure the output folder exists.
    os.makedirs(args.out, exist_ok=True)
    # The run table gives each run's schedule kind.
    runs = pd.read_csv(os.path.join(args.tables, "runs.csv"))
    # All cells.
    cells = []
    # Walk the runs.
    for _, r in runs.iterrows():
        # Find the run's learning.json.
        path = glob.glob(os.path.join(args.results, r["run"], "runs", "ppo*", "learning.json"))[0]
        # Add its cells.
        cells += retention_cells(path, r["run"])
    # One table.
    tab = pd.DataFrame(cells).merge(runs[["run", "exp", "schedule"]], on="run")
    # A cell is below bar when the replay scored under the bar (floating point tolerance).
    tab["below"] = tab["judged"] < tab["threshold"] - 1e-9
    # Group ages: 0, 1, 2, 3 or more.
    tab["age_group"] = tab["age"].clip(upper=3)
    # Below-bar share by age group and schedule kind.
    out = tab.groupby(["schedule", "age_group"]).agg(cells=("below", "size"), below=("below", "sum")).reset_index()
    # The share as a column.
    out["share_below"] = out["below"] / out["cells"]
    # Save the grouped table.
    out.to_csv(os.path.join(args.out, "retention_below_by_age.csv"), index=False, float_format="%.4g")
    # The same pooled over schedule kinds.
    pooled = tab.groupby("age_group").agg(cells=("below", "size"), below=("below", "sum")).reset_index()
    # The share as a column.
    pooled["share_below"] = pooled["below"] / pooled["cells"]
    # Save it.
    pooled.to_csv(os.path.join(args.out, "retention_below_pooled.csv"), index=False, float_format="%.4g")
    # Severe drops: replay under half the bar, a stricter reading of forgetting than the bar itself.
    tab["severe"] = tab["judged"] < 0.5 * tab["threshold"]
    # Severe share by age group.
    sev = tab.groupby("age_group").agg(cells=("severe", "size"), severe=("severe", "sum")).reset_index()
    # The share as a column.
    sev["share_severe"] = sev["severe"] / sev["cells"]
    # Save it.
    sev.to_csv(os.path.join(args.out, "retention_severe_by_age.csv"), index=False, float_format="%.4g")
    # A line on the screen.
    print(f"{len(tab)} retention cells from {tab['run'].nunique()} runs")


# Run main only when the file is executed, not when it is imported.
if __name__ == "__main__":
    # Start.
    main()
