"""Stage analysis for experiment 6D: the 2x2 of target-KL and the lesson learning-rate schedule, at seeds 23 to 30.

Written 2026-12-14 while the 32nd cell (d_both_s30) was still running, from the registered plan only:
EXP6D_STATS_REVIEW.md sections 1 (layout, contrasts, seed block, checks), 6 (outcomes), 7 (decision categories) and
10 (what the decision entry fixed before launch), and EXP6_DESIGN.md 2.4. Nothing here was tuned on the outcomes.

The registered tests (EXP6D_STATS_REVIEW.md 10, items 1 to 5):
  * competence: two-way ANOVA on per-run solo wins of 75, seed as a block (21 residual df), three orthogonal
    contrasts (target-KL main effect, schedule main effect, interaction as the difference of differences), Holm over
    the three; the interaction is exploratory;
  * efficiency: the same blocked ANOVA on the restricted mean criterion time, min(iterations to criterion, 3150), a
    run at the cap entered at 3150 and flagged as censored; non-inferiority margin 250 iterations.
Robustness checks reported beside them, never replacing the verdict: per-seed paired contrasts (7 df), Welch-type
main effects, a within-seed permutation test, the unblocked ANOVA (28 df), the seed variance component, Kaplan-Meier
curves, the main-effect log-rank stratified by the other factor, and the restricted mean difference with a bootstrap
interval over runs. Secondary and descriptive: the population rate against the 0.25 line, the ladder climb (first
iteration on beat 23, censored at 3150), wall clock, and the pooled 600-game counts with Wilson intervals.
Not computed here: the H-083 window-to-batch gap (section 6.4), left for a follow-up pass and said so on the page.

Usage:
  python3 analysis.py --results results --out OUT
Outputs under --out: runs.csv, contrasts.csv, cells.csv, summary.md, km_criterion.png, wins_by_seed.png.
"""

import argparse
import glob
import json
import os
import re

import matplotlib

matplotlib.use("Agg")  # no display on the training machine
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ARMS = ("d_control", "d_kl", "d_sched", "d_both")  # C, K, S, B in the review's notation (section 1.2)
KL = {"d_control": 0, "d_kl": 1, "d_sched": 0, "d_both": 1}  # 1 where target-KL is on
SCHED = {"d_control": 0, "d_kl": 0, "d_sched": 1, "d_both": 1}  # 1 where the lesson schedule is on
SEEDS = tuple(range(23, 31))  # the S2 seed set, 23 to 30 (EXP6_DESIGN.md 1.2)
CAP = 3150  # the iteration cap: the right-censoring point of every time outcome
GAMES = 75  # solo tournament games a run
M_WINS = 5.0  # the practical margin for wins (EXP6_DESIGN.md 1.7; review section 7)
M_ITERS = 250.0  # the non-inferiority margin for the criterion time, fixed before launch (review section 10 item 5)
CHANCE_POP = 0.25  # six copies in a 24-tribute field (ERRATUM_POPULATION_CHANCE.md)
PERMS = 10_000  # within-seed permutations (review section 1.5)
BOOT = 10_000  # bootstrap resamples over runs
RNG = np.random.default_rng(6)  # one fixed seed so the page reproduces exactly

# Contrast coefficients over the cell means (C, K, S, B), review section 1.2. Positive favours the lever.
CONTRASTS = {
    "target-KL main effect": np.array([-0.5, 0.5, -0.5, 0.5]),
    "schedule main effect": np.array([-0.5, -0.5, 0.5, 0.5]),
    "interaction (difference of differences)": np.array([1.0, -1.0, -1.0, 1.0]),
}


# ---------------------------------------------------------------- reading the 32 runs
def find_runs(results):
    """Map (arm, seed) -> the latest stamped folder with a results.csv; refuse to go on if any of the 32 is missing."""
    out = {}
    for arm in ARMS:
        for d in sorted(glob.glob(os.path.join(results, arm + "_s*_2*"))):  # sorted by stamp: latest wins
            m = re.match(re.escape(arm) + r"_s(\d+)_", os.path.basename(d))
            if m and int(m.group(1)) in SEEDS and os.path.exists(os.path.join(d, "results.csv")):
                out[(arm, int(m.group(1)))] = d
    missing = [(a, s) for a in ARMS for s in SEEDS if (a, s) not in out]
    if missing:  # the plan is the balanced 4 x 8 layout; a partial table is not the registered analysis
        raise SystemExit(f"missing cells: {missing}")
    return out


def ladder_climb(d):
    """First iteration (1-based) on which the run's lesson is beat 23, or None if it never got there (censored)."""
    f = sorted(glob.glob(os.path.join(d, "runs", "ppo*", "learning.json")))[-1]  # the last training stint's table
    lessons = [row["lesson"] for row in json.load(open(f))]  # one row an iteration, in order
    for i, lesson in enumerate(lessons):
        if lesson in (
            "beat 23",
            "generalise",
        ):  # generalise comes after beat 23, so reaching it means beat 23 was entered
            return i + 1
    return None


def read_runs(results):
    """One row a run: arm, seed, the factor codes and every outcome the plan names."""
    rows = []
    for (arm, seed), d in sorted(find_runs(results).items()):
        r = pd.read_csv(os.path.join(d, "results.csv")).iloc[0]  # one variant a run, so one row
        reached = bool(r["reached_criterion"])  # did the run meet the win criterion before the cap?
        climb = ladder_climb(d)
        rows.append(
            {
                "arm": arm,
                "seed": seed,
                "kl": KL[arm],
                "sched": SCHED[arm],
                "folder": os.path.basename(d),
                "wins": int(round(r["tournament_win_rate"] * GAMES)),  # solo wins of 75, the competence primary
                "population": float(r["population_win_rate"]),  # six-copy team share of 75 games
                "reached": reached,
                "criterion_time": float(r["iterations_to_criterion"]) if reached else float(CAP),  # censored at cap
                "climb_reached": climb is not None,
                "climb_time": float(climb) if climb is not None else float(CAP),  # censored at cap
                "iterations": int(r["iterations"]),
                "hours": float(r["train_seconds"]) / 3600.0,
            }
        )
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- the blocked two-way ANOVA and its contrasts
def table(df, col):
    """An 8 x 4 matrix of one outcome: rows are seeds 23..30, columns the arms in the order C, K, S, B."""
    return df.pivot(index="seed", columns="arm", values=col).loc[list(SEEDS), list(ARMS)].to_numpy(dtype=float)


def blocked_anova(y):
    """Residual mean square and df of y ~ arm + seed (randomised complete block), and of the unblocked y ~ arm."""
    n_s, n_a = y.shape  # 8 seeds, 4 arms
    grand = y.mean()
    ss_total = ((y - grand) ** 2).sum()
    ss_arm = n_s * ((y.mean(axis=0) - grand) ** 2).sum()  # between-arm sum of squares
    ss_seed = n_a * ((y.mean(axis=1) - grand) ** 2).sum()  # between-seed sum of squares
    df_res = (n_s - 1) * (n_a - 1)  # 21
    ms_res = (ss_total - ss_arm - ss_seed) / df_res
    df_unb = n_s * n_a - n_a  # 28: the seed sum of squares goes back into the residual
    ms_unb = (ss_total - ss_arm) / df_unb
    ms_seed = ss_seed / (n_s - 1)
    var_seed = max(0.0, (ms_seed - ms_res) / n_a)  # method-of-moments seed variance component, floored at zero
    f_seed = ms_seed / ms_res
    p_seed = stats.f.sf(f_seed, n_s - 1, df_res)
    return {
        "ms": ms_res,
        "df": df_res,
        "ms_unb": ms_unb,
        "df_unb": df_unb,
        "var_seed": var_seed,
        "f_seed": f_seed,
        "p_seed": p_seed,
    }


def holm(ps):
    """Holm step-down adjusted p-values, in the input order."""
    ps = np.asarray(ps, dtype=float)
    order = np.argsort(ps)
    adj = np.empty_like(ps)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, ps[i] * (len(ps) - rank)))  # multiply by the number still in play
        adj[i] = running
    return adj


def contrasts(y, sign=1.0):
    """Every contrast on an 8 x 4 outcome: estimate, blocked-ANOVA interval and p, Holm, and the robustness checks.

    sign = -1 flips the estimate so that positive always favours the lever (sooner is better for time outcomes).
    """
    a = blocked_anova(y)
    means = y.mean(axis=0)  # the four cell means
    out = []
    for name, c in CONTRASTS.items():
        e = sign * float(c @ means)  # the point estimate
        se = np.sqrt(a["ms"] * (c**2).sum() / y.shape[0])  # registered: pooled residual, 21 df
        t = e / se
        tcrit = stats.t.ppf(0.975, a["df"])
        se_u = np.sqrt(a["ms_unb"] * (c**2).sum() / y.shape[0])  # unblocked sensitivity, 28 df
        per_seed = sign * (y @ c)  # the contrast inside each seed: eight values
        t_pair = stats.ttest_1samp(per_seed, 0.0)  # paired form, 7 df, its own spread
        row = {
            "contrast": name,
            "estimate": e,
            "se": se,
            "L": e - tcrit * se,
            "U": e + tcrit * se,
            "p": 2 * stats.t.sf(abs(t), a["df"]),
            "p_unblocked": 2 * stats.t.sf(abs(e / se_u), a["df_unb"]),
            "p_paired": float(t_pair.pvalue),
            "paired_L": float(per_seed.mean() - stats.t.ppf(0.975, 7) * per_seed.std(ddof=1) / np.sqrt(8)),
            "paired_U": float(per_seed.mean() + stats.t.ppf(0.975, 7) * per_seed.std(ddof=1) / np.sqrt(8)),
        }
        if "main" in name:  # Welch-type 16 against 16 (review 1.5 item ii)
            on = y[:, c > 0].ravel()
            off = y[:, c < 0].ravel()
            row["p_welch"] = float(stats.ttest_ind(on, off, equal_var=False).pvalue)
        else:
            row["p_welch"] = np.nan
        out.append(row)
    res = pd.DataFrame(out)
    res["p_holm"] = holm(res["p"])
    res["p_perm"] = permutation(y, sign)
    return res, a


def permutation(y, sign):
    """Within-seed permutation p-values for the three contrasts (review 1.5 item iii), 10,000 relabellings."""
    cs = np.stack(list(CONTRASTS.values()))  # 3 x 4
    obs = np.abs(sign * (cs @ y.mean(axis=0)))
    hits = np.zeros(len(cs))
    for _ in range(PERMS):
        shuffled = np.stack([row[RNG.permutation(4)] for row in y])  # reassign the four labels inside each seed
        hits += np.abs(cs @ shuffled.mean(axis=0)) >= obs - 1e-12
    return (hits + 1) / (PERMS + 1)


def category(e, lo, hi, p_h, m):
    """The decision category of review section 7 for one contrast, given E, (L, U), the Holm p and the margin."""
    if p_h < 0.05 and lo > 0:
        if e >= m:
            return "1 practically meaningful improvement" + (" (meaningful at the lower bound)" if lo >= m else "")
        if hi < m:
            return "2 improvement smaller than the threshold, and equivalent to within the margin"
        return "4b inconclusive on size"
    if p_h < 0.05 and hi < 0:
        sub = (
            " (harm of at least the threshold)"
            if hi <= -m
            else (" (and equivalent to within the margin)" if -m < lo else "")
        )
        return "3 harm" + sub
    if lo <= 0 <= hi:
        if hi >= m:
            return "4a inconclusive"
        if lo <= -m:
            return "4c no meaningful improvement; harm not excluded"
        return "5 equivalence (negligible effect)"
    # the unadjusted interval excludes zero but Holm does not reach 0.05
    return "4a inconclusive" + (" (within the margin)" if -m < lo and hi < m else "")


# ---------------------------------------------------------------- censored outcomes
def logrank(times, events, groups, strata):
    """Two-group log-rank, stratified: sums observed-minus-expected and variance over strata. Returns (chi2, p)."""
    o_e, var = 0.0, 0.0
    for s in np.unique(strata):
        t, ev, g = times[strata == s], events[strata == s], groups[strata == s]
        for u in np.unique(t[ev]):  # each distinct event time
            at_risk = t >= u
            n, n1 = at_risk.sum(), (at_risk & (g == 1)).sum()
            d = ((t == u) & ev).sum()
            d1 = ((t == u) & ev & (g == 1)).sum()
            o_e += d1 - d * n1 / n
            if n > 1:
                var += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
    chi2 = o_e**2 / var if var > 0 else np.nan
    return chi2, (stats.chi2.sf(chi2, 1) if var > 0 else np.nan)


def km(times, events):
    """Kaplan-Meier step function: (time points, survival = share of runs not yet at the criterion)."""
    xs, ys, s = [0.0], [1.0], 1.0
    for u in np.unique(times[events]):
        n = (times >= u).sum()
        d = ((times == u) & events).sum()
        s *= 1 - d / n
        xs.append(u)
        ys.append(s)
    xs.append(CAP)
    ys.append(s)
    return xs, ys


def rmst_boot(df, col, factor):
    """Restricted mean difference (factor on minus off) with a 95 percent bootstrap interval over runs."""
    on = df.loc[df[factor] == 1, col].to_numpy()
    off = df.loc[df[factor] == 0, col].to_numpy()
    diffs = [RNG.choice(on, on.size).mean() - RNG.choice(off, off.size).mean() for _ in range(BOOT)]
    return on.mean() - off.mean(), np.percentile(diffs, 2.5), np.percentile(diffs, 97.5)


def wilson(k, n):
    """Wilson 95 percent interval for k successes of n."""
    z = 1.959964
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return centre - half, centre + half


# ---------------------------------------------------------------- the page
def fmt_p(p):
    """A p-value to three decimals, or the bound when it is below 0.001."""
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def main():
    """Read the 32 runs, run every registered test and check, write the tables, figures and summary."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    df = read_runs(a.results)
    df.to_csv(os.path.join(a.out, "runs.csv"), index=False)

    lines = ["# Experiment 6D: stage analysis (generated by analysis.py)", ""]

    # -- cells, descriptive
    cell = (
        df.groupby("arm")
        .agg(
            wins_mean=("wins", "mean"),
            wins_sd=("wins", lambda x: x.std(ddof=1)),
            wins_total=("wins", "sum"),
            reached=("reached", "sum"),
            crit_rmst=("criterion_time", "mean"),
            climb_reached=("climb_reached", "sum"),
            climb_rmst=("climb_time", "mean"),
            pop_mean=("population", "mean"),
            pop_sd=("population", lambda x: x.std(ddof=1)),
            hours=("hours", "sum"),
        )
        .loc[list(ARMS)]
    )
    ctrl_total = int(cell.loc["d_control", "wins_total"])
    for arm in ARMS:  # pooled 600-game counts with Wilson intervals and Fisher against the control: a description
        k = int(cell.loc[arm, "wins_total"])
        lo, hi = wilson(k, 8 * GAMES)
        cell.loc[arm, "pooled_L"], cell.loc[arm, "pooled_U"] = lo, hi
        cell.loc[arm, "fisher_vs_control"] = (
            stats.fisher_exact([[k, 8 * GAMES - k], [ctrl_total, 8 * GAMES - ctrl_total]])[1]
            if arm != "d_control"
            else np.nan
        )
        cell.loc[arm, "pop_t_p"] = stats.ttest_1samp(df.loc[df.arm == arm, "population"], CHANCE_POP).pvalue
    cell.to_csv(os.path.join(a.out, "cells.csv"))
    lines += [
        "## Cells",
        "",
        "| Arm | Mean wins (sd) | Pooled of 600 (Wilson 95%) | Fisher vs control | Criterion met |"
        " RMST criterion | Entered beat 23 | RMST ladder | Population mean (sd), p vs 0.25 | Hours |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for arm in ARMS:
        c = cell.loc[arm]
        fish = "" if arm == "d_control" else fmt_p(c.fisher_vs_control)
        lines.append(
            f"| {arm} | {c.wins_mean:.2f} ({c.wins_sd:.2f}) | {int(c.wins_total)} ({c.pooled_L:.3f} to {c.pooled_U:.3f}) |"
            f" {fish} | {int(c.reached)} of 8 | {c.crit_rmst:.0f} | {int(c.climb_reached)} of 8 | {c.climb_rmst:.0f} |"
            f" {c.pop_mean:.3f} ({c.pop_sd:.3f}), {fmt_p(c.pop_t_p)} | {c.hours:.2f} |"
        )
    lines.append("")

    # -- the registered tests and their checks
    all_rows = []
    for label, col, sign, m in (
        ("competence: solo wins of 75", "wins", 1.0, M_WINS),
        ("efficiency: restricted mean criterion time (iterations, sooner positive)", "criterion_time", -1.0, M_ITERS),
    ):
        res, an = contrasts(table(df, col), sign)
        res["category"] = [category(r.estimate, r.L, r.U, r.p_holm, m) for r in res.itertuples()]
        res.loc[res.contrast.str.startswith("interaction"), "category"] += " [exploratory]"
        res.insert(0, "outcome", label)
        all_rows.append(res)
        lines += [
            f"## {label}",
            "",
            f"Blocked ANOVA residual sd {np.sqrt(an['ms']):.3f} on {an['df']} df; unblocked {np.sqrt(an['ms_unb']):.3f}"
            f" on {an['df_unb']} df; seed F {an['f_seed']:.2f} (p {fmt_p(an['p_seed'])}), seed variance component"
            f" {an['var_seed']:.3f}. Margin {m:g}.",
            "",
            "| Contrast | Estimate | 95% interval (blocked) | p | Holm p | Category | Paired p (7 df) |"
            " Paired interval | Welch p | Permutation p | Unblocked p |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for r in res.itertuples():
            welch = "" if np.isnan(r.p_welch) else fmt_p(r.p_welch)
            lines.append(
                f"| {r.contrast} | {r.estimate:+.2f} | {r.L:+.2f} to {r.U:+.2f} | {fmt_p(r.p)} |"
                f" {fmt_p(r.p_holm)} | {r.category} | {fmt_p(r.p_paired)} | {r.paired_L:+.2f} to"
                f" {r.paired_U:+.2f} | {welch} | {fmt_p(r.p_perm)} | {fmt_p(r.p_unblocked)} |"
            )
        lines.append("")
    pd.concat(all_rows).to_csv(os.path.join(a.out, "contrasts.csv"), index=False)

    # -- censored-outcome robustness: stratified log-rank and bootstrap RMST differences
    lines += [
        "## Censored outcomes: robustness checks",
        "",
        "| Outcome | Factor | Log-rank chi2 (stratified by the other factor) | p | RMST difference on minus off"
        " | Bootstrap 95% |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for col, ev in (("criterion_time", "reached"), ("climb_time", "climb_reached")):
        for factor, other in (("kl", "sched"), ("sched", "kl")):
            chi2, p = logrank(df[col].to_numpy(), df[ev].to_numpy(bool), df[factor].to_numpy(), df[other].to_numpy())
            d, lo, hi = rmst_boot(df, col, factor)
            lines.append(f"| {col} | {factor} | {chi2:.2f} | {fmt_p(p)} | {d:+.0f} | {lo:+.0f} to {hi:+.0f} |")
    lines += ["", "Not computed: the H-083 window-to-batch gap (review 6.4); a follow-up pass.", ""]

    # -- figures
    fig, ax = plt.subplots(figsize=(6, 4))
    for arm in ARMS:
        sub = df[df.arm == arm]
        xs, ys = km(sub["criterion_time"].to_numpy(), sub["reached"].to_numpy(bool))
        ax.step(xs, ys, where="post", label=arm)
    ax.set_xlabel("iteration")
    ax.set_ylabel("share of runs not yet at the criterion")
    ax.set_xlim(0, CAP)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "km_criterion.png"), dpi=120)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 4))
    y = table(df, "wins")
    for j, arm in enumerate(ARMS):
        ax.plot(SEEDS, y[:, j], marker="o", label=arm)
    ax.set_xlabel("seed")
    ax.set_ylabel("solo wins of 75")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "wins_by_seed.png"), dpi=120)
    plt.close(fig)

    open(os.path.join(a.out, "summary.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
