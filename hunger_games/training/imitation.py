"""training/imitation.py - pretraining a network by copying the voting brain.

A fresh network chooses actions at random, so it usually dies of thirst on
day three before any reward or fitness signal can teach it otherwise.
Imitation learning (also called behaviour cloning) fixes that: play games
with a competent teacher (the voting brain), record every (perception,
action) pair, and train the network to predict the teacher's action. That
is ordinary supervised learning with a cross-entropy loss and Adam, using
the MLP's backpropagation. The result is a network with working instincts
that the genetic or policy-gradient trainer can then improve from (a "warm
start").

Every epoch logs training and validation loss and accuracy, and plays a
greedy validation game so survival, win rate, behaviour telemetry and a
showcase recording are available exactly as for the other trainers.
"""

# Parallel demonstration collection.
# JSON for saving.
import json

# Timing.
import time

# Type hints.
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor

# Settings and stats.
from dataclasses import asdict, dataclass, field

# Paths.
from pathlib import Path

# numpy for the data and maths.
import numpy as np

# Brains.
from hunger_games.brain import Brain, create_brain

# The optimiser.
from hunger_games.brain.mlp import Adam

# The student network and the menu.
from hunger_games.brain.neural import MENU_SIZE, NeuralBrain, softmax

# Settings.
from hunger_games.config import SimulationConfig

# The game.
from hunger_games.game import Game

# The perception vector size.
# Recordings for the training feed.
from hunger_games.recorder import Recording

# Custom setups.
from hunger_games.scenario import Scenario

# Shared training pieces.
from hunger_games.training.common import (
    Curriculum,
    EventLog,
    IterationStats,
    LearnerSpec,
    count_confirmations,
    learner_ids,
    memory_mb,
    validation_seeds,
)

# Greedy validation games reuse the RL episode player.
from hunger_games.training.reinforce import play_rl_episode


@dataclass
class ImitationConfig:
    """Every knob of the imitation learner."""

    # Which brain to copy.
    teacher: str = "voting"
    # The chaos dial while the teacher demonstrates: 0 makes it pick its favourite action every time,
    # which gives clean labels (a teacher that sometimes acts at random is hard to copy).
    teacher_chaos: float = 0.0
    # How many teacher games to record for demonstrations (12 games give about 40,000 decisions).
    demonstration_games: int = 12
    # Passes over the demonstration data.
    epochs: int = 30
    # Samples per gradient step.
    batch_size: int = 256
    # Adam step size.
    learning_rate: float = 1e-3
    # Fraction of the demonstrations held out to measure validation loss and accuracy.
    validation_fraction: float = 0.2
    # Greedy games the student plays per epoch on fixed seeds (survival, win rate, telemetry, showcase). Six since
    # 0.10.0, the same as the other trainers, so the champion is chosen on more than one game.
    validation_games: int = 6
    # The first validation seed (validation game i uses this + i when the seeds are fixed).
    validation_seed: int = 90000
    # Whether every epoch plays a fresh block of validation seeds (see `validation_seeds` in training/common.py).
    # On since 0.11.0: experiment 5's baseline overfitted the fixed seeds, passing windows that fresh seeds failed.
    rotate_validation: bool = True
    # The teacher's eight voting genes when the teacher is the voting brain (None = the hand-tuned voter). This is
    # a training setting, not the opponents' `voting_genes` of the game config, so a demonstration recorded on a
    # lesson whose opponents are passive or aggressive voters still copies the teacher the user chose.
    teacher_genes: tuple[float, ...] | None = None
    # Tributes driven by the student in validation games (the rest use the config's brain); one since 0.10.0.
    learners_per_game: int = 1
    # CPU cores for collecting demonstrations and validation games.
    workers: int = 1
    # The trainer's own seed (data shuffling, network init).
    seed: int | None = None
    # Whether to record the validation game for the dashboard's training feed.
    record_showcase: bool = True
    # Learn only from tributes that placed this well or better in their demonstration game (0 = everyone).
    winners_top: int = 0


@dataclass
class ImitationStats:
    """What happened in one epoch."""

    # Which epoch (0 first).
    epoch: int
    # Mean cross-entropy on the training demonstrations.
    train_loss: float
    # Mean cross-entropy on the held-out demonstrations.
    val_loss: float
    # Fraction of training demonstrations the student gets right.
    train_accuracy: float
    # Fraction of held-out demonstrations the student gets right.
    val_accuracy: float
    # Mean ticks the student survived in the validation games.
    val_survival: float
    # Fraction of validation games the student won.
    val_win_rate: float
    # Seconds this epoch took.
    seconds: float
    # Seconds since training started.
    cumulative_seconds: float
    # The student's genome after this epoch (a copy).
    genome: np.ndarray = field(repr=False, default=None)  # type: ignore[assignment]
    # Behaviour telemetry from the validation games.
    telemetry: dict = field(default_factory=dict, repr=False)
    # A recording of one validation game.
    showcase: Recording | None = field(default=None, repr=False)

    def to_row(self) -> dict:
        """A JSON-friendly dictionary without the big arrays."""
        # Everything but the arrays.
        return {k: v for k, v in self.__dict__.items() if k not in ("genome", "telemetry", "showcase")}


def collect_demonstration_game(
    config: SimulationConfig,
    scenario: Scenario | None,
    teacher: str,
    seed: int,
    teacher_chaos: float = 0.0,
    winners_top: int = 0,
    teacher_genes: tuple[float, ...] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Play one game with the teacher brain and return every (perception vector, menu index) pair,
    optionally keeping only the decisions of tributes that placed in the top `winners_top`.

    `teacher_genes` are the voting teacher's genes (None = the hand-tuned voter); they replace the game config's
    `voting_genes`, which belong to the opponents, so a lesson's passive or aggressive voters never become the teacher.
    """
    # A config copy with this game's seed and the teacher's chaos.
    game_config = SimulationConfig(**{**config.to_dict_raw(), "seed": seed, "chaos": teacher_chaos})

    # Every tribute is the teacher, built with the training settings' genes rather than the opponents' genes.
    def factory(index: int, rng: np.random.Generator) -> Brain:
        # The same factory the arena uses, with one argument swapped: the voting genes come from the training
        # settings (`teacher_genes`), not from `game_config.voting_genes`, which a lesson sets for its opponents.
        return create_brain(
            # The teacher's kind ("voting", "neural", ...).
            teacher,
            # The teacher's chaos (the game config copy already carries `teacher_chaos`).
            game_config.chaos,
            # The game's random generator.
            rng,
            # The neural architecture, used only for a neural teacher.
            game_config.neural,
            # The endgame instinct switch.
            game_config.endgame_instinct,
            # The voting genes: the training setting, None meaning the hand-tuned voter.
            teacher_genes,
            # The block program, used only for a block-brain teacher.
            game_config.block_program,
        )

    # The game.
    game = Game(game_config, 0, brain_factory=factory, scenario=scenario)
    # The samples, with who made each decision.
    vectors: list[np.ndarray] = []
    labels: list[int] = []
    owners: list[int] = []

    # Record each decision.
    def on_decision(player, perception, action) -> None:
        vectors.append(perception.to_vector())
        labels.append(NeuralBrain.action_to_menu_index(action))
        owners.append(player.player_id)

    # Hook and play.
    game.decision_hooks.append(on_decision)
    result = game.run()
    # Arrays.
    x = np.asarray(vectors, dtype=float)
    y = np.asarray(labels, dtype=int)
    # Keep only the winners' decisions if asked ("show it a few winning games").
    if winners_top > 0:
        keep_ids = {row.player_id for row in result.players if 0 < row.placement <= winners_top}
        mask = np.asarray([pid in keep_ids for pid in owners], dtype=bool)
        x, y = x[mask], y[mask]
    return x, y


def _demo_job(args: tuple) -> tuple[np.ndarray, np.ndarray]:
    """Unpack a job tuple for the process pool."""
    # Forward.
    return collect_demonstration_game(*args)


def _validation_job(args: tuple) -> dict:
    """Unpack a validation job tuple for the process pool."""
    # Forward.
    return play_rl_episode(*args)


class ImitationTrainer:
    """Trains a NeuralBrain to copy a teacher brain's decisions."""

    def __init__(
        self,
        config: SimulationConfig,
        imitation: ImitationConfig,
        scenario: Scenario | None = None,
        initial_genome: np.ndarray | None = None,
        curriculum: Curriculum | None = None,
    ) -> None:
        """Create the student (fresh, or from a genome) and an empty history."""
        # Settings.
        self.config = config
        # Learner settings.
        self.imitation = imitation
        # A curriculum only changes the validation games' roster size here.
        self.curriculum = curriculum
        # Events and the unified history.
        self.events = EventLog()
        self.learning_history: list[IterationStats] = []
        self.best_mean_score = -np.inf
        # Optional custom setup.
        self.scenario = scenario
        # The trainer's own randomness.
        self.rng = np.random.default_rng(imitation.seed)
        # The student network.
        self.policy = NeuralBrain(chaos=0.0, config=config.neural, rng=self.rng).network
        # A warm start.
        if initial_genome is not None:
            self.policy.set_genome(np.asarray(initial_genome, dtype=float))
        # The optimiser.
        self.optimizer = Adam(self.policy, imitation.learning_rate)
        # Demonstrations, filled by collect().
        self.train_x: np.ndarray | None = None
        self.train_y: np.ndarray | None = None
        self.val_x: np.ndarray | None = None
        self.val_y: np.ndarray | None = None
        # History.
        self.history: list[ImitationStats] = []
        # Epoch counter.
        self.epoch = 0
        # Stop flag.
        self._stop = False
        # Start time.
        self._started: float | None = None
        # The genome with the best validation loss so far.
        self.best_genome: np.ndarray | None = None
        # Its validation loss.
        self.best_val_loss = np.inf

    @property
    def settings(self):
        """The trainer's own settings dataclass."""
        # The imitation settings.
        return self.imitation

    def _learner_ids(self) -> list[int]:
        """Which tribute slots the student drives in validation games (spread across the roster)."""
        # Shared rule.
        return learner_ids(self.config.num_players, self.imitation.learners_per_game)

    def learner_spec(self) -> LearnerSpec:
        """The current student as a learner spec."""
        # Neural.
        return LearnerSpec("neural", self.policy.genome().copy(), self.config.neural)

    def champion_spec(self) -> LearnerSpec:
        """The best student so far."""
        # Neural.
        return LearnerSpec("neural", np.asarray(self.champion, dtype=float), self.config.neural)

    def step(self, on_progress: Callable[[int, int], None] | None = None) -> IterationStats:
        """One epoch in the shared shape."""
        # Run and hand back the unified record.
        self.step_epoch(on_progress)
        return self.learning_history[-1]

    # ---------------------------------------------------------- data

    def collect(self, on_progress: Callable[[int, int], None] | None = None) -> int:
        """Play the teacher games and split the demonstrations into training and validation sets."""
        # Seeds.
        seeds = [int(self.rng.integers(2**31 - 1)) for _ in range(self.imitation.demonstration_games)]
        # Jobs.
        jobs = [
            (
                self.config,
                self.scenario,
                self.imitation.teacher,
                seed,
                self.imitation.teacher_chaos,
                self.imitation.winners_top,
                # The teacher's own genes (None = the hand-tuned voter), not the opponents' genes.
                self.imitation.teacher_genes,
            )
            for seed in seeds
        ]
        # Results.
        results = []
        # Parallel or sequential.
        if self.imitation.workers > 1 and len(jobs) > 1:
            with ProcessPoolExecutor(max_workers=self.imitation.workers) as pool:
                for index, result in enumerate(pool.map(_demo_job, jobs)):
                    results.append(result)
                    if on_progress is not None:
                        on_progress(index + 1, len(jobs))
        else:
            for index, job in enumerate(jobs):
                results.append(_demo_job(job))
                if on_progress is not None:
                    on_progress(index + 1, len(jobs))
        # Stack.
        x = np.concatenate([r[0] for r in results])
        y = np.concatenate([r[1] for r in results])
        # Shuffle.
        order = self.rng.permutation(len(x))
        x, y = x[order], y[order]
        # Split.
        split = int(len(x) * (1.0 - self.imitation.validation_fraction))
        self.train_x, self.train_y = x[:split], y[:split]
        self.val_x, self.val_y = x[split:], y[split:]
        # Say so.
        self.events.add(
            "info", f"collected {len(x)} demonstrations from {self.imitation.demonstration_games} teacher games"
        )
        # How many samples.
        return len(x)

    # ------------------------------------------------------- learning

    def _loss_and_accuracy(self, x: np.ndarray, y: np.ndarray) -> tuple[float, float]:
        """Mean cross-entropy and accuracy of the student on a set."""
        # Empty.
        if len(x) == 0:
            return 0.0, 0.0
        # Probabilities.
        probabilities = softmax(self.policy.forward(x))
        # Cross-entropy of the right answers.
        loss = float(-np.log(probabilities[np.arange(len(y)), y] + 1e-12).mean())
        # Accuracy.
        accuracy = float((probabilities.argmax(axis=1) == y).mean())
        # Done.
        return loss, accuracy

    def step_epoch(self, on_progress: Callable[[int, int], None] | None = None) -> ImitationStats:
        """One pass over the demonstrations, then validation."""
        # Collect on the first epoch.
        if self.train_x is None:
            self.collect(on_progress)
        # Clocks.
        if self._started is None:
            self._started = time.time()
        started = time.time()
        # A fresh shuffle each epoch.
        order = self.rng.permutation(len(self.train_x))
        # Mini-batches.
        for start in range(0, len(order), self.imitation.batch_size):
            batch = order[start : start + self.imitation.batch_size]
            x, y = self.train_x[batch], self.train_y[batch]
            # Forward with cache.
            logits, cache = self.policy.forward_cached(x)
            probabilities = softmax(logits)
            # Gradient of the mean cross-entropy with respect to the logits: (p - onehot) / batch.
            grad = probabilities.copy()
            grad[np.arange(len(y)), y] -= 1.0
            grad /= len(y)
            # Backprop and step.
            self.optimizer.step(self.policy.backward(cache, grad))
        # Scores.
        train_loss, train_accuracy = self._loss_and_accuracy(self.train_x, self.train_y)
        val_loss, val_accuracy = self._loss_and_accuracy(self.val_x, self.val_y)
        # Track the best student by validation loss.
        if val_loss < self.best_val_loss or self.best_genome is None:
            self.best_val_loss = val_loss
            self.best_genome = self.policy.genome().copy()
        # Greedy validation games.
        val_survival, val_win_rate, telemetry, showcase, val_returns = self._validate()
        # Stats.
        stats = ImitationStats(
            epoch=self.epoch,
            train_loss=train_loss,
            val_loss=val_loss,
            train_accuracy=train_accuracy,
            val_accuracy=val_accuracy,
            val_survival=val_survival,
            val_win_rate=val_win_rate,
            seconds=time.time() - started,
            cumulative_seconds=time.time() - self._started,
            genome=self.policy.genome().copy(),
            telemetry=telemetry,
            showcase=showcase,
        )
        # Record.
        self.history.append(stats)
        self.epoch += 1
        # The unified record (scores are the validation returns; entropy is the student's on the held-out set).
        probabilities = (
            softmax(self.policy.forward(self.val_x)) if len(self.val_x) else np.ones((1, MENU_SIZE)) / MENU_SIZE
        )
        student_entropy = float(-(probabilities * np.log(probabilities + 1e-12)).sum(axis=1).mean())
        record = IterationStats(
            iteration=stats.epoch,
            scores=list(val_returns),
            mean_score=float(np.mean(val_returns)) if val_returns else 0.0,
            best_score=float(max(val_returns)) if val_returns else 0.0,
            entropy=student_entropy,
            mean_length=val_survival,
            win_rate=val_win_rate,
            val_score=float(np.mean(val_returns)) if val_returns else 0.0,
            val_win_rate=val_win_rate,
            seconds=stats.seconds,
            cumulative_seconds=stats.cumulative_seconds,
            stage=0,
            opponents=self.config.num_players - 1,
            memory_mb=memory_mb(),
            extra={
                "train_loss": train_loss,
                "val_loss": val_loss,
                "train_accuracy": train_accuracy,
                "val_accuracy": val_accuracy,
            },
            learner=stats.genome,
            telemetry=telemetry,
            showcase=showcase,
        )
        self.learning_history.append(record)
        self.events.add(
            "rollout",
            f"epoch {stats.epoch}: accuracy {val_accuracy:.0%}, loss {val_loss:.3f}, validation score {record.val_score:.2f}",
        )
        if record.mean_score > self.best_mean_score:
            self.best_mean_score = record.mean_score
            self.events.add("record", f"new best validation score {record.mean_score:.2f}")
        # Done.
        return stats

    def play_confirmation(self, games: int, seed: int, metric: str = "win_rate") -> float:
        """How many of `games` fresh games (seeds `seed` onward) the student, played greedily, counted on `metric`."""
        # The student on new seeds, as the validation games are played.
        genome = self.policy.genome()
        learners = self._learner_ids()
        jobs = [(self.config, self.scenario, genome, learners, seed + i, True, False) for i in range(games)]
        if self.imitation.workers > 1 and len(jobs) > 1:
            with ProcessPoolExecutor(max_workers=self.imitation.workers) as pool:
                episodes = list(pool.map(_validation_job, jobs))
        else:
            episodes = [_validation_job(job) for job in jobs]
        return count_confirmations(episodes, metric, self.config.ticks_per_game)

    def _validate(self) -> tuple[float, float, dict, Recording | None, list[float]]:
        """Play the student greedily on this epoch's validation seeds (fixed, or a fresh block when rotating)."""
        # None asked for.
        if self.imitation.validation_games <= 0:
            return 0.0, 0.0, {}, None, []
        # This epoch's seeds, through the shared helper so every trainer rotates the same way.
        seeds = validation_seeds(
            self.imitation.validation_seed,
            self.imitation.validation_games,
            self.epoch,
            self.imitation.rotate_validation,
        )
        # Jobs (the first records the showcase).
        genome = self.policy.genome()
        learners = self._learner_ids()
        jobs = [
            (
                self.config,
                self.scenario,
                genome,
                learners,
                # This game's seed from the block computed above.
                seed,
                True,
                i == 0 and self.imitation.record_showcase,
            )
            # Game i plays the i-th seed of the block.
            for i, seed in enumerate(seeds)
        ]
        # Play.
        if self.imitation.workers > 1 and len(jobs) > 1:
            with ProcessPoolExecutor(max_workers=self.imitation.workers) as pool:
                episodes = list(pool.map(_validation_job, jobs))
        else:
            episodes = [_validation_job(job) for job in jobs]
        # Outcomes.
        outcomes = [o for episode in episodes for o in episode["outcomes"].values()]
        survival = float(np.mean([o["survival"] for o in outcomes])) if outcomes else 0.0
        # Game-level: a validation game is won when any student copy was the victor.
        win_rate = float(np.mean([episode.get("learner_won", False) for episode in episodes])) if episodes else 0.0
        # Telemetry merged.
        from hunger_games.research.telemetry import BehaviorTelemetry

        telemetry = BehaviorTelemetry.merge([episode["telemetry"] for episode in episodes])
        # Done.
        return survival, win_rate, telemetry, episodes[0].get("recording"), [o["return"] for o in outcomes]

    def run(
        self,
        on_epoch: Callable[[ImitationStats], None] | None = None,
        on_progress: Callable[[int, int], None] | None = None,
    ) -> list[ImitationStats]:
        """Run every epoch (or until `stop()`)."""
        # Reset.
        self._stop = False
        # Loop.
        while self.epoch < self.imitation.epochs and not self._stop:
            stats = self.step_epoch(on_progress)
            if on_epoch is not None:
                on_epoch(stats)
        # History.
        return self.history

    def stop(self) -> None:
        """Ask a running `run()` to finish after the current epoch."""
        # Flag.
        self._stop = True

    # ------------------------------------------------------------ outputs

    @property
    def champion(self) -> np.ndarray | None:
        """The student with the best validation loss so far (the current one if none validated)."""
        # Best, or current.
        return self.best_genome if self.best_genome is not None else self.policy.genome()

    def champion_brain(self, chaos: float = 0.0) -> NeuralBrain:
        """A NeuralBrain loaded with the champion."""
        # Build.
        brain = NeuralBrain(chaos=chaos, config=self.config.neural, rng=self.rng)
        brain.set_genome(self.champion)
        return brain

    def save_policy(self, path: str | Path) -> None:
        """Write the champion in the same JSON shape as the other trainers' champion files."""
        # Data.
        data = {
            "brain_name": "neural",
            "neural": asdict(self.config.neural),
            "genome": self.champion.tolist(),
            "fitness": float(-self.best_val_loss) if np.isfinite(self.best_val_loss) else 0.0,
            "epochs": len(self.history),
            "method": "imitation",
            "teacher": self.imitation.teacher,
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
