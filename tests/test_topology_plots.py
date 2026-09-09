"""Tests for the topology charts: growth over training and a NEAT champion's graph."""

# Arrays.
import numpy as np

# A genome to draw.
from hunger_games.brain.neat import InnovationTracker, NeatConfig, NeatGenome

# The charts.
from hunger_games.research.plots import draw_genome, topology_over_training


def test_topology_over_training_draws_neat_counts_and_mlp_widths(tmp_path):
    """NEAT rows give a nodes-and-connections chart, MLP rows a widths chart, rows without either give nothing."""
    neat_rows = [{"iteration": i, "extra_hidden_nodes": i, "extra_connections": 100 + 3 * i} for i in range(5)]
    assert topology_over_training(neat_rows, tmp_path / "neat.png").exists()
    mlp_rows = [{"iteration": i, "extra_hidden_layers": "(16,)" if i < 3 else "(24,)"} for i in range(6)]
    assert topology_over_training(mlp_rows, tmp_path / "mlp.png").exists()
    assert topology_over_training([{"iteration": 0, "mean_score": 1.0}], tmp_path / "none.png") is None


def test_draw_genome_writes_a_png_for_a_minimal_and_a_grown_genome(tmp_path):
    """A minimal genome and one with a hidden node both draw."""
    tracker = InnovationTracker()
    genome = NeatGenome.minimal(50, 16, np.random.default_rng(0), NeatConfig(), tracker)
    assert draw_genome(genome.to_dict(), tmp_path / "minimal.png").exists()
    # Grow it by one hidden node (the mutation NEAT uses), so the drawing has a middle column.
    genome._add_node(np.random.default_rng(1), NeatConfig(), tracker)
    assert draw_genome(
        genome, tmp_path / "grown.png", active_inputs=set(range(10)), active_outputs=set(range(51, 61))
    ).exists()
