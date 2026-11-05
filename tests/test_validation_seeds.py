"""Tests for the rotating validation seeds of every trainer and the imitation teacher's genes (0.11.0)."""

import numpy as np

from hunger_games.config import NeuralConfig, SimulationConfig
from hunger_games.training import (
    ImitationConfig,
    NeatTrainerConfig,
    RLConfig,
    TrainingConfig,
    genetic,
    imitation,
    neat,
    reinforce,
)
from hunger_games.training.common import validation_seeds

# A cheap arena: a small map, one day, a tiny network.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))
# The first validation seed the trainers default to.
BASE = 90000


def test_validation_seeds_are_fixed_or_a_fresh_block_per_iteration():
    """Not rotating gives base + i every iteration; rotating gives a different block each iteration."""
    # Fixed: the same six seeds at iteration 0 and at iteration 7.
    assert validation_seeds(BASE, 6, 0, False) == [BASE + i for i in range(6)]
    assert validation_seeds(BASE, 6, 7, False) == [BASE + i for i in range(6)]
    # Rotating: six seeds per iteration, and iterations 0 and 1 share none of them.
    first, second = validation_seeds(BASE, 6, 0, True), validation_seeds(BASE, 6, 1, True)
    assert len(first) == 6 and len(second) == 6 and first != second and not set(first) & set(second)
    # No games, no seeds, either way.
    assert validation_seeds(BASE, 0, 3, True) == [] and validation_seeds(BASE, 0, 3, False) == []


def test_rotated_seeds_never_meet_the_retention_or_confirmation_ranges():
    """Up to 20,000 iterations of up to 10 games stay clear of the retention panel and the confirmation batches."""
    # The retention panel replays seeds base + 1000 onward (100 games at most).
    retention = range(BASE + 1000, BASE + 1000 + 100)
    # The confirmation batches start at base + 100_000 and step by up to 10_000 per batch (ten learners).
    confirmation = range(BASE + 100_000, BASE + 100_000 + 200 * 10_000)
    # Every block is contiguous and later blocks sit above earlier ones, so the lowest and highest seeds bound them all.
    for games in range(1, 11):
        lowest = validation_seeds(BASE, games, 0, True)[0]
        highest = validation_seeds(BASE, games, 20_000, True)[-1]
        # The whole rotated range lies above both reserved ranges.
        assert lowest > retention[-1] and lowest > confirmation[-1]
        assert highest > lowest
    # And the fixed seeds sit below them, as before.
    assert max(validation_seeds(BASE, 10, 0, False)) < retention[0]


def _record_seeds(monkeypatch, module, name: str) -> list[int]:
    """Wrap a module's job function so the seed of every greedy game it plays is kept."""
    # The seeds seen.
    seen: list[int] = []
    # The real function.
    original = getattr(module, name)

    def recorder(args: tuple):
        # Every job tuple is (config, scenario, learner, learners, seed, greedy, record).
        if args[5]:
            seen.append(args[4])
        return original(args)

    # Swap it in for the test.
    monkeypatch.setattr(module, name, recorder)
    return seen


def _validation_rounds(trainer, validate, counter: str) -> tuple[list[int], list[int]]:
    """Play two consecutive iterations' validation games and return their seeds."""
    # The trainer's own record of its seeds (shared between two trainers, so start it empty).
    seen = trainer.seen
    seen.clear()
    # Iteration 0.
    setattr(trainer, counter, 0)
    validate()
    first = list(seen)
    seen.clear()
    # Iteration 1.
    setattr(trainer, counter, 1)
    validate()
    return first, list(seen)


def test_every_trainer_rotates_its_validation_seeds_only_when_asked(monkeypatch):
    """Consecutive iterations play different seeds when rotating and the same seeds when not, for all four trainers."""
    # One validation game per iteration keeps this cheap.
    for rotate in (True, False):
        # Settings with the switch.
        rl = RLConfig(epochs=2, episodes_per_epoch=1, validation_games=1, rotate_validation=rotate)
        ga = TrainingConfig(population_size=2, generations=1, validation_games=1, rotate_validation=rotate)
        ne = NeatTrainerConfig(population_size=2, generations=1, validation_games=1, rotate_validation=rotate)
        im = ImitationConfig(demonstration_games=1, epochs=2, validation_games=1, rotate_validation=rotate)
        # The trainers, each with a recorder on the function that plays its validation games.
        policy = reinforce.ReinforceTrainer(TINY, rl)
        policy.seen = _record_seeds(monkeypatch, reinforce, "_run_episode_job")
        population = genetic.GeneticTrainer(TINY, ga)
        population.seen = policy.seen
        topology = neat.NeatTrainer(TINY, ne)
        topology.seen = _record_seeds(monkeypatch, neat, "_neat_job")
        student = imitation.ImitationTrainer(TINY, im)
        student.seen = _record_seeds(monkeypatch, imitation, "_validation_job")
        # REINFORCE validates inside its epoch step, the others expose a validate method.
        rounds = [
            _validation_rounds(policy, policy.step_epoch, "epoch"),
            _validation_rounds(
                population, lambda: population.validate_with_wins(population.population[0]), "generation"
            ),
            _validation_rounds(topology, lambda: topology.validate(topology.population[0]), "generation"),
            _validation_rounds(student, student._validate, "epoch"),
        ]
        for first, second in rounds:
            # Both iterations played their one game.
            assert len(first) == 1 and len(second) == 1
            # Rotating changes the seed; fixed keeps it at the base.
            assert (first != second) is rotate
            assert rotate or first == [BASE]


def test_teacher_genes_reach_the_demonstration_factory(monkeypatch):
    """The teacher is built with the training setting's genes, never with the opponents' genes of the config."""
    # What create_brain was given as voting genes, per call.
    given: list = []
    # The real factory.
    original = imitation.create_brain

    def spy(name, chaos, rng, neural=None, endgame=False, voting_genes=None, block_program=None):
        # Keep the genes, then build the brain as usual.
        given.append(voting_genes)
        return original(name, chaos, rng, neural, endgame, voting_genes, block_program)

    # Swap it in.
    monkeypatch.setattr(imitation, "create_brain", spy)
    # A config whose opponents carry their own genes, as a hunting lesson's does.
    config = SimulationConfig(**{**TINY.to_dict_raw(), "voting_genes": (0.0,) * 8})
    # By default the teacher ignores them: None means the hand-tuned voter.
    imitation.collect_demonstration_game(config, None, "voting", 1)
    assert given and all(genes is None for genes in given)
    # A chosen teacher reaches every tribute.
    given.clear()
    chosen = (0.9, 0.1, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5)
    imitation.collect_demonstration_game(config, None, "voting", 1, teacher_genes=chosen)
    assert given and all(genes == chosen for genes in given)
    # The trainer threads its setting through the demonstration jobs.
    given.clear()
    student = imitation.ImitationTrainer(
        config, ImitationConfig(demonstration_games=1, epochs=1, validation_games=0, teacher_genes=chosen)
    )
    student.collect()
    assert given and all(genes == chosen for genes in given)
    # The default setting is the hand-tuned voter.
    assert ImitationConfig().teacher_genes is None
    # Demonstrations are real: the samples have the perception width and one label per row.
    x, y = imitation.collect_demonstration_game(config, None, "voting", 2, teacher_genes=chosen)
    assert x.ndim == 2 and len(x) == len(y) and np.issubdtype(y.dtype, np.integer)
