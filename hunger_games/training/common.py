"""training/common.py - what every training method has in common.

Every method here trains one learner network against opponents that use
the voting brain from the video. They differ in how the network changes
between iterations (copying a teacher, evolving, or following rewards),
but not in how an iteration is scored or reported. This module holds the
shared pieces: the per-iteration statistics every trainer fills in, the
event log that feeds the dashboard's event monitor, the curriculum that
grows the number of opponents as the learner improves, a system monitor
for CPU and memory, and the description of a learner brain that worker
processes can rebuild.
"""

# A worker removes its unused traceback file when it exits cleanly.
import atexit

# A traceback on demand (SIGUSR1) from a stuck worker, even one stuck inside C code.
import faulthandler

# The error `faulthandler.register` raises for a stderr with no file descriptor.
import io

# The worker registry file for cleanup_workers.py.
import json

# Process ids, signals and the hard exit a worker takes when its parent is gone.
import os
import signal
import sys

# The lock around pool creation and the parent-death watcher thread in every worker.
import threading

# Settings and stats.
# Timestamps for events.
import time

# The type of a progress callback.
from collections.abc import Callable

# The worker pool class, the wait that notices a stall, and the error a dead worker raises.
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from concurrent.futures.process import BrokenProcessPool
from dataclasses import dataclass, field

# Exact binomial coefficients for the significance test.
from math import comb

# The diagnostics and registry paths.
from pathlib import Path

# Type hints.
from typing import Any

# numpy for genomes.
import numpy as np

# Brains.
from hunger_games.brain.base import Brain
from hunger_games.brain.neural import MENU_NAMES, NeuralBrain

# Settings.
from hunger_games.config import NeuralConfig, SimulationConfig

# The perception's input names, so a lesson's mask can be written in words.
from hunger_games.perception import VECTOR_NAMES

# Recordings for the training feed.
from hunger_games.recorder import Recording


@dataclass
class IterationStats:
    """One iteration of any method, in the same shape for every method."""

    # Which iteration (0 first).
    iteration: int
    # The score of every learner episode this iteration (a return under the reward function).
    scores: list[float]
    # Their mean.
    mean_score: float
    # The best of them.
    best_score: float
    # Policy entropy (nats): high = exploring, low = confident.
    entropy: float
    # Mean ticks the learner survived this iteration.
    mean_length: float
    # Fraction of training games a learner copy won (game-level: one victor per game).
    win_rate: float
    # Mean score in the greedy validation games on fixed seeds.
    val_score: float
    # Seconds this iteration took.
    seconds: float
    # Seconds since training started.
    cumulative_seconds: float
    # Fraction of validation games a learner copy won (game-level: one victor per game).
    val_win_rate: float = 0.0
    # Curriculum stage index and the number of opponents in it.
    stage: int = 0
    # Opponents faced.
    opponents: int = 23
    # The lesson this iteration was played on ("" without a curriculum), so a log line and a row name it.
    lesson: str = ""
    # Kills per learner copy per game in the training games.
    kills: float = 0.0
    # Of those, the kills of other learner copies (zero with one learner per game).
    copy_kills: float = 0.0
    # The share of training games in which the learner killed anyone.
    hunt_rate: float = 0.0
    # The share of training games in which the learner picked up loot or healed.
    loot_rate: float = 0.0
    # What the lesson was judged on this iteration: the metric's name ("" when nothing was judged).
    judged_metric: str = ""
    # That metric's value this iteration, as the curriculum saw it.
    judged: float | None = None
    # The bar the lesson must reach on it.
    judged_bar: float | None = None
    # The training process's peak resident memory in megabytes, so a run that is swapping says so in its log.
    memory_mb: float = 0.0
    # Method-specific numbers (losses, species counts, accuracy, ...).
    extra: dict = field(default_factory=dict)
    # The learner after this iteration: a genome array for neural brains, a NEAT genome dict for NEAT.
    learner: Any = field(default=None, repr=False)
    # Behaviour telemetry summary of the learner's episodes.
    telemetry: dict = field(default_factory=dict, repr=False)
    # A recording of one real episode from this iteration (the dashboard's training feed).
    showcase: Recording | None = field(default=None, repr=False)

    def to_row(self) -> dict:
        """A JSON-friendly dictionary without the big arrays."""
        # The plain fields.
        row = {
            k: v for k, v in self.__dict__.items() if k not in ("learner", "telemetry", "showcase", "scores", "extra")
        }
        # Flatten the extras in. A NaN extra (PPO's `kl` before its first update) becomes None, which json writes
        # as the standard `null` instead of the non-standard `NaN` token strict readers refuse; pandas reads both as NaN.
        row.update({f"extra_{k}": None if isinstance(v, float) and v != v else v for k, v in self.extra.items()})
        # Done.
        return row


def champion_key(stage: int, val_win_rate: float, val_score: float) -> tuple[int, float, float]:
    """The order champions are compared in: highest curriculum stage first, then validation wins, then score.

    Validation scores from different stages are not comparable (one opponent is easier than seven), so the stage
    comes first; a policy from an easier rung can never displace one that played at a harder rung.
    """
    # Lexicographic tuple: Python compares element by element.
    return (int(stage), float(val_win_rate), float(val_score))


def memory_mb() -> float:
    """Peak resident memory of this process in megabytes (macOS reports bytes, Linux kilobytes)."""
    # The resource module is part of the standard library on macOS and Linux.
    import resource
    import sys

    # Peak resident set size, in the platform's unit.
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # Megabytes.
    return peak / (1024 * 1024) if sys.platform == "darwin" else peak / 1024


class EventLog:
    """Timestamped one-line messages about what training is doing (the dashboard's event monitor)."""

    def __init__(self, capacity: int | None = None) -> None:
        """Keep every event (the default), or at most `capacity` recent ones."""
        # The events, newest last.
        self.events: list[str] = []
        # How many to keep (None: all of them; a 0.9.0 cap of 500 lost the early growth events of long runs).
        self.capacity = capacity
        # When the log started, so timestamps are relative.
        self.started = time.time()

    def add(self, kind: str, message: str) -> None:
        """Record an event of a kind ("rollout", "evolution", "curriculum", "record", "info")."""
        # Seconds since the start.
        stamp = time.time() - self.started
        # Append.
        self.events.append(f"[{stamp:7.1f}s] {kind:<10} {message}")
        # Trim, only when a cap was asked for.
        if self.capacity is not None and len(self.events) > self.capacity:
            self.events = self.events[-self.capacity :]

    def tail(self, count: int = 20) -> list[str]:
        """The most recent events."""
        # The last ones.
        return self.events[-count:]


@dataclass
class Stage:
    """One lesson of a curriculum: who the learner faces, which rules apply, and what earns promotion."""

    # A label for events and charts ("survive", "beat 3", "generalise").
    name: str
    # Voting opponents in every game of this stage (the learner, or its copies when more than one, is added on top).
    opponents: int
    # Dotted `SimulationConfig` overrides applied to every game of the stage, e.g. {"gamemaker_enabled": False}.
    overrides: dict = field(default_factory=dict)
    # Override sets one of which is picked at random per episode (the generalisation lesson); empty means none.
    variants: tuple[dict, ...] = ()
    # What promotion is judged on: "win_rate" (games won), "survival" (share of the game survived), "kills" (per
    # learner copy per game, copies included), "hunt_rate" (share of games in which a copy killed anyone, other
    # copies included), "loot_rate" (share of games in which a copy picked up loot or healed) or "score".
    metric: str = "win_rate"
    # Promote when the last `window` iterations of that metric average at least this.
    threshold: float = 0.5
    # Learner copies in every game of this stage; None keeps the trainer's `learners_per_game`. The hunting lessons
    # can ask for fewer, so a kill is not spread across six copies that only one of them can make.
    learners: int | None = None
    # The share of games a brain that is not trying reaches by luck on this lesson's metric, for the significance
    # test: None computes it from the roster for `win_rate` (L / (N + L)) and leaves the other metrics on their
    # point bar. The hunting and loot lessons set the random brain's measured rates (see `lessons`).
    chance: float | None = None


# The voting brain's own level on every non-win lesson, measured on 2026-10-02 with one learner per game over 100
# seeded games (seeds 16 to 115): the mean survival share alone under the survive lesson's rules and the arena's
# rules, the share of games with a successful pick-up or heal alone with sponsors, and the share of games with a
# kill against one passive and one aggressive voter on the 60-by-60 arena. These are the lessons' bars: a learner
# has passed a lesson when it does what the teacher does on it (the user's decision of 2026-10-02).
VOTING_BASELINE = {
    "survive": 0.93,
    "survive the rules": 0.95,
    "recover": 1.0,
    "hunt 1 passive": 0.44,
    "hunt 1 aggressive": 0.25,
}
# The share of games in which a random brain alone, with sponsors, picks up loot or uses a medkit: the loot
# lesson's luck rate, 42 of 100 seeded games (seeds 16 to 115) on 2026-10-02, pick-ups and heals that succeeded.
# Parachutes land beside a lone tribute and a random pick-up on a stocked cell works, so luck alone loots often;
# the significance test then asks about 20 of 30 window games rather than the lesson's floor of 15.
LOOT_CHANCE = 0.42


def luck_chance(opponents: int, learners: int = 1) -> float:
    """The chance of winning one game by luck alone: with L learner copies among N opponents, L / (N + L)."""
    # A game is won when any copy is the victor, so every copy is one more lottery ticket.
    return max(1, learners) / (max(0, opponents) + max(1, learners))


def binomial_tail(games: int, chance: float, wins: int) -> float:
    """The probability of at least `wins` wins in `games` games when each is won with probability `chance`."""
    # Nothing to win: certain.
    if wins <= 0:
        return 1.0
    # More than the games: impossible.
    if wins > games:
        return 0.0
    # Sum the binomial probabilities of every count from `wins` up (exact; the games are at most a few hundred).
    return float(sum(comb(games, k) * chance**k * (1.0 - chance) ** (games - k) for k in range(wins, games + 1)))


def significant_wins(games: int, chance: float, alpha: float) -> int:
    """The fewest wins in `games` games that luck alone reaches with probability at most `alpha`.

    This is the bar every win-rate lesson and the win criterion ask for since 0.10.1: a win count that chance would
    produce less than one time in a hundred (alpha 0.01). One learner among 23 opponents (chance 1 / 24) must win 5
    of 30 window games and 8 of 60 confirmation games; against 7 opponents, 9 of 30; against one, 22 of 30. A fixed
    bar of half the games was a coin flip against one opponent and six times chance against the full field, and the
    0.10.0 cap at twice chance let a learner at chance pass 13 percent of the windows it was checked on. When even
    every game won is not significant (too few games), the bar is `games + 1`: unreachable, by design.
    """
    # The smallest count whose tail probability is within alpha.
    for wins in range(games + 1):
        if binomial_tail(games, chance, wins) <= alpha:
            return wins
    # None is.
    return games + 1


def spent_alpha(alpha: float, attempt: int, spend: bool = True) -> float:
    """The significance level of the `attempt`-th confirmation batch on one lesson (1 for the first).

    Alpha spending, since 0.11.0: the k-th attempt is judged at alpha / (k (k + 1)), and 1/2 + 1/6 + 1/12 + ...
    sums to 1, so however many windows a learner retries from, the chance that luck passes one of its batches stays
    below alpha. Experiment 5's write-up found the per-batch level alone let a lesson retried for thousands of
    iterations be passed by luck eventually. Without `spend` every attempt is judged at alpha, the rule to 0.10.3.
    """
    # The k-th share of alpha, or all of it.
    return alpha / (attempt * (attempt + 1)) if spend else alpha


def games_for_power(null_rate: float, target_rate: float, alpha: float, power: float = 0.8) -> int:
    """The smallest batch size at which a learner whose true rate is `target_rate` passes the test with probability
    at least `power`: the fewest games n such that it wins `significant_wins(n, null_rate, alpha)` of them that often.

    This is the power calculation behind `--target-rate`: a batch too small for the target cannot tell a learner
    at the target from one at the null rate, however many times it is played.
    """
    # A target at or below the null can never beat it with any power worth having.
    if target_rate <= null_rate:
        raise ValueError(f"target rate {target_rate:g} must be above the null rate {null_rate:g}")
    # shortcut: the search stops at 1,000 games, because the exact binomial overflows a float past that; raise the
    # cap once `binomial_tail` works in log space.
    for games in range(1, 1_001):
        # The count the test asks for at this size, and how often the target learner reaches it.
        if binomial_tail(games, target_rate, significant_wins(games, null_rate, alpha)) >= power:
            return games
    # No batch of up to a thousand games does.
    raise ValueError(f"no batch of up to 1,000 games reaches power {power:g} for a target rate of {target_rate:g}")


# The per-game flag an episode result carries for each lesson metric a confirmation batch can be counted on.
CONFIRMATION_FLAGS = {"win_rate": "learner_won", "hunt_rate": "learner_hunted", "loot_rate": "learner_looted"}


def count_confirmations(results: list[dict], metric: str, ticks_per_game: int = 1) -> float:
    """What a confirmation batch scored on `metric`: how many episode results carry its flag (games won, with a
    kill, or with loot), or for `survival` the mean share of the game the learner copies survived (their
    `survival` ticks over `ticks_per_game`).
    """
    # Survival: the mean share over every learner outcome in the batch.
    if metric == "survival":
        ticks = [o["survival"] for result in results for o in result.get("outcomes", {}).values()]
        return float(np.mean(ticks) / max(1, ticks_per_game)) if ticks else 0.0
    # Unknown metrics count wins.
    flag = CONFIRMATION_FLAGS.get(metric, "learner_won")
    return float(sum(int(bool(result.get(flag, False))) for result in results))


def run_confirmation(curriculum, play, stats, events, seed: int) -> bool:
    """Play the confirmation batch a passed window owes and judge it; True when the promotion stands.

    `play(games, seed, metric)` is the trainer's own routine returning how many of `games` fresh games, played
    greedily, counted on the lesson's metric: games won, games with a kill (`hunt_rate`) or games with a pick-up
    or a heal (`loot_rate`). The result goes into the learning row (`extra["confirmation"]`) and the event log, so
    a reader can see every promotion was earned: the count, the games, the count needed and the p-value.
    """
    # The batch, scored on the lesson's metric.
    games = curriculum.config.confirmation_games
    metric = curriculum.stage_spec.metric
    value = play(games, seed, metric)
    # Judge it.
    promoted = curriculum.confirm(value, games)
    result = dict(curriculum.last_confirmation)
    stats.extra["confirmation"] = result
    # Say so: a count with its p-value, or a mean survival share against its bar.
    verdict = "promotion stands" if promoted else "not yet"
    if metric == "survival":
        text = f"mean survival {result['wins']:.2f} over {games} games (needed {result['needed']:.2f}): {verdict}"
    else:
        what = {"hunt_rate": "with a kill", "loot_rate": "with loot or a heal"}.get(metric, "won")
        # The level this attempt was judged at (none under a plain-rate override).
        level = f", alpha {result['alpha']:.3g}" if result["alpha"] is not None else ""
        text = (
            f"{result['wins']} of {games} games {what} (needed {result['needed']}, p = {result['p']:.3g}{level}): "
            f"{verdict}"
        )
    events.add("curriculum", f"confirmation on {result['stage']}: {text}")
    # Done.
    return promoted


def stage_learners(curriculum, default: int) -> int:
    """How many learner copies the current stage plays: the stage's own count, or the trainer's default."""
    # No curriculum, or a stage that does not say: the trainer's setting.
    if curriculum is None or curriculum.stage_spec.learners is None:
        return default
    # The stage's own count.
    return curriculum.stage_spec.learners


def inputs_named(*names: str) -> tuple[int, ...]:
    """Perception indices by name (see VECTOR_NAMES), so a mask reads as words and a typo fails at once."""
    # `index` raises ValueError on a name that is not in the vector.
    return tuple(VECTOR_NAMES.index(name) for name in names)


def actions_named(*names: str) -> tuple[int, ...]:
    """Menu indices by name (see MENU_NAMES), the action counterpart of `inputs_named`."""
    # The same, on the menu.
    return tuple(MENU_NAMES.index(name) for name in names)


def apply_overrides(config: SimulationConfig, overrides: dict) -> SimulationConfig:
    """A copy of `config` with dotted overrides applied ("neural.hidden_layers", "layout", "gamemaker_enabled")."""
    # Nothing to change.
    if not overrides:
        return config
    # Work on the dictionary form, so enums (shape, layout) can be given as their string values.
    data = config.to_dict()
    # `to_dict` leaves the all-off extension block out; put it back so "extensions.*" paths exist.
    data.setdefault("extensions", config.extensions.to_dict())
    for dotted, value in overrides.items():
        target = data
        parts = dotted.split(".")
        for part in parts[:-1]:
            target = target[part]
        target[parts[-1]] = value
    # Back to a config (from_dict restores the enums and nested dataclasses).
    return SimulationConfig.from_dict(data)


def stage_config(base: SimulationConfig, stage: Stage, learners: int) -> SimulationConfig:
    """The config every game of `stage` is played on: the learner copies plus the stage's opponents and rules."""
    # Roster size: the stage's own learner count when it has one, else the trainer's.
    players = min(learners if stage.learners is None else stage.learners, 24) + stage.opponents
    # Rules.
    return apply_overrides(SimulationConfig(**{**base.to_dict_raw(), "num_players": players}), stage.overrides)


def episode_config(config: SimulationConfig, stage: Stage | None, seed: int) -> SimulationConfig:
    """The config for one episode: the stage config, with one of the stage's variants chosen by the seed."""
    # No variants: the stage config as it is.
    if stage is None or not stage.variants:
        return config
    # Seeded choice, so the same seed always gives the same arena rules.
    pick = int(np.random.default_rng(seed).integers(len(stage.variants)))
    return apply_overrides(config, stage.variants[pick])


@dataclass
class CurriculumConfig:
    """Grow the difficulty as the learner improves, like the zombie video's one-to-sixteen ladder."""

    # Whether the curriculum is on.
    enabled: bool = True
    # Opponents per stage (the learner's own copies are added on top).
    opponents: tuple[int, ...] = (1, 3, 7, 11, 23)
    # Explicit lessons; when given they replace the `opponents` ladder (see `lessons()`).
    stages: tuple[Stage, ...] | None = None
    # What promotion is judged on: "win_rate" (the learner must actually win games) or "score".
    promote_on: str = "win_rate"
    # Promote when the last `window` iterations average at least this win rate (a majority of games by default).
    win_threshold: float = 0.5
    # Or, when judging on score, at least this mean score.
    threshold: float = 3.0
    # Iterations averaged for the promotion test.
    window: int = 5
    # Learner copies per game, for the chance of winning by luck (every trainer sets it from its `learners_per_game`;
    # a lesson's own `learners` wins when it sets one).
    learners: int = 1
    # Validation games per iteration, so a window of win rates can be read back as a win count (every trainer sets
    # it from its `validation_games`).
    games_per_iteration: int = 6
    # The significance level of every win-rate lesson: the window's wins must be a count luck alone reaches with
    # probability at most this (`significant_wins`), and so must the confirmation batch. None judges win-rate
    # lessons by `win_threshold` as written, the rule before 0.10.1, which luck could pass.
    alpha: float | None = 0.01
    # Fresh games played when a window passes, on new seeds, that must pass the same test before the promotion
    # stands: the rolling window is checked every iteration, so without this a lucky window anywhere in a long run
    # would count. 0 promotes on the window alone.
    confirmation_games: int = 60
    # The patience of every lesson: promote anyway after this many iterations in a stage and record the lesson as
    # failed; 0 means never (the learner must earn every promotion). The runner's --lesson-patience sets it.
    max_iterations_per_stage: int = 0
    # The effect-size margin of the last win lesson the curriculum judges (beat 23 under the lesson curricula): its
    # window and its batch are tested against chance plus this rather than chance, so the top of the ladder asks
    # what the win criterion asks. Every other lesson is unchanged; 0 is the rule to 0.10.3.
    margin: float = 0.03
    # Spend the significance level across the confirmation attempts on one lesson (`spent_alpha`): the k-th attempt
    # since the lesson was entered is judged at alpha / (k (k + 1)). False judges every attempt at alpha.
    spend_alpha: bool = True
    # Plain-rate bars by lesson name, e.g. {"beat 1": 0.6}: the named lesson needs ceil(rate * games) counted games
    # in its window and in its batch, with no significance test (the p-value is still recorded for the ledger).
    bars: dict[str, float] = field(default_factory=dict)

    @classmethod
    def lessons(
        cls,
        win_threshold: float = 0.5,
        survival_threshold: float = VOTING_BASELINE["survive"],
        rules_survival_threshold: float = VOTING_BASELINE["survive the rules"],
        window: int = 5,
        masked: bool = False,
        combat: bool = False,
        hunt_threshold: float = VOTING_BASELINE["hunt 1 passive"],
        hunt_aggressive_threshold: float = VOTING_BASELINE["hunt 1 aggressive"],
        hunt_arena: int = 60,
        hunt_learners: int | None = None,
        loot_threshold: float = VOTING_BASELINE["recover"],
        fine: bool = False,
        hunt_chance: float = 0.03,
        loot_chance: float = LOOT_CHANCE,
    ) -> "CurriculumConfig":
        """The lesson curriculum: survive first, then the arena rules, then win against a growing field, then generalise.

        Every cold start of the first full experiment died of thirst long before it met an opponent, so the first
        two lessons have no voting opponents at all and are passed on survival, not wins. Every non-win bar is the
        voting brain's own level on that lesson (`VOTING_BASELINE`, the user's decision of 2026-10-02: the teacher
        is the baseline), measured with one learner per game over 100 seeded games (seeds 16 to 115): alone it
        survives 0.93 of a game with no circle and no gifts and 0.95 with them (every death dehydration; a random
        brain 0.22 and 0.29); alone with sponsors it picks up loot or heals in every game (a random brain in 0.42);
        against one passive voter on the 60-by-60 arena it kills in 0.44 of games and against an aggressive one in
        0.25 (the old bar of 0.5 asked more of a learner than the teacher does). Until 0.10.2 the survival bars
        were 0.6 and 0.3, measured on six copies that fought each other once the circle drove them together, and
        with one learner per game a game alone ended at tick 0 until the end rule was fixed, so no lesson alone
        could be passed at all. The hunting and loot lessons also carry the share of games a random brain reaches
        by luck (`hunt_chance`, `loot_chance`), so their windows are judged against luck as the win lessons are:
        a random brain killed the passive opponent in 0 of 100 games, so 0.03 is the most it could be at 95
        percent confidence; its loot rate is `LOOT_CHANCE`. Every non-win lesson owes the confirmation batch too.
        The last lesson keeps the full field and varies the spawn layout, the arena shape and the rules from game
        to game.

        With `fine`, "survive" splits into "hydrate" (hunger switched off by a thousand-day hunger clock, so the
        learner faces one need at a time) and "feed" (hunger back on); with `masked` each of those also sees and
        chooses only what it needs (water and drink first, then food, eat and hunt). The groups are named after
        the perception's inputs and the menu's items rather than index ranges, so they read as what they hide.
        """
        # The rules every "win" lesson is played under.
        rules = {"gamemaker_enabled": True, "sponsors_enabled": True}
        # With `masked`, each lesson also hides the inputs it does not teach and forbids the actions it does not
        # need (a feature curriculum): the network starts by seeing only needs, terrain, water and grass, and
        # choosing only rest, drink, eat, hunt and the moves; later lessons unmask the rest.
        # Input groups by name, resolved against VECTOR_NAMES so a change to the vector cannot silently shift them.
        needs = inputs_named("thirst", "hunger", "health")
        terrain = inputs_named("in water", "downhill dx", "downhill dy", "on water", "on sand", "on grass", "on rock")
        water = inputs_named("water dx", "water dy", "water distance")
        food = inputs_named("hunt difficulty", "food carried", "grass dx", "grass dy", "grass distance")
        centre = inputs_named("centre dx", "centre dy", "centre distance")
        arena = inputs_named(
            "in danger zone", "hazard distance", "hazard closing", "safe dx", "safe dy", "day fraction"
        )
        loot = inputs_named(
            "survival score",
            "training score",
            "weapon quality",
            "reach",
            "medkits carried",
            "loot here kind",
            "loot here qty",
            "loot here quality",
            "nearby loot dx",
            "nearby loot dy",
            "nearby loot distance",
            "nearby loot kind",
        )
        threat = inputs_named(
            "threat dx", "threat dy", "threat distance", "threat level", "threat health", "players in sight"
        )
        field = inputs_named("alive fraction", "field known", "field strength", "strongest remaining", "my rank")
        # Action groups by name.
        moves = actions_named(*[name for name in MENU_NAMES if name.startswith("move ")])
        hydrate_actions = actions_named("rest", "drink") + moves
        survive_actions = actions_named("rest", "drink", "eat", "hunt") + moves
        fight_actions = actions_named("rest", "drink", "eat", "hunt", "pick_up", "heal", "attack", "flee") + moves
        # What each lesson sees: water first, then food and the centre, then the arena, then everything.
        hydrate_inputs = needs + terrain + water
        survive_inputs = hydrate_inputs + food + centre
        rules_inputs = survive_inputs + arena
        fight_inputs = rules_inputs + loot + threat + field

        # With `combat`, two hunting lessons sit between the survival lessons and "beat 1": one voting opponent that
        # never attacks and always flees (aggression 0, caution 1), then one that always attacks (aggression 1,
        # caution 0). Both are passed on the hunt rate, the share of games in which a copy killed anyone, and not
        # on kills per copy: with one opponent and six copies, kills per copy cannot reach a bar of 0.5 by hunting
        # the opponent (0.17 at most), so the first combat run's learners sat on this lesson for 3,000 iterations.
        # Copies killing each other count, because fighting is what the lesson teaches; the kills of voting
        # opponents are reported separately as `opponent_kills`. They are played on a
        # `hunt_arena` by `hunt_arena` arena, so the chase is a lesson in fighting rather than in searching a
        # 120 by 120 map for one tribute that runs away.
        passive = (1.0, 1.0, 1.0, 1.5, 0.6, 0.0, 1.0, 2.0)
        aggressive = (1.0, 1.0, 1.0, 1.5, 0.6, 1.0, 0.0, 2.0)

        def mask(inputs: tuple[int, ...], actions: tuple[int, ...]) -> dict:
            # The overrides a masked lesson adds (nothing when masks are off).
            return {"neural.input_mask": inputs, "neural.action_mask": actions} if masked else {}

        stages = (
            # Learn to drink and eat: no opponents, no circle, no gifts; pass by surviving most of the game.
            *(
                (
                    # Hydrate: a thousand-day hunger clock means hunger cannot kill, so the only lesson is water.
                    Stage(
                        "hydrate",
                        0,
                        {
                            "gamemaker_enabled": False,
                            "sponsors_enabled": False,
                            "hunger_days": 1000.0,
                            **mask(hydrate_inputs, hydrate_actions),
                        },
                        metric="survival",
                        threshold=survival_threshold,
                    ),
                    # Feed: hunger is back; eat and hunt join the menu, food and grass the view.
                    Stage(
                        "feed",
                        0,
                        {
                            "gamemaker_enabled": False,
                            "sponsors_enabled": False,
                            **mask(survive_inputs, survive_actions),
                        },
                        metric="survival",
                        threshold=survival_threshold,
                    ),
                    # Recover: loot, medkits, health, weapon and reach join the view, pick up and heal the menu, and
                    # sponsors drop parachutes; judged on the share of games in which a copy picked something up or
                    # healed (`loot_rate`), which the legality mask makes a measure of competence, not button-pressing.
                    Stage(
                        "recover",
                        0,
                        {
                            "gamemaker_enabled": False,
                            "sponsors_enabled": True,
                            **mask(
                                tuple(
                                    dict.fromkeys(
                                        survive_inputs
                                        + loot
                                        + inputs_named("health", "medkits carried", "weapon quality", "reach")
                                    )
                                ),
                                tuple(dict.fromkeys(survive_actions + actions_named("pick_up", "heal"))),
                            ),
                        },
                        metric="loot_rate",
                        threshold=loot_threshold,
                        chance=loot_chance,
                    ),
                )
                if fine
                else (
                    Stage(
                        "survive",
                        0,
                        {
                            "gamemaker_enabled": False,
                            "sponsors_enabled": False,
                            **mask(survive_inputs, survive_actions),
                        },
                        metric="survival",
                        threshold=survival_threshold,
                    ),
                )
            ),
            # Learn the arena: the circle shrinks and parachutes land.
            Stage(
                "survive the rules",
                0,
                {**rules, **mask(rules_inputs, survive_actions)},
                metric="survival",
                threshold=rules_survival_threshold,
            ),
            # Learn to win against more and more voting tributes.
            *(
                (
                    Stage(
                        "hunt 1 passive",
                        1,
                        {
                            **rules,
                            "voting_genes": passive,
                            "width": hunt_arena,
                            "height": hunt_arena,
                            **mask(fight_inputs, fight_actions),
                        },
                        metric="hunt_rate",
                        threshold=hunt_threshold,
                        learners=hunt_learners,
                        chance=hunt_chance,
                    ),
                    Stage(
                        "hunt 1 aggressive",
                        1,
                        {
                            **rules,
                            "voting_genes": aggressive,
                            "width": hunt_arena,
                            "height": hunt_arena,
                            **mask(fight_inputs, fight_actions),
                        },
                        metric="hunt_rate",
                        threshold=hunt_aggressive_threshold,
                        learners=hunt_learners,
                        chance=hunt_chance,
                    ),
                )
                if combat
                else ()
            ),
            Stage("beat 1", 1, {**rules, **mask(fight_inputs, fight_actions)}, threshold=win_threshold),
            Stage("beat 3", 3, {**rules, **mask(fight_inputs, fight_actions)}, threshold=win_threshold),
            Stage("beat 7", 7, {**rules, **mask(fight_inputs, fight_actions)}, threshold=win_threshold),
            Stage("beat 11", 11, {**rules, **mask(fight_inputs, fight_actions)}, threshold=win_threshold),
            Stage("beat 23", 23, {**rules, **mask(fight_inputs, fight_actions)}, threshold=win_threshold),
            # Generalise: the full field, with the layout, the shape and the rules changing from game to game.
            Stage(
                "generalise",
                23,
                dict(rules),
                variants=(
                    {"layout": "cornucopia"},
                    {"layout": "ring"},
                    {"shape": "round"},
                    {"gamemaker_enabled": False},
                    {"sponsors_enabled": False},
                ),
                threshold=win_threshold,
            ),
        )
        return cls(stages=stages, win_threshold=win_threshold, window=window)


class Curriculum:
    """Tracks the current stage and decides when to promote."""

    def __init__(self, config: CurriculumConfig) -> None:
        """Start at the first stage."""
        # Settings.
        self.config = config
        # Current stage index.
        # What the last observed iteration was judged on: (metric name, value, bar); empty until the first
        # observation, and empty on the final lesson, where the win criterion judges instead of the curriculum.
        self.last_judged: tuple[str, float | None, float | None] = ("", None, None)
        self.stage = 0
        # Iterations spent in the current stage.
        self.iterations_in_stage = 0
        # Recent mean scores in this stage.
        self.recent: list[float] = []
        # Lessons left on patience alone rather than earned (their names, in order).
        self.failed: list[str] = []
        # Whether the most recent promotion was forced by the patience cap (for the trainers' event text).
        self.last_promotion_forced = False
        # Whether a window has passed the significance test and the trainer owes a confirmation batch.
        self.pending_confirmation = False
        # Whether the patience ran out as that window passed: a failed batch then promotes anyway, as forced.
        self._forced_after_confirmation = False
        # The most recent confirmation batch: stage, wins, games, the wins needed, the p-value, the level and whether
        # it passed.
        self.last_confirmation: dict | None = None
        # Confirmation batches played since the current lesson was entered (alpha spending counts them).
        self.attempts = 0

    @property
    def stages(self) -> tuple[Stage, ...]:
        """The lessons: the explicit ones, or one "beat N" stage per entry of the opponents ladder."""
        # Explicit lessons.
        if self.config.stages:
            return self.config.stages
        # The classic ladder, judged on wins or on score as configured.
        metric = "win_rate" if self.config.promote_on == "win_rate" else "score"
        threshold = self.config.win_threshold if metric == "win_rate" else self.config.threshold
        return tuple(Stage(f"beat {n}", n, metric=metric, threshold=threshold) for n in self.config.opponents)

    @property
    def stage_spec(self) -> Stage:
        """The current lesson (or the last one when the curriculum is off or finished)."""
        # Off: the hardest stage.
        if not self.config.enabled:
            return self.stages[-1]
        # Current, clamped.
        return self.stages[min(self.stage, len(self.stages) - 1)]

    @property
    def opponents(self) -> int:
        """Opponents in the current stage (or the last stage when the curriculum is off)."""
        # From the lesson.
        return self.stage_spec.opponents

    def describe(self) -> str:
        """A short label of the current lesson for events: "beat 7 (7 opponents)"."""
        # Name and count.
        return f"{self.stage_spec.name} ({self.stage_spec.opponents} opponents)"

    @property
    def finished(self) -> bool:
        """Is the learner in the final stage?"""
        # Last stage reached.
        return not self.config.enabled or self.stage >= len(self.stages) - 1

    def observe(
        self,
        mean_score: float,
        win_rate: float = 0.0,
        survival: float = 0.0,
        kills: float = 0.0,
        hunts: float = 0.0,
        loots: float = 0.0,
    ) -> bool:
        """Record an iteration's score, win rate, survival, kills per copy, hunt and loot rates; True when promoted."""
        # Off or done: the final lesson is judged by the win criterion, not here, so there is no judgement.
        if self.finished:
            self.last_judged = ("", None, None)
            return False
        # Count.
        self.iterations_in_stage += 1
        # Remember the metric this lesson is judged on.
        stage = self.stage_spec
        judged = {
            "win_rate": win_rate,
            "survival": survival,
            "kills": kills,
            "hunt_rate": hunts,
            "loot_rate": loots,
            "score": mean_score,
        }[stage.metric]
        self.recent.append(judged)
        self.recent = self.recent[-self.config.window :]
        # A lesson judged on a share of games (wins, hunts, loots) with a significance level and a known chance is
        # judged on the window's count against that chance; the hunt and loot lessons keep their bar as a floor.
        # A survival lesson is judged on its mean share against the bar, and since 0.10.3 owes the same confirmation
        # batch (its mean over 60 fresh games must reach the bar too), so no lesson is passed on one window.
        # A lesson with a plain-rate override (`bars`) is counted too, against its own rate rather than luck.
        overridden = stage.metric != "survival" and stage.name in self.config.bars
        # Counted: judged on a count of games; tested: owes a confirmation batch (survival lessons too).
        counted = overridden or (self.config.alpha is not None and self.chance(stage) is not None)
        tested = counted or (self.config.alpha is not None and stage.metric == "survival")
        if counted:
            # The window's games.
            per_iteration = max(1, self.config.games_per_iteration)
            games = self.config.window * per_iteration
            # The count they must reach: the override's rate, or the count luck would not reach (`needed`).
            needed = self.needed(stage, games, self.config.alpha)
            # The window's count, read back from its mean rate.
            wins = int(round(float(np.mean(self.recent)) * len(self.recent) * per_iteration))
            # The bar as a rate, for the record.
            bar = needed / games
            # Passed when the window is full and the count is reached.
            good_enough = len(self.recent) >= self.config.window and wins >= needed
        else:
            # A mean against a plain bar (the survival lessons; its override by name, when there is one).
            bar = self.bar(stage)
            # Passed when the window is full and its mean reaches the bar.
            good_enough = len(self.recent) >= self.config.window and float(np.mean(self.recent)) >= bar
        # What was judged, for the learning row and the progress line: the metric, its value and its bar.
        self.last_judged = (stage.metric, float(judged), bar)
        # Or stuck long enough (never, when the limit is 0): the lesson's patience ran out.
        timed_out = 0 < self.config.max_iterations_per_stage <= self.iterations_in_stage
        # A lesson left on patience alone is a failed lesson; the record keeps its name.
        self.last_promotion_forced = timed_out and not good_enough
        if self.last_promotion_forced:
            self.failed.append(stage.name)
        # Earned on a tested lesson with a confirmation batch to play: the trainer plays it and calls `confirm`;
        # the window is spent either way, so a fresh one is needed for another attempt. When the patience ran out
        # in the same iteration the batch is still played (a promotion is never marked earned without it), and a
        # failed batch then promotes as forced.
        if good_enough and tested and self.config.confirmation_games > 0:
            self.pending_confirmation = True
            self._forced_after_confirmation = timed_out
            self.recent = []
            return False
        # Promote.
        if good_enough or timed_out:
            self.stage += 1
            self.iterations_in_stage = 0
            self.recent = []
            self.attempts = 0
            return True
        # Stay.
        return False

    def bar(self, stage: Stage) -> float:
        """The plain bar of a lesson judged on a mean (survival): its override by name, else its threshold."""
        # The override wins when there is one.
        return float(self.config.bars.get(stage.name, stage.threshold))

    def margin(self, stage: Stage) -> float:
        """The margin a lesson's null rate carries: the config's on the last win lesson the curriculum judges (the
        final stage is judged by the win criterion, not here), 0 on every other lesson.
        """
        # The win lessons with someone to beat, among the stages this curriculum judges.
        judged = [s for s in self.stages[:-1] if s.metric == "win_rate" and s.opponents > 0]
        # The margin on the last of them only.
        return float(self.config.margin) if judged and stage is judged[-1] else 0.0

    def needed(self, stage: Stage, games: int, alpha: float | None) -> int:
        """The count a counted lesson must reach in `games` games: its plain-rate override, else the count luck
        (chance plus the margin, on the top win lesson) reaches with probability at most `alpha`, raised to the
        lesson's floor on the hunt and loot lessons. `alpha` None asks for nothing beyond the floor.
        """
        # A plain rate: no significance test.
        override = self.config.bars.get(stage.name)
        if override is not None:
            return int(np.ceil(float(override) * games - 1e-9))
        # The null rate: luck, plus the margin where it applies.
        chance = self.chance(stage)
        null = (0.0 if chance is None else chance) + self.margin(stage)
        # The count luck would not reach.
        count = significant_wins(games, null, 1.0 if alpha is None else alpha)
        # The floor of the hunt and loot lessons.
        if stage.metric != "win_rate":
            count = max(count, int(np.ceil(stage.threshold * games - 1e-9)))
        # Done.
        return count

    def chance(self, stage: Stage | None = None) -> float | None:
        """The share of games a lesson's metric reaches by luck: the stage's own `chance`, else for wins the learner
        copies against the stage's opponents (`luck_chance`), else None (a metric with no luck rate to test against).
        """
        # The current stage by default.
        stage = self.stage_spec if stage is None else stage
        # A measured rate, when the lesson carries one.
        if stage.chance is not None:
            return float(stage.chance)
        # Wins: from the roster, when there is anyone to beat.
        if stage.metric == "win_rate" and stage.opponents > 0:
            learners = stage.learners if stage.learners is not None else self.config.learners
            return luck_chance(stage.opponents, learners)
        # Nothing to test against.
        return None

    def confirm(self, value: float, games: int) -> bool:
        """Judge a confirmation batch and promote on a pass; True when promoted.

        `value` is the batch's count of games that counted on the lesson's metric (won, with a kill, with loot),
        which must be significant against chance and at least the lesson's floor; on a survival lesson it is the
        batch's mean survival share, which must reach the bar.
        """
        # The stage under test.
        stage = self.stage_spec
        # One more attempt on it (alpha spending counts them from the lesson's start).
        self.attempts += 1
        # A survival lesson: the mean share against the bar, with no level and no p-value.
        if stage.metric == "survival":
            # The bar (its override by name, when there is one).
            needed = self.bar(stage)
            # Reached or not.
            passed = float(value) >= needed
            # Nothing to test against.
            p = level = None
        # A counted lesson: the wins luck would not reach at this attempt's share of alpha (`spent_alpha`), raised to
        # the floor for the hunt and loot lessons; or the override's plain rate, which no level applies to.
        else:
            # The luck rate (0 when the lesson has none).
            chance = self.chance(stage) if self.chance(stage) is not None else 0.0
            # The level: none without a significance level or under an override, else this attempt's share.
            level = (
                None
                if self.config.alpha is None or stage.name in self.config.bars
                else spent_alpha(self.config.alpha, self.attempts, self.config.spend_alpha)
            )
            # The count the batch must reach.
            needed = self.needed(stage, games, level)
            # Reached or not.
            passed = int(value) >= needed
            # The p-value against the null rate the test used (luck plus the margin, where it applies).
            p = binomial_tail(games, chance + self.margin(stage), int(value))
        # The record, for the event text and the learning row.
        self.last_confirmation = {
            "stage": stage.name,
            "metric": stage.metric,
            "wins": float(value) if stage.metric == "survival" else int(value),
            "games": int(games),
            "needed": needed,
            "p": p,
            # The level this attempt was judged at (None on a survival lesson or under an override).
            "alpha": level,
            "passed": bool(passed),
        }
        # The batch is spent.
        self.pending_confirmation = False
        # Promote on a pass; or on the patience that ran out as the window passed, recorded as a failed lesson.
        forced = self._forced_after_confirmation and not passed
        self._forced_after_confirmation = False
        self.last_promotion_forced = forced
        if forced:
            self.failed.append(stage.name)
        if passed or forced:
            self.stage += 1
            self.iterations_in_stage = 0
            self.recent = []
            self.attempts = 0
            return True
        # Stay.
        return False


class SystemMonitor:
    """CPU, memory and GPU readings for the dashboard (psutil when available)."""

    def __init__(self) -> None:
        """Try to import psutil once."""
        # Optional dependency.
        try:
            import psutil  # noqa: PLC0415 - optional

            self.psutil = psutil
            # Prime the CPU counter (the first call always returns 0).
            psutil.cpu_percent(interval=None)
        except ImportError:
            self.psutil = None

    def read(self) -> dict:
        """The current readings."""
        # Without psutil, report what we can.
        if self.psutil is None:
            return {"cpu_percent": 0.0, "memory_mb": 0.0, "memory_percent": 0.0, "gpu": "not used (numpy on the CPU)"}
        # Process memory.
        process = self.psutil.Process()
        # Readings.
        return {
            "cpu_percent": float(self.psutil.cpu_percent(interval=None)),
            "memory_mb": process.memory_info().rss / (1024 * 1024),
            "memory_percent": float(self.psutil.virtual_memory().percent),
            "gpu": "not used (numpy on the CPU)",
        }


@dataclass
class LearnerSpec:
    """How to rebuild a learner brain in a worker process: its kind and its genome."""

    # "neural" (a NeuralBrain genome array), "neat" (a NEAT genome dictionary), "voting" (eight genes) or "blocks"
    # (a block program dictionary).
    kind: str
    # The genome: a flat array for neural, a dict for NEAT and blocks.
    genome: Any
    # The neural architecture (neural only).
    neural: NeuralConfig | None = None


def build_learner(spec: LearnerSpec, chaos: float, rng: np.random.Generator) -> Brain:
    """Build the learner brain a spec describes."""
    # A NEAT genome.
    if spec.kind == "neat":
        from hunger_games.brain.neat import NeatBrain, NeatGenome  # noqa: PLC0415 - avoid an import cycle

        return NeatBrain(NeatGenome.from_dict(spec.genome), chaos=chaos)
    # A block program.
    if spec.kind == "blocks":
        from hunger_games.brain.blocks import BlockBrain  # noqa: PLC0415 - avoid an import cycle

        return BlockBrain(spec.genome, chaos=chaos)
    # A voting brain's eight genes.
    if spec.kind == "voting":
        from hunger_games.brain.voting import VotingBrain  # noqa: PLC0415 - avoid an import cycle

        return VotingBrain(chaos=chaos, genome=np.asarray(spec.genome, dtype=float))
    # A neural network.
    brain = NeuralBrain(chaos=chaos, config=spec.neural, rng=rng)
    brain.set_genome(np.asarray(spec.genome, dtype=float))
    return brain


def learner_ids(num_players: int, learners: int) -> list[int]:
    """Evenly spread learner slots across the roster (so learners are not all neighbours on the podiums)."""
    # How many fit.
    count = max(1, min(learners, num_players))
    # Spread.
    return [int(i * num_players / count) for i in range(count)]


def validation_seeds(base: int, games: int, iteration: int, rotate: bool) -> list[int]:
    """The seeds of one iteration's validation games: fixed (`base + i`) or a fresh block per iteration.

    Fixed seeds let a learner overfit them: experiment 5's baseline passed 53 windows on the fixed seeds while
    fresh-seed confirmation batches kept failing (docs/results/frontier/paper.md, section 5). Rotating gives every
    iteration its own block of `games` seeds. The block lives at `base + 10_000_000`, away from the retention panel
    (`base + 1000 + i`) and the confirmation batches (`base + 100_000 + batch * stride`, which reach
    `base + 2_100_000` at two hundred batches of ten learners), so no validation seed is ever replayed as a
    retention or confirmation game.
    """
    # The fixed seeds of the 0.10 rules: game i always plays seed base + i.
    if not rotate:
        return [base + i for i in range(games)]
    # A separate range, one block of `games` seeds per iteration.
    return [base + 10_000_000 + iteration * games + i for i in range(games)]


# ------------------------------------------------------------------ the persistent worker pool

# Every open pool, keyed by its worker count. Starting six workers costs about 1.9 s when each has to import the
# package (spawn, the macOS default), and until 0.12.0 every batch of games started a fresh pool, twice per
# training iteration. Now a pool is made on first use and kept for the life of the process.
_POOLS: dict[int, ProcessPoolExecutor] = {}

# One lock around making and discarding pools: the dashboard runs training and a sweep on two threads, and two
# threads asking for the same worker count at the same moment must share one pool, not start two.
_LOCK = threading.Lock()

# The folder every diagnostics file and the worker registry live under. Tests point it at a temporary folder.
RESULTS_DIR = Path("results")

# How long `run_jobs` waits with no job finishing before it calls the batch stalled. A game takes seconds, and
# a 128-game batch on one worker takes under a minute per game, so ten minutes with nothing finishing is not a
# slow game: it is a worker that will never answer.
STALL_SECONDS = 600.0

# The worker pids already written to the registry, so the file is rewritten only when a pool changes.
_RECORDED: set[int] = set()

# The traceback file descriptor a worker keeps open for the life of the process (see `_worker_setup`).
_TRACE_FD = -1


class StalledBatchError(RuntimeError):
    """A batch stalled twice: no job finished for `stall_seconds` on two pools in a row. Names the diagnostics file."""


# The name callers catch; the class carries the suffix the linter asks for.
StalledBatch = StalledBatchError


class _StallError(Exception):
    """The internal signal that one attempt stalled; never leaves `run_jobs`."""


def _watch_parent(parent: int) -> None:
    """Exit this worker when its parent is gone (runs on a daemon thread in every worker)."""
    # Forever, half a second at a time.
    while True:
        time.sleep(0.5)
        # A worker whose parent died is reparented, so its parent pid changes; nothing will ever collect it.
        if os.getppid() != parent:
            os._exit(0)


def _remove_if_empty(path: Path) -> None:
    """Delete `path` when it exists and holds nothing (a worker's unused traceback file)."""
    # Only an empty file; a traceback that was written stays for the reader.
    if path.exists() and path.stat().st_size == 0:
        path.unlink()


def _worker_setup(trace_dir: str, parent: int) -> None:
    """Runs once in every new worker: the parent-death watcher, and a traceback dump on SIGUSR1."""
    # The descriptor is kept on the module so it stays open for the life of the worker.
    global _TRACE_FD
    # Watch the parent from a daemon thread, so a launcher killed by SIGTERM or SIGKILL leaves no workers behind.
    # The parent's pid comes from the parent, not from `os.getppid()` here: a worker still importing the package
    # when its parent dies would otherwise read the pid it was reparented to and guard that one forever.
    threading.Thread(target=_watch_parent, args=(parent,), daemon=True).start()
    # SIGUSR1 writes this worker's Python traceback to its own file, even when it is stuck inside C code.
    if hasattr(signal, "SIGUSR1"):
        Path(trace_dir).mkdir(parents=True, exist_ok=True)
        trace = Path(trace_dir) / f"worker_{os.getpid()}.txt"
        _TRACE_FD = os.open(trace, os.O_WRONLY | os.O_CREAT | os.O_TRUNC)
        faulthandler.register(signal.SIGUSR1, file=_TRACE_FD, all_threads=True)
        # A worker that exits cleanly and was never asked for a traceback takes its empty file with it.
        atexit.register(_remove_if_empty, trace)


# The parent answers SIGUSR1 with its own traceback on stderr (`kill -USR1 <pid>` from a terminal). Where stderr has
# no file descriptor (pythonw, some embedded or captured environments) the register fails; importing must not.
if hasattr(signal, "SIGUSR1"):
    try:
        faulthandler.register(signal.SIGUSR1, file=sys.stderr, all_threads=True)
    except (AttributeError, OSError, ValueError, io.UnsupportedOperation):
        pass


def _pool(workers: int) -> ProcessPoolExecutor:
    """The pool with `workers` processes, made on first use."""
    # One thread at a time looks and makes.
    with _LOCK:
        pool = _POOLS.get(workers)
        # Make it, with the worker setup above in every process.
        if pool is None:
            trace_dir = str(RESULTS_DIR / "diagnostics")
            pool = _POOLS[workers] = ProcessPoolExecutor(
                max_workers=workers, initializer=_worker_setup, initargs=(trace_dir, os.getpid())
            )
        return pool


def _processes(pool: ProcessPoolExecutor) -> list:
    """The pool's worker processes, from the executor's own table (empty once it has been shut down)."""
    # The table is set to None by the executor after shutdown.
    return list((pool._processes or {}).values())


def _close(pool: ProcessPoolExecutor, wait_seconds: float) -> None:
    """Cancel what is queued, give running jobs `wait_seconds` to finish, then terminate the workers still alive."""
    # Snapshot the processes before the executor forgets them.
    processes = _processes(pool)
    # Nothing new starts; queued futures are cancelled; the call returns at once.
    pool.shutdown(wait=False, cancel_futures=True)
    # Up to `wait_seconds` in total for the workers to finish their current job and exit on their own.
    deadline = time.monotonic() + wait_seconds
    for process in processes:
        process.join(max(0.0, deadline - time.monotonic()))
    # Whatever is still running is killed.
    for process in processes:
        if process.is_alive():
            process.terminate()
    # A worker that was killed (here, by the executor, or by its own `os._exit`) cannot tidy its traceback file.
    for process in processes:
        _remove_if_empty(RESULTS_DIR / "diagnostics" / f"worker_{process.pid}.txt")


def _record_workers() -> None:
    """Write every pool's worker pids to results/.workers/<parent pid>.json, so cleanup_workers.py can find them."""
    # Under the lock: another thread's `_discard` may be changing the table, and two threads must not interleave
    # their rewrites of `_RECORDED` and the file. Neither caller holds the lock when it gets here.
    with _LOCK:
        # Every live worker pid, over every pool.
        pids = {process.pid for pool in _POOLS.values() for process in _processes(pool)}
        # Already on disk.
        if pids == _RECORDED:
            return
        _RECORDED.clear()
        _RECORDED.update(pids)
        # Where the file goes.
        path = RESULTS_DIR / ".workers" / f"{os.getpid()}.json"
        # No pools left: no file.
        if not pids:
            path.unlink(missing_ok=True)
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"parent": os.getpid(), "workers": sorted(pids)}))


def _discard(workers: int, pool: ProcessPoolExecutor, wait_seconds: float = 10.0) -> None:
    """Forget `pool` (the one made for `workers`) and close it, so the next call makes a fresh one."""
    # Take it out of the table only while it is still the entry: another thread sharing the pool may already have
    # discarded it and made a fresh one, and that fresh pool belongs to its own batch, not to this failure.
    with _LOCK:
        if _POOLS.get(workers) is pool:
            del _POOLS[workers]
    # Let its processes go, by force after `wait_seconds`.
    _close(pool, wait_seconds)
    _record_workers()


def shutdown_pools(wait_seconds: float = 10.0) -> None:
    """Close every pool and forget it: queued jobs are cancelled, running ones get `wait_seconds`, the rest are killed.

    Harmless when none is open, so a second call does nothing; the next `run_jobs` starts afresh. Runs at interpreter
    exit through `threading`'s exit hooks (see below), and the registry file is removed once the last pool is gone.
    """
    # Each count's pool.
    for workers, pool in list(_POOLS.items()):
        _discard(workers, pool, wait_seconds)


# Shut the pools down at exit. Not `atexit.register`: CPython runs `threading._shutdown` before the `atexit` handlers,
# and `concurrent.futures` has registered its own hook there that joins every pool's manager thread, which waits for
# every in-flight job to return, so an `atexit` handler would only run after a hung job finished (never, for a worker
# stuck in C code). The threading hooks run in reverse registration order, and `concurrent.futures.process` registered
# its hook when it was imported above, so this one runs first and the bound holds. A worker process importing this
# module registers the same no-op: no pools there.
threading._register_atexit(shutdown_pools)


def _stall_report(pool: ProcessPoolExecutor, futures: list, workers: int) -> Path:
    """Write results/diagnostics/stall_<timestamp>.txt: the batch, the stuck jobs, and every worker's traceback."""
    # Where the report and the workers' own traceback files live.
    folder = RESULTS_DIR / "diagnostics"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"stall_{time.strftime('%Y%m%d_%H%M%S')}.txt"
    # Which jobs never came back.
    stuck = [index for index, future in enumerate(futures) if not future.done()]
    processes = _processes(pool)
    # Ask every worker for its traceback (the SIGUSR1 handler registered in `_worker_setup`), then give it a moment.
    if hasattr(signal, "SIGUSR1"):
        for process in processes:
            if process.is_alive():
                # A worker can die between the check and the signal; a dead one has no traceback to give.
                try:
                    os.kill(process.pid, signal.SIGUSR1)
                except ProcessLookupError:
                    pass
        time.sleep(0.5)
    # The report.
    lines = [
        f"stalled batch: {len(futures)} jobs on {workers} workers, nothing finished for the stall window",
        f"stuck job indices: {stuck}",
        f"worker pids: {[process.pid for process in processes]}",
    ]
    for process in processes:
        trace = folder / f"worker_{process.pid}.txt"
        lines.append(f"\n--- worker {process.pid} ({'alive' if process.is_alive() else 'dead'}) ---")
        lines.append(trace.read_text() if trace.exists() else "(no traceback file)")
    # Appended, so two stalls in the same second do not lose one.
    with open(path, "a") as handle:
        handle.write("\n".join(lines) + "\n")
    return path


def _collect(futures: list, on_progress: Callable[[int, int], None] | None, stall_seconds: float | None) -> None:
    """Wait for every future; report progress as jobs finish; raise `_StallError` when none finishes for `stall_seconds`."""
    # What is still out.
    pending = set(futures)
    done_count = 0
    while pending:
        # Back as soon as one job finishes, or when the stall window passes with none (None waits forever).
        done, pending = wait(pending, timeout=stall_seconds, return_when=FIRST_COMPLETED)
        if not done:
            raise _StallError()
        # Each finished job: a job's own exception, or BrokenProcessPool, comes out of `result()` here.
        for future in done:
            future.result()
            done_count += 1
            if on_progress is not None:
                on_progress(done_count, len(futures))


def run_jobs(
    function: Callable[[Any], Any],
    jobs: list,
    workers: int,
    on_progress: Callable[[int, int], None] | None = None,
    stall_seconds: float | None = STALL_SECONDS,
) -> list:
    """Call `function` on every job and return the results in job order, through the persistent pool when asked.

    A plain loop when `workers` is one (or there is one job); otherwise `workers` processes share the batch, one
    future per job, and the results come back in job order. `on_progress(done, total)` is called as each job
    finishes. Every job must be a self-contained tuple (its config, genome, masks and seed), because a worker lives
    across batches and holds no state of its own, so results never depend on which worker ran a job or on how many
    there were.

    Failure rules, none of which waits forever or loops. A worker that dies (`BrokenProcessPool`, whether it died
    mid-batch or idle between batches) discards the pool and the whole batch is retried once on a fresh pool, so nothing is duplicated or dropped (results leave this
    function only when a whole batch succeeds); a second death raises `BrokenProcessPool` naming the batch size. A
    batch where no job finishes for `stall_seconds` (default `STALL_SECONDS`, 600: a game is seconds, and a
    128-game batch on one worker takes under a minute per game) is stalled: a report goes to
    results/diagnostics/stall_<timestamp>.txt with the stuck job indices and every worker's traceback, the workers
    are terminated, and the batch is retried once on a fresh pool; a second stall raises `StalledBatch` naming the
    report. `stall_seconds=None` turns the check off. An ordinary exception raised by a job propagates unchanged
    the first time, with no retry, and cancels the batch's queued jobs so they do not run on.
    """
    # Everything in a list, so it can be counted and replayed.
    jobs = list(jobs)
    # Sequential: one worker, or nothing to share.
    if workers <= 1 or len(jobs) <= 1:
        results = []
        for index, job in enumerate(jobs):
            results.append(function(job))
            if on_progress is not None:
                on_progress(index + 1, len(jobs))
        return results
    # Parallel: at most two attempts, never a loop on failure.
    for attempt in range(2):
        # Nothing submitted yet, so the cancel below has something to iterate even when `submit` itself fails.
        futures = []
        try:
            pool = _pool(workers)
            # One future per job keeps the results in job order whatever order they finish in. `submit` is inside
            # the `try` because a worker that died while idle between batches makes it raise `BrokenProcessPool`.
            futures = [pool.submit(function, job) for job in jobs]
            # The workers exist once jobs are submitted: record them for cleanup_workers.py.
            _record_workers()
            _collect(futures, on_progress, stall_seconds)
            return [future.result() for future in futures]
        except BrokenProcessPool:
            # A worker died: the pool is unusable from here on, so replace it.
            _discard(workers, pool)
            # The second death is the caller's problem.
            if attempt == 1:
                raise BrokenProcessPool(f"a worker died twice running a batch of {len(jobs)} jobs") from None
        except _StallError:
            # Nothing finished for the whole window: write the report, kill the workers, and try once more.
            report = _stall_report(pool, futures, workers)
            _discard(workers, pool, wait_seconds=0.0)
            if attempt == 1:
                raise StalledBatch(f"a batch of {len(jobs)} jobs stalled twice; see {report}") from None
        except BaseException:
            # A job's own error (or the caller's interrupt): the jobs still queued must not run on.
            for future in futures:
                future.cancel()
            raise
    # Unreachable: the loop above returns or raises.
    raise AssertionError("run_jobs left its retry loop")
