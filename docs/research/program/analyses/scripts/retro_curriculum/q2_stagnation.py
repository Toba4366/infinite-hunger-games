"""Q2: the rate before earned versus forced promotions, and the rate during stagnation.

Stagnation is defined here, before any number is computed, as follows (fixed in advance; the sensitivity grid varies
the two parameters). Inside one lesson, let J(t) be the recorded window statistic `judged` at the t-th update after
entry, and let B(t) be the best J seen from entry up to t. Update t (with t >= W) is *stagnant* if B(t) - B(t - W) <=
EPS, that is, the lesson's best window statistic rose by at most EPS over the last W updates (EPS = 0 means no rise). Primary
parameters: W = 100 updates, EPS = 0.01 (the statistic runs from 0 to 1). Sensitivity: W in {50, 100, 200, 400}, EPS in
{0, 0.01, 0.02}. Missing values of `judged` are skipped (the running best carries over).

Retrospective and exploratory. In the lesson schedule the rate is a fixed function of the updates since promotion, so
"the rate at a stagnant update" is mostly a statement about when in a lesson stagnation occurs; the comparison with
constant-rate arms at the same time since entry is what separates the two.

Usage: python3 -I q2_stagnation.py --tables OUT
Writes OUT/q2_exit_rate.csv, q2_stagnation_grid.csv, q2_stagnation_by_time.csv, q2_hazard.csv.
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

# The decay-0.005 lesson-schedule arms (identical rate path inside a lesson).
SCHED = ["decay_fast", "d_sched", "d_both", "f_s64", "f_s128"]
# Constant-rate arms with 64 games per update and no KL stop.
CONST64 = ["control", "d_control", "f_c64"]
# Constant-rate arm with 128 games per update.
CONST128 = ["f_c128"]
# Primary stagnation parameters.
W0, EPS0 = 100, 0.01


def lesson_slices(it, led):
    """Yield (ledger row, DataFrame of that lesson's updates sorted by time) for every lesson entered."""
    # Index the iteration table by run for fast access.
    by_run = {k: v.sort_values("iteration") for k, v in it.groupby("run")}
    # Go through every lesson entry of the ledger, in the order the trainer recorded them.
    for _, r in led.iterrows():
        # All update rows of this lesson's run, in time order.
        run_it = by_run[r["run"]]
        # The updates inside the lesson.
        x = run_it[(run_it["iteration"] >= r["entry"]) & (run_it["iteration"] < r["entry"] + r["length"])]
        # Hand back the ledger row and its updates, then pause until the caller asks for the next lesson.
        yield r, x


def stagnant_flags(judged, w, eps):
    """Return a boolean array: True where the lesson's best statistic rose by at most eps over the last w updates."""
    # Running best of the statistic, carrying over missing values.
    best = pd.Series(judged).cummax().to_numpy()
    # Output array, False before w updates have passed.
    flags = np.zeros(len(best), dtype=bool)
    # From update w on, compare the best now with the best w updates ago.
    for t in range(w, len(best)):
        # Missing best (no value yet) counts as no information, so it is not stagnant.
        if np.isnan(best[t]) or np.isnan(best[t - w]):
            # Move on to the next update without setting a flag.
            continue
        # Stagnant when the best statistic rose by no more than eps.
        flags[t] = (best[t] - best[t - w]) <= eps
    # Return the flags.
    return flags


def exit_rate(led):
    """Rate at the last update of each lesson, by arm group and exit kind (earned, forced, still there)."""
    # Only the decay-0.005 schedule arms have a rate that depends on time in lesson.
    sub = led[led["arm"].isin(SCHED)].copy()
    # Start an empty list that will hold one summary row per exit kind.
    out = []
    # Go through each way a lesson can end: earned, forced or still there.
    for kind, g in sub.groupby("exit_kind"):
        # Summaries of the rate at exit and of the lesson length.
        out.append(
            {
                "exit_kind": kind,
                "lessons": len(g),
                "runs": g["run"].nunique(),
                "lr_last_median": g["lr_last"].median(),
                "lr_last_min": g["lr_last"].min(),
                "lr_last_max": g["lr_last"].max(),
                "length_median": g["length"].median(),
                "lessons_with_lr_last_below_1e-4": int((g["lr_last"] < 1e-4).sum()),
            }
        )
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def grid(it, led):
    """Stagnation share and the rate at stagnant updates, for each (W, EPS), schedule arms against constant arms."""
    # Collect the lessons once, outside the loops, because every (W, EPS) pair uses the same list.
    pieces = [
        (r, x)
        for r, x in lesson_slices(it, led)
        if r["arm"] in SCHED + CONST64 + CONST128 and r["lesson"] != "generalise"
    ]
    # Start an empty list that will hold one row per (W, EPS, group).
    out = []
    # Go through each window length W.
    for w in (50, 100, 200, 400):
        # Go through each rise threshold EPS.
        for eps in (0.0, 0.01, 0.02):
            # One list of update tables per group: schedule, constant-64 and constant-128.
            acc = {"sched": [], "const64": [], "const128": []}
            # Go through every selected lesson entry.
            for r, x in pieces:
                # Decide which group this lesson's arm belongs to.
                grp = "sched" if r["arm"] in SCHED else ("const64" if r["arm"] in CONST64 else "const128")
                # Flag each update of this lesson as stagnant or not at this W and EPS.
                fl = stagnant_flags(x["judged"].to_numpy(dtype=float), w, eps)
                # Store the lesson's updates with their flag, rate, time since entry, lesson name and run.
                acc[grp].append(
                    pd.DataFrame(
                        {
                            "stag": fl,
                            "lr": x["lr"].to_numpy(),
                            "t": np.arange(len(x)),
                            "lesson": r["lesson"],
                            "run": r["run"],
                        }
                    )
                )
            # Summarise each group.
            for grp, parts in acc.items():
                # All updates of the group at t >= w (where the flag is defined).
                d = pd.concat(parts)
                # Keep only updates from time W onward, where the flag is defined.
                d = d[d["t"] >= w]
                # Keep only the stagnant updates.
                s = d[d["stag"]]
                # Add one summary row for this (W, EPS, group).
                out.append(
                    {
                        "W": w,
                        "EPS": eps,
                        "group": grp,
                        "updates_defined": len(d),
                        "stagnant_updates": len(s),
                        "stagnant_share": len(s) / max(1, len(d)),
                        "lessons_with_stagnation": s[["run", "lesson"]].drop_duplicates().shape[0],
                        "lr_stagnant_median": s["lr"].median() if len(s) else np.nan,
                        "share_stag_below_1e-4": float((s["lr"] < 1e-4).mean()) if len(s) else np.nan,
                        "share_stag_below_3e-5": float((s["lr"] < 3e-5).mean()) if len(s) else np.nan,
                        "share_stag_below_1e-5": float((s["lr"] < 1e-5).mean()) if len(s) else np.nan,
                        "share_nonstag_below_1e-4": float((d[~d["stag"]]["lr"] < 1e-4).mean()),
                    }
                )
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


def by_time(it, led):
    """Primary-parameter stagnant share by time since entry band, schedule against constant arms (lessons still running)."""
    # The same lessons as in grid().
    pieces = [
        (r, x)
        for r, x in lesson_slices(it, led)
        if r["arm"] in SCHED + CONST64 + CONST128 and r["lesson"] != "generalise"
    ]
    # Start an empty list that will hold one table per lesson.
    rows = []
    # Go through every selected lesson.
    for r, x in pieces:
        # Decide which group this lesson's arm belongs to.
        grp = "sched" if r["arm"] in SCHED else ("const64" if r["arm"] in CONST64 else "const128")
        # Flags at the primary parameters.
        fl = stagnant_flags(x["judged"].to_numpy(dtype=float), W0, EPS0)
        # Store this lesson's updates with their flag and time since entry.
        rows.append(
            pd.DataFrame({"grp": grp, "run": r["run"], "lesson": r["lesson"], "t": np.arange(len(x)), "stag": fl})
        )
    # Stack all lessons' updates into one table.
    d = pd.concat(rows)
    # Cut the time since entry into bands, starting at the first update where the flag is defined.
    d["band"] = pd.cut(
        d["t"], [W0 - 1, 199, 299, 459, 699, 999], labels=["100-199", "200-299", "300-459", "460-699", "700-999"]
    )
    # Count the updates and the stagnant share in each group and band.
    out = (
        d.dropna(subset=["band"])
        .groupby(["grp", "band"], observed=True)
        .agg(updates=("stag", "size"), stagnant_share=("stag", "mean"))
        .reset_index()
    )
    # Count distinct lessons per cell (a lesson is one run and one lesson name).
    cnt = (
        d.dropna(subset=["band"])
        .groupby(["grp", "band"], observed=True)
        .apply(lambda g: g[["run", "lesson"]].drop_duplicates().shape[0])
    )
    # Attach the lesson counts as a column; both tables are ordered by group and band.
    out["lessons"] = cnt.to_numpy()
    # Return the summary table.
    return out


def hazard(led):
    """Among lessons still running at t_since updates, how they ended: earned, forced, or censored by the run's end."""
    # Define the arm groups to compare: lesson schedule against constant rate, with and without target-KL.
    groups = {
        "sched64 (no KL)": ["decay_fast", "d_sched", "f_s64"],
        "const64 (no KL)": CONST64,
        "sched128": ["f_s128"],
        "const128": CONST128,
        "sched64+KL": ["d_both"],
        "const64+KL": ["d_kl"],
    }
    # Lesson filters: all lessons except the open-ended last one, hunt 1 passive alone, and the beat lessons.
    filters = {
        "all lessons": lambda d: d["lesson"] != "generalise",
        "hunt 1 passive": lambda d: d["lesson"] == "hunt 1 passive",
        "beat lessons": lambda d: d["lesson"].str.startswith("beat"),
    }
    # Start an empty list that will hold one row per filter, time and group.
    out = []
    # For each lesson filter, time since entry and arm group.
    for fname, fn in filters.items():
        # Go through each time since entry, in updates.
        for t_since in (100, 300, 460, 700):
            # Go through each arm group.
            for name, arms in groups.items():
                # Lessons that were still running at t_since updates after entry.
                g = led[led["arm"].isin(arms) & (led["length"] > t_since)]
                # Apply the lesson filter to those lessons.
                g = g[fn(g)]
                # Count how those lessons ended: earned, forced, or censored.
                out.append(
                    {
                        "lessons": fname,
                        "T": t_since,
                        "group": name,
                        "lessons_still_running": len(g),
                        "runs": g["run"].nunique(),
                        "ended_earned": int(g["earned"].sum()),
                        "ended_forced": int(g["forced"].sum()),
                        "censored_by_run_end": int(g["censored"].sum()),
                    }
                )
    # Turn the list of rows into a table.
    return pd.DataFrame(out)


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
    # Compute the four result tables: exit rates, stagnation grid, stagnation by time, and hazard.
    er, gr, bt, hz = exit_rate(led), grid(it, led), by_time(it, led), hazard(led)
    # Write each result table to its own CSV.
    for name, tab in (
        ("q2_exit_rate", er),
        ("q2_stagnation_grid", gr),
        ("q2_stagnation_by_time", bt),
        ("q2_hazard", hz),
    ):
        # Write this table to the CSV named after it.
        common.write_csv(tab, os.path.join(args.tables, f"{name}.csv"))
    # Widen the pandas print settings so wide tables are not wrapped.
    pd.set_option("display.width", 250)
    # Allow up to 40 columns to be shown.
    pd.set_option("display.max_columns", 40)
    # Go through the four result tables.
    for tab in (er, gr, bt, hz):
        # Print this table.
        print(tab.to_string(index=False))


# Run main only when this file is executed directly, not when another script imports it.
if __name__ == "__main__":
    # Start the analysis.
    main()
