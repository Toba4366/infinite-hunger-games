"""Build the iterations, lessons and runs tables for the retrospective curriculum analysis.

Usage: python3 -I build_tables.py --results results --out OUT
Writes OUT/iterations.csv, OUT/lessons.csv, OUT/runs.csv and prints an inventory of the recorded fields.
"""

import argparse  # command-line options
import importlib.util  # loads the sibling module without touching sys.path
import os  # path joins

import pandas as pd  # tables

# Load common.py from the folder of this script (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py")
)
common = importlib.util.module_from_spec(_spec)  # an empty module object
_spec.loader.exec_module(common)  # run common.py inside it


def main():
    """Load all runs, write the tables, print the field inventory."""
    # Create the command-line parser.
    ap = argparse.ArgumentParser()
    # --results is the folder that holds the run folders.
    ap.add_argument("--results", required=True)
    # --out is the folder that receives the tables.
    ap.add_argument("--out", required=True)
    # Read what the user typed on the command line.
    args = ap.parse_args()
    # Make sure the output folder exists.
    os.makedirs(args.out, exist_ok=True)
    # Build the three tables from all selected runs.
    it, led, runs = common.load_all(args.results)
    # Write the iterations table.
    common.write_csv(it, os.path.join(args.out, "iterations.csv"))
    # Write the lessons table.
    common.write_csv(led, os.path.join(args.out, "lessons.csv"))
    # Write the runs table.
    common.write_csv(runs, os.path.join(args.out, "runs.csv"))
    # Inventory: for each arm, how many runs, and how many iteration rows carry each optional field.
    inv = []
    # Group the iteration rows by arm.
    for arm, sub in it.groupby("arm"):
        # One row per arm with the non-null share of each field of interest.
        inv.append(
            {
                "arm": arm,
                "runs": sub["run"].nunique(),
                "rows": len(sub),
                "lr_present": sub["lr"].notna().mean(),
                "kl_present": sub["kl"].notna().mean(),
                "ent_norm_present": sub["ent_norm"].notna().mean(),
                "epochs_present": sub["epochs_done"].notna().mean(),
                "judged_present": sub["judged"].notna().mean(),
            }
        )
    # Turn the list of rows into a table and save it.
    inv = pd.DataFrame(inv)
    # Write the inventory to CSV.
    common.write_csv(inv, os.path.join(args.out, "inventory.csv"))
    # Print the inventory to the screen.
    print(inv.to_string(index=False))
    # Show the run table counts per arm.
    print(runs.groupby("arm").size().to_string())


# Run main only when this file is executed directly, not when another script imports it.
if __name__ == "__main__":
    # Start the program.
    main()
