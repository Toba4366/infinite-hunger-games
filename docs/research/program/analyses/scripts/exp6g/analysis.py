"""Experiment 6G, stage 1: the U2g decomposition of the S64-to-S128g gap, plus the reference-rerun gate.

Written from designs/EXP6G_MECHANISM_DESIGN.md (sections 4 to 8) before any 6G run existed. Everything here is
exploratory screening: it produces screening labels, not verdicts. The 6F modules are loaded, not copied, so how a run
is read, the capping rule, the t test, Holm, the category labels and the resampling checks are the 6F ones.

Run folders in --results (the 6G manifest is to be written to match these names):
  h_u2g_s<39..46>       U2g: two updates of 64 games per judged iteration, decay 0.010 (new)
  h_ref64_s<4 seeds>    S64 rerun, h_ref128_s<4 seeds>: S128 rerun, h_ref128g_s<4 seeds>: S128g rerun
Stored 6F controls: --stored-results holds the f_s64_*, f_s128_* and g_s128g_* run folders, --stored-runs is the 6F
stage 2 analysis's runs.csv (outcomes with the registered sleep correction already applied).

Contrasts (stage 1 family: two tests on O3, Holm over two). Positive estimates favour the FIRST-named arm:
  A: U2g against S128g. The O3 estimate is g = log(S128g / U2g).
  B: S64 against U2g. The O3 estimate is j = log(U2g / S64).

--heavy-work is a CSV with the header cell,start,end: one row per overlap of logged heavy work with a cell, the cell
named as above and both times in ISO form (2026-12-27T14:05:00). A header with no rows means nothing overlapped.

SCOPE: stage 1 only. A separate stage 2 script is written and frozen, with its own review, before stage 2 launches
(lead decision, 2026-12-26).

STOPPING EVENTS (design section "Scientific cap and stopping events"). The scientific cap is CAP_INTERACTIONS learner
decisions of training games, read from each new run's config.json as comparison.max_interactions. Categories:
  scientific censoring   a finished run without the criterion or a stall, its learning rows summing to the cap or more
                         and its verdict.json marked "capped" by the runner; a mark and a sum that disagree refuse
  algorithmic stop       a finished run the stall rule ended (verdict.json "stalled" is set); not censoring
  thermal interruption   a ledger attempt thermal_suspended or thermal_terminated; a resumed run counts as complete only
                         when CHECKPOINT_RESUME_VALIDATED is True. It is: the resumed-equals-uninterrupted validation was
                         completed, independently reviewed and merged in 6e85972, before any freeze or result
  operational            a ledger attempt "stalled" (the safety stop or a silent log), "interrupted" (the
                         orchestrator died) or "failed" with a negative exit code (killed by a signal)
  implementation         a ledger attempt "failed" (any other), "refused" or "blocked"
A run that did not reach the criterion (censored or stalled) enters O2 to O4 at tau with no event (the 6F stage 2 rule).
A finished run below the cap with neither the criterion nor a stall, or a finished folder without results.csv or
learning rows, makes the script refuse.

LEDGER FORMAT read (experiments/orchestrate.py writes it): {"cells": {NAME: {"classification": str, "command": [str],
"folder": str, "dirty": bool, "history": [{"classification": str, "exit_code": int, "error": str, "seconds": float,
"thermal": {...}}]}}}, NAME as the run prefix plus _s<seed>. "busy" entries are not attempts. An entry classified
"interrupted" has no history item of its own, and the next launch overwrites that state, so every attempt counted in
"attempts" that has no history item is an interruption; a current "interrupted" state counts once. The safety stop in
hours is the ledger's budget.max_hours_per_cell, never a constant here. The ledger is required. An operational or implementation
failure is retried once from scratch (no --resume in the command), in its own time-stamped folder. The retry may itself be
thermally suspended and resumed: then --resume must name the folder of the ledger's newest "fresh_restarts" record
(its "new_folder"), that record's "attempt" must come after the last failure (history items carry "attempt"), and
it must be the finished folder. A cell with two or
more such attempts and no finished folder is MISSING; with fewer, a retry is owed and the script refuses.

MISSING OUTCOMES. Contrasts use complete pairs. Every missing cell and every interruption is listed, per arm. A contrast
with more than MAX_MISSING_PAIRS of 8 pairs missing is "inconclusive: missingness", and c is not read. Two bounds impute
each missing U2g O3: "slow" (tau, no event) and "fast" (the smallest O3 of any stored control run, a plausible bound
and not a logical one). The reading rule and the U2g-stale trigger are computed under each bound too, and marked
"depends on missing data" when the label or the launch decision differs between the bounds. A missing
reference rerun means the determinism gate cannot pass, so the script refuses (no gate, no drift ratio).

DECISIONS (lead, 2026-12-26), on points the design leaves open:
  1. Run prefixes h_u2g, h_ref64, h_ref128, h_ref128g and the ledger name exp6g_stage1.ledger.json.
  2. "Learning rows" in the determinism gate exclude the clock, memory and extra_diag_* columns.
  3. Descriptive outcomes take their 6F label from the unadjusted p, and the output says so.
  4. The heavy-work log format is the CSV above.
  5. An overlapped U2g cell drops its seed; an overlapped reference cell only leaves the drift ratio.
  6. The reading rule's bootstrap uses the 6F size and seed; draws with g_bar + j_bar <= 0 are counted and left out.
  7. There are no phase labels, so there is no by-phase table.
  Also: a positive estimate of contrast B favours S64; tau_2 applies to updates; --stored-runs is the one 6F stage 2
  runs.csv, whose SHA-256 must equal STORED_RUNS_SHA256 (set at the freeze).

The script refuses, writing nothing, on a reference rerun that does not reproduce its stored run, a missing or extra
or unexplained cell, an unverified sleep-correction table, or a category label the rules do not define.

The five time and efficiency quantities of design section 5.3 are written to efficiency.csv (quantity 2, the
uninstrumented throughput, comes from the timing benchmark, not from this script).

Usage:
  python3 -I analysis.py --results DIR --stored-results DIR --stored-runs FILE --ref-seeds 43 40 45 41
        --corrections FILE [--verified CELL ...] --heavy-work FILE --out DIR [--require-ledger]
  (--require-ledger also refuses a run the ledger does not record as made from a clean tree)
"""

import argparse  # reads the command-line options
import ast  # turns a stored list written as text back into a list
import csv  # reads the correction and heavy-work tables
import hashlib  # fingerprints a champion genome
import importlib.util  # loads the 6F modules from their file paths
import json  # reads learning rows, configs and ledgers
import math  # ceil, for the fallback step count
import os  # file and folder paths
import re  # recognises run-folder names
from datetime import datetime  # checks the heavy-work log's times
from pathlib import Path  # builds file paths

import numpy as np  # arrays and the random generator
import pandas as pd  # the run tables

HERE = Path(__file__).resolve().parent  # the folder holding this script


def load_module(path: Path, name: str):
    """Import a Python file from its path as a module, without running a main()."""
    spec = importlib.util.spec_from_file_location(name, path)  # where the file lives
    module = importlib.util.module_from_spec(spec)  # an empty module object
    spec.loader.exec_module(module)  # run its top level: imports, constants, function definitions
    return module  # ready to use


S2 = load_module(HERE.parent / "exp6f_stage2" / "analysis.py", "exp6f_stage2_for_6g")  # frozen stage 2 analysis
F = S2.F  # the frozen stage 1 analysis, as stage 2 loaded it

SEEDS = S2.SEEDS  # 39 to 46, the eight blocks
# DECISION (lead, 2026-12-26): these prefixes and the ledger name are accepted; the manifest is written to match.
NEW_ARMS = {"u2g": "h_u2g", "ref64": "h_ref64", "ref128": "h_ref128", "ref128g": "h_ref128g"}  # 6G folder prefixes
LEDGER_NAME = "exp6g_stage1.ledger.json"  # the orchestrator's ledger for stage 1
# SHA-256 of the 6F stage 2 runs.csv (results/exp6f_stage2_analysis/runs.csv, written 2026-12-26 by the frozen 6F
# stage 2 analysis), set at the 6G stage 1 freeze on 2026-12-28; any other file is refused.
STORED_RUNS_SHA256 = "231bb16663e50c110ca330a16e08f35af370b9e5412d37b46406df143a6b2709"
CAP_KEY = "max_interactions"  # the run config's name for the scientific cap
CAP_INTERACTIONS = 95_000_000  # learner decisions of training games: 2 x tau_3, the same for every arm
ITERATION_BUDGET = (150, 9850)  # first and extension judged iterations, high enough never to bind before the cap
# Resumed-equals-uninterrupted was validated, independently reviewed and merged (6e85972) before any freeze or result.
CHECKPOINT_RESUME_VALIDATED = True
MAX_MISSING_PAIRS = 1  # more missing pairs than this blocks a contrast's verdict
BLOCKED = "inconclusive: missingness"  # the verdict of a blocked contrast
THERMAL = ("thermal_suspended", "thermal_terminated")  # the orchestrator's thermal classes
# The design's draw of the four reference seeds; the manifest must use this same call.
REF_SEEDS = tuple(int(s) for s in np.random.default_rng(20261227).choice(SEEDS, 4, replace=False))
STORED_ARMS = {"s64": "f_s64", "s128": "f_s128", "s128g": "g_s128g"}  # 6F folder prefixes of the controls
TWIN = {"ref64": "s64", "ref128": "s128", "ref128g": "s128g"}  # which stored arm each rerun must reproduce
SETTINGS = {  # per 6G arm: (games per update, updates per judged iteration, lesson decay)
    "u2g": (64, 2, 0.010),
    "ref64": (64, 1, 0.005),
    "ref128": (128, 1, 0.005),
    "ref128g": (128, 1, 0.010),
}
CONTRASTS = {"A": ("u2g", "s128g"), "B": ("s64", "u2g")}  # first minus second, signed so positive favours the first
TAU = S2.TAU  # the fixed horizons (O2 here counts updates, not judged iterations)
TAU_SENS = S2.TAU_SENS  # the sensitivity horizons
STALE_THRESHOLD = 0.45  # g_bar needed to launch U2g-stale
KL_RATIO = 1.25  # S128 end-of-update KL over S64's that triggers the KL arm
CLOCK_FIELDS = ("seconds", "cumulative_seconds", "memory_mb")  # learning-row fields that depend on the machine
COMMON_HORIZON = 4.75e7  # learner interactions, for the learning-rate exposure comparison
# Seconds at level mechanism over seconds at level off, per 6G arm: (mean, 95% lower, 95% upper). Gate 4, 5 pairs per
# arm, first 60 iterations of seed 43 only (design section 9); used only for the labelled estimate of section 5.3.
OVERHEAD = {
    "u2g": (1.249, 1.165, 1.332),
    "ref64": (1.210, 1.125, 1.296),
    "ref128": (1.218, 1.179, 1.258),
    "ref128g": (1.254, 1.150, 1.357),
}


# ---------------------------------------------------------------- finding and reading runs
def run_folders(folder: str) -> tuple[str, str]:
    """The last trainer folder of a run and the path of its learning table."""
    runs = sorted(Path(folder).glob("runs/ppo*"))  # one folder per training stint
    # A run stopped at the cap during its extension only has the first-budget snapshot.
    runs = runs or sorted(Path(folder).glob("runs_first_budget/ppo*"))
    if not runs:  # nothing was saved
        raise SystemExit(f"{folder}: no learning rows (no runs/ppo* or runs_first_budget/ppo* folder)")
    return str(runs[-1]), str(runs[-1] / "learning.json")  # the last stint, as the frozen reader does


def read_json(path: str):
    """Read one JSON file, refusing with the path when it is absent."""
    if not os.path.exists(path):  # name the missing file rather than raise a traceback
        raise SystemExit(f"{path} is missing")
    with open(path) as fh:  # the file is JSON text
        return json.load(fh)


def read_ledger(results: str) -> dict | None:
    """The stage 1 ledger's cell entries, or None when there is no ledger."""
    path = os.path.join(results, LEDGER_NAME)  # written by experiments/orchestrate.py
    return read_json(path).get("cells", {}) if os.path.exists(path) else None


def safety_stop_hours(results: str) -> float:
    """The per-run wall-clock safety stop the orchestrator actually used, from the ledger's budget."""
    budget = read_json(os.path.join(results, LEDGER_NAME)).get("budget", {})
    if "max_hours_per_cell" not in budget:
        raise SystemExit(f"{LEDGER_NAME}: budget.max_hours_per_cell is absent; the safety stop is unknown")
    return float(budget["max_hours_per_cell"])


def attempt_category(attempt: dict) -> str | None:
    """The stopping category of one ledger attempt; None for a completed or busy one."""
    kind = attempt.get("classification")  # the orchestrator's class
    if kind in ("completed", "busy"):  # finished, or only found the folder locked
        return None
    if kind in THERMAL:
        return "thermal"
    killed = kind == "failed" and (attempt.get("exit_code") or 0) < 0  # a negative exit code is a signal
    if kind in ("stalled", "interrupted") or killed:
        return "operational"
    if kind in ("failed", "refused", "blocked"):
        return "implementation"
    raise SystemExit(f"the ledger has an attempt with an unknown or unfinished classification: {kind!r}")


def interruptions(entry: dict) -> list[str]:
    """The categories of a cell's interrupted attempts, oldest first."""
    attempts = list(entry.get("history") or [])  # one item per finished attempt
    # A died orchestrator counted the attempt but wrote no history item, so the gap is exactly the lost attempts.
    lost = max(0, entry.get("attempts", len(attempts)) - len(attempts))
    # A user's interrupt already wrote its history item, so the current "interrupted" state adds nothing.
    attempts += [{"classification": "interrupted"}] * lost
    return [c for c in map(attempt_category, attempts) if c]


def resumed_the_retry(entry: dict, folder: str) -> bool:
    """Whether the last attempt's --resume continued the retry's own folder, the only resume allowed after a failure."""
    command = entry["command"]  # the last attempt's words
    after = command[command.index("--resume") + 1 :]  # the folder it continued comes next
    restarts = entry.get("fresh_restarts") or []  # the orchestrator's record of every start from scratch
    if not after or not restarts:  # nothing shows that the folder was a retry's
        return False
    retry = restarts[-1]  # the newest start from scratch
    ended = {a.get("attempt"): a.get("classification") for a in entry.get("history") or []}  # by attempt number
    failed = [  # the attempts that failed; one with no history item died with the orchestrator
        n
        for n in range(1, entry.get("attempts", 0) + 1)
        if attempt_category({"classification": ended.get(n, "interrupted")}) not in (None, "thermal")
    ]
    paths = (after[0], str(retry.get("new_folder")), folder)  # resumed, the retry's own, and finished
    same = len({os.path.basename(p) for p in paths}) == 1  # names, so a moved results folder still matches
    return same and retry.get("attempt", 0) > max(failed, default=0)  # and started after the last failure


def cell_state(name: str, entry: dict | None, folder: str | None, unfinished: list[str]) -> dict:
    """Whether a planned cell is complete or missing; refuse when the ledger and the folders do not explain it."""
    if entry is None:  # nothing says what happened
        where = "unfinished" if unfinished else "missing"
        raise SystemExit(f"{name}: {where} and not in {LEDGER_NAME}; an unexplained cell")
    seen = interruptions(entry)
    failures = sum(c != "thermal" for c in seen)  # attempts that count against the one retry
    state = {"name": name, "attempt_categories": ";".join(seen), "missing": folder is None, "resumed": False}
    if folder is None:
        if entry.get("classification") == "completed":
            raise SystemExit(f"{name}: the ledger says completed but no folder is complete (incomplete run)")
        if failures < 2:
            raise SystemExit(f"{name}: not complete and only {failures} failed attempt(s); a retry is owed")
        return state
    if entry.get("classification") != "completed":
        raise SystemExit(f"{name}: a finished folder, but the ledger says {entry.get('classification')!r}")
    if failures > 1:
        raise SystemExit(f"{name}: completed after more than the one registered retry")
    state["resumed"] = "--resume" in (entry.get("command") or [])  # the last attempt continued a folder
    if state["resumed"] and failures and not resumed_the_retry(entry, folder):
        raise SystemExit(f"{name}: the retry after a failure resumed a folder; it must start from scratch")
    if state["resumed"] and not CHECKPOINT_RESUME_VALIDATED:
        raise SystemExit(f"{name}: resumed after a thermal interruption, but checkpoint-resume is not validated")
    for need in ("results.csv",):  # complete.json alone does not make the outcomes readable
        if not os.path.exists(os.path.join(folder, need)):
            raise SystemExit(f"{name}: finished folder without {need} (incomplete run)")
    if not read_json(run_folders(folder)[1]):  # refuses when the file is absent, too
        raise SystemExit(f"{name}: no learning rows (incomplete run)")
    return state


def find_cells(results: str, stored: str, ref_seeds: list[int]) -> tuple[dict, dict, list[dict]]:
    """Locate every 6G and stored run folder; return the folders, the stored folders and each planned cell's state."""
    wanted = {("u2g", s) for s in SEEDS} | {(a, s) for a in TWIN for s in ref_seeds}  # the 20 cells of stage 1
    names = {f"{NEW_ARMS[a]}_s{s}" for a, s in wanted}  # their names
    pattern = re.compile(rf"({'|'.join(NEW_ARMS.values())})_s(\d+)_\d{{8}}_\d{{6}}$")  # any stage 1 style folder
    extra = sorted(  # folders of a stage 1 arm at a seed the design does not have
        p.name
        for p in Path(results).iterdir()
        if p.is_dir() and (m := pattern.match(p.name)) and f"{m[1]}_s{m[2]}" not in names
    )
    if extra:  # an extra cell means the plan was not the plan
        raise SystemExit(f"refusing to analyse; unexpected stage 1 run folders: {extra}")
    ledger = read_ledger(results)  # the only record of why a cell has no result
    if ledger is None:
        raise SystemExit(f"{LEDGER_NAME} is missing")
    new, old, states, problems = {}, {}, [], []
    for arm, seed in sorted(wanted):  # every 6G cell
        name = f"{NEW_ARMS[arm]}_s{seed}"
        folder, unfinished = S2.find_one(results, NEW_ARMS[arm], seed)  # refuses on two finished folders
        state = cell_state(name, ledger.get(name), folder, unfinished)
        states.append({"arm": arm, "seed": seed, **state})
        if folder is not None:
            new[(arm, seed)] = folder
        elif arm in TWIN:  # the gate needs all twelve reruns
            raise SystemExit(f"{name}: reference rerun missing after the retry; the determinism gate cannot pass")
    for arm, prefix in STORED_ARMS.items():  # every stored control run
        for seed in SEEDS:  # at all eight seeds
            folder, _ = S2.find_one(stored, prefix, seed)
            if folder is None:
                problems.append(f"stored {prefix}_s{seed}: missing")
            old[(arm, seed)] = folder
    if problems:  # no partial analysis
        raise SystemExit("refusing to analyse; inputs are incomplete:\n  " + "\n  ".join(problems))
    return new, old, states


def check_protocol(folder: str, arm: str, seed: int):
    """Refuse unless a 6G run recorded the registered settings; returns (trainer, comparison) for the frozen reader."""
    games, updates, decay = SETTINGS[arm]  # what this arm must have
    comparison = read_json(os.path.join(folder, "config.json")).get("comparison", {})  # the runner's settings
    saved = read_json(os.path.join(run_folders(folder)[0], "config.json"))  # the trainer folder's record
    trainer = saved.get("trainer", {})  # the trainer's settings
    reward = saved.get("simulation", {}).get("reward", {})  # the discount lives with the game's reward settings
    expected = {  # (where, key): required value
        ("comparison", CAP_KEY): CAP_INTERACTIONS,
        ("comparison", "iterations"): ITERATION_BUDGET[0],
        ("comparison", "extended_iterations"): ITERATION_BUDGET[1],
        ("comparison", "stall_windows"): 2,
        ("comparison", "lesson_patience"): 1000,
        ("comparison", "lesson_window"): 5,
        ("comparison", "win_window"): 5,
        ("trainer", "episodes_per_epoch"): games,
        ("trainer", "updates_per_iteration"): updates,
        ("trainer", "lr_schedule"): "lesson",
        ("trainer", "lr_lesson_decay"): decay,
        ("trainer", "update_epochs"): 4,
        ("trainer", "minibatch_size"): 256,
        ("trainer", "validation_games"): 6,
        ("trainer", "target_kl"): None,
        ("trainer", "instrument"): "mechanism",
        ("trainer", "seed"): seed,
        ("trainer", "entropy_bonus"): 0.001,
        ("trainer", "retention_games"): 5,
        ("reward", "discount"): 0.995,
    }
    for (where, key), want in expected.items():  # every registered setting
        record = {"comparison": comparison, "trainer": trainer, "reward": reward}[where]  # which settings
        have = record.get(key, "<absent>")  # the recorded value
        if have != want:  # absent or different
            raise SystemExit(f"{folder}: {where}.{key} is {have!r}, the protocol needs {want!r}")
    if comparison.get("confirmation_games") is None:  # the reader counts confirmation games with it
        raise SystemExit(f"{folder}: comparison.confirmation_games is absent")
    return trainer, comparison


def stop_category(folder: str, name: str) -> str:
    """Why a finished run missed the criterion: the stall rule or the scientific cap; anything else refuses."""
    trainer_folder, learning = run_folders(folder)
    verdict = read_json(os.path.join(trainer_folder, "verdict.json"))  # the runner's own judgement
    seen = sum(r["extra_learner_decisions"] for r in read_json(learning))  # the run's exposure
    capped = verdict.get("capped") is not None  # the runner's mark, written only when the cap stopped the run
    if capped and seen < CAP_INTERACTIONS:  # the mark and the count disagree
        raise SystemExit(f"{name}: marked capped at {seen:.4g} learner decisions, below the cap {CAP_INTERACTIONS:.4g}")
    if verdict.get("stalled") is not None:  # the registered rule, checked first, as the runner does
        return "algorithmic stop (stall rule)"
    if capped:  # at or past the cap, and the runner says that is why it stopped
        return "scientific censoring"
    if seen >= CAP_INTERACTIONS:  # it ran past the cap without the runner stopping it there
        raise SystemExit(f"{name}: {seen:.4g} learner decisions reach the cap but the run is not marked capped")
    raise SystemExit(
        f"{name}: finished at {seen:.4g} learner decisions, below the cap {CAP_INTERACTIONS:.4g}, without the "
        "criterion or a stall: an implementation failure or an unrecorded stop"
    )


def read_new_runs(results: str, folders: dict, require_ledger: bool) -> pd.DataFrame:
    """Read the 20 runs of stage 1 with the frozen reader; O2 becomes updates."""
    ledger = read_ledger(results)  # find_cells already required it
    original = F.check_protocol  # the frozen check, put back afterwards
    rows = []  # one dictionary per run
    try:
        for (arm, seed), folder in sorted(folders.items()):
            name = f"{NEW_ARMS[arm]}_s{seed}"  # the orchestrator's name
            label = "s64" if arm == "ref64" else "s128"  # games per judged iteration: 64, or 128 (U2g is 2 x 64)
            F.check_protocol = lambda _cell, s, f, a=arm: check_protocol(f, a, s)  # this arm's protocol
            entry = {f"f_{label}_s{seed}": ledger[name]}  # under the name the frozen reader looks up
            row, _ = F.read_run(label, seed, folder, entry, require_ledger)  # the frozen reader
            if not row["reached"]:  # censored or stalled; refuses anything else
                row["stop_reason"] = stop_category(folder, name)
            row["arm"], row["cell"], row["name"] = arm, arm, name  # name the arm for this analysis
            row["judged_iterations"] = row["O2"]  # reported beside the update count
            if "lr_per_game" in row:  # the reader divided by games per judged iteration; one update has fewer
                row["lr_per_game"] *= SETTINGS[arm][1]  # U2g: rate per 64-game update, not per 128
            row["O2"] = row["O2"] * SETTINGS[arm][1]  # O2 counts optimiser updates
            row["O4_recorded"] = row["O4"]  # hours before any sleep correction
            row["folder_path"] = folder  # for the diagnostics
            rows.append(row)
    finally:
        F.check_protocol = original  # leave the frozen module as it was found
    return pd.DataFrame(rows)


def read_stored(path: str) -> pd.DataFrame:
    """The 24 stored control rows (s64, s128, s128g at eight seeds) from the 6F stage 2 runs.csv."""
    # DECISION (lead, 2026-12-26): one file, and only the one whose hash the freeze records.
    if STORED_RUNS_SHA256 is None:
        raise SystemExit("STORED_RUNS_SHA256 is unset: the freeze must record the hash of the 6F stage 2 runs.csv")
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != STORED_RUNS_SHA256:
        raise SystemExit(f"{path}: SHA-256 differs from STORED_RUNS_SHA256")
    table = pd.read_csv(path)  # one row a run
    table = table[table["arm"].isin(list(STORED_ARMS))].copy()  # the reference rows of 6F are not controls
    have = sorted(zip(table["arm"], table["seed"], strict=True))  # which cells the file holds
    if have != sorted((a, s) for a in STORED_ARMS for s in SEEDS):  # missing, doubled or extra rows
        raise SystemExit(f"{path}: needs exactly one row for each of s64, s128, s128g at seeds 39 to 46")
    s45 = table[(table["arm"] == "s64") & (table["seed"] == 45)].iloc[0]  # the run 6F corrected for sleep
    if str(s45.get("o4_corrected")) != "True":  # without it the stored O4 is not the registered one
        raise SystemExit(f"{path}: f_s64_s45 does not carry the registered O4 sleep correction")
    table["judged_iterations"] = table["O2"]  # one update per iteration, so both counts agree
    return table


def apply_sleep(runs: pd.DataFrame, table: str, verified: list[str]) -> None:
    """Correct O4 for slept cells; refuse unless the table covers all runs and every flagged cell is verified."""
    with open(table, newline="") as handle:  # newline="" is what the csv module expects
        rows = {r["cell"]: r for r in csv.DictReader(handle)}  # one row a cell
    slept = runs  # every run here finished
    lacking = sorted(set(slept["name"]) - set(rows))  # runs the sleep tool never looked at
    if lacking:
        raise SystemExit(f"unverified sleep-correction table: no row for {lacking}")
    flagged = sorted(n for n in slept["name"] if rows[n]["flagged"] == "True")  # cells that slept
    if flagged != sorted(verified):  # a flagged cell nobody checked, or a verified cell that was not flagged
        raise SystemExit(f"unverified sleep-correction table: flagged {flagged}, verified {sorted(verified)}")
    fixes = S2.read_corrections_many([Path(table)], verified) if verified else {}  # the frozen validation
    runs["o4_corrected"] = runs["name"].isin(list(fixes))  # which runs change
    for i, row in slept.iterrows():  # every completed run
        recorded = float(rows[row["name"]]["o4_recorded_s"])  # what the table says the run recorded
        if abs(row["O4"] * 3600 - recorded) > 0.5:  # a table from another attempt
            raise SystemExit(f"{row['name']}: table O4 {recorded} s does not match the run's {row['O4'] * 3600} s")
        if row["name"] in fixes:
            runs.at[i, "O4"] = fixes[row["name"]]["corrected"] / 3600  # the corrected hours


# ---------------------------------------------------------------- the reference-rerun gate
def plain_rows(folder: str) -> list[str]:
    """Each learning row as text, without clock fields and diagnostic columns, so two runs can be compared exactly."""
    rows = read_json(run_folders(folder)[1])  # the learning table
    keep = [  # DECISION (lead, 2026-12-26): learning rows exclude clock, memory and extra_diag_* columns
        {k: v for k, v in r.items() if k not in CLOCK_FIELDS and not k.startswith("extra_diag_")} for r in rows
    ]
    return [json.dumps(r, sort_keys=True) for r in keep]  # text compares NaN with NaN as equal


def genome_hash(folder: str) -> str:
    """SHA-256 of the champion's networks (the whole champion.json, keys sorted)."""
    champion = read_json(os.path.join(run_folders(folder)[0], "champion.json"))  # the saved champion
    return hashlib.sha256(json.dumps(champion, sort_keys=True).encode()).hexdigest()


def determinism_gate(runs: pd.DataFrame, stored: pd.DataFrame, old: dict) -> pd.DataFrame:
    """Compare every reference rerun with its stored twin; exit (writing nothing) on any difference."""
    rows = []  # one row a rerun
    for _, ref in runs[runs["arm"].isin(list(TWIN))].iterrows():
        arm, seed = TWIN[ref["arm"]], ref["seed"]  # the stored twin
        was = stored[(stored["arm"] == arm) & (stored["seed"] == seed)].iloc[0]  # its stored outcomes
        row = {"name": ref["name"], "arm": ref["arm"], "seed": seed}
        for key in ("O1", "O2", "O3"):  # the registered learning outcomes
            row[key + "_equal"] = bool(ref[key] == was[key])
        row["rows_equal"] = plain_rows(ref["folder_path"]) == plain_rows(old[(arm, seed)])
        row["genome_equal"] = genome_hash(ref["folder_path"]) == genome_hash(old[(arm, seed)])
        row["hours_stored"], row["hours_rerun"] = was["O4"], ref["O4"]  # for the drift ratio
        row["hours_ratio"] = ref["O4"] / was["O4"]
        rows.append(row)
    out = pd.DataFrame(rows)
    checks = [c for c in out.columns if c.endswith("_equal")]  # the five comparisons
    out["all_equal"] = out[checks].all(axis=1)
    if not out["all_equal"].all():  # the stop rule of section 8
        bad = out.loc[~out["all_equal"], ["name", *checks]].to_string(index=False)
        raise SystemExit(f"DETERMINISM MISMATCH: stop the experiment; nothing was written.\n{bad}")
    return out


# ---------------------------------------------------------------- contrasts
def add_category(rec: dict, p: float) -> dict:
    """Attach the margin, the 6F category label and its reading; an unknown label raises."""
    rec["margin"], rec["units"] = F.MARGIN[rec["outcome"]], F.UNITS[rec["outcome"]]
    rec["category"] = F.categorise(rec, rec["margin"], p)  # the 6F rules
    rec["reading"] = S2.stage_reading(rec["category"])  # raises ValueError on a label the rules do not define
    return rec


def direction(label: str) -> str:
    """In words, which arm a positive estimate of a contrast favours."""
    names = {"u2g": "U2g", "s64": "S64", "s128g": "S128g"}  # how the design writes the arms
    first, second = CONTRASTS[label]
    return f"positive favours {names[first]} over {names[second]}"


def missing_pairs(states: list[dict]) -> dict:
    """Per contrast, the seeds whose pair is incomplete (the stored arms are complete, so only new cells can be)."""
    gone = {(s["arm"], s["seed"]) for s in states if s["missing"]}
    return {label: sorted(seed for arm, seed in gone if arm in arms) for label, arms in CONTRASTS.items()}


def block(rec: dict, missing: list[int]) -> dict:
    """Replace the label of a contrast that has too many missing pairs."""
    rec["missing_pairs"] = len(missing)
    if len(missing) > MAX_MISSING_PAIRS:
        rec["category"] = BLOCKED
        rec["reading"] = f"{BLOCKED} ({len(missing)} of {len(SEEDS)} pairs missing)"
    return rec


def missingness_bounds(
    runs: pd.DataFrame, stored: pd.DataFrame, states: list[dict], idx: np.ndarray
) -> tuple[list[dict], dict]:
    """O3 contrasts and both decisions with every missing U2g cell imputed as slow (tau) and as fast (best control)."""
    gone = [s["seed"] for s in states if s["missing"] and s["arm"] == "u2g"]
    recs, decided = [], {}
    if not gone:
        return recs, decided
    fastest = float(stored["O3"].min())  # a fixed bound that does not use any 6G result
    for bound, value, event in (("slow", TAU["O3"], False), ("fast", fastest, True)):
        filled = pd.DataFrame(
            {"arm": "u2g", "seed": gone, "O3_capped": min(value, TAU["O3"]), "O3_event": event},
        )
        table = pd.concat([runs, filled], ignore_index=True)
        pair = [S2.one_contrast(table, a, b, "O3", "", idx) for a, b in CONTRASTS.values()]
        for label, rec, p_holm in zip(CONTRASTS, pair, F.holm([r["p"] for r in pair]), strict=True):
            rec.update({"contrast": label, "direction": direction(label), "role": f"missingness bound: {bound}"})
            rec.update({"p_holm": float(p_holm), "p_basis": "Holm over two, imputed data"})
            recs.append(add_category(rec, rec["p_holm"]))
        decided[bound] = {
            "reading_rule": reading_rule(per_seed_parts(table), idx),  # all eight seeds, imputed values included
            "u2g_stale": stale_trigger(pd.DataFrame(pair)),
        }
    return recs, decided


def bound_notes(decided: dict) -> list[str]:
    """The reading rule and the U2g-stale decision under each bound, in words."""
    if not decided["bounds"]:
        return []
    lines = []
    for bound, d in decided["bounds"].items():
        lines.append(
            f"Under the {bound} bound: reading rule {d['reading_rule']['label']}; U2g-stale "
            f"{'launch' if d['u2g_stale']['launch'] else 'do not launch'}."
        )
    for key, what in (("reading_depends", "Reading rule"), ("stale_depends", "U2g-stale decision")):
        lines.append(f"{what}: {'depends on missing data' if decided[key] else 'the same under both bounds'}.")
    return lines


def stage1_family(runs: pd.DataFrame, idx: np.ndarray, missing: dict) -> pd.DataFrame:
    """A and B on O1 to O4: Holm over the two O3 tests; the other outcomes are descriptive."""
    recs = []  # eight contrast records
    for label, (first, second) in CONTRASTS.items():
        for key in F.OUTCOMES:
            rec = S2.one_contrast(runs, first, second, key, "", idx)  # paired t, sign flip, bootstrap-t
            rec["contrast"], rec["direction"] = label, direction(label)
            if missing[label]:  # these two cannot skip a missing seed
                rec["p_signflip"] = rec["boot_L"] = rec["boot_U"] = np.nan
                rec["n_seeds"] = len(SEEDS) - len(missing[label])
            rec["role"] = "primary" if key == "O3" else "descriptive"
            recs.append(rec)
    primary = [r for r in recs if r["role"] == "primary"]  # the family of two
    for rec, p_holm in zip(primary, F.holm([r["p"] for r in primary]), strict=True):
        rec["p_holm"] = float(p_holm)
    for rec in recs:
        # DECISION (lead, 2026-12-26): the descriptive outcomes are labelled from the unadjusted p, and say so.
        rec["p_basis"] = "Holm over two" if "p_holm" in rec else "unadjusted p, descriptive only"
        block(add_category(rec, rec.get("p_holm", rec["p"])), missing[rec["contrast"]])
    out = pd.DataFrame(recs)
    # The stage 2 module's Bonferroni columns assume four tests; this family has two.
    tc = S2.stats.t.ppf(1 - S2.ALPHA / 4, out["df"].astype(float))
    primary_rows = out["role"] == "primary"
    out["bonferroni_L"] = np.where(primary_rows, out["estimate"] - tc * out["se"], np.nan)
    out["bonferroni_U"] = np.where(primary_rows, out["estimate"] + tc * out["se"], np.nan)
    return out


def sensitivity_horizons(runs: pd.DataFrame, idx: np.ndarray) -> pd.DataFrame:
    """O3 and O4 at the sensitivity horizons: no Holm, no labels."""
    recs = []
    for label, (first, second) in CONTRASTS.items():
        for key in ("O3", "O4"):
            rec = S2.one_contrast(runs, first, second, key, "_sens", idx)
            rec.update({"contrast": label, "direction": direction(label), "tau": TAU_SENS[key]})
            rec["p_basis"] = "unadjusted p, descriptive only"
            recs.append(rec)
    return pd.DataFrame(recs)


def o4_contrast(runs: pd.DataFrame, label: str, seeds: list[int], scale: float = 1.0) -> dict:
    """One O4 contrast on the given seeds, with the stored arms' hours multiplied by `scale`."""
    adj = runs.copy()  # leave the real table alone
    adj.loc[adj["arm"].isin(list(STORED_ARMS)), "O4"] *= scale  # the drift adjustment
    S2.cap_stage2(adj, {"O4": TAU["O4"]})  # capped and event columns recomputed
    first, second = CONTRASTS[label]
    pick = [adj[adj["arm"] == a].set_index("seed").loc[seeds] for a in (first, second)]  # rows in seed order
    y = np.log(np.column_stack([p["O4_capped"].to_numpy(float) for p in pick]))  # seeds x 2, log hours
    ev = np.column_stack([p["O4_event"].to_numpy(float) for p in pick])  # criterion reached within tau
    rec = F.paired_contrast(y, np.array([1.0, -1.0]), F.SIGN["O4"], ev)  # the frozen paired t
    rec.update({"contrast": label, "direction": direction(label), "outcome": "O4", "n_seeds": len(seeds)})
    rec["p_basis"] = "unadjusted p, descriptive only"
    return add_category(rec, rec["p"])


def concurrency(
    runs: pd.DataFrame, det: pd.DataFrame, overlapped: set[str], missing: dict
) -> tuple[pd.DataFrame, dict]:
    """O4 with all cells and without cells that overlapped heavy work, each also drift adjusted; plus the ratios."""
    # DECISION (lead, 2026-12-26): an overlapped U2g cell drops its seed from both contrasts; a reference cell only
    # leaves the drift ratio (with its stored twin), because the stored control hours were not run under that load.
    dropped = {s for s in SEEDS if f"{NEW_ARMS['u2g']}_s{s}" in overlapped}
    sets = {  # (seeds kept, reference pairs kept)
        "all cells": (list(SEEDS), det),
        "without heavy-work overlap": ([s for s in SEEDS if s not in dropped], det[~det["name"].isin(overlapped)]),
    }
    recs, ratios = [], {}
    for which, (seeds, pairs) in sets.items():
        ratio = float(pairs["hours_ratio"].median()) if len(pairs) else float("nan")  # the drift ratio
        # DECISION (lead, 2026-12-28): the reruns ran at level mechanism and their twins at level off, so the registered
        # ratio mixes drift with instrumentation overhead. Descriptive only: each pair divided by its arm's gate 4
        # overhead (early lessons, assumed constant), the closest available estimate of drift alone. It drives no rule.
        alone = (
            pairs["hours_ratio"] / pairs["arm"].map(lambda a: OVERHEAD[a][0]) if len(pairs) else pairs["hours_ratio"]
        )
        ratios[which] = {
            "ratio": ratio,
            "min": float(pairs["hours_ratio"].min()),
            "max": float(pairs["hours_ratio"].max()),
            "pairs": len(pairs),
            "ratio_without_overhead": float(alone.median()) if len(pairs) else float("nan"),
        }
        for label in CONTRASTS:
            for adjusted, scale in (("no", 1.0), ("yes", ratio)):
                if not seeds or (adjusted == "yes" and not len(pairs)):  # nothing left to compute from
                    continue
                kept = [s for s in seeds if s not in missing[label]]  # complete pairs only
                rec = block(o4_contrast(runs, label, kept, scale), missing[label])
                recs.append({"set": which, "drift_adjusted": adjusted, **rec})
    return pd.DataFrame(recs), ratios


def per_seed_parts(runs: pd.DataFrame) -> pd.DataFrame:
    """Per-seed g and j from the capped O3 values; g + j is log(S128g / S64)."""
    o3 = np.log(
        runs.pivot(index="seed", columns="arm", values="O3_capped").reindex(
            index=list(SEEDS), columns=["s64", "u2g", "s128g"]
        )
    )
    parts = pd.DataFrame({"seed": SEEDS, "g": (o3["s128g"] - o3["u2g"]).values, "j": (o3["u2g"] - o3["s64"]).values})
    return parts.dropna()  # a seed with a missing U2g cell has neither part


def reading_rule(parts: pd.DataFrame, idx: np.ndarray) -> dict:
    """The share c = g_bar / (g_bar + j_bar), its seed-bootstrap percentile interval and its registered label."""
    g, j = parts["g"].to_numpy(float), parts["j"].to_numpy(float)
    g_b, j_b = g[idx].mean(axis=1), j[idx].mean(axis=1)  # one mean per resample
    total = g_b + j_b  # the denominator of each draw
    bad = total <= 0  # draws where the S64-to-S128g gap vanished or reversed
    whole = float(g.mean() + j.mean())
    out = {
        "g_bar": float(g.mean()),
        "j_bar": float(j.mean()),
        "c": float(g.mean() / whole) if whole > 0 else float("nan"),
        "discarded_draws": int(bad.sum()),
        "draws": len(total),
        "lo": float("nan"),
        "hi": float("nan"),
        "label": "not read (more than 5 percent of draws have g_bar + j_bar at or below zero)",
    }
    if bad.mean() > 0.05 or bad.all():  # the registered limit
        return out
    # DECISION (lead, 2026-12-26): the 6F bootstrap size and seed; bad draws are left out of c.
    lo, hi = np.quantile(g_b[~bad] / total[~bad], [0.025, 0.975])
    out.update({"lo": float(lo), "hi": float(hi), "label": reading_label(float(lo), float(hi))})
    return out


def reading_label(lo: float, hi: float) -> str:
    """The registered label of an interval [lo, hi] for c, tested in the order the design lists them."""
    if lo >= 0.5:
        return "frequency-dominant"
    if hi <= 0.5:
        return "cadence-dominant"
    if lo > 0 and hi < 1:  # the interval contains 0.5 and excludes both poles
        return "mixed"
    return "indeterminate"


def stale_trigger(family: pd.DataFrame) -> dict:
    """The registered U2g-stale rule: g_bar at least 0.45 and the unadjusted 95 percent lower bound above zero."""
    rec = family[(family["contrast"] == "A") & (family["outcome"] == "O3")].iloc[0]  # contrast A on O3 is g
    big = bool(rec["estimate"] >= STALE_THRESHOLD)  # condition (b)
    sure = bool(not rec["degenerate"] and rec["L"] > 0)  # condition (c)
    failed = [name for name, ok in (("(b) g_bar >= 0.45", big), ("(c) lower bound > 0", sure)) if not ok]
    text = "launch U2g-stale"
    if failed:
        text = (
            f"do not launch ({', '.join(failed)} failed): freshness was not separated; the U2g result is the combined "
            "effect of update frequency and policy freshness"
        )
    return {
        "g_bar": float(rec["estimate"]),
        "L": float(rec["L"]),
        "U": float(rec["U"]),
        "launch": not failed,
        "text": text,
    }


def kl_end(row: dict) -> float:
    """The approximate KL after the last completed pass of one update (NaN when the row has none)."""
    value = row.get("extra_diag_kl_by_pass")  # one number per completed pass
    if isinstance(value, str):  # some writers store the list as text
        value = ast.literal_eval(value)
    return float(value[-1]) if value else float("nan")


def kl_trigger(runs: pd.DataFrame, rows: dict) -> dict:
    """Median over updates per reference run, then over the four runs; S128 at least 1.25 times S64 adds the KL arm."""
    arms = {}
    for arm in ("ref64", "ref128"):
        meds = [np.nanmedian([kl_end(r) for r in rows[n]]) for n in runs.loc[runs["arm"] == arm, "name"]]
        arms[arm] = float(np.median(meds))
        if not np.isfinite(arms[arm]):  # the trigger cannot be read without the column
            raise SystemExit(f"{arm}: no extra_diag_kl_by_pass values, the KL trigger cannot be evaluated")
    launch = bool(arms["ref128"] >= KL_RATIO * arms["ref64"])
    return {
        "s64_kl": arms["ref64"],
        "s128_kl": arms["ref128"],
        "launch": launch,
        "K": arms["ref64"] if launch else None,
        "stage2_family_size": 4 if launch else 3,
    }


# ---------------------------------------------------------------- exploratory tables (no tests, no labels)
def round_check(runs: pd.DataFrame, rows: dict) -> dict:
    """The diagnostic columns found, and whether every U2g run has two rounds that differ."""
    columns = sorted({k for r in rows.values() for row in r for k in row if k.startswith("extra_diag_")})
    ok = all(
        any(
            row.get("extra_diag_approx_kl_r1") is not None
            and row.get("extra_diag_approx_kl_r2") is not None
            and row["extra_diag_approx_kl_r1"] != row["extra_diag_approx_kl_r2"]
            for row in rows[name]
        )
        for name in runs.loc[runs["arm"] == "u2g", "name"]
    )
    return {"columns": columns, "rounds_distinct": bool(ok)}


def diagnostics_table(runs: pd.DataFrame, rows: dict, columns: list[str]) -> pd.DataFrame:
    """Median of every diagnostic per run and lesson, then the median over runs of an arm (lesson "all" too)."""
    records = []
    for _, run in runs.iterrows():
        frame = pd.DataFrame(rows[run["name"]])
        frame["extra_diag_kl_end"] = [kl_end(r) for r in rows[run["name"]]]  # the last pass's KL
        keep = [c for c in [*columns, "extra_diag_kl_end"] if c in frame]
        frame = frame.assign(**{c: pd.to_numeric(frame[c], errors="coerce") for c in keep})  # lists become NaN
        # DECISION (lead, 2026-12-26): there are no phase labels, so there is no by-phase table.
        for lesson, part in [("all", frame), *frame.groupby("lesson", sort=False)]:
            for c in keep:
                records.append({"arm": run["arm"], "lesson": lesson, "column": c, "value": part[c].median()})
    table = pd.DataFrame(records).dropna(subset=["value"])
    table = table.groupby(["arm", "lesson", "column"], as_index=False)["value"].median()
    second = (table["arm"] == "u2g") & ~table["column"].str.contains(r"_r\d$")  # U2g's plain columns
    table["note"] = np.where(second, "U2g unsuffixed column: round 2 only", "")
    return table


def freshness_table(runs: pd.DataFrame, rows: dict) -> pd.DataFrame:
    """U2g: per seed, the median end-of-update KL and clip fraction of round 1 and round 2."""
    records = []
    for _, run in runs[runs["arm"] == "u2g"].iterrows():
        record = {"seed": run["seed"]}
        for r in (1, 2):  # the two rounds
            last = [kl_end({"extra_diag_kl_by_pass": x.get(f"extra_diag_kl_by_pass_r{r}")}) for x in rows[run["name"]]]
            clip = [x.get(f"extra_diag_clip_fraction_r{r}", np.nan) for x in rows[run["name"]]]
            record[f"kl_end_r{r}"] = float(np.nanmedian(np.array(last, dtype=float)))
            record[f"clip_fraction_r{r}"] = float(np.nanmedian(np.array(clip, dtype=float)))
        records.append(record)
    return pd.DataFrame(records)


def steps_per_iteration(rows: list[dict], updates: int) -> list[float]:
    """Policy optimiser steps of each iteration: the realised count, else the design's formula."""
    steps = []  # one number per iteration
    for row in rows:
        names = [f"extra_diag_minibatch_passes_policy_r{r}" for r in range(1, updates + 1)]  # one per round
        if updates == 1:
            names = ["extra_diag_minibatch_passes_policy"]  # a single update has no suffix
        found = [row.get(n) for n in names]
        if any(v is None for v in found):  # no realised count (stored 6F rows): 4 epochs of 256-row minibatches
            found = [4 * math.ceil(row["extra_learner_decisions"] / updates / 256)] * updates
        steps.append(sum(found))
    return steps


def secondaries(folders: dict) -> pd.DataFrame:
    """Per run: gradient steps per training game, confirmation attempts per lesson, and games per update."""
    records = []
    for (arm, seed), folder in sorted(folders.items()):
        games, updates, _ = SETTINGS.get(arm, (64 if arm == "s64" else 128, 1, None))  # per update
        rows = read_json(run_folders(folder)[1])  # the learning rows
        table_path = os.path.join(folder, "promotions", "promotions.csv")  # a capped run never wrote it
        attempts = pd.read_csv(table_path)["attempts"].fillna(0).mean()
        records.append(
            {
                "arm": arm,
                "seed": seed,
                "steps_per_game": sum(steps_per_iteration(rows, updates)) / (games * updates * len(rows)),
                "attempts_per_lesson": attempts,
                "games_per_update": games,
            }
        )
    return pd.DataFrame(records)


def lr_exposure(runs: pd.DataFrame, rows: dict) -> pd.DataFrame:
    """Learning-rate exposure per optimiser step and per game at each lesson end, the criterion and a common horizon."""
    records = []
    for _, run in runs.iterrows():
        games, updates, _ = SETTINGS[run["arm"]]
        frame = pd.DataFrame(rows[run["name"]])
        frame["steps"] = steps_per_iteration(rows[run["name"]], updates)  # optimiser steps
        frame["games"] = games * updates
        frame["lr_steps"] = frame["extra_learning_rate"] * frame["steps"]
        frame["lr_games"] = frame["extra_learning_rate"] * frame["games"]
        total = frame[["steps", "games", "lr_steps", "lr_games"]].cumsum()
        ends = frame.index[frame["lesson"] != frame["lesson"].shift(-1)][:-1]  # last row of every finished lesson
        horizons = {f"end of {frame.at[i, 'lesson']}": i for i in ends}
        if run["reached"]:  # the criterion iteration
            horizons["criterion"] = int(run["judged_iterations"]) - 1
        seen = frame["extra_learner_decisions"].cumsum()
        if (seen >= COMMON_HORIZON).any():  # only runs that got that far
            horizons["4.75e7 interactions"] = int((seen >= COMMON_HORIZON).idxmax())
        for horizon, i in horizons.items():
            t = total.loc[i]
            records.append(
                {
                    "arm": run["arm"],
                    "seed": run["seed"],
                    "horizon": horizon,
                    "exposure_per_step_sum": t["lr_steps"],
                    "exposure_per_game_sum": t["lr_games"],
                    "mean_lr_per_step": t["lr_steps"] / t["steps"],
                    "mean_lr_per_game": t["lr_games"] / t["games"],
                }
            )
    table = pd.DataFrame(records).drop(columns="seed").groupby(["arm", "horizon"], as_index=False).mean()
    base = table[table["arm"] == "ref64"].set_index("horizon")  # ratios are against S64 at the same horizon
    for column in [c for c in table.columns if c not in ("arm", "horizon")]:
        table[column + "_over_s64"] = table[column] / table["horizon"].map(base[column])
    return table


def cadence_table(folders: dict) -> pd.DataFrame:
    """The section 1.2 split per arm: merit lessons only, split at the first candidate window."""
    records = []
    for (arm, seed), folder in sorted(folders.items()):
        games = SETTINGS[arm][0] * SETTINGS[arm][1] if arm in SETTINGS else {"s64": 64}.get(arm, 128)  # per iteration
        table_path = os.path.join(folder, "promotions", "promotions.csv")  # one row a lesson
        promo = pd.read_csv(table_path)
        promo = promo[(promo["exit"] == "merit") & (promo["lesson"] != F.LESSONS[-1])]  # no forced, no final lesson
        for _, row in promo.iterrows():
            before = row["first_candidate"] - row["entered"]  # iterations before the first candidate window
            records.append(
                {
                    "arm": arm,
                    "seed": seed,
                    "iterations_before": before,
                    "games_before": before * games,
                    "iterations_gate": row["iterations"] - before,
                    "games_gate": (row["iterations"] - before) * games,
                    "attempts": row["attempts"],
                }
            )
    table = pd.DataFrame(records).drop(columns="seed")
    means = table.groupby("arm").mean()
    means.insert(0, "merit_lessons", table.groupby("arm").size())
    return means.reset_index()


def arm_table(runs: pd.DataFrame) -> pd.DataFrame:
    """O1 to O4 and the descriptive secondaries, one row an arm (geometric means of the capped O3 and O4)."""
    records = []
    for arm, part in runs.groupby("arm", sort=False):
        record = {"arm": arm, "runs": len(part), "reached": int(part["reached"].sum())}
        record["O1"], record["O2_updates"] = part["O1"].mean(), part["O2_capped"].mean()
        record["judged_iterations"] = part["judged_iterations"].mean()
        record["O3_geomean"] = float(np.exp(np.log(part["O3_capped"]).mean()))
        record["O4_geomean_h"] = float(np.exp(np.log(part["O4_capped"]).mean()))
        names = ["eval_share", "forced_promotions", "confirmation_failures", "looks_per_million", "lr_per_game"]
        names += ["steps_per_game", "attempts_per_lesson", "lr_promo_median", "lr_promo_per_game"]
        for name in names:
            record[name] = part[name].mean()
        records.append(record)
    return pd.DataFrame(records)


def efficiency_table(table: pd.DataFrame, folders: dict) -> pd.DataFrame:
    """The five time and efficiency quantities of design section 5.3 that a run can carry, one row a run.

    Quantity 2 (uninstrumented throughput) is measured by the timing benchmark, not here. A run that did not reach the
    criterion has no value to criterion, so those cells are empty. Descriptive only: no tests, no labels.
    """
    records = []  # one row a run
    for _, run in table.sort_values(["arm", "seed"]).iterrows():
        new = run["arm"] in SETTINGS  # a 6G run (instrumented); otherwise a stored 6F control (level off)
        record = {"arm": run["arm"], "seed": run["seed"], "diagnostic_level": "mechanism" if new else "off"}
        record["reached"] = bool(run["reached"])
        steps = updates = interactions = hours = np.nan  # empty unless the criterion was met
        if run["reached"]:
            rows = read_json(run_folders(folders[(run["arm"], run["seed"])])[1])  # the run stops at the criterion
            rounds = SETTINGS[run["arm"]][1] if new else 1  # PPO updates per judged iteration
            steps = sum(steps_per_iteration(rows, rounds))  # optimiser (minibatch) steps
            updates, interactions, hours = run["O2"], run["O3"], run["O4"]
        record["sample_efficiency_interactions"] = interactions
        record["updates_to_criterion"] = updates
        record["gradient_steps_to_criterion"] = steps
        record["observed_hours_to_criterion"] = hours
        # Only an instrumented run needs an estimate; a stored run's hours were observed at level off.
        ratio, low, high = OVERHEAD.get(run["arm"], (np.nan, np.nan, np.nan))
        record["estimated_off_hours"] = hours / ratio
        record["estimated_off_hours_low"] = hours / high  # more overhead means less uninstrumented time
        record["estimated_off_hours_high"] = hours / low
        records.append(record)
    return pd.DataFrame(records)


def thermal_table(results: str, names: list[str]) -> pd.DataFrame:
    """Cooldown and thermal-hold seconds waited before each run's last attempt, from the ledger (descriptive)."""
    ledger = read_ledger(results) or {}  # without a ledger every value is blank
    records = []
    for name in names:
        history = ledger.get(name, {}).get("history") or [{}]  # the attempts, newest last
        waited = history[-1].get("thermal", {})  # what the orchestrator charged to this attempt
        records.append({"name": name, **{k: waited.get(k, np.nan) for k in ("cooldown_seconds", "hold_seconds")}})
    return pd.DataFrame(records)


def stopping_table(states: list[dict], runs: pd.DataFrame) -> pd.DataFrame:
    """One row per planned cell: how it ended and what interrupted it."""
    ended = dict(zip(runs["name"], runs["stop_reason"], strict=True))
    records = []
    for state in states:
        outcome = "missing" if state["missing"] else ended[state["name"]]
        if state["resumed"]:
            outcome += " (thermal interruption, resumed)"
        records.append({**state, "outcome": outcome})
    return pd.DataFrame(records)


def arm_counts(stops: pd.DataFrame) -> pd.DataFrame:
    """Per arm: planned, missing, censored, stalled, and interrupted attempts by category."""
    records = []
    for arm, part in stops.groupby("arm", sort=False):
        attempts = ";".join(part["attempt_categories"]).split(";")
        records.append(
            {
                "arm": arm,
                "planned": len(part),
                "missing": int(part["missing"].sum()),
                "scientific_censoring": int(part["outcome"].str.startswith("scientific").sum()),
                "algorithmic_stop": int(part["outcome"].str.startswith("algorithmic").sum()),
                **{f"{k}_attempts": attempts.count(k) for k in ("thermal", "operational", "implementation")},
            }
        )
    return pd.DataFrame(records)


def missingness_notes(stops: pd.DataFrame, missing: dict) -> list[str]:
    """The wording about missing outcomes, including whether they differ between arms."""
    gone = stops[stops["missing"]]
    if gone.empty:
        return ["No outcome is missing."]
    total = stops.groupby("arm").size()
    count = gone.groupby("arm").size()
    lines = [f"Missing after the retry: {', '.join(gone['name'])}."]
    lines.append(
        "DIFFERENTIAL MISSINGNESS: "
        + "; ".join(f"{arm} {count.get(arm, 0)} of {n}" for arm, n in total.items())
        + "; stored controls 0 of 24 (finished before this experiment). Missingness may be informative: a cell can be "
        "lost because of how its arm behaves (slower, longer, or failing code), so complete pairs may be biased."
    )
    lines.append(
        "Against the claimed direction: the slow bound is the worst case for A (U2g faster than S128g); the fast "
        "bound is a plausible bound against B (S64 faster than U2g), not a logical worst or best case."
    )
    for label, seeds in missing.items():
        if not seeds:
            continue
        verdict = BLOCKED if len(seeds) > MAX_MISSING_PAIRS else "read on complete pairs, check both bounds"
        lines.append(f"Contrast {label}: {len(seeds)} of {len(SEEDS)} pairs missing; {verdict}.")
    return lines


# ---------------------------------------------------------------- the whole analysis
def run(
    results: str,
    stored_results: str,
    stored_runs: str,
    ref_seeds: list[int],
    corrections: str,
    heavy_work: str,
    out: str,
    verified: list[str] | None = None,
    require_ledger: bool = False,
) -> dict:
    """Check every input, compute everything, then write; nothing is written unless all checks pass."""
    if sorted(ref_seeds) != sorted(REF_SEEDS):  # the drawn-seed record must be the design's draw
        raise SystemExit(f"--ref-seeds must be the default_rng(20261227) draw {list(REF_SEEDS)}, not {ref_seeds}")
    new_folders, old_folders, states = find_cells(results, stored_results, ref_seeds)
    missing = missing_pairs(states)
    runs = read_new_runs(results, new_folders, require_ledger)
    stored = read_stored(stored_runs)
    apply_sleep(runs, corrections, verified or [])
    det = determinism_gate(runs, stored, old_folders)  # exits on a mismatch, before anything is analysed

    with open(heavy_work, newline="") as handle:  # DECISION (lead, 2026-12-26): cell,start,end with ISO times
        reader = csv.DictReader(handle)
        if reader.fieldnames != ["cell", "start", "end"]:  # an empty table still needs its header
            raise SystemExit(f"{heavy_work}: needs the header cell,start,end")
        entries = list(reader)
    for entry in entries:  # a garbled log must not pass as evidence
        try:
            datetime.fromisoformat(entry["start"]), datetime.fromisoformat(entry["end"])
        except (TypeError, ValueError):
            raise SystemExit(f"{heavy_work}: start and end must be ISO times, got {entry}") from None
    overlapped = {entry["cell"] for entry in entries}
    planned = {s["name"] for s in states}
    if overlapped - planned:  # a mistyped cell would silently exclude nothing
        raise SystemExit(f"{heavy_work}: unknown cells {sorted(overlapped - planned)}")

    table = pd.concat([runs, stored], ignore_index=True)  # 20 new rows and 24 stored ones
    per_run = secondaries({**new_folders, **old_folders})  # the design's descriptive secondaries
    table = table.merge(per_run, on=["arm", "seed"], how="left")
    table["lr_promo_per_game"] = table["lr_promo_median"] / table["games_per_update"]  # rate at promotion per game
    S2.cap_stage2(table, TAU)  # censored runs enter at tau with event 0
    F.add_capped(table, {k: TAU_SENS[k] for k in ("O3", "O4")}, "_sens")
    idx = np.random.default_rng(F.BOOTSTRAP_SEED).integers(0, len(SEEDS), size=(F.BOOTSTRAP_B, len(SEEDS)))
    family = stage1_family(table, idx, missing)
    bounds, decided = missingness_bounds(table, stored, states, idx)
    safety_hours = safety_stop_hours(results)
    sens = sensitivity_horizons(table, idx)
    o4, drift = concurrency(table, det, overlapped, missing)
    parts = per_seed_parts(table)
    draws = np.random.default_rng(F.BOOTSTRAP_SEED).integers(0, len(parts), size=(F.BOOTSTRAP_B, len(parts)))
    reading = reading_rule(parts, draws)
    worst = max(len(seeds) for seeds in missing.values())
    if worst > MAX_MISSING_PAIRS:
        reading["label"] = BLOCKED
    rows = {r["name"]: read_json(run_folders(r["folder_path"])[1]) for _, r in runs.iterrows()}  # learning rows
    decisions = {"reading_rule": reading, "u2g_stale": stale_trigger(family), "kl_arm": kl_trigger(runs, rows)}
    if worst > MAX_MISSING_PAIRS:
        decisions["u2g_stale"].update({"launch": False, "text": f"do not launch: contrast A is {BLOCKED}"})
    # A verdict is robust to the missing cells only if both bounds give the primary O3 label.
    robustness = {}
    for label in CONTRASTS:
        primary = family[(family["contrast"] == label) & (family["role"] == "primary")].iloc[0]["category"]
        labels_by_bound = {b["category"] for b in bounds if b["contrast"] == label}
        if not missing[label]:
            robustness[label] = "no missing pair"
        elif primary == BLOCKED:
            robustness[label] = BLOCKED
        else:
            same = labels_by_bound == {primary}
            robustness[label] = "robust to the missing data" if same else "depends on the missing data"
    decisions["missingness"] = {"pairs_missing": missing, "robustness": robustness, "bounds": decided}
    for key, pick in (
        ("reading_depends", lambda d: d["reading_rule"]["label"]),
        ("stale_depends", lambda d: d["u2g_stale"]["launch"]),
    ):
        decisions["missingness"][key] = len({pick(d) for d in decided.values()}) > 1
    stops = stopping_table(states, runs)
    counts = arm_counts(stops)
    check = round_check(runs, rows)
    print(f"diagnostic columns found: {', '.join(check['columns'])}")

    labels = o4.set_index(["set", "drift_adjusted", "contrast"])["category"]  # O4 verdicts by data set
    differs = [  # contrasts whose O4 label depends on the heavy-work cells
        c
        for c in CONTRASTS
        if labels.get(("all cells", "no", c)) != labels.get(("without heavy-work overlap", "no", c))
    ]
    ratio = drift["all cells"]["ratio"]
    notes = [
        f"Drift ratio (rerun hours over stored hours, median of {drift['all cells']['pairs']} pairs): {ratio:.4f}, "
        f"range {drift['all cells']['min']:.4f} to {drift['all cells']['max']:.4f}. It includes the instrumentation "
        "overhead (reruns at level mechanism, twins at level off).",
        f"Descriptive, drives no rule: the ratio with each pair divided by its arm's gate 4 overhead is "
        f"{drift['all cells']['ratio_without_overhead']:.4f} (an estimate of drift alone; the overhead was measured "
        "on early lessons only).",
        "O4 is secondary only (ratio outside 0.85 to 1.15)."
        if not 0.85 <= ratio <= 1.15
        else "Ratio within 0.85 to 1.15.",
        "Add four S128 references to stage 2 (ratio outside 0.9 to 1.1)."
        if not 0.9 <= ratio <= 1.1
        else "No extra S128 references needed for stage 2.",
        f"Cells that overlapped heavy work: {', '.join(sorted(overlapped)) or 'none logged'}.",
        f"O4 depends on machine load for contrast(s) {', '.join(differs)}."
        if differs
        else "O4 labels agree with and without the overlapped cells.",
    ]

    explore = {  # descriptive only
        "diagnostics": diagnostics_table(runs, rows, check["columns"]),
        "lr_exposure": lr_exposure(runs, rows),
        "cadence": cadence_table({**new_folders, **old_folders}),
    }
    if check["rounds_distinct"]:
        explore["freshness"] = freshness_table(runs, rows)
    arms = arm_table(table)
    efficiency = efficiency_table(table, {**new_folders, **old_folders})  # design section 5.3

    os.makedirs(out, exist_ok=True)  # first write happens here
    tables = {
        "runs": table.drop(columns="folder_path"),
        "contrasts": pd.concat(
            [family, sens.assign(role="sensitivity horizon", margin=np.nan), pd.DataFrame(bounds)], ignore_index=True
        ),
        "stopping": stops,
        "stopping_by_arm": counts,
        "o4_concurrency": o4,
        "per_seed": parts,
        "determinism": det,
        "arms": arms,
        "efficiency": efficiency,
        "thermal": thermal_table(results, list(runs["name"])),
        **{f"exploratory_{k}": v for k, v in explore.items()},
    }
    for name, frame in tables.items():
        frame.to_csv(os.path.join(out, f"{name}.csv"), index=False)
    with open(os.path.join(out, "decisions.json"), "w") as fh:  # the three registered readings
        json.dump({**decisions, "drift": drift, "rounds_distinct": check["rounds_distinct"]}, fh, indent=2)
    show = family.assign(
        interval_95=[S2.fmt_interval(a, b) for a, b in zip(family["L"], family["U"], strict=True)],
        p_fmt=[F.fmt_p(p) for p in family["p"]],
        holm_fmt=[F.fmt_p(p) for p in family["p_holm"]],
    )
    cols = ["contrast", "outcome", "role", "estimate", "direction", "interval_95", "p_fmt", "holm_fmt", "p_basis"]
    cols += ["category", "reading", "n_seeds"]
    lines = [
        "# Experiment 6G stage 1: exploratory screening (labels, not verdicts)",
        "",
        "Determinism gate: every reference rerun reproduced its stored run (O1, O2, O3, learning rows, genome).",
        "",
        "## Stage 1 family (Holm over the two O3 tests)",
        "",
        "A is U2g against S128g (combined effect of update frequency and policy freshness; O3 estimate is g). "
        "B is S64 against U2g (cadence bundle; O3 estimate is j = log(U2g / S64)). Positive favours the first-named "
        "arm. Intervals are unadjusted 95 percent paired t over 8 seeds.",
        "",
        F.md_table(show, cols),
        "",
        "## Reading rule",
        "",
        f"c = {reading['c']:.3f}, 95 percent bootstrap interval [{reading['lo']:.3f}, {reading['hi']:.3f}], label: "
        f"{reading['label']}. g_bar = {reading['g_bar']:.3f} (positive favours U2g over S128g), j_bar = "
        f"{reading['j_bar']:.3f} (positive favours S64 over U2g). Discarded draws: {reading['discarded_draws']} of {reading['draws']}.",
        "Draws with g_bar + j_bar <= 0 are left out, so the interval is conditional on a positive gap and may be "
        "narrower than an unconditional one.",
        "",
        F.md_table(
            parts.rename(columns={"g": "g (positive favours U2g over S128g)", "j": "j (positive favours S64 over U2g)"})
        ),
        "",
        "## Stage 2 triggers",
        "",
        f"U2g-stale: {decisions['u2g_stale']['text']}. g_bar = {decisions['u2g_stale']['g_bar']:.3f} (positive favours "
        f"U2g over S128g), interval "
        f"[{decisions['u2g_stale']['L']:.3f}, {decisions['u2g_stale']['U']:.3f}].",
        f"KL arm: S128 {decisions['kl_arm']['s128_kl']:.5g}, S64 {decisions['kl_arm']['s64_kl']:.5g}, "
        f"{'launch' if decisions['kl_arm']['launch'] else 'do not launch'}; stage 2 family size "
        f"{decisions['kl_arm']['stage2_family_size']}.",
        "",
        "## Outcomes by arm",
        "",
        F.md_table(arms),
        "",
        "Waiting before each run (ledger, descriptive; blank when not recorded):",
        "",
        F.md_table(tables["thermal"]),
        "",
        "## O4: drift and concurrency",
        "",
        *notes,
        "",
        F.md_table(
            o4,
            ["set", "drift_adjusted", "contrast", "n_seeds", "estimate", "direction", "L", "U", "category", "p_basis"],
        ),
        "",
        "## Time and efficiency (design section 5.3; descriptive)",
        "",
        "Medians over the runs that reached the criterion (n). Observed hours of the 6G arms are instrumented and "
        "potentially distorted by measurement overhead; those of s64, s128 and s128g were recorded at level off, so "
        "O4 contrasts compare across diagnostic levels. The estimated level-off hours divide each instrumented run by "
        "its arm's gate 4 overhead, measured on early lessons only and assumed constant; the range carries only the "
        "uncertainty of that ratio. Neither the estimate nor the timing benchmark establishes uninstrumented time to "
        "criterion, and no difference or equality between arms is demonstrated by these columns.",
        "",
        F.md_table(
            efficiency[efficiency["reached"]]
            .drop(columns=["seed", "reached"])
            .groupby(["arm", "diagnostic_level"], as_index=False)
            .median()
            .merge(efficiency.groupby("arm")["reached"].sum().rename("n").reset_index(), on="arm")
        ),
        "",
        "## Stopping events and missing outcomes",
        "",
        f"Scientific cap: {CAP_INTERACTIONS:,} learner decisions of training games, the same for every arm. "
        f"Safety stop used: {safety_hours:g} h of wall clock a run.",
        "",
        F.md_table(counts),
        "",
        F.md_table(stops[stops["outcome"].ne("criterion") | stops["attempt_categories"].ne("")], list(stops.columns)),
        "",
        *missingness_notes(stops, missing),
        *[f"Contrast {k} and the missing data: {v}." for k, v in robustness.items() if missing[k]],
        *bound_notes(decisions["missingness"]),
        "",
        *(
            [F.md_table(pd.DataFrame(bounds), ["contrast", "role", "estimate", "L", "U", "category", "p_basis"]), ""]
            if bounds
            else []
        ),
        "A run censored at the cap or stopped by the stall rule enters at tau with no event (the 6F stage 2 rule): it "
        "counts as a failure at tau, not as a censoring-adjusted mean.",
        "The sensitivity horizons use min(raw, tau), so a run censored early looks fast there.",
        "",
        "## Not in this file",
        "",
        "Exploratory tables (exploratory_*.csv) are descriptive only: no tests, no labels, and they cannot change "
        "anything above. There are no phase labels, so no by-phase table."
        + ("" if check["rounds_distinct"] else " FRESHNESS ANALYSIS REFUSED: rounds are blended."),
        "A null is inconclusive, not evidence of no effect. Instrumentation overhead by arm is measured before the "
        "freeze and is not checked here.",
    ]
    with open(os.path.join(out, "summary.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return {**tables, "family": family, "decisions": decisions, "drift": drift, "round_check": check}


def main() -> None:
    """Read the command line and run the analysis."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # the first docstring line as the help text
    ap.add_argument("--results", required=True)  # the 6G stage 1 run folders and ledger
    ap.add_argument("--stored-results", required=True)  # the 6F run folders
    ap.add_argument("--stored-runs", required=True)  # the 6F stage 2 runs.csv
    ap.add_argument("--ref-seeds", nargs=4, type=int, required=True)  # the drawn reference seeds, from the manifest
    ap.add_argument("--corrections", required=True)  # sleep_adjust_stage2.py's table (use its --ledger option)
    ap.add_argument("--verified", nargs="*", default=[])  # flagged cells whose power-log check passed
    ap.add_argument("--heavy-work", required=True)  # cell,start,end of logged heavy work (header only when none)
    ap.add_argument("--out", required=True)  # where the outputs go
    ap.add_argument("--require-ledger", action="store_true", help="refuse unless the ledger records clean trees")
    run(**vars(ap.parse_args()))  # writes everything or refuses
    print("done")


if __name__ == "__main__":  # run main() only when executed, not when imported
    main()
