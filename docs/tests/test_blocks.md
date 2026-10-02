# `test_blocks.py`

**Source:** [tests/test_blocks.py](../../tests/test_blocks.py)
**Tests:** [../brain/blocks.md](../brain/blocks.md) (`BlockProgram`, `BlockBrain`, the presets, `direction_toward`, `layout`, `label`), [../brain/init.md](../brain/init.md) (`BRAIN_REGISTRY`, `create_brain(block_program=...)`), [../game.md](../game.md) (`_make_brain` with a roster program and with `config.block_program`), [../config.md](../config.md) (`block_program` through `to_dict` and `from_dict`), [../training/common.md](../training/common.md) (`build_learner` for kind `"blocks"`), [../research/plots.md](../research/plots.md) (`block_diagram`, `rule_diagram`), [../ui/block_editor.md](../ui/block_editor.md) (the editor, headless)

## Purpose

The block brain is hand-written logic, so its tests are about exactness: a program must compute what its wires say, refuse what it cannot run, survive a save and a load without change, and come back from the dashboard's editor as the same program. The presets must do what their names promise on a real perception, and the brain must be reachable through every door the other brains use: the registry, the config, the roster and a learner spec.

## Concepts you need

**A perception to test on.** `first_perception()` starts a seeded game and asks the first tribute what it senses. The tests then set bars and neighbours on it by hand (thirst 0.1, in water, nobody in sight) to stage one situation at a time.

**Headless Dear PyGui.** `dpg.create_context()` and `Dashboard.build()` create every widget without a viewport, so the editor's draw-and-read round trip runs in the test suite without a window; `dpg.destroy_context()` in a `finally` cleans up even when an assertion fails.

## Walkthrough

### `test_blocks_evaluate_compare_math_logic_and_select()`

A hand-built program: thirst below 0.5 and in water, joined by `and`, times 3 into drink, with a select that picks 7 or 9 on the same condition. Thirsty in water, every block reads as expected and drink scores 3 with nothing else proposed (15 of 16 scores are minus infinity); not thirsty, the gate reads 0 and the select picks 9. Division by zero reads as 0 and `not` ignores its second input.

### `test_validate_rejects_loops_bad_ports_and_bad_indices()`

A two-block loop, a wire to a port named `nope`, an input index of 99 and an unknown kind are refused, each with a message that names the problem.

### `test_presets_round_trip_through_json_and_act_on_a_real_perception(tmp_path)`

Every preset validates, saves and loads to the same dictionary, decides with chaos 0 and 0.7, has genes that change the brain and load back, and describes itself; an unknown preset name raises `KeyError`.

### `test_survivor_drinks_when_thirsty_in_water_and_walks_to_water_when_dry()`

Thirsty in water, the survivor drinks; thirsty on dry land with water to the south-east it moves (1, 1). `direction_toward` has no answer for (0, 0) and maps straight up to the `move up` menu item.

### `test_coward_flees_and_brawler_attacks_the_same_threat()`

Healthy, armed, with someone two cells away: the coward flees, the brawler attacks or closes in.

### `test_block_brain_plays_through_the_registry_the_roster_and_a_learner_spec()`

`"blocks"` is in the registry; `create_brain` builds the survivor by default and the brawler through `block_program`; a config with `brain_name="blocks", block_program="coward"` runs a two-day game of cowards and round-trips through `to_dict`; a roster entry carrying the brawler's dictionary gets a `BlockBrain` of 209 blocks; `build_learner` rebuilds the survivor (183 blocks) from a `LearnerSpec("blocks", ...)`.

### `test_program_edits_rules_and_genes()`

A rule with an urgency and an input-against-input comparison reads back as `attack (score 4 x (1 - health)) when weapon quality >= threat level and health > 0.4`, and a bare rule as `rest (score 0.5) always`. Unlinking the attack's score leaves it at its typed 0 while a `copy` made before still scores; `remove` takes a block's wires with it; a `move_toward` of (0, 0) proposes nothing and the brain rests; a genome of the wrong size is refused.

### `test_block_diagram_and_layout(tmp_path)`

In the coward's layout every sense block is in the first column and every wire runs left to right; the labels include `thirst` and a `< b=0.6`; the wiring diagram writes a PNG, plain and with a perception, and so does an empty program; the rules diagram writes one plain, one thinking, and one for a program with no proposals.

### `test_block_editor_round_trips_a_program_headless(tmp_path)`

The dashboard is built without a viewport. The survivor is drawn as 183 nodes and 163 links; `read` returns the same kinds, parameters and wires; loading the brawler updates the summary; `give_all` writes `blocks` and a program into every roster entry; the tutorial's `blocks` step plays the coward and, after a few updates, the trace starts with `chosen:`; adding a constant block to the coward makes 191. Then on a fresh survivor two math blocks are added and wired into each other through `_on_link`: the second wire would make a loop, is refused, and the status line says so. Zooming to 50 percent reads the same program back (the zoom scales the drawing, not the program), the next levels up and down are 65 and 50 percent, and `export` writes a rules PNG and a wiring PNG into `tmp_path`; `_on_tidy` redraws the same wires and `_on_delete` with nothing selected changes nothing (185 nodes).

## Gotchas

- **The brawler at two cells may attack or move.** Reach is one cell for an unarmed tribute, so "attack nearest" closes in first; the test accepts either.
- **Counts are pinned to the presets.** Changing a preset's rules changes 183, 190 and 209 here and in the registry test.
