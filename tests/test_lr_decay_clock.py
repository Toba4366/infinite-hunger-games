"""Tests for the lesson schedule's clock: decay per update, per training game, half-lives and the reset (6F stage 2)."""

# NOTE: these tests pin the schedule function only. That the trainer feeds it the iteration counter, resets
# the promotion epoch and shares one rate across passes rests on code reading (reinforce.py 166, 689, 966, 1032;
# ppo.py 114-119), plus test_lesson_clock_counts_iterations_not_games in test_ppo_options.py.

# Square roots, logs and exponentials for the expected values.
import math

# For approximate float comparison and parametrised cases.
import pytest

# The real schedule function and its config, the code the stage 2 design relies on.
from hunger_games.training.reinforce import RLConfig, scheduled_learning_rate

# The base rate of experiment 6.
ETA0 = 1e-3


def lesson(decay: float, games: int = 64) -> RLConfig:
    """A lesson-schedule config at the base rate, with the given decay per iteration and games per update."""
    # `episodes_per_epoch` is the games per update; the schedule function must ignore it.
    return RLConfig(learning_rate=ETA0, lr_schedule="lesson", lr_lesson_decay=decay, episodes_per_epoch=games)


def test_rate_at_promotion_is_the_base_rate():
    """At t = 0 (the first iteration of a lesson) the rate is exactly the configured learning rate."""
    # Check all three stage 2 schedule cells, with the lesson starting at iteration 0 and at iteration 300.
    for decay, games in ((0.005, 64), (0.005, 128), (0.010, 128)):
        # No promotion yet: t is the epoch itself.
        assert scheduled_learning_rate(lesson(decay, games), 0) == pytest.approx(ETA0, rel=1e-15)
        # A promotion at epoch 300 means epoch 300 is t = 0 of the new lesson.
        assert scheduled_learning_rate(lesson(decay, games), 300, promotion_epoch=300) == pytest.approx(ETA0, rel=1e-15)


@pytest.mark.parametrize("decay", [0.005, 0.010])
def test_each_iteration_multiplies_the_rate_by_exp_minus_d(decay):
    """The ratio of consecutive rates is exp(-d) at every step, however far into the lesson."""
    # The config for this decay.
    rl = lesson(decay)
    # Look at steps near the start, in the middle and deep into a long lesson.
    for t in (0, 1, 50, 500, 999):
        # Rate at t and at t + 1.
        now, after = scheduled_learning_rate(rl, t), scheduled_learning_rate(rl, t + 1)
        # Their ratio is the same constant everywhere: the decay is geometric.
        assert after / now == pytest.approx(math.exp(-decay), rel=1e-12)


@pytest.mark.parametrize(("decay", "games"), [(0.005, 64), (0.005, 128), (0.010, 128)])
def test_half_life_in_updates_games_and_interactions(decay, games):
    """The rate halves after ln 2 / d iterations, which is ln 2 * G / d training games."""
    # Half-life in iterations, a real number (not a whole iteration count).
    half_life = math.log(2) / decay
    # The schedule at that point, evaluated through the function by the exponent it uses.
    rl = lesson(decay, games)
    # A whole number of half-lives gives an exact power of two: use ten half-lives rounded to an iteration.
    ten = round(10 * half_life)
    # The rate at ten half-lives is within the rounding of one iteration of ETA0 / 1024.
    assert scheduled_learning_rate(rl, ten) == pytest.approx(ETA0 / 1024, rel=decay * 1.0)
    # Anchor values quoted in the design page: 138.6 and 69.3 iterations; 8,872 and 17,745 games.
    assert half_life == pytest.approx(138.63 if decay == 0.005 else 69.31, abs=0.01)
    assert half_life * games == pytest.approx(
        {(0.005, 64): 8872, (0.005, 128): 17745, (0.010, 128): 8872}[decay, games], abs=1
    )


def test_rate_ignores_the_games_per_update():
    """The function takes iterations only: changing `episodes_per_epoch` leaves every rate unchanged."""
    # The same decay at 64 and at 128 games per update.
    small, large = lesson(0.005, 64), lesson(0.005, 128)
    # At several iterations the two rates are bit-identical, so the clock counts updates, not games.
    for t in (0, 1, 17, 400):
        assert scheduled_learning_rate(small, t) == scheduled_learning_rate(large, t)


def test_s128g_matches_s64_per_game_at_every_matched_game_count():
    """After the same number of training games S128g (d 0.010, 128 games) has the rate S64 (d 0.005, 64 games) has."""
    # Games divisible by 128, so both batch sizes have finished a whole iteration.
    for games in range(0, 128_001, 128 * 25):
        # S64 has played games / 64 iterations, S128g games / 128.
        s64 = scheduled_learning_rate(lesson(0.005, 64), games // 64)
        s128g = scheduled_learning_rate(lesson(0.010, 128), games // 128)
        # The exponents are 0.005 * games / 64 and 0.010 * games / 128, the same number.
        assert s128g == pytest.approx(s64, rel=1e-12)


def test_s128_is_slower_per_game_than_s64_by_a_factor_of_two_in_the_exponent():
    """S128 at d 0.005 has half the decay per game: its log-rate is half of S64's at matched games."""
    # 25,600 games is 400 iterations at 64 and 200 at 128.
    log64 = math.log(scheduled_learning_rate(lesson(0.005, 64), 400) / ETA0)
    log128 = math.log(scheduled_learning_rate(lesson(0.005, 128), 200) / ETA0)
    # S64 exponent is -2.0, S128's is -1.0.
    assert log64 == pytest.approx(-2.0)
    assert log128 == pytest.approx(log64 / 2)


def test_matching_per_game_does_not_match_per_interaction_when_games_differ_in_length():
    """With d / (G * L) as the decay per learner decision, a longer game makes S128g decay more slowly per decision."""

    # Decay per learner decision for a condition: decay per iteration over (games * decisions per game).
    def per_decision(decay: float, games: int, decisions_per_game: float) -> float:
        # d / (G * L), the exponent's slope against interactions.
        return decay / (games * decisions_per_game)

    # Equal game length in both arms: matching per game is matching per decision.
    assert per_decision(0.010, 128, 260.0) == pytest.approx(per_decision(0.005, 64, 260.0))
    # Stage 1's passive-hunt lesson: about 215 decisions per game at 64 games and 261 at 128 games (from learning.json).
    ratio = per_decision(0.010, 128, 260.7) / per_decision(0.005, 64, 214.9)
    # S128g decays about 17 percent more slowly per decision there, so per-game matching is not per-interaction matching.
    assert ratio < 0.83


def test_promotion_resets_the_clock_for_the_decay_matched_cell():
    """The rate saw-tooths: it falls through a lesson and returns to the base rate at each promotion."""
    # S128g, with promotions at iterations 100 and 180.
    rl = lesson(0.010, 128)
    # Just before the first promotion the rate is exp(-1.0) of the base.
    assert scheduled_learning_rate(rl, 99, promotion_epoch=0) == pytest.approx(ETA0 * math.exp(-0.99))
    # At the promotion epoch itself the rate is back at the base.
    assert scheduled_learning_rate(rl, 100, promotion_epoch=100) == pytest.approx(ETA0)
    # Eighty iterations into the second lesson, a promotion at 180 resets again.
    assert scheduled_learning_rate(rl, 179, promotion_epoch=100) == pytest.approx(ETA0 * math.exp(-0.79))
    assert scheduled_learning_rate(rl, 180, promotion_epoch=180) == pytest.approx(ETA0)
    # A rate is a function of the epochs since the last promotion only: shifting both epochs leaves it unchanged.
    assert scheduled_learning_rate(rl, 250, promotion_epoch=200) == scheduled_learning_rate(rl, 50, promotion_epoch=0)


def test_forced_promotion_after_the_patience_leaves_the_rate_at_exp_minus_ten():
    """After the 1,000-iteration patience, S128g has decayed by exp(-10) and S64 and S128 by exp(-5)."""
    # The rate at the last iteration a patience-limited lesson could reach (t = 1,000).
    assert scheduled_learning_rate(lesson(0.010, 128), 1_000) == pytest.approx(ETA0 * math.exp(-10))
    assert scheduled_learning_rate(lesson(0.005, 128), 1_000) == pytest.approx(ETA0 * math.exp(-5))
    assert scheduled_learning_rate(lesson(0.005, 64), 1_000) == pytest.approx(ETA0 * math.exp(-5))
    # In training games the same patience is 64,000 games at 64 and 128,000 at 128: S128g reaches S64's rate at 64,000.
    assert scheduled_learning_rate(lesson(0.010, 128), 64_000 // 128) == pytest.approx(
        scheduled_learning_rate(lesson(0.005, 64), 64_000 // 64)
    )
