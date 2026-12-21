"""Stage analysis for experiment 6E: 128 against 64 games per update on the lesson-schedule configuration.

Written 2026-12-21 before any 6E cell ran, from designs/EXP6E_AMENDMENT.md section 2 only. The 64-game arm is 6D's
d_sched (eight cells, reused); the 128-game arm is e_b128 (eight new cells). Every comparison is paired by seed,
b128 against b64, on four registered outcomes, Holm over the four:
  O1 final competence: solo wins of 75 (difference; margin 5 wins; positive favours b128);
  O2 iterations to the criterion (difference b64 - b128; margin 250 iterations);
  O3 training interactions to the criterion: sum over iterations 1..T of games per update x mean_length (log ratio,
     reported as log(b64 / b128) so positive favours b128; margin log 1.25);
  O4 machine-hours to the criterion: seconds_to_criterion / 3600 (log ratio as O3; margin log 1.25).
Censoring (amendment 2.3): with no censored run the paired test is as written; with any censored run, O2 to O4 use
each run's value capped at tau, the smallest at-cap value among censored runs, and Kaplan-Meier curves and the
log-rank are printed beside it. Robustness: Wilcoxon signed-rank and the exact sign-flip test (256 relabellings).
Descriptive secondaries: games to the criterion, evaluation games, seconds per training game, population rate.

Usage:
  python3 analysis.py --results results --out OUT
Outputs under --out: runs.csv, pairs.csv, contrasts.csv, summary.md.
"""

import argparse
import glob
import itertools
import json
import os
import re

import numpy as np
import pandas as pd
from scipy import stats

ARMS = {"d_sched": 64, "e_b128": 128}  # arm name -> training games per update
SEEDS = tuple(range(23, 31))  # S2, the seeds 6D used
CAP = 3150  # the iteration cap
GAMES = 75  # solo tournament games a run
VALIDATION_GAMES = 6  # greedy validation games per iteration (the run's config)
CONFIRMATION_GAMES = 60  # games in one confirmation batch (the run's config)
CHANCE_POP = 0.25  # six copies in a 24-tribute field
LOG_MARGIN = float(np.log(1.25))  # the ratio margin for O3 and O4, 0.80 to 1.25
OUTCOMES = (  # (key, label, margin, scale)
    ("O1", "final competence: solo wins of 75", 5.0, "difference"),
    ("O2", "iterations to the criterion (fewer positive)", 250.0, "difference"),
    ("O3", "training interactions to the criterion, log ratio (fewer positive)", LOG_MARGIN, "log ratio"),
    ("O4", "machine-hours to the criterion, log ratio (fewer positive)", LOG_MARGIN, "log ratio"),
)


# ---------------------------------------------------------------- reading the sixteen runs
def find_runs(results):
    """Map (arm, seed) -> the latest stamped folder with a results.csv; refuse to go on if any of the 16 is missing."""
    out = {}
    for arm in ARMS:
        for d in sorted(glob.glob(os.path.join(results, arm + "_s*_2*"))):  # sorted by stamp: latest wins
            m = re.match(re.escape(arm) + r"_s(\d+)_", os.path.basename(d))
            if m and int(m.group(1)) in SEEDS and os.path.exists(os.path.join(d, "results.csv")):
                out[(arm, int(m.group(1)))] = d
    missing = [(a, s) for a in ARMS for s in SEEDS if (a, s) not in out]
    if missing:  # the registered analysis is the complete 2 x 8 table
        raise SystemExit(f"missing cells: {missing}")
    return out


def read_run(arm, seed, d):
    """One run's outcomes: the four registered ones, censoring flags and the descriptive secondaries."""
    r = pd.read_csv(os.path.join(d, "results.csv")).iloc[0]  # one variant a run
    rows = json.load(open(sorted(glob.glob(os.path.join(d, "runs", "ppo*", "learning.json")))[-1]))
    g = ARMS[arm]
    reached = bool(r["reached_criterion"])
    t = int(r["iterations_to_criterion"]) if reached else len(rows)  # censored at its last iteration
    lengths = [row["mean_length"] for row in rows[:t]]  # learner survival ticks per training game, per iteration
    promo = pd.read_csv(os.path.join(d, "promotions", "promotions.csv"))
    attempts = int(promo["attempts"].fillna(0).sum())  # lesson confirmation batches only (not the win-criterion ones)
    hours = float(r["seconds_to_criterion"]) / 3600 if reached else float(r["train_seconds"]) / 3600
    return {
        "arm": arm,
        "seed": seed,
        "folder": os.path.basename(d),
        "games_per_update": g,
        "reached": reached,
        "O1": int(round(float(r["tournament_win_rate"]) * GAMES)),
        "O2": float(t),
        "O3": float(g * np.sum(lengths)),  # training interactions (learner decisions) to the criterion
        "O4": hours,
        "games_to_criterion": g * t,
        "validation_games": VALIDATION_GAMES * t,
        "confirmation_games": CONFIRMATION_GAMES * attempts,
        "seconds_per_training_game": float(r["train_seconds"]) / (g * len(rows)),
        "population": float(r["population_win_rate"]),
    }


# ---------------------------------------------------------------- the paired tests
def category(e, lo, hi, p_h, m):
    """The decision category of EXP6D_STATS_REVIEW.md section 7, unchanged, for one outcome."""
    if p_h < 0.05 and lo > 0:
        if e >= m:
            return "1 practically meaningful improvement" + (" (meaningful at the lower bound)" if lo >= m else "")
        if hi < m:
            return "2 improvement smaller than the threshold, and equivalent to within the margin"
        return "4b inconclusive on size"
    if p_h < 0.05 and hi < 0:
        if hi <= -m:
            return "3 harm (harm of at least the threshold)"
        return "3 harm" + (" (and equivalent to within the margin)" if -m < lo else "")
    if lo <= 0 <= hi:
        if hi >= m:
            return "4a inconclusive"
        if lo <= -m:
            return "4c no meaningful improvement; harm not excluded"
        return "5 equivalence (negligible effect)"
    return "4a inconclusive" + (" (within the margin)" if -m < lo and hi < m else "")


def holm(ps):
    """Holm step-down adjusted p values, in the input order."""
    ps = np.asarray(ps, dtype=float)
    adj, running = np.empty_like(ps), 0.0
    for rank, i in enumerate(np.argsort(ps)):
        running = max(running, min(1.0, ps[i] * (len(ps) - rank)))  # multiply by the number still in play
        adj[i] = running
    return adj


def sign_flip_p(d):
    """Exact two-sided sign-flip p over all 2^n relabellings of the paired differences."""
    obs = abs(d.mean())
    flips = [abs((d * np.array(s)).mean()) for s in itertools.product((1, -1), repeat=len(d))]
    return float(np.mean(np.array(flips) >= obs - 1e-12))


def paired(d):
    """One-sample t on the eight paired values: estimate, 95 percent interval, p."""
    se = d.std(ddof=1) / np.sqrt(len(d))
    tc = stats.t.ppf(0.975, len(d) - 1)
    p = float(stats.ttest_1samp(d, 0.0).pvalue) if se > 0 else (0.0 if d.mean() != 0 else 1.0)
    return d.mean(), d.mean() - tc * se, d.mean() + tc * se, p


def logrank(t, ev, g):
    """Unstratified two-group log-rank chi-square and p (a check beside the censored rule)."""
    o_e = var = 0.0
    for u in np.unique(t[ev]):
        risk = t >= u
        n, n1 = risk.sum(), (risk & (g == 1)).sum()
        dd, d1 = ((t == u) & ev).sum(), ((t == u) & ev & (g == 1)).sum()
        o_e += d1 - dd * n1 / n
        if n > 1:
            var += dd * (n1 / n) * (1 - n1 / n) * (n - dd) / (n - 1)
    return (o_e**2 / var, float(stats.chi2.sf(o_e**2 / var, 1))) if var > 0 else (np.nan, np.nan)


def fmt_p(p):
    """A p value to three decimals, or the bound below 0.001."""
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def main():
    """Read the sixteen runs, run the registered paired tests and the checks, write the tables and the summary."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", default="results")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    runs = pd.DataFrame([read_run(arm, seed, d) for (arm, seed), d in sorted(find_runs(a.results).items())])
    runs.to_csv(os.path.join(a.out, "runs.csv"), index=False)
    b64 = runs[runs.arm == "d_sched"].set_index("seed").loc[list(SEEDS)]
    b128 = runs[runs.arm == "e_b128"].set_index("seed").loc[list(SEEDS)]
    censored = bool((~runs.reached).any())
    tau = {}
    if censored:  # amendment 2.3: cap every run at the smallest at-cap value among the censored runs
        for k in ("O2", "O3", "O4"):
            tau[k] = float(runs.loc[~runs.reached, k].min())

    def value(df, k):
        """The per-run value entering the test: raw, or capped at tau under the censored rule."""
        v = df[k].astype(float).to_numpy()
        return np.minimum(v, tau[k]) if k in tau else v

    lines = ["# Experiment 6E: stage analysis (generated by analysis.py)", ""]
    lines.append(
        "Censored runs: "
        + (", ".join(runs.loc[~runs.reached, "folder"]) if censored else "none")
        + (f"; tau {tau}" if censored else "; the paired test applies as written.")
    )
    lines.append("")
    pair_rows, res = {"seed": list(SEEDS)}, []
    for key, label, m, scale in OUTCOMES:
        x64, x128 = value(b64, key), value(b128, key)
        if key == "O1":
            d = x128 - x64  # more wins favour b128
        elif scale == "difference":
            d = x64 - x128  # fewer iterations favour b128
        else:
            d = np.log(x64) - np.log(x128)  # log(b64 / b128): a smaller b128 value favours b128
        pair_rows[key] = d
        e, lo, hi, p = paired(d)
        res.append(
            {
                "outcome": key,
                "label": label,
                "margin": m,
                "estimate": e,
                "L": lo,
                "U": hi,
                "p": p,
                "p_wilcoxon": float(stats.wilcoxon(d).pvalue) if np.any(d != 0) else 1.0,
                "p_signflip": sign_flip_p(d),
                "mean_b64": float(np.mean(x64)),
                "mean_b128": float(np.mean(x128)),
            }
        )
    res = pd.DataFrame(res)
    res["p_holm"] = holm(res["p"])
    res["category"] = [category(r.estimate, r.L, r.U, r.p_holm, r.margin) for r in res.itertuples()]
    res.to_csv(os.path.join(a.out, "contrasts.csv"), index=False)
    pd.DataFrame(pair_rows).to_csv(os.path.join(a.out, "pairs.csv"), index=False)
    lines += [
        "## Registered outcomes (paired by seed, 7 df, Holm over four)",
        "",
        "| Outcome | b64 mean | b128 mean | Estimate | 95% interval | p | Holm p | Category | Wilcoxon p | Sign-flip p |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in res.itertuples():
        extra = f" (ratio b128/b64 {np.exp(-r.estimate):.3f})" if "log" in r.label else ""
        lines.append(
            f"| {r.outcome} {r.label} | {r.mean_b64:,.3f} | {r.mean_b128:,.3f} | {r.estimate:+.3f}{extra} |"
            f" {r.L:+.3f} to {r.U:+.3f} | {fmt_p(r.p)} | {fmt_p(r.p_holm)} | {r.category} |"
            f" {fmt_p(r.p_wilcoxon)} | {fmt_p(r.p_signflip)} |"
        )
    lines.append("")
    if censored:  # the checks beside the censored rule
        lines += ["## Censored checks: log-rank b128 against b64", ""]
        g = (runs.arm == "e_b128").to_numpy().astype(int)
        for k in ("O2", "O3", "O4"):
            chi2, p = logrank(runs[k].to_numpy(float), runs.reached.to_numpy(bool), g)
            lines.append(f"- {k}: chi-square {chi2:.2f}, p {fmt_p(p)}")
        lines.append("")
    lines += [
        "## Descriptive (no verdicts)",
        "",
        "| Arm | Criterion met | Games to criterion | Validation games | Confirmation games | Seconds per training game | Population mean, p vs 0.25 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for arm, df in (("d_sched (b64)", b64), ("e_b128 (b128)", b128)):
        pop_p = stats.ttest_1samp(df.population, CHANCE_POP).pvalue
        lines.append(
            f"| {arm} | {int(df.reached.sum())} of 8 | {df.games_to_criterion.mean():,.0f} |"
            f" {df.validation_games.mean():,.0f} | {df.confirmation_games.mean():,.0f} |"
            f" {df.seconds_per_training_game.mean():.4f} | {df.population.mean():.3f}, {fmt_p(pop_p)} |"
        )
    open(os.path.join(a.out, "summary.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
