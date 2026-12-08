"""Stage analysis for experiment 6A: cells, lessons, contrasts and the verdict, from the run folders under results/.

Written 2026-12-08 before the treatment outcomes were seen (control_s22 and k_strong_s16 were finished; k_strong_s19
was running). Spec: EXP6_DESIGN.md 1.7 (the plan and the verdict rule), EXP6_STATS_REVIEW.md section 5 (which test
and correction per outcome; row 12 for the window-to-batch share), EXP6_CONTROL_REUSE.md conditions 1 and 5 (no
hours-based outcome against the archived controls; the control arm has no KL columns).

Usage:
  python3 stage_analysis.py --results results --control control --arms k_strong,k_mild --legacy-control batch64 --out OUT

An arm name is the folder prefix before _s<seed>_<stamp>; the latest stamped folder with a results.csv wins at a seed.
The legacy prefix names the archived 5b cells that stand in as controls at the seeds the stage did not rerun.
Outputs under --out: cells.csv, by_lesson.csv, contrasts.csv, summary.md, wins_by_seed.png.
"""

import argparse
import glob
import itertools
import json
import os
import re

import matplotlib

matplotlib.use("Agg")  # no display on the training machine
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

SEEDS = (16, 19, 20, 21, 22)  # screening set S1, EXP6_DESIGN.md 1.2
CAP = 3150  # the iteration cap: right-censoring point of the criterion time
GAMES_PER_ITER = 64  # learning games an iteration in every 6A arm
SHARE_LESSONS = ("survive", "survive the rules")  # extra_confirmation.wins is a share here, a count of games elsewhere
BOOT = 10_000
RNG = np.random.default_rng(6)


# ---------------------------------------------------------------- finding and reading cells
def cells(results, prefix):
    """Map seed -> folder for one arm prefix; a folder without results.csv (still running) is skipped."""
    out = {}
    for d in sorted(glob.glob(os.path.join(results, prefix + "_s*_2*"))):
        m = re.match(re.escape(prefix) + r"_s(\d+)_", os.path.basename(d))
        if m and int(m.group(1)) in SEEDS and os.path.exists(os.path.join(d, "results.csv")):
            out[int(m.group(1))] = d  # sorted by stamp, so the latest folder wins
    return out


def control_cells(a):
    """The control arm: archived legacy cells, overridden by a rerun control only when the rerun is at least as long.

    The pilot's 300-iteration control_s16 must not shadow the full archived batch64_s16.
    """
    ctrl = cells(a.results, a.legacy_control) if a.legacy_control else {}
    legacy = set(ctrl)
    for seed, d in cells(a.results, a.control).items():
        n = pd.read_csv(os.path.join(d, "results.csv"))["iterations"].iloc[0]
        if seed not in ctrl or n >= pd.read_csv(os.path.join(ctrl[seed], "results.csv"))["iterations"].iloc[0]:
            ctrl[seed] = d
            legacy.discard(seed)
    return ctrl, legacy


def learning_rows(d):
    """The learning table of the run, one row per iteration, with the 0.12.0 KL columns present (NaN if archived)."""
    f = sorted(glob.glob(os.path.join(d, "runs", "ppo*", "learning.json")))[-1]
    r = pd.DataFrame(json.load(open(f)))
    for col in ("extra_kl", "extra_early_stopped", "extra_update_epochs"):
        if col not in r:
            r[col] = np.nan  # the 0.11.1 archived controls predate these columns (CONTROL_REUSE condition 5)
    r["extra_early_stopped"] = r["extra_early_stopped"].astype(float)  # bool -> 0/1 so .mean() is a share
    if (
        r["extra_kl"].isna().all()
    ):  # no KL monitor ran (every control): the pass count and stop flag are not a diagnostic
        r[["extra_early_stopped", "extra_update_epochs"]] = np.nan
    # since_promotion counts iterations since the lesson last changed, for the first-ten-updates KL contrast.
    promoted = r["lesson"].ne(r["lesson"].shift()) & (r.index > 0)
    r["since_promotion"] = r.groupby(promoted.cumsum()).cumcount()
    return r


def batch_share(row):
    """The confirmation batch's share on fresh seeds, by the lesson-based rule of EXP6_STATS_REVIEW.md row 12."""
    c = row["extra_confirmation"]
    return c["wins"] if row["lesson"] in SHARE_LESSONS else c["wins"] / c["games"]


def cell_summary(d, arm, seed, legacy):
    """One row of cells.csv plus the learning rows and the ledger, for the lesson table."""
    res = pd.read_csv(os.path.join(d, "results.csv")).iloc[0]
    ledger = pd.read_csv(os.path.join(d, "promotions", "promotions.csv"))
    r = learning_rows(d)
    forced = ledger.loc[ledger["exit"] == "patience", "lesson"].tolist()
    entered23 = ledger.loc[ledger["lesson"] == "beat 23", "entered"]
    met = bool(res["reached_criterion"])
    out = dict(
        arm=arm,
        seed=seed,
        folder=os.path.basename(d),
        legacy=legacy,
        iterations=int(res["iterations"]),
        learning_games=GAMES_PER_ITER * int(res["iterations"]),
        # The archived 0.11.1 controls' wall clock is not comparable with 0.12.x cells (CONTROL_REUSE condition 1), so
        # their hours are blanked here rather than printed beside the arms' hours.
        hours=np.nan if legacy else res["train_seconds"] / 3600,
        criterion_met=met,
        # Right-censored at the cap: a run that never met the criterion contributes CAP with censored=True.
        it_to_criterion=res["iterations_to_criterion"] if met else CAP,
        censored=not met,
        hours_to_criterion=res["seconds_to_criterion"] / 3600 if met and not legacy else np.nan,
        forced=len(forced) > 0,
        forced_lessons="; ".join(forced),
        final_lesson=r["lesson"].iloc[-1],
        # Ladder climb (review row 8): iterations to enter beat 23, CAP and a flag when the run never got there.
        enter_beat23=int(entered23.iloc[0]) if len(entered23) else CAP,
        never_beat23=len(entered23) == 0,
        merit_exits=int((ledger["exit"] == "merit").sum()),
        confirmation_attempts=int(ledger["attempts"].sum()),
        wins75=int(round(res["tournament_win_rate"] * 75)),
        pop_rate=res["population_win_rate"],
        val_final=res["final_val_win_rate"],
        entropy_final=r["entropy"].iloc[-1],
    )
    if r["extra_kl"].notna().any():  # treatment only: the control carries no KL monitor
        out.update(
            kl_median=r["extra_kl"].median(),
            kl_p90=r["extra_kl"].quantile(0.9),
            early_stop_share=r["extra_early_stopped"].mean(),
            epochs_mean=r["extra_update_epochs"].mean(),
        )
    return out, r, ledger


def lesson_table(r, ledger, arm, seed):
    """One row per lesson of one run: duration, cost, KL diagnostics, and the window-to-batch gap."""
    g = r.groupby("lesson", sort=False)
    first = r[r["since_promotion"] < 10].groupby("lesson", sort=False)["extra_kl"].median()
    later = r[r["since_promotion"] >= 10].groupby("lesson", sort=False)["extra_kl"].median()
    t = pd.DataFrame(
        dict(
            iterations=g.size(),
            seconds_per_iter=g["seconds"].mean(),
            entropy_mean=g["entropy"].mean(),
            kl_median=g["extra_kl"].median(),
            kl_first10=first,
            kl_later=later,
            early_stop_share=g["extra_early_stopped"].mean(),
            epochs_mean=g["extra_update_epochs"].mean(),
        )
    )
    b = r[r["extra_confirmation"].apply(lambda c: isinstance(c, dict))].copy()
    if len(b):
        b["batch_share"] = b.apply(batch_share, axis=1)
        gb = b.groupby("lesson", sort=False)
        t["n_batches"] = gb.size()
        t["window_judged_median"] = gb["judged"].median()
        t["batch_share_median"] = gb["batch_share"].median()
        t["gap_median"] = (b["judged"] - b["batch_share"]).groupby(b["lesson"], sort=False).median()
    t = t.join(ledger.set_index("lesson")[["entered", "exit", "attempts", "skill_at_exit"]])
    t.insert(0, "seed", seed)
    t.insert(0, "arm", arm)
    return t.reset_index().sort_values("entered")


# ---------------------------------------------------------------- statistics
def sign_flip_p(diff):
    """Exact two-sided permutation p of a paired mean: enumerate every sign pattern over the pairs (2^n)."""
    diff = np.asarray(diff, float)
    obs = abs(diff.mean())
    means = [abs((diff * s).mean()) for s in itertools.product((1, -1), repeat=len(diff))]
    return np.mean([m >= obs - 1e-12 for m in means])


def holm(ps):
    """Holm step-down adjusted p-values (NaN entries are left out of the count)."""
    ps = np.asarray(ps, float)
    adj = np.full(len(ps), np.nan)
    idx = np.where(~np.isnan(ps))[0]
    order = idx[np.argsort(ps[idx])]
    m, running = len(order), 0.0
    for k, i in enumerate(order):
        running = max(running, (m - k) * ps[i])  # step-down: each adjusted p is at least the previous
        adj[i] = min(1.0, running)
    return adj


def hedges_g(x, y):
    """Standardised mean difference with the small-sample correction."""
    nx, ny = len(x), len(y)
    sp = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1)) / (nx + ny - 2))
    return (np.mean(x) - np.mean(y)) / sp * (1 - 3 / (4 * (nx + ny) - 9)) if sp > 0 else np.nan


def rmst(time, event, tau=CAP):
    """Restricted mean time to the criterion: the area under the Kaplan-Meier curve up to tau."""
    time, event = np.asarray(time, float), np.asarray(event, bool)
    s, prev, area = 1.0, 0.0, 0.0
    for t in np.unique(time[event & (time <= tau)]):
        area += s * (t - prev)  # survival held at s from the previous event time to this one
        at_risk, d = (time >= t).sum(), (event & (time == t)).sum()
        s *= 1 - d / at_risk
        prev = t
    return area + s * (tau - prev)


def logrank_p(time, event, group):
    """Log-rank p from statsmodels' survdiff; NaN when the library is absent or no event occurred."""
    try:
        from statsmodels.duration.survfunc import survdiff
    except ImportError:
        return np.nan
    if not np.any(event):
        return np.nan
    return survdiff(np.asarray(time), np.asarray(event, int), np.asarray(group))[1]


def wilson(k, n, z=1.96):
    """Wilson 95 percent interval of a binomial share."""
    centre = (k + z**2 / 2) / (n + z**2)
    half = z * np.sqrt(k * (n - k) / n + z**2 / 4) / (n + z**2)
    return centre - half, centre + half


def contrast(arm, x, c):
    """Every statistic of one arm against the control, from the two cells tables (x: the arm, c: the control)."""
    common = sorted(set(x["seed"]) & set(c["seed"]))
    xa, ca = x.set_index("seed"), c.set_index("seed")
    xw, cw = x["wins75"].to_numpy(float), c["wins75"].to_numpy(float)
    out = dict(
        arm=arm,
        n_arm=len(x),
        n_control=len(c),
        paired_seeds=" ".join(map(str, common)),
        control_wins=" ".join(map(str, c["wins75"])),
        arm_wins=" ".join(map(str, x["wins75"])),
    )
    # Primary, competence (review rows 1 to 4): Welch's t is the pre-registered test and feeds the verdict.
    out["win_diff"] = xw.mean() - cw.mean()
    if len(x) > 1 and len(c) > 1:
        w = stats.ttest_ind(xw, cw, equal_var=False)
        ci = w.confidence_interval(0.95)
        out.update(
            welch_t=w.statistic,
            welch_p=w.pvalue,
            win_ci_lo=ci.low,
            win_ci_hi=ci.high,
            hedges_g=hedges_g(xw, cw),
            mannwhitney_p=stats.mannwhitneyu(xw, cw, alternative="two-sided", method="exact").pvalue,
        )
    if len(common) > 1:
        d = (xa.loc[common, "wins75"] - ca.loc[common, "wins75"]).to_numpy(float)
        pt = stats.ttest_rel(xa.loc[common, "wins75"], ca.loc[common, "wins75"])
        boots = RNG.choice(d, size=(BOOT, len(d))).mean(axis=1)
        out.update(
            paired_diffs=" ".join(f"{v:+.0f}" for v in d),
            paired_mean=d.mean(),
            paired_t=pt.statistic,
            paired_t_p=pt.pvalue,
            signflip_p=sign_flip_p(d),
            paired_boot_lo=np.percentile(boots, 2.5),
            paired_boot_hi=np.percentile(boots, 97.5),
        )
    # Pooled count on the common 75-game panel (descriptive, "on these 75 games").
    kx, kc, nx, nc = xw.sum(), cw.sum(), 75 * len(x), 75 * len(c)
    out.update(pooled_rate_arm=kx / nx, pooled_rate_control=kc / nc)
    out["pooled_wilson_lo"], out["pooled_wilson_hi"] = wilson(kx, nx)
    out["pooled_fisher_p"] = stats.fisher_exact([[kx, nx - kx], [kc, nc - kc]])[1]
    # Efficiency (row 7): restricted mean iterations to the criterion at the cap; descriptive at this n.
    tx, ex = x["it_to_criterion"].to_numpy(float), x["criterion_met"].to_numpy(bool)
    tc, ec = c["it_to_criterion"].to_numpy(float), c["criterion_met"].to_numpy(bool)
    out.update(rmst_arm=rmst(tx, ex), rmst_control=rmst(tc, ec), met_arm=int(ex.sum()), met_control=int(ec.sum()))
    out["rmst_diff"] = out["rmst_arm"] - out["rmst_control"]  # negative = the arm reaches the criterion sooner
    out["logrank_p"] = logrank_p(np.r_[tx, tc], np.r_[ex, ec], np.r_[np.ones(len(tx)), np.zeros(len(tc))])
    out["fisher_met_p_greater"] = stats.fisher_exact(
        [[ex.sum(), len(ex) - ex.sum()], [ec.sum(), len(ec) - ec.sum()]], alternative="greater"
    )[1]
    if len(x) > 1 and len(c) > 1:
        bx = RNG.integers(0, len(x), size=(BOOT, len(x)))
        bc = RNG.integers(0, len(c), size=(BOOT, len(c)))
        bd = np.array([rmst(tx[i], ex[i]) - rmst(tc[j], ec[j]) for i, j in zip(bx, bc, strict=True)])
        out["rmst_boot_lo"], out["rmst_boot_hi"] = np.percentile(bd, [2.5, 97.5])
    # Ladder climb (row 8): Welch's t on iterations to enter beat 23; Mann-Whitney on the merit-exit count.
    out["enter23_diff"] = x["enter_beat23"].mean() - c["enter_beat23"].mean()
    out["merit_exits_diff"] = x["merit_exits"].mean() - c["merit_exits"].mean()
    if len(x) > 1 and len(c) > 1:
        out["enter23_welch_p"] = stats.ttest_ind(x["enter_beat23"], c["enter_beat23"], equal_var=False).pvalue
        out["merit_exits_mw_p"] = stats.mannwhitneyu(x["merit_exits"], c["merit_exits"], method="exact").pvalue
        out["pop_rate_mw_p"] = stats.mannwhitneyu(x["pop_rate"], c["pop_rate"], method="exact").pvalue
    # Secondary: population rate.
    out["pop_rate_diff"] = x["pop_rate"].mean() - c["pop_rate"].mean()
    # Wall clock against control_s22 only (CONTROL_REUSE condition 1): the archived cells ran on 0.11.1 hardware speed.
    new = [s for s in common if not ca.loc[s, "legacy"]]
    out["hours_control_seeds"] = " ".join(map(str, new))
    if new:
        out["hours_diff_vs_new_control"] = (xa.loc[new, "hours"] - ca.loc[new, "hours"]).mean()
        out["hours_to_criterion_arm"] = xa.loc[new, "hours_to_criterion"].mean()
        out["hours_to_criterion_control"] = ca.loc[new, "hours_to_criterion"].mean()
    return out


def verdict(row):
    """EXP6_DESIGN.md 1.7: beats = Holm p < 0.05 and win difference >= 5 and restricted mean not worse;
    fails = the 95 percent interval of the win difference excludes +5, read as its upper bound below +5 (1.7 item 5
    calls that "evidence of a negligible effect"; an interval wholly above +5 is not a failure); otherwise inconclusive.
    """
    if pd.isna(row.get("welch_p_holm", np.nan)):
        return "not computable"
    if row["welch_p_holm"] < 0.05 and row["win_diff"] >= 5 and row["rmst_diff"] <= 0:
        return "beats control"
    if row["win_ci_hi"] < 5:
        return "fails"
    return "inconclusive"


# ---------------------------------------------------------------- output
def fmt(v):
    """Three significant figures for floats, blank for NaN, str otherwise."""
    if isinstance(v, (float, np.floating)):
        return "" if pd.isna(v) else f"{v:.3g}"
    return "" if pd.isna(v) else str(v)


def md_table(df, cols=None):
    """A Markdown table of the chosen columns (those present), without a tabulate dependency."""
    df = df if cols is None else df[[c for c in cols if c in df]]
    lines = ["| " + " | ".join(df.columns) + " |", "| " + " | ".join("---" for _ in df.columns) + " |"]
    lines += ["| " + " | ".join(fmt(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def plot_wins(t, path):
    """Solo wins of 75 by seed, one line per arm."""
    fig, ax = plt.subplots(figsize=(6, 3.5))
    colours = {"control": "#2a78d6", "k_strong": "#eb6834", "k_mild": "#1baf7a"}
    for arm, g in t.groupby("arm", sort=False):
        g = g.sort_values("seed")
        ax.plot(g["seed"].astype(str), g["wins75"], "o-", label=arm, color=colours.get(arm, "#52514e"), lw=1)
    ax.set_xlabel("seed")
    ax.set_ylabel("solo wins of 75")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def self_check():
    """Asserts on the statistics helpers against values known by hand and from EXP6_STATS_REVIEW.md 3.1."""
    # The five controls: events at 1,808 and 2,836, three censored at the cap; the review quotes 2,819.
    assert abs(rmst([3150, 3150, 1808, 2836, 3150], [0, 0, 1, 1, 0]) - 2818.8) < 0.1
    assert (
        sign_flip_p([1, 2, 3, 4, 5]) == 2 / 32
    )  # only the all-positive and all-negative patterns reach the observed mean
    assert np.allclose(holm([0.01, 0.04]), [0.02, 0.04])
    assert np.isnan(holm([0.03, np.nan])[1]) and holm([0.03, np.nan])[0] == 0.03
    # The verdict rule: an interval wholly above +5 that misses "beats" is inconclusive, not a failure.
    base = dict(welch_p_holm=0.02, win_diff=8.0, rmst_diff=-10.0, win_ci_lo=6.0, win_ci_hi=10.0)
    assert verdict(pd.Series(base)) == "beats control"
    assert verdict(pd.Series(base | dict(rmst_diff=10.0))) == "inconclusive"
    assert verdict(pd.Series(base | dict(win_ci_lo=-6.0, win_ci_hi=4.0, win_diff=-1.0))) == "fails"
    assert verdict(pd.Series(base | dict(welch_p_holm=np.nan))) == "not computable"
    print("self-check passed")


def main():
    """Find the cells, build the four tables and the summary, print the preliminary status."""
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results")
    ap.add_argument("--control", default="control")
    ap.add_argument("--arms", default="k_strong,k_mild")
    ap.add_argument("--legacy-control", default="batch64")
    ap.add_argument("--out", required=True)
    ap.add_argument("--self-check", action="store_true", help="run the asserts on the statistics helpers first")
    a = ap.parse_args()
    if a.self_check:
        self_check()
    arms = a.arms.split(",")
    os.makedirs(a.out, exist_ok=True)

    ctrl, legacy = control_cells(a)
    table, lessons = [], []
    for arm, found in [("control", ctrl)] + [(x, cells(a.results, x)) for x in arms]:
        for seed, d in sorted(found.items()):
            s, r, ledger = cell_summary(d, arm, seed, arm == "control" and seed in legacy)
            table.append(s)
            lessons.append(lesson_table(r, ledger, arm, seed))
    t = pd.DataFrame(table)
    lessons = pd.concat(lessons, ignore_index=True)
    t.to_csv(os.path.join(a.out, "cells.csv"), index=False)
    lessons.to_csv(os.path.join(a.out, "by_lesson.csv"), index=False)

    c = t[t["arm"] == "control"]
    k = pd.DataFrame([contrast(arm, t[t["arm"] == arm], c) for arm in arms if (t["arm"] == arm).any()])
    if len(k):
        for col in ("welch_p", "enter23_welch_p"):  # review rows 1 and 8; the paired display is not a test (row 3)
            if col in k:
                k[col + "_holm"] = holm(k[col])  # Holm over the arms of the stage, per test family
        k["verdict"] = k.apply(verdict, axis=1)
        k.to_csv(os.path.join(a.out, "contrasts.csv"), index=False)
    plot_wins(t, os.path.join(a.out, "wins_by_seed.png"))

    # Stage cells the campaign runs itself: every arm at every seed plus the control seeds not covered by legacy cells.
    expected = len(SEEDS) * len(arms) + len(SEEDS) - len(legacy)
    have = len(t) - len(legacy)
    status = f"preliminary: {have} of {expected} cells" if have < expected else f"complete: {have} of {expected} cells"
    ctrl_sd = c["wins75"].std(ddof=1) if len(c) > 1 else np.nan
    resid = np.sqrt(
        sum(((g["wins75"] - g["wins75"].mean()) ** 2).sum() for _, g in t.groupby("arm"))
        / max(1, len(t) - t["arm"].nunique())
    )  # pooled within-arm residual sd (review row 6)
    md = [
        "# Experiment 6A stage analysis",
        "",
        f"Status: **{status}**. Grade: screening (6A); nothing here is confirmed.",
        "Control arm: four archived 0.11.1 `batch64` cells plus one 0.12.1 `control_s22` (EXP6_CONTROL_REUSE.md); the",
        "control's outcomes were known when the arms were frozen. The KL diagnostics are treatment-only by construction.",
        "Wall clock is compared against the non-legacy control seeds only. Both arms share the one control (STATS_REVIEW 2.2).",
        "The control arm of 6A, 6B and 6C is one set of five runs. The stages' primary contrasts are correlated 0.5",
        "through it, so a low or high control draw moves all six treatment contrasts together, and the three stages are",
        "not independent replications; a lever's screening result is confirmed only by 6D's fresh control on seeds 23",
        "to 30 (STATS_REVIEW 2.1 item 2, row 15).",
        "",
        "## Cells",
        "",
        md_table(
            t,
            [
                "arm",
                "seed",
                "legacy",
                "iterations",
                "hours",
                "criterion_met",
                "it_to_criterion",
                "censored",
                "forced_lessons",
                "final_lesson",
                "enter_beat23",
                "merit_exits",
                "wins75",
                "pop_rate",
                "kl_median",
                "kl_p90",
                "early_stop_share",
                "epochs_mean",
            ],
        ),
        "",
        f"Control solo-win sd over {len(c)} runs: {ctrl_sd:.2f}; pooled within-arm residual sd over {len(t)} runs: {resid:.2f}",
        "(rule 4 of the design: escalate 6D's seed count if either exceeds 4.0).",
        "",
    ]
    if len(k):
        md += [
            "## Contrasts against the control",
            "",
            "Primary, solo wins (Welch's t is pre-registered and decides; the paired t and the exact sign-flip are the",
            "paired display; with five pairs the sign-flip p cannot go below 2/32 = 0.0625):",
            "",
            md_table(
                k,
                [
                    "arm",
                    "control_wins",
                    "arm_wins",
                    "win_diff",
                    "win_ci_lo",
                    "win_ci_hi",
                    "hedges_g",
                    "welch_p",
                    "welch_p_holm",
                    "mannwhitney_p",
                    "paired_diffs",
                    "paired_t",
                    "paired_t_p",
                    "signflip_p",
                    "paired_boot_lo",
                    "paired_boot_hi",
                ],
            ),
            "",
            "Pooled 75-game panel (descriptive):",
            "",
            md_table(
                k,
                [
                    "arm",
                    "pooled_rate_arm",
                    "pooled_rate_control",
                    "pooled_wilson_lo",
                    "pooled_wilson_hi",
                    "pooled_fisher_p",
                ],
            ),
            "",
            "Efficiency: restricted mean iterations to the criterion at 3,150 (descriptive, power 0.13 at HR 2) and the",
            "ladder climb (iterations to enter beat 23, Welch's t, Holm over the arms; merit exits by Mann-Whitney):",
            "",
            md_table(
                k,
                [
                    "arm",
                    "met_arm",
                    "met_control",
                    "rmst_arm",
                    "rmst_control",
                    "rmst_diff",
                    "rmst_boot_lo",
                    "rmst_boot_hi",
                    "logrank_p",
                    "fisher_met_p_greater",
                    "enter23_diff",
                    "enter23_welch_p",
                    "enter23_welch_p_holm",
                    "merit_exits_diff",
                    "merit_exits_mw_p",
                ],
            ),
            "",
            "Secondary, population rate; wall clock against the non-legacy control seeds only (labelled):",
            "",
            md_table(
                k,
                [
                    "arm",
                    "pop_rate_diff",
                    "pop_rate_mw_p",
                    "hours_control_seeds",
                    "hours_diff_vs_new_control",
                    "hours_to_criterion_arm",
                    "hours_to_criterion_control",
                ],
            ),
            "",
            "## Verdict (EXP6_DESIGN.md 1.7)",
            "",
            "beats control = Holm-adjusted Welch p < 0.05 and win difference >= 5 and restricted mean criterion time not",
            "worse (rmst_diff <= 0); fails = the 95 percent Welch interval lies below +5; otherwise inconclusive.",
            "",
            md_table(k, ["arm", "win_diff", "welch_p_holm", "rmst_diff", "verdict"]),
            "",
        ]
    md += [
        "## By lesson",
        "",
        "Window-to-batch gap: judged (window) minus the confirmation batch's share, median over batch rows;",
        "the batch share is `wins` as is on survive and survive the rules and `wins / games` elsewhere (STATS_REVIEW row 12).",
        "",
        md_table(
            lessons.round(4),
            [
                "arm",
                "seed",
                "lesson",
                "entered",
                "iterations",
                "exit",
                "seconds_per_iter",
                "kl_median",
                "kl_first10",
                "kl_later",
                "early_stop_share",
                "epochs_mean",
                "n_batches",
                "window_judged_median",
                "batch_share_median",
                "gap_median",
            ],
        ),
        "",
        "![wins by seed](wins_by_seed.png)",
        "",
    ]
    open(os.path.join(a.out, "summary.md"), "w").write("\n".join(md))
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    print(
        md_table(
            t,
            [
                "arm",
                "seed",
                "iterations",
                "criterion_met",
                "it_to_criterion",
                "forced_lessons",
                "wins75",
                "pop_rate",
                "early_stop_share",
                "epochs_mean",
            ],
        )
    )
    if len(k):
        print(
            md_table(
                k,
                [
                    "arm",
                    "win_diff",
                    "welch_p",
                    "welch_p_holm",
                    "paired_t",
                    "signflip_p",
                    "rmst_diff",
                    "logrank_p",
                    "pop_rate_diff",
                    "hours_diff_vs_new_control",
                    "verdict",
                ],
            )
        )
    print(status)


if __name__ == "__main__":
    main()
