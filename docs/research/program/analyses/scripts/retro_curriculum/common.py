"""Shared loading code for the retrospective curriculum and optimisation analysis (lane F1).

Everything here is read-only over the run folders under results/. It builds three tidy tables:
  * iterations: one row per PPO update (learning rate, entropy, KL, validation statistic, lesson, ...);
  * lessons: one row per lesson a run entered (how long it lasted, how it ended, the rate when it ended);
  * runs: one row per run (arm, seed, batch size, outcome).
Status: retrospective and exploratory. Nothing computed from these tables is a confirmatory result.

Usage: imported by the q*.py scripts; run `python3 -I build_tables.py --results results --out OUT` first.
"""

import csv  # reads promotions.csv and results.csv
import glob  # finds run folders by pattern
import json  # reads learning.json, config.json, summary.json
import os  # path joins and existence checks
import re  # parses seeds out of folder names

import numpy as np  # arrays and the exponential used for the schedule
import pandas as pd  # tables

# The run families used in this lane: folder prefix -> (experiment, arm label). Prefix matching is exact on the part
# before "_s<seed>_<stamp>" so that "d_kl" never swallows "d_both".
FAMILIES = {
    "control": ("6C", "control"),  # the 0.12.1 control run at seed 22, shared by 6A, 6B and 6C
    "batch64": ("6C", "control"),  # the four archived 0.11.1 control runs at seeds 16, 19, 20, 21
    "k_strong": ("6A", "k_strong"),  # constant rate, strong target-KL
    "k_mild": ("6A", "k_mild"),  # constant rate, mild target-KL
    "linear": ("6B", "linear"),  # linear fall over the run
    "cosine": ("6B", "cosine"),  # cosine fall over the run
    "decay_fast": ("6C", "decay_fast"),  # lesson schedule, decay 0.005 per update
    "decay_slow": ("6C", "decay_slow"),  # lesson schedule, decay 0.001 per update
    "d_control": ("6D", "d_control"),  # 6D constant rate, no KL stop
    "d_kl": ("6D", "d_kl"),  # 6D constant rate with target-KL
    "d_sched": ("6D", "d_sched"),  # 6D lesson schedule
    "d_both": ("6D", "d_both"),  # 6D lesson schedule with target-KL
    "f_c64": ("6F", "f_c64"),  # 6F constant rate, 64 games per update
    "f_c128": ("6F", "f_c128"),  # 6F constant rate, 128 games per update
    "f_s64": ("6F", "f_s64"),  # 6F lesson schedule, 64 games per update
    "f_s128": ("6F", "f_s128"),  # 6F lesson schedule, 128 games per update
}

# The three candidate learning-rate floors from the owner's mandate, and a fourth reference level.
FLOORS = (1e-4, 3e-5, 1e-5)

# The lesson order of the curriculum, used to sort tables.
LESSON_ORDER = [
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
]

# The run cap in updates (150 + 3000 in the 6A to 6F design).
RUN_CAP = 3150


def family_of(folder):
    """Return the family prefix of a run folder name such as d_kl_s23_20261213_113135, or None if not in FAMILIES."""
    # Strip the trailing timestamp (date and time) first.
    stem = re.sub(r"_\d{8}_\d{6}$", "", folder)
    # Strip the seed if there is one.
    stem = re.sub(r"_s\d+$", "", stem)
    # Return it only if it is one of the families this lane uses.
    return stem if stem in FAMILIES else None


def seed_of(folder):
    """Return the integer seed in a run folder name, or -1 if the name has none."""
    # Look for the _s<number>_ part.
    m = re.search(r"_s(\d+)_\d{8}_\d{6}$", folder)
    # Convert it, or flag that it is missing.
    return int(m.group(1)) if m else -1


def find_runs(results):
    """List (folder, family) for every complete run folder of the selected families, sorted by name."""
    # Start an empty list that will hold one (folder, family, ppo folder) entry per usable run.
    out = []
    # Go through every PPO learning file in every run folder, in name order so the output is reproducible.
    for path in sorted(glob.glob(os.path.join(results, "*", "runs", "ppo*", "learning.json"))):
        # The run folder is three levels up from learning.json.
        folder = path.split(os.sep)[-4]
        # Work out which run family this folder belongs to.
        fam = family_of(folder)
        # Skip families outside this analysis.
        if fam is None:
            # Move on to the next run folder without recording this one.
            continue
        # A run without a promotion ledger (a calibration run) cannot be used for lessons.
        if not os.path.exists(os.path.join(results, folder, "promotions", "promotions.csv")):
            # Move on to the next run folder without recording this one.
            continue
        # Record the folder name, its family, and the folder that holds learning.json.
        out.append((folder, fam, os.path.dirname(path)))
    # Give the caller the list of usable runs.
    return out


def load_run(results, folder, fam, ppo_dir):
    """Return (iterations DataFrame, lessons DataFrame, run dict) for one run folder."""
    # Look up which experiment and which arm label this family belongs to.
    exp, arm = FAMILIES[fam]
    # Read config.json of the PPO folder and keep its trainer section (the training settings).
    trainer = json.load(open(os.path.join(ppo_dir, "config.json")))["trainer"]
    # Games played per update; this field exists in every run.
    games = trainer["episodes_per_epoch"]
    # Learning-rate schedule name; early runs have none, which means a constant rate.
    schedule = trainer.get("lr_schedule", "constant") or "constant"
    # Per-lesson decay of the rate; zero when the run has no lesson schedule.
    decay = trainer.get("lr_lesson_decay", 0.0) or 0.0
    # Target-KL is the KL limit that stops an update early; it stays None when the run did not use one.
    target_kl = trainer.get("target_kl")
    # Load the per-update records, one dictionary per PPO update.
    rows = json.load(open(os.path.join(ppo_dir, "learning.json")))
    # Build the iteration table from the fields this lane uses.
    it = pd.DataFrame(
        {
            "iteration": [r["iteration"] for r in rows],  # update index from 0
            "lesson": [r["lesson"] for r in rows],  # lesson name
            "stage": [r["stage"] for r in rows],  # lesson index
            "lr": [r.get("extra_learning_rate") for r in rows],  # effective policy rate at this update
            "entropy": [r["entropy"] for r in rows],  # policy entropy in nats
            "ent_norm": [r.get("extra_normalised_entropy") for r in rows],  # entropy divided by its maximum
            "kl": [r.get("extra_kl") for r in rows],  # approximate KL of the update (only with a KL monitor)
            "epochs_done": [r.get("extra_update_epochs") for r in rows],  # optimiser passes completed
            "early_stopped": [r.get("extra_early_stopped") for r in rows],  # True if the KL stop fired
            "policy_loss": [r.get("extra_policy_loss") for r in rows],  # mean policy loss
            "value_loss": [r.get("extra_value_loss") for r in rows],  # mean value loss
            "judged": [r.get("judged") for r in rows],  # the window statistic the promotion rule reads
            "judged_bar": [r.get("judged_bar") for r in rows],  # the bar that statistic must reach
            "win_rate": [r.get("win_rate") for r in rows],  # training win rate this update
        }
    )
    # Archived constant-rate runs did not record the rate; a constant schedule uses the configured rate every update.
    if schedule == "constant":
        # Fill the missing rates with the configured constant rate.
        it["lr"] = it["lr"].fillna(trainer["learning_rate"])
    # Tag every iteration row with the run it came from.
    it["run"] = folder
    # Family prefix of the run.
    it["fam"] = fam
    # Arm label, the experimental condition of the run.
    it["arm"] = arm
    # Seed of the run, read from the folder name.
    it["seed"] = seed_of(folder)
    # The promotion ledger: one row per lesson entered.
    led = pd.read_csv(os.path.join(results, folder, "promotions", "promotions.csv"))
    # Rename the ledger columns to shorter names: how the lesson ended, how many updates it lasted, where it began.
    led = led.rename(columns={"exit": "exit_kind", "iterations": "length", "entered": "entry"})
    # Tag every lesson row with the same identity columns.
    led["run"] = folder
    # Family prefix of the run.
    led["fam"] = fam
    # Arm label of the run.
    led["arm"] = arm
    # Seed of the run.
    led["seed"] = seed_of(folder)
    # Position of the lesson in the run (0 first).
    led["order"] = range(len(led))
    # Forced means the patience rule ended the lesson; earned means merit; censored means the run ended there.
    led["forced"] = led["exit_kind"].eq("patience")
    # True when merit ended the lesson (the run earned its promotion).
    led["earned"] = led["exit_kind"].eq("merit")
    # True when the run ended while still in this lesson.
    led["censored"] = led["exit_kind"].eq("still there")
    # Learning-rate summaries per lesson computed from the iteration table.
    stats = []
    # Walk the lessons in ledger order.
    for _, row in led.iterrows():
        # The updates of this lesson are those from its entry for `length` updates.
        sub = it[(it["iteration"] >= row["entry"]) & (it["iteration"] < row["entry"] + row["length"])]
        # Record the rate at the last update, the lowest rate, and the sum of rates (total step exposure).
        stats.append(
            {
                "lr_last": sub["lr"].iloc[-1] if len(sub) else np.nan,
                "lr_min": sub["lr"].min() if len(sub) else np.nan,
                "lr_sum": sub["lr"].sum() if len(sub) else np.nan,
                "n_rows": len(sub),
            }
        )
    # Add the four summary columns beside the ledger columns, row for row.
    led = pd.concat([led.reset_index(drop=True), pd.DataFrame(stats)], axis=1)
    # Run-level outcome from the results table (one row, variant ppo).
    res = pd.read_csv(os.path.join(results, folder, "results.csv")).iloc[0]
    # Collect one run-level summary as a dictionary.
    run = {
        "run": folder,
        "exp": exp,
        "fam": fam,
        "arm": arm,
        "seed": seed_of(folder),
        "games_per_update": games,
        "schedule": schedule,
        "decay": decay,
        "target_kl": target_kl,
        "iterations": int(res["iterations"]),
        "reached": bool(res["reached_criterion"]),
        "iters_to_crit": res["iterations_to_criterion"],
        "solo_wins": float(res["tournament_win_rate"]) * 75,
        "n_forced": int(led["forced"].sum()),
        "n_earned": int(led["earned"].sum()),
    }
    # Return the iteration table, the lesson table and the run summary of this run.
    return it, led, run


def load_all(results):
    """Load every selected run; return the three concatenated DataFrames."""
    # Three lists, one per table, that will collect one piece per run.
    its, leds, runs = [], [], []
    # Go through every usable run folder.
    for folder, fam, ppo_dir in find_runs(results):
        # Load the three tables of this run.
        it, led, run = load_run(results, folder, fam, ppo_dir)
        # Store this run's iteration table.
        its.append(it)
        # Store this run's lesson table.
        leds.append(led)
        # Store this run's summary dictionary.
        runs.append(run)
    # Stack and return.
    return pd.concat(its, ignore_index=True), pd.concat(leds, ignore_index=True), pd.DataFrame(runs)


def read_tables(out):
    """Read back the three tables written by build_tables.py from the output folder."""
    # The iterations table is large, so it is stored as CSV and read with the dtypes pandas infers.
    it = pd.read_csv(os.path.join(out, "iterations.csv"), low_memory=False)
    # The lessons and runs tables are small.
    led = pd.read_csv(os.path.join(out, "lessons.csv"), low_memory=False)
    # The runs table is also small.
    runs = pd.read_csv(os.path.join(out, "runs.csv"))
    # Give the three tables to the caller.
    return it, led, runs


def write_csv(df, path):
    """Write a DataFrame to CSV without the index, rounding floats to six significant places."""
    # Write without the index column and keep six significant digits so the files stay small.
    df.to_csv(path, index=False, float_format="%.6g")


def count_rows(path):
    """Return the number of data rows of a CSV file (used for sanity messages)."""
    # Read it with the csv module so no parsing assumptions leak in.
    with open(path) as fh:
        # Subtract one for the header row.
        return sum(1 for _ in csv.reader(fh)) - 1
