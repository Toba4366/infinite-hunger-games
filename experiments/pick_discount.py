"""pick_discount.py - which discount the horizon sweep favoured, so the reward sweeps can run on it unattended.

The reward brief's plan is: sweep the discount first, then run the term ablations, the Pareto grid and the
schedules at the discount the sweep chose. `experiments/run_growth.sh` runs all of that in one go, so the choice
has to be made by a script rather than by a person reading the tables. This one reads every `horizon_g<discount>*`
run folder under `results/`, takes the mean tournament win rate of the cold learners in each (REINFORCE and PPO,
over every seed that ran), and prints the discount whose mean is highest. Ties go to the shorter horizon, which is
the more conservative choice (closer to the default of 0.98). With no horizon run at all it prints the fallback,
so the sweeps still run rather than crash.

    python experiments/pick_discount.py results            # prints e.g. 0.995
    python experiments/pick_discount.py results --fallback 0.995 --table   # the table it decided from
"""

# Command-line flags.
import argparse

# Parsing the discount out of a folder name.
import re

# Folder walking.
from pathlib import Path

# The results tables.
import pandas as pd

# A horizon run folder: results/horizon_g<discount>[_s<seed>]_<stamp>. The lambda crossings are a separate
# question (PPO's advantage horizon), so folders with "_lam" in the name do not match and are left out.
FOLDER = re.compile(r"^horizon_g(?P<discount>[0-9.]+)(?:_s(?P<seed>\d+))?_\d{8}_\d{6}$")


def horizon_table(results: Path) -> pd.DataFrame:
    """One row per horizon run folder: the discount, the seed and the mean cold tournament win rate."""
    # The rows to build.
    rows = []
    # Every folder whose name is a horizon run, in name order.
    for folder in sorted(results.glob("horizon_g*")):
        # Parse the discount and the seed out of the name.
        match = FOLDER.match(folder.name)
        # The run's results table.
        table = folder / "results.csv"
        # Not a horizon run (a lambda crossing, say), or a run that never wrote its table: skip it.
        if match is None or not table.exists():
            continue
        # Read the table.
        frame = pd.read_csv(table)
        # The cold learners only (imitation and warm starts do not use the discount the same way).
        cold = frame[frame["variant"].str.endswith("_cold") | frame["variant"].isin(["reinforce", "ppo"])]
        # A run without cold learners says nothing about the discount.
        if cold.empty:
            continue
        # One row: the folder, the discount, the seed (0 when the name has none) and the mean win rate.
        rows.append(
            {
                "folder": folder.name,
                "discount": float(match.group("discount")),
                "seed": int(match.group("seed") or 0),
                "win_rate": float(cold["tournament_win_rate"].mean()),
            }
        )
    # As a table (with the columns even when empty, so callers can group on them).
    return pd.DataFrame(rows, columns=["folder", "discount", "seed", "win_rate"])


def pick(table: pd.DataFrame, fallback: float) -> float:
    """The discount with the highest mean win rate over its seeds; ties to the smaller discount; fallback if empty."""
    # Nothing ran: the fallback keeps the sweeps going.
    if table.empty:
        return fallback
    # The mean win rate over seeds, per discount.
    means = table.groupby("discount")["win_rate"].mean()
    # Rank: win rate descending, then discount ascending, so a tie goes to the shorter horizon.
    ranked = means.reset_index().sort_values(["win_rate", "discount"], ascending=[False, True])
    # The top row's discount.
    return float(ranked.iloc[0]["discount"])


def main() -> None:
    """Print the chosen discount (and, with --table, the table it came from)."""
    # The flags.
    parser = argparse.ArgumentParser(description="The discount the horizon sweep favoured")
    # Where the run folders are.
    parser.add_argument("results", nargs="?", default="results", help="the results folder")
    # What to print when no horizon run exists.
    parser.add_argument("--fallback", type=float, default=0.995, help="printed when no horizon run is found")
    # Show the evidence too.
    parser.add_argument("--table", action="store_true", help="also print the per-run table")
    # Parse.
    args = parser.parse_args()
    # The table of runs.
    table = horizon_table(Path(args.results))
    # The evidence, when asked.
    if args.table:
        print(table.to_string(index=False))
    # The discount, formatted the way the shell scripts pass it (0.995, not 0.99500).
    print(f"{pick(table, args.fallback):g}")


# Run as a script.
if __name__ == "__main__":
    main()
