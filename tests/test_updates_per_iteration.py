"""Tests for the two owner-approved experiment 6G options: `RLConfig.updates_per_iteration` and `--lesson-window`.

`updates_per_iteration` makes one iteration run several collect-and-update rounds before the single validation,
record and curriculum look. The tests prove that the default (1) is the old code bit for bit, that with 2 the row
really merges both rounds, and that the lesson window option leaves every curriculum as it was unless asked.
"""

# Fingerprints of a run.
import hashlib

# Writing the row as text.
import json

# The runner script is not a package, so it is imported by folder.
import sys
from pathlib import Path

# numpy for the arithmetic checks.
import numpy as np

# The expected errors.
import pytest

# The curriculum kinds and the comparison.
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant
from hunger_games.training.common import Curriculum, CurriculumConfig
from hunger_games.training.ppo import PPOConfig, PPOTrainer
from hunger_games.training.reinforce import (
    ReinforceTrainer,
    RLConfig,
    merge_round_diagnostics,
    merge_round_extras,
)

# Shared tiny arena from the PPO option tests (the tests folder is not a package).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ppo_options import TINY

# The runner under test.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
import run_comparison as runner

# Row fields that depend on the clock or the machine, never on the training.
CLOCK_FIELDS = {"seconds", "cumulative_seconds", "memory_mb"}

# Fingerprints (rows without clock fields, both genomes, random stream) of three short runs, captured on the code
# before this option existed (commit 78e897d) with the settings of `fingerprint_run` below.
PRE_CHANGE_FINGERPRINTS = {
    "ppo_lesson_schedule": "1f792c12a3fe8762",
    "ppo_basic_target_kl": "eb51342bf6a2fb07",
    "reinforce": "db5d7433175272cb",
}


def fingerprint_run(name: str, **extra) -> tuple[object, str]:
    """Three seeded epochs of one named setup on the tiny arena; returns the trainer and its fingerprint."""
    # The three setups the stored fingerprints were captured with.
    setups = {
        "ppo_lesson_schedule": (
            PPOTrainer,
            PPOConfig,
            {"minibatch_size": 32, "lr_schedule": "lesson", "lr_lesson_decay": 0.3},
        ),
        "ppo_basic_target_kl": (
            PPOTrainer,
            PPOConfig,
            {"minibatch_size": 32, "instrument": "basic", "target_kl": 1e-4},
        ),
        "reinforce": (ReinforceTrainer, RLConfig, {}),
    }
    trainer_class, config_class, settings = setups[name]
    # Small batches so a run takes seconds.
    config = config_class(episodes_per_epoch=3, validation_games=2, record_showcase=False, seed=5, **settings, **extra)
    trainer = trainer_class(TINY, config)
    for _ in range(3):
        trainer.step_epoch()
    # Hash the rows, both networks and the random stream.
    rows = [{k: v for k, v in s.to_row().items() if k not in CLOCK_FIELDS} for s in trainer.learning_history]
    digest = hashlib.sha256()
    digest.update(json.dumps(rows, sort_keys=True, default=str).encode())
    digest.update(trainer.policy.genome().tobytes())
    digest.update(trainer.value.genome().tobytes())
    digest.update(json.dumps(trainer.rng.bit_generator.state, default=str).encode())
    return trainer, digest.hexdigest()[:16]


@pytest.mark.parametrize("name", sorted(PRE_CHANGE_FINGERPRINTS))
def test_default_and_explicit_one_reproduce_the_pre_change_run(name):
    """Tests (a) and (e): the default, and an explicit 1, give the bytes the code gave before the option existed."""
    assert fingerprint_run(name)[1] == PRE_CHANGE_FINGERPRINTS[name]
    assert fingerprint_run(name, updates_per_iteration=1)[1] == PRE_CHANGE_FINGERPRINTS[name]


@pytest.mark.parametrize("bad", [0, -1, 1.5, "2", True, None])
def test_bad_round_counts_are_rejected(bad):
    """Anything but a whole number of at least one raises at construction."""
    with pytest.raises(ValueError, match="updates_per_iteration"):
        RLConfig(updates_per_iteration=bad)
    with pytest.raises(ValueError, match="updates_per_iteration"):
        PPOConfig(updates_per_iteration=bad)


def spied_run(updates: int, **extra):
    """One PPO epoch with a curriculum, recording the games collected, the rate of each update and the looks."""
    # A lesson-schedule PPO run, so the learning rate is a visible number.
    config = PPOConfig(
        episodes_per_epoch=3,
        validation_games=2,
        record_showcase=False,
        seed=5,
        minibatch_size=32,
        lr_schedule="lesson",
        lr_lesson_decay=0.3,
        updates_per_iteration=updates,
        **extra,
    )
    trainer = PPOTrainer(TINY, config, curriculum=Curriculum(CurriculumConfig()))
    # Spies: wrap three methods and note what passes through them, leaving their behaviour alone.
    log = {"train_batches": [], "train_seeds": [], "rates": [], "looks": 0}
    real_collect, real_update, real_observe = trainer._collect, trainer._update, trainer.curriculum.observe

    def collect(seeds, greedy, *args, **kwargs):
        episodes = real_collect(seeds, greedy, *args, **kwargs)
        if not greedy:
            log["train_batches"].append(episodes)
            log["train_seeds"].append(list(seeds))
        return episodes

    def update(episodes):
        log["rates"].append(trainer.policy_optimizer.learning_rate)
        return real_update(episodes)

    def observe(*args, **kwargs):
        log["looks"] += 1
        return real_observe(*args, **kwargs)

    trainer._collect, trainer._update, trainer.curriculum.observe = collect, update, observe
    # An epoch of 1 at the start has t = 0, so push the epoch on to make the schedule's rate differ from the base.
    trainer.epoch = 4
    trainer.step_epoch()
    return trainer, log


def test_two_rounds_play_double_the_games_with_one_rate_and_one_look():
    """Tests (b) and (c): twice the games, `epoch` up by one, one learning rate for both rounds, one curriculum look."""
    one, one_log = spied_run(1)
    two, two_log = spied_run(2)
    # Games: three per round.
    assert [len(batch) for batch in one_log["train_batches"]] == [3]
    assert [len(batch) for batch in two_log["train_batches"]] == [3, 3]
    # The two rounds drew different seeds, so they played different games.
    assert not set(two_log["train_seeds"][0]) & set(two_log["train_seeds"][1])
    # The first round of the two-round run is the one-round run's only round (same seeds drawn first).
    assert two_log["train_seeds"][0] == one_log["train_seeds"][0]
    # One iteration: `epoch` rose once, one row was recorded, and the curriculum looked once.
    assert two.epoch == 5 and len(two.learning_history) == 1
    assert one_log["looks"] == 1 and two_log["looks"] == 1
    # The rate of both rounds is the schedule's single value for this iteration (set once, not per round).
    expected = 1e-3 * float(np.exp(-0.3 * 4))
    assert two_log["rates"] == [pytest.approx(expected)] * 2
    assert two.learning_history[0].extra["learning_rate"] == pytest.approx(expected)
    # The genome differs from the one-round run (a second update moved it further).
    assert not np.array_equal(one.policy.genome(), two.policy.genome())


def test_two_round_row_merges_both_rounds():
    """Test (d): win rate, return, scores, telemetry, ticks, decisions and update extras cover both rounds."""
    trainer, log = spied_run(2)
    first, second = log["train_batches"]
    both = first + second
    row = trainer.learning_history[0]
    # The scores are every learner's return in both rounds, in the order played.
    assert row.scores == [o["return"] for e in both for o in e["outcomes"].values()]
    assert len(row.scores) == 6
    # The win rate is the share of all six games won, not the second round's three.
    assert trainer.history[0].win_rate == pytest.approx(np.mean([e.get("learner_won", False) for e in both]))
    assert trainer.history[0].train_return == pytest.approx(
        np.mean([o["return"] for e in both for o in e["outcomes"].values()])
    )
    # Ticks and decisions are summed over both rounds.
    assert row.extra["game_ticks"] == sum(e["game_ticks"] for e in both)
    assert row.extra["game_ticks"] > sum(e["game_ticks"] for e in second)
    assert row.extra["learner_decisions"] == sum(e["learner_decisions"] for e in both)
    # Telemetry counts both rounds' actions.
    expected_actions = np.sum([np.asarray(e["telemetry"]["action_counts"]) for e in both], axis=0)
    assert np.array_equal(np.asarray(row.telemetry["action_counts"]), expected_actions)
    # PPO's passes completed are summed (4 per round by default), not overwritten by the second round.
    assert row.extra["update_epochs"] == 8


def test_merge_helpers_by_hand():
    """The merge rules on small dictionaries: counts add, flags are any, numbers average, NaN is skipped."""
    merged = merge_round_extras(
        [
            {"kl": float("nan"), "update_epochs": 4, "early_stopped": False},
            {"kl": 0.2, "update_epochs": 2, "early_stopped": True},
        ]
    )
    assert merged == {"kl": 0.2, "update_epochs": 6, "early_stopped": True}
    assert np.isnan(merge_round_extras([{"kl": float("nan")}, {"kl": float("nan")}])["kl"])
    assert merge_round_extras([{}, {}]) == {}
    # Diagnostics: the plain name is the last round, every round keeps its own suffix.
    assert merge_round_diagnostics([{"diag_a": 1.0}, {"diag_a": 3.0}]) == {
        "diag_a": 3.0,
        "diag_a_r1": 1.0,
        "diag_a_r2": 3.0,
    }


def test_diagnostics_keep_both_rounds():
    """With instrumentation on and two rounds the row has the last round plainly and each round with a suffix."""
    trainer, _ = spied_run(2, instrument="basic")
    extra = trainer.learning_history[0].extra
    assert extra["diag_grad_norm_policy_mean"] == extra["diag_grad_norm_policy_mean_r2"]
    assert extra["diag_grad_norm_policy_mean_r1"] != extra["diag_grad_norm_policy_mean_r2"]
    # One round writes no suffixed columns at all, so a default run keeps its columns.
    single, _ = spied_run(1, instrument="basic")
    assert not [k for k in single.learning_history[0].extra if k.endswith(("_r1", "_r2"))]


def test_the_option_is_recorded_in_config_json(tmp_path):
    """The comparison's config.json carries the round count inside each variant's settings."""
    variants = [
        Variant("p", "ppo", PPOConfig(epochs=1, episodes_per_epoch=1, validation_games=1, updates_per_iteration=2))
    ]
    comparison = MethodComparison(
        TINY, ComparisonConfig(name="t", iterations=1, tournament_games=1, results_dir=tmp_path), variants
    )
    folder = comparison.run()
    recorded = json.loads((folder / "config.json").read_text())
    assert recorded["variants"][0]["settings"]["updates_per_iteration"] == 2


@pytest.mark.parametrize(
    "kind", ["opponents", "lessons", "lessons_masked", "lessons_combat", "lessons_full", "lessons_fine"]
)
def test_lesson_window_default_leaves_every_curriculum_unchanged(kind):
    """P2: without the flag the window is what the curriculum builds (5), for every kind."""
    comparison = MethodComparison(TINY, ComparisonConfig(), [])
    curriculum = comparison._make_curriculum(Variant("v", "ppo", curriculum=kind), None)
    assert curriculum.config.window == 5
    # And that is exactly what the untouched builders give.
    built = CurriculumConfig() if kind == "opponents" else CurriculumConfig.lessons()
    assert built.window == 5
    # The flag sets it.
    widened = MethodComparison(TINY, ComparisonConfig(lesson_window=8), [])
    assert widened._make_curriculum(Variant("v", "ppo", curriculum=kind), None).config.window == 8


@pytest.mark.parametrize("bad", [0, -3, 2.5, True])
def test_lesson_window_rejects_bad_values(bad):
    """A window under one iteration, or not a whole number, fails when the curriculum is built."""
    comparison = MethodComparison(TINY, ComparisonConfig(lesson_window=bad), [])
    with pytest.raises(ValueError, match="lesson_window"):
        comparison._make_curriculum(Variant("v", "ppo", curriculum="lessons"), None)


def test_lesson_window_flag_reaches_the_config():
    """`--lesson-window` parses and lands on the ComparisonConfig; omitted it is 5."""
    assert runner.comparison_config(runner.build_parser().parse_args([])).lesson_window == 5
    args = runner.build_parser().parse_args(["--lesson-window", "7"])
    assert runner.comparison_config(args).lesson_window == 7
