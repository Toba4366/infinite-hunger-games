"""Tests for the "mechanism" diagnostic level (`RLConfig.instrument = "mechanism"`), the 6G measurements.

The level adds importance-ratio summaries, effective sample size, gradient and step cosines and optimiser-step
counters on top of "full". Two things are proved here. First, observing does not perturb: a run at "mechanism" ends
with the same networks, optimiser memory, random stream and rows as a run at "full", with only new columns added.
Second, each new number equals an independent hand computation (plain numpy on logged inputs).
"""

# Copying a generator and the network.
import copy
import math
import sys
from pathlib import Path

# numpy for the hand arithmetic.
import numpy as np

# The expected error.
import pytest

# The trainers under test and the helpers added with this level.
from hunger_games.training.ppo import PPOConfig, PPOTrainer, kish_fraction
from hunger_games.training.reinforce import cosine

# Shared helpers live in sibling test files (the tests folder is not a package).
sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_instrumentation import plain_rows, run, state_of
from test_ppo_options import CONFIG, TINY, fake_episodes

# The columns the new level adds over "full" (a two-round run adds the round cosines, tested separately).
NEW_COLUMNS = {
    "diag_ratio_mean",
    "diag_ratio_sd",
    "diag_ratio_min",
    "diag_ratio_max",
    "diag_ratio_q01",
    "diag_ratio_q05",
    "diag_ratio_q50",
    "diag_ratio_q95",
    "diag_ratio_q99",
    "diag_ess_fraction",
    "diag_ess_fraction_last_pass",
    "diag_ratio_end_mean",
    "diag_ratio_end_sd",
    "diag_ratio_end_min",
    "diag_ratio_end_max",
    "diag_ratio_end_q01",
    "diag_ratio_end_q05",
    "diag_ratio_end_q50",
    "diag_ratio_end_q95",
    "diag_ratio_end_q99",
    "diag_ratio_end_ess_fraction",
    "diag_grad_cosine_prev_policy",
    "diag_grad_cosine_prev_value",
    "diag_adam_steps_policy",
    "diag_adam_steps_value",
    "diag_minibatch_passes_policy",
    "diag_minibatch_passes_value",
}


def numpy_softmax(logits: np.ndarray) -> np.ndarray:
    """A plain softmax, written here so the test does not lean on the code under test."""
    # Subtract the row maximum for stability, exponentiate, normalise.
    shifted = np.exp(logits - logits.max(axis=1, keepdims=True))
    return shifted / shifted.sum(axis=1, keepdims=True)


def test_mechanism_observes_without_perturbing():
    """Same networks, optimiser memory, random stream and rows as "full"; the extras differ only by new columns."""
    full, mech = run("full", epochs=3), run("mechanism", epochs=3)
    assert state_of(mech) == state_of(full)
    assert plain_rows(mech) == plain_rows(full)
    for a, b in zip(full.learning_history, mech.learning_history, strict=True):
        row_full, row_mech = a.to_row(), b.to_row()
        added = {k.removeprefix("extra_") for k in row_mech if k not in row_full}
        assert added == NEW_COLUMNS
        # Every column "full" wrote has the same value (NaN equals NaN here).
        for key, value in row_full.items():
            if key.startswith("extra_diag_"):
                assert np.array_equal(value, row_mech[key], equal_nan=True), key


@pytest.mark.parametrize("level", ["off", "basic", "full"])
def test_older_levels_gain_no_columns(level):
    """The older levels write none of the new columns."""
    row = run(level, epochs=2).learning_history[-1].to_row()
    assert not {f"extra_{c}" for c in NEW_COLUMNS} & set(row)


def test_ratio_summary_and_ess_match_a_hand_computation():
    """One minibatch per pass: rebuild every pass's ratios from the weights the pass started with, in plain numpy."""
    trainer = PPOTrainer(
        CONFIG, PPOConfig(seed=0, minibatch_size=1000, update_epochs=3, learning_rate=0.05, instrument="mechanism")
    )
    # Snapshot the policy weights before each optimiser step: one minibatch per pass, so these are the weights the
    # pass's ratios came from. (`forward` also calls `forward_cached`, so spying on that would count extra calls.)
    snapshots = []
    original = trainer.policy_optimizer.step

    def spy(grads):
        snapshots.append(trainer.policy.genome().copy())
        original(grads)

    trainer.policy_optimizer.step = spy
    episodes = fake_episodes()
    trainer._update(episodes)
    # The batch in the order the update stacked it (no masks, so every action is allowed).
    states = np.concatenate([e["vectors"][0] for e in episodes])
    actions = np.concatenate([e["indices"][0] for e in episodes])
    probe = copy.deepcopy(trainer.policy)

    def log_prob(genome: np.ndarray) -> np.ndarray:
        """Log-probability of each action under the network holding `genome`."""
        probe.set_genome(genome)
        probs = numpy_softmax(probe.forward(states))
        return np.log(probs[np.arange(len(states)), actions] + 1e-12)

    old = log_prob(snapshots[0])
    passes = [np.exp(log_prob(g) - old) for g in snapshots]
    pooled = np.concatenate(passes)
    extras = trainer.diag_extras
    assert len(snapshots) == 3
    assert extras["diag_ratio_mean"] == pytest.approx(pooled.mean(), rel=1e-9)
    assert extras["diag_ratio_sd"] == pytest.approx(pooled.std(), rel=1e-9)
    assert extras["diag_ratio_min"] == pytest.approx(pooled.min(), rel=1e-9)
    assert extras["diag_ratio_max"] == pytest.approx(pooled.max(), rel=1e-9)
    for percent in (1, 5, 50, 95, 99):
        assert extras[f"diag_ratio_q{percent:02d}"] == pytest.approx(np.percentile(pooled, percent), rel=1e-9)
    # Kish: (sum w)^2 / (n sum w^2), spelled out.

    def ess(w: np.ndarray) -> float:
        """Kish effective sample size share, written out."""
        return float(np.sum(w) ** 2 / (len(w) * np.sum(w**2)))

    assert extras["diag_ess_fraction"] == pytest.approx(ess(pooled), rel=1e-9)
    assert extras["diag_ess_fraction_last_pass"] == pytest.approx(ess(passes[-1]), rel=1e-9)
    # End of update: the whole batch under the final weights (after the last step, which no pass snapshot holds).
    end = np.exp(log_prob(trainer.policy.genome()) - old)
    for name, value in (("mean", end.mean()), ("sd", end.std()), ("min", end.min()), ("max", end.max())):
        assert extras[f"diag_ratio_end_{name}"] == pytest.approx(value, rel=1e-9)
    for percent in (1, 5, 50, 95, 99):
        assert extras[f"diag_ratio_end_q{percent:02d}"] == pytest.approx(np.percentile(end, percent), rel=1e-9)
    assert extras["diag_ratio_end_ess_fraction"] == pytest.approx(ess(end), rel=1e-9)
    # The end-of-update set is its own measurement, not the last pass under another name.
    assert extras["diag_ratio_end_mean"] != pytest.approx(passes[-1].mean(), rel=1e-9)
    # The first pass starts from the old policy, so its ratios are exactly 1; later passes drift.
    assert np.allclose(passes[0], 1.0)
    assert extras["diag_ratio_max"] > 1.0 > extras["diag_ratio_min"]
    # Equal weights give a share of 1; one dominant weight gives about 1/n.
    assert kish_fraction(np.ones(10)) == pytest.approx(1.0)
    assert kish_fraction(np.array([1.0] + [1e-9] * 9)) == pytest.approx(0.1, abs=1e-6)


def capture_updates(trainer):
    """Wrap `_update` and `_clip` to log, per update, the pre-clip policy gradients and the weights before and after."""
    log = []
    update, clip = trainer._update, trainer._clip

    def spy_update(episodes):
        entry = {"grads": [], "value_grads": [], "before": trainer.policy.genome().copy()}
        log.append(entry)
        result = update(episodes)
        entry["after"] = trainer.policy.genome().copy()
        return result

    def spy_clip(grads, name=None):
        flat = np.concatenate([p.ravel() for pair in grads for p in pair])
        if name == "policy":
            log[-1]["grads"].append(flat)
        if name == "value":
            log[-1]["value_grads"].append(flat)
        return clip(grads, name)

    trainer._update, trainer._clip = spy_update, spy_clip
    return log


def manual_cosine(a: np.ndarray, b: np.ndarray) -> float:
    """Cosine = a.b / (|a| |b|), written out."""
    return float(np.sum(a * b) / (math.sqrt(np.sum(a * a)) * math.sqrt(np.sum(b * b))))


def test_successive_gradient_cosine_and_counters_by_hand():
    """The cosine is that of the summed pre-clip gradients of consecutive updates; the counters match the calls."""
    trainer = PPOTrainer(
        TINY,
        PPOConfig(
            episodes_per_epoch=3,
            validation_games=2,
            record_showcase=False,
            seed=5,
            minibatch_size=32,
            instrument="mechanism",
        ),
    )
    log = capture_updates(trainer)
    for _ in range(3):
        trainer.step_epoch()
    rows = [s.to_row() for s in trainer.learning_history]
    # The first update has no predecessor: NaN, which the row writes as None.
    assert rows[0]["extra_diag_grad_cosine_prev_policy"] is None
    sums = [np.sum(entry["grads"], axis=0) for entry in log]
    value_sums = [np.sum(entry["value_grads"], axis=0) for entry in log]
    for k in (1, 2):
        assert rows[k]["extra_diag_grad_cosine_prev_policy"] == pytest.approx(manual_cosine(sums[k], sums[k - 1]))
        assert rows[k]["extra_diag_grad_cosine_prev_value"] == pytest.approx(
            manual_cosine(value_sums[k], value_sums[k - 1])
        )
    # Counters: passes this update, and the running total of Adam steps for each network.
    running = 0
    for k, row in enumerate(rows):
        running += len(log[k]["grads"])
        assert row["extra_diag_minibatch_passes_policy"] == len(log[k]["grads"])
        assert row["extra_diag_adam_steps_policy"] == running
        assert row["extra_diag_adam_steps_value"] == sum(len(e["value_grads"]) for e in log[: k + 1])
    assert running == trainer.policy_optimizer.t


def test_round_cosine_between_two_rounds_by_hand():
    """With two rounds the row holds the cosine between round 1's and round 2's weight displacements."""
    trainer = PPOTrainer(
        TINY,
        PPOConfig(
            episodes_per_epoch=3,
            validation_games=2,
            record_showcase=False,
            seed=5,
            minibatch_size=32,
            instrument="mechanism",
            updates_per_iteration=2,
        ),
    )
    log = capture_updates(trainer)
    trainer.step_epoch()
    first, second = (entry["after"] - entry["before"] for entry in log)
    row = trainer.learning_history[0].to_row()
    assert row["extra_diag_round_step_cosine_policy"] == pytest.approx(manual_cosine(first, second))
    # The second round's gradient cosine against the first is recorded per round and agrees with the hand sum.
    sums = [np.sum(entry["grads"], axis=0) for entry in log]
    assert row["extra_diag_grad_cosine_prev_policy_r2"] == pytest.approx(manual_cosine(sums[1], sums[0]))
    # One round never writes the round cosine.
    one = run("mechanism", epochs=1).learning_history[0].to_row()
    assert "extra_diag_round_step_cosine_policy" not in one


def test_cosine_edge_cases():
    """No predecessor, different sizes and a zero vector give NaN; parallel and opposite vectors give +1 and -1."""
    v = np.array([1.0, 2.0, 3.0])
    assert math.isnan(cosine(None, v))
    assert math.isnan(cosine(v, np.ones(4)))
    assert math.isnan(cosine(v, np.zeros(3)))
    assert cosine(v, 2 * v) == pytest.approx(1.0)
    assert cosine(v, -v) == pytest.approx(-1.0)
