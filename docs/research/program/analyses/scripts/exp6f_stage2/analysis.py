"""Experiment 6F, stage 2: the confirmatory comparison of S128g with S128 and S64, plus the reference-rerun checks.

Written from designs/EXP6F_STAGE2_FROZEN_PLAN.md before any stage-2 cell ran. Nothing here is tuned on outcomes.
The stage-1 module (../exp6f/analysis.py) is loaded, not copied, so every definition (how a run is read, how O1 to
O4 are built, Holm, the categories, the sign-flip and bootstrap helpers) is the stage-1 one.

Arms and runs (seed 39 to 46 is the block; the experimental unit is one training run):
  s128g   results/g_s128g_s<seed>_*   128 games per update, lesson schedule, decay 0.010 (new, stage 2)
  s128    results/f_s128_s<seed>_*    stage 1, decay 0.005 (the primary comparison)
  s64     results/f_s64_s<seed>_*     stage 1, 64 games per update (the secondary comparison)
  ref128  results/g_ref128_s<seed>_*  four stage-1 S128 cells rerun unchanged; never data in a contrast
The script refuses to run, writing nothing, unless all 12 stage-2 cells and all 16 stage-1 cells it needs are finished.

Outcomes (as stage 1): O1 solo wins of 75; O2 iterations to the criterion; O3 learner interactions to the criterion;
O4 hours to the criterion. Sign: a positive estimate favours the first-named arm (S128g): more wins, fewer iterations,
fewer interactions, fewer hours. O3 and O4 are analysed on the log of the capped value.
Horizons are fixed in advance at stage 1's values (TAU) and never recomputed from stage-2 data.

Usage:
  python3 -I analysis.py --results RESULTS_DIR --out OUT_DIR [--require-ledger]
        [--corrections CSV [CSV ...] --verified CELL [CELL ...]]
"""

import argparse  # reads the command-line options
import csv  # reads the correction tables
import importlib.util  # loads the stage-1 modules from their file paths
import json  # reads the ledgers
import math  # isfinite, to refuse bad correction values
import os  # file and folder paths
import re  # recognises run-folder names
from pathlib import Path  # the folder this file lives in

import numpy as np  # arrays and the registered random generator
import pandas as pd  # the run table
from scipy import stats  # the t distribution

HERE = Path(__file__).resolve().parent  # the folder holding this script
STAGE1_DIR = HERE.parent / "exp6f"  # the frozen stage-1 scripts


def load_module(path: Path, name: str):
    """Import a Python file from its path as a module, without running a main()."""
    spec = importlib.util.spec_from_file_location(name, path)  # where the file lives
    module = importlib.util.module_from_spec(spec)  # an empty module object
    spec.loader.exec_module(module)  # run its top level: imports, constants, function definitions
    return module  # ready to use


F = load_module(STAGE1_DIR / "analysis.py", "exp6f_stage1_analysis")  # the frozen stage-1 analysis
SLEEP = load_module(STAGE1_DIR / "analysis_o4_sleep.py", "exp6f_o4_sleep")  # its sleep wrapper (read_corrections)

SEEDS = tuple(range(39, 47))  # the registered seed set S4, the eight blocks
EARLY = [45, 43, 44, 39]  # stage-1 blocks 1 to 4, in block order
LATE = [46, 41, 40, 42]  # stage-1 blocks 5 to 8, in block order
PLAN_SEED = 20261225  # the registered seed of the drawing below
DECAY_NEW = 0.010  # lr_lesson_decay of S128g
DECAY_OLD = 0.005  # lr_lesson_decay of S128 and S64
TAU = {"O2": 2650.0, "O3": 4.75209e7, "O4": 1.7205}  # fixed horizons: iterations, interactions, hours (stage 1)
TAU_SENS = {"O2": 2650.0, "O3": 4.79615e7, "O4": 1.8195}  # stage 1's sensitivity horizons
N_FAMILY = 4  # tests in each Holm family
ALPHA = 0.05  # the registered level
ARM_PREFIX = {"s128g": "g_s128g", "ref128": "g_ref128", "s128": "f_s128", "s64": "f_s64"}  # run-name prefix of each arm
LEDGER_NAME = {"g": "exp6f_stage2.ledger.json", "f": "exp6f_stage1.ledger.json"}  # ledger file by name prefix
COMPARISONS = {  # first-named arm minus second-named arm, with the family each belongs to
    "primary": ("s128g", "s128"),
    "secondary": ("s128g", "s64"),
}
EXPLORATORY = (  # per-run quantities described, never tested
    "forced_promotions",
    "lessons_reached",
    "lesson_iterations_mean",
    "lr_promo_median",
    "lr_per_game",
    "lr_per_interaction",
    "confirmation_failures",
    "eval_share",
)


def draw_plan() -> tuple[list[int], list[str]]:
    """The registered drawing: two early and two late reference seeds, then the run order of all twelve cells."""
    rng = np.random.default_rng(PLAN_SEED)  # the registered generator
    ref = [int(s) for s in rng.choice(EARLY, 2, replace=False)]  # two from the early blocks
    ref += [int(s) for s in rng.choice(LATE, 2, replace=False)]  # then two from the late blocks
    cells = [f"g_s128g_s{s}" for s in SEEDS] + [f"g_ref128_s{s}" for s in ref]  # the twelve cells before ordering
    order = rng.permutation(len(cells))  # the run order, same generator
    return ref, [cells[i] for i in order]  # reference seeds and the ordered cell names


REF_SEEDS, RUN_ORDER = draw_plan()  # computed once, compared with the manifest in the tests


def cap_stage2(runs: pd.DataFrame, tau: dict) -> None:
    """Add capped values and event flags at the fixed horizons: a run that did not reach the criterion takes tau.

    The frozen add_capped uses min(raw, tau), which would let a stage-2 run that stopped before tau without reaching
    the criterion look fast. Here every censored run enters at tau with event 0. Stage-1 runs are unchanged by this
    rule because their censored totals are at least tau; that is asserted, not assumed.
    """
    reached = runs["reached"].to_numpy(bool)  # runs that met the criterion
    data1 = runs["arm"].isin(["s128", "s64"]).to_numpy(bool)  # the stage-1 data arms
    for key, value in tau.items():  # each time outcome
        raw = runs[key].to_numpy(float)  # the run's own value
        stage1_censored = data1 & ~reached  # stage-1 runs that never reached the criterion
        if (raw[stage1_censored] < value).any():  # a stage-1 censored run below tau would change under this rule
            raise SystemExit(f"{key}: a stage-1 censored run lies below the fixed horizon {value:g}")
        runs[key + "_capped"] = np.where(reached, np.minimum(raw, value), value)  # censored runs enter at tau
        runs[key + "_event"] = reached & (raw <= value)  # criterion seen within tau


# ---------------------------------------------------------------- finding and checking runs
def find_one(results: str, prefix: str, seed: int) -> tuple[str | None, list[str]]:
    """The one finished folder of a run (or None) and the unfinished folders beside it; refuse on two finished."""
    pattern = os.path.join(results, f"{prefix}_s{seed}_2*")  # folders carry a timestamp after the seed
    folders = [  # folders whose name has a digit right after the seed, so seed 4 never matches seed 40
        d for d in sorted(Path(results).glob(f"{prefix}_s{seed}_2*")) if re.match(rf"{prefix}_s{seed}_\d", d.name)
    ]
    folders = [str(d) for d in folders]  # plain strings, as the frozen helpers expect
    done = [d for d in folders if F.is_complete(d)]  # finished attempts only
    if len(done) > 1:  # two finished folders: the analysis will not pick one
        raise SystemExit(f"{pattern}: more than one finished folder: {done}")
    return (done[0] if done else None), [d for d in folders if d not in done]


def read_ledger(results: str, kind: str):
    """The cell entries of the stage-1 ('f') or stage-2 ('g') ledger, or None when the file is absent."""
    path = os.path.join(results, LEDGER_NAME[kind])  # written by experiments/orchestrate.py
    if not os.path.exists(path):  # no ledger
        return None
    with open(path) as fh:  # the ledger is JSON
        return json.load(fh).get("cells", {})


def check_stage2_protocol(folder: str, seed: int, decay: float):
    """Refuse unless a stage-2 S128g run has the registered settings; returns (trainer, comparison) like stage 1."""
    top_path = os.path.join(folder, "config.json")  # the top-level run config
    cfg_files = sorted(Path(folder).glob("runs/ppo*/config.json"))  # the trainer config
    if not os.path.exists(top_path) or not cfg_files:  # both are needed to check the protocol
        raise SystemExit(f"{folder}: config.json or runs/ppo*/config.json is missing")
    with open(top_path) as fh:  # read the comparison settings
        comparison = json.load(fh).get("comparison", {})  # run_comparison's settings
    with open(cfg_files[-1]) as fh:  # read the trainer settings of the last trainer config
        trainer = json.load(fh).get("trainer", {})  # the trainer's settings
    expected = {  # (where, key): required value
        ("comparison", "stall_windows"): 2,
        ("comparison", "lesson_patience"): 1000,
        ("trainer", "episodes_per_epoch"): 128,
        ("trainer", "lr_schedule"): "lesson",
        ("trainer", "lr_lesson_decay"): decay,
        ("trainer", "target_kl"): None,
        ("trainer", "seed"): seed,
    }
    for (where, key), want in expected.items():  # every registered setting
        have = (comparison if where == "comparison" else trainer).get(key, "<absent>")  # the recorded value
        if have != want:  # absent or different
            raise SystemExit(f"{folder}: {where}.{key} is {have!r}, the protocol needs {want!r}")
    for where, key in (("comparison", "confirmation_games"), ("trainer", "validation_games")):  # counts we read
        if (comparison if where == "comparison" else trainer).get(key) is None:
            raise SystemExit(f"{folder}: {where}.{key} is absent")
    return trainer, comparison


def read_corrections_many(paths: list[Path], verified: list[str]) -> dict[str, dict[str, float]]:
    """Validate and merge O4 sleep corrections from one or more tables, keyed by cell name; same rules as stage 1."""
    if not verified and paths:  # a table given with no verified cell would be ignored silently, so refuse
        raise SystemExit("--corrections needs --verified: list the cells whose power-log check passed")
    if not verified:  # no tables and no cells: nothing to correct
        return {}
    if not paths:  # cells listed but no table to take them from
        raise SystemExit("--verified needs --corrections")
    names_in = {}  # which table holds each cell
    for path in paths:  # every corrections table, in the order given
        with path.open(newline="") as handle:  # newline="" is what the csv module expects
            for row in csv.DictReader(handle):  # one row a cell
                names_in.setdefault(row["cell"], path)  # the first table that lists the cell
    out = {}  # the merged corrections
    for path in paths:  # validate each table's listed cells with the frozen stage 1 rule
        mine = [n for n in verified if names_in.get(n) == path]  # the listed cells this table holds
        if mine:  # only tables holding a listed cell are read
            out.update(SLEEP.read_corrections(path, mine))  # the frozen validation, unchanged
    lost = sorted(set(verified) - set(out))  # listed cells found in no table
    if lost:  # a listed cell with no row: refuse rather than skip it
        raise SystemExit(f"verified cells not found in any corrections table: {lost}")
    for name, fix in out.items():  # a last finite check, in case a table gave NaN through the frozen test
        if not all(math.isfinite(v) for v in fix.values()):  # NaN or infinity would poison every O4 contrast
            raise SystemExit(f"{name}: a correction value is not finite")
    return out


def lesson_durations(folder: str) -> dict[str, float]:
    """Iterations spent in each lesson of one run, from its promotions table."""
    promo = pd.read_csv(os.path.join(folder, "promotions", "promotions.csv"))  # one row a lesson
    return {str(r.lesson): float(r.iterations) for r in promo.itertuples()}  # lesson name to iterations


def collect(results: str, require_ledger: bool, corrections: dict):
    """Find and read all 28 runs; refuse (before reading anything) if a listed cell is missing or incomplete."""
    wanted = []  # (arm, seed) of every run the analysis uses
    for seed in SEEDS:  # each of the eight registered seeds
        wanted += [("s128g", seed), ("s128", seed), ("s64", seed)]  # the three data arms
    wanted += [("ref128", seed) for seed in REF_SEEDS]  # the four reference reruns
    found, problems = {}, []  # folders found, and the reasons to refuse
    for arm, seed in wanted:  # look for every run
        folder, unfinished = find_one(results, ARM_PREFIX[arm], seed)
        if folder is None:
            problems.append(
                f"{ARM_PREFIX[arm]}_s{seed}: " + ("unfinished folder " + unfinished[0] if unfinished else "missing")
            )
        else:
            found[(arm, seed)] = folder  # the single finished folder
    ledgers = {"g": read_ledger(results, "g"), "f": read_ledger(results, "f")}  # both ledgers, or None
    if require_ledger:  # the confirmatory run needs both
        for kind in ("g", "f"):
            if ledgers[kind] is None:
                problems.append(f"--require-ledger: results/{LEDGER_NAME[kind]} is missing")
    if ledgers["g"] is not None:  # a stage-2 cell must be recorded as completed
        for arm, seed in wanted:
            if arm in ("s128g", "ref128"):
                entry = ledgers["g"].get(f"{ARM_PREFIX[arm]}_s{seed}")
                if entry is None or entry.get("classification") != "completed":
                    problems.append(f"{ARM_PREFIX[arm]}_s{seed}: not completed in the stage-2 ledger")
    if problems:  # no partial analysis
        raise SystemExit("refusing to analyse; stage-2 inputs are incomplete:\n  " + "\n  ".join(problems))
    unknown = sorted(n for n in corrections if n not in {f"{ARM_PREFIX[a]}_s{s}" for a, s in found})
    if unknown:  # a listed correction that matches no run
        raise SystemExit(f"listed cells not found among the runs: {unknown}")
    rows, durations, applied = [], {}, []  # the table rows, per-lesson durations, corrected cells
    original_check = F.check_protocol  # the frozen check, used for every run that matches stage 1

    def check(cell, seed, folder):
        """Stage-2 protocol for S128g folders (decay 0.010); the frozen stage-1 check for all others."""
        if os.path.basename(folder).startswith("g_s128g_"):
            return check_stage2_protocol(folder, seed, DECAY_NEW)
        return original_check(cell, seed, folder)

    F.check_protocol = check  # read_run looks the check up in its module, so it now uses this one
    try:
        for (arm, seed), folder in sorted(found.items()):
            frozen_cell = "s64" if arm == "s64" else "s128"  # the frozen cell label that gives the right batch size
            kind = "g" if arm in ("s128g", "ref128") else "f"  # which ledger knows the run
            name = f"{ARM_PREFIX[arm]}_s{seed}"  # the orchestrator's name for the run
            ledger = None
            if ledgers[kind] is not None:  # re-key the entry under the name the frozen reader looks up
                ledger = {f"f_{frozen_cell}_s{seed}": ledgers[kind].get(name)}
                if ledger[f"f_{frozen_cell}_s{seed}"] is None:  # a ledger that does not know the cell
                    raise SystemExit(f"{folder}: cell {name} is not in the ledger")
            row, _ = F.read_run(frozen_cell, seed, folder, ledger, require_ledger)  # the frozen reader
            row["arm"], row["cell"], row["name"] = arm, arm, name  # name the arm for this analysis
            row["O4_recorded"] = row["O4"]  # hours as the runner recorded them
            if name in corrections:  # a verified, flagged cell
                fix = corrections[name]
                if abs(row["O4"] * 3600 - fix["recorded"]) > 0.5:  # the table must describe this very run
                    raise SystemExit(
                        f"{name}: table O4 {fix['recorded']} s does not match the run's {row['O4'] * 3600} s"
                    )
                row["O4"] = fix["corrected"] / 3600  # the corrected hours; the only field assigned
                applied.append(name)
            row["o4_corrected"] = name in corrections  # whether the sleep rule changed this run
            rows.append(row)
            durations[(arm, seed)] = lesson_durations(folder)
    finally:
        F.check_protocol = original_check  # leave the frozen module as it was found
    if set(applied) != set(corrections):  # every listed cell must have been used
        raise SystemExit(f"listed corrections never applied: {sorted(set(corrections) - set(applied))}")
    return pd.DataFrame(rows), durations


# ---------------------------------------------------------------- one contrast
def analysis_matrix(runs: pd.DataFrame, arm: str, key: str, suffix: str) -> np.ndarray:
    """The 8 seed values of one outcome for one arm, on the analysis scale (log for O3 and O4)."""
    sub = runs[runs.arm == arm].set_index("seed").reindex(SEEDS)  # one row a seed, in seed order
    if key == "O1":
        return sub["O1"].to_numpy(float)  # wins, as they are
    col = sub[f"{key}_capped{suffix}"].to_numpy(float)  # the capped value at the fixed horizon
    return np.log(col) if key in ("O3", "O4") else col  # O2 stays on the raw scale


def event_matrix(runs: pd.DataFrame, arm: str, key: str, suffix: str) -> np.ndarray:
    """1 where a run reached the criterion within the horizon, 0 otherwise, in seed order."""
    sub = runs[runs.arm == arm].set_index("seed").reindex(SEEDS)
    return sub[f"{key}_event{suffix}"].to_numpy(float)


def one_contrast(runs: pd.DataFrame, first: str, second: str, key: str, suffix: str, idx: np.ndarray) -> dict:
    """First minus second on one outcome: paired t, Bonferroni interval, exact sign flip and bootstrap-t interval."""
    y = np.column_stack(
        [analysis_matrix(runs, first, key, suffix), analysis_matrix(runs, second, key, suffix)]
    )  # 8 x 2
    ev = (
        None
        if key == "O1"
        else np.column_stack([event_matrix(runs, first, key, suffix), event_matrix(runs, second, key, suffix)])
    )  # events, None for the uncensored outcome
    c = np.array([1.0, -1.0])  # first minus second
    rec = F.paired_contrast(y, c, F.SIGN[key], ev)  # the frozen paired t over the 8 seeds
    d = F.SIGN[key] * (y @ c)  # the per-seed differences, positive = first arm better
    tc = stats.t.ppf(1 - ALPHA / (2 * N_FAMILY), rec["df"])  # Bonferroni critical value for 4 tests
    lo, hi, _ = F.boot_t(y, c, F.SIGN[key], "paired", idx)  # seed-resampling bootstrap-t interval
    bad = rec["degenerate"]  # nothing to estimate from
    rec.update(  # add the stage 2 fields to the frozen record: labels, extra intervals, per-seed detail
        {
            "outcome": key,
            "first": first,
            "second": second,
            "n_seeds": len(d),
            "margin": F.MARGIN[key],
            "units": F.UNITS[key],
            "bonferroni_L": np.nan if bad else rec["estimate"] - tc * rec["se"],
            "bonferroni_U": np.nan if bad else rec["estimate"] + tc * rec["se"],
            "p_signflip": np.nan if bad else F.exact_signflip_p(d),
            "boot_L": np.nan if bad else lo,
            "boot_U": np.nan if bad else hi,
            "ratio_first_over_second": float(np.exp(-rec["estimate"])) if key in ("O3", "O4") else np.nan,
            "seeds_first_better": int((d > 0).sum()),
            "seed_diffs": ";".join(f"{v:.6g}" for v in d),
        }
    )
    return rec


def stage_reading(cat: str) -> str:
    """The reporting-standard reading of a category: what is established, beyond threshold, equivalence, or neither."""
    if cat == F.NOT_ESTIMABLE:
        return "unsupported: not estimable"
    if cat[0] in "13":  # a non-zero effect at Holm
        text = "non-zero established"
        if "meaningful at the lower bound" in cat or "harm of at least the threshold" in cat:
            text += "; beyond threshold established (registered sub-label)"
        if "equivalent" in cat:
            text += "; equivalence to within the margin (registered sub-label)"
        return text
    if cat[0] == "2":
        return "non-zero established; equivalence to within the margin (category 2)"
    if cat[0] == "5":
        return "equivalence (category 5)"
    if cat[0] == "4":  # categories 4a, 4b, 4c
        return "inconclusive"
    raise ValueError(f"unrecognised category {cat!r}")  # never guess a reading for a label the rules do not define


def family(runs: pd.DataFrame, first: str, second: str, label: str, suffix: str, idx: np.ndarray) -> pd.DataFrame:
    """The four outcome contrasts of one comparison, Holm over the four, with categories and readings."""
    recs = [one_contrast(runs, first, second, key, suffix, idx) for key in F.OUTCOMES]  # O1 to O4
    for rec, p_h in zip(recs, F.holm([r["p"] for r in recs]), strict=True):  # Holm over the family of four
        rec["p_holm"] = float(p_h)
        rec["family"] = label
        rec["category"] = F.categorise(rec, rec["margin"], rec["p_holm"])  # stage 1's category rules
        rec["reading"] = stage_reading(rec["category"])
        rec["nonzero_detected_holm"] = bool(not rec["degenerate"] and rec["p_holm"] < ALPHA)
        rec["interval_beyond_margin"] = bool(
            not rec["degenerate"] and (rec["L"] >= rec["margin"] or rec["U"] <= -rec["margin"])
        )
        rec["interval_within_margin"] = bool(
            not rec["degenerate"] and (-rec["margin"] < rec["L"] and rec["U"] < rec["margin"])
        )
    return pd.DataFrame(recs)


def sensitivity(runs: pd.DataFrame, idx: np.ndarray) -> pd.DataFrame:
    """O3 and O4 contrasts under stage 1's sensitivity horizons: labelled sensitivity, no Holm, no verdict."""
    recs = []
    for label, (first, second) in COMPARISONS.items():
        for key in ("O3", "O4"):
            rec = one_contrast(runs, first, second, key, "_sens", idx)  # the same contrast, other horizon
            rec.update({"family": f"sensitivity-horizon ({label})", "p_holm": np.nan, "tau": TAU_SENS[key]})
            recs.append(rec)
    return pd.DataFrame(recs)


# ---------------------------------------------------------------- checks on the reference reruns
def determinism_check(runs: pd.DataFrame) -> pd.DataFrame:
    """Compare each reference rerun with its stage-1 S128 twin: O1, O2, O3 equal; hours ratio reported."""
    rows = []
    for seed in REF_SEEDS:  # the four rerun seeds
        ref = runs[(runs.arm == "ref128") & (runs.seed == seed)].iloc[0]  # the rerun
        old = runs[(runs.arm == "s128") & (runs.seed == seed)].iloc[0]  # its stage-1 twin
        rows.append(
            {
                "seed": seed,
                "iterations_stage1": old["O2"],
                "iterations_rerun": ref["O2"],
                "O1_equal": bool(ref["O1"] == old["O1"]),
                "O2_equal": bool(ref["O2"] == old["O2"]),
                "O3_equal": bool(ref["O3"] == old["O3"]),
                "hours_stage1": old["O4"],
                "hours_rerun": ref["O4"],
                "hours_ratio": ref["O4"] / old["O4"],
                "hours_ratio_recorded": ref["O4_recorded"] / old["O4_recorded"],
            }
        )
    out = pd.DataFrame(rows)
    out["all_equal"] = out["O1_equal"] & out["O2_equal"] & out["O3_equal"]  # the determinism verdict of a pair
    return out


def drift_adjusted_o4(runs: pd.DataFrame, ratio: float, idx: np.ndarray) -> pd.DataFrame:
    """O4 contrasts with the stage-1 S128 and S64 hours scaled by the drift ratio, capped at the fixed tau_4 again."""
    adj = runs.copy()  # leave the real table alone
    old = adj["arm"].isin(["s128", "s64"])  # stage-1 data arms
    adj.loc[old, "O4"] = adj.loc[old, "O4"] * ratio  # the scaling; reached flags are unchanged
    cap_stage2(adj, {"O4": TAU["O4"]})  # capped and event columns recomputed at the fixed horizon
    recs = []
    for label, (first, second) in COMPARISONS.items():
        rec = one_contrast(adj, first, second, "O4", "", idx)
        rec.update({"family": f"drift-adjusted O4 ({label})", "p_holm": np.nan, "drift_ratio": ratio})
        recs.append(rec)
    return pd.DataFrame(recs)


def exploratory(runs: pd.DataFrame, durations: dict) -> pd.DataFrame:
    """Descriptive means by arm for per-run quantities and per-lesson durations; S128g against the reruns."""
    rows = []
    for metric in EXPLORATORY:
        row = {"quantity": metric}
        for arm in ("s128g", "s128", "s64"):  # the three data arms, eight seeds each
            row[arm] = float(np.nanmean(runs.loc[runs.arm == arm, metric]))
        refs = runs[runs.arm == "ref128"].set_index("seed")[metric]  # the four reruns
        mine = runs[runs.arm == "s128g"].set_index("seed").loc[refs.index, metric]  # S128g at those seeds
        row["s128g_at_ref_seeds"] = float(np.nanmean(mine))
        row["ref128"] = float(np.nanmean(refs))
        row["s128g_minus_ref128"] = row["s128g_at_ref_seeds"] - row["ref128"]
        rows.append(row)
    lessons = [x for x in F.LESSONS if any(x in d for d in durations.values())]  # canonical order, only those seen
    for lesson in lessons:  # iterations spent in each lesson, over the runs that entered it
        row = {"quantity": f"iterations in lesson: {lesson}"}
        for arm in ("s128g", "s128", "s64", "ref128"):
            vals = [d[lesson] for (a, _), d in durations.items() if a == arm and lesson in d]
            row[arm] = float(np.mean(vals)) if vals else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def confirmation_quantities(primary: pd.DataFrame) -> dict:
    """The quantities of the prospective confirmation criteria; the decision itself is left to the owner."""
    o3 = primary[primary.outcome == "O3"].iloc[0]  # the primary O3 contrast
    o1 = primary[primary.outcome == "O1"].iloc[0]  # the primary O1 contrast
    m = o3["margin"]  # log 1.25
    cat = o3["category"]  # the registered category label of the primary O3 contrast
    if cat != F.NOT_ESTIMABLE and cat[0] not in "12345":  # only the registered categories may drive the criteria
        raise ValueError(f"unrecognised O3 category {cat!r}")
    a = bool(cat[0] in "13")  # (a) non-zero at Holm, improvement or harm
    b = bool(abs(o3["estimate"]) >= m and cat[0] == "4")  # (b) estimate at least the margin, interval inconclusive
    c = bool(o1["nonzero_detected_holm"])  # (c) O1 non-zero at Holm
    not_a = bool(cat[0] == "5")  # no recommendation if O3 is category 5 ...
    not_b = bool(abs(o3["estimate"]) < m / 2 and o3["L"] > -m and o3["U"] < m)  # ... or small with the interval inside
    return {
        "O3 category": cat,
        "O3 estimate (log)": float(o3["estimate"]),
        "O3 unadjusted 95% interval": (float(o3["L"]), float(o3["U"])),
        "O3 margin (log 1.25)": float(m),
        "(a) O3 non-zero at Holm (category 1 or 3)": a,
        "(b) O3 estimate at least the margin, interval inconclusive": b,
        "(c) O1 non-zero at Holm": c,
        "any of (a), (b), (c) holds": bool(a or b or c),
        "O3 is category 5": not_a,
        "O3 estimate under half the margin and interval excludes the margin both ways": not_b,
        "no-recommendation condition holds": bool(not_a or not_b),
    }


# ---------------------------------------------------------------- writing
def fmt_interval(lo, hi) -> str:
    """An interval as text, blank when not estimable."""
    return "" if lo is None or np.isnan(lo) or np.isnan(hi) else f"[{lo:.4g}, {hi:.4g}]"


def contrast_table(df: pd.DataFrame) -> str:
    """One comparison family as a markdown table."""
    show = df.assign(  # add formatted text columns: three intervals and three p-values
        interval_95=[fmt_interval(a, b) for a, b in zip(df.L, df.U, strict=True)],
        bonferroni_interval=[fmt_interval(a, b) for a, b in zip(df.bonferroni_L, df.bonferroni_U, strict=True)],
        bootstrap_interval=[fmt_interval(a, b) for a, b in zip(df.boot_L, df.boot_U, strict=True)],
        p_fmt=[F.fmt_p(p) for p in df.p],
        holm_fmt=[F.fmt_p(p) for p in df.p_holm],
        flip_fmt=[F.fmt_p(p) for p in df.p_signflip],
    )
    cols = [
        "outcome",
        "estimate",
        "interval_95",
        "p_fmt",
        "holm_fmt",
        "category",
        "reading",
    ]  # the primary reading first
    cols += ["bonferroni_interval", "flip_fmt", "bootstrap_interval", "seeds_first_better"]
    return F.md_table(show, cols)


def write_outputs(out: str, runs, primary, secondary, extra, det, drift, expl, crit, ratio, registered) -> None:
    """Write runs.csv, contrasts.csv, determinism.csv, exploratory.csv and summary.md."""
    os.makedirs(out, exist_ok=True)  # the output folder
    runs.to_csv(os.path.join(out, "runs.csv"), index=False)  # one row a run
    every = pd.concat([primary, secondary, extra, drift], ignore_index=True)  # all contrast rows
    every["determinism_ok"] = bool(det.all_equal.all())  # False marks contrasts that are not confirmatory
    every["registered_corrections"] = registered  # False when the stage-1 S64 correction was not applied
    every.to_csv(os.path.join(out, "contrasts.csv"), index=False)  # every contrast row in one table
    det.to_csv(os.path.join(out, "determinism.csv"), index=False)  # the reference-rerun comparison
    expl.to_csv(os.path.join(out, "exploratory.csv"), index=False)  # descriptives without verdicts
    banners = []  # warnings that go on the first lines
    if not det.all_equal.all():  # a reference rerun did not reproduce stage 1
        banners.append(
            "**DETERMINISM MISMATCH: the reference reruns "
            f"{det.loc[~det.all_equal, 'seed'].tolist()} differ from stage 1 on O1, O2 or O3. Stop and take this to the "
            "owner. The stage-1 S128 and S64 controls are not verified reproducible; the contrasts below are NOT "
            "confirmatory until the owner decides.**"
        )
    if not registered:  # the registered stage 1 correction is missing
        banners.append("**NON-REGISTERED RUN: the f_s64_s45 stage-1 correction was not applied.**")
    det_lines = [  # the determinism and drift section of summary.md, line by line
        "## Determinism and machine drift (reference reruns; never data in a contrast)",
        "",
        F.md_table(det),
        "",
        "Determinism: "
        + ("every rerun matches stage 1 on O1, O2 and O3." if det.all_equal.all() else "MISMATCH, see the banner."),
        (
            f"Median hours ratio, rerun over stage 1, from the {int(det.all_equal.sum())} matching pair(s) (O4 as "
            f"analysed): {ratio:.4f}. Median of their recorded (uncorrected) ratios: "
            f"{float(np.median(det.loc[det.all_equal, 'hours_ratio_recorded'])):.4f}."
            if det.all_equal.any()
            else "No reference pair matches stage 1, so no drift ratio is computed and the drift-adjusted O4 is skipped."
        ),
        "The power-log check on the reference cells must pass before either drift ratio is relied on.",
        "",
    ]
    lines = [  # summary.md in order: banners, determinism, both families, sensitivities, criteria, limits
        *([*banners, ""] if banners else []),
        "# Experiment 6F stage 2: S128g against S128 and S64",
        "",
        *det_lines,
        f"Eight seeds ({SEEDS[0]} to {SEEDS[-1]}), one training run per seed and arm; the seed is the block. Positive "
        "estimates favour S128g (more wins, fewer iterations, interactions or hours). O3 and O4 are differences in log "
        "capped value; `ratio_first_over_second` in contrasts.csv is S128g over the comparison arm (below 1 is faster).",
        "",
        f"Fixed horizons (stage 1 values, not recomputed): tau_2 = {TAU['O2']:g} iterations, tau_3 = {TAU['O3']:g} "
        f"interactions, tau_4 = {TAU['O4']:g} h. Sensitivity horizons: tau_3 = {TAU_SENS['O3']:g}, tau_4 = {TAU_SENS['O4']:g}.",
        "Runs censored at the cap: "
        + ", ".join(f"{a} {int((~runs[runs.arm == a].reached).sum())}" for a in ARM_PREFIX)
        + ".",
        f"Runs with an O4 sleep correction applied: {', '.join(runs.loc[runs.o4_corrected, 'name']) or 'none'}.",
        "",
        "## Primary family: S128g - S128 (confirmatory, Holm over 4, alpha 0.05)",
        "",
        "Intervals are unadjusted 95% paired-t (7 df). The Bonferroni interval, exact sign-flip p (smallest attainable "
        "2/256 = 0.0078) and bootstrap-t interval are additional and labelled so.",
        "",
        contrast_table(primary),
        "",
        "## Secondary family: S128g - S64 (confirmatory, secondary; Holm over its own 4; does not drive the reading)",
        "",
        contrast_table(secondary),
        "",
        "## Drift-adjusted O4 (sensitivity: stage-1 S128 and S64 hours scaled by the median ratio, re-capped at tau_4; "
        "applying the S128 ratio to S64 is an assumption)",
        "",
        contrast_table(drift.assign(category="", reading="")) if len(drift) else "Skipped: no matching reference pair.",
        "",
        "## Sensitivity horizons (O3, O4; no Holm, no verdict)",
        "",
        contrast_table(extra.assign(category="", reading="")),
        "",
        "## Exploratory descriptives (unadjusted, no verdicts)",
        "",
        F.md_table(expl),
        "",
        "## Confirmation criteria (quantities only; the owner decides)",
        "",
        *[f"- {k}: {v}" for k, v in crit.items()],
        "",
        "What stage 2 cannot isolate: matching decay per training game, not per environment interaction; S128g vs S128 "
        "changes only the decay magnitude at 128 games; evaluation cadence, curriculum patience in games, update "
        "frequency and policy lag are confounded in S128g vs S64. Inconclusive is not equivalence.",
    ]
    with open(os.path.join(out, "summary.md"), "w") as fh:  # write the summary as one text file
        fh.write("\n".join(lines) + "\n")


def run(results: str, out: str, require_ledger: bool = False, corrections: dict | None = None) -> dict:
    """Read the runs, apply the fixed horizons, compute every contrast and check, write the outputs, return the tables."""
    corrections = corrections or {}  # no corrections means an empty mapping
    registered = "f_s64_s45" in corrections  # the registered analysis applies stage 1's S64 correction
    if require_ledger and not registered:  # the confirmatory command must include it
        raise SystemExit("--require-ledger: the f_s64_s45 stage-1 O4 correction must be among the applied corrections")
    runs, durations = collect(results, require_ledger, corrections)  # refuses on anything missing
    runs["order"] = runs["start_time"].rank(method="first").astype(int)  # 1 = the first run to start
    cap_stage2(runs, TAU)  # capped values and event flags at the fixed horizons (censored runs enter at tau)
    F.add_capped(
        runs, {k: TAU_SENS[k] for k in ("O3", "O4")}, "_sens"
    )  # sensitivity horizons: stage 1 formula, min(raw, tau)
    rng = np.random.default_rng(F.BOOTSTRAP_SEED)  # the registered bootstrap generator
    idx = rng.integers(0, len(SEEDS), size=(F.BOOTSTRAP_B, len(SEEDS)))  # shared seed resamples
    primary = family(runs, *COMPARISONS["primary"], "primary", "", idx)  # S128g - S128, Holm over 4
    secondary = family(runs, *COMPARISONS["secondary"], "secondary", "", idx)  # S128g - S64, Holm over its own 4
    extra = sensitivity(runs, idx)  # the sensitivity horizons, no verdicts
    det = determinism_check(runs)  # reference reruns against stage 1
    good = det[det.all_equal]  # only pairs that reproduced stage 1 exactly say anything about drift
    ratio = float(np.median(good["hours_ratio"])) if len(good) else float("nan")  # the machine-drift ratio
    drift = drift_adjusted_o4(runs, ratio, idx) if len(good) else pd.DataFrame()  # skipped when no pair matches
    expl = exploratory(runs, durations)  # descriptive tables
    crit = confirmation_quantities(primary)  # the prospective confirmation quantities
    write_outputs(out, runs, primary, secondary, extra, det, drift, expl, crit, ratio, registered)
    if not det.all_equal.all():  # the determinism section first, on the console too
        print(F.md_table(det))  # show the mismatching pairs
        print("DETERMINISM MISMATCH: stop and take this to the owner; the contrasts are not confirmatory.")
    return {  # every table, for the tests and for callers
        "runs": runs,
        "primary": primary,
        "secondary": secondary,
        "extra": extra,
        "determinism": det,
        "drift": drift,
        "ratio": ratio,
        "criteria": crit,
        "registered": registered,
    }


def main() -> None:
    """Parse the options, validate any O4 corrections, and run the analysis."""
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])  # the first docstring line as the help text
    ap.add_argument("--results", required=True)  # the folder holding the f_* and g_* runs and the ledgers
    ap.add_argument("--out", required=True)  # where the outputs go
    ap.add_argument("--require-ledger", action="store_true", help="refuse without clean, matching ledger entries")
    ap.add_argument("--corrections", nargs="+", type=Path, default=[], help="sleep_adjust.py tables (stage 1, stage 2)")
    ap.add_argument("--verified", nargs="+", default=[], help="cells whose power-log check passed")
    a = ap.parse_args()  # read the command line
    corrections = read_corrections_many(a.corrections, a.verified)  # same validation as analysis_o4_sleep.py
    run(a.results, a.out, a.require_ledger, corrections)  # writes everything or refuses
    print(f"wrote {a.out}")  # say where the outputs went


if __name__ == "__main__":  # run main() only when executed, not when imported
    main()
