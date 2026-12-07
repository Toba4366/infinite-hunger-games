"""capture_golden.py - the golden baseline: fingerprints of seeded games that every later change must reproduce.

The project promises that an optimisation changes nothing a tribute can notice: the same seed must give the same
arena, the same perceptions, the same decisions, the same rewards and the same victor, bit for bit. This script
makes that promise testable. It plays a fixed matrix of seeded games (the default field, the curriculum's lessons,
other arena shapes and sizes, chaos off, a field of block brains; everyone the voting brain, or one neural learner
with a seeded random policy or a champion from a finished experiment) and writes, per game, SHA-256 fingerprints
of the terrain, the water and grass distance and direction fields, every tribute's perception vector tick by tick,
the learner's action and reward sequences and action masks, plus the elimination order, the winner, the tick count
and the placings in clear. It also runs one PPO epoch (and the same epoch on four workers, and a second epoch) and
fingerprints the collected episodes, the validation numbers and the policy after the update.

    python experiments/capture_golden.py --out tests/golden/baseline.json --date 2026-12-06   # capture
    python experiments/capture_golden.py --check tests/golden/baseline.json                   # recapture and diff

`tests/test_golden.py` replays a subset of the matrix on every test run and the whole of it when HG_GOLDEN_FULL=1.
"""

# Command-line parsing.
import argparse

# The fingerprints are SHA-256 digests of raw array bytes.
import hashlib

# The baseline is a JSON file.
import json

# Platform and interpreter details for the header.
import platform

# Reading the commit hash.
import subprocess

# The repo root on the path, so the script runs from anywhere.
import sys

# Timing the capture.
import time

# Paths.
from pathlib import Path

# numpy for the arrays and the seeded policy.
import numpy as np

# The package lives one folder up.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# The brains: the registry builds opponents, the neural brain is the learner, the learner spec rebuilds it.
from hunger_games.brain import create_brain  # noqa: E402
from hunger_games.brain.neural import MENU_SIZE, NeuralBrain  # noqa: E402

# Settings.
from hunger_games.config import ArenaShape, NeuralConfig, SimulationConfig  # noqa: E402

# The referee for one game.
from hunger_games.game import Game  # noqa: E402

# The perception vector size, for the lesson's input mask.
from hunger_games.perception import VECTOR_SIZE  # noqa: E402

# The curriculum's lessons and the shared learner machinery.
from hunger_games.training.common import (  # noqa: E402
    CurriculumConfig,
    LearnerSpec,
    build_learner,
    learner_ids,
    stage_config,
)

# PPO, the trainer whose epochs are fingerprinted.
from hunger_games.training.ppo import PPOConfig, PPOTrainer  # noqa: E402

# The training episode routine: the learner's trajectory, rewards and masks.
from hunger_games.training.reinforce import play_rl_episode  # noqa: E402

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
# The lessons used as configs: the combat curriculum's stages by name, and the masked curriculum's survive stage.
COMBAT_LESSONS = {stage.name: stage for stage in CurriculumConfig.lessons(combat=True).stages}
MASKED_LESSONS = {stage.name: stage for stage in CurriculumConfig.lessons(masked=True, combat=True).stages}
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
}
# The PPO settings every PPO capture shares: one epoch of four episodes, two validation games, seed 16, no showcase.
PPO_SETTINGS = {"episodes_per_epoch": 4, "validation_games": 2, "record_showcase": False, "seed": 16}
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
    policy, and (on the default field and the masked lesson) the champions; about two dozen games.
    """
    # Collect.
    rows = []
    # Each config's first seed.
    for config, (seeds, learners) in MATRIX.items():
        # The field alone and the random policy, where the config has them.
        rows.extend((config, learner, seeds[0]) for learner in ("none", "xavier") if learner in learners)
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


def capture_ppo(workers: int, epochs: int = 1) -> dict:
    """One PPO run of `epochs` epochs on `workers` processes: every collected batch fingerprinted, the last epoch's
    numbers, and the policy genome after the last update.
    """
    # The trainer on the default field, with the shared settings.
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
    """The PPO records: one epoch on one worker, and when `full`, the same on four workers and a two-epoch run."""
    # One worker, one epoch: the reference.
    records = {"workers_1": capture_ppo(1)}
    # The rest of the gate.
    if full:
        records["workers_4"] = capture_ppo(4)
        records["two_epochs"] = capture_ppo(1, epochs=2)
    # Done.
    return records


# ---------------------------------------------------------------------- compare


def diff_values(path: str, expected, actual, out: list[str]) -> None:
    """Append one line per differing leaf under `path`: dictionaries and lists are walked, everything else compared."""
    # Dictionaries: every key of either side.
    if isinstance(expected, dict) and isinstance(actual, dict):
        for key in sorted(set(expected) | set(actual)):
            if key not in expected or key not in actual:
                out.append(
                    f"{path}.{key}: expected {expected.get(key, '<missing>')!r}, got {actual.get(key, '<missing>')!r}"
                )
            else:
                diff_values(f"{path}.{key}", expected[key], actual[key], out)
        return
    # Lists of the same length: element by element; different lengths are one finding.
    if isinstance(expected, list) and isinstance(actual, list) and len(expected) == len(actual):
        for index, (e, a) in enumerate(zip(expected, actual, strict=True)):
            diff_values(f"{path}[{index}]", e, a, out)
        return
    # Leaves (and lists of different lengths): exact equality, floats included.
    if expected != actual:
        out.append(f"{path}: expected {expected!r}, got {actual!r}")


def compare(baseline: dict, fresh: dict) -> list[str]:
    """Every differing field between two captures' `games` and `ppo` sections, as readable lines; empty when equal."""
    # Findings.
    out: list[str] = []
    # Games: each row names its config, learner and seed in its key.
    for key in sorted(set(baseline.get("games", {})) | set(fresh.get("games", {}))):
        if key in baseline["games"] and key in fresh["games"]:
            diff_values(f"games[{key}]", baseline["games"][key], fresh["games"][key], out)
    # PPO records present in both.
    for key in sorted(set(baseline.get("ppo", {})) & set(fresh.get("ppo", {}))):
        diff_values(f"ppo[{key}]", baseline["ppo"][key], fresh["ppo"][key], out)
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
        "ppo": PPO_SETTINGS,
    }


def capture(date: str, log=print) -> dict:
    """The whole baseline: header, every matrix game, the PPO records."""
    # The clock.
    started = time.time()
    # Games.
    log(f"capturing {len(matrix_rows())} games")
    games = capture_games(matrix_rows(), log)
    # PPO.
    log("capturing PPO: one epoch on 1 worker, the same on 4 workers, two epochs on 1 worker")
    ppo = ppo_captures(full=True)
    # The file.
    data = {"header": header(date), "games": games, "ppo": ppo}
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
