# `test_neat_growth.py`

**Source:** [tests/test_neat_growth.py](../../tests/test_neat_growth.py)
**Tests:** [../brain/neat.md](../brain/neat.md) (`InnovationTracker`, `NeatConfig`, `NeatGenome`; the growing-interface and Cascade-NEAT machinery below is not yet on that page), [../brain/neural.md](../brain/neural.md) (`MENU_SIZE`), [../perception.md](../perception.md) (`VECTOR_SIZE`), [../training/common.md](../training/common.md) (`Curriculum`, `CurriculumConfig`, `Stage`), [../training/neat.md](../training/neat.md) (`NeatTrainer`, `NeatTrainerConfig`)

## Purpose

An ordinary NEAT genome wires every input to every output from the start, which means a masked curriculum (one that hides most of the perception vector on the first lesson) still carries the full, mostly-useless interface as dead weight. Growing-interface NEAT starts a genome wired only to the inputs and outputs a lesson actually uses, and widens it as later lessons unmask more, the same "start small, grow function-preserving" idea as `brain/grow.py`'s `widen` ([../../docs/tests/test_grow.md](test_grow.md)) but for NEAT's variable-shaped genomes instead of a fixed-shape `MLP`. Cascade-NEAT is the companion growth step for structure rather than interface: it freezes everything learned so far and adds one new hidden node with zero-weight outgoing connections, borrowing the same "add capacity without changing behaviour yet" guarantee. These tests check both mechanisms in isolation, then check the trainer applies them correctly on a real curriculum promotion.

## Concepts you need

**A partial interface.** `NeatGenome.minimal` always declares every possible input and output node (so ids never shift later), but `active_inputs` and `active_outputs` (tuples of node ids, or `None` for "everything") say which of them actually get wired up. A genome built with a 9-input, 10-output active interface has only `(9 + 1) * 10 = 100` connections (the `+1` is the bias, always wired), instead of `(50 + 1) * 16 = 816` for the full interface.

**Reserved innovation numbers.** Every direct input-or-bias-to-output connection gets a fixed innovation number, `src * outputs + o`, handed out by `InnovationTracker.reserve_interface` before any genome is built. This means two genomes built independently, or the same genome unlocked in different generations, agree on the gene identity of a given `(input, output)` pair without having to have created it in the same generation. Fresh (non-interface) innovations start counting only after this whole reserved block, at `(inputs + 1) * outputs`.

**`unlock`.** Widens the active interface: every input newly made active gets wired to every already-active output, and every already-active input gets wired to every newly active output, all with weight `0.0`. Weight zero is the point — the genome's function is unchanged the instant after unlocking, and mutation is what later finds a use for the new genes. `unlock` also updates `active_inputs` / `active_outputs`, so later structural mutations (`_add_connection`) stay confined to the interface currently in play.

**Cascade nodes.** `add_cascade_node` (Cascade-NEAT: Kohl and Miikkulainen 2009, after Fahlman and Lebiere 1990) freezes every existing connection (`trainable = False`) and then adds one new hidden node, fed by every active input, the bias, and every existing hidden node, wired to every active output with weight `0.0`. Frozen connections are skipped by `mutate`'s weight step and by `_add_connection`'s targets, so training after a cascade step can only tune the new node's own connections — the old, working structure cannot be disturbed.

**`trainable`.** A per-connection flag (defaulting to `True`) recorded alongside `enabled`. `trainable_count` is how many enabled connections can still be mutated; outside cascade mode every connection is trainable, so this equals `enabled_count`.

**`growing_interface` and `cascade` (`NeatTrainerConfig`).** Two independent switches on the NEAT trainer: `growing_interface=True` makes the population start on the first lesson's masked interface and calls `unlock` on every genome (and the best-so-far champion) whenever a promotion unmasks more of the perception vector or the menu; `cascade=True` restarts the population from the champion plus one fresh cascade node at every promotion, regardless of interface.

## Walkthrough

### `test_minimal_on_a_partial_interface_declares_every_node_but_wires_only_the_active_ones()`

A genome built with 9 active inputs and 10 active outputs (`INPUTS`, `OUTPUTS` at the top of the file) has all `VECTOR_SIZE + 1 + MENU_SIZE` (67) nodes declared, but only `100` connections, every one running from an active input or the bias to an active output. The first connection from node 0 to the first active output has innovation `0`, matching the reserved formula. A fresh tracker's `next_innovation` after building one such genome is `(VECTOR_SIZE + 1) * MENU_SIZE`, the size of the full reserved block, whether or not this particular genome used all of it.

### `test_unlock_adds_zero_weight_genes_with_shared_numbers_and_keeps_the_function()`

Two genomes built from the same tracker are unlocked to a wider interface (3 more inputs, 2 more outputs) a generation apart (`tracker.reset_generation()` runs between them). Both unlocks add the same number of connections, `56` (`3 new inputs * 10 old outputs + 12 old-and-new inputs plus bias * 2 new outputs`), and, crucially, the two genomes end up with the *same* innovation number for the *same* `(src, dst)` pair, because those pairs are reserved rather than invented per generation. Both genomes compute exactly the same output as before the unlock (the new connections carry weight `0.0`), and `active_inputs` / `active_outputs` now reflect the wider interface.

### `test_add_connection_never_touches_a_locked_input_or_output()`

200 rounds of mutation on a genome with a partial interface and both structural mutation rates cranked to force activity every call. Every connection touching an input or output node stays inside the active interface — no mutation reaches through to a locked input or output — and at least one hidden node was actually added, confirming the check exercised real structural growth rather than passing vacuously.

### `test_cascade_node_preserves_the_function_and_freezes_the_past()`

After one cascade step: the genome's output is unchanged (`np.allclose`), there is exactly one more hidden node, and every connection that existed before the step is now `trainable = False`. The new node has one incoming connection per active input plus the bias, and one outgoing connection per active output; `trainable_count` equals exactly the new node's connections. A further `mutate` call leaves every frozen weight bit-for-bit unchanged while moving at least one of the new node's outgoing weights away from zero.

### `test_genome_round_trips_with_the_new_fields_and_reads_old_files()`

`to_dict` / `from_dict` preserve `active_inputs`, `active_outputs` and every connection's `trainable` flag, including for a genome that has been through a cascade step. A five-entry-per-connection file (the shape used before Cascade-NEAT added the sixth, `trainable`, entry) still loads, with every connection defaulting to `trainable = True` and `active_inputs` staying `None` (an old file predates the concept of a partial interface, so "everything is active" is the only sound reading of it).

### `test_trainer_grows_the_interface_and_cascades_on_promotion()`

A two-lesson curriculum: a narrow interface (9 inputs, 10 outputs) then a wider one (11 inputs, 12 outputs), promoting immediately. With `growing_interface=True` and `cascade=True`, the starting population is wired to the narrow interface only (`100` connections each, `(9 + 1) * 10`). After the run, the event log contains both "cascade node" and "interface unlocked" in that order: the promotion (end of the generation that earns it) triggers the cascade step immediately, and the interface unlock follows at the start of the next generation, when `_apply_curriculum` notices the new stage unmasks more of the perception vector. Every genome in the population ends up with at least one hidden node, and every genome's `active_inputs` matches the wider interface. The last learning record's extras carry a `"trainable"` key, so the trainer reports the frozen-versus-live split of the population's connections.

## Gotchas

- **`unlock` and `add_cascade_node` both use weight `0.0` on new connections for the same reason `brain/grow.py`'s `widen` uses a copy map: growth must not change behaviour at the moment it happens.** If you add a similar growth step yourself and give the new genes a nonzero starting weight, you lose the function-preserving guarantee these tests rely on.
- **Reserved innovation numbers depend on `outputs` being fixed across every call to `reserve_interface` on one tracker.** Calling it twice with different `outputs` values on the same tracker would produce colliding numbers for different pairs; every caller in this codebase reserves once, with `MENU_SIZE` as `outputs`, before building any genome.
- **`trainable` and `enabled` are independent flags.** A frozen (non-trainable) connection can still be enabled and contributing to the forward pass; freezing stops mutation from touching it, not evaluation from using it.
- **An old five-entry connection file has no way to express a partial interface.** `from_dict` treats a missing `active_inputs` / `active_outputs` as `None` ("everything active"), which is the only choice that keeps an old champion file playing exactly as it always did.
- **The order of events in `test_trainer_grows_the_interface_and_cascades_on_promotion` matters if you go looking for one in isolation.** Both `cascade` and `growing_interface` fire from the same promotion; do not assume enabling one without the other produces the same event log.
