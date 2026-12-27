"""Per-lesson features of "hunt 1 passive" across the 99 runs, and associations with a forced promotion (lane L2).

Question: why is hunt 1 passive a forced-promotion hotspot? This script does not answer why. It measures, for each of
the 99 lessons, what the learner did while in the lesson (kill rate, entropy, return, losses, rate) and compares
lessons that ended forced (patience) with lessons that ended earned (merit). Every number is an association over
finished runs; arms were not randomised inside the lesson.

Usage (nice keeps it polite to other jobs, python3 -I ignores stray modules in the current folder):
  nice -n 19 python3 -I hunt1_passive.py --tables TABLES --results results --out OUT
Status: retrospective, exploratory, uncorrected (every p value is one of many and is not a registered test).
"""

import argparse  # reads the command-line options
import importlib.util  # loads the sibling module without touching sys.path
import os  # builds file paths

import numpy as np  # arrays
import pandas as pd  # tables
from scipy import stats  # Mann-Whitney and Fisher tests

# Load h1_common.py from this script's folder (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "h1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "h1_common.py")
)
# An empty module object built from that specification.
h1 = importlib.util.module_from_spec(_spec)
# Execute the file's code into the module object.
_spec.loader.exec_module(h1)
# Short local names for the helpers used below.
read_extra_fields, read_tables, rolling_mean, safe_mean, split_by_run = (
    h1.read_extra_fields,
    h1.read_tables,
    h1.rolling_mean,
    h1.safe_mean,
    h1.split_by_run,
)

# The lesson this script studies, exactly as named in the ledger.
LESSON = "hunt 1 passive"
# The window the promotion rule averages over (updates); the trainer's default `window` is 5.
PROMOTION_WINDOW = 5
# Bands of "updates since entry" used to report trajectories.
BANDS = ((0, 100), (100, 300), (300, 600), (600, 1000))


def lesson_features(rows, extra, forced, attempts, bar):
    """Return a dictionary of summary numbers for one lesson, given its per-update rows."""
    # The window statistic the promotion rule reads: the share of the 64 training games with any kill, per update.
    j = rows["judged"].to_numpy(dtype=float)
    # Positions (updates since entry) where at least one game had a kill.
    kill_positions = np.flatnonzero(j > 0)
    # Trailing mean over the promotion window, the quantity actually compared with the bar.
    window_mean = rolling_mean(j, PROMOTION_WINDOW)
    # Start the output with the identity and outcome columns.
    out = {"forced": bool(forced), "length": len(rows), "attempts": attempts, "bar": bar}
    # The first update with any kill; if there is none, record the lesson length (right-censored).
    out["first_kill"] = float(kill_positions[0]) if len(kill_positions) else float(len(rows))
    # True when no update of the whole lesson (before its exit) had a kill.
    out["never_killed"] = bool(len(kill_positions) == 0)
    # The best window mean reached, and that as a fraction of the bar.
    out["peak_window"] = float(np.nanmax(window_mean)) if np.isfinite(window_mean).any() else float("nan")
    # The peak as a share of the bar: 1 or more means the bar was reached at least once (a confirmation may still fail).
    out["peak_over_bar"] = out["peak_window"] / bar if bar else float("nan")
    # Kill rate in the first 100 updates and in the last 100.
    out["j_first100"] = safe_mean(j[:100])
    # The last 100 updates of the lesson (or all of it when shorter).
    out["j_last100"] = safe_mean(j[-100:])
    # Share of updates with any kill in the first 100.
    out["share_kill_first100"] = float((j[:100] > 0).mean()) if len(j) else float("nan")
    # Normalised entropy (1 = uniform random choice): at entry, in updates 100 to 199, and at the end.
    ent = rows["ent_norm"].to_numpy(dtype=float)
    # Mean over the first ten updates: the entropy the learner brought into the lesson.
    out["ent_entry"] = safe_mean(ent[:10])
    # Mean over updates 100 to 199, a common time point for both groups.
    out["ent_100_199"] = safe_mean(ent[100:200])
    # Mean over the last 50 updates of the lesson.
    out["ent_last50"] = safe_mean(ent[-50:])
    # Value loss (how badly the value head predicts returns): first 50 updates and last 50.
    vloss = rows["value_loss"].to_numpy(dtype=float)
    # Early value loss.
    out["vloss_first50"] = safe_mean(vloss[:50])
    # Late value loss.
    out["vloss_last50"] = safe_mean(vloss[-50:])
    # Mean absolute policy loss over the lesson, a rough size of the surrogate objective.
    out["abs_policy_loss"] = safe_mean(np.abs(rows["policy_loss"].to_numpy(dtype=float)))
    # Training win rate: sharing the arena with a passive opponent, a learner can win without killing it.
    wins = rows["win_rate"].to_numpy(dtype=float)
    # Win rate in the first 100 updates.
    out["win_first100"] = safe_mean(wins[:100])
    # Win rate in the last 100 updates.
    out["win_last100"] = safe_mean(wins[-100:])
    # Mean episode return and length from learning.json (the extra table), aligned by position.
    score = extra["mean_score"].to_numpy(dtype=float)
    # Return over the last 100 updates.
    out["score_last100"] = safe_mean(score[-100:])
    # Episode length in ticks over the last 100 updates (a game is 576 ticks at most).
    out["length_ticks_last100"] = safe_mean(extra["mean_length"].to_numpy(dtype=float)[-100:])
    # Policy rate: mean over the first 100 updates and at the end.
    lr = rows["lr"].to_numpy(dtype=float)
    # Mean rate in the first 100 updates.
    out["lr_first100"] = safe_mean(lr[:100])
    # The rate at the first update with a kill (how much step size the first kill was found with).
    out["lr_at_first_kill"] = float(lr[kill_positions[0]]) if len(kill_positions) else float("nan")
    # KL and early-stop share exist only in runs with a KL monitor; NaN elsewhere.
    out["kl_median"] = float(np.nanmedian(rows["kl"].to_numpy(dtype=float))) if rows["kl"].notna().any() else np.nan
    # Share of updates on which the KL stop fired.
    stop = rows["early_stopped"]
    # Only meaningful when the column is recorded for this run.
    out["stop_share"] = float(stop.dropna().astype(str).eq("True").mean()) if stop.notna().any() else float("nan")
    # Hand back the dictionary.
    return out


def main():
    """Build the per-lesson table and the association tables, and write them as CSV files."""
    # Read the command-line options.
    ap = argparse.ArgumentParser()
    # Folder holding iterations.csv, lessons.csv and runs.csv from the retro_curriculum lane.
    ap.add_argument("--tables", required=True)
    # The results/ folder with the run folders (for the extra per-update fields).
    ap.add_argument("--results", required=True)
    # Where the CSV outputs go.
    ap.add_argument("--out", required=True)
    # Parse them.
    args = ap.parse_args()
    # Make sure the output folder exists.
    os.makedirs(args.out, exist_ok=True)
    # Load the shared tables.
    it, led, runs = read_tables(args.tables)
    # Split the per-update table by run once.
    by_run = split_by_run(it)
    # Keep only the hunt 1 passive lessons that ended by merit or patience (every run reached it).
    hunt = led[(led["lesson"] == LESSON) & led["exit_kind"].isin(["merit", "patience"])].reset_index(drop=True)
    # Collect one feature dictionary per lesson.
    records = []
    # Cache of the extra fields per run so each learning.json is read once.
    extra_cache = {}
    # Walk the lessons.
    for _, row in hunt.iterrows():
        # The rows of this lesson from the per-run table.
        table = by_run[row["run"]]
        # Select the updates between entry and exit.
        rows = table[(table["iteration"] >= row["entry"]) & (table["iteration"] < row["entry"] + row["length"])]
        # Reset the index so position equals updates since entry.
        rows = rows.reset_index(drop=True)
        # Read the extra fields once per run.
        if row["run"] not in extra_cache:
            # Load learning.json fields for this run.
            extra_cache[row["run"]] = read_extra_fields(args.results, row["run"])
        # Slice the extra fields to this lesson, aligned to the same updates.
        ex = extra_cache[row["run"]]
        # Same update range as the lesson.
        ex = ex[(ex["iteration"] >= row["entry"]) & (ex["iteration"] < row["entry"] + row["length"])].reset_index(
            drop=True
        )
        # Compute the features.
        feat = lesson_features(rows, ex, row["forced"], row["attempts"], row["bar"])
        # Add the identity columns of the run.
        feat.update(
            {
                "run": row["run"],  # run folder name
                "exp": row["exp"],  # experiment 6A to 6F
                "arm": row["arm"],  # arm label
                "seed": row["seed"],  # seed
                "schedule": row["schedule"],  # constant, lesson, linear or cosine
                "kl_monitor": bool(pd.notna(row["target_kl"])),  # True when a target-KL stop was on
                "games_per_update": row["games_per_update"],  # 64 or 128
            }
        )
        # Store it.
        records.append(feat)
    # The per-lesson table.
    tab = pd.DataFrame(records)
    # Save it.
    tab.to_csv(os.path.join(args.out, "hunt1_lessons.csv"), index=False, float_format="%.6g")
    # Forced share by arm (counts, not rates alone).
    by_arm = tab.groupby(["exp", "arm"]).agg(lessons=("forced", "size"), forced=("forced", "sum")).reset_index()
    # Save the arm table.
    by_arm.to_csv(os.path.join(args.out, "hunt1_forced_by_arm.csv"), index=False)
    # Forced share by design factor: KL monitor, schedule kind, batch size.
    factor_rows = []
    # Each factor is a column name; each value of it is a group.
    for factor in ["kl_monitor", "schedule", "games_per_update", "exp"]:
        # One row per factor level.
        for level, grp in tab.groupby(factor):
            # Record the level, how many lessons, how many forced.
            factor_rows.append(
                {"factor": factor, "level": level, "lessons": len(grp), "forced": int(grp["forced"].sum())}
            )
    # Save.
    pd.DataFrame(factor_rows).to_csv(os.path.join(args.out, "hunt1_forced_by_factor.csv"), index=False)
    # Fisher exact test: forced share with a KL monitor against without (unadjusted, exploratory).
    kl = tab[tab["kl_monitor"]]
    # The lessons without a KL monitor.
    no_kl = tab[~tab["kl_monitor"]]
    # 2x2 table: rows KL / no KL, columns forced / earned.
    table2 = [
        [int(kl["forced"].sum()), int((~kl["forced"]).sum())],
        [int(no_kl["forced"].sum()), int((~no_kl["forced"]).sum())],
    ]
    # Odds ratio and p value.
    odds, p_kl = stats.fisher_exact(table2)
    # The same test within the lesson-schedule runs only (KL against none) and within constant runs, to separate factors.
    within = []
    # Two strata, each with KL on or off.
    for name, sub in [
        ("schedule runs", tab[tab["schedule"] == "lesson"]),
        ("constant runs", tab[tab["schedule"] == "constant"]),
    ]:
        # Counts for the monitored and unmonitored lessons of the stratum.
        a = sub[sub["kl_monitor"]]
        # And the unmonitored.
        b = sub[~sub["kl_monitor"]]
        # 2x2 table for this stratum.
        t2 = [[int(a["forced"].sum()), int((~a["forced"]).sum())], [int(b["forced"].sum()), int((~b["forced"]).sum())]]
        # Fisher exact p value (unadjusted).
        within.append(
            {
                "stratum": name,
                "kl_forced": t2[0][0],
                "kl_earned": t2[0][1],
                "nokl_forced": t2[1][0],
                "nokl_earned": t2[1][1],
                "fisher_p": stats.fisher_exact(t2)[1],
            }
        )
    # Add the pooled test as a row.
    within.append(
        {
            "stratum": "all runs",
            "kl_forced": table2[0][0],
            "kl_earned": table2[0][1],
            "nokl_forced": table2[1][0],
            "nokl_earned": table2[1][1],
            "fisher_p": p_kl,
        }
    )
    # Save.
    pd.DataFrame(within).to_csv(os.path.join(args.out, "hunt1_kl_fisher.csv"), index=False)
    # Forced against earned: median of every numeric feature, and a Mann-Whitney p value.
    cmp_rows = []
    # Numeric feature columns only (not the identity columns).
    for col in [
        c
        for c in tab.columns
        if c
        not in (
            "forced",
            "run",
            "exp",
            "arm",
            "seed",
            "schedule",
            "kl_monitor",
            "games_per_update",
            "length",
            "never_killed",
        )
    ]:
        # Values in each group, NaN removed.
        f = tab.loc[tab["forced"], col].dropna()
        # Earned group values.
        e = tab.loc[~tab["forced"], col].dropna()
        # A test needs data in both groups.
        p = stats.mannwhitneyu(f, e).pvalue if len(f) > 1 and len(e) > 1 else float("nan")
        # Record medians, group sizes and the unadjusted p value.
        cmp_rows.append(
            {
                "feature": col,
                "forced_median": f.median(),
                "forced_n": len(f),
                "earned_median": e.median(),
                "earned_n": len(e),
                "mann_whitney_p": p,
            }
        )
    # Save.
    pd.DataFrame(cmp_rows).to_csv(
        os.path.join(args.out, "hunt1_forced_vs_earned.csv"), index=False, float_format="%.6g"
    )
    # Hazard: of the lessons with no kill in the first N updates, how many ended earned?
    haz = []
    # Three look-back points.
    for n in (50, 100, 200):
        # A lesson qualifies if it lasted past n and its first kill came at or after n.
        sub = tab[(tab["length"] > n) & (tab["first_kill"] >= n)]
        # Record how many qualified and how they ended.
        haz.append(
            {
                "no_kill_by_update": n,
                "lessons": len(sub),
                "earned": int((~sub["forced"]).sum()),
                "forced": int(sub["forced"].sum()),
            }
        )
        # And the complement: lessons that had a kill before n.
        sub2 = tab[(tab["length"] > n) & (tab["first_kill"] < n)]
        # Record that row too.
        haz.append(
            {
                "no_kill_by_update": f"kill before {n}",
                "lessons": len(sub2),
                "earned": int((~sub2["forced"]).sum()),
                "forced": int(sub2["forced"].sum()),
            }
        )
    # Save.
    pd.DataFrame(haz).to_csv(os.path.join(args.out, "hunt1_hazard.csv"), index=False)
    # Forced lessons only: how close did the best window get to the bar?
    fl = tab[tab["forced"]].copy()
    # Bucket the peak-over-bar ratio into four classes.
    fl["peak_class"] = pd.cut(
        fl["peak_over_bar"], [-0.01, 0.1, 0.5, 1.0, 10.0], labels=["<0.1", "0.1-0.5", "0.5-1", ">=1"]
    )
    # Count lessons per class, split by arm group.
    cls = fl.groupby(["kl_monitor", "schedule", "peak_class"], observed=True).size().reset_index(name="lessons")
    # Save.
    cls.to_csv(os.path.join(args.out, "hunt1_forced_peak_class.csv"), index=False)
    # Trajectories by band for the two groups: kill rate, normalised entropy, win rate, value loss, abs policy loss.
    traj = []
    # Walk the lessons again, now band by band.
    for _, row in hunt.iterrows():
        # The rows of this lesson.
        table = by_run[row["run"]]
        # Updates inside the lesson.
        rows = table[
            (table["iteration"] >= row["entry"]) & (table["iteration"] < row["entry"] + row["length"])
        ].reset_index(drop=True)
        # One record per band the lesson reached.
        for lo, hi in BANDS:
            # Skip bands the lesson never reached (it ended before lo).
            if len(rows) <= lo:
                # Nothing to summarise.
                continue
            # Rows in this band.
            seg = rows.iloc[lo:hi]
            # Record the band means.
            traj.append(
                {
                    "forced": bool(row["forced"]),
                    "band": f"{lo}-{hi}",
                    "run": row["run"],
                    "judged": safe_mean(seg["judged"]),
                    "ent_norm": safe_mean(seg["ent_norm"]),
                    "win_rate": safe_mean(seg["win_rate"]),
                    "value_loss": safe_mean(seg["value_loss"]),
                    "lr": safe_mean(seg["lr"]),
                }
            )
    # Median across lessons by group and band.
    tj = (
        pd.DataFrame(traj)
        .groupby(["forced", "band"])
        .agg(
            lessons=("run", "size"),
            judged=("judged", "median"),
            ent_norm=("ent_norm", "median"),
            win_rate=("win_rate", "median"),
            value_loss=("value_loss", "median"),
            lr=("lr", "median"),
        )
        .reset_index()
    )
    # Save.
    tj.to_csv(os.path.join(args.out, "hunt1_trajectory_bands.csv"), index=False, float_format="%.6g")
    # Print a short summary so the run leaves a visible record.
    print(
        f"lessons {len(tab)}, forced {int(tab['forced'].sum())}; KL-monitored forced {table2[0][0]} of {sum(table2[0])}, unmonitored {table2[1][0]} of {sum(table2[1])}, Fisher p {p_kl:.4g}"
    )


# Run main only when the file is executed, not when it is imported.
if __name__ == "__main__":
    # Start.
    main()
