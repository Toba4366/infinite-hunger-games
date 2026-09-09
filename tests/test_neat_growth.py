"""Tests for growing-interface NEAT (reserved innovations, unlock) and Cascade-NEAT (frozen genes, cascade nodes)."""

# Arrays.
import numpy as np

# Genomes, the tracker and the config.
from hunger_games.brain.neat import InnovationTracker, NeatConfig, NeatGenome
from hunger_games.brain.neural import MENU_SIZE

# Settings and lessons for the trainer test.
from hunger_games.config import NeuralConfig, SimulationConfig
from hunger_games.perception import VECTOR_SIZE
from hunger_games.training.common import Curriculum, CurriculumConfig, Stage
from hunger_games.training.neat import NeatTrainer, NeatTrainerConfig

# Node ids of the first ten inputs and of the first ten outputs.
INPUTS = tuple(range(9))
OUTPUTS = tuple(VECTOR_SIZE + 1 + o for o in range(10))


def test_minimal_on_a_partial_interface_declares_every_node_but_wires_only_the_active_ones():
    """Nine inputs plus the bias to ten outputs is 100 connections; all 67 nodes exist; ids are the fixed scheme."""
    rng = np.random.default_rng(0)
    genome = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, NeatConfig(), InnovationTracker(), INPUTS, OUTPUTS)
    assert len(genome.nodes) == VECTOR_SIZE + 1 + MENU_SIZE and len(genome.connections) == 100
    # Every connection runs from an active input or the bias to an active output.
    assert all(c.src in (*INPUTS, VECTOR_SIZE) and c.dst in OUTPUTS for c in genome.connections)
    # The innovation number of a direct connection is fixed: src * outputs + o.
    first = next(c for c in genome.connections if c.src == 0 and c.dst == VECTOR_SIZE + 1)
    assert first.innovation == 0
    # Fresh innovations start after the whole reserved interface block.
    tracker = InnovationTracker()
    NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, NeatConfig(), tracker, INPUTS, OUTPUTS)
    assert tracker.next_innovation == (VECTOR_SIZE + 1) * MENU_SIZE


def test_unlock_adds_zero_weight_genes_with_shared_numbers_and_keeps_the_function():
    """Two genomes unlocked in different generations get the same innovation numbers, and their outputs do not change."""
    rng = np.random.default_rng(1)
    tracker = InnovationTracker()
    a = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, NeatConfig(), tracker, INPUTS, OUTPUTS)
    b = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, NeatConfig(), tracker, INPUTS, OUTPUTS)
    x = rng.normal(size=VECTOR_SIZE)
    before = a.forward(x)
    # Unlock three more inputs and two more outputs, a generation apart.
    wider_inputs = INPUTS + (20, 21, 22)
    wider_outputs = OUTPUTS + (VECTOR_SIZE + 11, VECTOR_SIZE + 12)
    added_a = a.unlock(wider_inputs, wider_outputs, tracker)
    tracker.reset_generation()
    added_b = b.unlock(wider_inputs, wider_outputs, tracker)
    # (3 new inputs) x 10 old outputs + (12 inputs + bias) x 2 new outputs = 30 + 26.
    assert added_a == added_b == 56
    # The same gene has the same number in both.
    numbers = lambda g: {(c.src, c.dst): c.innovation for c in g.connections}  # noqa: E731
    assert numbers(a) == numbers(b)
    # Zero weights: the same outputs as before on the old interface.
    assert np.allclose(a.forward(x), before)
    assert a.active_inputs == wider_inputs and a.active_outputs == wider_outputs


def test_add_connection_never_touches_a_locked_input_or_output():
    """Many structural mutations on a partial interface stay inside it."""
    rng = np.random.default_rng(2)
    tracker = InnovationTracker()
    config = NeatConfig(add_connection_rate=1.0, add_node_rate=0.5)
    genome = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, config, tracker, INPUTS, OUTPUTS)
    for _ in range(200):
        genome.mutate(rng, config, tracker)
    inputs = {n.id for n in genome.nodes if n.kind == "input"}
    outputs = {n.id for n in genome.nodes if n.kind == "output"}
    assert all(c.src in INPUTS for c in genome.connections if c.src in inputs)
    assert all(c.dst in OUTPUTS for c in genome.connections if c.dst in outputs)
    # Something structural happened, so the check meant something.
    assert genome.hidden_count > 0


def test_cascade_node_preserves_the_function_and_freezes_the_past():
    """After a cascade step the outputs are unchanged, old genes are frozen, and mutation moves only the new ones."""
    rng = np.random.default_rng(3)
    tracker = InnovationTracker()
    config = NeatConfig(weight_mutate_rate=1.0, weight_perturb_rate=1.0, add_node_rate=0.0, add_connection_rate=0.0)
    genome = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, config, tracker, INPUTS, OUTPUTS)
    x = rng.normal(size=VECTOR_SIZE)
    before = genome.forward(x)
    old = {c.innovation: c.weight for c in genome.connections}
    node = genome.add_cascade_node(rng, config, tracker)
    # Same outputs (zero outgoing weights), one more hidden node, every old gene frozen.
    assert np.allclose(genome.forward(x), before) and genome.hidden_count == 1
    assert all(not c.trainable for c in genome.connections if c.innovation in old)
    # The new node is fed by the active inputs and the bias, and feeds the active outputs.
    incoming = [c for c in genome.connections if c.dst == node]
    outgoing = [c for c in genome.connections if c.src == node]
    assert len(incoming) == len(INPUTS) + 1 and len(outgoing) == len(OUTPUTS)
    assert genome.trainable_count == len(incoming) + len(outgoing)
    # Mutation leaves the frozen weights alone and moves the new ones.
    genome.mutate(rng, config, tracker)
    assert all(c.weight == old[c.innovation] for c in genome.connections if c.innovation in old)
    assert any(c.weight != 0.0 for c in outgoing)


def test_genome_round_trips_with_the_new_fields_and_reads_old_files():
    """to_dict / from_dict keep trainable flags and the active interface; five-entry connections still load."""
    rng = np.random.default_rng(4)
    tracker = InnovationTracker()
    genome = NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, rng, NeatConfig(), tracker, INPUTS, OUTPUTS)
    genome.add_cascade_node(rng, NeatConfig(), tracker)
    back = NeatGenome.from_dict(genome.to_dict())
    assert back.active_inputs == INPUTS and back.active_outputs == OUTPUTS
    assert [c.trainable for c in back.connections] == [c.trainable for c in genome.connections]
    # An old file.
    old = {
        "nodes": [[0, "input", "tanh"], [1, "bias", "tanh"], [2, "output", "tanh"]],
        "connections": [[0, 0, 2, 0.5, True]],
    }
    loaded = NeatGenome.from_dict(old)
    assert loaded.connections[0].trainable and loaded.active_inputs is None


def test_trainer_grows_the_interface_and_cascades_on_promotion():
    """On a masked two-lesson curriculum the population starts small, unlocks at the promotion, and gains a cascade node."""
    # A tiny game and two lessons: a narrow interface, then a wider one, promoting at once.
    config = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))
    narrow = {"neural.input_mask": INPUTS, "neural.action_mask": tuple(range(10))}
    wide = {"neural.input_mask": INPUTS + (20, 21), "neural.action_mask": tuple(range(12))}
    stages = (Stage("narrow", 0, narrow, metric="score", threshold=-1e9), Stage("wide", 0, wide), Stage("end", 0))
    settings = NeatTrainerConfig(
        population_size=4,
        generations=2,
        learners_per_game=2,
        validation_games=0,
        record_showcase=False,
        growing_interface=True,
        cascade=True,
    )
    trainer = NeatTrainer(config, settings, curriculum=Curriculum(CurriculumConfig(stages=stages, window=1)))
    # The starting population is wired to the narrow interface only: (9 + 1) x 10.
    assert all(len(g.connections) == 100 for g in trainer.population)
    trainer.run()
    # Promoted after the first generation: a cascade node was added, then the wider interface was unlocked.
    events = "\n".join(trainer.events.events)
    assert "cascade node" in events and "interface unlocked" in events
    assert all(g.hidden_count >= 1 for g in trainer.population)
    assert all(g.active_inputs == INPUTS + (20, 21) for g in trainer.population)
    # The record carries the trainable count.
    assert "trainable" in trainer.learning_history[-1].extra
