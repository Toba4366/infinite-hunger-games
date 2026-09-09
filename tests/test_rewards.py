"""Tests for the reward schedules and potential-based shaping added by the reward-engineering brief."""

# Arrays for the genome.
import numpy as np

# The brain whose genome the learner plays.
from hunger_games.brain.neural import NeuralBrain

# The configs under test.
from hunger_games.config import NeuralConfig, RewardConfig, SimulationConfig

# The episode player that applies the reward, and the potential it uses.
from hunger_games.training.reinforce import play_rl_episode, potential


def _config(reward: RewardConfig, circle: bool = False) -> SimulationConfig:
    """A small, fast game: four tributes, a short arena, four days (long enough for thirst to kill a random policy).

    With `circle` the game maker's circle is on, so tributes die at different ticks (under thirst alone everyone
    dies on the same tick, and nothing that depends on the field thinning can show).
    """
    # Two learner copies against two voting tributes; sponsors off, the circle only when asked.
    return SimulationConfig(
        seed=3,
        width=40,
        height=40,
        num_players=4,
        max_days=4,
        gamemaker_enabled=circle,
        sponsors_enabled=False,
        neural=NeuralConfig(hidden_layers=(8,)),
        reward=reward,
    )


def _genome() -> np.ndarray:
    """One fixed random policy, so both plays of a game make the same decisions."""
    # The same seed gives the same weights every time.
    return NeuralBrain(chaos=1.0, config=NeuralConfig(hidden_layers=(8,)), rng=np.random.default_rng(0)).genome()


def _returns(reward: RewardConfig, circle: bool = False) -> dict[int, dict]:
    """The learners' outcomes for the fixed policy under one reward config."""
    # Greedy play, so the reward config cannot change which actions are taken.
    return play_rl_episode(_config(reward, circle), None, _genome(), [0, 2], seed=11, greedy=True)["outcomes"]


def _survival_only(**changes: float) -> RewardConfig:
    """A reward with every term off except the survival tick (and whatever the caller turns on)."""
    # Zero everything, then apply the caller's changes.
    return RewardConfig(win=0, death=0, kill=0, damage_taken=0, need_gain=0, placement=0, **changes)


def test_potential_is_the_weighted_sum_of_the_bars_and_zero_by_default():
    """phi(s) is the four weights times the four bars; with the default weights it is 0 for every state."""
    # Defaults: no shaping at all.
    assert potential(RewardConfig(), 0.3, 0.6, 0.9, 0.5) == 0.0
    # Weights on: a plain weighted sum.
    reward = RewardConfig(potential_thirst=1.0, potential_hunger=2.0, potential_health=3.0, potential_weapon=4.0)
    assert potential(reward, 0.5, 0.5, 0.5, 0.5) == 5.0


def test_survival_decay_pays_less_once_tributes_have_died():
    """With decay 1 the survival tick shrinks with the alive fraction, so the total is below the constant version."""
    # The same game twice, with the circle on so a tribute dies while a learner still lives: constant, then decayed.
    constant = _returns(_survival_only(), circle=True)
    decayed = _returns(_survival_only(survive_decay=1.0), circle=True)
    # Every learner earns at most as much, and the copies that outlived a death earn strictly less.
    assert all(decayed[pid]["return"] <= constant[pid]["return"] + 1e-12 for pid in constant)
    assert any(decayed[pid]["return"] < constant[pid]["return"] - 1e-9 for pid in constant)
    # The game is unchanged by the reward (greedy play): the same survival ticks either way.
    assert [decayed[pid]["survival"] for pid in decayed] == [constant[pid]["survival"] for pid in constant]


def test_potential_shaping_telescopes_to_the_change_in_potential():
    """Undiscounted shaping on health alone sums to end health minus start health, and to minus one for the dead."""
    # Only the health potential, discount 1 so the sum telescopes exactly, no survival tick.
    reward = _survival_only(survive_tick=0.0, discount=1.0, potential_health=1.0)
    outcomes = _returns(reward)
    ticks = _config(reward).ticks_per_game
    # Everyone starts at full health (start_health_min 1.0), so the total is final health - 1: in [-1, 0].
    for outcome in outcomes.values():
        assert -1.0 - 1e-9 <= outcome["return"] <= 1e-9
        # A tribute that died has a terminal potential of 0: exactly -1.
        if outcome["survival"] < ticks:
            assert abs(outcome["return"] + 1.0) < 1e-9


def test_endgame_kill_bonus_and_new_fields_round_trip_through_the_config():
    """The new reward fields survive to_dict / from_dict and default to off."""
    # A config with the schedule fields set.
    reward = RewardConfig(survive_decay=1.0, kill_endgame=2.0, potential_thirst=0.5)
    back = SimulationConfig.from_dict(SimulationConfig(reward=reward).to_dict()).reward
    assert (back.survive_decay, back.kill_endgame, back.potential_thirst) == (1.0, 2.0, 0.5)
    # Defaults: every schedule off, so the reward is exactly the one the first experiments used.
    default = RewardConfig()
    assert (default.survive_decay, default.kill_endgame) == (0.0, 0.0)
    assert (default.potential_thirst, default.potential_hunger, default.potential_health, default.potential_weapon) == (
        0.0,
        0.0,
        0.0,
        0.0,
    )


def test_context_potential_is_zero_by_default_and_reads_the_context():
    """Nothing switched on gives 0; the hazard term is a penalty; water counts only while thirsty."""
    from hunger_games.config import RewardConfig
    from hunger_games.training.reinforce import context_potential

    context = (0.25, 0.5, True, False, True)
    assert context_potential(RewardConfig(), context) == 0.0
    assert context_potential(RewardConfig(), None) == 0.0
    reward = RewardConfig(potential_hazard=2.0, potential_water_when_thirsty=1.0, potential_grass_when_hungry=1.0)
    # -2 (danger) + 0.75 (water, thirsty) + 0 (grass, not hungry).
    assert abs(context_potential(reward, context) - (-2.0 + 0.75)) < 1e-9
    # Not thirsty: the water term vanishes.
    assert abs(context_potential(reward, (0.25, 0.5, False, False, False)) - 0.0) < 1e-9


def test_contextual_shaping_runs_in_an_episode_and_survives_the_round_trip():
    """An episode with the contextual potentials on plays and rewards stay finite; the fields survive to_dict."""
    import numpy as np

    from hunger_games.brain.neural import NeuralBrain
    from hunger_games.config import NeuralConfig, RewardConfig, SimulationConfig
    from hunger_games.training.reinforce import play_rl_episode

    reward = RewardConfig(potential_hazard=1.0, potential_water_when_thirsty=0.5, potential_grass_when_hungry=0.5)
    config = SimulationConfig(
        seed=3, width=40, height=40, num_players=6, max_days=2, reward=reward, neural=NeuralConfig((8,))
    )
    genome = NeuralBrain(config=config.neural, rng=np.random.default_rng(0)).genome()
    result = play_rl_episode(config, None, genome, [0, 3], seed=4, greedy=True)
    assert all(np.isfinite(r).all() for r in result["rewards"].values())
    back = SimulationConfig.from_dict(config.to_dict()).reward
    assert (back.potential_hazard, back.potential_water_when_thirsty, back.potential_grass_when_hungry) == (
        1.0,
        0.5,
        0.5,
    )
