"""Tests for the experiment 6F stage 2 analysis script, on tiny synthetic run folders (no training, no process pools)."""

# Writes the synthetic run folders and the correction tables.
import csv

# Loads the analysis script from its path (it lives under docs/, not in a package).
import importlib.util

# Writes config, summary and ledger files.
import json

# Paths.
from pathlib import Path

# Arrays and the noise that makes the eight seeds differ.
import numpy as np

# Test runner features.
import pytest

# Reads the manifest to compare its order with the script's drawing.
import yaml

# The repository root, two folders above this file.
ROOT = Path(__file__).resolve().parents[1]
# The script under test.
SCRIPT = ROOT / "docs/research/program/analyses/scripts/exp6f_stage2/analysis.py"
# Load it as a module.
SPEC = importlib.util.spec_from_file_location("exp6f_stage2_analysis", SCRIPT)
S2 = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(S2)

# Iterations to the criterion at seed offset 0, by arm: S128g is the faster arm in the default data.
BASE_ITER = {"s128g": 800, "s128": 1000, "s64": 1200, "ref128": 1000}
# Solo wins of 75 by arm.
BASE_WINS = {"s128g": 45, "s128": 30, "s64": 25, "ref128": 30}
# Training games per update by arm.
GAMES = {"s128g": 128, "s128": 128, "s64": 64, "ref128": 128}
# Lesson decay by arm.
DECAY = {"s128g": 0.010, "s128": 0.005, "s64": 0.005, "ref128": 0.005}
# Folder-name prefix by arm.
PREFIX = S2.ARM_PREFIX


def noise(arm: str, seed: int) -> int:
    """A small deterministic offset so the eight seeds differ; the reference reruns share their twin's offset."""
    twin = "s128" if arm == "ref128" else arm  # a rerun is the same run as its stage-1 twin
    return int(np.random.default_rng(1000 * (seed - 38) + len(twin)).integers(0, 40))


def write_run(root: Path, arm: str, seed: int, **tweak) -> str:
    """Write one finished synthetic run folder (results.csv, learning.json, configs, promotions) and return its name."""
    name = f"{PREFIX[arm]}_s{seed}"  # the orchestrator's name
    folder = root / f"{name}_20261226_100000"
    (folder / "runs/ppo_x").mkdir(parents=True)
    (folder / "promotions").mkdir()
    n = noise(arm, seed)  # the seed's offset
    reached = tweak.get("reached", True)  # does the run meet the criterion?
    t = tweak.get("iterations", BASE_ITER[arm] + n if reached else 3150)  # iterations, or the cap when censored
    per_iter = tweak.get("decisions", 10000 + 3 * n if reached else 16000)  # learner decisions an iteration
    hours = tweak.get("hours", t * 3.0 / 3600 if reached else 2.0)  # O4 in hours
    wins = tweak.get("wins", BASE_WINS[arm] + n % 7)  # solo wins of 75
    rows = [
        {
            "lesson": "survive" if i < t // 2 else "survive the rules",
            "val_win_rate": 0.5,
            "extra_learning_rate": 0.001,
            "extra_learner_decisions": per_iter,
            "extra_game_ticks": per_iter,
            "extra_validation_game_ticks": 400,
            "cumulative_seconds": hours * 3600 * (i + 1) / t,
            "seconds": 3.0,
        }
        for i in range(t)
    ]
    (folder / "runs/ppo_x/learning.json").write_text(json.dumps(rows))
    trainer = {
        "episodes_per_epoch": GAMES[arm],
        "lr_schedule": "lesson",
        "lr_lesson_decay": tweak.get("decay", DECAY[arm]),
        "target_kl": None,
        "seed": seed,
        "validation_games": 6,
    }
    (folder / "runs/ppo_x/config.json").write_text(json.dumps({"trainer": trainer}))
    comparison = {"stall_windows": 2, "lesson_patience": 1000, "confirmation_games": 60}
    (folder / "config.json").write_text(json.dumps({"comparison": comparison}))
    header = "reached_criterion,iterations_to_criterion,seconds_to_criterion,train_seconds,tournament_win_rate,population_win_rate"
    line = f"{reached},{t},{hours * 3600},{hours * 3600},{wins / 75},0.3"
    (folder / "results.csv").write_text(header + "\n" + line + "\n")
    (folder / "summary.json").write_text("{}")
    (folder / "complete.json").write_text("{}")
    promo = "variant,lesson,entered,iterations,attempts,confirmed,exit\n"
    promo += f"ppo,survive,0,{t // 2},2,1,merit\nppo,survive the rules,{t // 2},{t - t // 2},1,1,still there\n"
    (folder / "promotions/promotions.csv").write_text(promo)
    return name


def build(tmp_path: Path, tweaks: dict | None = None, skip: tuple = ()) -> Path:
    """Write all 28 runs and both ledgers; `tweaks` maps a run name to write_run keywords, `skip` names runs left out."""
    tweaks = tweaks or {}
    root = tmp_path / "results"
    root.mkdir()
    ledgers = {"g": {}, "f": {}}  # the two ledgers' cell entries
    wanted = [(a, s) for s in S2.SEEDS for a in ("s128g", "s128", "s64")] + [("ref128", s) for s in S2.REF_SEEDS]
    for arm, seed in wanted:
        name = f"{PREFIX[arm]}_s{seed}"
        if name in skip:
            continue
        write_run(root, arm, seed, **tweaks.get(name, {}))
        entry = {"folder": f"/x/{name}_20261226_100000", "dirty": False, "commit": "abc", "classification": "completed"}
        ledgers["g" if arm in ("s128g", "ref128") else "f"][name] = entry
    (root / "exp6f_stage2.ledger.json").write_text(json.dumps({"cells": ledgers["g"]}))
    (root / "exp6f_stage1.ledger.json").write_text(json.dumps({"cells": ledgers["f"]}))
    return root


def s64_fix() -> dict:
    """The stage-1 f_s64_s45 correction for the synthetic data: 100 s suspended from the recorded O4."""
    recorded = (BASE_ITER["s64"] + noise("s64", 45)) * 3.0  # seconds, as write_run records them
    return {"f_s64_s45": {"recorded": recorded, "corrected": recorded - 100.0}}


def test_the_registered_drawing_matches_the_manifest():
    manifest = yaml.safe_load((ROOT / "experiments/manifests/exp6f_stage2.yaml").read_text())
    assert [c["name"] for c in manifest["cells"]] == S2.RUN_ORDER
    refs = sorted(c["seed"] for c in manifest["cells"] if c["group"] == "g_ref128")
    assert refs == sorted(S2.REF_SEEDS)
    # Two reference seeds from the early blocks and two from the late blocks.
    assert len([s for s in S2.REF_SEEDS if s in S2.EARLY]) == 2
    assert len([s for s in S2.REF_SEEDS if s in S2.LATE]) == 2


def test_two_holm_families_of_four_and_the_sign_convention(tmp_path):
    root = build(tmp_path)
    out = S2.run(str(root), str(tmp_path / "out"), require_ledger=True, corrections=s64_fix())
    for label, table in (("primary", out["primary"]), ("secondary", out["secondary"])):
        assert list(table.outcome) == ["O1", "O2", "O3", "O4"]  # a family of four
        assert (table.family == label).all()
        assert np.allclose(table.p_holm, S2.F.holm(list(table.p)))  # Holm over exactly these four
        assert (table.p_holm >= table.p - 1e-12).all()
        assert (table.estimate > 0).all()  # S128g is better on every outcome, so every estimate is positive
        assert (table.seeds_first_better == 8).all()
    assert (out["primary"].ratio_first_over_second.dropna() < 1).all()  # fewer interactions and hours: ratio below 1
    assert list(out["primary"].second) == ["s128"] * 4 and list(out["secondary"].second) == ["s64"] * 4
    # The written files exist and the contrasts file holds both families.
    contrasts = (tmp_path / "out/contrasts.csv").read_text()
    assert "primary" in contrasts and "secondary" in contrasts
    assert (tmp_path / "out/summary.md").exists() and (tmp_path / "out/runs.csv").exists()


def test_a_worse_s128g_gives_negative_estimates(tmp_path):
    worse = {f"g_s128g_s{s}": {"iterations": 1400 + noise("s128g", s), "wins": 10} for s in S2.SEEDS}
    out = S2.run(str(build(tmp_path, worse)), str(tmp_path / "out"))
    prim = out["primary"].set_index("outcome")
    assert prim.loc["O1", "estimate"] < 0 and prim.loc["O2", "estimate"] < 0  # more iterations is worse


def test_fixed_horizons_are_used_and_a_censored_run_is_capped(tmp_path):
    censored = {"f_s128_s39": {"reached": False}}  # one stage-1 S128 run that never reached the criterion
    out = S2.run(str(build(tmp_path, censored)), str(tmp_path / "out"))
    runs = out["runs"].set_index("name")
    row = runs.loc["f_s128_s39"]
    assert (row.O2_capped, row.O3_capped, row.O4_capped) == (2650.0, 4.75209e7, 1.7205)  # the fixed tau, not the run's
    assert not row.O2_event and not row.O3_event and not row.O4_event  # censored: no event
    assert row.O2 == 3150 and row.O3 > 4.75209e7 and row.O4 == 2.0  # the raw values are kept in runs.csv
    # The frozen rule would have used the censored run's own totals, which differ from the fixed horizons.
    recomputed = S2.F.horizons(out["runs"])
    assert recomputed["O2"] != 2650.0 and recomputed["O4"] != 1.7205
    # A run that reached the criterion is never changed by the cap when it is below tau.
    other = runs.loc["g_s128g_s39"]
    assert other.O3_capped == other.O3 and other.O2_capped == other.O2


def test_sensitivity_horizons_are_stage_ones(tmp_path):
    out = S2.run(str(build(tmp_path, {"f_s128_s39": {"reached": False}})), str(tmp_path / "out"))
    assert set(out["extra"].tau) == {4.79615e7, 1.8195}
    assert (
        out["runs"].set_index("name").loc["f_s128_s39", ["O3_capped_sens", "O4_capped_sens"]] == [4.79615e7, 1.8195]
    ).all()


def test_a_missing_cell_is_refused_and_nothing_is_written(tmp_path):
    root = build(tmp_path, skip=("g_s128g_s41",))
    with pytest.raises(SystemExit) as err:
        S2.run(str(root), str(tmp_path / "out"))
    assert "g_s128g_s41: missing" in str(err.value)
    assert not (tmp_path / "out").exists()  # no partial analysis


def test_an_unfinished_cell_is_refused(tmp_path):
    root = build(tmp_path)
    for p in root.glob("g_ref128_s39_*/complete.json"):
        p.unlink()
    for p in root.glob("g_ref128_s39_*/summary.json"):
        p.unlink()
    with pytest.raises(SystemExit) as err:
        S2.run(str(root), str(tmp_path / "out"))
    assert "g_ref128_s39" in str(err.value) and "unfinished" in str(err.value)


def test_a_wrong_decay_is_refused(tmp_path):
    root = build(tmp_path, {"g_s128g_s40": {"decay": 0.005}})
    with pytest.raises(SystemExit) as err:
        S2.run(str(root), str(tmp_path / "out"))
    assert "lr_lesson_decay" in str(err.value)


def test_the_determinism_check_passes_on_identical_reruns_and_flags_a_mismatch(tmp_path):
    (tmp_path / "a").mkdir()
    ok = S2.run(str(build(tmp_path / "a")), str(tmp_path / "out_a"))
    assert ok["determinism"].all_equal.all() and len(ok["determinism"]) == 4
    assert "every rerun matches" in (tmp_path / "out_a/summary.md").read_text()
    seed = S2.REF_SEEDS[0]
    bad = {f"g_ref128_s{seed}": {"decisions": 12345}}  # a different O3 for one rerun
    (tmp_path / "b").mkdir()
    out = S2.run(str(build(tmp_path / "b", bad)), str(tmp_path / "out_b"))
    det = out["determinism"].set_index("seed")
    assert not det.loc[seed, "O3_equal"] and not det.loc[seed, "all_equal"]
    assert det.drop(seed).all_equal.all()
    assert "MISMATCH" in (tmp_path / "out_b/summary.md").read_text()


def test_the_drift_ratio_scales_stage_one_hours(tmp_path):
    slow = {f"g_ref128_s{s}": {"hours": (1000 + noise("s128", s)) * 3.0 * 1.2 / 3600} for s in S2.REF_SEEDS}
    out = S2.run(str(build(tmp_path, slow)), str(tmp_path / "out"))
    assert out["ratio"] == pytest.approx(1.2, rel=1e-9)  # reruns 20 percent slower
    assert (out["drift"].drift_ratio == out["ratio"]).all() and len(out["drift"]) == 2


def write_table(path: Path, rows: list[dict]) -> None:
    """Write a sleep_adjust.py style correction table."""
    cols = ["cell", "reached_criterion", "o4_recorded_s", "suspended_s", "flagged", "sub_threshold", "o4_corrected_s"]
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)


def test_the_o4_correction_is_applied_only_to_listed_cells(tmp_path):
    root = build(tmp_path)
    plain = S2.run(str(root), str(tmp_path / "out0"))["runs"].set_index("name")
    rec = float(plain.loc["f_s64_s45", "O4"]) * 3600  # the stage-1 S64 run that stage 1 corrected
    rows = [
        {"cell": "f_s64_s45", "reached_criterion": True, "o4_recorded_s": round(rec, 1), "suspended_s": 100.0,
         "flagged": True, "sub_threshold": False, "o4_corrected_s": round(rec - 100.0, 1)},
        {"cell": "f_s64_s46", "reached_criterion": True, "o4_recorded_s": 1.0, "suspended_s": 0.0,
         "flagged": False, "sub_threshold": False, "o4_corrected_s": 1.0},
    ]  # fmt: skip
    table = tmp_path / "corr.csv"
    write_table(table, rows)
    fixes = S2.read_corrections_many([table], ["f_s64_s45"])  # only the listed cell
    assert set(fixes) == {"f_s64_s45"}
    runs = S2.run(str(root), str(tmp_path / "out1"), corrections=fixes)["runs"].set_index("name")
    assert runs.loc["f_s64_s45", "O4"] * 3600 == pytest.approx(rec - 100.0, abs=0.2)
    assert runs.loc["f_s64_s45", "O4_recorded"] * 3600 == pytest.approx(rec)
    others = runs.drop("f_s64_s45")
    assert (others.O4 == plain.drop("f_s64_s45").O4).all()  # no other run changed
    assert list(runs.index[runs.o4_corrected]) == ["f_s64_s45"]


def test_a_correction_table_is_validated_like_stage_one(tmp_path):
    table = tmp_path / "corr.csv"
    write_table(table, [{"cell": "f_s64_s46", "reached_criterion": True, "o4_recorded_s": 1.0, "suspended_s": 0.0,
                         "flagged": False, "sub_threshold": False, "o4_corrected_s": 1.0}])  # fmt: skip
    with pytest.raises(SystemExit):
        S2.read_corrections_many([table], ["f_s64_s46"])  # not a flagged cell
    with pytest.raises(SystemExit):
        S2.read_corrections_many([table], ["f_s64_s99"])  # in no table
    with pytest.raises(SystemExit):
        S2.read_corrections_many([], ["f_s64_s46"])  # no table at all
    with pytest.raises(SystemExit):
        S2.read_corrections_many([table], [])  # a table with no verified cell would otherwise be ignored silently


def test_an_unrecognised_category_is_refused_not_read_as_inconclusive():
    assert S2.stage_reading("4a inconclusive") == "inconclusive"  # a registered label still reads normally
    with pytest.raises(ValueError):
        S2.stage_reading("6 something new")  # a label the rules do not define is an error, never a default


def test_a_listed_cell_that_matches_no_run_is_refused(tmp_path):
    root = build(tmp_path)
    with pytest.raises(SystemExit):
        S2.run(str(root), str(tmp_path / "out"), corrections={"f_s64_s99": {"recorded": 1.0, "corrected": 0.5}})


def test_confirmation_quantities_are_computed_and_the_decision_is_left_open(tmp_path):
    out = S2.run(str(build(tmp_path)), str(tmp_path / "out"))
    crit = out["criteria"]
    assert isinstance(crit["any of (a), (b), (c) holds"], bool)
    assert crit["O3 category"] == out["primary"].set_index("outcome").loc["O3", "category"]
    assert "owner decides" in (tmp_path / "out/summary.md").read_text()


def test_a_run_censored_below_tau_enters_at_tau_with_no_event(tmp_path):
    early = {"g_s128g_s41": {"reached": False, "iterations": 2000, "decisions": 5000, "hours": 0.5}}
    runs = S2.run(str(build(tmp_path, early)), str(tmp_path / "out"))["runs"].set_index("name")
    row = runs.loc["g_s128g_s41"]
    assert row.O2 == 2000 and row.O3 == 1e7 and row.O4 == 0.5  # raw values: far below every horizon
    assert (row.O2_capped, row.O3_capped, row.O4_capped) == (2650.0, 4.75209e7, 1.7205)  # not min(raw, tau)
    assert not (row.O2_event or row.O3_event or row.O4_event)


def test_a_stage_one_censored_run_below_tau_is_refused(tmp_path):
    odd = {"f_s64_s41": {"reached": False, "iterations": 2000, "decisions": 5000, "hours": 0.5}}
    with pytest.raises(SystemExit) as err:
        S2.run(str(build(tmp_path, odd)), str(tmp_path / "out"))
    assert "stage-1 censored run" in str(err.value)


def test_require_ledger_needs_the_s64_correction_and_otherwise_the_run_is_labelled(tmp_path):
    root = build(tmp_path)
    with pytest.raises(SystemExit) as err:
        S2.run(str(root), str(tmp_path / "out0"), require_ledger=True)
    assert "f_s64_s45" in str(err.value)
    out = S2.run(str(root), str(tmp_path / "out1"))  # allowed without --require-ledger, but labelled
    assert out["registered"] is False
    assert (tmp_path / "out1/summary.md").read_text().splitlines()[0].startswith("**NON-REGISTERED")
    assert not (S2.pd.read_csv(tmp_path / "out1/contrasts.csv").registered_corrections).any()


def test_a_determinism_mismatch_puts_a_banner_first_and_a_column_in_contrasts(tmp_path):
    seed = S2.REF_SEEDS[0]
    out = S2.run(str(build(tmp_path, {f"g_ref128_s{seed}": {"decisions": 12345}})), str(tmp_path / "out"))
    lines = (tmp_path / "out/summary.md").read_text().splitlines()
    assert lines[0].startswith("**DETERMINISM MISMATCH") and "NOT confirmatory" in lines[0]
    assert lines.index("## Determinism and machine drift (reference reruns; never data in a contrast)") < lines.index(
        "## Primary family: S128g - S128 (confirmatory, Holm over 4, alpha 0.05)"
    )
    assert not S2.pd.read_csv(tmp_path / "out/contrasts.csv").determinism_ok.any()
    assert len(out["determinism"]) == 4 and out["determinism"].all_equal.sum() == 3


def test_the_drift_ratio_uses_only_matching_pairs_and_is_skipped_when_none_match(tmp_path):
    seeds = S2.REF_SEEDS
    slow = {f"g_ref128_s{s}": {"hours": (1000 + noise("s128", s)) * 3.0 * 1.2 / 3600} for s in seeds}
    slow[f"g_ref128_s{seeds[0]}"] = {"decisions": 12345, "hours": 9.0 / 24}  # mismatching, with a wild hours ratio
    (tmp_path / "a").mkdir()
    out = S2.run(str(build(tmp_path / "a", slow)), str(tmp_path / "out_a"))
    assert out["ratio"] == pytest.approx(1.2, rel=1e-9)  # the mismatching pair is left out
    allbad = {f"g_ref128_s{s}": {"decisions": 12345} for s in seeds}
    (tmp_path / "b").mkdir()
    out = S2.run(str(build(tmp_path / "b", allbad)), str(tmp_path / "out_b"))
    assert np.isnan(out["ratio"]) and len(out["drift"]) == 0
    assert "drift-adjusted O4 is skipped" in (tmp_path / "out_b/summary.md").read_text()


def test_the_stage_two_sleep_script_reads_the_stage_two_ledger(tmp_path):
    spec = importlib.util.spec_from_file_location("sleep2", SCRIPT.parent / "sleep_adjust_stage2.py")
    sleep2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sleep2)
    results = tmp_path / "results"
    cells = {}
    for name, extra in (("g_s128g_s39", 0), ("g_ref128_s40", 300)):  # the second cell was asleep for 300 s
        folder = results / f"{name}_20261226_100000"
        folder.mkdir(parents=True)
        table = {"reached_criterion": True, "seconds_to_criterion": 3000.0, "train_seconds": 3100.0}
        (folder / "summary.json").write_text(json.dumps({"table": [table]}))
        history = [{"classification": "completed", "start": "2026-12-26T10:00:00", "end": "2026-12-26T11:00:00",
                    "seconds": 3600.0 - extra}]  # fmt: skip
        cells[name] = {"folder": str(folder), "history": history}
    (results / "exp6f_stage2.ledger.json").write_text(json.dumps({"cells": cells}))
    sleep2.main(["--results", str(results), "--out", str(tmp_path / "t.csv")])  # the default ledger path
    rows = {r["cell"]: r for r in csv.DictReader((tmp_path / "t.csv").open())}
    assert rows["g_s128g_s39"]["flagged"] == "False" and float(rows["g_s128g_s39"]["o4_corrected_s"]) == 3000.0
    assert rows["g_ref128_s40"]["flagged"] == "True" and float(rows["g_ref128_s40"]["o4_corrected_s"]) == 2700.0
    # The table passes the stage-2 analysis's own validation when the cell is listed.
    assert set(S2.read_corrections_many([tmp_path / "t.csv"], ["g_ref128_s40"])) == {"g_ref128_s40"}
