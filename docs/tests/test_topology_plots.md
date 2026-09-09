# `test_topology_plots.py`

**Source:** [tests/test_topology_plots.py](../../tests/test_topology_plots.py)
**Tests:** [../research/plots.md](../research/plots.md) (`topology_over_training`, `draw_genome`; neither is on that page yet), [../brain/neat.md](../brain/neat.md) (`InnovationTracker`, `NeatConfig`, `NeatGenome`)

## Purpose

Growth (widening an `MLP`'s hidden layers, or growing a NEAT genome's nodes and connections) is only worth measuring if there is a chart of it. `topology_over_training` draws how a network's size changed over a run, reading whichever growth counters that method's learning rows happen to carry; `draw_genome` draws one NEAT genome as a graph, so a champion's shape can be inspected directly instead of only through its node and connection counts. These tests check both charts actually produce a file for the shapes they are meant to draw, and that a row with neither kind of growth data produces nothing rather than an empty or misleading chart.

## Concepts you need

**Where the growth counters come from.** NEAT's learning rows carry `extra_hidden_nodes` and `extra_connections` every generation (see `NeatTrainer`'s `IterationStats.extra` in [../training/neat.md](../training/neat.md)); a policy-gradient trainer (REINFORCE or PPO) only writes `extra_hidden_layers` — a tuple written as text, like `"(16,)"` — once `grow_on_promotion` or `grow_patience` has actually grown the policy (see `test_grow.py`'s docs page, [test_grow.md](test_grow.md)). `topology_over_training` checks which of these keys is present and draws the matching chart; imitation and the genetic algorithm write neither, since they never resize the network.

**A genome as a layered graph.** `draw_genome` places input and bias nodes in column 0, output nodes in the last column, and hidden nodes in between by their depth (see "Depth" in [../brain/neat.md](../brain/neat.md)). Enabled connections are coloured by the sign of their weight and sized by its magnitude; disabled connections are dotted grey. Nodes outside the `active_inputs` / `active_outputs` interface (when the caller supplies one) are drawn hollow, so a partial-interface genome (see `test_neat_growth.py`'s docs page, [test_neat_growth.md](test_neat_growth.md)) shows which of its declared nodes are actually in play.

## Walkthrough

### `test_topology_over_training_draws_neat_counts_and_mlp_widths(tmp_path)`

Three cases against the same function. Rows carrying `extra_hidden_nodes` and `extra_connections` (a five-row NEAT-shaped list) produce a PNG. Rows carrying `extra_hidden_layers` as text (six rows, three at `"(16,)"` and three at `"(24,)"`, an MLP-shaped list) also produce a PNG. A row with neither key, only an ordinary `mean_score`, makes `topology_over_training` return `None` rather than writing an empty or nonsensical chart.

### `test_draw_genome_writes_a_png_for_a_minimal_and_a_grown_genome(tmp_path)`

A minimal genome (50 inputs, 16 outputs, no active-interface restriction) draws to a PNG. A second call passes `active_inputs=set(range(10))` and `active_outputs=set(range(51, 61))`, restricting which nodes are drawn as active, and this also produces a PNG.

## Gotchas

- **The "grown" genome in this test is not actually grown.** The line `genome.add_node(np.random.default_rng(1), tracker) if hasattr(genome, "add_node") else None` is meant to add a hidden node before drawing it, but `NeatGenome` has no public `add_node` method — only the private `_add_node` used internally by `mutate` — so `hasattr` is always `False` and the call is silently skipped. The test still passes, because it only checks that `draw_genome` writes a file, and it does; but the "grown" genome drawn in the second half of the test is identical in structure to the "minimal" one drawn in the first half, distinguished only by the `active_inputs` / `active_outputs` arguments. If you are looking for a test that exercises `draw_genome` on a genome with an actual hidden node, this is not it.
- **`topology_over_training` trusts whichever key shows up first.** A row set that happened to carry both `extra_hidden_nodes` and `extra_hidden_layers` (which should not happen in practice, since NEAT and the policy-gradient trainers write disjoint keys) would always take the NEAT branch, because that check runs first.
- **`draw_genome` accepts either a `NeatGenome` object or its `to_dict()` form**, converting internally with `NeatGenome.from_dict` when given a dictionary; the test exercises the dictionary path (`genome.to_dict()`), which is also what a champion file on disk holds.
