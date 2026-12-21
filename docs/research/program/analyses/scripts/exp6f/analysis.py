"""Stage-1 analysis for experiment 6F: games per update (64 or 128) crossed with the learning-rate schedule.

Written from designs/EXP6F_DESIGN.md sections 3 to 5 and 8 only, before any 6F cell ran. Nothing here is tuned on
outcomes. Four cells (C64, C128, S64, S128) at eight seeds (39 to 46), 32 runs in all.

Cell order (design section 1): numpy default_rng(20261221); the first permutation of the seeds 39..46 (ascending)
gives the block order; then one permutation of ['c64', 'c128', 's64', 's128'] per block, in block order.

Registered model (section 5): per outcome, least squares of y on seed block (8) + cell, which is the same as
y ~ block + batch + schedule + batch:schedule in a 2 x 2 layout, 21 residual df when all 32 runs exist.
Confirmatory family (Holm over eight): the batch main effect and the batch-by-schedule interaction on O1 to O4.
  O1 solo wins of 75 (positive favours the first-named level, margin 5 wins)
  O2 iterations to the criterion (positive = fewer, margin 250)
  O3 learner interactions to the criterion, log scale (positive = fewer, margin log 1.25)
  O4 machine hours to the criterion, log scale (positive = fewer, margin log 1.25)
O3 and O4 estimates are differences in log restricted value, that is the log of a geometric-mean ratio.
Censoring (section 4): when any run is censored, tau_2 is the smaller of 3150 and the smallest censored run's
iterations (a run can stop early on the stall rule); tau_3 and tau_4 are the smallest total interactions and hours
among censored runs; every run enters as min(value, tau); with no censored run the raw values are used.
A contrast whose runs all sit at tau, or whose standard error is zero, is reported as not estimable.

Usage:
  python3 analysis.py --results RESULTS_DIR --out OUT_DIR
Outputs under --out: runs.csv, contrasts.csv, resampling.csv, stage2.csv, cells.csv, logrank.csv, summary.md and
figures/*.png. The script refuses when a run lacks the three 0.12.3 count columns, when a cell has two finished
folders, or when a folder differs from the one the orchestrator ledger records for that cell.
"""

import argparse
import glob
import itertools
import json
import os
import re
from datetime import datetime

import matplotlib

matplotlib.use("Agg")  # no display needed, files only
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

BOOTSTRAP_B = 5000  # seed-cluster bootstrap resamples (B)
BOOTSTRAP_SEED = 20261221  # the registered bootstrap seed
CELLS = ("c64", "c128", "s64", "s128")  # the four cells, in the column order used everywhere below
GAMES_PER_UPDATE = {"c64": 64, "c128": 128, "s64": 64, "s128": 128}  # episodes_per_epoch of each cell
SEEDS = tuple(range(39, 47))  # the registered seed set S4
CAP = 3150  # the iteration cap
TOURNAMENT_GAMES = 75  # solo tournament games per run
CHANCE_POP = 0.25  # population-rate reference line
TINY = 1e-9  # a standard error below this counts as zero
OUTCOMES = ("O1", "O2", "O3", "O4")  # the four registered outcomes
SIGN = {"O1": 1.0, "O2": -1.0, "O3": -1.0, "O4": -1.0}  # +1 when larger is better, -1 when smaller is better
MARGIN = {"O1": 5.0, "O2": 250.0, "O3": float(np.log(1.25)), "O4": float(np.log(1.25))}  # practical margins
LOG_UNITS = "difference in log restricted value (geometric mean ratio)"  # what O3 and O4 estimates are
UNITS = {"O1": "wins", "O2": "iterations", "O3": LOG_UNITS, "O4": LOG_UNITS}  # scale of each estimate
NOT_ESTIMABLE = "not estimable: no event or no variation (every run at tau, or identical values)"  # the category of a degenerate contrast
LESSONS = (  # canonical lesson order, for the lesson index of the learning curves
    "survive",
    "survive the rules",
    "hunt 1 passive",
    "hunt 1 aggressive",
    "beat 1",
    "beat 3",
    "beat 7",
    "beat 11",
    "beat 23",
    "generalise",
)
# Contrast weights over the cell means (c64, c128, s64, s128). Sign is applied per outcome afterwards.
MODEL_CONTRASTS = {
    "batch main effect (128 - 64)": np.array([-0.5, 0.5, -0.5, 0.5]),
    "schedule main effect (S - C)": np.array([-0.5, -0.5, 0.5, 0.5]),
    "interaction (S128-C128)-(S64-C64)": np.array([1.0, -1.0, -1.0, 1.0]),
}
SIMPLE_CONTRASTS = {  # each simple effect, named first minus second
    "C128 - C64": np.array([-1.0, 1.0, 0.0, 0.0]),
    "S128 - S64": np.array([0.0, 0.0, -1.0, 1.0]),
    "S64 - C64": np.array([-1.0, 0.0, 1.0, 0.0]),
    "S128 - C128": np.array([0.0, -1.0, 0.0, 1.0]),
}
BATCH_KEY, SCHED_KEY, INTER_KEY = list(MODEL_CONTRASTS)  # short handles for the three model contrasts


# ---------------------------------------------------------------- reading the runs
def is_complete(folder):
    """A finished run, as experiments/orchestrate.py decides: complete.json, or results.csv plus summary.json."""

    def has(name):
        """Does the file exist in the folder?"""
        return os.path.exists(os.path.join(folder, name))

    return has("complete.json") or (has("results.csv") and has("summary.json"))


def find_runs(results):
    """Map (cell, seed) to its one finished folder; refuse on two. Returns (folders, missing, ignored)."""
    found, missing, ignored = {}, [], []  # accumulators
    for cell in CELLS:  # every cell
        for seed in SEEDS:  # every seed
            pattern = os.path.join(results, f"f_{cell}_s{seed}_2*")  # run folders carry a timestamp after the seed
            folders = [d for d in sorted(glob.glob(pattern)) if re.match(rf"f_{cell}_s{seed}_\d", os.path.basename(d))]
            done = [d for d in folders if is_complete(d)]  # finished attempts only
            ignored += [d for d in folders if d not in done]  # unfinished attempts are listed
            if len(done) > 1:  # two finished folders: the analysis will not pick one
                raise SystemExit(f"cell {cell} seed {seed} has more than one finished folder: {done}")
            if done:
                found[(cell, seed)] = done[0]  # the single match
            else:
                missing.append((cell, seed))  # reported, analysed by least squares
    return found, missing, ignored


def read_ledger(results):
    """The orchestrator ledger's cell entries, or None when there is no ledger."""
    path = os.path.join(results, "exp6f_stage1.ledger.json")  # written by experiments/orchestrate.py
    if not os.path.exists(path):
        return None
    with open(path) as fh:
        return json.load(fh).get("cells", {})


def check_protocol(cell, seed, folder):
    """Read the run's two config files and refuse on any difference from the registered protocol."""
    top_path = os.path.join(folder, "config.json")  # the top-level run config
    cfg_files = sorted(glob.glob(os.path.join(folder, "runs", "ppo*", "config.json")))  # the trainer config
    if not os.path.exists(top_path) or not cfg_files:  # both are needed to check the protocol
        raise SystemExit(f"{folder}: config.json or runs/ppo*/config.json is missing")
    with open(top_path) as fh:
        comparison = json.load(fh).get("comparison", {})  # run_comparison's settings
    with open(cfg_files[-1]) as fh:
        trainer = json.load(fh).get("trainer", {})  # the trainer's settings
    sched = cell.startswith("s")  # does the cell use the lesson schedule?
    expected = {  # (where, key): required value
        ("comparison", "stall_windows"): 2,
        ("comparison", "lesson_patience"): 1000,
        ("trainer", "episodes_per_epoch"): GAMES_PER_UPDATE[cell],
        ("trainer", "lr_schedule"): "lesson" if sched else "constant",
        ("trainer", "target_kl"): None,
        ("trainer", "seed"): seed,
    }
    if sched:  # the schedule's decay is only set on the schedule cells
        expected[("trainer", "lr_lesson_decay")] = 0.005
    for (where, key), want in expected.items():  # every registered setting
        have = (comparison if where == "comparison" else trainer).get(key, "<absent>")  # the recorded value
        if have != want:  # absent or different
            raise SystemExit(f"{folder}: {where}.{key} is {have!r}, the protocol needs {want!r}")
    for where, key in (("comparison", "confirmation_games"), ("trainer", "validation_games")):  # counts we read
        if (comparison if where == "comparison" else trainer).get(key) is None:
            raise SystemExit(f"{folder}: {where}.{key} is absent")
    return trainer, comparison


def read_run(cell, seed, folder, ledger, require_ledger=False):
    """One run: its outcomes and secondaries as a dict, plus its per-iteration curves."""
    res = pd.read_csv(os.path.join(folder, "results.csv")).iloc[0]  # one variant a run, one row
    files = sorted(glob.glob(os.path.join(folder, "runs", "ppo*", "learning.json")))  # training stints
    if not files:  # no learning record, nothing to analyse
        raise SystemExit(f"{folder}: no runs/ppo*/learning.json")
    with open(files[-1]) as fh:  # the last stint's table, as in 6D and 6E
        rows = json.load(fh)
    for key in ("extra_learner_decisions", "extra_game_ticks", "extra_validation_game_ticks"):  # 0.12.3 columns
        if any(row.get(key) is None for row in rows):  # absent or null in any iteration
            raise SystemExit(f"{folder}: learning.json lacks {key}; runs older than 0.12.3 cannot be analysed")
    trainer, comparison = check_protocol(cell, seed, folder)  # refuse on any protocol mismatch
    vgames = int(trainer["validation_games"])  # validation games an iteration, from the run's trainer config
    cgames = int(comparison["confirmation_games"])  # games in a lesson-confirmation batch, from the run config
    g = GAMES_PER_UPDATE[cell]  # training games per update
    reached = bool(res["reached_criterion"])  # did the run meet the win criterion?
    t = int(res["iterations_to_criterion"]) if reached else len(rows)  # rows counted, as 6E does (rows[:t])
    used = rows[:t]  # iterations up to and including the criterion one, or all of them if censored
    decisions = np.array([r["extra_learner_decisions"] for r in used], dtype=float)  # learner decisions a iteration
    ticks = np.array([r["extra_game_ticks"] for r in used], dtype=float)  # training game ticks a iteration
    vticks = np.array([r["extra_validation_game_ticks"] for r in used], dtype=float)  # validation ticks
    lr = np.array([r["extra_learning_rate"] for r in used], dtype=float)  # learning rate each iteration
    lesson = [r["lesson"] for r in used]  # lesson name each iteration
    # learning rate at each promotion: last row of every lesson block except the final (unfinished) block
    blocks = [list(grp) for _, grp in itertools.groupby(range(len(lesson)), key=lambda i: lesson[i])]
    promo_lr = [float(lr[b[-1]]) for b in blocks[:-1]]  # one rate per lesson that was left
    promo = pd.read_csv(os.path.join(folder, "promotions", "promotions.csv"))  # one row a lesson
    left = promo[promo["exit"].isin(["merit", "patience"])]  # lessons that were left (not 'still there')
    attempts = int(promo["attempts"].fillna(0).sum())  # confirmation batches
    confirmed = int(promo["confirmed"].fillna(0).sum())  # confirmation batches that passed
    hours = float(res["seconds_to_criterion"]) / 3600 if reached else float(res["train_seconds"]) / 3600  # O4 raw
    eval_games = vgames * t + cgames * attempts  # validation plus confirmation games
    survive_sec = [r["seconds"] for r in used if r["lesson"] == "survive"]  # seconds on the survive lesson
    stamp = re.search(r"_(\d{8}_\d{6})$", os.path.basename(folder))  # the folder's timestamp
    start = datetime.strptime(stamp.group(1), "%Y%m%d_%H%M%S").isoformat() if stamp else ""  # ISO start time
    entry = (ledger or {}).get(f"f_{cell}_s{seed}")  # the ledger's record of this cell
    if require_ledger and ledger is None:  # the confirmatory run needs the ledger
        raise SystemExit("--require-ledger: results/exp6f_stage1.ledger.json is missing")
    if ledger is not None and entry is None:  # a ledger exists but does not know the cell
        raise SystemExit(f"{folder}: cell f_{cell}_s{seed} is not in the ledger")
    if entry is not None and os.path.basename(str(entry.get("folder"))) != os.path.basename(folder):
        raise SystemExit(f"{folder}: the ledger records {entry.get('folder')} for this cell")  # wrong attempt
    if require_ledger and entry.get("dirty") is not False:  # dirty or unknown tree state
        raise SystemExit(f"{folder}: --require-ledger: the ledger says dirty={entry.get('dirty')!r}")
    cum_sec = float(rows[t - 1]["cumulative_seconds"])  # the trainer's cumulative clock at the last counted row
    out = {
        "cell": cell,
        "seed": seed,
        "batch": g,
        "sched": int(cell.startswith("s")),
        "folder": os.path.basename(folder),
        "start_time": start,
        "ledger_commit": entry.get("commit") if entry else "",
        "ledger_dirty": entry.get("dirty") if entry else "",
        "reached": reached,
        "stop_reason": "criterion" if reached else ("cap" if len(rows) >= CAP else "stall"),
        "stopped_on_final_lesson": bool((not reached) and len(rows) < CAP),
        "O1": float(round(float(res["tournament_win_rate"]) * TOURNAMENT_GAMES)),
        "O2": float(t),
        "O3": float(decisions.sum()),
        "O4": hours,
        "training_games": float(g * t),
        "env_steps": float(ticks.sum()),
        "validation_ticks": float(vticks.sum()),
        "validation_games": float(vgames * t),
        "confirmation_games": float(cgames * attempts),
        "eval_share": eval_games / (eval_games + g * t),
        "confirmation_failures": float(attempts - confirmed),
        "forced_promotions": float((promo["exit"] == "patience").sum()),
        "lessons_reached": float(len(set(lesson))),
        "lesson_iterations_mean": float(left["iterations"].mean()) if len(left) else np.nan,
        "lesson_games_mean": float(left["iterations"].mean() * g) if len(left) else np.nan,
        "lr_promo_median": float(np.median(promo_lr)) if promo_lr else np.nan,
        "lr_per_game": float(lr.mean() / g),  # mean rate per training game of the update
        "lr_per_interaction": float(lr.sum() / decisions.sum()),  # rate summed over updates per learner decision
        "sec_per_iteration": float(res["train_seconds"]) / len(rows),
        "sec_per_env_step": float(res["train_seconds"]) / max(float(ticks.sum()), 1.0),
        "survive_sec_per_iteration": float(np.mean(survive_sec)) if survive_sec else np.nan,
        "cumsec_over_result_seconds": cum_sec / (hours * 3600),  # learning-table clock over the results.csv clock
        "looks_per_million": float(t / (decisions.sum() / 1e6)),
        "population": float(res["population_win_rate"]),
    }
    val = np.array([r["val_win_rate"] for r in used], dtype=float)  # validation win rate each iteration
    kernel = np.ones(25) / 25  # a 25-iteration moving average, for the plotted curve only
    smooth = np.convolve(np.pad(val, (24, 0), mode="edge"), kernel, mode="valid")  # same length as val
    curve = {  # the five x indices and the two y series of the learning-curve figure
        "x": {
            "updates": np.arange(1, t + 1, dtype=float),
            "training games": g * np.arange(1, t + 1, dtype=float),
            "environment steps": np.cumsum(ticks),
            "learner interactions": np.cumsum(decisions),
            "wall clock (h)": np.array([r["cumulative_seconds"] for r in used], dtype=float) / 3600,
        },
        "val": smooth,
        "lesson": np.array([LESSONS.index(x) if x in LESSONS else len(LESSONS) for x in lesson], dtype=float),
        "promo_lr": promo_lr,
    }
    return out, curve


# ---------------------------------------------------------------- censoring
def horizons(runs, drop_smallest=False):
    """The horizons tau for O2 to O4 (inf when nothing is censored); drop_smallest is the O3/O4 sensitivity rule."""
    censored = ~runs["reached"].to_numpy(bool)  # runs that never met the criterion
    tau = {}  # horizon for each time outcome
    for key in ("O2", "O3", "O4"):  # the three time outcomes
        if not censored.any():  # no censored run: raw values (section 4)
            tau[key] = np.inf
            continue
        vals = np.sort(runs.loc[censored, key].to_numpy(float))  # censored totals, smallest first
        if key == "O2":
            tau[key] = float(min(CAP, vals[0]))  # the smaller of the cap and the earliest censored stop
        elif drop_smallest:
            tau[key] = float(vals[1]) if len(vals) > 1 else np.inf  # leave the single smallest run out
        else:
            tau[key] = float(vals[0])  # smallest total among censored runs
    return tau


def add_capped(runs, tau, suffix):
    """Add the capped value and the event flag of each outcome in tau, with a column-name suffix."""
    for key, value in tau.items():  # each time outcome
        raw = runs[key].to_numpy(float)  # the run's own value
        runs[key + "_capped" + suffix] = np.minimum(raw, value)  # enters the analysis as min(value, tau)
        runs[key + "_event" + suffix] = runs["reached"].to_numpy(bool) & (raw <= value)  # criterion seen within tau


def analysis_values(runs, suffix=""):
    """Long table of every run with the analysis-scale value of each outcome (log for O3 and O4)."""
    out = runs[["cell", "seed"]].copy()  # keys
    out["O1"] = runs["O1"]  # wins, as they are
    out["O2"] = runs["O2_capped"]  # iterations, capped
    out["O3"] = np.log(runs["O3_capped" + suffix])  # log interactions, capped
    out["O4"] = np.log(runs["O4_capped" + suffix])  # log hours, capped
    out["O3_eq"] = np.log(runs["O3"])  # equal-updates restricted mean: each run at its own last iteration
    out["O4_eq"] = np.log(runs["O4"])  # same for hours
    return out


def matrix(long, col):
    """An 8 x 4 matrix (seeds by cells) of one column, NaN where a run is missing."""
    return long.pivot(index="seed", columns="cell", values=col).reindex(index=SEEDS, columns=CELLS).to_numpy(float)


# ---------------------------------------------------------------- the blocked model
def fit_blocked(y):
    """Least squares of y (8 x 4, NaN allowed) on four cell means plus seven block effects. Returns beta, cov, df."""
    rows = [(s, c) for s in range(len(SEEDS)) for c in range(4) if not np.isnan(y[s, c])]  # runs that exist
    x = np.zeros((len(rows), 4 + len(SEEDS) - 1))  # cell indicators then block effect codes
    z = np.zeros(len(rows))  # the responses
    for i, (s, c) in enumerate(rows):  # one design row a run
        x[i, c] = 1.0  # the cell mean
        if s < len(SEEDS) - 1:
            x[i, 4 + s] = 1.0  # effect coding: block s gets +1 ...
        else:
            x[i, 4:] = -1.0  # ... and the last block gets -1 on all, so block effects sum to zero
        z[i] = y[s, c]  # the observed value
    beta = np.linalg.lstsq(x, z, rcond=None)[0]  # least squares coefficients
    rank = np.linalg.matrix_rank(x)  # parameters actually estimated
    df = len(rows) - rank  # residual degrees of freedom, 21 when complete
    rss = float(((z - x @ beta) ** 2).sum())  # residual sum of squares
    cov = (rss / df) * np.linalg.pinv(x.T @ x)  # covariance of the coefficients
    return beta[:4], cov[:4, :4], df, rss / df


def two_sided_t(est, se, df):
    """Two-sided p value of a t statistic, 1 when the estimate and se are both zero."""
    if se == 0:
        return 1.0 if est == 0 else 0.0
    return float(2 * stats.t.sf(abs(est / se), df))


def n_events(ev, c):
    """Events among the runs a contrast uses (cells with non-zero weight); None when the outcome has no censoring."""
    return None if ev is None else float(np.nansum(ev[:, c != 0]))


def finish(est, se, df, events):
    """Assemble the contrast record; a zero se or no events at all makes it degenerate, with NaN interval and p."""
    degenerate = bool(se < TINY or (events is not None and events == 0))  # nothing to estimate from
    tc = stats.t.ppf(0.975, df)  # 95 percent critical value
    return {
        "estimate": est,
        "se": se,
        "df": df,
        "L": np.nan if degenerate else est - tc * se,
        "U": np.nan if degenerate else est + tc * se,
        "p": np.nan if degenerate else two_sided_t(est, se, df),
        "events": events,
        "degenerate": degenerate,
    }


def model_contrast(y, c, sign, ev=None):
    """Estimate, se, df, 95 percent t interval and p of one contrast under the blocked model."""
    beta, cov, df, _ = fit_blocked(y)  # the fit
    est = sign * float(c @ beta)  # point estimate, signed so positive is good
    se = float(np.sqrt(c @ cov @ c))  # standard error from the model residual variance
    return finish(est, se, df, n_events(ev, c))


def paired_contrast(y, c, sign, ev=None):
    """Paired t over seeds of one contrast (n - 1 df): the secondary simple-effect analysis."""
    d = sign * (y @ c)  # one value a seed, NaN if any run of the seed is missing
    d = d[~np.isnan(d)]  # use the seeds with all needed runs
    n = len(d)  # seeds used
    se = float(d.std(ddof=1) / np.sqrt(n)) if n > 1 else 0.0  # standard error of the mean
    return finish(float(d.mean()), se, max(n - 1, 1), n_events(ev, c))


def holm(ps):
    """Holm step-down adjusted p values, in the input order; a NaN p enters as 1 and stays NaN in the output."""
    raw = np.asarray(ps, dtype=float)  # as an array
    ps = np.where(np.isnan(raw), 1.0, raw)  # a non-estimable test cannot reject
    adj, running = np.empty_like(ps), 0.0  # output and running maximum
    for rank, i in enumerate(np.argsort(ps, kind="stable")):  # smallest p first
        running = max(running, min(1.0, ps[i] * (len(ps) - rank)))  # multiply by the number still in play
        adj[i] = running  # keep it monotone
    return np.where(np.isnan(raw), np.nan, adj)


def category(e, lo, hi, p_h, m):
    """The decision category of EXP6D_STATS_REVIEW.md section 7: estimate, unadjusted interval, Holm p, margin."""
    if p_h < 0.05 and lo > 0:  # detected improvement
        if e >= m:
            return "1 practically meaningful improvement" + (" (meaningful at the lower bound)" if lo >= m else "")
        if hi < m:
            return "2 improvement smaller than the threshold, and equivalent to within the margin"
        return "4b inconclusive on size"
    if p_h < 0.05 and hi < 0:  # detected harm
        sub = (
            " (harm of at least the threshold)"
            if hi <= -m
            else (" (and equivalent to within the margin)" if -m < lo else "")
        )
        return "3 harm" + sub
    if lo <= 0 <= hi:  # interval holds zero
        if hi >= m:
            return "4a inconclusive"
        if lo <= -m:
            return "4c no meaningful improvement; harm not excluded"
        return "5 equivalence (negligible effect)"
    return "4a inconclusive" + (" (within the margin)" if -m < lo and hi < m else "")  # excludes zero, Holm fails


def categorise(r, m, p_h):
    """The category of one contrast record, or the not-estimable label when it is degenerate."""
    if r["degenerate"]:
        return NOT_ESTIMABLE  # never category 5 for a contrast with nothing to estimate from
    return category(r["estimate"], r["L"], r["U"], p_h, m)


def reading(cat, nonzero):
    """The two tags of an interaction (section 5): what is established, and whether zero is excluded at Holm."""
    if cat == NOT_ESTIMABLE:
        first = "not estimable"
    elif cat[0] == "1":
        first = "established: synergy"
    elif cat[0] == "3":
        first = "established: interference"
    elif cat[0] == "2":
        first = "established small, below the margin"
    elif cat[0] == "5":
        first = "negligible"
    else:
        first = "unresolved"
    return first, ("non-zero detected at Holm" if nonzero else "zero not excluded")


# ---------------------------------------------------------------- resampling checks
def exact_signflip_p(d):
    """Exact two-sided p of the mean of d over all 2^n sign flips (one pass, vectorised)."""
    n = len(d)  # number of values flipped
    flips = ((np.arange(2**n)[:, None] >> np.arange(n)) & 1) * 2 - 1  # every +1/-1 pattern
    stat = np.abs(flips @ d) / n  # |mean| under each pattern
    return float(np.mean(stat >= abs(d.mean()) - 1e-12))  # share at least as extreme as observed


def pair_diffs(y, kind):
    """The within-pair differences (2 x seeds) of a main effect, signed as 'second minus first'."""
    if kind == BATCH_KEY:  # 128 minus 64 at each schedule level
        return np.concatenate([y[:, 1] - y[:, 0], y[:, 3] - y[:, 2]])
    return np.concatenate([y[:, 2] - y[:, 0], y[:, 3] - y[:, 1]])  # S minus C at each batch level


def boot_t(y, c, sign, kind, idx):
    """Studentised seed-cluster bootstrap interval of one contrast; idx is the (B x n seeds) resample index."""
    n = y.shape[0]  # seeds in the data
    ys = y[idx]  # B x n x 4 resampled seed blocks
    cells = ys.mean(axis=1)  # B x 4 cell means
    est_b = sign * (cells @ c)  # bootstrap estimates
    est = sign * float(c @ y.mean(axis=0))  # the observed estimate
    if kind == "paired":  # simple effects: se from the spread of the per-seed contrast
        d = sign * (ys @ c)  # B x n
        se_b = d.std(axis=1, ddof=1) / np.sqrt(n)
        se0 = float((sign * (y @ c)).std(ddof=1) / np.sqrt(n))
    else:  # model contrasts: se from the blocked residual mean square
        res = ys - cells[:, None, :] - ys.mean(axis=2)[:, :, None] + ys.mean(axis=(1, 2))[:, None, None]
        ms_b = (res**2).sum(axis=(1, 2)) / ((n - 1) * 3)  # B residual mean squares
        se_b = np.sqrt(ms_b * (c**2).sum() / n)
        res0 = y - y.mean(axis=0) - y.mean(axis=1)[:, None] + y.mean()
        se0 = float(np.sqrt((res0**2).sum() / ((n - 1) * 3) * (c**2).sum() / n))
    if se0 < TINY:  # nothing varies: no interval
        return np.nan, np.nan, se0
    with np.errstate(divide="ignore", invalid="ignore"):  # a zero se gives nan or inf, dropped below
        tstar = (est_b - est) / se_b  # studentised bootstrap statistics
    tstar = tstar[np.isfinite(tstar)]  # keep the usable ones
    if len(tstar) < 100:  # too few usable resamples to give an interval
        return np.nan, np.nan, se0
    lo_q, hi_q = np.quantile(tstar, [0.025, 0.975])  # their quantiles
    return est - hi_q * se0, est - lo_q * se0, se0  # bootstrap-t interval


# ---------------------------------------------------------------- censored outcomes
def km(times, events):
    """Kaplan-Meier product limit: step times and the share of runs not yet at the criterion."""
    xs, ys, s = [0.0], [1.0], 1.0  # start at 1
    for u in np.unique(times[events]):  # each distinct event time
        n = (times >= u).sum()  # at risk
        d = ((times == u) & events).sum()  # events at u
        s *= 1 - d / n  # product limit step
        xs.append(float(u))
        ys.append(float(s))
    return np.array(xs), np.array(ys)


def km_median(times, events):
    """Smallest time at which the Kaplan-Meier curve is at or below 0.5, NaN when it never gets there."""
    xs, ys = km(times, events)  # the curve
    below = np.where(ys <= 0.5)[0]  # steps at or below one half
    return float(xs[below[0]]) if len(below) else np.nan


def logrank(times, events, group):
    """Two-group log-rank: chi-square and p, group 1 versus group 0. Written out from the product-limit counts."""
    o_e = var = 0.0  # observed minus expected, and its variance
    for u in np.unique(times[events]):  # each event time
        risk = times >= u  # runs still at risk
        n, n1 = risk.sum(), (risk & (group == 1)).sum()  # all at risk, and group 1 at risk
        d = ((times == u) & events).sum()  # events at u
        d1 = ((times == u) & events & (group == 1)).sum()  # group 1 events at u
        o_e += d1 - d * n1 / n  # observed minus expected for group 1
        if n > 1:
            var += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)  # hypergeometric variance
    if var <= 0:  # no events or no information
        return np.nan, np.nan
    chi2 = o_e**2 / var  # statistic on 1 df
    return float(chi2), float(stats.chi2.sf(chi2, 1))


# ---------------------------------------------------------------- formatting
def fmt_p(p):
    """A p value to three decimals, the bound below 0.001, blank for NaN."""
    if p is None or np.isnan(p):
        return ""
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def md_table(df, cols=None):
    """A DataFrame as a pipe table (no tabulate dependency); floats to four significant figures, NaN blank."""
    cols = list(cols or df.columns)  # columns to show
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" for _ in cols) + " |"]  # header
    for _, row in df.iterrows():  # one line a row
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, (float, np.floating)):  # numbers: four figures, blank if NaN
                cells.append("" if np.isnan(v) else f"{v:.4g}")
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


# ---------------------------------------------------------------- figures
def learning_curve_figure(curves, path):
    """Mean over seeds of validation win rate and lesson index against five indices, one line a cell."""
    names = list(next(iter(curves.values()))["x"])  # the five index names
    fig, axes = plt.subplots(2, 5, figsize=(22, 7), sharey="row")  # rows: validation, lesson
    colours = {"c64": "#1f77b4", "c128": "#aec7e8", "s64": "#d62728", "s128": "#ff9896"}  # one colour a cell
    for j, name in enumerate(names):  # one column a index
        top = max(c["x"][name][-1] for c in curves.values())  # furthest any run got on this index
        grid = np.linspace(0, top, 400)  # common x grid
        for cell in CELLS:  # one line a cell
            mine = [v for (c, _), v in curves.items() if c == cell]  # the cell's runs
            if not mine:
                continue
            training = np.stack([grid <= r["x"][name][-1] for r in mine]).sum(axis=0)  # runs still training at x
            keep = training * 2 >= len(mine)  # draw only where at least half the runs are still training
            for i, key in enumerate(("val", "lesson")):  # two y series
                ys = np.stack([np.interp(grid, r["x"][name], r[key]) for r in mine])  # held flat after a run ends
                axes[i, j].plot(grid[keep], ys.mean(axis=0)[keep], color=colours[cell], label=cell.upper())
        axes[1, j].set_xlabel(name)  # x label
    axes[0, 0].set_ylabel("validation win rate (25-iteration mean)")
    axes[1, 0].set_ylabel("lesson index (0 = survive)")
    axes[0, 0].legend()
    fig.suptitle("Mean over seeds, cut where fewer than half of a cell's runs are still training")
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def km_figure(runs, tau, path):
    """Kaplan-Meier curves of O2 to O4, one panel each, one line a cell, the horizon marked."""
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))  # three outcomes
    for ax, key in zip(axes, ("O2", "O3", "O4"), strict=True):
        for cell in CELLS:
            sub = runs[runs.cell == cell]  # the cell's runs
            xs, ys = km(sub[key + "_capped"].to_numpy(float), sub[key + "_event"].to_numpy(bool))
            top = runs[key + "_capped"].max()  # right edge of the plot
            ax.step(np.append(xs, top), np.append(ys, ys[-1]), where="post", label=cell.upper())
        if np.isfinite(tau[key]):
            ax.axvline(tau[key], color="grey", ls=":")  # the horizon
        ax.set_xlabel({"O2": "iterations", "O3": "learner interactions", "O4": "hours"}[key])
        ax.set_ylabel("share not yet at the criterion")
    axes[0].legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def wins_figure(runs, path):
    """Solo wins of 75 by seed, one line a cell."""
    fig, ax = plt.subplots(figsize=(6, 4))
    for cell in CELLS:
        sub = runs[runs.cell == cell].sort_values("seed")
        ax.plot(sub["seed"], sub["O1"], marker="o", label=cell.upper())
    ax.set_xlabel("seed")
    ax.set_ylabel("solo wins of 75")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


def drift_figure(runs, path):
    """Seconds per iteration on the survive lesson against the order the runs started, one colour a cell."""
    fig, ax = plt.subplots(figsize=(7, 4))
    for cell in CELLS:
        sub = runs[runs.cell == cell].sort_values("order")
        ax.plot(sub["order"], sub["survive_sec_per_iteration"], marker="o", ls="", label=cell.upper())
    ax.set_xlabel("run order (by folder timestamp)")
    ax.set_ylabel("survive-lesson seconds per iteration")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=110)
    plt.close(fig)


# ---------------------------------------------------------------- stage-2 helpers
def count_row(label, s128, s64, threshold=0.25):
    """One stage-2 count comparison: absolute and relative difference; S64 = 0 with S128 > 0 counts as met."""
    diff = s128 - s64  # absolute difference
    rel = diff / s64 if s64 else np.nan  # relative difference, undefined when S64 is zero
    met = bool((s64 == 0 and s128 > 0) or (s64 != 0 and abs(rel) >= threshold))  # the registered rule
    return f"{label}: S128 {s128:.3f}, S64 {s64:.3f}, absolute difference {diff:+.3f}, relative difference", rel, met


# ---------------------------------------------------------------- main
def main():
    """Read the runs, apply the censoring rule, fit the registered model, run the checks, write every output."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--require-ledger", action="store_true", help="refuse without a clean, matching ledger entry")
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "figures"), exist_ok=True)  # output folders

    found, missing, ignored = find_runs(a.results)
    if not found:
        raise SystemExit("no finished runs found")
    ledger = read_ledger(a.results)  # the orchestrator ledger, if the run has one
    parsed = {k: read_run(k[0], k[1], d, ledger, a.require_ledger) for k, d in sorted(found.items())}  # read every run
    runs = pd.DataFrame([v[0] for v in parsed.values()])  # one row a run
    runs["order"] = runs["start_time"].rank(method="first").astype(int)  # 1 = the first run to start
    curves = {k: v[1] for k, v in parsed.items()}  # per-iteration curves
    tau = horizons(runs)  # the registered horizons
    add_capped(runs, tau, "")  # capped values and event flags
    tau_sens = horizons(runs, drop_smallest=True)  # sensitivity: leave the smallest censored run out of tau_3, tau_4
    add_capped(runs, {k: tau_sens[k] for k in ("O3", "O4")}, "_sens")  # their capped values and events
    runs.to_csv(os.path.join(a.out, "runs.csv"), index=False)
    long = analysis_values(runs)  # analysis-scale values
    long_sens = analysis_values(runs, "_sens")  # the same under the sensitivity horizons
    complete = not missing  # balanced layout
    n_cens = int((~runs["reached"]).sum())  # censored runs
    dirty = [r.folder for r in runs.itertuples() if r.ledger_dirty is True]  # runs started from a dirty tree
    ev = {k: matrix(runs.assign(**{k + "_e": runs[k + "_event"].astype(float)}), k + "_e") for k in ("O2", "O3", "O4")}
    ev["O1"] = None  # the competence outcome has no censoring

    # ---- model contrasts
    mats = {k: matrix(long, k) for k in ("O1", "O2", "O3", "O4", "O3_eq", "O4_eq")}  # 8 x 4 each
    rows = []  # contrasts.csv rows
    for key in OUTCOMES:  # the confirmatory family and the schedule effect
        for name, c in MODEL_CONTRASTS.items():
            fam = "secondary" if name == SCHED_KEY else "family"  # the schedule main effect is outside the family
            rows.append(
                {"family": fam, "outcome": key, "contrast": name, **model_contrast(mats[key], c, SIGN[key], ev[key])}
            )
    fam_idx = [i for i, r in enumerate(rows) if r["family"] == "family"]  # the eight family members
    adj = holm([rows[i]["p"] for i in fam_idx])  # Holm over eight
    for i, p_h in zip(fam_idx, adj, strict=True):
        rows[i]["p_holm"] = float(p_h)
    for r in rows:
        r["margin"] = MARGIN[r["outcome"]]
        r["units"] = UNITS[r["outcome"]]
        if r["family"] == "family":  # category from the Holm p and the unadjusted interval
            r["category"] = categorise(r, r["margin"], r["p_holm"])
            r["nonzero_detected_holm"] = bool(not r["degenerate"] and r["p_holm"] < 0.05)
            r["interval_beyond_margin"] = bool(
                not r["degenerate"] and (r["L"] >= r["margin"] or r["U"] <= -r["margin"])
            )
            r["interval_within_margin"] = bool(not r["degenerate"] and (-r["margin"] < r["L"] and r["U"] < r["margin"]))
            r["halfwidth"] = np.nan if r["degenerate"] else (r["U"] - r["L"]) / 2
            r["halfwidth_over_margin"] = r["halfwidth"] / r["margin"]
            if r["contrast"] == INTER_KEY:  # two-tag reading and what eight seeds could resolve
                r["interaction_reading"], r["zero_tag"] = reading(r["category"], r["nonzero_detected_holm"])
    for key in OUTCOMES:  # four simple effects, paired t, no verdicts
        for name, c in SIMPLE_CONTRASTS.items():
            rec = paired_contrast(mats[key], c, SIGN[key], ev[key])
            rows.append(
                {
                    "family": "secondary-simple",
                    "outcome": key,
                    "contrast": name,
                    **rec,
                    "margin": MARGIN[key],
                    "units": UNITS[key],
                }
            )
    for key in ("O3", "O4"):  # equal-updates restricted means, mechanical
        for name, c in MODEL_CONTRASTS.items():
            rec = model_contrast(mats[key + "_eq"], c, SIGN[key])
            rows.append(
                {
                    "family": "mechanical-equal-updates",
                    "outcome": key,
                    "contrast": name,
                    **rec,
                    "margin": MARGIN[key],
                    "units": UNITS[key],
                }
            )
    if n_cens:  # tau sensitivity: leave the smallest censored run out of tau_3 and tau_4
        for key in ("O3", "O4"):
            y_sens = matrix(long_sens, key)  # values under the sensitivity horizon
            ev_sens = matrix(runs.assign(e=runs[key + "_event_sens"].astype(float)), "e")  # events under it
            for name in (BATCH_KEY, INTER_KEY):
                rec = model_contrast(y_sens, MODEL_CONTRASTS[name], SIGN[key], ev_sens)
                rows.append(
                    {
                        "family": "sensitivity",
                        "outcome": key,
                        "contrast": name,
                        **rec,
                        "margin": MARGIN[key],
                        "units": UNITS[key],
                        "tau": tau_sens[key],
                    }
                )
    contrasts = pd.DataFrame(rows)
    contrasts.to_csv(os.path.join(a.out, "contrasts.csv"), index=False)

    # ---- resampling checks on the seeds that have all four cells
    rs = []  # resampling.csv rows
    full = [s for s in range(len(SEEDS)) if all(not np.isnan(mats["O1"][s, c]) for c in range(4))]  # complete seeds
    n_seeds = len(full)  # how many seeds the checks use
    if n_seeds >= 3:
        rng = np.random.default_rng(BOOTSTRAP_SEED)  # the registered seed
        idx = rng.integers(0, n_seeds, size=(BOOTSTRAP_B, n_seeds))  # shared seed resamples, B x n seeds
        for key in OUTCOMES:
            y = mats[key][full]  # complete-case seeds only
            evc = None if ev[key] is None else ev[key][full]  # their events
            for name, c in {**MODEL_CONTRASTS, **SIMPLE_CONTRASTS}.items():
                simple = name in SIMPLE_CONTRASTS  # simple effects use the paired form
                if name in (BATCH_KEY, SCHED_KEY):  # main effect: exact within-pair permutation, 2^(2 n seeds)
                    d, method, n_arr = SIGN[key] * pair_diffs(y, name), "within-pair permutation", 2 ** (2 * n_seeds)
                else:  # interaction and simple effects: sign flip of the per-seed contrasts, 2^n seeds
                    d, method, n_arr = SIGN[key] * (y @ c), "per-seed sign flip", 2**n_seeds
                lo, hi, se0 = boot_t(y, c, SIGN[key], "paired" if simple else "model", idx)
                no_events = evc is not None and float(np.nansum(evc[:, c != 0])) == 0
                degenerate = bool(se0 < TINY or no_events)  # nothing to resample
                rs.append(
                    {
                        "outcome": key,
                        "contrast": name,
                        "n_seeds": n_seeds,
                        "label": f"{n_seeds} seeds" + ("" if complete else " (complete-case)"),
                        "estimate": SIGN[key] * float(c @ y.mean(axis=0)),
                        "exact_method": method,
                        "arrangements": n_arr,
                        "p_exact": np.nan if degenerate else exact_signflip_p(d),
                        "boot_t_L": np.nan if degenerate else lo,
                        "boot_t_U": np.nan if degenerate else hi,
                        "boot_se": se0,
                        "boot_reps": BOOTSTRAP_B,
                        "degenerate": degenerate,
                    }
                )
    rs_df = pd.DataFrame(rs)
    rs_df.to_csv(os.path.join(a.out, "resampling.csv"), index=False)

    # ---- cells, Kaplan-Meier and log-rank
    cell_rows, lr_rows = [], []  # cells.csv and logrank.csv rows
    for cell in CELLS:
        sub = runs[runs.cell == cell]  # the cell's runs
        row = {
            "cell": cell,
            "n": len(sub),
            "wins_mean": sub.O1.mean(),
            "wins_sd": sub.O1.std(ddof=1),
            "reached": int(sub.reached.sum()),
        }
        ceiling = False  # set when any outcome has at most one event in the cell
        for key in ("O2", "O3", "O4"):
            row[key + "_events"] = int(sub[key + "_event"].sum())  # runs that reached the criterion within tau
            row[key + "_n_at_tau"] = int((sub[key + "_capped"] >= tau[key]).sum()) if np.isfinite(tau[key]) else 0
            row[key + "_share_by_tau"] = float(sub[key + "_event"].mean())  # share reaching the criterion by tau
            row[key + "_km_median"] = km_median(
                sub[key + "_capped"].to_numpy(float), sub[key + "_event"].to_numpy(bool)
            )
            row[key + "_capped_mean"] = float(sub[key + "_capped"].mean())
            ceiling = ceiling or row[key + "_events"] <= 1
        row["ceiling"] = ceiling  # a cell with at most one event on some outcome sits at the ceiling
        for col in (
            "training_games",
            "env_steps",
            "validation_ticks",
            "validation_games",
            "confirmation_games",
            "eval_share",
            "confirmation_failures",
            "forced_promotions",
            "lessons_reached",
            "lesson_iterations_mean",
            "lesson_games_mean",
            "lr_per_game",
            "lr_per_interaction",
            "sec_per_iteration",
            "sec_per_env_step",
            "survive_sec_per_iteration",
            "looks_per_million",
        ):  # secondary descriptives, cell means
            row[col] = float(sub[col].mean())
        row["population_mean"] = float(sub.population.mean())
        row["population_p_vs_0.25"] = float(stats.ttest_1samp(sub.population, CHANCE_POP).pvalue)
        cell_rows.append(row)
    cells = pd.DataFrame(cell_rows)
    cells.to_csv(os.path.join(a.out, "cells.csv"), index=False)
    for key in ("O2", "O3", "O4"):  # log-rank, 128 against 64 within each schedule level
        for level, pair in (("constant", ("c64", "c128")), ("schedule", ("s64", "s128"))):
            sub = runs[runs.cell.isin(pair)]
            times, events = sub[key + "_capped"].to_numpy(float), sub[key + "_event"].to_numpy(bool)
            chi2, p = logrank(times, events, (sub.cell == pair[1]).to_numpy().astype(int))
            lr_rows.append({"outcome": key, "schedule_level": level, "chi2": chi2, "p": p})
    logrank_df = pd.DataFrame(lr_rows)
    logrank_df.to_csv(os.path.join(a.out, "logrank.csv"), index=False)

    # ---- stage 2 criteria (section 8)
    s2 = []  # stage2.csv rows

    def add(criterion, quantity, value, threshold, met):
        """Append one stage-2 row."""
        s2.append({"criterion": criterion, "quantity": quantity, "value": value, "threshold": threshold, "met": met})

    def pick(family, key, name):
        """The one contrasts row of a family, outcome and contrast name."""
        return contrasts[(contrasts.family == family) & (contrasts.outcome == key) & (contrasts.contrast == name)].iloc[
            0
        ]

    cats = {}  # category of the S128 - S64 simple effect per outcome
    for key in ("O1", "O3", "O4", "O2"):  # criterion 1 and stop rule (a): O2 is reported only
        r = pick("secondary-simple", key, "S128 - S64")
        m = MARGIN[key]
        cats[key] = categorise(r, m, r["p"])  # unadjusted p, labelled as such
        counted = key != "O2"  # O2 is not a criterion
        tag = "" if counted else " (reported, not a criterion)"
        if r["degenerate"]:
            met1 = "not estimable" if counted else ""
            add(
                "1" if counted else "report",
                f"{key} S128-S64 estimate, interval not estimable{tag}",
                r["estimate"],
                m,
                met1,
            )
        else:
            met1 = bool(r["U"] >= m or r["L"] <= -m) if counted else ""
            add(
                "1" if counted else "report",
                f"{key} S128-S64 estimate [{r['L']:.3f}, {r['U']:.3f}]{tag}",
                r["estimate"],
                m,
                met1,
            )
        add(
            "stop-a" if counted else "report",
            f"{key} S128-S64 category (unadjusted p){tag}",
            cats[key],
            "5",
            cats[key][0] == "5" if counted else "",
        )
    for key in ("O1", "O3", "O4"):  # criterion 2: interaction estimate over margin
        r = pick("family", key, INTER_KEY)
        if r["degenerate"]:
            add(
                "2",
                f"{key} interaction estimate / margin (not estimable)",
                r["estimate"] / MARGIN[key],
                0.5,
                "not estimable",
            )
        else:
            add(
                "2",
                f"{key} interaction estimate / margin",
                r["estimate"] / MARGIN[key],
                0.5,
                bool(abs(r["estimate"] / MARGIN[key]) >= 0.5),
            )
    pooled = {
        c: [v for (cc, _), cu in curves.items() if cc == c for v in cu["promo_lr"]] for c in CELLS
    }  # promotion rates
    med = {c: float(np.median(pooled[c])) if pooled[c] else np.nan for c in CELLS}  # medians
    ratio = med["s128"] / med["s64"]
    add("3", "median learning rate at promotion, S128", med["s128"], "", "")
    add("3", "median learning rate at promotion, S64", med["s64"], "", "")
    add("3", "ratio S128 / S64", ratio, 1.25, bool(ratio >= 1.25))
    add("stop-b", "ratio within 1/1.25 to 1.25", ratio, "0.8 to 1.25", bool(0.8 <= ratio <= 1.25))
    cs = cells.set_index("cell")
    for col, label in (
        ("lessons_reached", "lessons reached"),
        ("forced_promotions", "forced promotions per run"),
        ("lesson_iterations_mean", "iterations per lesson (iteration-based duration)"),
    ):
        text, rel, met = count_row(label, cs.loc["s128", col], cs.loc["s64", col])
        add("4", text, rel, 0.25, met)
    games_ratio = cs.loc["s128", "lesson_games_mean"] / cs.loc["s64", "lesson_games_mean"]  # about 2 by construction
    add(
        "report-4",
        "training games per lesson, S128 / S64 (mechanically about 2, null ratio 2.0; not a criterion)",
        games_ratio,
        "1.5 to 2.5",
        bool(games_ratio < 1.5 or games_ratio > 2.5),
    )
    s2df = pd.DataFrame(s2)
    met_crit = sorted(
        {str(r.criterion) for r in s2df.itertuples() if r.met is True and r.criterion in ("1", "2", "3", "4")}
    )
    stops = []  # stop rules that fire
    if all(cats[k][0] == "5" for k in ("O1", "O3", "O4")):
        stops.append("negligible on every outcome (O1, O3, O4)")
    if 0.8 <= ratio <= 1.25:
        stops.append("realised rates at promotion within 1.25 times of each other")
    add(
        "aggregate",
        "criteria met (1 to 4): "
        + (", ".join(met_crit) or "none")
        + "; stop rules firing: "
        + ("; ".join(stops) or "none"),
        "",
        "",
        "",
    )
    s2df = pd.DataFrame(s2)
    s2df.to_csv(os.path.join(a.out, "stage2.csv"), index=False)

    # ---- figures
    learning_curve_figure(curves, os.path.join(a.out, "figures", "learning_curves.png"))
    km_figure(runs, tau, os.path.join(a.out, "figures", "km_o2_o4.png"))
    wins_figure(runs, os.path.join(a.out, "figures", "wins_by_seed.png"))
    drift_figure(runs, os.path.join(a.out, "figures", "survive_seconds_by_order.png"))

    # ---- summary.md
    lines = ["# Experiment 6F, stage 1: analysis (generated by analysis.py)", ""]
    lines += [f"Runs read: {len(runs)} of 32. Missing: {missing if missing else 'none'}.", ""]
    if ignored:
        lines += [f"Folders ignored as unfinished: {[os.path.basename(d) for d in ignored]}", ""]
    if ledger is None:
        lines += ["No orchestrator ledger found in the results folder; folders were not cross-checked.", ""]
    else:
        lines += [
            f"Ledger cross-check passed for every folder. Commits recorded: {sorted(set(runs.ledger_commit.astype(str)))}.",
            "",
        ]
        if dirty:
            lines += [f"WARNING: the ledger marks these runs as started from a dirty working tree: {dirty}", ""]
    lines += [
        f"Censored runs (criterion not reached): {n_cens} of {len(runs)}; stopped early (stall) {int(runs.stopped_on_final_lesson.sum())}."
    ]
    if n_cens:
        lines += [
            f"Horizons: tau_2 = {tau['O2']:.0f} iterations, tau_3 = {tau['O3']:.6g} interactions, tau_4 = {tau['O4']:.4f} hours ({tau['O4'] * 3600:.0f} s)."
        ]
        lines += [
            f"Sensitivity horizons (smallest censored run left out): tau_3 = {tau_sens['O3']:.6g}, tau_4 = {tau_sens['O4']:.4f} hours."
        ]
    else:
        lines += ["No censored run: raw values are used for O2 to O4."]
    ratio_med = float(runs.cumsec_over_result_seconds.median())
    lines += [
        "",
        f"The trainer's cumulative_seconds at the last counted iteration over results.csv seconds: median ratio {ratio_med:.4f}"
        f" over {len(runs)} runs (range {runs.cumsec_over_result_seconds.min():.4f} to {runs.cumsec_over_result_seconds.max():.4f}).",
        "O3 and O4 estimates are differences in log restricted value (a log geometric-mean ratio); O3 and O4 are analysed on the log of the capped value.",
        "",
        "## Cells",
        "",
        md_table(
            cells,
            [
                "cell",
                "n",
                "wins_mean",
                "wins_sd",
                "reached",
                "O2_events",
                "O3_events",
                "O4_events",
                "O2_n_at_tau",
                "O3_n_at_tau",
                "O4_n_at_tau",
                "ceiling",
                "O2_km_median",
                "O3_km_median",
                "O4_km_median",
                "population_mean",
                "population_p_vs_0.25",
            ],
        ),
        "",
        "## Confirmatory family (Holm over eight; category from the unadjusted interval and the Holm p)",
        "",
    ]
    fam = contrasts[contrasts.family == "family"]
    lines += [
        md_table(
            fam,
            [
                "outcome",
                "contrast",
                "estimate",
                "se",
                "L",
                "U",
                "p",
                "p_holm",
                "margin",
                "nonzero_detected_holm",
                "interval_beyond_margin",
                "category",
            ],
        ),
        "",
    ]
    lines += ["## Interaction readings", ""]
    for r in fam[fam.contrast == INTER_KEY].itertuples():
        hw = (
            "interval not estimable"
            if np.isnan(r.halfwidth)
            else f"half-width {r.halfwidth:.3f} = {r.halfwidth_over_margin:.2f} x margin {r.margin:.3f}"
        )
        lines.append(f"- {r.outcome}: {r.interaction_reading}; {r.zero_tag}; {hw}.")
    lines += [
        "",
        "## Secondary (no verdicts)",
        "",
        "Schedule main effect and the four simple effects (paired t, unadjusted).",
        "",
    ]
    sec = contrasts[contrasts.family.isin(["secondary", "secondary-simple"])]
    lines += [md_table(sec, ["family", "outcome", "contrast", "estimate", "L", "U", "p"]), ""]
    lines += ["## Equal-updates restricted means (mechanical; a 128-game run has used twice the games)", ""]
    lines += [
        md_table(
            contrasts[contrasts.family == "mechanical-equal-updates"],
            ["outcome", "contrast", "estimate", "L", "U", "p"],
        ),
        "",
    ]
    sens = contrasts[contrasts.family == "sensitivity"]
    if len(sens):
        lines += ["## Sensitivity: tau_3 and tau_4 without the smallest censored run (labelled sensitivity)", ""]
        lines += [md_table(sens, ["outcome", "contrast", "tau", "estimate", "L", "U", "p"]), ""]
    lines += ["## Resampling checks (never replace the registered tests)", ""]
    if len(rs_df):
        lines += [
            f"Run on {n_seeds} seeds with all four cells.",
            "",
            md_table(
                rs_df,
                [
                    "outcome",
                    "contrast",
                    "label",
                    "estimate",
                    "exact_method",
                    "p_exact",
                    "boot_t_L",
                    "boot_t_U",
                    "degenerate",
                ],
            ),
            "",
        ]
    else:
        lines += ["Skipped: fewer than three seeds have all four cells.", ""]
    lines += ["## Log-rank, 128 against 64 within each schedule level", "", md_table(logrank_df), ""]
    lines += ["## Stage-2 criteria (quantities only; the decision is the owner's)", "", md_table(s2df), ""]
    lines += [
        "## Descriptive secondaries by cell",
        "",
        md_table(
            cells,
            [
                "cell",
                "training_games",
                "env_steps",
                "validation_ticks",
                "eval_share",
                "forced_promotions",
                "lessons_reached",
                "lr_per_game",
                "lr_per_interaction",
                "sec_per_iteration",
                "sec_per_env_step",
                "survive_sec_per_iteration",
                "looks_per_million",
                "confirmation_failures",
            ],
        ),
        "",
    ]
    with open(os.path.join(a.out, "summary.md"), "w") as fh:  # write the page
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
