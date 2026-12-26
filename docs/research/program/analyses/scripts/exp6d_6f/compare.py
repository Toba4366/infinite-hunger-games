"""Retrospective comparison of experiment 6D and experiment 6F stage 1, read from the run folders.

Usage: python3 -I compare.py <results_dir> <output_dir>

It reads every 6D run (d_*) and every 6F stage 1 run (f_*), builds one table with one row per run, and writes
that table plus a summary of each cell. Everything here is descriptive and retrospective: nothing is pooled and
no hypothesis is tested with a registered error rate.
"""

import csv  # Writes the per-run table to disk.
import glob  # Finds run folders by name pattern.
import json  # Reads summary.json, config.json and learning.json.
import math  # Square roots and exponentials.
import random  # A seeded generator for the bootstrap.
import statistics as st  # Means and standard deviations.
import sys  # Reads the two command-line arguments.
from pathlib import Path  # Path handling that works with spaces in folder names.

# The eight cells: (cell name, folder prefix, experiment label, games per update, schedule on, target-KL on).
# The eight cells: name, folder prefix, experiment, games per update, schedule on, target-KL on.
CELLS = [
    ("d_control", "d_control_s", "6D", 64, False, False),
    ("d_sched", "d_sched_s", "6D", 64, True, False),
    ("d_kl", "d_kl_s", "6D", 64, False, True),
    ("d_both", "d_both_s", "6D", 64, True, True),
    ("f_c64", "f_c64_s", "6F", 64, False, False),
    ("f_s64", "f_s64_s", "6F", 64, True, False),
    ("f_c128", "f_c128_s", "6F", 128, False, False),
    ("f_s128", "f_s128_s", "6F", 128, True, False),
]
# The tournament has 75 games, so a win rate times 75 is the count of solo wins.
# The tournament has 75 games, so win rate times 75 is a win count.
GAMES = 75


def champion_iteration(records):
    """Find the iteration the trainer kept as champion: the first record with the highest (stage, val wins, val score)."""
    best_key = None  # The best key seen so far.
    best_index = None  # The position of the record that holds it.
    for i, r in enumerate(records):  # Walk the records in training order.
        # The same lexicographic key as hunger_games/training/common.py champion_key.
        # The same lexicographic key as champion_key in hunger_games/training/common.py.
        key = (int(r["stage"]), float(r["val_win_rate"]), float(r["val_score"]))
        if best_key is None or key > best_key:  # A strictly greater key replaces the champion, as in the trainer.
            best_key, best_index = key, i  # Remember it.
    return best_index, best_key  # Position (0-based iteration) and key.


def lesson_rate_trace(records, promo_iterations, decay):
    """The learning rate the lesson schedule gives at each iteration, from the promotion iterations (1e-3 base)."""
    rates = []  # One rate per record.
    for r in records:  # Walk the records.
        it = r["iteration"]  # The iteration number.
        # The last promotion at or before this iteration (the first lesson starts at 0).
        # The last promotion at or before this iteration (the first lesson starts at 0).
        start = max(p for p in promo_iterations if p <= it)
        rates.append(1e-3 * math.exp(-decay * (it - start)))  # Decay since that promotion.
    # The rate for every iteration.
    return rates


def read_run(folder, cell, label, batch, sched, kl):
    """Build one table row from one run folder."""
    folder = Path(folder)  # A Path object.
    summary = json.loads((folder / "summary.json").read_text())["table"][0]  # The run's one summary row.
    config = json.loads((folder / "config.json").read_text())  # The run's configuration.
    settings = config["variants"][0]["settings"]  # The PPO settings.
    learn_path = sorted(glob.glob(str(folder / "runs" / "*" / "learning.json")))[-1]  # The full learning record.
    records = json.loads(Path(learn_path).read_text())  # One record per iteration.
    # The promotions table: one row per lesson, with how it ended.
    # Read the promotions table, one row per lesson.
    with open(folder / "promotions" / "promotions.csv") as fh:
        promos = list(csv.DictReader(fh))
    exits = [p["exit"] for p in promos]  # merit, patience (forced), or still there.
    forced = sum(1 for e in exits if e not in ("merit", "still there"))  # Forced promotions.
    promo_iterations = [int(p["entered"]) for p in promos]  # The iteration each lesson started at.
    ci, ckey = champion_iteration(records)  # The champion.
    n = len(records)  # Iterations trained.
    if "extra_learning_rate" in records[0]:  # 6F records carry the rate that was used (0.12.3).
        # 6F records carry the rate that was actually used.
        rates = [r["extra_learning_rate"] for r in records]
    else:  # 6D (0.12.2) did not record it: rebuild it from the schedule.
        # 6D did not record it, so rebuild it from the schedule formula (or 1e-3 for a constant rate).
        rates = lesson_rate_trace(records, promo_iterations, settings["lr_lesson_decay"]) if sched else [1e-3] * n
    # Environment interactions (game ticks) are recorded only from 0.12.3.
    # Environment interactions (game ticks) are recorded only from version 0.12.3.
    ticks = sum(r.get("extra_game_ticks", 0) or 0 for r in records) if "extra_game_ticks" in records[0] else None
    games_per_update = settings["episodes_per_epoch"]  # 64 or 128.
    # One table row per run: identifiers, configuration, outcomes, curriculum progress, champion, learning rate.
    return {
        "cell": cell,
        "experiment": label,
        "seed": config["comparison"]["seed"],
        "version": config["code"]["describe"],
        "batch": games_per_update,
        "sched": int(sched),
        "target_kl": settings["target_kl"] if settings["target_kl"] is not None else 0,
        "lr": settings["learning_rate"],
        "decay": settings["lr_lesson_decay"],
        "wins": round(summary["tournament_win_rate"] * GAMES),
        "reached": int(bool(summary["reached_criterion"])),
        "iters_to_criterion": summary["iterations_to_criterion"] if summary["reached_criterion"] else "",
        "iters_trained": n,
        "stalled": int(summary["stopped_on_final_lesson"] is not None),
        "games_trained": n * games_per_update,
        "ticks_trained": ticks if ticks is not None else "",
        "lessons_reached": len(promos),
        "forced_promotions": forced,
        "champion_iter": ci,
        "champion_stage": ckey[0],
        "champion_val_wins": round(ckey[1] * 6),
        "iters_after_champion": n - 1 - ci,
        "mean_lr": sum(rates) / n,
        "lr_at_champion": rates[ci],
        "lr_exposure": sum(rates),  # Sum of the learning rate over every iteration trained.
    }


def mean_sd(values):
    """Mean and sample standard deviation (SD is 0 for fewer than two values)."""
    # Mean and SD, with SD 0 when there is one value.
    return st.mean(values), (st.stdev(values) if len(values) > 1 else 0.0)


def welch(a, b):
    """Difference of means a - b, its standard error, and a 95 percent interval (normal approximation, 1.96)."""
    d = st.mean(a) - st.mean(b)  # The difference.
    se = math.sqrt(st.variance(a) / len(a) + st.variance(b) / len(b))  # Standard error of the difference.
    # Return the difference, its standard error and the interval ends.
    return d, se, d - 1.96 * se, d + 1.96 * se


def ranks(values):
    """Average ranks (1 is smallest); tied values share the mean of their positions."""
    order = sorted(range(len(values)), key=lambda i: values[i])  # Indices from smallest to largest value.
    out = [0.0] * len(values)  # The ranks to fill in.
    i = 0  # Start of the current run of ties.
    while i < len(order):  # Walk the sorted order.
        j = i  # End of the run of ties.
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:  # Extend while values tie.
            # Extend the run of ties by one.
            j += 1
        for k in range(i, j + 1):  # Give every tied value the average rank.
            # Each tied value gets the average rank.
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1  # Move to the next run.
    # Hand the ranks back.
    return out


def spearman(x, y):
    """Spearman rank correlation: the Pearson correlation of the ranks."""
    rx, ry = ranks(x), ranks(y)  # Rank both variables.
    mx, my = st.mean(rx), st.mean(ry)  # Their means.
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))  # Covariance numerator.
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))  # Scale.
    return num / den if den > 0 else float("nan")  # The correlation (undefined if one variable is constant).


def main():
    """Read every run, write the per-run table and print the summaries the comparison page quotes."""
    results, out = Path(sys.argv[1]), Path(sys.argv[2])  # The two arguments.
    out.mkdir(parents=True, exist_ok=True)  # Make the output folder.
    rows = []  # All run rows.
    for cell, prefix, label, batch, sched, kl in CELLS:  # Each cell in turn.
        for folder in sorted(glob.glob(str(results / (prefix + "*_*")))):  # Each seed's folder.
            if Path(folder).is_dir():  # Skip the .log files that share the prefix.
                rows.append(read_run(folder, cell, label, batch, sched, kl))  # Add the run.
    with open(out / "runs.csv", "w", newline="") as fh:  # Write the per-run table.
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))  # Columns from the first row.
        w.writeheader()  # Header line.
        w.writerows(rows)  # Data lines.
    by_cell = {c[0]: [r for r in rows if r["cell"] == c[0]] for c in CELLS}  # Rows grouped by cell.
    print("## Per cell (n, wins mean/SD, reached, iterations trained mean, lessons, forced, champion iter, after)")
    for cell, rs in by_cell.items():  # One line per cell.
        m, s = mean_sd([r["wins"] for r in rs])  # Wins mean and SD.
        # The per-run quantities averaged in the per-cell summary.
        keys = ("iters_trained", "games_trained", "lessons_reached", "forced_promotions", "champion_iter")
        means = {k: st.mean(r[k] for r in rs) for k in keys}  # Cell means.
        after = st.mean(r["iters_after_champion"] for r in rs)  # Iterations after the champion.
        # One line per cell: wins, criterion counts, training amounts, champion and learning rate.
        print(
            f"{cell}: n={len(rs)} wins {m:.2f} (SD {s:.2f}) reached {sum(r['reached'] for r in rs)} "
            f"stalled {sum(r['stalled'] for r in rs)} "
            + " ".join(f"{k}={v:.1f}" for k, v in means.items())
            + f" after_champ={after:.1f} mean_lr={st.mean(r['mean_lr'] for r in rs):.2e} "
            f"champ_stage={st.mean(r['champion_stage'] for r in rs):.2f} "
            f"champ_val_wins={st.mean(r['champion_val_wins'] for r in rs):.2f}"
        )
    print("\n## Counts of runs meeting the criterion")
    sched_runs = [r for r in rows if r["sched"]]  # Every schedule run in both experiments.
    plain_runs = [r for r in rows if not r["sched"]]  # Every run without the schedule.
    # How many runs met the criterion, over both experiments.
    print(f"schedule: {sum(r['reached'] for r in sched_runs)} of {len(sched_runs)}")
    print(f"no schedule: {sum(r['reached'] for r in plain_runs)} of {len(plain_runs)}")
    for label in ("6D", "6F"):  # Split by experiment.
        s_ = [r for r in sched_runs if r["experiment"] == label]
        p_ = [r for r in plain_runs if r["experiment"] == label]
        # The same counts split by experiment.
        print(
            f"{label}: schedule {sum(r['reached'] for r in s_)}/{len(s_)}, none {sum(r['reached'] for r in p_)}/{len(p_)}"
        )
    print("\n## Matched cells (64 games, no target-KL), seed-level wins")
    for cell in ("d_control", "f_c64", "d_sched", "f_s64"):  # The four matched cells.
        # Seed-level wins, criterion flag, for the four matched cells.
        print(cell, [(r["seed"], r["wins"], r["reached"]) for r in by_cell[cell]])
    print("\n## Effects (wins), Welch normal 95 percent intervals")
    # Schedule effect in 6D (matched cells) and in 6F (S64 minus C64).
    w6d = welch([r["wins"] for r in by_cell["d_sched"]], [r["wins"] for r in by_cell["d_control"]])
    w6f = welch([r["wins"] for r in by_cell["f_s64"]], [r["wins"] for r in by_cell["f_c64"]])
    print("6D schedule-control (64, no KL): {:.2f} se {:.2f} [{:.2f}, {:.2f}]".format(*w6d))
    print("6F S64-C64: {:.2f} se {:.2f} [{:.2f}, {:.2f}]".format(*w6f))
    dd = w6d[0] - w6f[0]  # Difference of the two experiments' effects.
    sed = math.sqrt(w6d[1] ** 2 + w6f[1] ** 2)  # Its standard error.
    # The two experiments' effects differ by this much, with its standard error.
    print(
        f"difference of effects {dd:.2f} se {sed:.2f} [{dd - 1.96 * sed:.2f}, {dd + 1.96 * sed:.2f}] z {dd / sed:.2f}"
    )
    # Pooled SD of the four matched cells, for the sampling spread of a new 8 v 8 experiment.
    # Standard deviation of each matched cell.
    sds = [mean_sd([r["wins"] for r in by_cell[c]])[1] for c in ("d_control", "f_c64", "d_sched", "f_s64")]
    # Their pooled value (root mean square).
    pooled = math.sqrt(sum(s * s for s in sds) / 4)
    se_new = pooled * math.sqrt(2 / 8)  # Standard error of an 8 v 8 difference.
    # What an 8 v 8 comparison with this spread typically varies by.
    print(f"SDs of matched cells {[round(s, 2) for s in sds]}, pooled {pooled:.2f}, 8v8 SE {se_new:.2f}")
    # Probability a new 8 v 8 difference is at most 0.75 if the true effect is 6D's estimate (normal approximation).
    # Standardised distance of 6F's estimate below 6D's under the normal approximation.
    z = (w6f[0] - w6d[0]) / se_new
    # Normal tail probability of a 6F-sized or smaller estimate if 6D's estimate were the truth.
    print(
        f"if true effect = 6D estimate: P(8v8 difference <= {w6f[0]:.2f}) approx {0.5 * (1 + math.erf(z / math.sqrt(2))):.3f}"
    )
    # Bootstrap of the difference of effects: resample runs within each of the four matched cells.
    rng = random.Random(20261225)  # A fixed seed so the numbers repeat.
    # Wins of each matched cell, for resampling.
    cells4 = {c: [r["wins"] for r in by_cell[c]] for c in ("d_control", "d_sched", "f_c64", "f_s64")}
    boots = []  # The resampled differences of effects.
    for _ in range(20000):  # 20,000 resamples.
        m = {c: st.mean(rng.choices(v, k=len(v))) for c, v in cells4.items()}  # Resampled cell means.
        # One resampled difference of effects.
        boots.append((m["d_sched"] - m["d_control"]) - (m["f_s64"] - m["f_c64"]))
    boots.sort()  # Sort for percentiles.
    # The 2.5th and 97.5th percentiles of 20,000 resamples.
    print(f"bootstrap difference of effects 95%: [{boots[500]:.2f}, {boots[19500]:.2f}]")
    print("\n## Within-cell association of wins with iterations trained, controls only (Spearman-free: group means)")
    for cell in ("d_control", "f_c64", "d_kl", "f_c128"):  # The cells that have censored runs.
        # The wins of runs that met and did not meet the criterion within each non-schedule cell.
        rs = by_cell[cell]
        met = [r["wins"] for r in rs if r["reached"]]  # Wins of runs that reached the criterion.
        cen = [r["wins"] for r in rs if not r["reached"]]  # Wins of censored runs.
        # Print the two group means.
        print(
            f"{cell}: reached n={len(met)} mean {st.mean(met) if met else float('nan'):.2f}; "
            f"censored n={len(cen)} mean {st.mean(cen) if cen else float('nan'):.2f}"
        )
    print("\n## Schedule runs: wins against iterations trained (stop at criterion)")
    # Wins, iterations trained and champion iteration of each schedule run.
    for cell in ("d_sched", "f_s64", "d_both", "f_s128"):
        # One line per cell.
        print(cell, [(r["seed"], r["wins"], r["iters_trained"], r["champion_iter"]) for r in by_cell[cell]])

    print("\n## Extra per-cell means: learning rate at champion, ticks, iterations to criterion (reached runs)")
    for cell, rs in by_cell.items():  # One line per cell.
        tk = [r["ticks_trained"] for r in rs if r["ticks_trained"] != ""]  # Interactions, 6F only.
        itc = [r["iters_to_criterion"] for r in rs if r["iters_to_criterion"] != ""]  # Reached runs.
        # One line per cell: rate at the champion, interactions, iterations and games to the criterion.
        print(
            f"{cell}: lr_at_champion={st.mean(r['lr_at_champion'] for r in rs):.2e} "
            f"ticks_trained={st.mean(tk) if tk else float('nan'):.3e} "
            f"iters_to_criterion mean over reached={st.mean(itc) if itc else float('nan'):.0f} (n={len(itc)}) "
            f"games_at_criterion={st.mean(itc) * rs[0]['batch'] if itc else float('nan'):.0f}"
        )
    print("\n## Runs without the schedule: seed, wins, reached, iterations, stalled, champion stage, lessons, forced")
    for cell in ("d_control", "f_c64", "d_kl", "f_c128"):  # The four non-schedule cells.
        # Every non-schedule run with the facts that bear on stopping and curriculum progress.
        for r in by_cell[cell]:
            # One line per run.
            print(
                cell,
                r["seed"],
                r["wins"],
                r["reached"],
                r["iters_trained"],
                r["stalled"],
                r["champion_stage"],
                r["lessons_reached"],
                r["forced_promotions"],
            )
    print("\n## Spearman correlations of wins (retrospective associations, not causal)")
    # Two groups, pooled descriptively across experiments (never tested as one sample).
    for name, sel in (
        ("no schedule, 64 games (d_control, f_c64)", ("d_control", "f_c64")),
        ("schedule, 64 games (d_sched, f_s64)", ("d_sched", "f_s64")),
    ):
        rs = [r for c in sel for r in by_cell[c]]  # The pooled runs of those cells (descriptive only).
        w = [r["wins"] for r in rs]  # Wins.
        # Print three rank correlations.
        print(
            name,
            "n =",
            len(rs),
            f"wins~iters_trained {spearman(w, [r['iters_trained'] for r in rs]):.2f}",
            f"wins~champion_stage {spearman(w, [r['champion_stage'] for r in rs]):.2f}",
            f"wins~iters_after_champion {spearman(w, [r['iters_after_champion'] for r in rs]):.2f}",
        )

    # Group runs by champion stage and by criterion status.
    print(
        "\n## Configuration differences between matched 6D and 6F cells (every run against the first run of its cell)"
    )
    for a, b in (("d_control", "f_c64"), ("d_sched", "f_s64")):  # The two matched pairs.
        folders = {}  # One config per run, keyed by cell and seed.
        # Load the config of each run in both cells of the pair.
        for cell in (a, b):
            # Each seed's folder.
            for folder in sorted(glob.glob(str(results / (cell + "_s*_*")))):
                # Skip the .log files that share the prefix.
                if Path(folder).is_dir():
                    # Store the parsed config.
                    folders[(cell, folder)] = json.loads((Path(folder) / "config.json").read_text())

        # A helper that keeps only the parts of a config that define the experiment.
        def pick(cfg):
            """The parts of a config that define the experiment, without the seed, paths or timestamps."""
            v = cfg["variants"][0]  # The one variant.
            base = {k: x for k, x in cfg["base_config"].items() if k != "seed"}  # Game settings without the seed.
            # Comparison settings without the seed, paths or name.
            comp = {k: x for k, x in cfg["comparison"].items() if k not in ("seed", "results_dir", "name")}
            # The parts, collected in one dictionary.
            return {
                "base": base,
                "comp": comp,
                "settings": v["settings"],
                "over": v["config_overrides"],
                "curriculum": v["curriculum"],
                "method": v["method"],
            }

        ref = pick(next(iter(folders.values())))  # The reference config: the first run.
        diffs = set()  # Names of the fields that differ anywhere.
        # Compare every run against the reference run.
        for cfg in folders.values():
            # The run's defining parts.
            got = pick(cfg)
            # Check each part.
            for part in ref:
                # A dictionary part: list the keys whose values differ.
                if isinstance(ref[part], dict):
                    # Collect the differing field names.
                    diffs.update(f"{part}.{k}" for k in ref[part] if ref[part][k] != got[part].get(k))
                # A non-dictionary part that differs.
                elif ref[part] != got[part]:
                    # Record the part name.
                    diffs.add(part)
        # Report the pair, listing differences or none.
        print(f"{a} and {b}: fields that differ in any run: {sorted(diffs) if diffs else 'none'}")
    print("\n## Same arm across experiments (wins), Welch normal 95 percent")
    # Same arm in the two experiments.
    for a, b in (("d_sched", "f_s64"), ("d_control", "f_c64")):
        # Print the difference of means, its standard error and interval.
        print(
            a,
            "-",
            b,
            "{:.2f} se {:.2f} [{:.2f}, {:.2f}]".format(
                *welch([r["wins"] for r in by_cell[a]], [r["wins"] for r in by_cell[b]])
            ),
        )
    print("\n## Non-schedule 64-game runs: wins by champion stage and by criterion status")
    ns = [r for c in ("d_control", "f_c64") for r in by_cell[c]]  # Both controls pooled, descriptive only.
    # Champions from stage 8 (beat 23) and stage 9 (generalise).
    for stage in (8, 9):
        # Wins of those runs.
        w = [r["wins"] for r in ns if r["champion_stage"] == stage]
        # Print count, mean and sorted values.
        print(f"champion stage {stage}: n={len(w)} mean wins {st.mean(w):.2f} {sorted(w)}")
    # Runs that met the criterion (1) and those that did not (0).
    for flag in (1, 0):
        # Their wins.
        w = [r["wins"] for r in ns if r["reached"] == flag]
        # Print count, mean and sorted values.
        print(f"reached={flag}: n={len(w)} mean wins {st.mean(w):.2f} {sorted(w)}")

    print("\n## Learning-rate exposure: sum of the rate over all iterations (cell mean), and mean rate")
    for cell, rs in by_cell.items():  # One line per cell.
        # Print the cell mean of the rate sum and the mean rate.
        print(
            f"{cell}: exposure {st.mean(r['lr_exposure'] for r in rs):.3f} mean rate {st.mean(r['mean_lr'] for r in rs):.2e}"
        )
    print("\n## Games of each kind, matched cells (training games per run mean) and ticks per training game (6F)")
    # The four matched cells.
    for cell in ("d_control", "f_c64", "d_sched", "f_s64"):
        # The cell's runs.
        rs = by_cell[cell]
        # Ticks per training game, where ticks were recorded.
        tk = [r["ticks_trained"] / r["games_trained"] for r in rs if r["ticks_trained"] != ""]
        # Print mean games and ticks per game.
        print(
            f"{cell}: games {st.mean(r['games_trained'] for r in rs):.0f} ticks/game {st.mean(tk) if tk else float('nan'):.1f}"
        )

    print("\n## Paired (blocked by seed) schedule effects at 64 games, no target-KL")
    # Pair runs by position: seeds 23-30 in 6D, 39-46 in 6F, in the same order in each cell.
    pe = {}  # Mean, standard error and degrees of freedom per experiment.
    for lab, sc, cc in (("6D", "d_sched", "d_control"), ("6F", "f_s64", "f_c64")):
        # Per-seed differences, schedule minus control, matched on the seed's position in the block.
        dif = [a["wins"] - b["wins"] for a, b in zip(by_cell[sc], by_cell[cc], strict=True)]
        m, sd = mean_sd(dif)  # Their mean and SD.
        se = sd / math.sqrt(len(dif))  # Standard error of the mean difference.
        pe[lab] = (m, se)  # Keep for the difference of effects.
        print(f"{lab}: mean {m:.2f} se {se:.2f} t(7) 95% [{m - 2.365 * se:.2f}, {m + 2.365 * se:.2f}]")
    dd2 = pe["6D"][0] - pe["6F"][0]  # Difference of the two paired effects.
    se2 = math.sqrt(pe["6D"][1] ** 2 + pe["6F"][1] ** 2)  # Independent experiments, so variances add.
    # Welch-Satterthwaite degrees of freedom, then the exact t quantile is replaced by the normal 1.96 and by 2.145 (df 14).
    print(
        f"difference of paired effects {dd2:.2f} se {se2:.2f} normal [{dd2 - 1.96 * se2:.2f}, {dd2 + 1.96 * se2:.2f}] "
        f"t(14) [{dd2 - 2.145 * se2:.2f}, {dd2 + 2.145 * se2:.2f}] z {dd2 / se2:.2f}"
    )
    # Chance of an estimate this low or lower if the true effect were 6D's, using the paired standard error.
    zz = (pe["6F"][0] - pe["6D"][0]) / se2
    print(f"z of 6F below 6D {zz:.2f}; one-sided normal tail {0.5 * (1 + math.erf(zz / math.sqrt(2))):.3f}")
    print("\n## Controls (64 games) that reached the final lesson (champion stage 9): wins by criterion")
    fl = [r for r in ns if r["champion_stage"] == 9]  # Runs that entered the final lesson.
    for flag in (1, 0):
        w = [r["wins"] for r in fl if r["reached"] == flag]
        print(f"reached={flag}: n={len(w)} mean {st.mean(w):.2f} {sorted(w)}")
    print("\n## Champion validation wins (of 6 games) by cell, mean; and binomial SD of 75-game wins at the cell rate")
    for cell, rs in by_cell.items():
        p_ = st.mean(r["wins"] for r in rs) / GAMES  # Cell win rate.
        print(
            f"{cell}: champion val wins {st.mean(r['champion_val_wins'] for r in rs):.2f}/6 binomial SD {math.sqrt(GAMES * p_ * (1 - p_)):.2f}"
        )


main()  # Run it.
