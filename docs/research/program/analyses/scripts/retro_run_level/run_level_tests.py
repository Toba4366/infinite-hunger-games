"""Run-level reanalysis of the experiment-5 and 5b pooled tests (TD-036, RQ-054).

The published tests pool four 75-game tournaments into 300 games and treat the games as
independent. The unit is the training run (one champion plays all 75 games), so this
script redoes each comparison with the run as the unit and writes one row per test to
run_level_tests.csv. Exploratory. Read-only on docs/results.

Usage: python run_level_tests.py   (from anywhere; paths are relative to this file)
"""

from __future__ import annotations

import csv
import itertools
import math
from pathlib import Path

import numpy as np
from scipy import optimize, stats
from scipy.special import betaln, gammaln

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[4] / "results"  # docs/results
GAMES = 75
CHANCE = 1 / 24  # 3.125 of 75: one of 24 tributes wins by luck
POP_CHANCE_DOC = 6 / 29  # the documented line (0.207)
POP_CHANCE_CODE = 0.25  # the line the code plays (TD-071)
SEEDS = [16, 19, 20, 21]
# Settings that keep the default reward terms and change only a weight or the discount.
DEFAULT_LIKE = {
    "decay1_kill2",
    "decay2_kill2_g0.98",
    "decay2_kill2_g0.995",
    "decay2_kill2_g0.9975",
    "kill_k2",
    "kill_k3",
}

rows: list[dict] = []


def rec(block, comparison, test, stat, p, lo, hi, n, note=""):
    """Append one test row; intervals are 95 percent and may be blank."""
    rows.append(
        dict(
            block=block,
            comparison=comparison,
            test=test,
            statistic=round(stat, 4) if stat is not None else "",
            p=f"{p:.4g}" if p is not None else "",
            ci_low=round(lo, 3) if lo is not None else "",
            ci_high=round(hi, 3) if hi is not None else "",
            n=n,
            note=note,
        )
    )


# ---------- test helpers (all at the run level) ----------


def sign_flip(d):
    """Exact two-sided sign-flip permutation on paired differences; all 2^n flips."""
    d = np.asarray(d, float)
    obs = abs(d.mean())
    stats_ = [abs((d * s).mean()) for s in itertools.product([1, -1], repeat=len(d))]
    return d.mean(), sum(s >= obs - 1e-12 for s in stats_) / len(stats_)


def one_sample(block, name, x, mu, n_games=GAMES):
    """Mean of run counts against a fixed chance count: t, sign-flip, Wilcoxon, plus the pooled z with and without a dispersion correction."""
    x = np.asarray(x, float)
    k = len(x)
    t = stats.ttest_1samp(x, mu)
    se = x.std(ddof=1) / math.sqrt(k)
    lo, hi = stats.t.interval(0.95, k - 1, loc=x.mean(), scale=se)
    rec(
        block,
        name,
        "one-sample t (runs)",
        t.statistic,
        t.pvalue,
        lo,
        hi,
        k,
        f"mean {x.mean():.2f}, sd {x.std(ddof=1):.2f}",
    )
    m, p = sign_flip(x - mu)
    rec(block, name, "sign-flip permutation (exact)", m, p, None, None, k, f"floor {2 / 2**k:.4g} two-sided")
    w = stats.wilcoxon(x - mu, method="exact")
    rec(block, name, "Wilcoxon signed-rank (exact)", w.statistic, w.pvalue, None, None, k)
    # pooled binomial as published, then quasi-binomial: divide z by sqrt(phi)
    wins, n_total = x.sum(), k * n_games
    p0 = mu / n_games
    z = (wins / n_total - p0) / math.sqrt(p0 * (1 - p0) / n_total)
    p_pooled = stats.binom.sf(wins - 1, n_total, p0)  # one-sided tail, as the pages report
    rec(
        block,
        name,
        "pooled binomial (as published, games as units)",
        z,
        p_pooled,
        None,
        None,
        int(n_total),
        "one-sided upper tail",
    )
    phi = dispersion(x, n_games)
    if phi <= 1:
        rec(
            block,
            name,
            "quasi-binomial pooled (z / sqrt(phi))",
            z,
            p_pooled,
            None,
            None,
            int(n_total),
            f"phi {phi:.2f} at or under 1: no correction, the exact binomial p stands",
        )
    else:
        zq = z / math.sqrt(phi)
        rec(
            block,
            name,
            "quasi-binomial pooled (z / sqrt(phi))",
            zq,
            stats.norm.sf(zq),
            None,
            None,
            int(n_total),
            f"phi {phi:.2f}; uncorrected normal z {z:.2f} p {stats.norm.sf(z):.3g}",
        )
    for phi_ext in (1.74, 2.0):  # the five-control and frontier-residual variance ratios of EXP6_STATS_REVIEW.md 1.1
        zq = z / math.sqrt(phi_ext)
        rec(
            block,
            name,
            f"quasi-binomial at external phi {phi_ext}",
            zq,
            stats.norm.sf(zq),
            None,
            None,
            int(n_total),
            "sensitivity: phi fixed, not estimated from these runs",
        )
    # beta-binomial likelihood-ratio against the fixed chance rate
    lr, p_bb, rho = bb_one_sample(x, n_games, p0)
    rec(block, name, "beta-binomial LRT (rate free vs chance)", lr, p_bb, None, None, k, f"rho {rho:.3f}")


def dispersion(x, n_games):
    """Pearson dispersion phi = chi2/df of run counts around their own pooled rate; 1 is binomial."""
    x = np.asarray(x, float)
    p = x.sum() / (len(x) * n_games)
    if p in (0, 1) or len(x) < 2:
        return 1.0
    chi2 = ((x - n_games * p) ** 2 / (n_games * p * (1 - p))).sum()
    return chi2 / (len(x) - 1)


def overdispersion(block, name, x, n_games=GAMES):
    """Record whether the run counts vary more than a binomial with their pooled rate would."""
    x = np.asarray(x, float)
    k = len(x)
    p = x.sum() / (k * n_games)
    var_obs = x.var(ddof=1)
    var_bin = n_games * p * (1 - p)
    phi = dispersion(x, n_games)
    p_chi = stats.chi2.sf(phi * (k - 1), k - 1)
    rec(
        block,
        name,
        "overdispersion chi2 (var runs vs binomial)",
        phi,
        p_chi,
        None,
        None,
        k,
        f"var {var_obs:.2f} vs binomial {var_bin:.2f}; ratio {var_obs / var_bin:.2f}; df {k - 1}",
    )


def bb_loglik(x, n, p, rho):
    """Beta-binomial log-likelihood with mean p and intra-run correlation rho."""
    if rho <= 1e-9:
        return (gammaln(n + 1) - gammaln(x + 1) - gammaln(n - x + 1) + x * np.log(p) + (n - x) * np.log1p(-p)).sum()
    a, b = p * (1 - rho) / rho, (1 - p) * (1 - rho) / rho
    return (gammaln(n + 1) - gammaln(x + 1) - gammaln(n - x + 1) + betaln(x + a, n - x + b) - betaln(a, b)).sum()


def bb_fit(x, n, p_fixed=None):
    """Maximum-likelihood beta-binomial fit; returns (log-likelihood, p, rho), with p fixed when given."""
    x = np.asarray(x, float)
    n = np.full_like(x, n) if np.isscalar(n) else np.asarray(n, float)

    def nll(theta):
        p = p_fixed if p_fixed is not None else 1 / (1 + math.exp(-theta[0]))
        rho = 1 / (1 + math.exp(-theta[-1]))
        return -bb_loglik(x, n, p, rho)

    x0 = [0.0, -3.0] if p_fixed is None else [-3.0]
    r = optimize.minimize(nll, x0, method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000))
    rho = 1 / (1 + math.exp(-r.x[-1]))
    p = p_fixed if p_fixed is not None else 1 / (1 + math.exp(-r.x[0]))
    return -r.fun, p, rho


def bb_one_sample(x, n, p0):
    """Likelihood-ratio test of the fitted rate against the fixed chance rate p0, rho free in both."""
    ll1, _, rho = bb_fit(x, n)
    ll0, _, _ = bb_fit(x, n, p_fixed=p0)
    lr = 2 * (ll1 - ll0)
    return lr, stats.chi2.sf(lr, 1), rho


def bb_two_sample(x, y, n):
    """LRT for a rate difference with a shared rho; the beta-binomial version of the published Fisher test."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    both = np.concatenate([x, y])

    def nll(theta, same):
        rho = 1 / (1 + math.exp(-theta[-1]))
        if same:
            p = 1 / (1 + math.exp(-theta[0]))
            return -bb_loglik(both, n, p, rho)
        p1, p2 = 1 / (1 + math.exp(-theta[0])), 1 / (1 + math.exp(-theta[1]))
        return -bb_loglik(x, n, p1, rho) - bb_loglik(y, n, p2, rho)

    r1 = optimize.minimize(
        nll,
        [-2.0, -2.0, -3.0],
        args=(False,),
        method="Nelder-Mead",
        options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000),
    )
    r0 = optimize.minimize(
        nll, [-2.0, -3.0], args=(True,), method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000)
    )
    lr = 2 * (r0.fun - r1.fun)
    rho = 1 / (1 + math.exp(-r1.x[-1]))
    return lr, stats.chi2.sf(lr, 1), rho


def two_sample(block, name, x, y, paired, n_games=GAMES):
    """Test x against y at the run level. Paired tests when the seeds match, Welch and Mann-Whitney always, then the corrected pooled tests."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    if paired:
        d = x - y
        t = stats.ttest_rel(x, y)
        se = d.std(ddof=1) / math.sqrt(len(d))
        lo, hi = stats.t.interval(0.95, len(d) - 1, loc=d.mean(), scale=se)
        rec(block, name, "paired t", t.statistic, t.pvalue, lo, hi, len(d), f"diffs {d.astype(int).tolist()}")
        m, p = sign_flip(d)
        rec(
            block,
            name,
            "sign-flip permutation (exact)",
            m,
            p,
            None,
            None,
            len(d),
            f"floor {2 / 2 ** len(d):.4g} two-sided",
        )
        nz = d[d != 0]
        w = stats.wilcoxon(d, method="exact", zero_method="wilcox")
        rec(
            block,
            name,
            "Wilcoxon signed-rank (exact)",
            w.statistic,
            w.pvalue,
            None,
            None,
            len(nz),
            f"zeros dropped; floor {2 / 2 ** len(nz):.4g}",
        )
    t = stats.ttest_ind(x, y, equal_var=False)
    diff = x.mean() - y.mean()
    se = math.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
    rec(
        block,
        name,
        "Welch t",
        t.statistic,
        t.pvalue,
        diff - stats.t.ppf(0.975, t.df) * se,
        diff + stats.t.ppf(0.975, t.df) * se,
        f"{len(x)}+{len(y)}",
        f"diff {diff:.2f}, df {t.df:.1f}",
    )
    u = stats.mannwhitneyu(x, y, alternative="two-sided", method="exact" if len(x) + len(y) <= 20 else "asymptotic")
    rec(block, name, "Mann-Whitney U", u.statistic, u.pvalue, None, None, f"{len(x)}+{len(y)}")
    # published Fisher on the pooled 2x2, then the quasi-binomial and beta-binomial corrections
    a, b = x.sum(), len(x) * n_games - x.sum()
    c, d_ = y.sum(), len(y) * n_games - y.sum()
    f = stats.fisher_exact([[a, b], [c, d_]])
    rec(
        block,
        name,
        "Fisher exact pooled (as published)",
        f[0],
        f[1],
        None,
        None,
        f"{len(x) * n_games}+{len(y) * n_games}",
        f"{int(a)} vs {int(c)}",
    )
    p1, p2 = a / (a + b), c / (c + d_)
    pp = (a + c) / (a + b + c + d_)
    z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / (a + b) + 1 / (c + d_)))
    phi = ((len(x) - 1) * dispersion(x, n_games) + (len(y) - 1) * dispersion(y, n_games)) / (len(x) + len(y) - 2)
    if phi <= 1:
        rec(
            block,
            name,
            "quasi-binomial pooled (z / sqrt(phi))",
            z,
            f[1],
            None,
            None,
            f"{len(x)}+{len(y)}",
            f"pooled phi {phi:.2f} at or under 1: no correction, the Fisher p stands",
        )
    else:
        zq = z / math.sqrt(phi)
        rec(
            block,
            name,
            "quasi-binomial pooled (z / sqrt(phi))",
            zq,
            2 * stats.norm.sf(abs(zq)),
            None,
            None,
            f"{len(x)}+{len(y)}",
            f"pooled phi {phi:.2f}; uncorrected z {z:.2f}",
        )
    for phi_ext in (1.74, 2.0):
        zq = z / math.sqrt(phi_ext)
        rec(
            block,
            name,
            f"quasi-binomial at external phi {phi_ext}",
            zq,
            2 * stats.norm.sf(abs(zq)),
            None,
            None,
            f"{len(x)}+{len(y)}",
            "sensitivity: phi fixed, not estimated from these runs",
        )
    lr, pbb, rho = bb_two_sample(x, y, n_games)
    rec(
        block,
        name,
        "beta-binomial LRT (two rates, shared rho)",
        lr,
        pbb,
        None,
        None,
        f"{len(x)}+{len(y)}",
        f"rho {rho:.3f}",
    )


# ---------- data ----------


def read(name):
    """Read one docs/results CSV as a list of dicts."""
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


b64 = {int(r["seed"]): r for r in read("batch64/cells_batch64.csv")}
front = read("frontier/cells_frontier.csv")
legal = read("legal_mask/cells_legal_mask_seeds.csv")

wins64 = [int(b64[s]["wins"]) for s in SEEDS]
pop64 = [round(float(b64[s]["pop_win"]) * GAMES) for s in SEEDS]
imit = {int(r["seed"]): r for r in front if r["variant"] == "imitation"}  # same control at every setting
wins_imit = [int(imit[s]["wins"]) for s in SEEDS]
pop_imit = [round(float(imit[s]["pop_win"]) * GAMES) for s in SEEDS]
cold = [r for r in front if r["variant"] == "ppo_cold"]
wins_cold_all = [int(r["wins"]) for r in cold]
pop_cold_all = [round(float(r["pop_win"]) * GAMES) for r in cold]
wins_cold_def = [int(r["wins"]) for r in cold if r["setting"] in DEFAULT_LIKE]
pop_cold_def = [round(float(r["pop_win"]) * GAMES) for r in cold if r["setting"] in DEFAULT_LIKE]
g995 = {int(r["seed"]): r for r in cold if r["setting"] == "decay2_kill2_g0.995"}
wins_g995 = [int(g995[s]["wins"]) for s in SEEDS]
assert wins64 == [11, 9, 5, 12] and wins_imit == [4, 2, 3, 5] and len(cold) == 44 and len(wins_cold_def) == 24

# per-run table for the page
with open(HERE / "runs.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["group", "setting", "seed", "wins", "pop_wins"])
    for s in SEEDS:
        w.writerow(["batch64_cold", "default 64/update", s, b64[s]["wins"], round(float(b64[s]["pop_win"]) * GAMES)])
        w.writerow(["imitation_control", "-", s, imit[s]["wins"], round(float(imit[s]["pop_win"]) * GAMES)])
    for r in front:
        if r["variant"] != "imitation":
            w.writerow(
                [f"frontier_{r['variant']}", r["setting"], r["seed"], r["wins"], round(float(r["pop_win"]) * GAMES)]
            )
    for r in legal:
        w.writerow([f"legal_mask_{r['mask']}", "legal_mask", r["seed"], r["wins"], round(float(r["pop_win"]) * GAMES)])

# ---------- 1. batch64 solo wins ----------
B = "1 batch64 solo"
one_sample(B, "batch64 vs chance 3.125", wins64, CHANCE * GAMES)
one_sample(B, "batch64 vs the criterion null 0.072 (5.4 of 75)", wins64, 0.072 * GAMES)
overdispersion(B, "batch64 runs", wins64)
overdispersion(B, "imitation control runs", wins_imit)
overdispersion(B, "frontier cold runs (all 44, around the pooled rate)", wins_cold_all)
two_sample(B, "batch64 vs imitation control (same seeds)", wins64, wins_imit, paired=True)
two_sample(B, "batch64 vs frontier cold, all 44", wins64, wins_cold_all, paired=False)
two_sample(B, "batch64 vs frontier cold, default-like 24", wins64, wins_cold_def, paired=False)
two_sample(B, "batch64 vs frontier cold at discount 0.995 (same seeds)", wins64, wins_g995, paired=True)
two_sample(
    B,
    "batch64 vs frontier no_damage cold (same seeds, the frontier's best cold)",
    wins64,
    [int(r["wins"]) for r in sorted((r for r in cold if r["setting"] == "no_damage"), key=lambda r: int(r["seed"]))],
    paired=True,
)

# ---------- 2. population rates ----------
P = "2 batch64 population"
one_sample(P, "batch64 teams vs documented line 0.207", pop64, POP_CHANCE_DOC * GAMES)
one_sample(P, "batch64 teams vs the code's line 0.25", pop64, POP_CHANCE_CODE * GAMES)
overdispersion(P, "batch64 team runs", pop64)
two_sample(P, "batch64 teams vs imitation teams (same seeds)", pop64, pop_imit, paired=True)
two_sample(P, "batch64 teams vs frontier cold teams, all 44", pop64, pop_cold_all, paired=False)
two_sample(P, "batch64 teams vs frontier cold teams, default-like 24", pop64, pop_cold_def, paired=False)

# ---------- 3. the frontier's three Bonferroni survivors ----------
F = "3 frontier survivors"
for setting, variant in [("no_placement", "ppo_warm"), ("decay2_kill2_g0.995", "ppo_warm"), ("no_damage", "ppo_cold")]:
    cell = {int(r["seed"]): r for r in front if r["setting"] == setting and r["variant"] == variant}
    w_ = [int(cell[s]["wins"]) for s in SEEDS]
    label = f"{setting} {variant} {w_}"
    one_sample(F, f"{label} vs chance", w_, CHANCE * GAMES)
    overdispersion(F, label, w_)
    two_sample(F, f"{label} vs imitation control (same seeds)", w_, wins_imit, paired=True)
    # the published Bonferroni over 22 learner-and-setting pairs, applied to the run-level t
    t = stats.ttest_1samp(w_, CHANCE * GAMES)
    rec(
        F,
        f"{label} vs chance, Bonferroni 22",
        "one-sample t x 22",
        t.statistic,
        min(1.0, t.pvalue * 22),
        None,
        None,
        4,
        "the page's correction count",
    )

# five seeds, exploratory: the fifth seed ran under the 0.11 rules (F-049), the first four under 0.10
s22 = {
    (r["run"].removeprefix("frontier_").removesuffix("_s22"), r["variant"]): int(r["wins"])
    for r in read("frontier/cells_frontier_s22.csv")
}
for setting, variant in [("no_placement", "ppo_warm"), ("no_damage", "ppo_cold")]:
    cell = {int(r["seed"]): r for r in front if r["setting"] == setting and r["variant"] == variant}
    w5 = [int(cell[s]["wins"]) for s in SEEDS] + [s22[(setting, variant)]]
    one_sample(F, f"{setting} {variant} five seeds {w5} vs chance", w5, CHANCE * GAMES)
    two_sample(
        F,
        f"{setting} {variant} five seeds {w5} vs imitation (same seeds)",
        w5,
        wins_imit + [s22[(setting, "imitation")]],
        paired=True,
    )
ctrl22 = HERE.parents[5] / "results" / "control_s22_20261207_233152" / "results.csv"
if ctrl22.exists():
    # The fifth 64-game control's solo wins, read from its own results.csv (4 of 75 at the time of writing,
    # EXP6_STATS_REVIEW.md 1.1) rather than hard-coded, so a rerun of the control cannot silently diverge from this row.
    with open(ctrl22, newline="") as handle:
        w5 = wins64 + [int(round(float(next(csv.DictReader(handle))["tournament_win_rate"]) * GAMES))]
    one_sample(B, f"batch64 five runs {w5} vs chance (control_s22 added)", w5, CHANCE * GAMES)
    two_sample(B, f"batch64 five runs {w5} vs frontier cold, all 44", w5, wins_cold_all, paired=False)

# ---------- 4. the legality mask ----------
L = "4 legality mask"
on = {int(r["seed"]): r for r in legal if r["mask"] == "True"}
off = {int(r["seed"]): r for r in legal if r["mask"] == "False"}
w_on = [int(on[s]["wins"]) for s in SEEDS]
w_off = [int(off[s]["wins"]) for s in SEEDS]
assert w_on == [10, 12, 2, 2] and w_off == [0, 5, 9, 2]
one_sample(L, f"mask on {w_on} vs chance", w_on, CHANCE * GAMES)
one_sample(L, f"mask off {w_off} vs chance", w_off, CHANCE * GAMES)
overdispersion(L, "mask on runs", w_on)
overdispersion(L, "mask off runs", w_off)
two_sample(L, "mask on vs mask off (same seeds)", w_on, w_off, paired=True)

with open(HERE / "run_level_tests.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

for r in rows:
    print(
        f"{r['block']:<24} | {r['comparison']:<75} | {r['test']:<48} | stat {r['statistic']!s:>9} | p {r['p']:>9} | ci {r['ci_low']!s:>7} {r['ci_high']!s:>7} | n {r['n']:<8} | {r['note']}"
    )
