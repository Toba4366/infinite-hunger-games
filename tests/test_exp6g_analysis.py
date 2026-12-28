"""Tests for the experiment 6G stage 1 analysis script, on tiny synthetic run folders (no training)."""

# Fingerprints the synthetic stored table.
import hashlib

# Loads the analysis script from its path (it lives under docs/, not in a package).
import importlib.util

# Writes the learning rows, configs and champions.
import json

# Paths.
from pathlib import Path

# Logarithms and the noise that makes the eight seeds differ.
import numpy as np

# The stored runs table.
import pandas as pd

# Test runner features.
import pytest

# The repository root, two folders above this file.
ROOT = Path(__file__).resolve().parents[1]
# The script under test.
SCRIPT = ROOT / "docs/research/program/analyses/scripts/exp6g/analysis.py"
# Describe the module to load.
SPEC = importlib.util.spec_from_file_location("exp6g_analysis", SCRIPT)
# Make an empty module from that description.
A = importlib.util.module_from_spec(SPEC)
# Run the file, so its functions exist on A.
SPEC.loader.exec_module(A)
# Fewer bootstrap draws than the frozen 6F number, so the whole file runs in seconds; no test depends on the number.
A.F.BOOTSTRAP_B = 500

# The four reference seeds used by the synthetic manifest.
REFS = [43, 40, 45, 41]
# Judged iterations of each run (short on purpose).
ITERATIONS = 20
# Learner decisions per iteration by arm: g is then log(2000 / 1100) and j is log(1100 / 1000).
DECISIONS = {"s64": 1000, "u2g": 1100, "s128g": 2000, "s128": 1900}
# Which stored arm each reference rerun imitates.
TWIN = {"ref64": "s64", "ref128": "s128", "ref128g": "s128g"}


def noisy(arm: str, seed: int) -> int:
    """Learner decisions per iteration with a small seed-dependent wobble (at most 2 percent)."""
    # A generator fixed by the seed and the arm name, so a rerun gets its twin's number.
    wobble = np.random.default_rng([seed, len(arm), ord(arm[-1])]).uniform(-0.02, 0.02)
    # A whole number of decisions.
    return int(round(DECISIONS[arm] * (1 + wobble)))


def write_run(root: Path, name: str, arm: str, seed: int, decisions: int, hours: float = 0.5) -> None:
    """Write one finished synthetic run folder for a 6G arm or a stored arm."""
    # Run folders end in a date and time.
    folder = root / f"{name}_20261227_100000"
    # The trainer's folder inside it.
    run = folder / "runs/ppo_x"
    # Create both levels.
    run.mkdir(parents=True)
    # The lesson table lives in its own folder.
    (folder / "promotions").mkdir()
    # Games, updates and decay: from the script for 6G arms, the 6F values for stored arms.
    games, updates, decay = A.SETTINGS.get(arm, (64 if arm == "s64" else 128, 1, 0.005))
    # The learning rows, one per judged iteration.
    rows = []
    # Build them.
    for i in range(ITERATIONS):
        # The columns the frozen reader needs.
        row = {
            "lesson": "survive" if i < 10 else "survive the rules",  # two lessons
            "val_win_rate": 0.5,  # any value
            "extra_learning_rate": 0.001,  # applied rate
            "extra_learner_decisions": decisions,  # drives O3
            "extra_game_ticks": decisions,  # any value
            "extra_validation_game_ticks": 400,  # any value
            "cumulative_seconds": hours * 3600 * (i + 1) / ITERATIONS,  # a clock column
            "seconds": 3.0,  # a clock column
        }
        # Only 6G runs are instrumented.
        if arm in A.SETTINGS:
            # S128 drifts twice as far as S64, so the KL trigger fires.
            kl = 0.02 if arm == "ref128" else 0.01
            # Two updates give the plain columns and one set per round.
            suffixes = ["", "_r1", "_r2"] if updates == 2 else [""]
            # Write each set, a little different from the others.
            for n, suffix in enumerate(suffixes):
                row[f"extra_diag_kl_by_pass{suffix}"] = [kl, kl + n / 1000]  # one value per pass
                row[f"extra_diag_approx_kl{suffix}"] = kl + n / 1000  # makes the rounds distinct
                row[f"extra_diag_clip_fraction{suffix}"] = 0.1  # any value
                row[f"extra_diag_minibatch_passes_policy{suffix}"] = 8  # optimiser steps
        # Keep the row.
        rows.append(row)
    # The learning table.
    (run / "learning.json").write_text(json.dumps(rows))
    # The champion, whose hash the gate compares.
    (run / "champion.json").write_text(json.dumps({"genome": [seed, decisions]}))
    # The trainer settings the protocol check reads.
    trainer = {
        "episodes_per_epoch": games,  # games per update
        "updates_per_iteration": updates,  # rounds per iteration
        "lr_schedule": "lesson",  # registered
        "lr_lesson_decay": decay,  # per arm
        "update_epochs": 4,  # registered
        "minibatch_size": 256,  # registered
        "validation_games": 6,  # registered
        "target_kl": None,  # registered
        "instrument": "mechanism",  # registered
        "seed": seed,  # the block
        "entropy_bonus": 0.001,  # registered
        "retention_games": 5,  # registered
    }
    # Save them where the trainer would.
    simulation = {"reward": {"discount": 0.995}}
    # Both records in one file, as the trainer writes it.
    (run / "config.json").write_text(json.dumps({"trainer": trainer, "simulation": simulation}))
    # The runner settings.
    comparison = {"stall_windows": 2, "lesson_patience": 1000, "lesson_window": 5, "win_window": 5}
    # The confirmation batch size.
    comparison["confirmation_games"] = 60
    # The registered scientific cap and the iteration budget that never binds before it.
    comparison |= {"iterations": 150, "extended_iterations": 9850, "max_interactions": A.CAP_INTERACTIONS}
    # Save them at the top of the run folder.
    (folder / "config.json").write_text(json.dumps({"comparison": comparison}))
    # The one-row results table: its header.
    header = "reached_criterion,iterations_to_criterion,seconds_to_criterion,train_seconds,"
    # Rest of the header.
    header += "tournament_win_rate,population_win_rate"
    # Its row: the run reached the criterion at the last iteration.
    line = f"True,{ITERATIONS},{hours * 3600},{hours * 3600},0.4,0.3"
    # Save the table.
    (folder / "results.csv").write_text(header + "\n" + line + "\n")
    # The marker of a finished run.
    (folder / "complete.json").write_text("{}")
    # The lesson table header.
    promo = "variant,lesson,entered,iterations,first_candidate,attempts,confirmed,exit\n"
    # One lesson left on merit and one still running.
    promo += "ppo,survive,0,10,6,2,1,merit\nppo,survive the rules,10,10,15,1,1,still there\n"
    # Save it.
    (folder / "promotions/promotions.csv").write_text(promo)


def build(tmp_path: Path, skip: tuple = (), slow: tuple = (), flagged: tuple = ()) -> dict:
    """Write the stored runs, the 20 new runs and every side table; returns the keyword arguments of run()."""
    # The 6G results folder and the stored 6F folder.
    results, stored_dir = tmp_path / "results", tmp_path / "stored"
    # Create the first.
    results.mkdir()
    # And the second.
    stored_dir.mkdir()
    # Rows of the stored runs.csv.
    stored_rows = []
    # The three control arms at eight seeds.
    for arm, prefix in A.STORED_ARMS.items():
        for seed in A.SEEDS:
            # This run's decisions per iteration.
            n = noisy(arm, seed)
            # Its folder.
            write_run(stored_dir, f"{prefix}_s{seed}", arm, seed, n)
            # Its outcomes.
            row = {"arm": arm, "seed": seed, "reached": True, "O1": 30.0, "O2": float(ITERATIONS)}
            # O3, O4 and the flag 6F set on its one slept run.
            row |= {"O3": float(n * ITERATIONS), "O4": 0.5, "o4_corrected": arm == "s64" and seed == 45}
            # Descriptive columns.
            row |= {"eval_share": 0.1, "forced_promotions": 0.0, "confirmation_failures": 1.0}
            # More descriptive columns.
            row |= {"looks_per_million": 1.0, "lr_per_game": 1e-5, "lr_promo_median": 0.001}
            # Keep it.
            stored_rows.append(row)
    # Save the stored table.
    pd.DataFrame(stored_rows).to_csv(tmp_path / "stored_runs.csv", index=False)
    # Stand in for the freeze: record the hash of this table.
    A.STORED_RUNS_SHA256 = hashlib.sha256((tmp_path / "stored_runs.csv").read_bytes()).hexdigest()
    # The sleep table header.
    table = ["cell,reached_criterion,o4_recorded_s,suspended_s,flagged,sub_threshold,o4_corrected_s"]
    # The 20 cells: U2g at eight seeds, three reference arms at four.
    cells = [("u2g", s) for s in A.SEEDS] + [(a, s) for a in TWIN for s in REFS]
    # Write each.
    for arm, seed in cells:
        # Its name.
        name = f"{A.NEW_ARMS[arm]}_s{seed}"
        # A slow cell takes twice as long, as if the machine was busy.
        hours = 1.0 if name in slow else 0.5
        # A skipped cell is left out.
        if name not in skip:
            write_run(results, name, arm, seed, noisy(TWIN.get(arm, arm), seed), hours)
        # A flagged cell slept for 100 seconds.
        slept = 100.0 if name in flagged else 0.0
        # Its sleep-table row.
        table.append(f"{name},True,{hours * 3600},{slept},{name in flagged},False,{hours * 3600 - slept}")
    # Save the sleep table.
    (tmp_path / "sleep.csv").write_text("\n".join(table) + "\n")
    # The heavy-work log: the slow cells are the overlapped ones.
    (tmp_path / "heavy.csv").write_text(
        "cell,start,end\n" + "".join(f"{n},2026-12-27T10:00:00,2026-12-27T11:00:00\n" for n in slow)
    )
    # The orchestrator's ledger: every written cell completed on its first attempt.
    cells_done = {
        p.name.rsplit("_", 2)[0]: {
            "classification": "completed",
            "folder": str(p),
            "command": ["python"],
            "dirty": False,
            "history": [{"classification": "completed", "exit_code": 0}],
        }
        for p in results.iterdir()
    }
    # Save it under the registered name.
    (results / A.LEDGER_NAME).write_text(json.dumps({"budget": {"max_hours_per_cell": 6}, "cells": cells_done}))
    # What run() needs.
    return {
        "results": str(results),  # new runs
        "stored_results": str(stored_dir),  # stored folders
        "stored_runs": str(tmp_path / "stored_runs.csv"),  # stored outcomes
        "ref_seeds": REFS,  # drawn seeds
        "corrections": str(tmp_path / "sleep.csv"),  # sleep table
        "heavy_work": str(tmp_path / "heavy.csv"),  # run log
        "out": str(tmp_path / "out"),  # outputs
    }


def test_the_known_effect_is_recovered_and_holm_is_over_the_two_o3_tests(tmp_path):
    """One clean analysis: g and j come back, Holm covers two tests, and the triggers read correctly."""
    # Run everything on clean data.
    out = A.run(**build(tmp_path))
    # The two O3 contrasts.
    o3 = out["family"][out["family"].outcome == "O3"].set_index("contrast")
    # g is recovered.
    assert o3.loc["A", "estimate"] == pytest.approx(np.log(2000 / 1100), abs=0.03)
    # j is recovered.
    assert o3.loc["B", "estimate"] == pytest.approx(np.log(1100 / 1000), abs=0.03)
    # Holm is over exactly these two.
    assert list(o3.p_holm) == pytest.approx(list(A.F.holm(list(o3.p))))
    # Which contrast has the smaller and the larger p.
    small, large = o3.p.idxmin(), o3.p.idxmax()
    # The smallest p is doubled.
    assert o3.loc[small, "p_holm"] == pytest.approx(min(1.0, 2 * o3.p.min()))
    # Adjusted values keep the order.
    assert o3.loc[large, "p_holm"] >= o3.loc[small, "p_holm"]
    # Descriptive outcomes get no Holm value.
    assert out["family"][out["family"].role == "descriptive"].p_holm.isna().all()
    # The reading rule.
    reading = out["decisions"]["reading_rule"]
    # Most of the gap is closed, with no bad bootstrap draws.
    assert reading["label"] == "frequency-dominant" and reading["discarded_draws"] == 0
    # The mean g has the right sign and size.
    assert reading["g_bar"] == pytest.approx(np.log(2000 / 1100), abs=0.03)
    # So does the mean j.
    assert reading["j_bar"] == pytest.approx(np.log(1100 / 1000), abs=0.03)
    # And c is their share.
    assert reading["c"] == pytest.approx(reading["g_bar"] / (reading["g_bar"] + reading["j_bar"]))
    # U2g's rate per game is per 64-game update: 0.001 / 64.
    assert out["runs"].query("arm == 'u2g'").lr_per_game.to_numpy() == pytest.approx(0.001 / 64)
    # Eight optimiser steps in each of two updates, over 128 games.
    assert out["runs"].query("arm == 'u2g'").steps_per_game.to_numpy() == pytest.approx(16 / 128)
    # The note on U2g's plain columns is written.
    assert "round 2 only" in (tmp_path / "out/exploratory_diagnostics.csv").read_text()
    # g is about 0.6, so the stale arm would launch.
    assert out["decisions"]["u2g_stale"]["launch"]
    # The KL arm would launch too.
    assert out["decisions"]["kl_arm"]["launch"] and out["decisions"]["kl_arm"]["stage2_family_size"] == 4
    # All seven arms are described.
    assert set(out["arms"].arm) == {"u2g", "ref64", "ref128", "ref128g", "s64", "s128", "s128g"}
    # U2g counts updates, not iterations.
    assert (out["runs"].query("arm == 'u2g'").O2 == 2 * ITERATIONS).all()
    # The freshness table is written when the rounds differ.
    assert out["round_check"]["rounds_distinct"] and (tmp_path / "out/exploratory_freshness.csv").exists()
    # The summary exists.
    assert "Determinism gate" in (tmp_path / "out/summary.md").read_text()


def test_the_five_quantities_are_kept_apart(tmp_path):
    """Counts come from the runs; only instrumented runs get a labelled level-off estimate with a range."""
    # A clean analysis.
    out = A.run(**build(tmp_path))
    # One row a run, also written to disk.
    table = out["efficiency"]
    assert len(table) == 44 and (tmp_path / "out/efficiency.csv").exists()
    # One U2g run and one stored run.
    u2g = table[(table.arm == "u2g") & (table.seed == 39)].iloc[0]
    old = table[(table.arm == "s128g") & (table.seed == 39)].iloc[0]
    # U2g takes two updates an iteration, each with eight optimiser steps.
    assert u2g.updates_to_criterion == 2 * ITERATIONS and u2g.gradient_steps_to_criterion == 16 * ITERATIONS
    # The estimate is the instrumented hours over the arm's overhead, inside its range.
    assert u2g.estimated_off_hours == pytest.approx(u2g.observed_hours_to_criterion / A.OVERHEAD["u2g"][0])
    assert u2g.estimated_off_hours_low < u2g.estimated_off_hours < u2g.estimated_off_hours_high
    # A stored run was observed at level off, so it gets no estimate.
    assert old.diagnostic_level == "off" and np.isnan(old.estimated_off_hours)
    # The summary says what the columns cannot show.
    assert "no difference or equality between arms is demonstrated" in (tmp_path / "out/summary.md").read_text()


def test_the_drift_ratio_is_also_given_without_the_overhead(tmp_path):
    """The descriptive drift estimate divides each pair by its arm's gate 4 overhead and changes no rule."""
    # A clean analysis.
    out = A.run(**build(tmp_path))
    drift = out["drift"]["all cells"]
    # Recompute it by hand from the determinism pairs written to disk.
    pairs = pd.read_csv(tmp_path / "out/determinism.csv")
    by_hand = (pairs["hours_ratio"] / pairs["arm"].map(lambda a: A.OVERHEAD[a][0])).median()
    assert drift["ratio_without_overhead"] == pytest.approx(by_hand)
    # The summary names it as descriptive and says the registered ratio includes the overhead.
    text = (tmp_path / "out/summary.md").read_text()
    assert "drives no rule" in text and "It includes the instrumentation overhead" in text


def test_a_determinism_mismatch_refuses_and_writes_nothing(tmp_path):
    """One rerun ending with other weights stops the analysis before any file is written."""
    # Clean data first.
    args = build(tmp_path)
    # One reference champion.
    champion = next(Path(args["results"]).glob("h_ref128_s41_*/runs/ppo_x/champion.json"))
    # Give it other weights.
    champion.write_text(json.dumps({"genome": [0]}))
    # The script exits.
    with pytest.raises(SystemExit, match="DETERMINISM MISMATCH"):
        A.run(**args)
    # And wrote nothing.
    assert not Path(args["out"]).exists()


def test_missing_and_extra_cells_refuse(tmp_path):
    """A cell that is absent, or one the design does not have, stops the analysis."""
    # Leave one U2g run out.
    args = build(tmp_path, skip=("h_u2g_s42",))
    # The message names it.
    with pytest.raises(SystemExit, match="h_u2g_s42: missing"):
        A.run(**args)
    # Seed 39 is not a reference seed, so this folder is extra.
    (Path(args["results"]) / "h_ref64_s39_20261227_100000").mkdir()
    # It is refused.
    with pytest.raises(SystemExit, match="unexpected"):
        A.run(**args)


def test_an_unverified_sleep_table_refuses(tmp_path):
    """A flagged cell must be listed as verified; once it is, its hours are corrected."""
    # One cell slept.
    args = build(tmp_path, flagged=("h_u2g_s40",))
    # Without verification the script refuses.
    with pytest.raises(SystemExit, match="unverified"):
        A.run(**args)
    # With it the run goes through.
    out = A.run(**args, verified=["h_u2g_s40"])
    # The corrected hours of that run.
    hours = out["runs"].set_index("name").loc["h_u2g_s40", "O4"]
    # 1800 seconds less 100 asleep.
    assert hours * 3600 == pytest.approx(1700.0)


def test_the_sensitivity_analysis_excludes_overlapped_cells(tmp_path):
    """Cells in the heavy-work log leave the second O4 analysis and its drift ratio."""
    # One slow U2g cell and one slow reference cell, both logged.
    out = A.run(**build(tmp_path, slow=("h_u2g_s40", "h_ref64_s40")))
    # The O4 rows by data set, drift adjustment and contrast.
    o4 = out["o4_concurrency"].set_index(["set", "drift_adjusted", "contrast"])
    # All cells: eight seeds.
    assert o4.loc[("all cells", "no", "A"), "n_seeds"] == 8
    # Without the overlap: seed 40 is gone.
    assert o4.loc[("without heavy-work overlap", "no", "A"), "n_seeds"] == 7
    # And with it the difference between the arms goes.
    assert o4.loc[("without heavy-work overlap", "no", "A"), "estimate"] == pytest.approx(0.0, abs=1e-9)
    # With it, U2g looks slower.
    assert o4.loc[("all cells", "no", "A"), "estimate"] < 0
    # Twelve reference pairs in all.
    assert out["drift"]["all cells"]["pairs"] == 12
    # Eleven without the overlapped one.
    assert out["drift"]["without heavy-work overlap"]["pairs"] == 11


def edit_ledger(args: dict, name: str, *attempts: dict, **entry) -> None:
    """Replace a cell's ledger entry: earlier failed attempts, then (unless it stayed failed) its completed one."""
    # The ledger file.
    path = Path(args["results"]) / A.LEDGER_NAME
    # Its contents.
    ledger = json.loads(path.read_text())
    # The cell, new if the cell was never written.
    cell = ledger["cells"].get(name, {"classification": "completed", "command": [], "dirty": False, "history": []})
    # The attempts before whatever is already there.
    cell["history"] = list(attempts) + cell["history"]
    # Any other field.
    cell.update(entry)
    # Keep it.
    ledger["cells"][name] = cell
    # Write it back.
    path.write_text(json.dumps(ledger))


def lose(args: dict, name: str, kind: str = "stalled", exit_code: int = -9) -> None:
    """Make a cell that failed twice: a partial folder stays behind and the ledger says why."""
    # The finished folder.
    folder = next(Path(args["results"]).glob(f"{name}_*"))
    # A partial folder has no completion marker and no results table.
    (folder / "results.csv").unlink()
    # Nor the marker.
    (folder / "complete.json").unlink()
    # Two failed attempts, and no completed one.
    attempts = [{"classification": kind, "exit_code": exit_code}] * 2
    # The path of the ledger.
    path = Path(args["results"]) / A.LEDGER_NAME
    # Its contents.
    ledger = json.loads(path.read_text())
    # Replace the entry.
    ledger["cells"][name] = {"classification": kind, "history": attempts, "command": []}
    # Write it back.
    path.write_text(json.dumps(ledger))


def miss(args: dict, name: str, total: float, stalled: int | None = None) -> None:
    """Make a finished run miss the criterion with `total` learner decisions, ended by the cap or the stall rule."""
    # Its folder.
    folder = next(Path(args["results"]).glob(f"{name}_*"))
    # The learning rows.
    path = folder / "runs/ppo_x/learning.json"
    # Read them.
    rows = json.loads(path.read_text())
    # Spread the total over the iterations.
    path.write_text(json.dumps([r | {"extra_learner_decisions": int(np.ceil(total / len(rows)))} for r in rows]))
    # The results table now says the criterion was not reached.
    results = folder / "results.csv"
    # Flip the flag.
    results.write_text(results.read_text().replace("True,", "False,"))
    # The runner's judgement of why.
    verdict = {"stalled": stalled}
    # A run that reached the cap without stalling carries the runner's mark.
    if stalled is None and total >= A.CAP_INTERACTIONS:
        verdict["capped"] = ITERATIONS
    # Save it where the runner does.
    (folder / "runs/ppo_x/verdict.json").write_text(json.dumps(verdict))


def stopping(out: dict, name: str) -> pd.Series:
    """The stopping-table row of one cell."""
    return out["stopping"].set_index("name").loc[name]


def summary(args: dict) -> str:
    """The text of the written summary."""
    return (Path(args["out"]) / "summary.md").read_text()


def test_scientific_censoring_and_the_algorithmic_stop_are_told_apart(tmp_path):
    """Cases 1 and 2: at the cap is censoring, the stall rule is an algorithmic stop, both enter at tau."""
    # Clean data.
    args = build(tmp_path)
    # One run reaches the cap.
    miss(args, "h_u2g_s40", A.CAP_INTERACTIONS)
    # One is stopped by the stall rule well below it.
    miss(args, "h_u2g_s41", 6e7, stalled=20)
    # Analyse.
    out = A.run(**args)
    # Their categories.
    assert stopping(out, "h_u2g_s40").outcome == "scientific censoring"
    # And the other.
    assert stopping(out, "h_u2g_s41").outcome == "algorithmic stop (stall rule)"
    # Both count as failures at tau, with no event.
    runs = out["runs"].set_index("name").loc[["h_u2g_s40", "h_u2g_s41"]]
    # At the horizon.
    assert (runs.O3_capped == A.TAU["O3"]).all() and not runs.O3_event.any()
    # Neither is missing, so all eight pairs stay and the verdict is read.
    row = out["family"].set_index(["contrast", "outcome"]).loc[("A", "O3")]
    # Eight pairs.
    assert row.n_seeds == 8 and row.category != A.BLOCKED
    # The counts by arm.
    counts = out["stopping_by_arm"].set_index("arm").loc["u2g"]
    # One each, nothing missing.
    assert (counts.scientific_censoring, counts.algorithmic_stop, counts.missing) == (1, 1, 0)
    # The wording.
    assert "No outcome is missing." in summary(args) and "scientific censoring" in summary(args)


def test_a_run_short_of_the_cap_with_no_stall_refuses(tmp_path):
    """A finished run that stopped for neither registered reason is never silently censored."""
    # Clean data.
    args = build(tmp_path)
    # Below the cap, no stall: a wall-clock or iteration-budget stop.
    miss(args, "h_u2g_s40", 4e7)
    # Refused by name.
    with pytest.raises(SystemExit, match="h_u2g_s40: finished at"):
        A.run(**args)


@pytest.mark.parametrize(
    ("total", "verdict", "message"),
    [
        (4e7, {"stalled": None, "capped": 20}, "marked capped"),  # marked, but short of the cap
        (4e7, {"stalled": 20, "capped": 20}, "marked capped"),  # the same beside a stall
        (A.CAP_INTERACTIONS, {"stalled": None}, "not marked capped"),  # past the cap, never marked
    ],
)
def test_a_cap_mark_that_disagrees_with_the_count_refuses(tmp_path, total, verdict, message):
    """The runner's "capped" field and the summed learner decisions must tell the same story."""
    # Clean data.
    args = build(tmp_path)
    # A run short of the criterion with this exposure.
    miss(args, "h_u2g_s40", total)
    # And this judgement.
    next(Path(args["results"]).glob("h_u2g_s40_*/runs/ppo_x/verdict.json")).write_text(json.dumps(verdict))
    # Refused.
    with pytest.raises(SystemExit, match=message):
        A.run(**args)


def test_a_thermal_resume_counts_as_complete_only_when_resume_is_validated(tmp_path, monkeypatch):
    """Case 3: a suspended run resumed byte-identically is complete; without the validation it is refused."""
    # Clean data.
    args = build(tmp_path)
    # Suspended once, then resumed and finished.
    edit_ledger(args, "h_u2g_s40", {"classification": "thermal_suspended", "exit_code": 75}, command=["--resume"])
    # The constant is True since the validation was merged.
    assert A.CHECKPOINT_RESUME_VALIDATED
    # Were it not validated, the resumed cell would be refused.
    monkeypatch.setattr(A, "CHECKPOINT_RESUME_VALIDATED", False)
    with pytest.raises(SystemExit, match="checkpoint-resume is not validated"):
        A.run(**args)
    # Back to the script's own value.
    monkeypatch.undo()
    # It goes through.
    out = A.run(**args)
    # The category and the outcome.
    row = stopping(out, "h_u2g_s40")
    # Complete, and labelled.
    assert row.outcome == "criterion (thermal interruption, resumed)" and row.attempt_categories == "thermal"
    # All eight pairs.
    assert out["decisions"]["missingness"]["pairs_missing"] == {"A": [], "B": []}


def test_an_operational_interruption_retried_successfully_is_complete(tmp_path):
    """Case 4a: the 6 h stop, then a retry from scratch in its own folder; a resumed retry is refused."""
    # Clean data.
    args = build(tmp_path)
    # The first attempt hit the safety stop.
    edit_ledger(args, "h_u2g_s40", {"classification": "stalled", "exit_code": -15, "error": "terminated after 6 h"})
    # Its partial folder, with an earlier stamp, stays on disk.
    (Path(args["results"]) / "h_u2g_s40_20261226_090000").mkdir()
    # Analyse.
    out = A.run(**args)
    # Counted as an interruption, not as missing.
    assert stopping(out, "h_u2g_s40").attempt_categories == "operational"
    # Complete.
    assert stopping(out, "h_u2g_s40").outcome == "criterion"
    # A retry that continued the old folder is not a retry from scratch.
    edit_ledger(args, "h_u2g_s40", command=["--resume"])
    # Refused.
    with pytest.raises(SystemExit, match="must start from scratch"):
        A.run(**args)


@pytest.mark.parametrize(
    "kind, code, category",
    [
        ("stalled", -15, "operational"),  # the 6 h stop or a silent log
        ("failed", -9, "operational"),  # killed by a signal
        ("failed", 1, "implementation"),  # an exception
        ("refused", 1, "implementation"),  # the runner refused
    ],
)
def test_a_cell_missing_after_its_retry_is_listed_and_bounded(tmp_path, kind, code, category):
    """Cases 4b and 5: one missing pair is analysed on complete pairs, with both bounds and no censoring."""
    # Clean data.
    args = build(tmp_path)
    # One U2g cell fails twice.
    lose(args, "h_u2g_s40", kind, code)
    # Analyse.
    out = A.run(**args)
    # Missing, with its category, and not censored.
    row = stopping(out, "h_u2g_s40")
    # Both attempts.
    assert row.outcome == "missing" and row.attempt_categories == f"{category};{category}"
    # Seven pairs, still read.
    primary = out["family"].set_index(["contrast", "outcome"]).loc[("A", "O3")]
    # One missing is within the threshold.
    assert primary.n_seeds == 7 and primary.missing_pairs == 1 and primary.category != A.BLOCKED
    # Both bounds for both contrasts.
    bounds = out["contrasts"][out["contrasts"].role.fillna("").str.startswith("missingness bound")]
    # Two by two.
    assert len(bounds) == 4
    # Robustness is stated.
    assert "Contrast A and the missing data:" in summary(args)


def test_an_attempt_lost_with_the_orchestrator_is_still_counted(tmp_path):
    """Two attempts and one history item: the first died with the orchestrator, though the retry overwrote it."""
    # Clean data.
    args = build(tmp_path)
    # The successful retry is all the history shows.
    edit_ledger(args, "h_u2g_s40", attempts=2)
    # Analyse.
    row = stopping(A.run(**args), "h_u2g_s40")
    # The interruption is there.
    assert row.attempt_categories == "operational" and row.outcome == "criterion"
    # A died orchestrator: one stalled attempt in the history, the second counted but never written.
    stalled = {"classification": "stalled"}
    # The lost attempt is counted once.
    assert (
        A.interruptions({"classification": "interrupted", "attempts": 2, "history": [stalled]}) == ["operational"] * 2
    )
    # A user's interrupt: the orchestrator wrote the history item and left the state "interrupted"; counted once.
    stopped = {"classification": "interrupted"}
    # One attempt, one interruption, so the cell is still owed its retry.
    assert A.interruptions({"classification": "interrupted", "attempts": 1, "history": [stopped]}) == ["operational"]


def test_a_terminated_thermal_attempt_is_thermal_and_not_a_retry(tmp_path):
    """A thermal termination followed by a rerun from scratch is complete and does not use up the retry."""
    # Clean data.
    args = build(tmp_path)
    # Terminated for heat, then one real failure, then completed.
    edit_ledger(
        args,
        "h_u2g_s40",
        {"classification": "thermal_terminated", "exit_code": -15},
        {"classification": "failed", "exit_code": 1},
    )
    # Analyse.
    row = stopping(A.run(**args), "h_u2g_s40")
    # Both are listed.
    assert row.attempt_categories == "thermal;implementation" and row.outcome == "criterion"


def test_exactly_two_missing_pairs_block_the_verdict(tmp_path):
    """The threshold is more than one of eight."""
    # Clean data.
    args = build(tmp_path)
    # Two U2g cells lost.
    lose(args, "h_u2g_s40")
    # The second.
    lose(args, "h_u2g_s42")
    # Analyse.
    out = A.run(**args)
    # Blocked.
    assert (out["family"].category == A.BLOCKED).all() and out["decisions"]["reading_rule"]["label"] == A.BLOCKED


def test_the_bounds_decide_the_reading_rule_and_the_stale_trigger(tmp_path):
    """With a slow missing run at the cap, the label, the launch and the robustness all depend on the missing data."""
    # Clean data.
    args = build(tmp_path)
    # One U2g cell lost.
    lose(args, "h_u2g_s40")
    # Analyse.
    out = A.run(**args)
    # What the bounds decided.
    missing = out["decisions"]["missingness"]
    # The fast bound launches, the slow one does not.
    assert missing["bounds"]["fast"]["u2g_stale"]["launch"] and not missing["bounds"]["slow"]["u2g_stale"]["launch"]
    # Both dependences are marked.
    assert missing["stale_depends"] and missing["reading_depends"]
    # The verdict too.
    assert missing["robustness"]["A"] == "depends on the missing data"
    # In the file.
    saved = json.loads((Path(args["out"]) / "decisions.json").read_text())
    # Both bounds are saved.
    assert set(saved["missingness"]["bounds"]) == {"slow", "fast"}
    # And in words, with the safety stop read from the ledger.
    text = summary(args)
    # The wording.
    assert "U2g-stale decision: depends on missing data." in text and "Safety stop used: 6 h" in text


def test_one_retry_owed_refuses_and_so_do_two_retries(tmp_path):
    """A cell with one failed attempt and no result is not yet missing; a third attempt is one too many."""
    # Clean data.
    args = build(tmp_path)
    # Make the cell missing, then keep only one failed attempt.
    lose(args, "h_u2g_s40")
    # Read the ledger.
    path = Path(args["results"]) / A.LEDGER_NAME
    # Parse.
    ledger = json.loads(path.read_text())
    # One attempt.
    ledger["cells"]["h_u2g_s40"]["history"] = ledger["cells"]["h_u2g_s40"]["history"][:1]
    # Save.
    path.write_text(json.dumps(ledger))
    # Refused.
    with pytest.raises(SystemExit, match="a retry is owed"):
        A.run(**args)
    # Two failures before a completed run elsewhere.
    edit_ledger(args, "h_u2g_s41", *[{"classification": "failed", "exit_code": 1}] * 2)
    # Make the first cell whole again in the ledger's eyes by restoring its folder.
    folder = next(Path(args["results"]).glob("h_u2g_s40_*"))
    # Marker and results back.
    write_results = next(Path(args["results"]).glob("h_u2g_s42_*"))
    # Copy the results table.
    (folder / "results.csv").write_text((write_results / "results.csv").read_text())
    # And the marker.
    (folder / "complete.json").write_text("{}")
    # Completed once after its one failure.
    edit_ledger(args, "h_u2g_s40", classification="completed")
    # The other cell is refused.
    with pytest.raises(SystemExit, match="h_u2g_s41: completed after more than the one"):
        A.run(**args)


def test_incomplete_runs_are_never_analysed_silently(tmp_path):
    """Case 6: no results.csv, empty learning rows, or a partial folder the ledger cannot explain."""
    # Clean data.
    args = build(tmp_path)
    # A finished marker but no results table.
    folder = next(Path(args["results"]).glob("h_u2g_s40_*"))
    # Keep its text.
    table = (folder / "results.csv").read_text()
    # Remove it.
    (folder / "results.csv").unlink()
    # Refused.
    with pytest.raises(SystemExit, match="h_u2g_s40: finished folder without results.csv"):
        A.run(**args)
    # Put it back and empty the learning rows.
    (folder / "results.csv").write_text(table)
    # No rows.
    (folder / "runs/ppo_x/learning.json").write_text("[]")
    # Refused.
    with pytest.raises(SystemExit, match="h_u2g_s40: no learning rows"):
        A.run(**args)
    # A partial folder although the ledger says completed.
    (folder / "complete.json").unlink()
    # And no results.
    (folder / "results.csv").unlink()
    # Refused.
    with pytest.raises(SystemExit, match="no folder is complete"):
        A.run(**args)
    # A partial folder the ledger does not know.
    path = Path(args["results"]) / A.LEDGER_NAME
    # Parse.
    ledger = json.loads(path.read_text())
    # Forget the cell.
    del ledger["cells"]["h_u2g_s40"]
    # Save.
    path.write_text(json.dumps(ledger))
    # Refused.
    with pytest.raises(SystemExit, match="unfinished and not in"):
        A.run(**args)


def test_a_missing_reference_rerun_refuses(tmp_path):
    """Without all twelve reruns the determinism gate cannot pass, so there is no drift ratio either."""
    # Clean data.
    args = build(tmp_path)
    # One reference fails twice.
    lose(args, "h_ref128_s41", "failed", 1)
    # Refused.
    with pytest.raises(SystemExit, match="the determinism gate cannot pass"):
        A.run(**args)
    # Nothing written.
    assert not Path(args["out"]).exists()


def test_differential_interruption_blocks_the_verdict_and_is_flagged(tmp_path):
    """Case 7: three of eight U2g cells missing against none of the S128g cells."""
    # Clean data.
    args = build(tmp_path)
    # Three U2g cells lost.
    for seed in (40, 42, 44):
        lose(args, f"h_u2g_s{seed}")
    # Analyse.
    out = A.run(**args)
    # Both contrasts use U2g, so both are blocked on every outcome.
    assert (out["family"].category == A.BLOCKED).all() and (out["family"].missing_pairs == 3).all()
    # The estimate is still shown, on five pairs.
    assert (out["family"].n_seeds == 5).all()
    # So is the reading rule and the conditional arm.
    assert out["decisions"]["reading_rule"]["label"] == A.BLOCKED
    # It does not launch.
    assert not out["decisions"]["u2g_stale"]["launch"]
    # The time outcome is blocked too.
    assert (out["o4_concurrency"].category == A.BLOCKED).all()
    # The bounds: slow and fast, on eight pairs, ordered as they should be.
    bounds = out["contrasts"][out["contrasts"].role.fillna("").str.startswith("missingness bound")]
    # Index them.
    a = bounds[bounds.contrast == "A"].set_index("role")
    # Slow U2g makes g smaller than fast U2g.
    assert a.loc["missingness bound: slow", "estimate"] < a.loc["missingness bound: fast", "estimate"]
    # The counts by arm.
    counts = out["stopping_by_arm"].set_index("arm")
    # Three of eight, against none.
    assert counts.loc["u2g", "missing"] == 3 and counts.loc["u2g", "operational_attempts"] == 6
    # No other arm lost a cell.
    assert counts.drop(index="u2g").missing.sum() == 0
    # The wording.
    text = summary(args)
    # Flagged.
    assert "DIFFERENTIAL MISSINGNESS: ref128 0 of 4; ref128g 0 of 4; ref64 0 of 4; u2g 3 of 8" in text
    # And the note.
    assert "Missingness may be informative" in text
    # And the verdict.
    assert "Contrast A: 3 of 8 pairs missing; inconclusive: missingness." in text


def test_other_reference_seeds_are_refused(tmp_path):
    """Only the design's draw is accepted."""
    # Clean data.
    args = build(tmp_path)
    # Four other seeds.
    with pytest.raises(SystemExit, match="draw"):
        A.run(**(args | {"ref_seeds": [39, 41, 43, 45]}))


def test_an_unset_or_wrong_stored_hash_refuses(tmp_path):
    """The stored table is only read when its hash is the frozen one."""
    # Clean data, which also sets the hash.
    args = build(tmp_path)
    # No hash recorded.
    A.STORED_RUNS_SHA256 = None
    # Refused.
    with pytest.raises(SystemExit, match="unset"):
        A.run(**args)
    # Another file's hash.
    A.STORED_RUNS_SHA256 = "0" * 64
    # Refused too.
    with pytest.raises(SystemExit, match="differs"):
        A.run(**args)


def test_category_and_reading_rule_boundaries():
    """Each label at the exact edge of its rule."""
    # The O3 margin, log 1.25.
    margin = A.F.MARGIN["O3"]
    # An estimate exactly at the margin is meaningful.
    assert A.F.category(margin, 0.01, 0.4, 0.01, margin).startswith("1")
    # Just under it is not.
    assert A.F.category(margin - 0.01, 0.01, 0.4, 0.01, margin).startswith("4b")
    # An interval inside both margins is equivalence.
    assert A.F.category(0.0, -margin / 2, margin / 2, 0.9, margin).startswith("5")
    # A lower bound of exactly 0.5 is frequency-dominant.
    assert A.reading_label(0.5, 0.9) == "frequency-dominant"
    # An upper bound of exactly 0.5 is cadence-dominant.
    assert A.reading_label(0.1, 0.5) == "cadence-dominant"
    # Straddling 0.5 away from both poles is mixed.
    assert A.reading_label(0.2, 0.8) == "mixed"
    # Touching the pole at 0 is indeterminate.
    assert A.reading_label(0.0, 0.8) == "indeterminate"
    # So is touching the pole at 1.
    assert A.reading_label(0.2, 1.0) == "indeterminate"
    # A contrast A record exactly at the stale threshold.
    record = {"contrast": "A", "outcome": "O3", "estimate": 0.45, "L": 0.01, "U": 0.9, "degenerate": False}
    # It launches.
    assert A.stale_trigger(pd.DataFrame([record]))["launch"]
    # Just under 0.45 does not.
    assert not A.stale_trigger(pd.DataFrame([record | {"estimate": 0.449}]))["launch"]
    # A lower bound of zero is not above zero.
    assert not A.stale_trigger(pd.DataFrame([record | {"L": 0.0}]))["launch"]
