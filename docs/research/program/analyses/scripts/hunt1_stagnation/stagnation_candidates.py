"""Candidate stagnation detectors (roadmap 3.1a to 3.1c, plus the old rule) and their retrospective validation.

Why this exists: the first stagnation rule (the running best of the window statistic rose by at most 0.01 over 100
updates) flagged 58.7 percent of schedule updates and 73 percent of constant-rate updates, so it could not tell a stuck
lesson from a long one. Here each candidate is defined with its parameters fixed in the constants below, BEFORE any
number is computed, and is scored on three things: how much it flags (condition i), whether it flags more just before
a forced exit than just before an earned one (condition ii), and how much its flagged share moves across its
parameter grid (condition iii). Parameters may be chosen on the 6A-6D runs only; 6F runs are looked at afterwards.
3.1d (a fresh-batch probe) needs games that were never played, so it cannot be computed from existing runs.

Usage: nice -n 19 python3 -I stagnation_candidates.py --tables TABLES --out OUT
Status: retrospective, exploratory. Nothing here is a trigger and nothing was run with it.
"""

import argparse  # command-line options
import importlib.util  # loads the sibling module without touching sys.path
import os  # path joins

import numpy as np  # arrays and rolling windows
import pandas as pd  # tables
from numpy.lib.stride_tricks import sliding_window_view  # rolling windows without copying

# Load h1_common.py from this script's folder (python3 -I does not put that folder on the import path).
_spec = importlib.util.spec_from_file_location(
    "h1_common", os.path.join(os.path.dirname(os.path.abspath(__file__)), "h1_common.py")
)
# An empty module object built from that specification.
h1 = importlib.util.module_from_spec(_spec)
# Execute the file's code into the module object.
_spec.loader.exec_module(h1)

# ---- Parameters fixed before computing (do not edit after seeing results) ----
# Old rule: stagnant when the running best rose by at most EPS over the last W updates.
OLD_GRID = [(w, 0.01) for w in (50, 100, 200)]
# Primary old-rule setting, the one the retrospective lane used.
OLD_PRIMARY = (100, 0.01)
# 3.1a trend: window W, slope threshold s (as a fraction of the bar per 100 updates), upper 95 percent bound.
TREND_GRID = [(w, s) for w in (100, 200) for s in (0.01, 0.02)]
# Primary trend setting.
TREND_PRIMARY = (100, 0.02)
# Point-estimate variant of 3.1a (declared here too, before computing): same windows, the slope itself, no interval.
# 3.1b window-mean change: window W, band of k standard errors.
MEAN_GRID = [(w, k) for w in (50, 100) for k in (1.5, 2.0)]
# Primary window-mean setting.
MEAN_PRIMARY = (100, 2.0)
# 3.1c level: fraction f of the bar, from update T, using the mean of the last LEVEL_SMOOTH updates (added parameter).
LEVEL_GRID = [(f, t) for f in (0.05, 0.1, 0.25) for t in (200, 300)]
# Primary level setting.
LEVEL_PRIMARY = (0.1, 200)
# Number of recent updates averaged by the level rule so a single noisy update does not decide it.
LEVEL_SMOOTH = 20
# A lesson-level alarm needs the flag on for this many consecutive updates.
PERSIST = 25
# The forced-exit and earned-exit comparison looks at this many updates before the exit.
PRE_EXIT = 100
# Lessons shorter than this cannot show a flag in their last PRE_EXIT updates for every candidate.
MIN_LENGTH = 300
# Condition (i) threshold: the share of lesson-updates after update 200 that may be flagged in constant 64-game arms.
COND_I_MAX = 0.25
# Condition (ii): the forced-to-earned flag-rate ratio must be at least this.
COND_II_MIN = 3.0
# Condition (iii): the flagged share may move by at most this many points across the candidate's grid.
COND_III_MAX = 0.10
# Seed for the shuffle noise floor and the bootstrap.
SEED = 0
# Bootstrap resamples for the ratio interval.
N_BOOT = 500


def flags_old(j, w, eps):
    """Old rule: True where the running maximum of `j` rose by at most `eps` over the last `w` updates."""
    # The running best so far.
    best = np.maximum.accumulate(j)
    # The flag array starts all False (undefined at the start).
    flag = np.zeros(len(j), dtype=bool)
    # Defined from update w on.
    defined = np.zeros(len(j), dtype=bool)
    # Only lessons longer than the window have any defined update.
    if len(j) > w:
        # Compare the best now with the best w updates ago.
        flag[w:] = (best[w:] - best[:-w]) <= eps
        # Mark those updates as defined.
        defined[w:] = True
    # Hand back both arrays.
    return flag, defined


def flags_trend(j, w, s, bar, use_interval):
    """3.1a: True where the least-squares slope over the last `w` updates is below `s * bar` per 100 updates.

    With `use_interval` the upper 95 percent bound of the slope is compared (the roadmap's rule); without, the slope
    itself is compared (the point-estimate variant).
    """
    # Start with nothing flagged and nothing defined.
    flag = np.zeros(len(j), dtype=bool)
    # Defined once a full window exists.
    defined = np.zeros(len(j), dtype=bool)
    # Too short for one window: nothing to compute.
    if len(j) < w or not np.isfinite(bar):
        # Return the empty arrays.
        return flag, defined
    # Every window of w consecutive values, one per row.
    win = sliding_window_view(j, w)
    # Positions 0..w-1 centred on their mean, so the slope is a dot product.
    xc = np.arange(w) - (w - 1) / 2.0
    # Sum of squared centred positions.
    sxx = float((xc**2).sum())
    # Least-squares slope of each window (change in J per update).
    slope = win @ xc / sxx
    # Total sum of squares of each window around its own mean.
    sst = ((win - win.mean(axis=1, keepdims=True)) ** 2).sum(axis=1)
    # Residual sum of squares after removing the fitted line (never below zero).
    sse = np.maximum(sst - slope**2 * sxx, 0.0)
    # Standard error of the slope.
    se = np.sqrt(sse / (w - 2) / sxx)
    # The quantity compared with the threshold: upper bound or the slope itself, per 100 updates.
    stat = (slope + (1.96 * se if use_interval else 0.0)) * 100.0
    # Window ending at update t fills positions w-1 onward.
    flag[w - 1 :] = stat < s * bar
    # Mark them as defined.
    defined[w - 1 :] = True
    # Hand back both arrays.
    return flag, defined


def flags_mean(j, w, k):
    """3.1b: True where the mean of the last `w` updates exceeds the mean of the `w` before by under `k` standard errors."""
    # Start with nothing flagged and nothing defined.
    flag = np.zeros(len(j), dtype=bool)
    # Defined once two full windows exist.
    defined = np.zeros(len(j), dtype=bool)
    # Too short: nothing to compute.
    if len(j) < 2 * w:
        # Return the empty arrays.
        return flag, defined
    # All windows of w values; the window ending at t is row t-w+1.
    win = sliding_window_view(j, w)
    # Means of every window.
    mean = win.mean(axis=1)
    # Sample variances of every window.
    var = win.var(axis=1, ddof=1)
    # Recent windows are rows w..end; the windows before them are rows 0..end-w.
    diff = mean[w:] - mean[:-w]
    # Standard error of the difference of two window means.
    se = np.sqrt(var[w:] / w + var[:-w] / w)
    # Flag when the gain is not more than k standard errors (a zero gain with zero noise counts as flagged).
    flag[2 * w - 1 :] = diff <= k * se
    # Mark those updates defined.
    defined[2 * w - 1 :] = True
    # Hand back both arrays.
    return flag, defined


def flags_level(j, f, t_min, bar):
    """3.1c: True from update `t_min` on where the mean of the last LEVEL_SMOOTH updates is below `f * bar`."""
    # Start with nothing flagged and nothing defined.
    flag = np.zeros(len(j), dtype=bool)
    # Defined once t_min updates have passed.
    defined = np.zeros(len(j), dtype=bool)
    # No bar, or too short: nothing to compute.
    if len(j) <= t_min or not np.isfinite(bar):
        # Return the empty arrays.
        return flag, defined
    # Trailing mean over LEVEL_SMOOTH updates.
    sm = h1.rolling_mean(j, LEVEL_SMOOTH)
    # Compare it with the fraction of the bar from t_min on.
    flag[t_min:] = sm[t_min:] < f * bar
    # Mark those updates defined.
    defined[t_min:] = True
    # Hand back both arrays.
    return flag, defined


def flags_progress(j, bar, w=100, k=2.0, delta=0.1):
    """Genuine progress (roadmap 3.2): the window mean rose by more than k standard errors AND by at least delta * bar."""
    # Reuse the window-mean machinery: not stagnant by 3.1b.
    stag, defined = flags_mean(j, w, k)
    # The size of the rise in the window mean, recomputed for the minimum-gain condition.
    gain = np.full(len(j), np.nan)
    # Only possible with two full windows.
    if len(j) >= 2 * w:
        # Means of every window of w values.
        mean = sliding_window_view(j, w).mean(axis=1)
        # Recent minus previous window mean.
        gain[2 * w - 1 :] = mean[w:] - mean[:-w]
    # Progress needs a significant rise and a gain of at least delta times the bar.
    prog = defined & ~stag & (gain >= delta * bar if np.isfinite(bar) else False)
    # Hand back both arrays.
    return prog, defined


def candidate_table():
    """List every (family, label, function of (j, bar)) to evaluate, in a fixed order."""
    # An empty list to fill.
    cands = []
    # Old rule over its grid.
    for w, e in OLD_GRID:
        # Bind the loop values as default arguments so each lambda keeps its own.
        cands.append(("old", f"W{w}_eps{e}", lambda j, bar, w=w, e=e: flags_old(j, w, e)))
    # Trend rule with the interval, over its grid.
    for w, s in TREND_GRID:
        # One entry per grid point.
        cands.append(("A_trend_ci", f"W{w}_s{s}", lambda j, bar, w=w, s=s: flags_trend(j, w, s, bar, True)))
    # Trend rule on the point estimate.
    for w, s in TREND_GRID:
        # One entry per grid point.
        cands.append(("A0_trend_point", f"W{w}_s{s}", lambda j, bar, w=w, s=s: flags_trend(j, w, s, bar, False)))
    # Window-mean rule.
    for w, k in MEAN_GRID:
        # One entry per grid point.
        cands.append(("B_mean_change", f"W{w}_k{k}", lambda j, bar, w=w, k=k: flags_mean(j, w, k)))
    # Level rule.
    for f, t in LEVEL_GRID:
        # One entry per grid point.
        cands.append(("C_level", f"f{f}_T{t}", lambda j, bar, f=f, t=t: flags_level(j, f, t, bar)))
    # Hand back the list.
    return cands


def lesson_inputs(it_by_run, led):
    """Return a list of dicts, one per lesson that ended by merit or patience and has a judged series."""
    # The list to fill.
    out = []
    # Only lessons that ended (the final open-ended lesson is excluded, as in the first retrospective).
    for _, row in led[led["exit_kind"].isin(["merit", "patience"])].iterrows():
        # The rows of this lesson.
        rows = h1.lesson_slice(it_by_run, row["run"], row["entry"], row["length"])
        # The window statistic, dropping missing values (they are skipped, as before).
        keep = rows["judged"].notna().to_numpy()
        # Nothing judged in this lesson: skip it.
        if keep.sum() == 0:
            # Move to the next lesson.
            continue
        # Store the series, the bar, the rate and the identity of the lesson.
        out.append(
            {
                "run": row["run"],  # run folder name
                "exp": row["exp"],  # experiment
                "arm": row["arm"],  # arm
                "lesson": row["lesson"],  # lesson name
                "forced": bool(row["forced"]),  # True when ended by patience
                "j": rows["judged"].to_numpy(dtype=float)[keep],  # the window statistic per update
                "lr": rows["lr"].to_numpy(dtype=float)[keep],  # the learning rate per update
                "bar": float(np.nanmedian(rows["judged_bar"].to_numpy(dtype=float))),  # the bar of the lesson
                "const64": bool(
                    row["schedule"] == "constant" and row["games_per_update"] == 64 and pd.isna(row["target_kl"])
                ),
                "split": "develop" if row["exp"] in h1.DEVELOP_EXPERIMENTS else "check",  # which half it belongs to
                "schedule": row["schedule"],  # constant, lesson, linear or cosine
                "kl_monitor": bool(pd.notna(row["target_kl"])),  # True when a target-KL stop was on
            }
        )
    # Hand back the list.
    return out


def first_alarm(flag, defined):
    """Index of the first update at which the flag has been on for PERSIST defined updates in a row, or -1."""
    # An update counts only when it is both defined and flagged.
    on = (flag & defined).astype(int)
    # Too short for any alarm.
    if len(on) < PERSIST:
        # No alarm possible.
        return -1
    # Running count of flagged updates in each trailing window of PERSIST updates.
    run = np.convolve(on, np.ones(PERSIST, dtype=int), mode="valid")
    # Windows where all PERSIST updates were flagged.
    hits = np.flatnonzero(run == PERSIST)
    # The update at the end of the first such window, or -1 when there is none.
    return int(hits[0] + PERSIST - 1) if len(hits) else -1


def summarise(lessons, flags, subset):
    """Score one candidate on one subset of lessons; return a dictionary of the selectivity measures."""
    # Indices of the lessons in the subset.
    idx = [i for i, ls in enumerate(lessons) if subset(ls)]
    # Condition (i): flagged share of updates after update 200 in constant 64-game arms.
    num = den = 0
    # Walk the constant-arm lessons of the subset.
    for i in idx:
        # Only lessons in constant 64-game arms without a KL stop.
        if not lessons[i]["const64"]:
            # Skip the rest.
            continue
        # Flag and defined arrays of this lesson.
        fl, de = flags[i]
        # Positions after update 200 that are defined.
        sel = de.copy()
        # Remove positions up to and including 199.
        sel[:200] = False
        # Count flagged and defined updates.
        num += int((fl & sel).sum())
        # Count the defined updates.
        den += int(sel.sum())
    # The share, or NaN with no data.
    share_const = num / den if den else float("nan")
    # Counts of flagged and defined updates in the last PRE_EXIT updates, by exit type, for lessons long enough.
    counts = {True: [0, 0, []], False: [0, 0, []]}
    # Lesson-level alarm bookkeeping: forced lessons alarmed, earned lessons with an early alarm, leads.
    n_lessons = {True: 0, False: 0}
    # Number alarmed.
    n_alarm = {True: 0, False: 0}
    # Lead times (updates between first alarm and exit) for alarmed lessons.
    leads = {True: [], False: []}
    # Walk the lessons of the subset.
    for i in idx:
        # The lesson and its flags.
        ls, (fl, de) = lessons[i], flags[i]
        # Too short to judge.
        if len(ls["j"]) < MIN_LENGTH:
            # Skip it.
            continue
        # Forced (True) or earned (False).
        key = ls["forced"]
        # Flagged and defined updates in the last PRE_EXIT updates.
        counts[key][0] += int((fl & de)[-PRE_EXIT:].sum())
        # The defined updates in that stretch.
        counts[key][1] += int(de[-PRE_EXIT:].sum())
        # Per-lesson pair kept for the bootstrap.
        counts[key][2].append((int((fl & de)[-PRE_EXIT:].sum()), int(de[-PRE_EXIT:].sum())))
        # Count the lesson.
        n_lessons[key] += 1
        # First alarm index.
        a = first_alarm(fl, de)
        # Lead time is the distance from the alarm to the end of the lesson.
        lead = len(ls["j"]) - a
        # A forced lesson is alarmed whenever there is an alarm; an earned lesson only if it came more than PRE_EXIT early.
        counted = a >= 0 and (key or lead > PRE_EXIT)
        # Record.
        if counted:
            # One more alarmed lesson of this type.
            n_alarm[key] += 1
            # And its lead time.
            leads[key].append(lead)
    # Pooled flag rates before forced and before earned exits.
    rate_f = counts[True][0] / counts[True][1] if counts[True][1] else float("nan")
    # Same for earned exits.
    rate_e = counts[False][0] / counts[False][1] if counts[False][1] else float("nan")
    # Bootstrap the ratio over lessons.
    rng = np.random.default_rng(SEED)
    # Ratios from the resamples.
    ratios = []
    # Only when both groups have lessons.
    if counts[True][2] and counts[False][2]:
        # Arrays of (flagged, defined) per lesson.
        af, ae = np.array(counts[True][2]), np.array(counts[False][2])
        # Resample lessons with replacement.
        for _ in range(N_BOOT):
            # Draw forced and earned lessons.
            bf = af[rng.integers(0, len(af), len(af))]
            # Earned draw.
            be = ae[rng.integers(0, len(ae), len(ae))]
            # Pooled rates in the resample.
            rf, re = bf[:, 0].sum() / max(bf[:, 1].sum(), 1), be[:, 0].sum() / max(be[:, 1].sum(), 1)
            # Keep the ratio when the earned rate is nonzero.
            if re > 0:
                # Store it.
                ratios.append(rf / re)
    # Interval from the resampled ratios (NaN when too few).
    lo, hi = np.percentile(ratios, [2.5, 97.5]) if len(ratios) > 50 else (float("nan"), float("nan"))
    # Package the measures.
    return {
        "flag_share_after200_const64": share_const,  # condition (i)
        "pre_forced_rate": rate_f,  # flag rate in the last 100 updates before a forced exit
        "pre_earned_rate": rate_e,  # flag rate in the last 100 updates before an earned exit
        "ratio": rate_f / rate_e if rate_e and rate_e > 0 else float("nan"),  # condition (ii) ratio
        "ratio_lo": lo,  # lower bootstrap bound
        "ratio_hi": hi,  # upper bootstrap bound
        "forced_lessons": n_lessons[True],  # eligible forced lessons
        "forced_alarmed": n_alarm[True],  # forced lessons with an alarm
        "earned_lessons": n_lessons[False],  # eligible earned lessons
        "earned_false_alarm": n_alarm[False],  # earned lessons alarmed more than PRE_EXIT updates before the exit
        "median_lead_forced": float(np.median(leads[True]))
        if leads[True]
        else float("nan"),  # lead before forced exits
        "min_lead_forced": float(np.min(leads[True])) if leads[True] else float("nan"),  # shortest lead
    }


def main():
    """Compute flags for every candidate, score them, apply the develop-selection rule, write CSVs."""
    # Options.
    ap = argparse.ArgumentParser()
    # Folder with the retro_curriculum tables.
    ap.add_argument("--tables", required=True)
    # Output folder.
    ap.add_argument("--out", required=True)
    # Parse.
    args = ap.parse_args()
    # Make sure the output folder exists.
    os.makedirs(args.out, exist_ok=True)
    # Load tables and split by run.
    it, led, _ = h1.read_tables(args.tables)
    # Per-run tables.
    by_run = h1.split_by_run(it)
    # One dict per lesson.
    lessons = lesson_inputs(by_run, led)
    # The candidate list.
    cands = candidate_table()
    # Subsets to score on: develop, check, and everything.
    subsets = {
        "develop_6A-6D": lambda ls: ls["split"] == "develop",
        "check_6F": lambda ls: ls["split"] == "check",
        "all": lambda ls: True,
        "hunt1passive_all": lambda ls: ls["lesson"] == "hunt 1 passive",
        "beat_lessons_all": lambda ls: ls["lesson"].startswith("beat"),
        "noKL_develop": lambda ls: ls["split"] == "develop" and not ls["kl_monitor"],
    }
    # Rows of the summary table.
    rows = []
    # Flags of every candidate, kept for the extra analyses below.
    all_flags = {}
    # Walk the candidates.
    for fam, label, fn in cands:
        # Compute flags for every lesson (primary data: the raw window statistic).
        flags = [fn(ls["j"], ls["bar"]) for ls in lessons]
        # Keep them.
        all_flags[(fam, label)] = flags
        # Score on every subset.
        for name, sub in subsets.items():
            # One dictionary of measures.
            res = summarise(lessons, flags, sub)
            # Add identity columns.
            res.update({"family": fam, "params": label, "subset": name})
            # Store.
            rows.append(res)
    # The long table.
    summ = pd.DataFrame(rows)
    # Order the columns with the identity first.
    cols = ["family", "params", "subset"] + [c for c in summ.columns if c not in ("family", "params", "subset")]
    # Save.
    summ[cols].to_csv(os.path.join(args.out, "stag_summary.csv"), index=False, float_format="%.4g")
    # Condition (iii): spread of the condition-(i) share and of the all-lesson flag share across each family's grid.
    spread = []
    # Per family and subset.
    for (fam, sub), grp in summ.groupby(["family", "subset"]):
        # Range of the constant-arm share across the grid.
        spread.append(
            {
                "family": fam,
                "subset": sub,
                "grid_points": len(grp),
                "share_min": grp["flag_share_after200_const64"].min(),
                "share_max": grp["flag_share_after200_const64"].max(),
                "range_points": grp["flag_share_after200_const64"].max() - grp["flag_share_after200_const64"].min(),
            }
        )
    # Save.
    pd.DataFrame(spread).to_csv(os.path.join(args.out, "stag_grid_spread.csv"), index=False, float_format="%.4g")
    # The develop-selection rule, fixed in advance: among a family's grid points that satisfy condition (i) on the
    # develop runs, take the largest (forced alarm share minus earned false-alarm share); ties go to grid order.
    dev = summ[summ["subset"] == "develop_6A-6D"].copy()
    # Forced alarm share minus earned false-alarm share.
    dev["score"] = dev["forced_alarmed"] / dev["forced_lessons"] - dev["earned_false_alarm"] / dev["earned_lessons"]
    # The chosen row per family.
    chosen = []
    # Walk the families (not the old rule: it is the reference, not a candidate).
    for fam in ["A_trend_ci", "A0_trend_point", "B_mean_change", "C_level"]:
        # Grid points of this family that pass condition (i) on the develop runs.
        ok = dev[(dev["family"] == fam) & (dev["flag_share_after200_const64"] <= COND_I_MAX)]
        # Pick the best by score, first in grid order on ties; or record that none passes.
        if len(ok):
            # The first row with the maximum score.
            best = ok.loc[ok["score"].idxmax()]
            # Record it.
            chosen.append(
                {"family": fam, "params": best["params"], "develop_score": best["score"], "passes_i_on_develop": True}
            )
        else:
            # Nothing passes condition (i): report the least-flagging point so the table is not silent.
            low = dev[dev["family"] == fam].sort_values("flag_share_after200_const64").iloc[0]
            # Record it with the flag.
            chosen.append(
                {"family": fam, "params": low["params"], "develop_score": low["score"], "passes_i_on_develop": False}
            )
    # The chosen settings.
    chosen = pd.DataFrame(chosen)
    # Save.
    chosen.to_csv(os.path.join(args.out, "stag_chosen_on_develop.csv"), index=False, float_format="%.4g")
    # Noise floor: shuffle the window statistic within every lesson and flag again, primary settings only.
    rng = np.random.default_rng(SEED)
    # Rows for the noise table.
    noise = []
    # The four candidates at their primary settings and the old rule.
    primary = [
        ("old", f"W{OLD_PRIMARY[0]}_eps{OLD_PRIMARY[1]}"),
        ("A_trend_ci", f"W{TREND_PRIMARY[0]}_s{TREND_PRIMARY[1]}"),
        ("A0_trend_point", f"W{TREND_PRIMARY[0]}_s{TREND_PRIMARY[1]}"),
        ("B_mean_change", f"W{MEAN_PRIMARY[0]}_k{MEAN_PRIMARY[1]}"),
        ("C_level", f"f{LEVEL_PRIMARY[0]}_T{LEVEL_PRIMARY[1]}"),
    ]
    # The functions of the primary candidates.
    fns = {(f, p): fn for f, p, fn in cands}
    # Walk them.
    for key in primary:
        # Flagged and defined updates after update 200, real and shuffled, over lessons of at least MIN_LENGTH.
        real = [0, 0]
        # Shuffled counts.
        shuf = [0, 0]
        # Walk the lessons.
        for ls in lessons:
            # Short lessons are excluded as in the other comparisons.
            if len(ls["j"]) < MIN_LENGTH:
                # Skip.
                continue
            # Real flags.
            fl, de = fns[key](ls["j"], ls["bar"])
            # After update 200 only.
            de2 = de.copy()
            # Blank the first 200 positions.
            de2[:200] = False
            # Add to the real counts.
            real[0] += int((fl & de2).sum())
            # And the defined count.
            real[1] += int(de2.sum())
            # Shuffled series: the same values in random order.
            fl2, de3 = fns[key](rng.permutation(ls["j"]), ls["bar"])
            # After update 200 only.
            de3[:200] = False
            # Add to the shuffled counts.
            shuf[0] += int((fl2 & de3).sum())
            # And the defined count.
            shuf[1] += int(de3.sum())
        # Record real and shuffled shares.
        noise.append(
            {"family": key[0], "params": key[1], "real_share": real[0] / real[1], "shuffled_share": shuf[0] / shuf[1]}
        )
    # Save.
    pd.DataFrame(noise).to_csv(os.path.join(args.out, "stag_noise_floor.csv"), index=False, float_format="%.4g")
    # Floor-exposure association: flag share at lesson time >= 461 (where the schedule rate is below 1e-4) in schedule
    # arms against constant 64-game arms, primary candidates only. A time-matched contrast, not a causal one.
    floor_rows = []
    # Walk the primary candidates.
    for key in primary:
        # Counts per group: flagged and defined at update >= 461 (index 461 onward).
        grp = {"schedule_lesson": [0, 0], "const64": [0, 0]}
        # Walk the lessons with their flags.
        for ls, (fl, de) in zip(lessons, all_flags[key], strict=True):
            # Choose the group; skip lessons in neither.
            if ls["schedule"] == "lesson" and ls["arm"] != "decay_slow":
                # Lesson-schedule arms with decay 0.005.
                g = "schedule_lesson"
            elif ls["const64"]:
                # Constant 64-game arms without KL.
                g = "const64"
            else:
                # Not compared here.
                continue
            # Positions from 461 on that are defined.
            sel = de.copy()
            # Blank the first 461.
            sel[:461] = False
            # Add to the group's counts.
            grp[g][0] += int((fl & sel).sum())
            # And the defined count.
            grp[g][1] += int(sel.sum())
        # One row per candidate.
        floor_rows.append(
            {
                "family": key[0],
                "params": key[1],
                "schedule_flag_share": grp["schedule_lesson"][0] / max(grp["schedule_lesson"][1], 1),
                "schedule_updates": grp["schedule_lesson"][1],
                "const_flag_share": grp["const64"][0] / max(grp["const64"][1], 1),
                "const_updates": grp["const64"][1],
            }
        )
    # Save.
    pd.DataFrame(floor_rows).to_csv(os.path.join(args.out, "stag_floor_exposure.csv"), index=False, float_format="%.4g")
    # Genuine progress: share of defined updates with progress in the last PRE_EXIT updates before forced and earned exits.
    prog_rows = []
    # Per split and exit type.
    for split in ("develop", "check", "all"):
        # Counts for forced and earned.
        cnt = {True: [0, 0], False: [0, 0]}
        # Walk lessons.
        for ls in lessons:
            # Split filter and length filter.
            if (split != "all" and ls["split"] != split) or len(ls["j"]) < MIN_LENGTH:
                # Skip.
                continue
            # Progress flags.
            pg, de = flags_progress(ls["j"], ls["bar"])
            # Count progress in the last PRE_EXIT updates.
            cnt[ls["forced"]][0] += int((pg & de)[-PRE_EXIT:].sum())
            # And the defined updates.
            cnt[ls["forced"]][1] += int(de[-PRE_EXIT:].sum())
        # One row per split.
        prog_rows.append(
            {
                "subset": split,
                "progress_share_pre_forced": cnt[True][0] / max(cnt[True][1], 1),
                "forced_updates": cnt[True][1],
                "progress_share_pre_earned": cnt[False][0] / max(cnt[False][1], 1),
                "earned_updates": cnt[False][1],
            }
        )
    # Save.
    pd.DataFrame(prog_rows).to_csv(os.path.join(args.out, "stag_progress.csv"), index=False, float_format="%.4g")
    # Which lessons the primary and the develop-chosen settings alarm on, by lesson name and exit type.
    keys = list(primary) + [(r["family"], r["params"]) for _, r in chosen.iterrows()]
    # Drop repeats while keeping order.
    keys = list(dict.fromkeys(keys))
    # Rows for the by-lesson table.
    by_lesson = []
    # Walk the settings.
    for key in keys:
        # The flags of this setting for every lesson.
        flags = all_flags[key]
        # Walk the lessons with their flags.
        for ls, (fl, de) in zip(lessons, flags, strict=True):
            # Lessons too short to judge are left out, as elsewhere.
            if len(ls["j"]) < MIN_LENGTH:
                # Skip.
                continue
            # First alarm and its lead time.
            a = first_alarm(fl, de)
            # The lead is the distance from the alarm to the end of the lesson.
            lead = len(ls["j"]) - a
            # An earned lesson counts as alarmed only when the alarm came well before the exit.
            alarmed = a >= 0 and (ls["forced"] or lead > PRE_EXIT)
            # Record one row per lesson.
            by_lesson.append(
                {
                    "family": key[0],
                    "params": key[1],
                    "split": ls["split"],
                    "lesson": ls["lesson"],
                    "forced": ls["forced"],
                    "alarmed": alarmed,
                    "lead": lead if alarmed else np.nan,
                }
            )
    # Aggregate: lessons, alarmed, median lead.
    agg = (
        pd.DataFrame(by_lesson)
        .groupby(["family", "params", "split", "lesson", "forced"])
        .agg(lessons=("alarmed", "size"), alarmed=("alarmed", "sum"), median_lead=("lead", "median"))
        .reset_index()
    )
    # Save.
    agg.to_csv(os.path.join(args.out, "stag_by_lesson.csv"), index=False, float_format="%.4g")
    # Counts of lessons by subset, for the write-up.
    cnts = pd.DataFrame(
        [
            {"split": ls["split"], "forced": ls["forced"], "long": len(ls["j"]) >= MIN_LENGTH, "lesson": ls["lesson"]}
            for ls in lessons
        ]
    )
    # Save them.
    cnts.groupby(["split", "forced", "long"]).size().reset_index(name="lessons").to_csv(
        os.path.join(args.out, "stag_lesson_counts.csv"), index=False
    )
    # Short note on the screen.
    print(f"{len(lessons)} lessons, {len(cands)} candidate settings, results in {args.out}")


# Run main only when the file is executed, not when it is imported.
if __name__ == "__main__":
    # Start.
    main()
