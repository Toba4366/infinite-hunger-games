"""training/reinforce.py - reinforcement learning by policy gradient (REINFORCE with a value baseline).

The genetic algorithm scores whole games. Reinforcement learning scores
every action: after each tick the learner gets a reward (see `RewardConfig`
in config.py), and the policy network is nudged to make well-rewarded
actions more likely. A second network, the value network, predicts how much
reward is still to come from a state; subtracting that prediction (the
"baseline") makes the learning signal far less noisy. This is the simplest
actor-critic method, written in plain numpy on top of brain/mlp.py.

Everything a researcher asks for is logged per epoch: policy loss, value
loss, policy entropy, training reward, validation reward on held-out seeds,
survival time, win and kill rates, wall-clock time, and the behaviour
telemetry from research/telemetry.py.
"""

# JSON for saving policies and histories.
import json

# Timing.
import time

# Type hints.
from collections.abc import Callable

# Settings and stats.
from dataclasses import asdict, dataclass, field, replace

# Filesystem paths.
from pathlib import Path

# numpy for everything numeric.
import numpy as np

# Brain construction.
from hunger_games.brain import Brain, create_brain

# The maths engine and optimiser.
from hunger_games.brain.grow import widen, widen_adam
from hunger_games.brain.mlp import MLP, Adam

# The neural brain and the softmax.
from hunger_games.brain.neural import MASK_NEUTRAL, MENU_SIZE, NeuralBrain, softmax

# Settings.
from hunger_games.config import NeuralConfig, RewardConfig, SimulationConfig

# The game.
from hunger_games.game import Game

# The perception vector size.
from hunger_games.perception import VECTOR_SIZE

# The body.
from hunger_games.player import Player

# Recordings for the training feed.
from hunger_games.recorder import Recorder, Recording

# Behaviour measurement.
from hunger_games.research.telemetry import BehaviorTelemetry

# Custom setups.
from hunger_games.scenario import Scenario

# The shared training pieces.
from hunger_games.training.common import (
    Curriculum,
    EventLog,
    IterationStats,
    LearnerSpec,
    build_learner,
    champion_key,
    count_confirmations,
    episode_config,
    learner_ids,
    memory_mb,
    run_confirmation,
    run_jobs,
    stage_config,
    stage_learners,
    validation_seeds,
)

# The learning-rate schedules `RLConfig.lr_schedule` accepts.
LR_SCHEDULES = ("constant", "linear", "cosine", "lesson")
# The diagnostic levels `RLConfig.instrument` accepts: nothing, the cheap per-update measurements, or those plus
# the extra forward passes (per-pass KL, entropy before and after, critic fit after the update), or those plus the
# mechanism measurements for experiment 6G (importance-ratio summaries, effective sample size, gradient and step
# cosines, optimiser-step counters). "mechanism" is a superset of "full"; the three older levels write what they wrote.
INSTRUMENT_LEVELS = ("off", "basic", "full", "mechanism")


def cosine(a: np.ndarray | None, b: np.ndarray | None) -> float:
    """Cosine of the angle between two flat vectors: 1 same direction, 0 unrelated, -1 opposite. NaN if undefined."""
    # No vector yet (the first update has no predecessor), or vectors of different sizes (the network grew): undefined.
    if a is None or b is None or a.shape != b.shape:
        return float("nan")
    # The two lengths; a zero-length vector has no direction.
    length = float(np.linalg.norm(a)) * float(np.linalg.norm(b))
    # Dot product over the product of lengths.
    return float(np.dot(a, b)) / length if length > 0.0 else float("nan")


def flat_weights(network) -> np.ndarray:
    """Every weight and bias of a network laid end to end in one vector (a copy)."""
    # Layer by layer: the weight matrix, then the bias vector.
    return np.concatenate([part.ravel() for pair in zip(network.weights, network.biases, strict=True) for part in pair])


@dataclass
class RLConfig:
    """Every knob of the policy-gradient learner."""

    # How many epochs (rounds of collect-then-update) to run.
    epochs: int = 30
    # Games played per epoch to collect experience. One learner per game is the default since 0.10.0, so this is
    # also the number of learner trajectories per update; 24 keeps the 0.9.0 default of 4 games of 6 copies.
    episodes_per_epoch: int = 24
    # How many tributes in each game are driven by the learning policy (the rest use the config's brain). One is
    # the default since 0.10.0: six copies in one arena fought each other, inflated every win rate (a game counted
    # as won when any copy won) and made the hunting lessons passable by fratricide; the copy count is now an
    # experimental condition, not the definition of the problem.
    learners_per_game: int = 1
    # Step size for the policy network.
    learning_rate: float = 1e-3
    # Step size for the value network.
    value_learning_rate: float = 3e-3
    # Bonus for keeping the policy varied (prevents collapsing onto one action too early).
    entropy_bonus: float = 0.01
    # Hidden layer widths of the value network.
    value_hidden: tuple[int, ...] = (32,)
    # Games played per epoch with the greedy policy on fixed seeds, for validation. Six since 0.10.0: with one
    # learner a game is a rarer win than with six copies, and two games made the win criterion a coin flip.
    validation_games: int = 6
    # The first validation seed (validation game i uses this + i when the seeds are fixed).
    validation_seed: int = 90000
    # Whether every epoch plays a fresh block of validation seeds (see `validation_seeds` in training/common.py).
    # On since 0.11.0: experiment 5's baseline overfitted the fixed seeds, passing windows that fresh seeds failed.
    rotate_validation: bool = True
    # Gradients larger than this are scaled down (training stability).
    max_grad_norm: float = 5.0
    # CPU cores for collecting episodes.
    workers: int = 1
    # The trainer's own seed.
    seed: int | None = None
    # Whether to record the first training game of every epoch for the dashboard's training feed.
    record_showcase: bool = True
    # Units added to every hidden layer of the policy each time the curriculum promotes it (Net2WiderNet, see
    # brain/grow.py): the network keeps computing the same function and gains capacity for the harder lesson. 0: never.
    grow_on_promotion: int = 0
    # Widen by the same amount when validation has not improved for this many iterations (0: never). A plateau
    # is the brief's other trigger: capacity is added when learning has stalled, not only when the lesson changes.
    grow_patience: int = 0
    # After every promotion, replay this many greedy games on each lesson already passed and keep the win rate,
    # survival share and kills per copy in the record's extras (a retention matrix, see training/retention.py). 0: never.
    retention_games: int = 0
    # How the policy step size changes over the run (0.12.0, off by default): "constant" keeps `learning_rate` for
    # every epoch; "linear" and "cosine" fall from `learning_rate` to `lr_min` over `lr_horizon` epochs; "lesson"
    # decays by exp(-lr_lesson_decay * t) with t the epochs since the last curriculum promotion. See
    # `scheduled_learning_rate` below for the formulas. The value optimiser is scaled by the same factor.
    lr_schedule: str = "constant"
    # The floor the linear and cosine schedules fall to.
    lr_min: float = 0.0
    # The schedule's horizon in epochs; None means `epochs`. Progress along it is min(1, epoch / horizon).
    lr_horizon: int | None = None
    # The lesson schedule's decay per epoch since the last promotion (0 keeps the rate flat).
    lr_lesson_decay: float = 0.0
    # Training diagnostics (off by default): "off" writes exactly the records older versions wrote; "basic" adds
    # `diag_*` columns (gradient norms, update-to-weight ratios, Adam scale, rates, and for PPO the clip fraction,
    # approximate KL and critic explained variance); "full" adds the measurements that need extra forward passes.
    # Reading only: no random draws and no change to any value the update uses (tests/test_instrumentation.py).
    instrument: str = "off"
    # Collect-and-update rounds per iteration (owner-approved option for experiment 6G, default 1 = the old loop). Each
    # round plays `episodes_per_epoch` fresh games and takes one update; validation, the record and the curriculum
    # look happen once, after the last round. The learning rate is set once per iteration, not once per round.
    updates_per_iteration: int = 1

    def __post_init__(self) -> None:
        """Reject a schedule name the trainer does not know, at construction rather than at the first epoch."""
        # A round count must be a whole number of at least one (a bool is an int in Python, so it is refused by name).
        if isinstance(self.updates_per_iteration, bool) or not isinstance(self.updates_per_iteration, int):
            raise ValueError(f"updates_per_iteration must be an int >= 1, not {self.updates_per_iteration!r}")
        if self.updates_per_iteration < 1:
            raise ValueError(f"updates_per_iteration must be an int >= 1, not {self.updates_per_iteration!r}")
        # The four names `scheduled_learning_rate` understands.
        if self.lr_schedule not in LR_SCHEDULES:
            raise ValueError(f"lr_schedule must be one of {LR_SCHEDULES}, not {self.lr_schedule!r}")
        # The three diagnostic levels.
        if self.instrument not in INSTRUMENT_LEVELS:
            raise ValueError(f"instrument must be one of {INSTRUMENT_LEVELS}, not {self.instrument!r}")


def scheduled_learning_rate(rl: RLConfig, epoch: int, promotion_epoch: int = 0) -> float:
    """The policy step size for `epoch` under `rl.lr_schedule`.

    A pure function of (epoch, the epoch of the last promotion, the config), so there is no scheduler state to save:
    a checkpoint (`training/checkpoint.py`) only has to store `promotion_epoch`, which it does with the rest of the
    trainer's attributes.
    """
    # Constant: the configured rate, untouched.
    if rl.lr_schedule == "constant":
        return rl.learning_rate
    # Lesson: the rate decays with the epochs since the last promotion (the whole run, without a curriculum).
    if rl.lr_schedule == "lesson":
        return rl.learning_rate * float(np.exp(-rl.lr_lesson_decay * (epoch - promotion_epoch)))
    # Linear and cosine: how far along the horizon we are, from 0 to 1.
    horizon = rl.lr_horizon if rl.lr_horizon is not None else rl.epochs
    progress = min(1.0, epoch / max(1, horizon))
    # Linear: a straight line from the rate down to the floor.
    if rl.lr_schedule == "linear":
        return rl.lr_min + (rl.learning_rate - rl.lr_min) * (1.0 - progress)
    # Cosine: the same journey along half a cosine wave, slow at both ends.
    return rl.lr_min + 0.5 * (rl.learning_rate - rl.lr_min) * (1.0 + float(np.cos(np.pi * progress)))


def merge_round_extras(rounds: list[dict]) -> dict:
    """Fold the `update_extras` of several update rounds into the one dictionary the iteration's row carries.

    Counts add up (PPO's passes completed), flags are true if any round set them (an early stop), and every other
    number is the mean of the rounds, ignoring a NaN round when another round has a value (PPO's `kl` is NaN
    until a target is set). Keys follow the last round, which has every key the others have.
    """
    # The merged dictionary, built key by key.
    merged: dict = {}
    for key in rounds[-1]:
        # This key's value in every round that has it.
        values = [extras[key] for extras in rounds if key in extras]
        # A flag: true when any round raised it (bool is tested first because it is also an int).
        if isinstance(values[0], bool):
            merged[key] = any(values)
        # A count: the rounds' counts add up.
        elif isinstance(values[0], int):
            merged[key] = int(sum(values))
        # A measurement: the mean of the rounds that produced one.
        else:
            real = [v for v in values if not np.isnan(v)]
            merged[key] = float(np.mean(real)) if real else float("nan")
    # Done.
    return merged


def merge_round_diagnostics(rounds: list[dict]) -> dict:
    """Keep every round's `diag_*` columns: the plain name holds the last round, `_r1`, `_r2`, ... each round's own.

    The last round is the state the iteration ends in, so the plain columns still mean "the update behind this row's
    weights", as they do with one round, and an analysis written for one round keeps working.
    """
    # The last round under the plain names.
    merged: dict = dict(rounds[-1])
    # Every round under its own suffix (the first round is `_r1`).
    for number, diagnostics in enumerate(rounds, start=1):
        for key, value in diagnostics.items():
            merged[f"{key}_r{number}"] = value
    # Done.
    return merged


@dataclass
class EpochStats:
    """What happened in one epoch."""

    # Which epoch (0 first).
    epoch: int
    # Mean policy loss over the update.
    policy_loss: float
    # Mean value loss (squared error of the baseline).
    value_loss: float
    # Mean policy entropy at the decisions made (nats).
    entropy: float
    # Mean total reward per learner episode during collection.
    train_return: float
    # Mean total reward per learner episode on the validation seeds (greedy policy).
    val_return: float
    # Mean ticks survived by learners during collection.
    train_survival: float
    # Mean ticks survived on validation.
    val_survival: float
    # Fraction of learner episodes that won, training.
    win_rate: float
    # Fraction of learner episodes that won, validation.
    val_win_rate: float
    # Mean kills per learner episode, training.
    kill_rate: float
    # Wall-clock seconds this epoch took.
    seconds: float
    # Total seconds since training started.
    cumulative_seconds: float
    # The policy genome after this epoch's update (a copy).
    genome: np.ndarray = field(repr=False, default=None)  # type: ignore[assignment]
    # Behaviour telemetry summary from this epoch's training episodes.
    telemetry: dict = field(default_factory=dict, repr=False)
    # A recording of one real training game from this epoch (the dashboard's training feed).
    showcase: Recording | None = field(default=None, repr=False)

    def to_row(self) -> dict:
        """A JSON-friendly dictionary without the big arrays."""
        # Everything but the genome, telemetry and showcase recording.
        return {k: v for k, v in self.__dict__.items() if k not in ("genome", "telemetry", "showcase")}


def opponent_kills(eliminations, learner_ids: list[int]) -> dict[int, int]:
    """How many voting opponents each learner copy killed, from the game's elimination records.

    A copy's `kills` counts every tribute it killed, other copies included, so a lesson judged on kills can be
    passed by copies fighting each other. This counts only kills whose victim was not a learner.
    """
    # One count per learner.
    counts = {pid: 0 for pid in learner_ids}
    # Every elimination with a learner as the killer and a non-learner as the victim.
    for record in eliminations:
        if record.killer_id in counts and record.victim_id not in counts:
            counts[record.killer_id] += 1
    return counts


def context_potential(reward: RewardConfig, context: tuple | None) -> float:
    """The potential of a decision's context: minus the hazard term in the danger zone, plus the nearness of water
    while thirsty and of grass while hungry. `context` is (water distance, grass distance, thirsty, hungry,
    in danger zone), all as the perception scaled them (distances 1.0 when out of range); None gives 0.
    """
    # No context yet (the first decision), or nothing switched on.
    if context is None:
        return 0.0
    water_distance, grass_distance, thirsty, hungry, in_danger = context
    return (
        -reward.potential_hazard * float(in_danger)
        + reward.potential_water_when_thirsty * (1.0 - float(water_distance)) * float(thirsty)
        + reward.potential_grass_when_hungry * (1.0 - float(grass_distance)) * float(hungry)
    )


def potential(reward: RewardConfig, thirst: float, hunger: float, health: float, weapon: float) -> float:
    """The shaping potential phi(s): the reward's four potential weights times the bars (0 when all weights are 0)."""
    # A weighted sum; every weight is 0 by default, so this is 0 unless a run asks for shaping.
    return (
        reward.potential_thirst * thirst
        + reward.potential_hunger * hunger
        + reward.potential_health * health
        + reward.potential_weapon * weapon
    )


def play_rl_episode(
    config: SimulationConfig,
    scenario: Scenario | None,
    genome,
    learner_ids: list[int],
    seed: int,
    greedy: bool,
    record: bool = False,
) -> dict:
    """Play one game with the policy driving `learner_ids`, and return their
    experience: per learner, the perception vectors, chosen menu indices and
    rewards, plus outcomes and behaviour telemetry. A top-level function so
    worker processes can run it.
    """
    # A config copy with this episode's seed.
    game_config = SimulationConfig(**{**config.to_dict_raw(), "seed": seed})
    # The lesson's masks as arrays: a 0/1 keep vector over the inputs and a bool allowed vector over the menu.
    input_keep = None
    if game_config.neural.input_mask is not None:
        input_keep = np.zeros(VECTOR_SIZE)
        input_keep[list(game_config.neural.input_mask)] = 1.0
    action_allowed = None
    if game_config.neural.action_mask is not None:
        action_allowed = np.zeros(MENU_SIZE, dtype=bool)
        action_allowed[list(game_config.neural.action_mask)] = True
    # The learners' brains, kept so we can read their last choice.
    learners: dict[int, Brain] = {}
    # The learner description: a flat neural genome (the common case) or a LearnerSpec of any kind.
    spec = genome if isinstance(genome, LearnerSpec) else LearnerSpec("neural", genome, game_config.neural)

    # Brain factory: learners get the policy, everyone else the config's brain.
    def factory(index: int, rng: np.random.Generator) -> Brain:
        # A learner.
        if index in learner_ids:
            # Greedy validation uses chaos 0 (argmax); training samples at temperature 1.
            brain = build_learner(spec, 0.0 if greedy else 1.0, rng)
            # The lesson's masks, if any, restrict what the learner sees and may do.
            brain.set_masks(input_keep, action_allowed, legal=game_config.neural.legal_mask)
            # Remember it.
            learners[index] = brain
            return brain
        # An opponent.
        return create_brain(
            game_config.brain_name,
            game_config.chaos,
            rng,
            game_config.neural,
            game_config.endgame_instinct,
            game_config.voting_genes,
            game_config.block_program,
        )

    # The game.
    game = Game(game_config, 0, brain_factory=factory, scenario=scenario)
    # Telemetry for the learners only.
    telemetry = BehaviorTelemetry(game.arena.width, game.arena.height, set(learner_ids)).attach(game)
    # Experience per learner: vectors, indices, rewards.
    vectors: dict[int, list] = {i: [] for i in learner_ids}
    # Indices.
    indices: dict[int, list] = {i: [] for i in learner_ids}
    # Rewards.
    rewards: dict[int, list] = {i: [] for i in learner_ids}
    # The reward weights.
    reward = game_config.reward
    # Previous stats per learner, for shaping rewards from changes.
    previous: dict[int, tuple] = {}
    # Whether each learner has already received a death penalty.
    dead_paid: set[int] = set()
    # The last known distances to water and grass per learner, for the approach reward.
    last_distances: dict[int, tuple[float, float, bool, bool, bool]] = {}

    # Decision hook: record the state and the chosen index.
    def on_decision(player: Player, perception, action) -> None:
        # Only learners.
        if player.player_id not in learners:
            return
        # Approach shaping: reward the previous action for closing the distance to what was needed.
        pid = player.player_id
        previous_distances = last_distances.get(pid)
        if previous_distances is not None and rewards[pid]:
            # The fifth entry (in the danger zone) belongs to the contextual potentials, not to this term.
            water_before, grass_before, was_thirsty, was_hungry, _ = previous_distances
            if was_thirsty and water_before != float("inf") and perception.water_distance != float("inf"):
                rewards[pid][-1] += reward.approach * (water_before - perception.water_distance)
            if was_hungry and grass_before != float("inf") and perception.grass_distance != float("inf"):
                rewards[pid][-1] += reward.approach * (grass_before - perception.grass_distance)
        # Remember this tick's distances and needs for the next comparison, and whether they stand in the danger
        # zone (input 35 of the vector), for the contextual potentials.
        last_distances[pid] = (
            perception.water_distance,
            perception.grass_distance,
            perception.thirst < 0.5 and not perception.in_water,
            perception.hunger < 0.5 and perception.food_count == 0,
            bool(perception.to_vector()[35] > 0.0),
        )
        # The vector as the learner saw it (masked inputs zeroed) and the index (recovered from the action).
        seen = perception.to_vector()
        vectors[player.player_id].append(seen if input_keep is None else np.where(input_keep > 0, seen, MASK_NEUTRAL))
        # The chosen index (every learner brain records it).
        indices[player.player_id].append(getattr(learners[player.player_id], "last_index", 0))
        # The mask this decision was made under (None when nothing was masked), one row per step.
        allowed_rows.setdefault(player.player_id, []).append(getattr(learners[player.player_id], "last_allowed", None))
        # A placeholder reward, filled in at the end of the tick.
        rewards[player.player_id].append(0.0)

    # The mask of every decision, per learner (filled by the decision hook).
    allowed_rows: dict[int, list] = {}

    # The context of each learner's previous decision, for the contextual potentials.
    previous_context: dict[int, tuple] = {}

    # Tick hook: compute this tick's reward for every learner that decided.
    def on_tick(current: Game) -> None:
        # The share of the field still alive, for the survival decay and the endgame kill bonus.
        alive = len(current.alive_players) / max(1, len(current.players))
        # Each learner.
        for pid in learner_ids:
            # The body.
            player = current.player_by_id[pid]
            # Their previous bars: thirst, hunger, health, kills, weapon quality.
            prev = previous.get(pid, (player.thirst, player.hunger, player.health, player.kills, player.weapon_quality))
            # Whether they were alive going into this tick (the death tick itself still counts as a transition).
            was_alive = pid not in dead_paid
            # Start from nothing.
            r = 0.0
            # Alive: survival and shaping.
            if player.alive:
                # Survival, scaled down as the field thins when `survive_decay` is on (alive ** 0 is 1: constant).
                r += reward.survive_tick * alive**reward.survive_decay
                # Health lost.
                r += reward.damage_taken * max(0.0, prev[2] - player.health)
                # Needs restored while low.
                if prev[0] < 0.5:
                    r += reward.need_gain * max(0.0, player.thirst - prev[0])
                if prev[1] < 0.5:
                    r += reward.need_gain * max(0.0, player.hunger - prev[1])
            # Just died: the penalty, once.
            elif pid not in dead_paid:
                r += reward.death
                dead_paid.add(pid)
            # Kills this tick, each worth the flat bonus plus the endgame bonus times the dead fraction.
            r += (reward.kill + reward.kill_endgame * (1.0 - alive)) * (player.kills - prev[3])
            # Potential-based shaping for the transition just made: discount * phi(now) - phi(before), with phi 0 for
            # the dead (a terminal state); nothing once the tribute is already dead, because there is no transition.
            if was_alive:
                before = potential(reward, prev[0], prev[1], prev[2], prev[4])
                now = potential(reward, player.thirst, player.hunger, player.health, player.weapon_quality)
                r += reward.discount * (now if player.alive else 0.0) - before
                # The contextual potentials, between the previous decision's context and this one's (the decision
                # hook fires before this tick hook, so `last_distances` already holds this tick's context).
                if reward.potential_hazard or reward.potential_water_when_thirsty or reward.potential_grass_when_hungry:
                    context_before = context_potential(reward, previous_context.get(pid))
                    context_now = context_potential(reward, last_distances.get(pid)) if player.alive else 0.0
                    r += reward.discount * context_now - context_before
            # The context for the next transition.
            previous_context[pid] = last_distances.get(pid)
            # Remember for next tick.
            previous[pid] = (player.thirst, player.hunger, player.health, player.kills, player.weapon_quality)
            # Attach to the last decision, if there was one this tick.
            if rewards[pid] and len(rewards[pid]) == len(vectors[pid]):
                rewards[pid][-1] += r

    # Register.
    game.decision_hooks.append(on_decision)
    # And the tick hook (after telemetry's, so death bookkeeping is done).
    game.tick_hooks.append(on_tick)
    # Play, recording every tick if asked.
    recording = Recorder(game).record_all() if record else None
    # Finish (a no-op if the recorder already ran the game to the end).
    game.run()
    # Who hunted: opponent kills per copy, from the elimination records.
    hunted = opponent_kills(game.eliminations, learner_ids)
    # End-of-game bonuses.
    n = len(game.players)
    # Each learner.
    outcomes = {}
    for pid in learner_ids:
        # The body.
        player = game.player_by_id[pid]
        # Placement bonus.
        bonus = reward.placement * (n - (player.placement or n)) / max(1, n - 1)
        # Win bonus.
        if player.alive and len(game.alive_players) == 1:
            bonus += reward.win
        # Attach to the last decision.
        if rewards[pid]:
            rewards[pid][-1] += bonus
        # Outcomes (opponent kills count only voting opponents this copy killed, never other copies).
        outcomes[pid] = {
            "return": float(sum(rewards[pid])),
            "survival": game.death_ticks.get(pid, game.tick),
            "won": int(player.alive and len(game.alive_players) == 1),
            "kills": player.kills,
            "opponent_kills": hunted[pid],
            # Supplies picked up and medkits used, successes only.
            "loots": player.pickups + player.heals,
        }
    # Package (learner_won: did any learner copy win this game?).
    return {
        "learner_won": bool(any(o["won"] for o in outcomes.values())),
        # Environment steps: the ticks the whole game lasted. The game runs to its end after the learners die, so
        # this is longer than any learner's survival, and it is what the machine actually simulated (0.12.3).
        "game_ticks": int(game.tick),
        # Learner interactions: the decisions every learner copy made, one per training row (0.12.3).
        "learner_decisions": int(sum(len(r) for r in rewards.values())),
        # Did any copy kill anyone this game, other copies included? The hunting lessons are judged on the share
        # of such games (the user's decision of 2026-09-08: copies fighting each other is still learning to hunt);
        # `opponent_kills` keeps the count of voting opponents killed, reported separately.
        "learner_hunted": bool(any(o["kills"] > 0 for o in outcomes.values())),
        # Did any copy pick up loot or use a medkit this game, and succeed? The recover lesson is judged on the
        # share of such games. Until 0.10.2 this counted the pressed actions, and a random brain alone presses
        # pick-up often enough to "loot" in every game; only a take from a stocked cell or a used medkit counts now.
        "learner_looted": bool(any(o["loots"] > 0 for o in outcomes.values())),
        "vectors": {pid: np.asarray(v) for pid, v in vectors.items()},
        "indices": {pid: np.asarray(v, dtype=int) for pid, v in indices.items()},
        "rewards": {pid: np.asarray(v, dtype=float) for pid, v in rewards.items()},
        "outcomes": outcomes,
        "telemetry": telemetry.summary(),
        "recording": recording,
        # Which menu items were allowed (None: all), so the update masks the same logits the learner did.
        "action_allowed": action_allowed,
        # The same, per step, when the mask varied within the game (the legality mask); None otherwise.
        "allowed": {
            pid: (np.asarray(rows, dtype=bool) if rows and rows[0] is not None else None)
            for pid, rows in allowed_rows.items()
        },
    }


def _run_episode_job(args: tuple) -> dict:
    """Unpack a job tuple for the process pool."""
    # Forward.
    return play_rl_episode(*args)


def network_copy(network: MLP) -> list[tuple[np.ndarray, np.ndarray]]:
    """Copies of a network's (weights, bias) pairs, layer by layer, for measuring how far an update moved them."""
    # Copies, so nothing the optimiser does later can reach them.
    return [(w.copy(), b.copy()) for w, b in zip(network.weights, network.biases, strict=True)]


def explained_variance(predicted: np.ndarray, target: np.ndarray) -> float:
    """1 - Var(target - predicted) / Var(target): 1 is a perfect critic, 0 no better than the mean, below 0 worse."""
    # The spread of the targets; a constant target has nothing to explain.
    spread = float(np.var(target))
    if spread < 1e-12:
        return float("nan")
    # The share of that spread the critic's errors leave over.
    return float(1.0 - np.var(target - predicted) / spread)


class ReinforceTrainer:
    """Trains a NeuralBrain policy by REINFORCE with a learned value baseline."""

    # Label for run folders and champion files (PPO overrides it).
    method = "reinforce"

    def __init__(
        self,
        config: SimulationConfig,
        rl: RLConfig,
        scenario: Scenario | None = None,
        initial_genome: np.ndarray | None = None,
        curriculum: Curriculum | None = None,
    ) -> None:
        """Create a fresh policy and value network, or start the policy from a given genome (a warm start)."""
        # Settings.
        self.config = config
        # Learner settings.
        self.rl = rl
        # The curriculum (opponents grow as the learner improves), if any; it judges wins against chance, so it
        # needs the learner count and the validation games per iteration.
        self.curriculum = curriculum
        if curriculum is not None:
            curriculum.config.learners = rl.learners_per_game
            curriculum.config.games_per_iteration = rl.validation_games or rl.episodes_per_epoch
        # Confirmation batches played so far, so each gets fresh seeds.
        self._confirmations = 0
        # The event monitor.
        self.events = EventLog()
        # The unified per-iteration history every method shares.
        self.learning_history: list[IterationStats] = []
        # The best mean score seen (for "new record" events).
        self.best_mean_score = -np.inf
        # Optional custom setup.
        self.scenario = scenario
        # The trainer's own randomness.
        self.rng = np.random.default_rng(rl.seed)
        # The policy network (same architecture the NeuralBrain uses).
        self.policy = NeuralBrain(chaos=1.0, config=config.neural, rng=self.rng).network
        # A warm start: begin from an existing policy (an imitation-pretrained one, or an earlier champion).
        if initial_genome is not None:
            self.policy.set_genome(np.asarray(initial_genome, dtype=float))
        # The value network: state in, one number out.
        self.value = MLP([VECTOR_SIZE, *rl.value_hidden, 1], config.neural.activation, "xavier_uniform", rng=self.rng)
        # Optimisers.
        self.policy_optimizer = Adam(self.policy, rl.learning_rate)
        # Value optimiser.
        self.value_optimizer = Adam(self.value, rl.value_learning_rate)
        # History.
        self.history: list[EpochStats] = []
        # Epoch counter.
        self.epoch = 0
        # Stop flag.
        self._stop = False
        # Training start time.
        self._started: float | None = None
        # The genome with the best (stage, validation win rate, validation return) so far.
        self.best_genome: np.ndarray | None = None
        # Its validation return (kept for the champion file's fitness field).
        self.best_val_return = -np.inf
        # Its comparison key.
        self.best_key: tuple[int, float, float] | None = None
        # The architecture the champion genome belongs to (the policy may have grown since it was recorded).
        self.best_neural: NeuralConfig = config.neural
        # The epoch the curriculum last promoted at (0 until it does): the clock the "lesson" schedule counts from.
        self._promotion_epoch = 0
        # What the last `_update` wants in the epoch's record (PPO's KL and early-stop fields; empty for REINFORCE).
        self.update_extras: dict = {}
        # Diagnostics (only filled when `rl.instrument` is not "off"): the gradients seen by `_clip` this epoch,
        # per network, and the finished `diag_*` columns for the epoch's record.
        self._grad_log: dict[str, list[tuple[float, list[float]]]] = {"policy": [], "value": []}
        self.diag_extras: dict = {}
        # Mechanism diagnostics (level "mechanism" only): the sum of this update's pre-clip gradients per network, the
        # previous update's sum (for the successive-update cosine), the cumulative Adam steps taken, and the policy
        # and value displacements of each round of the current iteration (for the round cosine).
        self._grad_sum: dict[str, np.ndarray | None] = {"policy": None, "value": None}
        self._prev_direction: dict[str, np.ndarray | None] = {"policy": None, "value": None}
        self._adam_steps: dict[str, int] = {"policy": 0, "value": 0}
        self._round_steps: list[dict[str, np.ndarray]] = []

    # ------------------------------------------------------------ episodes

    @property
    def settings(self):
        """The trainer's own settings dataclass (every trainer exposes this name for run folders)."""
        # The RL settings.
        return self.rl

    def _learner_ids(self) -> list[int]:
        """Which tribute slots the policy drives (spread across the roster)."""
        # Shared rule.
        return learner_ids(self.config.num_players, stage_learners(self.curriculum, self.rl.learners_per_game))

    def learner_spec(self) -> LearnerSpec:
        """The current policy as something a worker can rebuild."""
        # Neural.
        return LearnerSpec("neural", self.policy.genome().copy(), self.config.neural)

    def champion_spec(self) -> LearnerSpec:
        """The best policy so far."""
        # Neural.
        return LearnerSpec("neural", np.asarray(self.champion, dtype=float), self.best_neural)

    def _apply_curriculum(self) -> None:
        """Size the roster for the current curriculum stage: learner copies plus that stage's opponents."""
        # Nothing to do without a curriculum.
        if self.curriculum is None:
            return
        # Learners plus opponents.
        # The config the curriculum started from, so one lesson's rules do not leak into the next.
        if not hasattr(self, "_stage_base"):
            self._stage_base = self.config
        self.config = stage_config(self._stage_base, self.curriculum.stage_spec, self.rl.learners_per_game)

    def _episode_config(self, seed: int) -> SimulationConfig:
        """The config for one training episode: the stage config with one of its variants chosen by the seed."""
        # No curriculum: the config as it is.
        return episode_config(self.config, self.curriculum.stage_spec if self.curriculum is not None else None, seed)

    def _record_iteration(
        self,
        scores: list[float],
        entropy: float,
        mean_length: float,
        win_rate: float,
        val_score: float,
        seconds: float,
        extra: dict,
        telemetry: dict,
        showcase,
        val_win_rate: float = 0.0,
        kills: float = 0.0,
        hunts: float = 0.0,
        loots: float = 0.0,
        opponent_kills: float = 0.0,
    ) -> IterationStats:
        """Append a unified IterationStats, log events, and advance the curriculum."""
        # Mean.
        mean_score = float(np.mean(scores)) if scores else 0.0
        # Stage info, read before the curriculum moves on: this iteration was played on the current lesson.
        stage = self.curriculum.stage if self.curriculum is not None else 0
        opponents = self.curriculum.opponents if self.curriculum is not None else self.config.num_players - 1
        lesson = self.curriculum.stage_spec.name if self.curriculum is not None else ""
        # The stats.
        stats = IterationStats(
            iteration=len(self.learning_history),
            scores=list(scores),
            mean_score=mean_score,
            best_score=float(max(scores)) if scores else 0.0,
            entropy=entropy,
            mean_length=mean_length,
            win_rate=win_rate,
            val_score=val_score,
            val_win_rate=val_win_rate,
            seconds=seconds,
            cumulative_seconds=(self.learning_history[-1].cumulative_seconds if self.learning_history else 0.0)
            + seconds,
            stage=stage,
            opponents=opponents,
            lesson=lesson,
            kills=kills,
            copy_kills=max(0.0, kills - opponent_kills),
            hunt_rate=hunts,
            loot_rate=loots,
            memory_mb=memory_mb(),
            extra=extra,
            learner=self.learner_spec().genome,
            telemetry=telemetry,
            showcase=showcase,
        )
        # Keep.
        self.learning_history.append(stats)
        # Events.
        self.events.add(
            "rollout",
            f"iteration {stats.iteration}: mean score {mean_score:.2f}, length {mean_length:.0f} ticks, win rate {win_rate:.2f}",
        )
        if mean_score > self.best_mean_score:
            self.best_mean_score = mean_score
            self.events.add("record", f"new best mean score {mean_score:.2f}")
        # Curriculum (promotion is judged on the validation games when there are any, else on training games).
        judged_win = val_win_rate if self.rl.validation_games > 0 else win_rate
        survival = mean_length / max(1, self.config.ticks_per_game)
        promoted = self.curriculum is not None and self.curriculum.observe(
            mean_score, judged_win, survival, kills, hunts, loots
        )
        # What the lesson was judged on, now that the curriculum has looked at this iteration.
        if self.curriculum is not None:
            stats.judged_metric, stats.judged, stats.judged_bar = self.curriculum.last_judged
        # A window that passed owes a confirmation batch on fresh seeds before the promotion stands.
        if self.curriculum is not None and self.curriculum.pending_confirmation:
            promoted = run_confirmation(
                self.curriculum, self.play_confirmation, stats, self.events, self._confirmation_seed()
            )
        if promoted:
            # Earned, or forced by the lesson patience: the event says which.
            how = " (patience ran out)" if self.curriculum.last_promotion_forced else ""
            self.events.add(
                "curriculum", f"promoted to stage {self.curriculum.stage}: {self.curriculum.describe()}{how}"
            )
            self._measure_retention(stats)
            self._grow_for_next_lesson()
            # Restart the lesson clock: `epoch` already counts the next epoch, so its t is 0.
            self._promotion_epoch = self.epoch
        # Done.
        return stats

    def _measure_retention(self, stats: IterationStats) -> None:
        """After a promotion, replay the passed lessons with the champion and keep the panel in the record's extras."""
        # Off by default, and meaningless without a curriculum.
        if self.rl.retention_games <= 0 or self.curriculum is None:
            return
        # The panel, imported here so the module graph stays a tree (retention replays through this module).
        from hunger_games.training.retention import retention_panel

        # The lessons before the one just entered are the ones passed.
        passed = self.curriculum.stages[: self.curriculum.stage]
        # Fixed seeds past the validation ones, so the rows are comparable across promotions.
        stats.extra["retention"] = retention_panel(
            self._stage_base,
            passed,
            self.champion_spec(),
            self.rl.learners_per_game,
            self.rl.retention_games,
            self.rl.validation_seed + 1000,
            self.scenario,
            self.rl.workers,
        )
        # Say which lessons, if any, have slipped below their bar.
        slipped = [name for name, row in stats.extra["retention"].items() if row["judged"] < row["threshold"]]
        self.events.add("retention", f"forgotten: {slipped}" if slipped else "every passed lesson still passes")

    def _take_morph_kl(self) -> float:
        """The KL of the latest growth event, once (NaN when there was none since the last record)."""
        value = getattr(self, "_last_morph_kl", float("nan"))
        self._last_morph_kl = float("nan")
        return value

    def _grow_for_next_lesson(self, reason: str = "promotion") -> None:
        """Widen every hidden layer by `grow_on_promotion` units (Net2WiderNet), function and Adam state preserved.

        `reason` is "promotion" or "plateau". The policy's probabilities on a panel of recent states are compared
        before and after the morph: KL(before || after), averaged over the panel, is the change the morph made.
        """
        # Off by default.
        if self.rl.grow_on_promotion <= 0:
            return
        # The policy before, on the panel (None when no update has run yet).
        panel = getattr(self, "_last_states", None)
        before = softmax(self.policy.forward(panel)) if panel is not None and len(panel) else None
        # Every hidden layer (the output layer keeps its menu of 16).
        for layer in range(len(self.policy.weights) - 1):
            mapping = widen(self.policy, layer, self.rl.grow_on_promotion, self.rng)
            widen_adam(self.policy_optimizer, layer, mapping)
        # The new shape, recorded in the config so workers rebuild the learner correctly and the next lesson keeps it.
        hidden = tuple(int(n) for n in self.policy.layer_sizes[1:-1])
        self.config = SimulationConfig(
            **{**self.config.to_dict_raw(), "neural": replace(self.config.neural, hidden_layers=hidden)}
        )
        # The curriculum's base config too, when there is one (it is created on the first lesson's episode).
        if hasattr(self, "_stage_base"):
            self._stage_base = SimulationConfig(
                **{**self._stage_base.to_dict_raw(), "neural": replace(self._stage_base.neural, hidden_layers=hidden)}
            )
        # The change the morph made, as KL(before || after) on the panel.
        kl = float("nan")
        if before is not None:
            after = softmax(self.policy.forward(panel))
            kl = float(np.mean(np.sum(before * (np.log(before + 1e-12) - np.log(after + 1e-12)), axis=1)))
        self._last_morph_kl = kl
        # Say so.
        self.events.add(
            "growth",
            f"policy widened to {hidden} ({reason}); KL(before||after) on {0 if panel is None else len(panel)} states = {kl:.2e}",
        )

    def step(self, on_progress: Callable[[int, int], None] | None = None) -> IterationStats:
        """One iteration in the shared shape (every trainer has this method)."""
        # Run an epoch and hand back the unified stats appended for it.
        self.step_epoch(on_progress)
        return self.learning_history[-1]

    def _collect(
        self,
        seeds: list[int],
        greedy: bool,
        on_progress: Callable[[int, int], None] | None = None,
        record_first: bool = False,
    ) -> list[dict]:
        """Play one episode per seed, in parallel if asked; optionally record the first one."""
        # The policy as a learner spec.
        spec = self.learner_spec()
        # Learners.
        learners = self._learner_ids()
        # Jobs (only the first records, when asked).
        jobs = [
            (
                self.config if greedy else self._episode_config(seed),
                self.scenario,
                spec,
                learners,
                seed,
                greedy,
                record_first and index == 0,
            )
            for index, seed in enumerate(seeds)
        ]
        # Play them through the persistent worker pool (sequential when one worker), reporting each as it lands.
        return run_jobs(_run_episode_job, jobs, self.rl.workers, on_progress)

    # -------------------------------------------------------------- update

    def _returns(self, rewards: np.ndarray) -> np.ndarray:
        """Discounted returns: each step's reward plus discounted future rewards."""
        # Output.
        returns = np.zeros_like(rewards)
        # Running total from the end.
        running = 0.0
        # Backward.
        for t in range(len(rewards) - 1, -1, -1):
            running = rewards[t] + self.config.reward.discount * running
            returns[t] = running
        # Done.
        return returns

    def _update(self, episodes: list[dict]) -> tuple[float, float, float]:
        """One gradient step on the policy and the value network from the collected experience."""
        # Gather every learner trajectory.
        xs, acts, rets, masks = [], [], [], []
        # Each episode.
        for episode in episodes:
            # Each learner.
            for pid, vectors in episode["vectors"].items():
                # Skip empty trajectories.
                if len(vectors) == 0:
                    continue
                xs.append(vectors)
                acts.append(episode["indices"][pid])
                rets.append(self._returns(episode["rewards"][pid]))
                # One allowed-vector per state, so masked logits stay masked in the update: the per-step masks when
                # the game recorded them (the legality mask varies by step), else the lesson's mask for every step.
                rows = episode.get("allowed", {}).get(pid)
                if rows is not None and len(rows) == len(vectors):
                    masks.append(np.asarray(rows, dtype=bool))
                else:
                    allowed = episode.get("action_allowed")
                    masks.append(
                        np.tile(np.ones(MENU_SIZE, dtype=bool) if allowed is None else allowed, (len(vectors), 1))
                    )
        # Nothing collected.
        if not xs:
            return 0.0, 0.0, 0.0
        # Stack.
        states = np.concatenate(xs)
        # A panel of recent states, kept for measuring how much a growth event changes the policy.
        self._last_states = states[:512]
        # Actions.
        actions = np.concatenate(acts)
        # Returns.
        returns = np.concatenate(rets)
        # Number of samples.
        count = len(states)
        # Value baseline.
        values, value_cache = self.value.forward_cached(states)
        # Flatten.
        values = values[:, 0]
        # Advantages, normalised for stability.
        advantages = returns - values
        # Normalise.
        advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-8)
        # Policy forward.
        logits, policy_cache = self.policy.forward_cached(states)
        # Forbidden menu items keep the score the episodes gave them (never chosen, zero gradient).
        logits = np.where(np.concatenate(masks), logits, -1e9)
        # Probabilities.
        probs = softmax(logits)
        # Log probabilities.
        log_probs = np.log(probs + 1e-12)
        # Entropy per sample.
        entropy = -(probs * log_probs).sum(axis=1)
        # One-hot of the chosen actions.
        one_hot = np.zeros_like(probs)
        one_hot[np.arange(count), actions] = 1.0
        # Gradient of the policy loss with respect to the logits:
        # for -log p(a) * adv it is (p - onehot) * adv; for -beta * H it is beta * p * (log p + H).
        grad_logits = (probs - one_hot) * advantages[:, None] + self.rl.entropy_bonus * probs * (
            log_probs + entropy[:, None]
        )
        # Mean over the batch.
        grad_logits /= count
        # Backprop.
        policy_grads = self.policy.backward(policy_cache, grad_logits)
        # Clip.
        policy_grads = self._clip(policy_grads, "policy")
        # Step.
        self.policy_optimizer.step(policy_grads)
        # Value loss: mean squared error.
        value_loss = float(np.mean((values - returns) ** 2))
        # Its gradient at the output.
        grad_value = (2.0 * (values - returns) / count)[:, None]
        # Backprop.
        value_grads = self._clip(self.value.backward(value_cache, grad_value), "value")
        # Diagnostics: how well the critic explained the returns before this step (read only).
        if self.rl.instrument != "off":
            self.diag_extras["diag_explained_variance"] = explained_variance(values, returns)
        # Step.
        self.value_optimizer.step(value_grads)
        # Policy loss for the record (before the update).
        policy_loss = float(
            -(log_probs[np.arange(count), actions] * advantages).mean() - self.rl.entropy_bonus * entropy.mean()
        )
        # Done.
        return policy_loss, value_loss, float(entropy.mean())

    def _note_gradient(self, name: str, grads: list[tuple[np.ndarray, np.ndarray]]) -> None:
        """Diagnostics: remember one gradient's global and per-layer lengths before clipping. Reads, never writes."""
        # Each layer's length: the weight and bias gradients together.
        layers = [float(np.sqrt((gw * gw).sum() + (gb * gb).sum())) for gw, gb in grads]
        # The global length, from the layer lengths.
        self._grad_log[name].append((float(np.sqrt(sum(length * length for length in layers))), layers))
        # Mechanism level: add this gradient, flattened, to the update's running sum (a new array, the gradient is read).
        if self.rl.instrument == "mechanism":
            flat = np.concatenate([part.ravel() for pair in grads for part in pair])
            self._grad_sum[name] = flat if self._grad_sum[name] is None else self._grad_sum[name] + flat

    def _clip(
        self, grads: list[tuple[np.ndarray, np.ndarray]], name: str | None = None
    ) -> list[tuple[np.ndarray, np.ndarray]]:
        """Scale all gradients down if their combined length exceeds max_grad_norm.

        `name` ("policy" or "value") only matters to the diagnostics, which log the length before any scaling.
        """
        # Diagnostics first: they read the gradients and leave them untouched.
        if name is not None and self.rl.instrument != "off":
            self._note_gradient(name, grads)
        # Combined length.
        norm = np.sqrt(sum(float((grad_w * grad_w).sum() + (grad_b * grad_b).sum()) for grad_w, grad_b in grads))
        # Fine.
        if norm <= self.rl.max_grad_norm:
            return grads
        # Scale.
        scale = self.rl.max_grad_norm / (norm + 1e-12)
        # Apply.
        return [(grad_w * scale, grad_b * scale) for grad_w, grad_b in grads]

    def _finish_diagnostics(self, before: tuple[list, list]) -> None:
        """Fill `diag_extras` once the update is done: gradient lengths, realised steps, Adam's scale, the rates."""
        # The two networks with their optimisers, in the order `before` holds them.
        parts = (("policy", self.policy, self.policy_optimizer), ("value", self.value, self.value_optimizer))
        for (name, network, optimizer), old in zip(parts, before, strict=True):
            # Gradient lengths over this epoch's minibatches (one entry for REINFORCE, many for PPO).
            log = self._grad_log[name]
            if log:
                globals_ = [entry[0] for entry in log]
                self.diag_extras[f"diag_grad_norm_{name}_mean"] = float(np.mean(globals_))
                self.diag_extras[f"diag_grad_norm_{name}_max"] = float(np.max(globals_))
                # The share of minibatches whose gradient was long enough to be scaled down.
                self.diag_extras[f"diag_grad_clipped_share_{name}"] = float(
                    np.mean([length > self.rl.max_grad_norm for length in globals_])
                )
                # The mean length of each layer's gradient.
                for layer, value in enumerate(np.mean([entry[1] for entry in log], axis=0)):
                    self.diag_extras[f"diag_grad_norm_{name}_layer{layer}"] = float(value)
            # The step the whole update took, relative to the weights it started from, layer by layer.
            total_step, total_weight = 0.0, 0.0
            for layer, ((old_w, old_b), new_w, new_b) in enumerate(
                zip(old, network.weights, network.biases, strict=True)
            ):
                step = float(((new_w - old_w) ** 2).sum() + ((new_b - old_b) ** 2).sum())
                weight = float((old_w * old_w).sum() + (old_b * old_b).sum())
                total_step += step
                total_weight += weight
                self.diag_extras[f"diag_step_ratio_{name}_layer{layer}"] = float(np.sqrt(step / max(weight, 1e-30)))
            self.diag_extras[f"diag_step_norm_{name}"] = float(np.sqrt(total_step))
            self.diag_extras[f"diag_step_ratio_{name}"] = float(np.sqrt(total_step / max(total_weight, 1e-30)))
            # Adam's second-moment estimate (bias corrected): the root of it is the scale each step divides by.
            if optimizer.t > 0:
                correction = 1.0 - optimizer.beta2**optimizer.t
                roots = np.concatenate([np.sqrt(arr / correction).ravel() for pair in optimizer.v for arr in pair])
                self.diag_extras[f"diag_adam_sqrt_v_mean_{name}"] = float(roots.mean())
                self.diag_extras[f"diag_adam_sqrt_v_max_{name}"] = float(roots.max())
            # The learning rate the optimiser actually applied this epoch.
            self.diag_extras[f"diag_lr_{name}"] = float(optimizer.learning_rate)
            # Mechanism level: the update's direction against the previous update's, and the optimiser-step counters.
            if self.rl.instrument == "mechanism":
                # The summed pre-clip gradient of this update (None when the update took no step).
                direction = self._grad_sum[name]
                self.diag_extras[f"diag_grad_cosine_prev_{name}"] = cosine(direction, self._prev_direction[name])
                # The next update compares itself with this one.
                self._prev_direction[name] = direction
                # Adam steps taken so far (cumulative over the run) and the minibatch passes this update made.
                self._adam_steps[name] += len(log)
                self.diag_extras[f"diag_adam_steps_{name}"] = float(self._adam_steps[name])
                self.diag_extras[f"diag_minibatch_passes_{name}"] = float(len(log))
                # The displacement this update gave the weights, kept for the round cosine.
                self._round_steps[-1][name] = flat_weights(network) - np.concatenate(
                    [part.ravel() for pair in old for part in pair]
                )

    # --------------------------------------------------------------- epoch

    def _confirmation_seed(self) -> int:
        """A fresh first seed for the next confirmation batch (never the validation seeds, never a batch twice)."""
        # Count the batch and step the seeds past the validation ones.
        self._confirmations += 1
        return self.rl.validation_seed + 100_000 + self._confirmations * max(1, self.rl.learners_per_game) * 1_000

    def play_confirmation(self, games: int, seed: int, metric: str = "win_rate") -> float:
        """How many of `games` fresh games (seeds `seed` onward), played greedily, counted on `metric`: won, with a
        kill, or with loot.
        """
        # The same greedy play as validation, on new seeds.
        episodes = self._collect([seed + i for i in range(games)], greedy=True)
        return count_confirmations(episodes, metric, self.config.ticks_per_game)

    @staticmethod
    def _outcome_means(episodes: list[dict]) -> tuple[float, float, float, float, float, float, float]:
        """Mean return, survival, game-level win rate, kill rate, hunt rate, loot rate and opponent-kill rate."""
        # All outcomes.
        outcomes = [o for episode in episodes for o in episode["outcomes"].values()]
        # Empty.
        if not outcomes:
            return 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
        # Means (a game is won when any learner copy was the victor; hunted when any copy killed anyone; looted
        # when any copy picked something up or healed; opponent kills leave out kills of other learner copies).
        return (
            float(np.mean([o["return"] for o in outcomes])),
            float(np.mean([o["survival"] for o in outcomes])),
            float(np.mean([episode.get("learner_won", False) for episode in episodes])),
            float(np.mean([o["kills"] for o in outcomes])),
            float(np.mean([episode["learner_hunted"] for episode in episodes])),
            float(np.mean([episode.get("learner_looted", False) for episode in episodes])),
            float(np.mean([o.get("opponent_kills", o["kills"]) for o in outcomes])),
        )

    def _max_entropy(self) -> float:
        """The entropy of a uniform choice over the menu items this lesson allows: log of their count.

        Dividing the measured entropy by it gives a number from 0 (one action) to 1 (uniform) that means the same
        thing on a lesson with four allowed actions and on one with sixteen; raw entropy does not.
        """
        # The allowed count (the whole menu without a mask); log(1) is 0, so a one-item menu is guarded.
        allowed = MENU_SIZE if self.config.neural.action_mask is None else len(self.config.neural.action_mask)
        return max(float(np.log(allowed)), 1e-9)

    def step_epoch(self, on_progress: Callable[[int, int], None] | None = None) -> EpochStats:
        """Collect episodes, update, validate, and record."""
        # Clock.
        if self._started is None:
            self._started = time.time()
        # Start.
        started = time.time()
        # Size the roster for the curriculum stage.
        self._apply_curriculum()
        # This epoch's step size under the schedule. "constant" never touches the optimisers, so a run without a
        # schedule is numerically the run it was before schedules existed.
        learning_rate = scheduled_learning_rate(self.rl, self.epoch, self._promotion_epoch)
        if self.rl.lr_schedule != "constant":
            self.policy_optimizer.learning_rate = learning_rate
            # The value optimiser follows by the same factor relative to its own rate.
            self.value_optimizer.learning_rate = self.rl.value_learning_rate * (
                learning_rate / self.rl.learning_rate if self.rl.learning_rate else 0.0
            )
        # What each collect-and-update round produced: its episodes, its three loss numbers and its extras.
        round_episodes: list[list[dict]] = []
        round_losses: list[tuple[float, float, float]] = []
        round_update_extras: list[dict] = []
        round_diagnostics: list[dict] = []
        # Mechanism level: this iteration's per-round displacements start empty.
        self._round_steps = []
        # One round with the default; `updates_per_iteration` rounds when asked. Each round draws its own seeds.
        for _ in range(self.rl.updates_per_iteration):
            # Training seeds.
            seeds = [int(self.rng.integers(2**31 - 1)) for _ in range(self.rl.episodes_per_epoch)]
            # Collect, recording the first game for the training feed (only the first round can have a showcase).
            episodes = self._collect(
                seeds,
                greedy=False,
                on_progress=on_progress,
                record_first=self.rl.record_showcase and not round_episodes,
            )
            # Diagnostics: forget last round's, and keep a copy of both networks to measure the step this update takes.
            diagnosing = self.rl.instrument != "off"
            if diagnosing:
                self._grad_log = {"policy": [], "value": []}
                self._grad_sum = {"policy": None, "value": None}
                self._round_steps.append({})
                self.diag_extras = {}
                before = (network_copy(self.policy), network_copy(self.value))
            # Update.
            round_losses.append(self._update(episodes))
            # Diagnostics: the step, the optimiser's scale and the rates, from what the update left behind.
            if diagnosing:
                self._finish_diagnostics(before)
            # Keep this round's results (copies, because the next round overwrites the trainer's dictionaries).
            round_episodes.append(episodes)
            round_update_extras.append(dict(self.update_extras))
            round_diagnostics.append(dict(self.diag_extras))
        # With several rounds, the row carries the merged extras and every round's diagnostics (one round: untouched).
        if self.rl.updates_per_iteration > 1:
            self.update_extras = merge_round_extras(round_update_extras)
            if self.rl.instrument != "off":
                self.diag_extras = merge_round_diagnostics(round_diagnostics)
                # Mechanism level: the cosine between the first two rounds' displacements, per network.
                if self.rl.instrument == "mechanism":
                    for name in ("policy", "value"):
                        self.diag_extras[f"diag_round_step_cosine_{name}"] = cosine(
                            self._round_steps[0].get(name), self._round_steps[1].get(name)
                        )
        # All the iteration's training games, in the order they were played (one list when there is one round).
        episodes = [episode for games in round_episodes for episode in games]
        # The loss numbers of the iteration: the mean over its rounds (the value itself when there is one round).
        policy_loss, value_loss, entropy = (float(np.mean(column)) for column in zip(*round_losses, strict=True))
        # Training outcomes, over every game of every round (equal games per round, so a round-weighted mean).
        train_return, train_survival, win_rate, kill_rate, hunt_rate, loot_rate, opponent_kill_rate = (
            self._outcome_means(episodes)
        )
        # Validation with the greedy policy, on this epoch's seeds (fixed, or a fresh block when rotating).
        val_seeds = validation_seeds(
            self.rl.validation_seed, self.rl.validation_games, self.epoch, self.rl.rotate_validation
        )
        # Play.
        validation = self._collect(val_seeds, greedy=True) if self.rl.validation_games > 0 else []
        # Validation outcomes.
        val_return, val_survival, val_win_rate, _, _, _, _ = (
            self._outcome_means(validation) if validation else (0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
        )
        # Track the best policy by (curriculum stage, validation win rate, validation return), so the champion
        # is the strongest policy at the hardest stage reached rather than a high scorer from an easy rung.
        key = champion_key(self.curriculum.stage if self.curriculum is not None else 0, val_win_rate, val_return)
        # Iterations since validation last improved (the plateau clock).
        self._since_best = getattr(self, "_since_best", 0) + 1
        if self.best_key is None or key > self.best_key:
            self.best_key = key
            self._since_best = 0
            self.best_val_return = val_return
            self.best_genome = self.policy.genome().copy()
            self.best_neural = self.config.neural
        # Growth on plateau: validation has not improved for `grow_patience` iterations.
        if 0 < self.rl.grow_patience <= self._since_best and self.rl.grow_on_promotion > 0:
            self._grow_for_next_lesson(reason="plateau")
            self._since_best = 0
        # Merge the telemetry of the training episodes.
        telemetry = BehaviorTelemetry.merge([episode["telemetry"] for episode in episodes])
        # Stats.
        stats = EpochStats(
            epoch=self.epoch,
            policy_loss=policy_loss,
            value_loss=value_loss,
            entropy=entropy,
            train_return=train_return,
            val_return=val_return,
            train_survival=train_survival,
            val_survival=val_survival,
            win_rate=win_rate,
            val_win_rate=val_win_rate,
            kill_rate=kill_rate,
            seconds=time.time() - started,
            cumulative_seconds=time.time() - self._started,
            genome=self.policy.genome().copy(),
            telemetry=telemetry,
            showcase=episodes[0].get("recording") if episodes else None,
        )
        # Record.
        self.history.append(stats)
        # Count.
        self.epoch += 1
        # The unified record.
        scores = [o["return"] for episode in episodes for o in episode["outcomes"].values()]
        self._record_iteration(
            scores,
            entropy,
            train_survival,
            win_rate,
            val_return,
            stats.seconds,
            {
                "policy_loss": policy_loss,
                "value_loss": value_loss,
                # The policy's hidden layer widths (a grown network shows its growth here), and the KL of a morph.
                "hidden_layers": str(tuple(int(n) for n in self.policy.layer_sizes[1:-1])),
                "morph_kl": self._take_morph_kl(),
                # Entropy as a share of the uniform choice over the allowed menu, comparable across lessons.
                "normalised_entropy": entropy / self._max_entropy(),
                # The policy step size this epoch used (the schedule's output; `learning_rate` itself when constant).
                "learning_rate": learning_rate,
                # Environment steps of this epoch's training games, summed (0.12.3; recording only, no random draws).
                "game_ticks": int(sum(episode["game_ticks"] for episode in episodes)),
                # Learner interactions of this epoch's training games: every learner decision, summed (0.12.3).
                "learner_decisions": int(sum(episode["learner_decisions"] for episode in episodes)),
                # Environment steps of the greedy validation games, kept apart because they do not train (0.12.3).
                "validation_game_ticks": int(sum(episode["game_ticks"] for episode in validation)),
                # Whatever the update wants recorded (PPO: the KL estimate, passes completed, early stop).
                **self.update_extras,
                # Diagnostics (empty unless `rl.instrument` is on).
                **self.diag_extras,
            },
            telemetry,
            stats.showcase,
            val_win_rate,
            kill_rate,
            hunt_rate,
            loot_rate,
            opponent_kill_rate,
        )
        # Done.
        return stats

    def run(
        self,
        on_epoch: Callable[[EpochStats], None] | None = None,
        on_progress: Callable[[int, int], None] | None = None,
    ) -> list[EpochStats]:
        """Run every epoch (or until `stop()`)."""
        # Reset.
        self._stop = False
        # Loop.
        while self.epoch < self.rl.epochs and not self._stop:
            stats = self.step_epoch(on_progress)
            if on_epoch is not None:
                on_epoch(stats)
        # History.
        return self.history

    def stop(self) -> None:
        """Ask a running `run()` to finish after the current epoch."""
        # Flag.
        self._stop = True

    # ------------------------------------------------------------- outputs

    @property
    def champion(self) -> np.ndarray | None:
        """The policy genome with the best validation return so far (the current policy if none validated)."""
        # Best, or current.
        return self.best_genome if self.best_genome is not None else self.policy.genome()

    def champion_brain(self, chaos: float = 0.0) -> NeuralBrain:
        """A NeuralBrain loaded with the champion policy."""
        # Build.
        brain = NeuralBrain(chaos=chaos, config=self.best_neural, rng=self.rng)
        # Load.
        brain.set_genome(self.champion)
        # Done.
        return brain

    def save_policy(self, path: str | Path) -> None:
        """Write the champion policy (and the value network) to JSON, in the same shape as a GA champion file."""
        # Data.
        data = {
            "brain_name": "neural",
            "neural": asdict(self.best_neural),
            "genome": self.champion.tolist(),
            "value_genome": self.value.genome().tolist(),
            "value_hidden": list(self.rl.value_hidden),
            "fitness": float(self.best_val_return) if np.isfinite(self.best_val_return) else 0.0,
            "epochs": len(self.history),
            "method": self.method,
        }
        # Write.
        Path(path).write_text(json.dumps(data))

    def save_champion(self, path: str | Path) -> None:
        """Alias of save_policy, so every trainer has the same method name."""
        # Delegate.
        self.save_policy(path)

    def history_rows(self) -> list[dict]:
        """The history as JSON-friendly rows."""
        # Rows.
        return [stats.to_row() for stats in self.history]
