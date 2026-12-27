"""research/comparison.py - train every method under the same budget, then let the champions fight.

The research question the project exists to answer: which way of training
a brain makes the most sense for the Hunger Games? This module trains a
list of variants (a method plus its settings, and optionally a network
size or initializer to compare) for the same number of iterations or the
same wall-clock budget, records the shared learning curves, and then runs
a tournament in which every champion plays the same seeded games against
voting opponents. It writes one folder with a results table, one PNG per
chart, a LaTeX table for a paper, and a generated report that ranks the
methods and explains the trade-offs.

Since 0.12.1 every record file is written atomically and the run folder,
like each variant's folder under `runs/`, ends with a `complete.json`
marker (research/artifacts.py). `run(resume_from=<folder>)` continues a
killed run: every variant whose `runs/` folder is complete is loaded from
disk instead of trained again, the rest are trained, and the tournament
and the report are produced for all of them.
"""

# Deep copies of settings.
import copy

# JSON.
import json

# The manifest variable.
import os

# Matching a variant's own folder name (`<name>_<timestamp>`) exactly, so `ppo` never claims `ppo_cold`'s folder.
import re

# Timing.
import time

# Silencing a pandas deprecation note.
import warnings
from collections.abc import Callable

# Settings.
from dataclasses import asdict, dataclass, field

# Paths.
from pathlib import Path

# Type hints.
from typing import Any

# numpy.
import numpy as np

# pandas for the tables.
import pandas as pd

# Settings.
from hunger_games.config import NeuralConfig, SimulationConfig

# The hash of the simulation sources, captured when the run started.
from hunger_games.environment import code_hash

# Strict true/false reading for the v2 flags.
from hunger_games.extensions import parse_flag

# Plots and run folders.
from hunger_games.research import plots
from hunger_games.research.artifacts import (
    atomic_to_csv,
    atomic_write_text,
    is_complete,
    lock_run_folder,
    write_complete_marker,
)
from hunger_games.research.experiments import make_run_dir

# Trainers and the shared pieces.
from hunger_games.training.checkpoint import (
    FRESH_RESTART_ENV,
    MANIFEST_ENV,
    NUMERIC_KEYS,
    PREVIOUS,
    CheckpointError,
    SuspendRequestedError,
    config_hash,
    intact,
    numerics,
    read_checkpoint,
    restore_trainer,
    trainer_code_hash,
    write_checkpoint,
)
from hunger_games.training.common import (
    Curriculum,
    CurriculumConfig,
    IterationStats,
    LearnerSpec,
    binomial_tail,
    games_for_power,
    learner_ids,
    luck_chance,
    run_jobs,
    significant_wins,
    spent_alpha,
)
from hunger_games.training.genetic import GeneticTrainer, TrainingConfig
from hunger_games.training.imitation import ImitationConfig, ImitationTrainer
from hunger_games.training.neat import NeatTrainer, NeatTrainerConfig
from hunger_games.training.ppo import PPOConfig, PPOTrainer
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, _run_episode_job
from hunger_games.training.runs import save_run

# The trainer class and default settings for every method name.
METHODS: dict[str, tuple[type, Callable[[], Any]]] = {
    "imitation": (ImitationTrainer, ImitationConfig),
    "genetic": (GeneticTrainer, TrainingConfig),
    "neat": (NeatTrainer, NeatTrainerConfig),
    "reinforce": (ReinforceTrainer, RLConfig),
    "ppo": (PPOTrainer, PPOConfig),
}

# One-line implementation notes per method, used in the generated report.
METHOD_NOTES = {
    "imitation": "Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.",
    "genetic": "Evolves weights only. No gradients; simple; scales poorly with weight count.",
    "neat": "Evolves weights and structure with species. More machinery; small networks; slow per generation.",
    "reinforce": "Policy gradient with a value baseline. One pass per batch; high variance.",
    "ppo": "Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.",
}


@dataclass
class Variant:
    """One thing to compare: a method, its settings, and the simulation it trains in."""

    # A label for tables and plots.
    name: str
    # Method name from METHODS.
    method: str
    # The method's settings dataclass (defaults if None).
    settings: Any = None
    # Overrides on the simulation config (dotted keys allowed), e.g. {"neural.hidden_layers": (16,)}.
    config_overrides: dict = field(default_factory=dict)
    # Whether to train with the opponent curriculum.
    # False: none; True or "opponents": the 1, 3, 7, 11, 23 ladder; "lessons": survive, rules, beat N, generalise.
    curriculum: bool | str = False
    # The name of another variant whose champion seeds this one (e.g. imitation before ppo).
    warm_from: str | None = None


@dataclass
class ComparisonConfig:
    """How much to train and how to judge."""

    # Run folder label.
    name: str = "comparison"
    # Iterations per variant (epochs, generations).
    iterations: int = 20
    # Optional wall-clock budget per variant in seconds (stops early if reached).
    time_budget: float | None = None
    # Stop a variant early once its validation win rate over `win_window` iterations reaches this (None: never).
    until_win_rate: float | None = 0.5
    # Iterations averaged for the criterion.
    win_window: int = 5
    # The significance level of the win criterion and of every win-rate lesson: the window's wins must be a count
    # luck alone reaches with probability at most this (`significant_wins` in training/common.py: one learner among
    # 23 opponents must win 5 of 30 window games), and so must the confirmation batch. None judges by
    # `until_win_rate` as written, the rule before 0.10.1, which luck could pass.
    alpha: float | None = 0.01
    # Fresh games, on new seeds, played when a window passes; the criterion is met only when they pass the same
    # test (8 of 60 for one learner among 23). The lessons use the same batch size. 0 trusts the window alone.
    confirmation_games: int = 60
    # The effect-size margin of the win criterion (since 0.11.0): the window and the batch are tested against chance
    # plus this rather than chance, so meeting the criterion means winning more than luck by a stated amount. It
    # reaches the top win lesson of every curriculum too (`CurriculumConfig.margin`). 0 is the rule to 0.10.3.
    margin: float = 0.03
    # The win rate a run means to detect: when set, the report states the batch size `games_for_power` gives for
    # it at `alpha` and `margin`, and the run warns at start-up when `confirmation_games` is below it.
    target_rate: float | None = None
    # Spend `alpha` across a variant's confirmation attempts (`spent_alpha`: the k-th at alpha / (k (k + 1))), on
    # the criterion and on every lesson. False judges every attempt at alpha, the rule to 0.10.3.
    spend_alpha: bool = True
    # Plain-rate bars by lesson name ({"beat 1": 0.6}), passed to every curriculum as `CurriculumConfig.bars`; an
    # unknown name is refused when the variant is built. The criterion itself is never overridden.
    lesson_bars: dict[str, float] = field(default_factory=dict)
    # After every variant has had `iterations`, those still short of the criterion keep training for up to this
    # many more iterations (0: never extend). Slow starters get their chance after the quick ones have finished.
    extended_iterations: int = 0
    # Wall-clock cap in seconds for that extension, per variant (None: only the iteration cap applies).
    extended_time_budget: float | None = None
    # The patience of every lesson when a curriculum is used: promote anyway after this many iterations in one lesson
    # and record it as failed (0: never; the learner must earn every promotion).
    lesson_patience: int = 0
    # Iterations in every lesson's rolling window (the games a lesson is judged on are this many iterations' worth).
    # 5 is what every curriculum builds today, so the default changes nothing; validated in `_make_curriculum`.
    lesson_window: int = 5
    # Learner copies on the hunting lessons of the combat curricula (None: the trainer's learners_per_game).
    hunt_learners: int | None = None
    # Stop a variant that has sat on the final lesson for this many patience windows (`lesson_patience`
    # iterations each) without meeting the win criterion (0: never; it then runs to its cap). In experiment 4 a
    # warm PPO spent 7,066 of its 8,000 extension iterations on the final lesson with a rising entropy and no
    # criterion, 58 percent of its block's compute, which this rule would have ended after 2,000.
    stall_windows: int = 2
    # The scientific cap: stop a variant at the first iteration boundary where its learner interactions (the summed
    # `learner_decisions` of its training games) reach this (None: no cap, the default). REINFORCE and PPO only.
    max_interactions: int | None = None
    # Games each champion plays in the final tournament.
    tournament_games: int = 75
    # Save the recorded showcase game of every Nth iteration as a .replay file the dashboard can load (0 = never).
    save_replays_every: int = 0
    # Learner copies per tournament game. One since 0.10.0: the tournament is then the solo benchmark, one champion
    # tribute against the full field, and its win rate is the champion's own.
    tournament_learners: int = 1
    # Learner copies in a second tournament, reported as the "population" numbers (0: skip it). Six keeps the
    # measure every run before 0.10.0 reported (a game counts as won when any copy wins), for comparison.
    population_tournament_learners: int = 6
    # CPU workers for trainers and the tournament.
    workers: int = 1
    # Seed.
    seed: int = 0
    # Where run folders go.
    results_dir: str = "results"


def summarise_tournament(results: list[dict]) -> dict:
    """The tournament numbers for one champion from its episode results: score, wins, survival, kills."""
    # Every learner copy's outcome in every game.
    outcomes = [o for r in results for o in r["outcomes"].values()]
    # Means over copies (and over games for the win rate, which is a game-level flag).
    return {
        "mean_score": float(np.mean([o["return"] for o in outcomes])),
        "win_rate": float(np.mean([r.get("learner_won", False) for r in results])),
        "mean_survival": float(np.mean([o["survival"] for o in outcomes])),
        "mean_kills": float(np.mean([o["kills"] for o in outcomes])),
        # Kills of voting opponents only: with several copies, kills of other copies are left out here.
        "mean_opponent_kills": float(np.mean([o.get("opponent_kills", o["kills"]) for o in outcomes])),
        "games": len(results),
    }


def progress_line(stats: IterationStats, ticks_per_game: int) -> str:
    """One printed line per iteration: the lesson, what it was judged on, and the numbers a reader watches."""
    # The lesson by name when there is a curriculum, else the stage number.
    where = stats.lesson or f"stage {stats.stage}"
    # The judgement, when the curriculum made one this iteration.
    judged = (
        f", judged {stats.judged_metric} {stats.judged:.2f} / {stats.judged_bar:.2f}"
        if stats.judged_metric and stats.judged is not None and stats.judged_bar is not None
        else ""
    )
    # The line.
    return (
        f"iteration {stats.iteration}: {where} ({stats.opponents} opponents{judged}), validation win rate "
        f"{stats.val_win_rate:.2f}, survival share {stats.mean_length / max(1, ticks_per_game):.2f}, "
        f"kills {stats.kills:.2f} ({stats.copy_kills:.2f} on copies), mean score {stats.mean_score:.2f}, "
        f"{stats.seconds:.1f}s, {stats.memory_mb:.0f} MB"
    )


def code_version() -> dict:
    """The git commit and nearest tag of the code running, so a run folder says which version produced it."""
    # Ask git; outside a repository (or without git) the answer is "unknown".
    import subprocess  # noqa: PLC0415 - only needed here

    def ask(*args: str) -> str:
        try:
            return subprocess.run(
                ["git", *args], capture_output=True, text=True, timeout=5, cwd=Path(__file__).resolve().parent
            ).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            return ""

    # The short commit, the nearest tag (with a distance suffix when the commit is past it) and whether the tree is dirty.
    return {
        "commit": ask("rev-parse", "--short", "HEAD") or "unknown",
        "describe": ask("describe", "--tags", "--always", "--dirty") or "unknown",
    }


def rolling_mean(values: list[float], window: int) -> list[float]:
    """Each value averaged with the ones before it, up to `window` long (the first entries average fewer)."""
    # One output per input.
    out: list[float] = []
    for i in range(len(values)):
        # The last `window` values up to and including this one.
        chunk = values[max(0, i - window + 1) : i + 1]
        out.append(float(np.mean(chunk)))
    return out


def set_overrides(config: SimulationConfig, overrides: dict) -> SimulationConfig:
    """Copy a config with dotted overrides applied."""
    # Copy.
    updated = copy.deepcopy(config)
    for dotted, value in overrides.items():
        target = updated
        parts = dotted.split(".")
        for part in parts[:-1]:
            target = getattr(target, part)
        # A v2 flag takes only true or false: the text "false" would otherwise count as on.
        if parts[0] == "extensions":
            value = parse_flag(value)
        setattr(target, parts[-1], value)
    # Refuse flags that are missing a prerequisite, after all overrides are in.
    updated.extensions.validate()
    return updated


def load_champion_spec(champion_file: str | Path) -> LearnerSpec:
    """Turn a `champion.json` back into the LearnerSpec the episode player expects.

    The same reading `experiments/render_champions.py` does for the GIFs and `tournament_from_champions.py` for a
    rebuilt tournament: a NEAT genome is a dictionary, a neural genome a flat list of weights with its architecture
    beside it. A champion restored this way plays a seeded game action for action as the trainer's own spec did
    (`tests/test_artifacts.py` checks it).
    """
    # Parse.
    data = json.loads(Path(champion_file).read_text())
    # A NEAT genome is a dictionary.
    if isinstance(data["genome"], dict):
        return LearnerSpec("neat", data["genome"])
    # The neural architecture the weights belong to (an old file without one gets the defaults).
    neural = data.get("neural")
    config = NeuralConfig(**{**neural, "hidden_layers": tuple(neural["hidden_layers"])}) if neural else NeuralConfig()
    # The weights as an array.
    return LearnerSpec("neural", np.asarray(data["genome"], dtype=float), config)


def count_lines(method: str) -> int:
    """Lines of code in the method's module (a rough measure of how much there is to implement)."""
    # Module per method (reinforce is shared by ppo, which adds its own file).
    files = {
        "imitation": ["imitation.py"],
        "genetic": ["genetic.py"],
        "neat": ["neat.py", "../brain/neat.py"],
        "reinforce": ["reinforce.py"],
        "ppo": ["reinforce.py", "ppo.py"],
    }[method]
    base = Path(__file__).resolve().parent.parent / "training"
    return sum(len((base / f).read_text().splitlines()) for f in files)


def result_row(
    name: str,
    method: str,
    learning: list[dict],
    tournament: dict,
    population: dict,
    train_seconds: float = 0.0,
    criterion: tuple[int | None, float | None] = (None, None),
    extended: int = 0,
    failed_lessons: list[str] | None = None,
    stalled: int | None = None,
    win_bar: float | None = None,
) -> dict:
    """One row of results.csv for a variant: the training and tournament numbers in the table's column order.

    `MethodComparison.table` builds every row through this function, and so does
    `experiments/tournament_from_champions.py` when it rebuilds a dead run's table, so the two write the same columns
    (experiment 7 joins tournaments across runs on them). `learning` is the variant's learning rows, `tournament` and
    `population` the two tournaments' summaries (empty when not played), `criterion` the (iterations, seconds) the win
    criterion was met at, `failed_lessons` the lessons promoted by patience alone and `stalled` the iteration the
    stall rule ended the variant at (None: it did not).
    """
    return {
        # Who: the variant's name and its training method.
        "variant": name,
        "method": method,
        # How long it trained: iterations (the learning rows) and wall-clock seconds, rounded to a tenth.
        "iterations": len(learning),
        "train_seconds": round(train_seconds, 1),
        # The last iteration's training score and the best validation score ever seen (NaN with no rows).
        "final_mean_score": learning[-1]["mean_score"] if learning else float("nan"),
        "best_val_score": max((r["val_score"] for r in learning), default=float("nan")),
        # The win criterion: whether it was met, and at which iteration and second; then how many iterations the
        # extension phase added after the first budget.
        "reached_criterion": criterion[0] is not None,
        "iterations_to_criterion": criterion[0],
        "seconds_to_criterion": criterion[1],
        "extended_iterations": extended,
        # Lessons promoted by the patience cap rather than earned, space-separated ("" when none).
        "failed_lessons": " ".join(failed_lessons or []),
        # The iteration at which the stall rule ended the variant on its final lesson (None: it did not).
        "stopped_on_final_lesson": stalled,
        # The win bar the criterion judged against, and the validation win rate at the last iteration.
        "win_bar": win_bar,
        "final_val_win_rate": learning[-1]["val_win_rate"] if learning else float("nan"),
        # The solo tournament (one champion among voting tributes): score, win rate, survival, kills made and taken.
        "tournament_score": tournament.get("mean_score", float("nan")),
        "tournament_win_rate": tournament.get("win_rate", float("nan")),
        "tournament_survival": tournament.get("mean_survival", float("nan")),
        "tournament_kills": tournament.get("mean_kills", float("nan")),
        "tournament_opponent_kills": tournament.get("mean_opponent_kills", float("nan")),
        # The population tournament (several copies per game), for comparison with earlier runs.
        "population_win_rate": population.get("win_rate", float("nan")),
        "population_survival": population.get("mean_survival", float("nan")),
        "population_kills": population.get("mean_kills", float("nan")),
        "population_opponent_kills": population.get("mean_opponent_kills", float("nan")),
        # The size of the method's own source files, the "how much code did this take" column.
        "lines_of_code": count_lines(method),
    }


class MethodComparison:
    """Trains every variant and runs the tournament."""

    def __init__(self, base_config: SimulationConfig, comparison: ComparisonConfig, variants: list[Variant]) -> None:
        """Remember what to compare."""
        # A cap that could never work is refused before anything trains.
        if comparison.max_interactions is not None:
            # Zero or less would stop every run at once.
            if comparison.max_interactions <= 0:
                raise ValueError("max_interactions must be a positive number, or None for no cap")
            # Only these trainers count learner interactions; for any other the cap would silently never bind.
            if not all(issubclass(METHODS[v.method][0], ReinforceTrainer) for v in variants):
                raise ValueError("max_interactions works with reinforce and ppo only; other methods count none")
        # Base settings.
        self.base_config = base_config
        self.comparison = comparison
        self.variants = variants
        # Results per variant.
        self.learning: dict[str, list[dict]] = {}
        self.champions: dict[str, LearnerSpec] = {}
        self.train_seconds: dict[str, float] = {}
        self.tournament: dict[str, dict] = {}
        # The population tournament's numbers (several copies per game), when it runs.
        self.population_tournament: dict[str, dict] = {}
        # Iterations and seconds at which each variant first met the win criterion (None if never).
        self.criterion: dict[str, tuple[int | None, float | None]] = {}
        # Iterations each variant trained in the extension phase (absent or 0: it was not extended).
        self.extended: dict[str, int] = {}
        # Lessons each variant left on patience alone (names, in order), for the results table.
        self.failed_lessons: dict[str, list[str]] = {}
        # The iteration at which the stall rule stopped a variant on its final lesson (None: it did not).
        self.stalled: dict[str, int | None] = {}
        # The iteration at which the scientific cap stopped a variant (absent: the cap did not stop it).
        self.capped: dict[str, int] = {}
        # Per variant, its learner copies per game and the win bar its criterion asks for (filled by `_build`): the
        # window's significant win count as a rate, or `until_win_rate` without a significance level.
        self.learners: dict[str, int] = {}
        self.win_bars: dict[str, float] = {}
        # Per variant, the criterion's arithmetic (`_criterion_for`), the confirmation batches played, and the
        # iteration of the last attempt (a fresh window must pass before another).
        self.criteria: dict[str, dict] = {}
        self.confirmations: dict[str, list[dict]] = {}
        self.last_attempt: dict[str, int] = {}
        # Trainers that missed the criterion in the first budget, kept alive for the extension.
        self._pending: dict[str, Any] = {}
        # When each variant's first budget ended, so the extension can subtract the wait from the trainer's clock.
        self._finished_at: dict[str, float] = {}
        # Variants loaded from a complete folder on resume: `train_all` skips them.
        self._restored: set[str] = set()
        # The run's config.json content, kept so `write` can stamp the finish time into it.
        self._setup: dict = {}
        self.run_dir: Path | None = None
        self._stop = False
        # Checkpoint and suspend (TD-080), all off by default so a run behaves exactly as before. They are plain
        # attributes, not ComparisonConfig fields, so they never enter config.json or the resume comparison of flags.
        # Write a checkpoint every this many iterations (0: only when a suspend is requested).
        self.checkpoint_every = 0
        # A file whose existence asks the run to checkpoint at the next iteration boundary and stop (None: never).
        self.suspend_file: Path | None = None
        # Resume a checkpoint written by other code (the result is then a new experiment, not a continuation).
        self.allow_code_change = False
        # Recover a variant whose latest checkpoint is unusable from the one before it (never done unasked).
        self.resume_previous = False
        # Checkpoint metadata of variants resumed in their extension phase, read back by `train_all`.
        self._resumed_meta: dict[str, dict] = {}
        # The hash of the run's settings, computed once at the start of `train_all`.
        self._settings_hash = ""

    # ------------------------------------------------------------ training

    def _make_curriculum(self, variant: Variant, settings: Any) -> Curriculum | None:
        """The variant's curriculum: the named lesson set, the opponent ladder, or None, with the comparison's
        patience, the trainer's learner count and the chance multiple set on it.
        """
        # A mistyped curriculum name must fail here, not silently fall back to the opponent ladder.
        lesson_kinds = {
            "lessons": {},
            "lessons_masked": {"masked": True},
            "lessons_combat": {"combat": True, "hunt_learners": self.comparison.hunt_learners},
            "lessons_full": {"masked": True, "combat": True, "hunt_learners": self.comparison.hunt_learners},
            "lessons_fine": {
                "masked": True,
                "combat": True,
                "fine": True,
                "hunt_learners": self.comparison.hunt_learners,
            },
        }
        if isinstance(variant.curriculum, str) and variant.curriculum not in ("opponents", *lesson_kinds):
            raise ValueError(
                f"unknown curriculum {variant.curriculum!r}: use False, 'opponents' or one of {sorted(lesson_kinds)}"
            )
        if variant.curriculum in lesson_kinds:
            curriculum = Curriculum(CurriculumConfig.lessons(**lesson_kinds[variant.curriculum]))
        else:
            curriculum = Curriculum(CurriculumConfig()) if variant.curriculum else None
        # The lesson patience applies to every curriculum kind, the opponent ladder included; so do the significance
        # level and the confirmation batch (the trainer sets the learner count and the games per iteration).
        if curriculum is not None:
            curriculum.config.max_iterations_per_stage = self.comparison.lesson_patience
            # The rolling window of every lesson (a whole number of at least one iteration).
            if isinstance(self.comparison.lesson_window, bool) or not isinstance(self.comparison.lesson_window, int):
                raise ValueError(f"lesson_window must be an int >= 1, not {self.comparison.lesson_window!r}")
            if self.comparison.lesson_window < 1:
                raise ValueError(f"lesson_window must be an int >= 1, not {self.comparison.lesson_window!r}")
            curriculum.config.window = self.comparison.lesson_window
            curriculum.config.alpha = self.comparison.alpha
            curriculum.config.confirmation_games = self.comparison.confirmation_games
            # The margin, the alpha spending and the per-lesson overrides (since 0.11.0).
            curriculum.config.margin = self.comparison.margin
            curriculum.config.spend_alpha = self.comparison.spend_alpha
            curriculum.config.bars = dict(self.comparison.lesson_bars)
            # An override naming no lesson of this curriculum would silently change nothing: refuse it at start-up.
            known = [stage.name for stage in curriculum.stages]
            unknown = sorted(set(curriculum.config.bars) - set(known))
            if unknown:
                raise ValueError(f"--lesson-bar names no lesson of {variant.curriculum!r}: {unknown}; known: {known}")
        # Done.
        return curriculum

    def _criterion_for(self, variant: Variant, settings: Any, config: SimulationConfig) -> dict:
        """The variant's win criterion in numbers: the chance of winning a game by luck at its final stage (the last
        lesson's opponents, or the full field without a curriculum), the window's games and the wins luck would not
        reach in them, the same for the confirmation batch, and the window bar as a rate (`until_win_rate` as written
        when there is no significance level).
        """
        # The learner count, the validation games per iteration and the opponents at the end.
        learners = int(getattr(settings, "learners_per_game", 1))
        per_iteration = max(1, int(getattr(settings, "validation_games", 1)))
        curriculum = self._make_curriculum(variant, settings)
        final_opponents = curriculum.stages[-1].opponents if curriculum is not None else config.num_players - learners
        # The null rate: luck plus the margin (0 to 0.10.3), recorded with the numbers so a reader sees both.
        margin = float(self.comparison.margin)
        chance = luck_chance(final_opponents, learners) + margin
        # The window's games.
        games = self.comparison.win_window * per_iteration
        # The point bar, when no significance level is set: no counts, the rate as written.
        if self.comparison.alpha is None:
            rate = self.comparison.until_win_rate if self.comparison.until_win_rate is not None else 0.0
            return {
                "chance": chance,
                "margin": margin,
                "games": games,
                "needed": None,
                "confirmation_needed": None,
                "rate": rate,
            }
        # The significant counts, at the nominal alpha (a batch's own attempt gets its spent share in `_confirmed`).
        needed = significant_wins(games, chance, self.comparison.alpha)
        confirmation_needed = significant_wins(self.comparison.confirmation_games, chance, self.comparison.alpha)
        # The numbers.
        return {
            "chance": chance,
            "margin": margin,
            "games": games,
            "needed": needed,
            "confirmation_needed": confirmation_needed,
            "rate": needed / games,
        }

    def _variant_settings(self, variant: Variant) -> Any:
        """The variant's settings object: its own, or the method's defaults."""
        # The method's trainer class and default settings.
        _, default_settings = METHODS[variant.method]
        # Its own when it has them.
        return variant.settings if variant.settings is not None else default_settings()

    def _build(self, variant: Variant) -> Any:
        """Construct the trainer for a variant."""
        trainer_class, default_settings = METHODS[variant.method]
        settings = variant.settings if variant.settings is not None else default_settings()
        # Shared knobs.
        for name, value in (("workers", self.comparison.workers), ("seed", self.comparison.seed)):
            if hasattr(settings, name):
                setattr(settings, name, value)
        # A showcase recording is about 8 MB and every trainer keeps one per iteration in its history, so a
        # 16,000-iteration extension would hold over 100 GB. The comparison only reads showcases to save replays;
        # without `save_replays_every` it asks for none (the lesson run of 2026-09-03 was killed for memory at
        # iteration 7,296 of cold REINFORCE, before the PPO extensions and the tournament).
        if hasattr(settings, "record_showcase"):
            settings.record_showcase = self.comparison.save_replays_every > 0
        config = set_overrides(self.base_config, variant.config_overrides)
        config.seed = self.comparison.seed
        # The curriculum (checked names, the patience, the learner count and the chance multiple), and the bar.
        curriculum = self._make_curriculum(variant, settings)
        self.learners[variant.name] = int(getattr(settings, "learners_per_game", 1))
        self.criteria[variant.name] = self._criterion_for(variant, settings, config)
        self.win_bars[variant.name] = float(self.criteria[variant.name]["rate"])
        self.confirmations.setdefault(variant.name, [])
        initial = None
        if variant.warm_from is not None and variant.warm_from in self.champions:
            spec = self.champions[variant.warm_from]
            initial = spec.genome if (spec.kind == "neat") == (variant.method == "neat") else None
        return trainer_class(config, settings, initial_genome=initial, curriculum=curriculum)

    def _train_steps(
        self,
        variant: Variant,
        trainer: Any,
        iterations: int,
        started: float,
        deadline: float | None,
        on_progress: Callable[[str, int, Any], None] | None,
        phase: str = "first",
        before: int = 0,
    ) -> tuple[int | None, float | None]:
        """Run up to `iterations` steps; return (iterations, seconds) when the win criterion is met, else (None, None).

        `phase` ("first" or "extension") and `before` (the iterations done when the extension began) are only what a
        checkpoint records, so a resume knows which phase to continue.
        """
        for _ in range(iterations):
            # Stop requests are honoured between steps.
            if self._stop:
                break
            # One epoch, generation or batch of episodes.
            stats = trainer.step()
            # Iterations completed so far (the trainer numbers its records from 0 across both phases).
            done = len(trainer.learning_history)
            if on_progress is not None:
                on_progress(variant.name, done, stats)
            # Keep this iteration's showcase game as a replay file, so training can be watched later.
            if (
                self.comparison.save_replays_every > 0
                and stats.showcase is not None
                and self.run_dir is not None
                and stats.iteration % self.comparison.save_replays_every == 0
            ):
                # Keep the variant name to a single folder component, as `make_run_dir` does.
                folder = self.run_dir / "replays" / (Path(variant.name).name or "variant")
                folder.mkdir(parents=True, exist_ok=True)
                stats.showcase.save(folder / f"iteration_{stats.iteration:04d}.replay")
            # The win criterion: a majority of validation games over the window, at the final curriculum stage.
            recent = trainer.learning_history[-self.comparison.win_window :]
            at_final_stage = trainer.curriculum is None or trainer.curriculum.finished
            # Every iteration in the window must have been played at the final stage. Each record carries the stage
            # it was played at (promotion happens after the record), so the wins that earned the last promotion
            # cannot also count as wins against the full field.
            played_at_final = trainer.curriculum is None or all(s.stage == trainer.curriculum.stage for s in recent)
            if (
                self.comparison.until_win_rate is not None
                and at_final_stage
                and played_at_final
                and len(recent) >= self.comparison.win_window
                and self._window_passes(variant.name, recent)
                and self._confirmed(variant, trainer, stats, done)
            ):
                if on_progress is not None:
                    on_progress(variant.name, done, "reached the win criterion")
                return (done, time.time() - started)
            # The stall rule: enough patience windows on the final lesson without the criterion, and the variant
            # stops rather than running to its cap.
            if self._stalled_on_final_lesson(trainer):
                self.stalled[variant.name] = done
                if on_progress is not None:
                    on_progress(
                        variant.name,
                        done,
                        f"stopped: {self.comparison.stall_windows} patience windows on the final lesson without "
                        "the win criterion",
                    )
                break
            # The scientific cap, judged after the criterion and the stall rule, so the iteration that crosses it can
            # still meet either. The count comes from the learning history, which a checkpoint carries, so a resumed
            # run stops at the same iteration. It is checked before the checkpoint below: a capped run writes none.
            cap = self.comparison.max_interactions
            # Every training game's learner decisions so far, the analysis's O3 unit.
            if cap is not None and sum(s.extra["learner_decisions"] for s in trainer.learning_history) >= cap:
                # Remember where it stopped.
                self.capped[variant.name] = done
                # Say so in the log.
                if on_progress is not None:
                    on_progress(variant.name, done, f"stopped: the scientific cap of {cap} learner interactions")
                break
            # The wall-clock cap for this phase.
            if deadline is not None and time.time() >= deadline:
                break
            # An iteration boundary that did not end the phase: the only consistent place for a checkpoint.
            self._checkpoint_boundary(variant, trainer, started, phase, before, done)
        # Not met within this phase.
        return (None, None)

    # ----------------------------------------------------- checkpoint (TD-080)

    def _checkpoint_path(self, variant: Variant) -> Path | None:
        """Where a variant's checkpoint lives: `<run folder>/checkpoints/<name>.ckpt`, None before the run folder exists."""
        # The name made a single path component, as `make_run_dir` does.
        if self.run_dir is None:
            return None
        return self.run_dir / "checkpoints" / f"{Path(str(variant.name)).name or 'variant'}.ckpt"

    def _checkpoint_boundary(
        self,
        variant: Variant,
        trainer: Any,
        started: float,
        phase: str,
        before: int,
        done: int,
        due: bool = False,
    ) -> None:
        """At an iteration boundary: write a checkpoint when one is due or a suspend was asked for, then stop on a suspend."""
        # Only the PPO and REINFORCE trainers have a validated checkpoint (the whole-state snapshot is tested for them).
        path = self._checkpoint_path(variant)
        if path is None or not isinstance(trainer, ReinforceTrainer):
            return
        # The flag file the orchestrator creates under a critical thermal state.
        suspending = self.suspend_file is not None and Path(self.suspend_file).exists()
        periodic = due or (self.checkpoint_every > 0 and done % self.checkpoint_every == 0)
        if not (suspending or periodic):
            return
        # The comparison's own per-variant state, which lives outside the trainer.
        meta = {
            "variant": variant.name,
            "phase": phase,
            "before": before,
            "elapsed": time.time() - started,
            "confirmations": list(self.confirmations.get(variant.name, [])),
            "last_attempt": self.last_attempt.get(variant.name),
            "stalled": self.stalled.get(variant.name),
        }
        write_checkpoint(path, trainer, self._settings_hash, meta)
        # From now on this folder owes a checkpoint: the orchestrator refuses to retry over a lost one.
        path.with_suffix(".saved").touch()
        # A suspend ends the run here; the runner turns this into its exit code.
        if suspending:
            raise SuspendRequestedError(f"{variant.name}: checkpoint written at iteration {done}: {path}")

    def _usable_checkpoint(self, variant: Variant) -> Path | None:
        """The file a resume of this variant would load (None: it never started), writing nothing.

        Raises `CheckpointError` when the variant made progress and the file asked for is not there.
        """
        # Nothing to load without a folder or a file.
        path = self._checkpoint_path(variant)
        if path is None:
            return None
        # The checkpoint written before the latest one.
        previous = Path(f"{path}{PREVIOUS}")
        # Neither file: fine for a variant that never started, refused for one that did.
        if not path.exists() and not previous.exists():
            self._refuse_lost_progress(variant, path)
            return None
        # Only with something good to recover from: otherwise the read of the latest refuses.
        if self.resume_previous and not intact(path) and intact(previous):
            return previous
        # The latest is gone and no usable recovery was asked for.
        if not path.exists():
            # Starting fresh would silently discard the work the previous checkpoint holds.
            # Say what to do, depending on whether recovery was already asked for.
            advice = "is damaged" if self.resume_previous else "exists; pass --resume-from previous to use it"
            raise CheckpointError(f"{path}: missing, and {previous.name} {advice}")
        # The latest; `read_checkpoint` judges whether it is sound.
        return path

    def _preflight_resume(self) -> None:
        """Validate every checkpoint a resume will load, before the run folder is written to."""
        for variant in self.variants:
            # A finished variant is loaded from its folder, so only the others need a checkpoint.
            if variant.name not in self._restored and (path := self._usable_checkpoint(variant)) is not None:
                # Reading it runs every check (damage, settings, code, manifest) and raises on the first that fails.
                read_checkpoint(path, self._settings_hash, self.allow_code_change)

    def _load_checkpoint(self, variant: Variant) -> tuple[Any, dict] | None:
        """A freshly built trainer restored from the variant's checkpoint and the saved metadata, or None if none exists."""
        # The same choice and refusals as the preflight.
        path = self._usable_checkpoint(variant)
        # None: this variant starts from the beginning.
        if path is None:
            return None
        # A choice other than the latest is a recovery: record it and set the damaged file aside.
        latest = self._checkpoint_path(variant)
        if path != latest:
            path = self._recover(variant, latest, path)
        # Validated (schema, body hash, settings, code); a bad file raises CheckpointError and the run stops,
        # because silently restarting from scratch would hide a damaged checkpoint.
        state, meta = read_checkpoint(path, self._settings_hash, self.allow_code_change)
        # The same constructor as a fresh start (it also fills the criterion bookkeeping), then the saved state.
        trainer = self._build(variant)
        restore_trainer(trainer, state)
        # The comparison's per-variant state.
        self.confirmations[variant.name] = list(meta["confirmations"])
        if meta["last_attempt"] is not None:
            self.last_attempt[variant.name] = meta["last_attempt"]
        if meta["stalled"] is not None:
            self.stalled[variant.name] = meta["stalled"]
        return trainer, meta

    def _window_passes(self, name: str, recent: list) -> bool:
        """Whether the window's validation wins meet the criterion: a significant count, or the point bar."""
        # The criterion's numbers.
        numbers = self.criteria.get(name)
        mean = float(np.mean([s.val_win_rate for s in recent]))
        # The point bar, without a significance level (or for a variant built outside `_build`).
        if numbers is None or numbers["needed"] is None:
            return mean >= self.win_bars.get(name, self.comparison.until_win_rate or 0.0)
        # The window's wins, read back from its mean win rate.
        wins = int(round(mean * numbers["games"]))
        return wins >= numbers["needed"]

    def _confirmed(self, variant: Variant, trainer: Any, stats: Any, done: int) -> bool:
        """Play the confirmation batch a passed window owes, once per fresh window, and judge it.

        Without a significance level or a batch the window alone decides. Otherwise the trainer plays
        `confirmation_games` fresh games greedily, and the criterion is met only when their wins are significant
        against chance; the result goes into the learning row (`extra["criterion_confirmation"]`) and
        `confirmations`, so the report and the rebuild can read every attempt.
        """
        # The window alone.
        numbers = self.criteria.get(variant.name)
        if numbers is None or numbers["needed"] is None or self.comparison.confirmation_games <= 0:
            return True
        # One attempt per fresh window: the rolling check would otherwise retest the same lucky games every iteration.
        if done - self.last_attempt.get(variant.name, -self.comparison.win_window) < self.comparison.win_window:
            return False
        self.last_attempt[variant.name] = done
        # Fresh seeds for every batch: past the validation seeds, a new block each attempt.
        games = self.comparison.confirmation_games
        seed = 900_000 + len(self.confirmations[variant.name]) * 10_000
        wins = int(trainer.play_confirmation(games, seed))
        # This attempt's level: the k-th batch on the variant gets the k-th share of alpha (`spent_alpha`).
        level = spent_alpha(
            self.comparison.alpha, len(self.confirmations[variant.name]) + 1, self.comparison.spend_alpha
        )
        # The count it must reach at that level, against the criterion's null rate (luck plus the margin).
        needed = significant_wins(games, numbers["chance"], level)
        # Judge it.
        result = {
            "iteration": done,
            "wins": wins,
            "games": games,
            "needed": needed,
            "p": binomial_tail(games, numbers["chance"], wins),
            # The level used, so the ledger and the report can read it.
            "alpha": level,
            "passed": wins >= needed,
        }
        self.confirmations[variant.name].append(result)
        stats.extra["criterion_confirmation"] = result
        # Done.
        return bool(result["passed"])

    def _stalled_on_final_lesson(self, trainer: Any) -> bool:
        """Has the trainer spent `stall_windows` patience windows on its final lesson with no criterion?"""
        # The rule needs a curriculum, a patience and a window count.
        if trainer.curriculum is None or self.comparison.lesson_patience <= 0 or self.comparison.stall_windows <= 0:
            return False
        # Only the final lesson counts: earlier ones are ended by the patience itself.
        if not trainer.curriculum.finished:
            return False
        # How many trailing records were played on the final lesson.
        final = trainer.curriculum.stage
        on_final = 0
        for record in reversed(trainer.learning_history):
            if record.stage != final:
                break
            on_final += 1
        # Stalled when that is at least the allowed number of windows.
        return on_final >= self.comparison.stall_windows * self.comparison.lesson_patience

    def _refuse_lost_progress(self, variant: Variant, path: Path) -> None:
        """With no checkpoint at all, raise if the folder shows this variant already made progress.

        A restart from iteration 1 must never be silent. GA, NEAT and imitation have no checkpoint to lose, so only
        REINFORCE and PPO are judged.
        """
        if not issubclass(METHODS[variant.method][0], ReinforceTrainer):
            return
        pattern = re.compile(re.escape(Path(str(variant.name)).name or "run") + r"_\d{8}_\d{6}")
        evidence = [
            str(rows.relative_to(self.run_dir))
            for subdir in ("runs", "runs_first_budget")
            for rows in (self.run_dir / subdir).glob("*/learning.json")
            if pattern.fullmatch(rows.parent.name)
        ]
        # The marker written before this variant's first iteration: it trained, even if it saved nothing.
        started = path.with_suffix(".started")
        if started.exists():
            evidence.append(started.name)
        if Path(f"{path}.damaged").exists():
            evidence.append(f"{path.name}.damaged")
        record = self.run_dir / "recovery.jsonl"
        if record.exists() and any(json.loads(x)["variant"] == variant.name for x in record.read_text().splitlines()):
            evidence.append(record.name)
        if evidence:
            raise CheckpointError(
                f"{path}: no usable checkpoint, but {variant.name} has earlier progress ({', '.join(evidence)}); "
                "not starting it again from iteration 1 (to start over, use a new run folder)"
            )

    def _recover(self, variant: Variant, latest: Path, previous: Path) -> Path:
        """The explicit recovery: record it in the run folder, set the damaged latest aside, return the previous file."""
        record = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "variant": variant.name, "used": previous.name}
        record["latest"] = "damaged" if latest.exists() else "missing"
        with (self.run_dir / "recovery.jsonl").open("a") as handle:
            handle.write(json.dumps(record) + "\n")
        if latest.exists():
            latest.replace(f"{latest}.damaged")
        return previous

    def _set_aside(self, name: str, subdir: str) -> None:
        """Move a variant's earlier folders under `subdir` (left by an interrupted attempt) out of the analysed tree.

        The attempt about to be saved holds the same iterations, so leaving both would repeat every row. Nothing is
        deleted: the folders go to `<run>/superseded/`.
        """
        pattern = re.compile(re.escape(Path(str(name)).name or "run") + r"_\d{8}_\d{6}")
        for folder in sorted((self.run_dir / subdir).glob("*")):
            if pattern.fullmatch(folder.name):
                target = self.run_dir / "superseded" / subdir / f"{folder.name}_{time.time_ns()}"
                target.parent.mkdir(parents=True, exist_ok=True)
                folder.rename(target)

    def _finish_variant(
        self, variant: Variant, trainer: Any, reached: tuple[int | None, float | None], started: float, subdir: str
    ) -> None:
        """Record a variant's results and save its run folder under `<run>/<subdir>`."""
        self.criterion[variant.name] = reached
        self.train_seconds[variant.name] = time.time() - started
        self._finished_at[variant.name] = time.time()
        self.learning[variant.name] = [s.to_row() for s in trainer.learning_history]
        self.champions[variant.name] = trainer.champion_spec()
        self.failed_lessons[variant.name] = list(trainer.curriculum.failed) if trainer.curriculum is not None else []
        if self.run_dir is not None:
            # The comparison's own judgement of the variant goes beside the trainer's files, so a resume can load
            # the variant exactly as it stood: the criterion, the clock, the extension, the lessons and the batches.
            verdict = {
                "criterion": list(reached),
                "train_seconds": self.train_seconds[variant.name],
                "extended": self.extended.get(variant.name, 0),
                "failed_lessons": self.failed_lessons[variant.name],
                "stalled": self.stalled.get(variant.name),
                "confirmations": self.confirmations.get(variant.name, []),
                "learners": self.learners.get(variant.name, 1),
            }
            # Only a capped run's record has the key, so a run without a cap writes the file it always wrote.
            if variant.name in self.capped:
                verdict["capped"] = self.capped[variant.name]
            # A numpy number becomes a plain one; anything else odd becomes its string.
            text = json.dumps(verdict, indent=2, default=lambda v: v.item() if hasattr(v, "item") else str(v))
            self._set_aside(variant.name, subdir)
            save_run(trainer, variant.method, variant.name, self.run_dir / subdir, extra={"verdict.json": text})
            # A variant that is completely finished no longer needs its checkpoint (a first-budget one is kept: the
            # extension may still be interrupted before its own first checkpoint).
            if subdir == "runs" and (path := self._checkpoint_path(variant)) is not None:
                # The previous one first: a latest left alone by a crash here is harmless, a lone previous is not.
                gone = [file for file in (Path(f"{path}{PREVIOUS}"), path) if file.exists()]
                for file in gone:
                    file.unlink()
                # A finished variant owes no checkpoint any more.
                path.with_suffix(".saved").unlink(missing_ok=True)
                if gone:
                    record = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "variant": variant.name}
                    record |= {"reason": "variant completed", "deleted": [file.name for file in gone]}
                    with (self.run_dir / "checkpoint_deletions.jsonl").open("a") as handle:
                        handle.write(json.dumps(record) + "\n")

    def _restore_variants(self, criteria: dict) -> list[str]:
        """Load every variant whose final folder under `runs/` is complete, so it is not trained again.

        Returns the names restored, in variant order. Variants not restored here are resumed from their checkpoint by
        `_load_checkpoint`, which also refuses to restart one that made progress and has no usable checkpoint.
        """
        # The names restored.
        restored = []
        # Every variant.
        for variant in self.variants:
            # Its folder name, as `make_run_dir` wrote it: the name made safe, an underscore and a timestamp.
            stem = Path(str(variant.name)).name or "run"
            pattern = re.compile(re.escape(stem) + r"_\d{8}_\d{6}")
            # Its complete final folders, oldest first (two in one second is the only way to get two).
            folders = [
                folder
                for folder in sorted((self.run_dir / "runs").glob(f"{stem}_*"))
                if pattern.fullmatch(folder.name) and is_complete(folder) and (folder / "verdict.json").exists()
            ]
            # Nothing complete: the variant trains.
            if not folders:
                continue
            # The latest.
            folder = folders[-1]
            name = variant.name
            # The verdict and the learning rows.
            verdict = json.loads((folder / "verdict.json").read_text())
            self.learning[name] = json.loads((folder / "learning.json").read_text())
            # The champion, when the variant had one (a GA with no generations has none).
            if (folder / "champion.json").exists():
                self.champions[name] = load_champion_spec(folder / "champion.json")
            # The comparison's bookkeeping, as `_finish_variant` left it.
            self.criterion[name] = (verdict["criterion"][0], verdict["criterion"][1])
            self.train_seconds[name] = float(verdict["train_seconds"])
            self.extended[name] = int(verdict["extended"])
            self.failed_lessons[name] = list(verdict["failed_lessons"])
            self.stalled[name] = verdict["stalled"]
            # The cap's mark, present only when the cap stopped the variant.
            if "capped" in verdict:
                self.capped[name] = verdict["capped"]
            self.confirmations[name] = list(verdict["confirmations"])
            self.learners[name] = int(verdict["learners"])
            # And what `_build` would have filled in: the criterion's arithmetic and the bar.
            self.criteria[name] = criteria[name]
            self.win_bars[name] = float(criteria[name]["rate"])
            # Mark it.
            self._restored.add(name)
            restored.append(name)
        # Done.
        return restored

    def _hash_settings(self) -> str:
        """The hash a checkpoint must carry: the three blocks `resume_differences` compares."""
        settings = asdict(self.comparison)
        # An unset cap is left out, so a run without one hashes as it did before the option existed.
        if settings["max_interactions"] is None:
            del settings["max_interactions"]
        # The base config, the comparison's settings and every variant with its settings.
        return config_hash(
            self.base_config.to_dict(),
            settings,
            [{**asdict(v), "settings": asdict(v.settings) if v.settings is not None else None} for v in self.variants],
        )

    def train_all(self, on_progress: Callable[[str, int, Any], None] | None = None) -> None:
        """Train every variant in order (so warm starts can use earlier champions), then extend the slow ones."""
        # Extension only makes sense with a criterion to reach.
        extending = self.comparison.extended_iterations > 0 and self.comparison.until_win_rate is not None
        self._settings_hash = self._hash_settings()
        # Phase one: every variant gets the first budget.
        for variant in self.variants:
            if self._stop:
                break
            # A variant restored from disk on resume is already finished.
            if variant.name in self._restored:
                continue
            # A checkpoint from an interrupted attempt continues the variant where it stopped (None: a fresh start).
            resumed = self._load_checkpoint(variant)
            if resumed is not None and resumed[1]["phase"] == "extension":
                # Its first budget was over: go straight to the extension, below.
                self._pending[variant.name] = resumed[0]
                self._resumed_meta[variant.name] = resumed[1]
                continue
            if resumed is None:
                trainer, left, started = self._build(variant), self.comparison.iterations, time.time()
                # From here on a resume without a checkpoint is refused: it would restart this variant from scratch.
                path = self._checkpoint_path(variant)
                # Only the trainers that have checkpoints, and only with a run folder to write in.
                if path is not None and isinstance(trainer, ReinforceTrainer):
                    # The checkpoints folder may not exist yet.
                    path.parent.mkdir(parents=True, exist_ok=True)
                    # An empty file: only its existence matters.
                    path.with_suffix(".started").touch()
            else:
                # The clock continues from the seconds trained before the interruption, the budget from what is left.
                trainer, started = resumed[0], time.time() - resumed[1]["elapsed"]
                left = max(self.comparison.iterations - len(trainer.learning_history), 0)
            deadline = None if self.comparison.time_budget is None else started + self.comparison.time_budget
            reached = self._train_steps(variant, trainer, left, started, deadline, on_progress)
            # A variant that will be extended keeps its first-budget snapshot in a separate folder. One the stall
            # rule stopped is not extended: the rule has already judged it stuck on its final lesson, and an
            # extension would only run until the rule fired again.
            stalled = self.stalled.get(variant.name) is not None
            # One the scientific cap stopped has had all its exposure, so it is not extended either.
            capped = variant.name in self.capped
            will_extend = extending and reached[0] is None and not stalled and not capped and not self._stop
            self._finish_variant(variant, trainer, reached, started, "runs_first_budget" if will_extend else "runs")
            if will_extend:
                self._pending[variant.name] = trainer
                # Waiting for its extension: without a checkpoint a later resume would have to refuse or retrain it.
                if self.checkpoint_every > 0 or self.suspend_file is not None:
                    self._checkpoint_boundary(
                        variant, trainer, started, "first", 0, len(trainer.learning_history), True
                    )
        # Phase two: variants that missed the criterion keep training, in the same order, with the same populations
        # or weights, so the record shows how long a slow starter really needs (and whether it is worth the wait).
        for variant in self.variants:
            trainer = self._pending.pop(variant.name, None)
            if trainer is None or self._stop:
                continue
            resumed_meta = self._resumed_meta.get(variant.name)
            before = len(trainer.learning_history) if resumed_meta is None else resumed_meta["before"]
            if on_progress is not None:
                on_progress(variant.name, before, "extending: the win criterion was not met within the first budget")
            if resumed_meta is None:
                # The clock keeps counting from the variant's first iteration, so seconds to criterion stay comparable.
                started = time.time() - self.train_seconds[variant.name]
                # The trainer's own clock (`cumulative_seconds` in its records) ran while it waited for the other
                # variants; move its start forward by the wait so the time charts show training time only.
                idle = time.time() - self._finished_at[variant.name]
                if getattr(trainer, "_started", None) is not None:
                    trainer._started += idle
            else:
                # Resumed mid-extension: the saved elapsed time already includes the first budget.
                started = time.time() - resumed_meta["elapsed"]
                self.train_seconds[variant.name] = resumed_meta["elapsed"]
            deadline = (
                None
                if self.comparison.extended_time_budget is None
                else time.time() + self.comparison.extended_time_budget
            )
            # An extension resumed part-way owes only the iterations it has not done.
            owed = self.comparison.extended_iterations - (len(trainer.learning_history) - before)
            reached = self._train_steps(
                variant, trainer, max(owed, 0), started, deadline, on_progress, "extension", before
            )
            self.extended[variant.name] = len(trainer.learning_history) - before
            self._finish_variant(variant, trainer, reached, started, "runs")

    # ---------------------------------------------------------- tournament

    def _play_tournament(self, spec: LearnerSpec, learners: int) -> dict:
        """One champion's numbers over the seeded tournament games with `learners` copies in each."""
        config = SimulationConfig(**{**self.base_config.to_dict_raw(), "seed": self.comparison.seed})
        ids = learner_ids(config.num_players, learners)
        jobs = [(config, None, spec, ids, 50000 + i, True, False) for i in range(self.comparison.tournament_games)]
        # Played through the persistent worker pool.
        results = run_jobs(_run_episode_job, jobs, self.comparison.workers)
        return summarise_tournament(results)

    def run_tournament(self, on_progress: Callable[[str, int, int], None] | None = None) -> None:
        """Every champion plays the same seeded games against voting opponents: solo, then as a population."""
        for name, spec in self.champions.items():
            if self._stop:
                break
            # The benchmark: `tournament_learners` copies (one by default) against the full field.
            self.tournament[name] = self._play_tournament(spec, self.comparison.tournament_learners)
            # The population measure, when asked for and different from the benchmark.
            population = self.comparison.population_tournament_learners
            if population > 0 and population != self.comparison.tournament_learners:
                self.population_tournament[name] = self._play_tournament(spec, population)
            if on_progress is not None:
                on_progress(name, len(self.tournament), len(self.champions))

    # ------------------------------------------------------------- report

    def run(self, on_progress: Callable[[str, str], None] | None = None, resume_from: str | Path | None = None) -> Path:
        """Train, fight, write.

        With `resume_from`, continue the killed run in that folder: variants with a complete `runs/` folder are loaded
        (`_restore_variants`), the rest are trained, then the tournament and the report cover every variant. A folder
        that is already complete is left alone.
        """
        self._stop = False
        # A finished folder has nothing left to do.
        if resume_from is not None and is_complete(resume_from):
            self.run_dir = Path(resume_from)
            if on_progress is not None:
                on_progress("run", f"{resume_from} is complete: nothing to do")
            return self.run_dir
        # The folder: the one resumed, or a fresh one.
        if resume_from is not None:
            self.run_dir = Path(resume_from)
        else:
            self.run_dir = make_run_dir(self.comparison.results_dir, self.comparison.name)
            # A restart the orchestrator authorised gets a folder of its own (the stamp has one-second resolution)
            # and a record in it of what it replaces and why.
            if restart := os.environ.get(FRESH_RESTART_ENV):
                # Wait for the next second while the new name equals the old one.
                while self.run_dir.name == Path(json.loads(restart)["old_folder"]).name:
                    time.sleep(0.1)
                    self.run_dir = make_run_dir(self.comparison.results_dir, self.comparison.name)
                # One JSON line, the same record the orchestrator put in its ledger.
                atomic_write_text(self.run_dir / "fresh_restart.jsonl", restart + "\n")
        # One writer per folder: a second process is refused before it writes anything.
        with lock_run_folder(self.run_dir):
            # The previous holder may have finished between the check above and the lock.
            if resume_from is not None and is_complete(self.run_dir):
                return self.run_dir
            return self._run_locked(on_progress, resume_from)

    def _check_registered_resume(self) -> None:
        """Refuse to resume a manifest-registered run under another manifest or numerical environment.

        Compared with config.json, so it holds when no checkpoint is read (none yet, or every variant restored).
        """
        config = self.run_dir / "config.json"
        if not config.exists():
            return
        old = json.loads(config.read_text())
        manifest = os.environ.get(MANIFEST_ENV)
        if manifest is None and old.get("manifest_sha256") is None:
            return
        if old.get("manifest_sha256") != manifest:
            raise CheckpointError(f"{config}: run under manifest {old.get('manifest_sha256')}, this is {manifest}")
        before, now = old.get("numerics", {}), numerics()
        changed = [f"{key} {before.get(key)} -> {now[key]}" for key in NUMERIC_KEYS if before.get(key) != now[key]]
        if changed:
            raise CheckpointError(f"{config}: numerical environment changed ({'; '.join(changed)})")

    def _check_code_change(self) -> None:
        """Compare the code with what config.json recorded for this run.

        Changed code refuses the resume, registered or direct. With `allow_code_change` the run goes on and
        `<run>/code_changes.jsonl` records that the flag was used.
        """
        # What the run recorded when it last started (nothing for a folder killed before it wrote its settings).
        config = self.run_dir / "config.json"
        old = json.loads(config.read_text()) if config.exists() else {}
        # The commit and the two code hashes, then and now.
        was = {"commit": old.get("code", {}).get("commit"), "code_hash": old.get("code_hash")}
        was["trainer_code_hash"] = old.get("trainer_code_hash")
        now = {"commit": code_version()["commit"], "code_hash": code_hash(), "trainer_code_hash": trainer_code_hash()}
        # A new commit with the same code (a documentation edit) changes nothing, and a folder from before a hash
        # was recorded has nothing to compare.
        hashes = [key for key in ("code_hash", "trainer_code_hash") if was[key] is not None and was[key] != now[key]]
        # The override is recorded every time it is passed, because a checkpoint may differ where config.json does not.
        if self.allow_code_change:
            record = {"time": time.strftime("%Y-%m-%dT%H:%M:%S"), "before": was, "after": now, "changed": hashes}
            record["note"] = "--checkpoint-allow-code-change: on changed code the run is a new experiment from here"
            with (self.run_dir / "code_changes.jsonl").open("a") as handle:
                handle.write(json.dumps(record) + "\n")
        # Without it, changed code stops the resume before anything is trained or overwritten.
        elif hashes:
            raise CheckpointError(
                f"{config}: the code changed since the run started ({', '.join(hashes)} differs); pass "
                "--checkpoint-allow-code-change to continue (the result is then a new experiment)"
            )

    def _run_locked(self, on_progress: Callable[[str, str], None] | None, resume_from: str | Path | None) -> Path:
        """The rest of `run`, with the run folder's lock held."""
        # Before anything is loaded or overwritten.
        if resume_from is not None:
            self._check_registered_resume()
        # Every variant's criterion in numbers (its null rate with the margin, the counts and the bar).
        criteria = {
            v.name: self._criterion_for(
                v, self._variant_settings(v), set_overrides(self.base_config, v.config_overrides)
            )
            for v in self.variants
        }
        # On resume, load every variant that finished, and say which.
        restored = self._restore_variants(criteria) if resume_from is not None else []
        # Only a resume has files to check.
        if resume_from is not None:
            # A refused resume leaves the folder as it was, so nothing is written before these two checks.
            self._settings_hash = self._hash_settings()
            self._preflight_resume()
            self._check_code_change()
        # A resumed folder may have been killed before its plots folder existed.
        (self.run_dir / "plots").mkdir(parents=True, exist_ok=True)
        if on_progress is not None:
            for name in restored:
                on_progress(name, "restored from its complete run folder: not trained again")
        # The power check: with a target rate, warn when the batch is too small to tell the target from the null.
        if self.comparison.target_rate is not None and self.comparison.alpha is not None and on_progress is not None:
            for name, numbers in criteria.items():
                # The batch size the target needs at this variant's null rate.
                enough = games_for_power(numbers["chance"], self.comparison.target_rate, self.comparison.alpha)
                # Say so when the run plays fewer.
                if self.comparison.confirmation_games < enough:
                    on_progress(
                        name,
                        f"warning: a learner at {self.comparison.target_rate:.0%} needs {enough} confirmation games to "
                        f"pass with power 0.8 at alpha {self.comparison.alpha:g} and margin {numbers['margin']:g}; "
                        f"this run plays {self.comparison.confirmation_games}",
                    )
        # A resume keeps what earlier attempts recorded about their numerical environment.
        earlier = []
        if resume_from is not None and (self.run_dir / "config.json").exists():
            old = json.loads((self.run_dir / "config.json").read_text())
            earlier = old.get("earlier_numerics", []) + ([old["numerics"]] if "numerics" in old else [])
        # The run's record of itself, stamped with the finish time by `write`.
        self._setup = {
            "base_config": self.base_config.to_dict(),
            "comparison": asdict(self.comparison),
            "code": code_version(),
            # numpy, BLAS and thread variables: the same code and seed give other numbers under other settings.
            "numerics": numerics(),
            # The manifest that registered the run (None for a direct run).
            "manifest_sha256": os.environ.get(MANIFEST_ENV),
            "code_hash": code_hash(),
            "trainer_code_hash": trainer_code_hash(),
            "earlier_numerics": earlier,
            # The win rate each variant's criterion asks for, so a rebuild judges the rows the same way.
            "win_bars": {name: float(numbers["rate"]) for name, numbers in criteria.items()},
            # And the arithmetic behind it: the null rate, the margin and the counts (since 0.11.0).
            "criteria": criteria,
            "variants": [
                {**asdict(v), "settings": asdict(v.settings) if v.settings is not None else None} for v in self.variants
            ],
            # The folder this run continued, and the variants it took from disk (since 0.12.1).
            "resumed_from": None if resume_from is None else str(resume_from),
            "resumed_variants": restored,
            # Filled in by `write` when the report is on disk.
            "finished_at": None,
        }
        atomic_write_text(self.run_dir / "config.json", json.dumps(self._setup, indent=2, default=str))
        self.train_all(
            lambda name, i, stats: (
                on_progress(
                    name,
                    stats if isinstance(stats, str) else progress_line(stats, self.base_config.ticks_per_game),
                )
                if on_progress
                else None
            )
        )
        self.run_tournament(
            lambda name, done, total: on_progress(name, f"tournament {done}/{total}") if on_progress else None
        )
        self.write()
        return self.run_dir

    def stop(self) -> None:
        """Stop after the current step."""
        self._stop = True

    def table(self) -> pd.DataFrame:
        """One row per variant with training and tournament numbers."""
        rows = []
        for variant in self.variants:
            name = variant.name
            rows.append(
                result_row(
                    name,
                    variant.method,
                    self.learning.get(name, []),
                    self.tournament.get(name, {}),
                    self.population_tournament.get(name, {}),
                    train_seconds=self.train_seconds.get(name, 0.0),
                    criterion=self.criterion.get(name, (None, None)),
                    extended=self.extended.get(name, 0),
                    failed_lessons=self.failed_lessons.get(name, []),
                    stalled=self.stalled.get(name),
                    win_bar=self.win_bars.get(name),
                )
            )
        return pd.DataFrame(rows)

    def write(self) -> None:
        """results.csv, summary.json, plots, a LaTeX table and report.md."""
        if self.run_dir is None:
            return
        table = self.table()
        atomic_to_csv(table, self.run_dir / "results.csv")
        atomic_write_text(
            self.run_dir / "summary.json",
            json.dumps(
                {
                    "table": table.to_dict(orient="records"),
                    "tournament": self.tournament,
                    "population_tournament": self.population_tournament,
                    "learning": self.learning,
                },
                indent=2,
                default=str,
            ),
        )
        # A LaTeX table for a paper (pandas warns about a future signature change; the current call is fine).
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", FutureWarning)
            atomic_write_text(self.run_dir / "results_table.tex", table.to_latex(index=False, float_format="%.2f"))
        folder = self.run_dir / "plots"
        # Learning curves overlaid.
        plots.overlay_curves(
            {
                name: ([r["iteration"] for r in rows], [r["mean_score"] for r in rows])
                for name, rows in self.learning.items()
            },
            "Mean score per iteration",
            "iteration",
            "score",
            folder / "score_by_method.png",
        )
        plots.overlay_curves(
            {
                name: ([r["cumulative_seconds"] for r in rows], [r["mean_score"] for r in rows])
                for name, rows in self.learning.items()
            },
            "Mean score against training time",
            "seconds",
            "score",
            folder / "score_by_time.png",
        )
        plots.overlay_curves(
            {
                name: ([r["iteration"] for r in rows], [r["val_score"] for r in rows])
                for name, rows in self.learning.items()
            },
            "Validation score per iteration",
            "iteration",
            "score",
            folder / "validation_by_method.png",
        )
        plots.overlay_curves(
            {
                name: ([r["iteration"] for r in rows], [r["entropy"] for r in rows])
                for name, rows in self.learning.items()
            },
            "Policy entropy per iteration",
            "iteration",
            "nats",
            folder / "entropy_by_method.png",
        )
        plots.overlay_curves(
            {
                name: (
                    [r["iteration"] for r in rows],
                    rolling_mean([r["val_win_rate"] for r in rows], self.comparison.win_window),
                )
                for name, rows in self.learning.items()
            },
            f"Validation win rate per iteration (rolling mean over {self.comparison.win_window})",
            "iteration",
            "win rate",
            folder / "win_rate_by_method.png",
        )
        plots.overlay_curves(
            {
                name: (
                    [r["cumulative_seconds"] for r in rows],
                    rolling_mean([r["val_win_rate"] for r in rows], self.comparison.win_window),
                )
                for name, rows in self.learning.items()
            },
            f"Validation win rate against training time (rolling mean over {self.comparison.win_window})",
            "seconds",
            "win rate",
            folder / "win_rate_by_time.png",
        )
        plots.overlay_curves(
            {
                name: ([r["iteration"] for r in rows], [r["opponents"] for r in rows])
                for name, rows in self.learning.items()
            },
            "Curriculum stage (opponents) per iteration",
            "iteration",
            "opponents",
            folder / "curriculum_by_method.png",
        )
        plots.overlay_curves(
            {
                name: ([r["iteration"] for r in rows], [r["mean_length"] for r in rows])
                for name, rows in self.learning.items()
            },
            "Average game length per iteration",
            "iteration",
            "ticks",
            folder / "length_by_method.png",
        )
        # Tournament bars.
        if self.tournament:
            names = list(self.tournament)
            for key, title in (
                ("mean_score", "Tournament: mean score"),
                ("win_rate", "Tournament: win rate"),
                ("mean_survival", "Tournament: survival (ticks)"),
                ("mean_kills", "Tournament: kills per game"),
            ):
                plots.bars(
                    names, [self.tournament[n][key] for n in names], title, key, folder / f"tournament_{key}.png"
                )
            # The population tournament's win rate, when it ran.
            if self.population_tournament:
                plots.bars(
                    names,
                    [self.population_tournament.get(n, {}).get("win_rate", 0.0) for n in names],
                    f"Population tournament ({self.comparison.population_tournament_learners} copies): win rate",
                    "win_rate",
                    folder / "population_win_rate.png",
                )
        plots.bars(
            list(table["variant"]),
            list(table["lines_of_code"]),
            "Implementation size (lines of code)",
            "lines",
            folder / "lines_of_code.png",
        )
        plots.bars(
            list(table["variant"]),
            list(table["train_seconds"]),
            "Training time (seconds)",
            "seconds",
            folder / "train_seconds.png",
        )
        atomic_write_text(self.run_dir / "report.md", self.report(table))
        # The finish time goes into config.json once the report is on disk.
        if self._setup:
            self._setup["finished_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            atomic_write_text(self.run_dir / "config.json", json.dumps(self._setup, indent=2, default=str))
        # The marker, last. A run stopped by `stop` wrote what it had, but it did not finish, so it gets none.
        records = ["config.json", "results.csv", "summary.json", "results_table.tex", "report.md"]
        if not self._stop:
            write_complete_marker(self.run_dir, [name for name in records if (self.run_dir / name).exists()])

    def report(self, table: pd.DataFrame) -> str:
        """A generated write-up ranking the methods."""
        lines = [f"# Method comparison: {self.comparison.name}", ""]
        lines.append(
            f"Every variant trained for up to {self.comparison.iterations} iterations"
            + (f" or {self.comparison.time_budget:.0f} seconds" if self.comparison.time_budget else "")
            + (
                f" (those short of the win criterion then continued for up to {self.comparison.extended_iterations} more)"
                if self.comparison.extended_iterations > 0 and self.comparison.until_win_rate is not None
                else ""
            )
            + f", then each champion played {self.comparison.tournament_games} seeded games as the learner against voting "
            f"opponents, with {self.comparison.tournament_learners} learner cop"
            + ("y" if self.comparison.tournament_learners == 1 else "ies")
            + " per game."
        )
        lines.append("")
        if self.tournament:
            ranked = table.sort_values(["tournament_win_rate", "tournament_score"], ascending=False)
            lines.append("## Ranking by tournament score")
            lines.append("")
            lines.append(
                "| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |"
            )
            lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
            for rank, row in enumerate(ranked.itertuples(), 1):
                lines.append(
                    f"| {rank} | {row.variant} | {row.method} | {row.tournament_score:.2f} | {row.tournament_win_rate:.2f} | {row.tournament_survival:.0f} | {row.tournament_kills:.2f} ({row.tournament_opponent_kills:.2f}) | {row.iterations} | {row.train_seconds:.0f} | {row.lines_of_code} |"
                )
            lines.append("")
            # The population tournament, when it ran: the measure every run before 0.10.0 reported.
            if self.population_tournament:
                copies = self.comparison.population_tournament_learners
                lines.append(f"### Population tournament ({copies} copies per game; a game is won when any copy wins)")
                lines.append("")
                lines.append("| variant | win rate | survival | kills per copy (of opponents) |")
                lines.append("| --- | --- | --- | --- |")
                for row in ranked.itertuples():
                    lines.append(
                        f"| {row.variant} | {row.population_win_rate:.2f} | {row.population_survival:.0f} | "
                        f"{row.population_kills:.2f} ({row.population_opponent_kills:.2f}) |"
                    )
                lines.append("")
            best = ranked.iloc[0]
            lines.append(
                f"**Best in the tournament:** {best.variant} ({best.method}) with a mean score of {best.tournament_score:.2f} and a win rate of {best.tournament_win_rate:.2f}."
            )
            cheapest = table.sort_values("lines_of_code").iloc[0]
            lines.append(f"**Simplest to implement:** {cheapest.method} ({cheapest.lines_of_code} lines).")
            fastest = table.sort_values("train_seconds").iloc[0]
            lines.append(
                f"**Fastest to train under this budget:** {fastest.variant} ({fastest.train_seconds:.0f} seconds)."
            )
            lines.append("")
        # The win criterion.
        if self.comparison.until_win_rate is not None:
            lines.append(
                f"## Training to the win criterion ({self.comparison.until_win_rate:.0%} of validation games over "
                f"{self.comparison.win_window} iterations, at the final curriculum stage)"
            )
            lines.append("")
            # What each variant had to show: significant wins in the window, then in the confirmation batch.
            if self.comparison.alpha is not None and self.criteria:
                parts = []
                for name, numbers in self.criteria.items():
                    attempts = self.confirmations.get(name, [])
                    played = f"{len(attempts)} batch{'es' if len(attempts) != 1 else ''} played" + (
                        f", {sum(a['passed'] for a in attempts)} passed" if attempts else ""
                    )
                    parts.append(
                        f"{name}: {numbers['needed']} of {numbers['games']} window games, then "
                        f"{numbers['confirmation_needed']} of {self.comparison.confirmation_games} fresh games ({played})"
                    )
                # The null rate in words: luck alone, or luck plus the margin.
                null = f"luck plus a margin of {self.comparison.margin:g}" if self.comparison.margin else "luck alone"
                # The first sentence: what was required and of whom.
                text = f"A win count {null} would reach with probability at most {self.comparison.alpha:g} was "
                # The window and the batch, then each variant's numbers.
                text += "required, in the window and again in a confirmation batch on fresh seeds. " + "; ".join(parts)
                # Full stop.
                text += "."
                # With a target rate, the batch size each variant's target needs (`games_for_power`).
                if self.comparison.target_rate is not None:
                    # The target, the alpha and the margin it is computed at.
                    target, alpha = self.comparison.target_rate, self.comparison.alpha
                    # One count per variant, at its own null rate.
                    sizes = ", ".join(
                        f"{n} {games_for_power(c['chance'], target, alpha)}" for n, c in self.criteria.items()
                    )
                    # The sentence.
                    text += (
                        f" A learner at {target:.0%} needs this many games per batch to pass with power 0.8: {sizes}"
                    )
                    # Against what the run plays.
                    text += f"; this run plays {self.comparison.confirmation_games}."
                # Alpha spending, when on.
                if self.comparison.spend_alpha:
                    # The rule.
                    text += " The k-th confirmation attempt on a variant is judged at alpha / (k (k + 1)), so the count"
                    # And its effect.
                    text += " a fresh batch needs rises with every retry and the attempts together stay below alpha."
                # Done.
                lines.append(text)
                lines.append("")
            if self.comparison.extended_iterations > 0:
                cap = (
                    f" or {self.comparison.extended_time_budget / 3600:.1f} hours"
                    if self.comparison.extended_time_budget is not None
                    else ""
                )
                lines.append(
                    f"Every variant first trained for up to {self.comparison.iterations} iterations. Those that had not "
                    f"met the criterion by then kept training afterwards, with the same population or weights, for up "
                    f"to {self.comparison.extended_iterations} more iterations{cap} each. The 'extended' column counts "
                    "those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot."
                )
                lines.append("")
            if self.comparison.stall_windows > 0 and self.comparison.lesson_patience > 0:
                lines.append(
                    f"A variant that sits on the final lesson for {self.comparison.stall_windows} patience windows "
                    f"({self.comparison.stall_windows * self.comparison.lesson_patience} iterations) without the "
                    "criterion is stopped there; the 'stopped' column gives the iteration."
                )
                lines.append("")
            lines.append(
                "| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | "
                "stopped | final validation win rate |"
            )
            lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
            for row in table.itertuples():
                # pandas turns a column with a missing value into floats with NaN, so test both None and NaN.
                reached_it, reached_s = row.iterations_to_criterion, row.seconds_to_criterion
                iterations = f"{int(reached_it)}" if reached_it is not None and pd.notna(reached_it) else "-"
                seconds = f"{reached_s:.0f}" if reached_s is not None and pd.notna(reached_s) else "-"
                stopped = row.stopped_on_final_lesson
                stopped_text = f"{int(stopped)}" if stopped is not None and pd.notna(stopped) else "-"
                lines.append(
                    f"| {row.variant} | {'yes' if row.reached_criterion else 'no'} | {iterations} | {seconds} | "
                    f"{row.iterations} | {row.extended_iterations} | {stopped_text} | {row.final_val_win_rate:.2f} |"
                )
            lines.append("")
        # Warm versus cold pairs.
        names = {v.name for v in self.variants}
        pairs = [
            (n, n.replace("_cold", "_warm"))
            for n in names
            if n.endswith("_cold") and n.replace("_cold", "_warm") in names
        ]
        if pairs and self.tournament:
            lines.append("## Warm start against cold start")
            lines.append("")
            lines.append(
                "| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | "
                "warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |"
            )
            lines.append("| --- | --- | --- | --- | --- | --- | --- |")
            for cold, warm in sorted(pairs):
                c = self.tournament.get(cold, {})
                w = self.tournament.get(warm, {})
                c_it, c_sec = self.criterion.get(cold, (None, None))
                w_it, w_sec = self.criterion.get(warm, (None, None))
                lines.append(
                    f"| {cold.replace('_cold', '')} | {c.get('win_rate', float('nan')):.2f} | {w.get('win_rate', float('nan')):.2f} | "
                    f"{c_it or '-'} | {w_it or '-'} | {f'{c_sec:.0f}' if c_sec is not None else '-'} | "
                    f"{f'{w_sec:.0f}' if w_sec is not None else '-'} |"
                )
            lines.append("")
            better = [
                warm
                if self.tournament.get(warm, {}).get("win_rate", 0) > self.tournament.get(cold, {}).get("win_rate", 0)
                else cold
                for cold, warm in sorted(pairs)
            ]
            lines.append("The variant with the higher tournament win rate in each pair: " + ", ".join(better) + ".")
            lines.append("")
        lines.append("## Why the methods differ")
        lines.append("")
        for method in dict.fromkeys(v.method for v in self.variants):
            lines.append(f"- **{method}**: {METHOD_NOTES[method]}")
        lines.append("")
        lines.append("## Charts")
        lines.append("")
        lines.append(
            "`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`."
        )
        return "\n".join(lines) + "\n"
