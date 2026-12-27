"""Tests for the training diagnostics (`RLConfig.instrument`): off by default, and never able to change training.

The trainer can record extra numbers about each update (gradient lengths, clip fraction, KL, entropy, step sizes).
These tests prove the recording only reads: a short seeded run ends with the same bytes whether the diagnostics are
off, basic or full, and "off" reproduces the numbers the code gave before the diagnostics existed.
"""

# Fingerprints and copies.
import hashlib

# Saving and loading a policy.
import json

# For the overhead report.
import os
import statistics
import sys
import time
from pathlib import Path

# numpy for the arithmetic checks.
import numpy as np

# The expected error.
import pytest

# The game settings.
from hunger_games.config import NeuralConfig

# The trainers under test.
from hunger_games.training.ppo import PPOConfig, PPOTrainer
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, explained_variance

# The shared helpers for fake batches live in a sibling test file (the tests folder is not a package).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_ppo_options import CONFIG, PPO_EPOCH_HASH, PPO_UPDATE_HASH, TINY, fake_episodes, genome_hash

# Row fields that depend on the clock or the machine, never on the training.
CLOCK_FIELDS = {"seconds", "cumulative_seconds", "memory_mb"}


def run(level: str, epochs: int = 3, **overrides) -> PPOTrainer:
    """A short seeded PPO run on the tiny arena at the given diagnostic level."""
    # Small minibatches, so one update has many minibatches and the clip fraction has something to count.
    settings = {
        "episodes_per_epoch": 3,
        "validation_games": 2,
        "record_showcase": False,
        "seed": 5,
        "minibatch_size": 32,
        "instrument": level,
    }
    settings.update(overrides)
    trainer = PPOTrainer(TINY, PPOConfig(**settings))
    for _ in range(epochs):
        trainer.step_epoch()
    return trainer


def plain_rows(trainer) -> list[dict]:
    """The learning rows without the clock fields and without any `extra_diag_*` column."""
    rows = []
    for stats in trainer.learning_history:
        row = stats.to_row()
        rows.append({k: v for k, v in row.items() if k not in CLOCK_FIELDS and not k.startswith("extra_diag_")})
    return rows


def state_of(trainer) -> dict:
    """Everything training can change: both networks, the champion, the optimiser memory and the random stream."""
    return {
        "policy": trainer.policy.genome().tobytes(),
        "value": trainer.value.genome().tobytes(),
        "best": None if trainer.best_genome is None else trainer.best_genome.tobytes(),
        "adam_m": [a.tobytes() for pair in trainer.policy_optimizer.m for a in pair],
        "adam_v": [a.tobytes() for pair in trainer.policy_optimizer.v for a in pair],
        "value_adam_m": [a.tobytes() for pair in trainer.value_optimizer.m for a in pair],
        "value_adam_v": [a.tobytes() for pair in trainer.value_optimizer.v for a in pair],
        "rng": json.dumps(trainer.rng.bit_generator.state, default=str),
        "history": [row["entropy"] for row in plain_rows(trainer)],
    }


def test_default_is_off_and_rows_carry_no_diagnostics():
    """Out of the box nothing is recorded: the row has no `diag` column and the config says "off"."""
    assert RLConfig().instrument == "off"
    assert PPOConfig().instrument == "off"
    trainer = run("off", epochs=1)
    assert not [k for k in trainer.learning_history[0].to_row() if "diag" in k]
    assert trainer.diag_extras == {}


def test_unknown_level_is_rejected():
    """A misspelt level fails at construction."""
    with pytest.raises(ValueError, match="instrument"):
        RLConfig(instrument="loud")


def test_off_reproduces_the_pre_change_hashes():
    """These hashes were computed on the code before the diagnostics existed; "off" must still produce them."""
    # `_update` on the fixed fake batch.
    trainer = PPOTrainer(CONFIG, PPOConfig(seed=0, minibatch_size=32))
    trainer._update(fake_episodes())
    assert genome_hash(trainer) == PPO_UPDATE_HASH
    # One real PPO epoch on the tiny arena.
    one = PPOTrainer(TINY, PPOConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False, seed=0))
    one.step_epoch()
    assert genome_hash(one) == PPO_EPOCH_HASH


@pytest.mark.parametrize(
    "overrides",
    [{}, {"target_kl": 1e-4}, {"lr_schedule": "lesson", "lr_lesson_decay": 0.3}],
    ids=["plain", "target_kl", "lesson_schedule"],
)
def test_diagnostics_do_not_change_training(overrides):
    """Off, basic and full end with the same networks, optimiser memory, random stream and learning rows."""
    reference = state_of(run("off", **overrides))
    reference_rows = plain_rows(run("off", **overrides))
    for level in ("basic", "full"):
        trainer = run(level, **overrides)
        assert state_of(trainer) == reference, level
        assert plain_rows(trainer) == reference_rows, level


def test_reinforce_diagnostics_do_not_change_training():
    """The same holds for the one-step REINFORCE update."""
    outcomes = []
    for level in ("off", "full"):
        trainer = ReinforceTrainer(
            TINY, RLConfig(episodes_per_epoch=3, validation_games=2, record_showcase=False, seed=5, instrument=level)
        )
        trainer.step_epoch()
        trainer.step_epoch()
        outcomes.append(
            (genome_hash(trainer), json.dumps(trainer.rng.bit_generator.state, default=str), plain_rows(trainer))
        )
    assert outcomes[0] == outcomes[1]


def test_columns_by_level():
    """Basic adds the cheap columns; full adds the forward-pass ones; both appear only as `extra_diag_*`."""
    basic = run("basic", epochs=2).learning_history[-1].to_row()
    full = run("full", epochs=2).learning_history[-1].to_row()
    basic_keys = {k for k in basic if k.startswith("extra_diag_")}
    full_keys = {k for k in full if k.startswith("extra_diag_")}
    wanted_basic = {
        "extra_diag_clip_fraction",
        "extra_diag_approx_kl",
        "extra_diag_explained_variance",
        "extra_diag_grad_norm_policy_mean",
        "extra_diag_grad_norm_policy_max",
        "extra_diag_grad_clipped_share_policy",
        "extra_diag_grad_norm_policy_layer0",
        "extra_diag_grad_norm_value_mean",
        "extra_diag_step_ratio_policy_layer0",
        "extra_diag_step_ratio_policy",
        "extra_diag_step_norm_policy",
        "extra_diag_adam_sqrt_v_mean_policy",
        "extra_diag_adam_sqrt_v_max_value",
        "extra_diag_lr_policy",
        "extra_diag_lr_value",
    }
    assert wanted_basic <= basic_keys
    only_full = {
        "extra_diag_entropy_before",
        "extra_diag_entropy_after",
        "extra_diag_kl_by_pass",
        "extra_diag_explained_variance_after",
    }
    assert only_full.isdisjoint(basic_keys)
    assert only_full <= full_keys
    assert basic_keys <= full_keys
    # One KL per completed pass.
    assert len(full["extra_diag_kl_by_pass"]) == full["extra_update_epochs"]
    # Every scalar is a number; the quantities that are lengths or shares are not negative.
    for key in full_keys - {"extra_diag_kl_by_pass"}:
        assert isinstance(full[key], float), key
    assert 0.0 <= full["extra_diag_clip_fraction"] <= 1.0
    assert 0.0 <= full["extra_diag_grad_clipped_share_policy"] <= 1.0
    assert full["extra_diag_approx_kl"] >= 0.0
    assert full["extra_diag_entropy_before"] > 0.0


def test_rates_recorded_are_the_applied_rates():
    """On the lesson schedule the logged rates are the decayed ones, and the value rate keeps its own ratio."""
    trainer = run("basic", epochs=3, lr_schedule="lesson", lr_lesson_decay=0.5, learning_rate=1e-3)
    for iteration, stats in enumerate(trainer.learning_history):
        row = stats.to_row()
        expected = 1e-3 * np.exp(-0.5 * iteration)
        assert row["extra_diag_lr_policy"] == pytest.approx(expected)
        assert row["extra_diag_lr_value"] == pytest.approx(3e-3 * np.exp(-0.5 * iteration))
        assert row["extra_diag_lr_policy"] == pytest.approx(row["extra_learning_rate"])


def test_gradient_logging_arithmetic_and_clip_share():
    """Per-layer lengths combine into the global length, and the clipped share counts minibatches over the cap."""
    trainer = PPOTrainer(CONFIG, PPOConfig(seed=0, max_grad_norm=5.0, instrument="basic"))
    # Two gradients: lengths 3 and 4 in layer 0 (total 5, not over the cap) and 6 and 8 (total 10, over it).
    small = [(np.array([[3.0]]), np.array([0.0])), (np.array([[4.0]]), np.array([0.0]))]
    large = [(np.array([[6.0]]), np.array([0.0])), (np.array([[8.0]]), np.array([0.0]))]
    kept = trainer._clip(small, "policy")
    scaled = trainer._clip(large, "policy")
    # The returned gradients are the ones the trainer always returned.
    assert kept is small
    assert float(scaled[0][0][0, 0]) == pytest.approx(3.0)
    assert [length for length, _ in trainer._grad_log["policy"]] == pytest.approx([5.0, 10.0])
    assert trainer._grad_log["policy"][1][1] == pytest.approx([6.0, 8.0])
    # A call without a name, or at level off, records nothing.
    trainer._clip(small)
    off = PPOTrainer(CONFIG, PPOConfig(seed=0))
    off._clip(small, "policy")
    assert len(trainer._grad_log["policy"]) == 2
    assert off._grad_log["policy"] == []


def test_clip_fraction_and_kl_against_a_hand_computed_update():
    """With a learning rate of zero the policy never moves: ratio 1 everywhere, clip fraction 0, KL 0."""
    trainer = PPOTrainer(CONFIG, PPOConfig(seed=0, minibatch_size=32, learning_rate=0.0, instrument="full"))
    trainer._update(fake_episodes())
    extras = trainer.diag_extras
    assert extras["diag_clip_fraction"] == 0.0
    assert extras["diag_approx_kl"] == pytest.approx(0.0, abs=1e-12)
    assert extras["diag_kl_by_pass"] == pytest.approx([0.0] * 4, abs=1e-12)
    assert extras["diag_entropy_before"] == pytest.approx(extras["diag_entropy_after"])
    # A huge step pushes ratios outside the clip range.
    wild = PPOTrainer(CONFIG, PPOConfig(seed=0, minibatch_size=32, learning_rate=0.5, instrument="basic"))
    wild._update(fake_episodes())
    assert wild.diag_extras["diag_clip_fraction"] > 0.0
    assert wild.diag_extras["diag_approx_kl"] > 0.0


def test_explained_variance():
    """A perfect critic scores 1, the mean 0, a constant target is undefined."""
    target = np.array([1.0, 2.0, 3.0, 4.0])
    assert explained_variance(target, target) == pytest.approx(1.0)
    assert explained_variance(np.full(4, target.mean()), target) == pytest.approx(0.0)
    assert np.isnan(explained_variance(target, np.ones(4)))


def test_step_ratio_matches_the_genome_difference():
    """The recorded policy step norm is the length of the genome change over the update."""
    trainer = PPOTrainer(TINY, PPOConfig(episodes_per_epoch=2, validation_games=0, record_showcase=False, seed=1))
    trainer.rl.instrument = "basic"
    before = trainer.policy.genome().copy()
    trainer.step_epoch()
    after = trainer.policy.genome()
    row = trainer.learning_history[0].to_row()
    assert row["extra_diag_step_norm_policy"] == pytest.approx(float(np.linalg.norm(after - before)))
    assert row["extra_diag_step_ratio_policy"] == pytest.approx(
        float(np.linalg.norm(after - before) / np.linalg.norm(before))
    )


def test_saved_policy_is_identical_with_diagnostics_on_or_off(tmp_path):
    """The saved policy and champion files hold the same bytes, and a reloaded policy plays the same actions."""
    from hunger_games.brain.neural import NeuralBrain

    paths = {}
    for level in ("off", "full"):
        trainer = run(level, epochs=2)
        policy_file = tmp_path / f"policy_{level}.json"
        champion_file = tmp_path / f"champion_{level}.json"
        trainer.save_policy(policy_file)
        trainer.save_champion(champion_file)
        paths[level] = (policy_file, champion_file, trainer)
    # The files are byte for byte the same (fitness and epochs included).
    for index in (0, 1):
        assert paths["off"][index].read_bytes() == paths["full"][index].read_bytes()
    # No diagnostic key leaks into a checkpoint.
    assert "diag" not in paths["full"][0].read_text()
    # A checkpoint loaded back behaves identically: the same logits on a fixed batch, from either file.
    probe = np.random.default_rng(0).normal(size=(8, fake_episodes()[0]["vectors"][0].shape[1]))
    logits = []
    for level in ("off", "full"):
        data = json.loads(paths[level][0].read_text())
        brain = NeuralBrain(chaos=1.0, config=NeuralConfig(**data["neural"]), rng=np.random.default_rng(0))
        brain.network.set_genome(np.array(data["genome"]))
        logits.append(brain.network.forward(probe))
    assert np.array_equal(logits[0], logits[1])
    # And the champion fingerprint matches the trainer's own.
    assert (
        hashlib.sha256(paths["off"][2].champion.tobytes()).digest()
        == hashlib.sha256(paths["full"][2].champion.tobytes()).digest()
    )


def test_overhead_report(capsys):
    """Time per iteration by level, reported (not asserted tightly): median and range over a few repetitions."""
    # Skipped by default; `HG_OVERHEAD=1 python -m pytest tests/test_instrumentation.py -s -k overhead` runs it.
    if not os.environ.get("HG_OVERHEAD"):
        pytest.skip("set HG_OVERHEAD=1 to measure the diagnostics overhead")
    repetitions = int(os.environ.get("HG_OVERHEAD_REPS", "5"))
    results = {level: [] for level in ("off", "basic", "full")}
    for repetition in range(repetitions):
        # Interleave the levels so slow drift does not line up with one of them.
        for level in ("off", "basic", "full") if repetition % 2 == 0 else ("full", "basic", "off"):
            trainer = PPOTrainer(
                TINY,
                PPOConfig(episodes_per_epoch=24, validation_games=4, record_showcase=False, seed=3, instrument=level),
            )
            trainer.step_epoch()
            started = time.perf_counter()
            for _ in range(4):
                trainer.step_epoch()
            results[level].append((time.perf_counter() - started) / 4)
    with capsys.disabled():
        for level, times in results.items():
            median = statistics.median(times)
            print(
                f"\noverhead {level}: median {median:.3f} s per iteration, range {min(times):.3f} to {max(times):.3f}"
                f", ratio to off {median / statistics.median(results['off']):.3f} (n={len(times)})"
            )
    # Only a loose sanity bound: diagnostics must not double the cost.
    assert statistics.median(results["full"]) < 2.0 * statistics.median(results["off"])
