"""Q5 and Q6: prolonged lessons and forced promotions, and whether a forced promotion goes with later difficulty.

Q5. A lesson is "prolonged" if it lasted 400 updates or more; the patience rule forces a promotion at 1,000 updates in
every lesson, so a forced lesson is always 1,000 updates long. Prolonged lessons are compared in a common window of
updates 300 to 399 after entry (so the time in lesson is the same) on the rate, the normalised entropy, the
update-to-update entropy change (a weak proxy for the size of the policy move) and the window statistic against its
bar, split by how the lesson ended (forced, earned later, run ended) and by schedule versus constant arms. Runs are
also compared by whether they met the win criterion (successful) or not.

Q6 (RQ-079). Does a forced promotion predict a longer next lesson, a second forced promotion, or fewer final wins?
Lesson level: the next lesson's length and forced share after a forced versus an earned exit. Run level: solo wins of
75, criterion reached and run length by whether the run had at least one forced promotion, within arm strata.
Mann-Whitney and Spearman p values are unadjusted and exploratory.

Retrospective association only. Forced promotions are not assigned: they happen to runs that are slow on a lesson, and
slow learners may be slow later for the same reason. Counts are small; read the n columns.

Usage: python3 -I q5_q6_forced.py --tables OUT
Writes OUT/q5_window.csv, q5_runs_success.csv, q6_next_lesson.csv, q6_run_level.csv, q6_by_lesson.csv.
"""

import argparse  # command-line options
import importlib.util  # loads the sibling module without touching sys.path
import os  # path joins

import numpy as np  # arithmetic
import pandas as pd  # tables
from scipy import stats  # Mann-Whitney and Spearman

# Load common.py from the folder of this script (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "common.py")
)
common = importlib.util.module_from_spec(_spec)  # an empty module object
_spec.loader.exec_module(common)  # run common.py inside it

# The decay-0.005 schedule arms (identical rate path) and the constant-rate arms without a KL stop; the KL arms are
# kept apart so the target-KL stop does not mix into either group.
SCHED = ["decay_fast", "d_sched", "f_s64", "f_s128"]
# Constant-rate arms without a KL stop, at 64 or 128 games per update.
CONST = ["control", "d_control", "f_c64", "f_c128"]


def kind_of(arm):
    """Return "schedule", "constant" or "other" for an arm (other: KL arms, linear, cosine, decay_slow, 6A arms)."""
    # Schedule arms are the ones whose rate falls with time since promotion.
    if arm in SCHED:
        # Hand back the kind name.
        return "schedule"
    # Constant arms keep the same rate throughout.
    if arm in CONST:
        # Hand back the kind name.
        return "constant"
    # Everything else.
    return "other"


def q5_window(it, led):
    """Compare prolonged lessons in the update window 300-399 after entry, by exit and arm kind."""
    # Index the iteration table by run, with each run's updates in time order.
    by_run = {k: v.sort_values("iteration") for k, v in it.groupby("run")}
    # Collected rows, one per prolonged lesson.
    rows = []
    # Lessons that lasted at least 400 updates (generalise has no earned/forced ending, so it is left out).
    for _, r in led[(led["length"] >= 400) & (led["lesson"] != "generalise")].iterrows():
        # Classify the arm as schedule, constant or other.
        k = kind_of(r["arm"])
        # Drop the KL arms and other schedules, so the target-KL stop does not mix in.
        if k == "other":
            # Move on to the next lesson.
            continue
        # All updates of this lesson's run, in time order.
        x = by_run[r["run"]]
        # The window of updates 300-399 after entry, used for rate, entropy and the judged statistic.
        w = x[(x["iteration"] >= r["entry"] + 300) & (x["iteration"] < r["entry"] + 400)].copy()
        # Entropy change between consecutive updates (computed on the whole lesson first so the window start is valid).
        full = x[(x["iteration"] >= r["entry"]) & (x["iteration"] < r["entry"] + r["length"])].copy()
        # Absolute change in normalised entropy between consecutive updates.
        full["d_ent"] = full["ent_norm"].diff().abs()
        # Keep only the window of updates 300-399 now that the change is computed.
        win = full[(full["iteration"] >= r["entry"] + 300) & (full["iteration"] < r["entry"] + 400)]
        # Store one row for this prolonged lesson.
        rows.append(
            {
                "kind": k,
                "run": r["run"],
                "seed": r["seed"],
                "lesson": r["lesson"],
                "exit": r["exit_kind"],
                "length": r["length"],
                "lr": w["lr"].mean(),
                "ent_norm": w["ent_norm"].mean(),
                "drift": win["d_ent"].mean(),
                "judged_over_bar": (w["judged"] / w["judged_bar"]).mean(),
            }
        )
    # Per-lesson table, kept for the appendix.
    per = pd.DataFrame(rows)
    # Summary by kind and exit.
    summ = (
        per.groupby(["kind", "exit"])
        .agg(
            lessons=("run", "size"),
            runs=("run", "nunique"),
            median_length=("length", "median"),
            median_lr=("lr", "median"),
            median_ent_norm=("ent_norm", "median"),
            median_drift=("drift", "median"),
            median_judged_over_bar=("judged_over_bar", "median"),
        )
        .reset_index()
    )
    # Give back the per-lesson table and the summary.
    return per, summ


def q5_runs(it, led, runs):
    """Per run: success, forced count, entropy and rate summaries in the beat lessons; seeds of the unsuccessful runs."""
    # Beat lessons are stage 4 and later.
    beat = it[it["stage"] >= 4]
    # Per run, count the beat-lesson updates and average the entropy and the rate.
    agg = (
        beat.groupby("run")
        .agg(beat_updates=("lr", "size"), beat_ent_norm=("ent_norm", "mean"), beat_lr=("lr", "mean"))
        .reset_index()
    )
    # Share of the run's updates below 1e-4.
    low = it.assign(low=(it["lr"] < 1e-4)).groupby("run")["low"].mean().rename("share_below_1e-4").reset_index()
    # Attach both summaries to the run table; how=left keeps runs with no beat updates.
    tab = runs.merge(agg, on="run", how="left").merge(low, on="run", how="left")
    # Label each run's arm as schedule, constant or other.
    tab["kind"] = tab["arm"].map(kind_of)
    # The last lesson each run reached: the final ledger row of the run.
    last = led.sort_values("order").groupby("run").tail(1)[["run", "lesson"]].rename(columns={"lesson": "last_lesson"})
    # Attach the last lesson and give back the run table.
    return tab.merge(last, on="run")


def q6_next(led):
    """Next-lesson length and forced share after a forced versus an earned exit, by arm kind."""
    # Sort so that the next lesson of a run is the next row.
    s = led.sort_values(["run", "order"]).copy()
    # Next lesson's name, length, forced flag and censored flag, taken from the following row of the same run.
    for col in ("lesson", "length", "forced", "censored"):
        # Take the next row's value of this column within the same run.
        s[f"next_{col}"] = s.groupby("run")[col].shift(-1)
    # Keep rows that have a next lesson and ended by merit or patience.
    s = s[s["next_lesson"].notna() & s["exit_kind"].isin(["merit", "patience"]) & (s["next_lesson"] != "generalise")]
    # Label each pair's arm as schedule, constant or other.
    s["kind"] = s["arm"].map(kind_of)
    # Start an empty list that will hold one summary row per kind and predecessor exit.
    rows = []
    # Go through each arm kind and each way the earlier lesson ended (merit or patience), skipping other arms.
    for (kind, ex), g in s[s["kind"] != "other"].groupby(["kind", "exit_kind"]):
        # The next lesson's length is censored at the run's end when next_censored is true; report both counts.
        rows.append(
            {
                "kind": kind,
                "predecessor_exit": ex,
                "pairs": len(g),
                "runs": g["run"].nunique(),
                "next_length_median": g["next_length"].median(),
                "next_length_mean": g["next_length"].mean(),
                "next_forced": int(g["next_forced"].sum()),
                "next_forced_share": g["next_forced"].mean(),
                "next_censored": int(g["next_censored"].sum()),
            }
        )
    # By successor lesson name as well, to see whether the pooled contrast is just lesson identity.
    by_name = []
    # Each (arm kind, successor lesson) with both kinds of predecessor present.
    for (kind, nxt), g in s[s["kind"] != "other"].groupby(["kind", "next_lesson"]):
        # Next-lesson lengths after a forced and after an earned predecessor.
        f, e = g[g["exit_kind"] == "patience"], g[g["exit_kind"] == "merit"]
        # Mann-Whitney only when each side has at least 3 pairs; unadjusted and exploratory.
        p = stats.mannwhitneyu(f["next_length"], e["next_length"]).pvalue if len(f) >= 3 and len(e) >= 3 else np.nan
        # One row per (kind, successor) that has at least one forced predecessor.
        if len(f) > 0:
            # Record the counts and the Mann-Whitney p value for this successor lesson.
            by_name.append(
                {
                    "kind": kind,
                    "next_lesson": nxt,
                    "pairs_after_forced": len(f),
                    "pairs_after_earned": len(e),
                    "median_next_after_forced": f["next_length"].median(),
                    "median_next_after_earned": e["next_length"].median(),
                    "next_forced_after_forced": int(f["next_forced"].sum()),
                    "next_forced_after_earned": int(e["next_forced"].sum()),
                    "mw_p_unadjusted": p,
                }
            )
    # Return both tables.
    return pd.DataFrame(rows), pd.DataFrame(by_name)


def q6_runs(tab):
    """Run level: outcomes by whether the run had a forced promotion, within arm kind (and for all 99 runs pooled)."""
    # Start an empty list that will hold one row per stratum.
    rows = []
    # Strata: the two clean arm kinds, and every run.
    for name, sub in (
        ("schedule", tab[tab["kind"] == "schedule"]),
        ("constant", tab[tab["kind"] == "constant"]),
        ("all 99 runs", tab),
    ):
        # Split by any forced promotion.
        f, n = sub[sub["n_forced"] > 0], sub[sub["n_forced"] == 0]
        # Mann-Whitney on solo wins when both groups have at least 2 runs.
        p_w = stats.mannwhitneyu(f["solo_wins"], n["solo_wins"]).pvalue if len(f) >= 2 and len(n) >= 2 else np.nan
        # Spearman of forced count against solo wins.
        rho, p_r = stats.spearmanr(sub["n_forced"], sub["solo_wins"]) if len(sub) > 3 else (np.nan, np.nan)
        # Store one row for this stratum, including run length in updates (censored at the cap).
        rows.append(
            {
                "stratum": name,
                "runs": len(sub),
                "runs_forced": len(f),
                "runs_not_forced": len(n),
                "wins_median_forced": f["solo_wins"].median(),
                "wins_median_not_forced": n["solo_wins"].median(),
                "wins_mean_forced": f["solo_wins"].mean(),
                "wins_mean_not_forced": n["solo_wins"].mean(),
                "mw_p_unadjusted": p_w,
                "spearman_forced_count_vs_wins": rho,
                "spearman_p_unadjusted": p_r,
                "reached_forced": int(f["reached"].sum()),
                "reached_not_forced": int(n["reached"].sum()),
                "run_length_median_forced": f["iterations"].median(),
                "run_length_median_not_forced": n["iterations"].median(),
            }
        )
    # Turn the list of rows into a table.
    return pd.DataFrame(rows)


def q6_by_lesson(led, tab):
    """For each lesson, runs forced there versus runs that entered it and were not forced: updates after it, wins."""
    # Run outcomes indexed by run name, for lookup.
    out = tab.set_index("run")
    # Start an empty list that will hold one row per lesson and arm kind.
    rows = []
    # Go through each lesson that can be forced; the last one (generalise) has no patience exit.
    for lesson in common.LESSON_ORDER[:-1]:
        # Ledger rows of this lesson for the two clean arm kinds.
        g = led[(led["lesson"] == lesson) & led["arm"].map(kind_of).isin(["schedule", "constant"])]
        # Updates spent after this lesson ended, per run: run length minus the end of this lesson.
        g = g.assign(
            after=[
                out.loc[r, "iterations"] - (e + n) for r, e, n in zip(g["run"], g["entry"], g["length"], strict=True)
            ],
            wins=[out.loc[r, "solo_wins"] for r in g["run"]],
            kind=g["arm"].map(kind_of),
        )
        # Go through each arm kind separately.
        for kind, gk in g.groupby("kind"):
            # Forced runs, and runs that earned the promotion.
            f, e = gk[gk["forced"]], gk[gk["earned"]]
            # Only report lessons with at least one forced run.
            if len(f) == 0:
                # Move on to the next arm kind.
                continue
            # Store one row for this lesson and arm kind.
            rows.append(
                {
                    "lesson": lesson,
                    "kind": kind,
                    "forced_runs": len(f),
                    "earned_runs": len(e),
                    "after_median_forced": f["after"].median(),
                    "after_median_earned": e["after"].median() if len(e) else np.nan,
                    "wins_median_forced": f["wins"].median(),
                    "wins_median_earned": e["wins"].median() if len(e) else np.nan,
                    "forced_seeds": ",".join(f"{s}" for s in sorted(f["seed"])),
                }
            )
    # Turn the list of rows into a table.
    return pd.DataFrame(rows)


def main():
    """Run the analyses and write the CSVs."""
    # Create the command-line parser.
    ap = argparse.ArgumentParser()
    # --tables is the folder that build_tables.py wrote its CSV files into.
    ap.add_argument("--tables", required=True)
    # Read what the user typed on the command line.
    args = ap.parse_args()
    # Read the iteration, lesson and run tables.
    it, led, runs = common.read_tables(args.tables)
    # Q5: compare prolonged lessons in the window 300-399 after entry.
    per, win = q5_window(it, led)
    # Q5: per-run table with success, forced counts and summaries.
    tab = q5_runs(it, led, runs)
    # Q6: next-lesson length and forced share after a forced versus an earned exit.
    nxt, by_name = q6_next(led)
    # Q6: run-level outcomes by whether the run had a forced promotion.
    run_lvl = q6_runs(tab)
    # Q6: per-lesson comparison of forced versus earned runs.
    by_les = q6_by_lesson(led, tab)
    # Write each result table to its own CSV.
    for name, t in (
        ("q5_window_per_lesson", per),
        ("q5_window", win),
        ("q5_runs_success", tab),
        ("q6_next_lesson", nxt),
        ("q6_next_by_name", by_name),
        ("q6_run_level", run_lvl),
        ("q6_by_lesson", by_les),
    ):
        # Write this table to the CSV named after it.
        common.write_csv(t, os.path.join(args.tables, f"{name}.csv"))
    # Widen the pandas print settings so wide tables are not wrapped.
    pd.set_option("display.width", 250)
    # Allow up to 40 columns to be shown.
    pd.set_option("display.max_columns", 40)
    # Go through the four summary tables.
    for t in (win, nxt, run_lvl, by_les):
        # Print this table.
        print(t.to_string(index=False))


# Run main only when this file is executed directly, not when another script imports it.
if __name__ == "__main__":
    # Start the analysis.
    main()
