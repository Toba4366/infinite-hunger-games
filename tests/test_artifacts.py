"""Tests for atomic writes, completion markers, check_runs.py and the variant-level resume of a comparison."""

# The record files are JSON.
import json

# The scripts live in experiments/, which is not a package.
import sys

# Paths.
from pathlib import Path

# The rename failure is simulated by raising.
import pytest

# The scripts, imported by name.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))

import check_runs  # noqa: E402
import run_comparison as runner  # noqa: E402

# The package under test.
from hunger_games.config import SimulationConfig  # noqa: E402
from hunger_games.research import artifacts  # noqa: E402
from hunger_games.research.comparison import (  # noqa: E402
    ComparisonConfig,
    MethodComparison,
    Variant,
    load_champion_spec,
)
from hunger_games.training import ImitationConfig, RLConfig  # noqa: E402
from hunger_games.training.common import learner_ids  # noqa: E402
from hunger_games.training.reinforce import ReinforceTrainer, play_rl_episode  # noqa: E402
from hunger_games.training.runs import save_run  # noqa: E402

# The tiny simulation every real-training test here uses (the same one tests/test_comparison.py uses).
TINY = SimulationConfig(seed=3, width=40, height=40, max_days=3)


def tiny_variants() -> list[Variant]:
    """Two fresh variants, one iteration each: imitation, then REINFORCE warm-started from it."""
    # Fresh settings objects every time, as a new launch of the runner would make them.
    return [
        Variant(
            "imitation",
            "imitation",
            ImitationConfig(demonstration_games=1, epochs=1, validation_games=1, learners_per_game=4),
        ),
        Variant(
            "reinforce_warm",
            "reinforce",
            RLConfig(epochs=1, episodes_per_epoch=1, learners_per_game=4, validation_games=1),
            warm_from="imitation",
        ),
    ]


def tiny_comparison(tmp_path: Path) -> ComparisonConfig:
    """One iteration, two tournament games, no criterion, one worker."""
    # No win criterion, so one iteration is the whole budget.
    return ComparisonConfig(
        name="t", iterations=1, until_win_rate=None, tournament_games=2, tournament_learners=4, results_dir=tmp_path
    )


def fabricate_run(folder: Path, marker: bool = True) -> None:
    """A fake comparison folder: the five record files and one complete variant folder, with or without the marker."""
    # The top-level record files.
    folder.mkdir(parents=True)
    for name in check_runs.EXPECTED:
        (folder / name).write_text("{}" if name.endswith(".json") else f"{name}\n")
    # One variant folder with its own marker.
    variant = folder / "runs" / "ppo_20260101_000000"
    variant.mkdir(parents=True)
    (variant / "learning.json").write_text("[]")
    artifacts.write_complete_marker(variant, ["learning.json"], commit="abc")
    # The run's own marker, when asked.
    if marker:
        artifacts.write_complete_marker(folder, check_runs.EXPECTED, commit="abc")


def test_atomic_write_keeps_the_old_file_when_the_rename_fails(tmp_path: Path, monkeypatch):
    """A writer that dies before the rename leaves the old file untouched and no temporary file behind."""
    # The old content.
    target = tmp_path / "results.csv"
    target.write_text("old")

    # The rename fails.
    def refuse(*_):
        raise OSError("disk gone")

    monkeypatch.setattr(artifacts.os, "replace", refuse)
    with pytest.raises(OSError):
        artifacts.atomic_write_text(target, "new")
    # The old file stands, and the folder holds nothing else.
    assert target.read_text() == "old"
    assert [p.name for p in tmp_path.iterdir()] == ["results.csv"]
    # With the rename restored the write goes through.
    monkeypatch.undo()
    artifacts.atomic_write_text(target, "new")
    assert target.read_text() == "new"


def test_marker_lists_every_file_with_its_hash_and_flips_when_one_is_truncated(tmp_path: Path):
    """The marker records size and SHA-256 per file; `is_complete` is true until a file changes size."""
    # Two files.
    (tmp_path / "a.json").write_text("[1, 2, 3]")
    (tmp_path / "b.txt").write_text("hello")
    artifacts.write_complete_marker(tmp_path, ["a.json", "b.txt"], commit="deadbeef")
    # The marker's content.
    marker = artifacts.read_complete_marker(tmp_path)
    assert marker["commit"] == "deadbeef" and marker["finished_at"]
    assert set(marker["files"]) == {"a.json", "b.txt"}
    assert marker["files"]["b.txt"] == {"size": 5, "sha256": artifacts.sha256_of(tmp_path / "b.txt")}
    assert artifacts.sha256_of(tmp_path / "b.txt") == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    assert artifacts.is_complete(tmp_path)
    # Truncate one file: no longer complete. No marker at all: not complete either.
    (tmp_path / "a.json").write_text("[1")
    assert not artifacts.is_complete(tmp_path)
    assert not artifacts.is_complete(tmp_path / "nowhere")


def test_check_runs_classifies_complete_incomplete_and_corrupt(tmp_path: Path, capsys):
    """Three fabricated folders land in the three classes; --legacy accepts a pre-marker folder; --strict exits 1."""
    # Complete: marker and files agree.
    fabricate_run(tmp_path / "done_1")
    # Incomplete: no marker (killed before the report, or written before 0.12.1).
    fabricate_run(tmp_path / "killed_1", marker=False)
    # Corrupt: the marker says one size, the file has another.
    fabricate_run(tmp_path / "broken_1")
    (tmp_path / "broken_1" / "results.csv").write_text("cut")
    # Corrupt too: a JSON record that does not parse, with no marker.
    fabricate_run(tmp_path / "torn_1", marker=False)
    (tmp_path / "torn_1" / "summary.json").write_text('{"table": [')
    # Classified one by one.
    assert check_runs.classify(tmp_path / "done_1")[0] == "complete"
    assert check_runs.classify(tmp_path / "killed_1")[0] == "incomplete"
    assert "1/1 variants complete" in check_runs.classify(tmp_path / "killed_1")[1]
    assert check_runs.classify(tmp_path / "broken_1") == ("corrupt", "results.csv is not the size the marker recorded")
    assert check_runs.classify(tmp_path / "torn_1") == ("corrupt", "summary.json does not parse")
    # The legacy rule: results.csv, summary.json and every learning.json make the killed folder complete.
    assert check_runs.classify(tmp_path / "killed_1", legacy=True)[0] == "complete"
    # The whole results folder, as the command line sees it: the exit code and the counts line.
    assert check_runs.main([str(tmp_path)]) == 0
    assert "4 folders: 1 complete, 1 incomplete, 2 corrupt" in capsys.readouterr().out
    assert check_runs.main([str(tmp_path), "--strict"]) == 1
    assert check_runs.main([str(tmp_path / "done_1"), "--strict"]) == 0
    # Nothing was written into the folders.
    assert sorted(p.name for p in (tmp_path / "killed_1").iterdir()) == sorted([*check_runs.EXPECTED, "runs"])


def test_killed_comparison_resumes_from_its_complete_variant(tmp_path: Path, monkeypatch):
    """A run killed while building its second variant resumes: the first is loaded from disk, the second trains."""
    # The kill: building the second variant raises, after the first has been saved with its marker.
    original_build = MethodComparison._build

    def build_or_die(self, variant):
        # The second variant never gets a trainer.
        if variant.name == "reinforce_warm":
            raise RuntimeError("killed")
        return original_build(self, variant)

    # The first launch.
    first = MethodComparison(TINY, tiny_comparison(tmp_path), tiny_variants())
    with monkeypatch.context() as patched:
        patched.setattr(MethodComparison, "_build", build_or_die)
        with pytest.raises(RuntimeError):
            first.run()
    folder = first.run_dir
    # What the kill left: config.json, a complete imitation folder, no results and no marker.
    assert not (folder / "results.csv").exists() and not artifacts.is_complete(folder)
    saved = sorted((folder / "runs").glob("imitation_*"))
    assert len(saved) == 1 and artifacts.is_complete(saved[0])
    learning_bytes = (saved[0] / "learning.json").read_bytes()
    verdict = json.loads((saved[0] / "verdict.json").read_text())
    assert verdict["criterion"] == [None, None] and verdict["train_seconds"] > 0
    # The runner's check: the same settings pass; a changed one is named.
    assert runner.resume_differences(folder, TINY, tiny_comparison(tmp_path), tiny_variants()) == []
    changed = ComparisonConfig(**{**tiny_comparison(tmp_path).__dict__, "iterations": 2})
    assert runner.resume_differences(folder, TINY, changed, tiny_variants()) == ["comparison.iterations"]
    # The resume: a fresh comparison, the same settings, pointed at the folder.
    messages = []
    second = MethodComparison(TINY, tiny_comparison(tmp_path), tiny_variants())
    assert second.run(on_progress=lambda name, what: messages.append((name, what)), resume_from=folder) == folder
    # Imitation was restored, not retrained; its folder and rows are the saved ones, byte for byte.
    assert ("imitation", "restored from its complete run folder: not trained again") in messages
    assert sorted((folder / "runs").glob("imitation_*")) == saved
    assert (saved[0] / "learning.json").read_bytes() == learning_bytes
    assert second.learning["imitation"] == json.loads(learning_bytes)
    assert second.train_seconds["imitation"] == verdict["train_seconds"]
    # REINFORCE trained (warm-started from the restored champion), and both played the tournament.
    assert len(list((folder / "runs").glob("reinforce_warm_*"))) == 1
    table = second.table()
    assert list(table["variant"]) == ["imitation", "reinforce_warm"]
    assert all(second.tournament[name]["games"] == 2 for name in ("imitation", "reinforce_warm"))
    assert (folder / "results.csv").read_text().count("\n") == 3
    # The run's record: the folder resumed, the variants taken from disk, the finish time, and the marker.
    setup = json.loads((folder / "config.json").read_text())
    assert setup["resumed_from"] == str(folder) and setup["resumed_variants"] == ["imitation"]
    assert setup["finished_at"] is not None
    assert artifacts.is_complete(folder)
    assert check_runs.classify(folder)[0] == "complete"
    # Idempotent: resuming a complete folder does nothing but say so.
    before = {p: p.stat().st_mtime_ns for p in folder.rglob("*") if p.is_file()}
    third = MethodComparison(TINY, tiny_comparison(tmp_path), tiny_variants())
    messages.clear()
    assert third.run(on_progress=lambda name, what: messages.append(what), resume_from=folder) == folder
    assert messages == [f"{folder} is complete: nothing to do"]
    assert {p: p.stat().st_mtime_ns for p in folder.rglob("*") if p.is_file()} == before


def test_champion_saved_and_reloaded_plays_the_same_seeded_game(tmp_path: Path):
    """The spec read back from champion.json chooses the same actions as the trainer's own spec, step for step."""
    # A trainer after one tiny epoch.
    trainer = ReinforceTrainer(TINY, RLConfig(epochs=1, episodes_per_epoch=1, learners_per_game=4, validation_games=1))
    trainer.step()
    folder = save_run(trainer, "reinforce", "r", tmp_path)
    assert artifacts.is_complete(folder)
    # The spec in memory and the one from disk.
    in_memory = trainer.champion_spec()
    from_disk = load_champion_spec(folder / "champion.json")
    assert from_disk.kind == "neural" and from_disk.neural == in_memory.neural
    # The same seeded game, greedy, for both: every learner's action indices agree.
    ids = learner_ids(TINY.num_players, 4)
    played = [play_rl_episode(TINY, None, spec, ids, 50000, True, False) for spec in (in_memory, from_disk)]
    for pid in ids:
        assert len(played[0]["indices"][pid]) > 0
        assert played[0]["indices"][pid].tolist() == played[1]["indices"][pid].tolist()
