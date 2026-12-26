"""Q4: which lessons account for the lesson schedule's savings in updates, and does that differ by batch size (6F).

For each run, the updates spent in each lesson are the `iterations` column of the promotion ledger (a lesson the run
never entered counts as 0 updates). Summed over lessons, they equal the run's length: the update at which it met the
win criterion, or the cap for a run that did not. So the difference in mean run length between a schedule arm and its
constant-rate partner splits exactly into one term per lesson. The intervals are percentile bootstrap intervals over
runs (4,000 resamples within each arm, seed 20261225), unadjusted for the number of lessons. Retrospective and
exploratory. Runs that hit the 3,150 cap are censored there, so the totals understate the constant arms' length.

Usage: python3 -I q4_savings.py --tables OUT
Writes OUT/q4_lesson_savings.csv and q4_batch_interaction.csv.
"""

import argparse  # command-line options
import importlib.util  # loads the sibling module without touching sys.path
import os  # path joins

import numpy as np  # arrays and the random generator
import pandas as pd  # tables

# Load common.py from the folder of this script (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py")
)
common = importlib.util.module_from_spec(_spec)  # an empty module object
_spec.loader.exec_module(common)  # run common.py inside it

# The comparisons: label -> (constant arm list, schedule arm list). The 6C control is the five shared control runs.
PAIRS = {
    "6F batch 64": (["f_c64"], ["f_s64"]),
    "6F batch 128": (["f_c128"], ["f_s128"]),
    "6D no KL": (["d_control"], ["d_sched"]),
    "6D with KL": (["d_kl"], ["d_both"]),
    "6C decay_fast": (["control"], ["decay_fast"]),
    "6C decay_slow": (["control"], ["decay_slow"]),
}
# Bootstrap settings: the number of resamples and a fixed random seed so the intervals can be reproduced.
N_BOOT, SEED = 4000, 20261225


def wide(led):
    """Return one row per run with a column of updates spent in each lesson (0 when not entered)."""
    # Pivot the ledger: rows are runs, columns are lessons, cells are updates.
    w = led.pivot_table(index="run", columns="lesson", values="length", aggfunc="sum", fill_value=0)
    # Make sure every lesson column exists and order them.
    for lesson in common.LESSON_ORDER:
        # Check whether no run ever entered this lesson.
        if lesson not in w.columns:
            # Add a column of zeros, since no run spent updates there.
            w[lesson] = 0
    # Return in curriculum order.
    return w[common.LESSON_ORDER]


def boot_diff(a, b, rng):
    """Percentile 95 percent bootstrap interval of mean(b) - mean(a) with runs resampled within each arm."""
    # Resample the runs of arm a with replacement N_BOOT times and take the mean of each resample.
    ma = a[rng.integers(0, len(a), (N_BOOT, len(a)))].mean(axis=1)
    # Do the same for arm b.
    mb = b[rng.integers(0, len(b), (N_BOOT, len(b)))].mean(axis=1)
    # The differences and their 2.5th and 97.5th percentiles.
    d = mb - ma
    # Give back the lower and upper ends of the interval.
    return float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))


def savings(led):
    """Per pair and per lesson: mean updates in each arm, the difference, its interval, and the share of the total."""
    # Updates spent in each lesson, one row per run.
    w = wide(led)
    # Arm of each run.
    arm_of = led.drop_duplicates("run").set_index("run")["arm"]
    # Random generator with a fixed seed so the bootstrap is reproducible.
    rng = np.random.default_rng(SEED)
    # Start an empty list that will hold one row per pair and lesson.
    rows = []
    # Go through each constant-versus-schedule comparison.
    for label, (const, sched) in PAIRS.items():
        # Pick the runs of the constant arm.
        wc = w[arm_of.reindex(w.index).isin(const)]
        # Pick the runs of the schedule arm.
        ws = w[arm_of.reindex(w.index).isin(sched)]
        # Total mean difference (schedule minus constant), the sum of the lesson terms.
        total = ws.sum(axis=1).mean() - wc.sum(axis=1).mean()
        # Interval for the total.
        tlo, thi = boot_diff(wc.sum(axis=1).to_numpy(), ws.sum(axis=1).to_numpy(), rng)
        # Repeat for each lesson.
        for lesson in common.LESSON_ORDER:
            # Mean difference in updates for this lesson, schedule minus constant.
            d = ws[lesson].mean() - wc[lesson].mean()
            # Bootstrap interval of that difference.
            lo, hi = boot_diff(wc[lesson].to_numpy(), ws[lesson].to_numpy(), rng)
            # Ledger entries of the constant arm for this lesson, to count entries and forced exits.
            lc = led[led["arm"].isin(const) & (led["lesson"] == lesson)]
            # Ledger entries of the schedule arm for this lesson.
            ls = led[led["arm"].isin(sched) & (led["lesson"] == lesson)]
            # Store one row for this pair and lesson.
            rows.append(
                {
                    "pair": label,
                    "lesson": lesson,
                    "runs_const": len(wc),
                    "runs_sched": len(ws),
                    "entered_const": len(lc),
                    "entered_sched": len(ls),
                    "forced_const": int(lc["forced"].sum()),
                    "forced_sched": int(ls["forced"].sum()),
                    "mean_const": wc[lesson].mean(),
                    "mean_sched": ws[lesson].mean(),
                    "diff": d,
                    "ci_lo": lo,
                    "ci_hi": hi,
                    "share_of_total": d / total if total != 0 else np.nan,
                    "total_diff": total,
                    "total_ci_lo": tlo,
                    "total_ci_hi": thi,
                }
            )
    # Turn the list of rows into a table.
    return pd.DataFrame(rows)


def interaction(led):
    """The batch-by-schedule difference of differences per lesson, in updates and in training games (6F only)."""
    # Updates spent in each lesson, one row per run.
    w = wide(led)
    # Arm of each run.
    arm_of = led.drop_duplicates("run").set_index("run")["arm"].reindex(w.index)
    # Random generator seeded one above the savings analysis so the two do not share draws.
    rng = np.random.default_rng(SEED + 1)
    # Start an empty list that will hold one row per lesson.
    rows = []
    # Each lesson plus the run total.
    for lesson in [*common.LESSON_ORDER, "TOTAL"]:
        # Per-run values for the four 6F cells (updates; games are updates times games per update).
        vals = {}
        # Go through the four 6F cells, each with its games per update.
        for cell, mult in (("f_c64", 64), ("f_s64", 64), ("f_c128", 128), ("f_s128", 128)):
            # Updates in this lesson (or the run total) for the cell's runs.
            col = w.loc[arm_of == cell].sum(axis=1) if lesson == "TOTAL" else w.loc[arm_of == cell, lesson]
            # Store the cell's run values with the games multiplier.
            vals[cell] = (col.to_numpy(dtype=float), mult)
        # Resample each cell and form (s128 - c128) - (s64 - c64) in updates and in games.
        res_u, res_g = [], []
        # Repeat the resampling N_BOOT times.
        for _ in range(N_BOOT):
            # Cell means of one bootstrap draw, in updates and games.
            mu, mg = {}, {}
            # Go through each cell.
            for cell, (v, mult) in vals.items():
                # Mean of one resample of this cell's runs, drawn with replacement.
                m = v[rng.integers(0, len(v), len(v))].mean()
                # Store the mean in updates, and in games (the mean times games per update).
                mu[cell], mg[cell] = m, m * mult
            # Store this draw's interaction in updates.
            res_u.append((mu["f_s128"] - mu["f_c128"]) - (mu["f_s64"] - mu["f_c64"]))
            # Store this draw's interaction in games.
            res_g.append((mg["f_s128"] - mg["f_c128"]) - (mg["f_s64"] - mg["f_c64"]))
        # Point estimates from the real runs, without resampling.
        m = {c: v.mean() for c, (v, _) in vals.items()}
        # Interaction in updates.
        pu = (m["f_s128"] - m["f_c128"]) - (m["f_s64"] - m["f_c64"])
        # Interaction in games.
        pg = (m["f_s128"] * 128 - m["f_c128"] * 128) - (m["f_s64"] * 64 - m["f_c64"] * 64)
        # Store one row for this lesson.
        rows.append(
            {
                "lesson": lesson,
                "sched_minus_const_64_updates": m["f_s64"] - m["f_c64"],
                "sched_minus_const_128_updates": m["f_s128"] - m["f_c128"],
                "interaction_updates": pu,
                "int_updates_lo": float(np.percentile(res_u, 2.5)),
                "int_updates_hi": float(np.percentile(res_u, 97.5)),
                "sched_minus_const_64_games": (m["f_s64"] - m["f_c64"]) * 64,
                "sched_minus_const_128_games": (m["f_s128"] - m["f_c128"]) * 128,
                "interaction_games": pg,
                "int_games_lo": float(np.percentile(res_g, 2.5)),
                "int_games_hi": float(np.percentile(res_g, 97.5)),
            }
        )
    # Turn the list of rows into a table.
    return pd.DataFrame(rows)


def main():
    """Run the analysis and write the CSVs."""
    # Create the command-line parser.
    ap = argparse.ArgumentParser()
    # --tables is the folder that build_tables.py wrote its CSV files into.
    ap.add_argument("--tables", required=True)
    # Read what the user typed on the command line.
    args = ap.parse_args()
    # Read the lessons table; the iterations and runs tables are not needed here.
    _, led, _ = common.read_tables(args.tables)
    # Compute the per-lesson savings and the batch-by-schedule interaction.
    sav, inter = savings(led), interaction(led)
    # Write the savings table.
    common.write_csv(sav, os.path.join(args.tables, "q4_lesson_savings.csv"))
    # Write the interaction table.
    common.write_csv(inter, os.path.join(args.tables, "q4_batch_interaction.csv"))
    # Widen the pandas print settings so wide tables are not wrapped.
    pd.set_option("display.width", 250)
    # Allow up to 40 columns to be shown.
    pd.set_option("display.max_columns", 40)
    # Print the savings table.
    print(sav.to_string(index=False))
    # Print the interaction table.
    print(inter.to_string(index=False))


# Run main only when this file is executed directly, not when another script imports it.
if __name__ == "__main__":
    # Start the analysis.
    main()
