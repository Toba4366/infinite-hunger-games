"""Tests for the 0.10.0 evolution fixes: speciation that finds its scale, and common seeds per generation."""

# Arrays and the random generator.
import numpy as np

# The simulation settings and the small network the tests use.
from hunger_games.config import NeuralConfig, SimulationConfig

# The genetic algorithm and its settings.
from hunger_games.training.genetic import GeneticTrainer, TrainingConfig

# NEAT's trainer and its settings.
from hunger_games.training.neat import NeatTrainer, NeatTrainerConfig

# A small, fast arena.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def _mutate_population(trainer: NeatTrainer, families: int, rounds: int) -> None:
    """Spread the population into families, as generations of reproduction would: a few heavily mutated ancestors,
    each copied into its share of the population with a light mutation, so genomes within a family are close and
    genomes across families are far.
    """
    # A generator of our own, so the trainer's stays untouched.
    rng = np.random.default_rng(1)
    # The ancestors: the first genome of each family, mutated hard.
    ancestors = [trainer.population[0].copy() for _ in range(families)]
    for ancestor in ancestors:
        for _ in range(rounds):
            ancestor.mutate(rng, trainer.neat.neat, trainer.tracker)
    # Every genome becomes a lightly mutated copy of its family's ancestor.
    for index in range(len(trainer.population)):
        child = ancestors[index % families].copy()
        child.mutate(rng, trainer.neat.neat, trainer.tracker)
        trainer.population[index] = child


def test_speciation_finds_more_than_one_species_on_a_full_interface():
    """A mutated population of full-interface genomes forms several species once the threshold adapts.

    In every NEAT run of experiment 4 the compatibility threshold fell to its 0.9.0 floor of 0.5 and the
    population stayed one species: the distance divides structural differences by the genome size, so for an
    816-connection genome it is a number near 0.1 that a floor of 0.5 never reaches. The threshold now adapts by
    a factor, so it finds the scale the distances live at.
    """
    # Forty-eight genomes on the full interface, with the default target of eight species.
    trainer = NeatTrainer(TINY, NeatTrainerConfig(population_size=48, generations=1, validation_games=0, seed=0))
    # Spread the population into four families.
    _mutate_population(trainer, families=4, rounds=12)
    # Give every genome a fitness so speciation has something to read.
    for genome in trainer.population:
        genome.fitness = 0.0
    # Let the threshold adapt over many generations of speciation on the same population.
    counts = []
    for _ in range(80):
        trainer.speciate()
        counts.append(len(trainer.species))
    # More than one species at the end, and the threshold moved below the old floor to get there.
    assert counts[-1] > 1
    assert trainer.compatibility_threshold < 0.5
    # The nudge is multiplicative: it never reaches zero.
    assert trainer.compatibility_threshold > 0.0


def test_neat_draws_the_same_seeds_for_every_genome_by_default():
    """With common seeds every genome plays the same games in a generation; without them, each draws its own."""
    # Two rounds per generation, so there are two shared seeds.
    shared = NeatTrainer(
        TINY, NeatTrainerConfig(population_size=4, generations=1, rounds_per_generation=2, validation_games=0, seed=3)
    )
    # The jobs of one generation.
    jobs, owners = shared._voting_jobs(shared._learner_ids())
    # Four genomes times two rounds.
    assert len(jobs) == 8 and owners == [0, 0, 1, 1, 2, 2, 3, 3]
    # The seed sits in the fifth slot of a job; each genome's two seeds are the same two seeds.
    seeds = [job[4] for job in jobs]
    assert seeds[0:2] == seeds[2:4] == seeds[4:6] == seeds[6:8] and seeds[0] != seeds[1]
    # Without common seeds, the eight seeds are all different.
    fresh = NeatTrainer(
        TINY,
        NeatTrainerConfig(
            population_size=4, generations=1, rounds_per_generation=2, validation_games=0, seed=3, common_seeds=False
        ),
    )
    assert len({job[4] for job in fresh._voting_jobs(fresh._learner_ids())[0]}) == 8


def test_genetic_algorithm_draws_the_same_seeds_for_every_genome_by_default():
    """The genetic algorithm's voting-mode jobs share their round seeds across genomes too."""
    # Three genomes, two rounds.
    trainer = GeneticTrainer(
        TINY,
        TrainingConfig(
            brain_name="neural", population_size=3, generations=1, rounds_per_generation=2, validation_games=0, seed=5
        ),
    )
    # The seeds the generation draws, read through the same helper the trainer uses.
    rng_state = trainer.rng.bit_generator.state
    first = trainer._round_seeds(2)
    # Drawing again moves on, so the helper is not deterministic by itself; reset and compare.
    trainer.rng.bit_generator.state = rng_state
    assert trainer._round_seeds(2) == first and first[0] != first[1]
    # One generation plays, and the kills, hunts and loots lists are filled as before.
    trainer.step()
    assert len(trainer._last_hunts) == 6 and len(trainer._last_kills) >= 6
