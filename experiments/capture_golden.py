"""capture_golden.py - the golden baseline: fingerprints of seeded games that every later change must reproduce.

The project promises that an optimisation changes nothing a tribute can notice: the same seed must give the same
arena, the same perceptions, the same decisions, the same rewards and the same victor, bit for bit. This script
makes that promise testable. It plays a fixed matrix of seeded games (the default field, every lesson of the
curricula, other arena shapes and sizes, chaos off, a field of block brains; everyone the voting brain, or one
neural learner with a seeded random policy or a champion from a finished experiment) and writes, per game, SHA-256
fingerprints of the terrain, the water and grass distance and direction fields, every tribute's perception vector
tick by tick, the learner's action and reward sequences and action masks, plus the elimination order, the winner,
the tick count and the placings in clear. It also runs tiny seeded trainings (PPO on one, four and six workers and
over several epochs, the genetic trainer against the voting brain and against itself, NEAT, imitation) and
fingerprints every game they play, their numbers and the policy or genome they end with, and it saves a PPO run to
a folder and checks that the champion read back plays the same game as the live one.

The file has two sections. "simulation" holds the games nobody learns in: integer and small-float work that is
exact on every platform. "network" holds everything that passes through a learner's numpy float arithmetic (the
learner rows, whose actions follow a neural policy, and every trainer record): exact on the machine that captured
it, platform-dependent in principle, so a mismatch confined to it on another machine is read as numerics. The
header records the commit, the platform and the Python and numpy versions.

    python experiments/capture_golden.py --out tests/golden/baseline.json --date 2026-12-07   # capture
    python experiments/capture_golden.py --check tests/golden/baseline.json                   # recapture and diff

`tests/test_golden.py` replays a subset of the matrix on every test run and the whole of it when HG_GOLDEN_FULL=1.
With HG_GOLDEN_NETWORK_TOLERANT=1 the network section's clear floats compare with a relative tolerance of 1e-9.
"""

# Command-line parsing.
import argparse

# The run_jobs spy is a context manager, so it always restores what it patched.
import contextlib

# The fingerprints are SHA-256 digests of raw array bytes.
import hashlib

# The baseline is a JSON file.
import json

# The tolerant comparison of floats.
import math

# The tolerance switch is an environment variable.
import os

# Platform and interpreter details for the header.
import platform

# Reading the commit hash.
import subprocess

# The repo root on the path, so the script runs from anywhere.
import sys

# The checkpoint record saves a run into a folder that is thrown away.
import tempfile

# Timing the capture.
import time

# Paths.
from pathlib import Path

# numpy for the arrays and the seeded policy.
import numpy as np

# The package lives one folder up; the sibling scripts (the champion loader) live here.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))

# The champion loader the tournament script reads a checkpoint back through (a sibling script, sorted first).
from render_champions import load_spec  # noqa: E402

# The brains: the registry builds opponents, the neural brain is the learner, the learner spec rebuilds it.
from hunger_games.brain import create_brain  # noqa: E402
from hunger_games.brain.neural import MENU_SIZE, NeuralBrain  # noqa: E402

# Settings.
from hunger_games.config import ArenaShape, NeuralConfig, SimulationConfig  # noqa: E402

# The referee for one game.
from hunger_games.game import Game  # noqa: E402

# The perception vector size, for the lesson's input mask.
from hunger_games.perception import VECTOR_SIZE  # noqa: E402

# The other trainers, as modules too: their `run_jobs` name is wrapped to see every game they play.
from hunger_games.training import genetic as genetic_module  # noqa: E402
from hunger_games.training import imitation as imitation_module  # noqa: E402
from hunger_games.training import neat as neat_module  # noqa: E402

# The curriculum's lessons and the shared learner machinery.
from hunger_games.training.common import (  # noqa: E402
    CurriculumConfig,
    LearnerSpec,
    build_learner,
    learner_ids,
    stage_config,
)
from hunger_games.training.genetic import GeneticTrainer, TrainingConfig  # noqa: E402
from hunger_games.training.imitation import ImitationConfig, ImitationTrainer  # noqa: E402
from hunger_games.training.neat import NeatTrainer, NeatTrainerConfig  # noqa: E402

# PPO, the trainer whose epochs are fingerprinted.
from hunger_games.training.ppo import PPOConfig, PPOTrainer  # noqa: E402

# The training episode routine: the learner's trajectory, rewards and masks.
from hunger_games.training.reinforce import ReinforceTrainer, RLConfig, play_rl_episode  # noqa: E402

# The run folder writer the checkpoint record saves through.
from hunger_games.training.runs import save_run  # noqa: E402

# Where the champion files and the baseline live.
GOLDEN_DIR = ROOT / "tests" / "golden"
# The seed of the fixed random (Xavier) policy, drawn once and hashed into the header.
XAVIER_SEED = 1234
# The champions copied from finished experiments: a name and its file under tests/golden/.
CHAMPIONS = {
    "champion_batch64_s21": "champion_batch64_s21.json",
    "champion_legal_on_s19": "champion_legal_on_s19.json",
}
# The learner options: nobody learns (the whole field is the config's brain), or one neural learner in slot 0.
LEARNERS = ("none", "xavier", *CHAMPIONS)
# Champions play greedily (argmax, as validation does); the random policy samples at temperature 1 as training does.
GREEDY = {"xavier": False, "champion_batch64_s21": True, "champion_legal_on_s19": True}
# The lessons used as configs: the combat curriculum's stages by name, the fine curriculum's first three (hydrate,
# feed and recover replace survive there), and the masked curriculum's survive stage.
COMBAT_LESSONS = {stage.name: stage for stage in CurriculumConfig.lessons(combat=True).stages}
FINE_LESSONS = {stage.name: stage for stage in CurriculumConfig.lessons(combat=True, fine=True).stages}
MASKED_LESSONS = {stage.name: stage for stage in CurriculumConfig.lessons(masked=True, combat=True).stages}
# The lessons added in 0.12.1 play with the field alone and one unmasked champion, at two seeds each.
LESSON_LEARNERS = ("none", "champion_batch64_s21")
# The seeds, in the order the task listed them.
SEEDS = (16, 19, 20, 21, 22, 7, 42)
# The matrix: config name -> (seeds, learners). The default field gets every seed and every learner; the lessons and
# the other arenas fewer seeds, so the whole capture stays near a hundred games. The default config is chaos 0.5.
MATRIX = {
    "default": (SEEDS, LEARNERS),
    "survive": ((16, 19, 42), LEARNERS),
    "hunt 1 passive": ((16, 19, 42), LEARNERS),
    "beat 1": ((16, 19, 42), LEARNERS),
    "beat 7": ((16, 21), LEARNERS),
    "beat 23": ((16, 21), LEARNERS),
    "masked survive": ((16, 19, 42), ("xavier", "champion_batch64_s21", "champion_legal_on_s19")),
    "arena 60": ((16, 21), LEARNERS),
    "round": ((16, 21), LEARNERS),
    "chaos 0": ((16, 21), LEARNERS),
    "blocks coward": ((16, 21), ("none", "xavier")),
    # Added for simulator v2 milestone M0 (RQ-056): the brains and modes the first matrix never played as a field.
    "random field": ((16, 21), ("none", "xavier")),
    "neat field": ((16, 21), ("none", "xavier")),
    "blocks survivor": ((16, 21), ("none", "xavier")),
    "blocks brawler": ((16, 21), ("none", "xavier")),
    "voting endgame": ((16, 21), ("none", "xavier")),
    "survive the rules": ((16, 42), LESSON_LEARNERS),
    "hunt 1 aggressive": ((16, 42), LESSON_LEARNERS),
    "beat 3": ((16, 42), LESSON_LEARNERS),
    "beat 11": ((16, 42), LESSON_LEARNERS),
    "generalise": ((16, 42), LESSON_LEARNERS),
    "hydrate": ((16, 42), LESSON_LEARNERS),
    "feed": ((16, 42), LESSON_LEARNERS),
    "recover": ((16, 42), LESSON_LEARNERS),
}
# The PPO settings every PPO capture shares: one epoch of four episodes, two validation games, seed 16, no showcase.
PPO_SETTINGS = {"episodes_per_epoch": 4, "validation_games": 2, "record_showcase": False, "seed": 16}
# The genetic trainer's settings: eight genomes, two generations, two validation games, seed 16, no showcase.
GENETIC_SETTINGS = {"population_size": 8, "generations": 2, "validation_games": 2, "seed": 16, "record_showcase": False}
# NEAT's settings: the same shape.
NEAT_SETTINGS = {"population_size": 8, "generations": 2, "validation_games": 2, "seed": 16, "record_showcase": False}
# Imitation's settings: two teacher games, one epoch, batches of 32, two validation games, seed 16.
IMITATION_SETTINGS = {
    "demonstration_games": 2,
    "epochs": 1,
    "batch_size": 32,
    "validation_games": 2,
    "seed": 16,
    "record_showcase": False,
}
# The seed of the game the checkpoint record replays with the live and the restored champion.
CHECKPOINT_SEED = 16
# The network records by group: every record of the full gate.
NETWORK_RECORDS = {
    "ppo": ("workers_1", "workers_4", "workers_6", "two_epochs", "three_epochs_workers_4"),
    "reinforce": ("epochs_1",),
    "genetic": ("voting_workers_1", "voting_workers_2", "self_workers_1", "self_workers_2"),
    "neat": ("population_8",),
    "imitation": ("teacher_2",),
    "checkpoint": ("ppo_one_epoch",),
}
# The network records the ordinary test run replays.
SMOKE_RECORDS = {
    "ppo": ("workers_1",),
    "genetic": ("voting_workers_1",),
    "imitation": ("teacher_2",),
    "checkpoint": ("ppo_one_epoch",),
}
# The relative tolerance of the network section's clear floats when HG_GOLDEN_NETWORK_TOLERANT=1.
NETWORK_TOLERANCE = 1e-9
# How many actions of the learner are kept in clear, so a diff shows where two runs part ways.
HEAD = 50


# ------------------------------------------------------------------ fingerprints


def digest(*arrays: np.ndarray) -> str:
    """The SHA-256 of the raw bytes of one or more arrays, in order (C-contiguous, their own dtype)."""
    # One running hash.
    hasher = hashlib.sha256()
    # Feed every array's bytes.
    for array in arrays:
        hasher.update(np.ascontiguousarray(array).tobytes())
    # The hex string.
    return hasher.hexdigest()


def arena_fingerprint(game: Game) -> dict:
    """Fingerprints of the world: the terrain grid, and the water and grass distance and direction fields."""
    # The arena.
    arena = game.arena
    # One hash per field, with the grid size in clear.
    return {
        "width": arena.width,
        "height": arena.height,
        "terrain": digest(arena.terrain),
        "water_distance": digest(arena.water_distance),
        "water_direction": digest(arena.water_direction),
        "grass_distance": digest(arena.grass_distance),
        "grass_direction": digest(arena.grass_direction),
    }


def trajectory_fingerprint(episode: dict, pid: int) -> dict:
    """Fingerprints of one learner's trajectory from a `play_rl_episode` result: states, actions, rewards, masks."""
    # The arrays.
    states = np.asarray(episode["vectors"][pid], dtype=np.float64)
    actions = np.asarray(episode["indices"][pid], dtype=np.int64)
    rewards = np.asarray(episode["rewards"][pid], dtype=np.float64)
    # The lesson's menu mask (None when the lesson allows everything) and the per-step rows (None without legality).
    lesson_mask = episode.get("action_allowed")
    rows = episode.get("allowed", {}).get(pid)
    # The outcome numbers.
    outcome = episode["outcomes"][pid]
    # The record.
    return {
        "steps": int(len(actions)),
        "states": digest(states),
        "actions": digest(actions),
        "actions_head": [int(a) for a in actions[:HEAD]],
        "rewards": digest(rewards),
        "reward_sum": float(rewards.sum()),
        "lesson_mask": None if lesson_mask is None else digest(np.asarray(lesson_mask, dtype=bool)),
        "allowed_rows": None if rows is None else digest(np.asarray(rows, dtype=bool)),
        "won": int(outcome["won"]),
        "survival": int(outcome["survival"]),
        "kills": int(outcome["kills"]),
        "loots": int(outcome["loots"]),
    }


# ----------------------------------------------------------------------- configs


def load_champion(name: str) -> tuple[np.ndarray, NeuralConfig]:
    """A champion's genome and architecture from its file under tests/golden/ (the trainers' champion.json shape)."""
    # The file.
    data = json.loads((GOLDEN_DIR / CHAMPIONS[name]).read_text())
    # The architecture, with JSON lists back as tuples (the shape `SimulationConfig.from_dict` restores).
    neural = dict(data["neural"])
    neural["hidden_layers"] = tuple(neural["hidden_layers"])
    for key in ("input_mask", "action_mask"):
        if neural.get(key) is not None:
            neural[key] = tuple(int(i) for i in neural[key])
    # Genome and config.
    return np.asarray(data["genome"], dtype=float), NeuralConfig(**neural)


def xavier_policy() -> np.ndarray:
    """The fixed random policy: a default network drawn from `XAVIER_SEED`."""
    # The brain's own initializer, from a generator nothing else touches.
    return NeuralBrain(config=NeuralConfig(), rng=np.random.default_rng(XAVIER_SEED)).genome()


def learner_spec(name: str) -> LearnerSpec | None:
    """The learner for a matrix row: None for nobody, else a neural spec with its genome and architecture."""
    # Nobody learns.
    if name == "none":
        return None
    # The seeded random policy on the default architecture.
    if name == "xavier":
        return LearnerSpec("neural", xavier_policy(), NeuralConfig())
    # A champion, with the architecture (and masks) it was trained with.
    genome, neural = load_champion(name)
    return LearnerSpec("neural", genome, neural)


def row_config(config_name: str, learner: str, seed: int) -> SimulationConfig:
    """The `SimulationConfig` of one matrix row: the base rules, the champion's masks when one plays, the seed."""
    # The base: the default field with this seed; a champion's masks and legality switch come with it.
    neural = learner_spec(learner).neural if learner not in ("none", "xavier") else NeuralConfig()
    base = SimulationConfig(seed=seed, neural=neural)
    # The lessons: one learner slot plus the stage's opponents, under the stage's rules.
    if config_name in COMBAT_LESSONS:
        return stage_config(base, COMBAT_LESSONS[config_name], 1)
    # The fine curriculum's opening lessons (one need at a time, then the sponsors' loot).
    if config_name in FINE_LESSONS:
        return stage_config(base, FINE_LESSONS[config_name], 1)
    # The masked curriculum's survive stage: an input mask and an action mask on top of the survive rules.
    if config_name == "masked survive":
        return stage_config(base, MASKED_LESSONS["survive"], 1)
    # A smaller arena.
    if config_name == "arena 60":
        return SimulationConfig(**{**base.to_dict_raw(), "width": 60, "height": 60})
    # The round arena of the 75th games.
    if config_name == "round":
        return SimulationConfig(**{**base.to_dict_raw(), "shape": ArenaShape.ROUND})
    # Chaos off.
    if config_name == "chaos 0":
        return SimulationConfig(**{**base.to_dict_raw(), "chaos": 0.0})
    # A field of block brains running the coward preset.
    if config_name == "blocks coward":
        return SimulationConfig(**{**base.to_dict_raw(), "brain_name": "blocks", "block_program": "coward"})
    # The brain fields added for simulator v2 (RQ-056): every tribute the random brain, or a fresh minimal NEAT genome.
    if config_name in ("random field", "neat field"):
        return SimulationConfig(**{**base.to_dict_raw(), "brain_name": config_name.split()[0]})
    # The other block-program presets, as whole fields.
    if config_name in ("blocks survivor", "blocks brawler"):
        return SimulationConfig(
            **{**base.to_dict_raw(), "brain_name": "blocks", "block_program": config_name.split()[1]}
        )
    # The voting brain with the endgame instinct switched on (a default the project keeps off).
    if config_name == "voting endgame":
        return SimulationConfig(**{**base.to_dict_raw(), "endgame_instinct": True})
    # The default field.
    if config_name == "default":
        return base
    # A typo in the matrix.
    raise KeyError(f"unknown golden config '{config_name}'")


def matrix_rows() -> list[tuple[str, str, int]]:
    """Every (config, learner, seed) row of the matrix, in a fixed order."""
    # Config by config, learner by learner, seed by seed.
    return [
        (config, learner, seed)
        for config, (seeds, learners) in MATRIX.items()
        for learner in learners
        for seed in seeds
    ]


def smoke_rows() -> list[tuple[str, str, int]]:
    """The subset the ordinary test run replays: the first seed of every config with the field alone, the random
    policy where the config has it and its champion where it does not, and (on the default field and the masked
    lesson) the champions; fifty games.
    """
    # Collect.
    rows = []
    # Each config's first seed.
    for config, (seeds, learners) in MATRIX.items():
        # The field alone and the random policy, where the config has them.
        rows.extend((config, learner, seeds[0]) for learner in ("none", "xavier") if learner in learners)
        # A config without the random policy (the 0.12.1 lessons) contributes its champion instead.
        if "xavier" not in learners:
            rows.extend((config, name, seeds[0]) for name in CHAMPIONS if name in learners)
        # The champions on the default field (both) and on the masked lesson (the one trained with masks).
        if config == "default":
            rows.extend((config, name, seeds[0]) for name in CHAMPIONS)
        if config == "masked survive":
            rows.append((config, "champion_legal_on_s19", seeds[0]))
    # Done.
    return rows


def row_key(config: str, learner: str, seed: int) -> str:
    """The name a row is stored under in the baseline: "config|learner|seed"."""
    # Three parts, readable in a diff.
    return f"{config}|{learner}|{seed}"


# ------------------------------------------------------------------------ games


def play_hooked(config: SimulationConfig, spec: LearnerSpec | None, greedy: bool) -> tuple[dict, list[int]]:
    """Play one game through `Game` with the research hooks, and return the world fingerprints and the learner's
    menu choices (empty without a learner).

    The brain factory mirrors `play_rl_episode` exactly (the learner built by `build_learner` with the lesson's
    masks, every opponent by `create_brain`), so this game and the episode routine play the same game; the caller
    checks that by comparing the learner's actions from both.
    """
    # The learner's slot, when there is one.
    ids = learner_ids(config.num_players, 1) if spec is not None else []
    # The lesson's masks as arrays, as the episode routine builds them.
    input_keep = None
    if config.neural.input_mask is not None:
        input_keep = np.zeros(VECTOR_SIZE)
        input_keep[list(config.neural.input_mask)] = 1.0
    action_allowed = None
    if config.neural.action_mask is not None:
        action_allowed = np.zeros(MENU_SIZE, dtype=bool)
        action_allowed[list(config.neural.action_mask)] = True
    # The learner brains, to read their last choice.
    learners = {}

    def factory(index: int, rng: np.random.Generator):
        # The learner: the policy, at chaos 0 (argmax) when greedy, else sampling at temperature 1.
        if index in ids:
            brain = build_learner(spec, 0.0 if greedy else 1.0, rng)
            brain.set_masks(input_keep, action_allowed, legal=config.neural.legal_mask)
            learners[index] = brain
            return brain
        # An opponent: the config's brain.
        return create_brain(
            config.brain_name,
            config.chaos,
            rng,
            config.neural,
            config.endgame_instinct,
            config.voting_genes,
            config.block_program,
        )

    # The game, with the factory only when someone learns (None keeps the default roster brains).
    game = Game(config, 0, brain_factory=factory if spec is not None else None)
    # The running hash over the ticks, the current tick's perception bytes, and the learner's choices.
    ticks_hash = hashlib.sha256()
    tick_parts: list[bytes] = []
    actions: list[int] = []

    def on_decision(player, perception, action) -> None:
        # The tribute's id and its perception vector, in decision order.
        tick_parts.append(np.int64(player.player_id).tobytes() + perception.to_vector().astype(np.float64).tobytes())
        # The learner's menu choice.
        if player.player_id in learners:
            actions.append(int(learners[player.player_id].last_index))

    def on_tick(current: Game) -> None:
        # One hash per tick over every tribute's perception, folded into the running hash.
        ticks_hash.update(hashlib.sha256(b"".join(tick_parts)).digest())
        tick_parts.clear()

    # Register and play.
    game.decision_hooks.append(on_decision)
    game.tick_hooks.append(on_tick)
    result = game.run()
    # The record: the world, the perceptions, how it ended.
    record = {
        "players": len(game.players),
        "arena": arena_fingerprint(game),
        "perceptions": ticks_hash.hexdigest(),
        "ticks": int(result.ticks),
        "winner": None if result.winner_id is None else int(result.winner_id),
        "eliminations": [[int(e.victim_id), int(e.tick), e.weapon] for e in result.eliminations],
        "placements": [int(p.placement) for p in result.players],
        # The generator's state after the last tick: a stray extra random draw changes it even when the outcome does
        # not, which the fields above would miss.
        "rng_final": hashlib.sha256(json.dumps(game.rng.bit_generator.state, sort_keys=True).encode()).hexdigest(),
    }
    # Done.
    return record, actions


def capture_game(config_name: str, learner: str, seed: int) -> dict:
    """Everything the baseline keeps about one matrix row."""
    # The row's settings and learner.
    config = row_config(config_name, learner, seed)
    spec = learner_spec(learner)
    greedy = GREEDY.get(learner, False)
    # The world and the perceptions, through the referee with hooks.
    record, actions = play_hooked(config, spec, greedy)
    # The row's identity, in clear.
    record.update({"config": config_name, "learner": learner, "seed": seed, "greedy": greedy if spec else None})
    # The learner's trajectory and rewards, through the training episode routine; it must be the same game.
    record["trajectory"] = None
    if spec is not None:
        episode = play_rl_episode(config, None, spec, learner_ids(config.num_players, 1), seed, greedy)
        record["trajectory"] = trajectory_fingerprint(episode, 0)
        # The two plays of this row disagree only if the factory above has drifted from `play_rl_episode`.
        if [int(a) for a in episode["indices"][0]] != actions:
            raise RuntimeError(f"{row_key(config_name, learner, seed)}: the hooked game and play_rl_episode differ")
    # Done.
    return record


def capture_games(rows: list[tuple[str, str, int]], log=None) -> dict:
    """Capture every row, keyed by `row_key`; `log(message)` reports progress when given."""
    # Collect.
    games = {}
    for index, (config, learner, seed) in enumerate(rows):
        games[row_key(config, learner, seed)] = capture_game(config, learner, seed)
        if log is not None:
            log(f"  game {index + 1}/{len(rows)}: {row_key(config, learner, seed)}")
    # Done.
    return games


# -------------------------------------------------------------------------- PPO


def capture_ppo(workers: int, epochs: int = 1, plain: bool = False) -> dict:
    """One PPO run of `epochs` epochs on `workers` processes: every collected batch fingerprinted, the last epoch's
    numbers, and the policy genome after the last update.
    """
    # The trainer on the default field, with the shared settings; `plain` picks the REINFORCE trainer (no PPO update).
    if plain:
        trainer = ReinforceTrainer(SimulationConfig(), RLConfig(epochs=epochs, workers=workers, **PPO_SETTINGS))
    else:
        trainer = PPOTrainer(SimulationConfig(), PPOConfig(epochs=epochs, workers=workers, **PPO_SETTINGS))
    # Every batch the trainer collects, in order: (greedy flag, seeds, episodes). `_collect` is the one place all
    # episodes pass through, so it is wrapped here rather than copied.
    batches = []
    original = trainer._collect

    def spy(seeds, greedy, on_progress=None, record_first=False):
        # Collect as the trainer would, then keep the batch.
        episodes = original(seeds, greedy, on_progress, record_first)
        batches.append({"greedy": bool(greedy), "seeds": [int(s) for s in seeds], "episodes": episodes})
        return episodes

    # Install and train.
    trainer._collect = spy
    trainer.run()
    # The last epoch's numbers (floats as Python repr, so JSON keeps every bit).
    last = trainer.history[-1]
    metrics = {
        name: float(getattr(last, name))
        for name in (
            "policy_loss",
            "value_loss",
            "entropy",
            "train_return",
            "val_return",
            "train_survival",
            "val_survival",
            "win_rate",
            "val_win_rate",
            "kill_rate",
        )
    }
    # The record.
    return {
        "workers": workers,
        "epochs": epochs,
        "batches": [
            {
                "greedy": batch["greedy"],
                "seeds": batch["seeds"],
                "episodes": [
                    trajectory_fingerprint(episode, pid) for episode in batch["episodes"] for pid in episode["indices"]
                ],
            }
            for batch in batches
        ],
        "metrics": metrics,
        "policy_genome": digest(trainer.policy.genome()),
        "value_genome": digest(trainer.value.genome()),
    }


def ppo_captures(full: bool = True) -> dict:
    """The PPO records: one epoch on one worker, and when `full`, the same on four and on six workers, a two-epoch
    run on one worker, and three epochs on a four-worker pool (the pool reused across epochs by a changing policy).
    """
    # One worker, one epoch: the reference.
    records = {"workers_1": capture_ppo(1)}
    # The rest of the gate.
    if full:
        records["workers_4"] = capture_ppo(4)
        records["workers_6"] = capture_ppo(6)
        records["two_epochs"] = capture_ppo(1, epochs=2)
        records["three_epochs_workers_4"] = capture_ppo(4, epochs=3)
    # Done.
    return records


# --------------------------------------------------------------- the trainers


def job_fingerprint(result) -> dict | list:
    """The fingerprint of one job's result as `run_jobs` returns it, whichever trainer asked for the game."""
    # An episode from `play_rl_episode`: one trajectory fingerprint per learner (voting-mode GA, NEAT, imitation).
    if isinstance(result, dict) and "indices" in result:
        return [trajectory_fingerprint(result, pid) for pid in result["indices"]]
    # A teacher's demonstration game: the states it saw and the menu choices it made.
    if isinstance(result, tuple) and len(result) == 2:
        states, labels = result
        return {
            "count": int(len(labels)),
            "states": digest(np.asarray(states, dtype=np.float64)),
            "labels": digest(np.asarray(labels, dtype=np.int64)),
        }
    # A self-play evaluation game: (placement, kills, days) per genome, the telemetry, the recording, the loots.
    if isinstance(result, tuple) and len(result) == 4:
        return {
            "outcomes": [[int(p), int(k), float(d)] for p, k, d in result[0]],
            "loots": [int(n) for n in result[3]],
        }
    # A self-play validation game: (placement, kills, days) per learner slot.
    if isinstance(result, list):
        return [[int(p), int(k), float(d)] for p, k, d in result]
    # A job shape this script does not know.
    raise TypeError(f"no fingerprint for a job result of type {type(result).__name__}")


@contextlib.contextmanager
def recorded_jobs(module):
    """Wrap the `run_jobs` name a trainer module imported, so every batch it plays is fingerprinted in order.

    Every trainer plays its games through `run_jobs` (the one place a batch passes, as `_collect` is for PPO), so
    wrapping that name sees evaluation, validation and demonstration games alike without copying any loop. The
    original is restored on the way out, whatever happens.
    """
    # The batches seen, each the job function's name and one fingerprint per result.
    batches: list[dict] = []
    original = module.run_jobs

    def spy(function, jobs, workers, on_progress=None):
        # Play as the trainer would, then keep the batch.
        results = original(function, jobs, workers, on_progress)
        batches.append({"job": function.__name__, "results": [job_fingerprint(r) for r in results]})
        return results

    # Install, hand the list out, restore.
    module.run_jobs = spy
    try:
        yield batches
    finally:
        module.run_jobs = original


def capture_genetic(opponents: str, workers: int) -> dict:
    """A genetic run of two generations: every game played, every genome's fitness, the validation numbers and
    the champion genome. `opponents` is "voting" (each genome alone against the voting brain) or "self" (the
    population plays itself).
    """
    # The trainer on the default field.
    trainer = GeneticTrainer(
        SimulationConfig(), TrainingConfig(opponents=opponents, workers=workers, **GENETIC_SETTINGS)
    )
    # Train with every batch recorded.
    with recorded_jobs(genetic_module) as batches:
        trainer.run()
    # The record: per generation the fitness of every genome and the champion's validation numbers.
    return {
        "opponents": opponents,
        "workers": workers,
        "generations": [
            {
                "fitness": [float(score) for score in stats.scores],
                "val_score": float(stats.val_score),
                "val_win_rate": float(stats.val_win_rate),
            }
            for stats in trainer.learning_history
        ],
        "batches": batches,
        "champion_genome": digest(np.asarray(trainer.champion, dtype=float)),
    }


def capture_neat() -> dict:
    """A NEAT run of two generations: every game played, every genome's fitness, the validation numbers, and the
    champion genome with its node and connection counts.
    """
    # The trainer on the default field.
    trainer = NeatTrainer(SimulationConfig(), NeatTrainerConfig(workers=1, **NEAT_SETTINGS))
    # Train with every batch recorded.
    with recorded_jobs(neat_module) as batches:
        trainer.run()
    # The champion as a dictionary; its digest is over the sorted JSON, since it is not one array.
    champion = trainer.champion
    return {
        "generations": [
            {
                "fitness": [float(score) for score in stats.scores],
                "val_score": float(stats.val_score),
                "val_win_rate": float(stats.val_win_rate),
                "hidden_nodes": int(stats.extra["hidden_nodes"]),
                "connections": int(stats.extra["connections"]),
            }
            for stats in trainer.history
        ],
        "batches": batches,
        "champion_genome": hashlib.sha256(json.dumps(champion, sort_keys=True).encode()).hexdigest(),
        "champion_nodes": len(champion["nodes"]),
        "champion_connections": len(champion["connections"]),
        "champion_hidden": int(trainer.best.hidden_count),
        "champion_enabled": int(trainer.best.enabled_count),
    }


def capture_imitation() -> dict:
    """An imitation run of one epoch: the teacher's demonstrations (states and labels, as collected and as split),
    the loss and accuracy numbers, the validation games and the student genome.
    """
    # The trainer on the default field.
    trainer = ImitationTrainer(SimulationConfig(), ImitationConfig(workers=1, **IMITATION_SETTINGS))
    # Train with every batch recorded (the demonstration games, then the validation games).
    with recorded_jobs(imitation_module) as batches:
        trainer.run()
    # The epoch's numbers.
    stats = trainer.history[-1]
    return {
        "demonstrations": int(len(trainer.train_y) + len(trainer.val_y)),
        "train_states": digest(np.asarray(trainer.train_x, dtype=np.float64)),
        "train_labels": digest(np.asarray(trainer.train_y, dtype=np.int64)),
        "val_states": digest(np.asarray(trainer.val_x, dtype=np.float64)),
        "val_labels": digest(np.asarray(trainer.val_y, dtype=np.int64)),
        "batches": batches,
        "metrics": {
            name: float(getattr(stats, name))
            for name in ("train_loss", "val_loss", "train_accuracy", "val_accuracy", "val_survival", "val_win_rate")
        },
        "student_genome": digest(trainer.policy.genome()),
        "champion_genome": digest(np.asarray(trainer.champion, dtype=float)),
    }


def capture_checkpoint() -> dict:
    """Checkpoint restoration: a PPO trainer after one epoch is saved with `save_run` into a folder that is thrown
    away, its champion.json is read back through the loader the tournament script uses, and a seeded game is
    replayed greedily with the live champion and with the restored one; the two action sequences must match.
    """
    # One PPO epoch on one worker, the reference settings.
    trainer = PPOTrainer(SimulationConfig(), PPOConfig(epochs=1, workers=1, **PPO_SETTINGS))
    trainer.run()
    # Save the run and read the champion back, then let the folder go.
    with tempfile.TemporaryDirectory() as folder:
        restored = load_spec(save_run(trainer, "ppo", "golden", folder) / "champion.json")
    live = trainer.champion_spec()
    # The same seeded game with each policy, through the training episode routine.
    config = SimulationConfig(seed=CHECKPOINT_SEED)
    ids = learner_ids(config.num_players, 1)
    live_actions = np.asarray(play_rl_episode(config, None, live, ids, CHECKPOINT_SEED, True)["indices"][0], np.int64)
    back_actions = np.asarray(
        play_rl_episode(config, None, restored, ids, CHECKPOINT_SEED, True)["indices"][0], np.int64
    )
    # The record: both genomes, both action sequences, and whether they agree.
    return {
        "champion_genome": digest(np.asarray(live.genome, dtype=float)),
        "restored_genome": digest(np.asarray(restored.genome, dtype=float)),
        "live_actions": digest(live_actions),
        "restored_actions": digest(back_actions),
        "actions_head": [int(a) for a in live_actions[:HEAD]],
        "match": bool(np.array_equal(live_actions, back_actions)),
    }


def network_captures(full: bool = True) -> dict:
    """The trainer records by group: the smoke subset (`SMOKE_RECORDS`), or with `full` every record of
    `NETWORK_RECORDS`.
    """
    # Which records.
    wanted = NETWORK_RECORDS if full else SMOKE_RECORDS
    # PPO.
    records = {"ppo": {name: record for name, record in ppo_captures(full).items() if name in wanted["ppo"]}}
    # The plain REINFORCE trainer (added for simulator v2, RQ-056).
    if "reinforce" in wanted:
        records["reinforce"] = {"epochs_1": capture_ppo(1, plain=True)}
    # The genetic trainer: "<opponents>_workers_<n>".
    records["genetic"] = {}
    for name in wanted.get("genetic", ()):
        opponents, _, workers = name.rpartition("_workers_")
        records["genetic"][name] = capture_genetic(opponents, int(workers))
    # NEAT, imitation, the checkpoint.
    if "neat" in wanted:
        records["neat"] = {"population_8": capture_neat()}
    if "imitation" in wanted:
        records["imitation"] = {"teacher_2": capture_imitation()}
    if "checkpoint" in wanted:
        records["checkpoint"] = {"ppo_one_epoch": capture_checkpoint()}
    # Done.
    return records


# --------------------------------------------------------------------- sections


def assemble(games: dict, network: dict, header: dict | None = None) -> dict:
    """The baseline's layout from captured games and trainer records: the rows nobody learns in under
    "simulation", the learner rows under "network.games" beside the trainer records, the header when given.
    """
    # Split the rows by whether a neural policy chose any action in them.
    simulation = {key: row for key, row in games.items() if row["learner"] == "none"}
    learners = {key: row for key, row in games.items() if row["learner"] != "none"}
    # The file.
    data = {} if header is None else {"header": header}
    data["simulation"] = simulation
    data["network"] = {"games": learners, **network}
    return data


# ---------------------------------------------------------------------- compare


def diff_values(path: str, expected, actual, out: list[str], rel_tol: float = 0.0) -> None:
    """Append one line per differing leaf under `path`: dictionaries and lists are walked, everything else compared.

    With `rel_tol` above zero, two floats within that relative tolerance of each other count as equal; everything
    else (integers, strings, the hashes) is always compared exactly.
    """
    # Dictionaries: every key of either side.
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(set(expected) | set(actual)):
            if key not in expected or key not in actual:
                out.append(
                    f"{path}.{key}: expected {expected.get(key, '<missing>')!r}, got {actual.get(key, '<missing>')!r}"
                )
            else:
                diff_values(f"{path}.{key}", expected[key], actual[key], out, rel_tol)
        return
    # Lists of the same length: element by element; different lengths are one finding.
    if isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (e, a) in enumerate(zip(expected, actual, strict=True)):
            diff_values(f"{path}[{index}]", e, a, out, rel_tol)
        return
    # Two floats within the tolerance, when one is allowed. shortcut: only clear floats can be tolerant, the hashes
    # stay exact because the arrays behind them are not stored; upgrade when a second capture machine exists.
    if rel_tol > 0 and isinstance(expected, float) and isinstance(actual, float):
        if math.isclose(expected, actual, rel_tol=rel_tol):
            return
    # Leaves (and lists of different lengths): exact equality, floats included.
    if expected != actual:
        out.append(f"{path}: expected {expected!r}, got {actual!r}")


def compare(baseline: dict, fresh: dict, tolerant: bool | None = None) -> list[str]:
    """Every differing field between two captures' `simulation` and `network` sections, as readable lines that
    begin with the section; empty when equal. Rows and records only one side has are skipped, so a subset compares
    against the full file. `tolerant` (default: HG_GOLDEN_NETWORK_TOLERANT=1) compares the network section's clear
    floats with `NETWORK_TOLERANCE`; the simulation section is always exact.
    """
    # The switch.
    if tolerant is None:
        tolerant = os.environ.get("HG_GOLDEN_NETWORK_TOLERANT") == "1"
    # Findings.
    out: list[str] = []
    # Simulation: each row names its config, learner and seed in its key; always exact.
    before, after = baseline.get("simulation", {}), fresh.get("simulation", {})
    for key in sorted(set(before) & set(after)):
        diff_values(f"simulation[{key}]", before[key], after[key], out)
    # Network: a group (games, ppo, genetic, ...) of records present in both.
    before, after = baseline.get("network", {}), fresh.get("network", {})
    for group in sorted(set(before) & set(after)):
        for key in sorted(set(before[group]) & set(after[group])):
            diff_values(
                f"network.{group}[{key}]",
                before[group][key],
                after[group][key],
                out,
                NETWORK_TOLERANCE if tolerant else 0.0,
            )
    # Done.
    return out


def round_trip(data: dict) -> dict:
    """The data as it reads back from JSON (tuples become lists), so a fresh capture compares like a loaded one."""
    # Dump and load.
    return json.loads(json.dumps(data))


# ---------------------------------------------------------------------- capture


def header(date: str) -> dict:
    """What the baseline was captured from: the commit, the date given, the versions, the policies, the matrix."""
    # The commit, read from git (never written); "unknown" outside a checkout.
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        commit = "unknown"
    # The record.
    return {
        "commit": commit,
        "date": date,
        "python": platform.python_version(),
        "numpy": np.__version__,
        "platform": platform.platform(),
        "xavier_seed": XAVIER_SEED,
        "xavier_genome": digest(xavier_policy()),
        "champions": {name: {"file": CHAMPIONS[name], "genome": digest(load_champion(name)[0])} for name in CHAMPIONS},
        "matrix": [list(row) for row in matrix_rows()],
        "smoke": [list(row) for row in smoke_rows()],
        "network_records": {group: list(names) for group, names in NETWORK_RECORDS.items()},
        "smoke_records": {group: list(names) for group, names in SMOKE_RECORDS.items()},
        "ppo": PPO_SETTINGS,
        "genetic": GENETIC_SETTINGS,
        "neat": NEAT_SETTINGS,
        "imitation": IMITATION_SETTINGS,
        "checkpoint_seed": CHECKPOINT_SEED,
    }


def capture(date: str, log=print) -> dict:
    """The whole baseline: header, every matrix game in its section, every trainer record."""
    # The clock.
    started = time.time()
    # Games.
    log(f"capturing {len(matrix_rows())} games")
    games = capture_games(matrix_rows(), log)
    # The trainers.
    log("capturing the trainers: PPO (1, 4 and 6 workers; two and three epochs), genetic, NEAT, imitation, checkpoint")
    network = network_captures(full=True)
    # The file.
    data = assemble(games, network, header(date))
    data["header"]["capture_seconds"] = round(time.time() - started, 1)
    log(f"captured in {data['header']['capture_seconds']} s")
    return data


def main(argv: list[str] | None = None) -> int:
    """Capture to `--out`, or with `--check` recapture and print every field that differs from the file."""
    # The arguments.
    parser = argparse.ArgumentParser(description="Capture or check the golden baseline of seeded games.")
    parser.add_argument("--out", default=str(GOLDEN_DIR / "baseline.json"), help="where to write the baseline")
    parser.add_argument("--date", default="unknown", help="the capture date written into the header (no clock reads)")
    parser.add_argument("--check", metavar="FILE", help="recapture and diff against this baseline instead of writing")
    args = parser.parse_args(argv)
    # Check mode: recapture, compare, report.
    if args.check:
        baseline = json.loads(Path(args.check).read_text())
        fresh = round_trip(capture(args.date))
        findings = compare(baseline, fresh)
        for line in findings:
            print(line)
        print(f"{len(findings)} differing fields against {args.check}")
        return 1 if findings else 0
    # Capture mode: write the file.
    data = capture(args.date)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(data, indent=1))
    print(f"wrote {args.out} ({Path(args.out).stat().st_size / 1024:.0f} KB)")
    return 0


# Run as a script.
if __name__ == "__main__":
    sys.exit(main())
