# `brain/blocks.py`

**Source:** [hunger_games/brain/blocks.py](../../hunger_games/brain/blocks.py)
**Depends on:** `json`, `collections.deque`, `collections.abc.Callable`, `dataclasses`, `pathlib.Path` (standard library); `numpy`; [actions.md](../actions.md) (`DIRECTIONS`, `Action`, `ActionType`); [base.md](base.md) (`Brain`); [neural.md](neural.md) (`FIRST_MOVE_INDEX`, `MENU_NAMES`, `MENU_SIZE`, `NeuralBrain.menu_to_action`, `softmax`); [../perception.md](../perception.md) (`VECTOR_NAMES`, `VECTOR_SIZE`, `Perception`)
**Used by:** [init.md](init.md) (the registry and `create_brain`), [../game.md](../game.md) (`_make_brain`, for a roster entry carrying a program), [../training/common.md](../training/common.md) (`build_learner`), [../ui/block_editor.md](../ui/block_editor.md) (the dashboard's editor), [../research/plots.md](../research/plots.md) (`block_diagram`), [../experiments/draw_blocks.md](../experiments/draw_blocks.md)

## Purpose

The "7 devs simulate survival" video gives each developer a few blocks that sense the world, forty that process what was sensed, and one that decides what the character does; they snap them together like digital Lego and the result is a brain anyone can read. This file is that idea for a tribute. A `BlockProgram` is a small graph: sense blocks read one of the 50 perception inputs, processing blocks compare, add, multiply and combine, and action blocks propose one of the 16 menu actions with a score. Every tick `BlockBrain` evaluates the graph on the current perception and takes the action with the highest score.

It exists for three reasons. It is a teaching tool: a rule such as "drink when in water and thirst is below 0.6" is five blocks and four wires, and the dashboard's trace shows which rule wins, live. It gives the experiments archetype opponents whose behaviour is known by construction (a survivor that never fights, a coward that runs, a brawler that attacks), rather than measured after the fact from a trained network. And every typed number in a program is a gene, so the genetic algorithm can tune a hand-written strategy without changing its shape.

## Concepts you need

**A directed graph without loops.** Blocks are nodes and wires are edges from an output port to an input port. A block's value depends only on the blocks wired into it, so the graph must have no loop; `validate` refuses one. The blocks are evaluated in *topological order*: every block after everything that feeds it. Kahn's algorithm finds that order by repeatedly taking a block nothing unplaced feeds.

**Ports and defaults.** A compare block has two input ports, `a` and `b`. A wire on a port supplies its value; a port with no wire reads the number typed into the block (`params["b"]`). That is how "thirst < 0.6" needs one wire and one typed number rather than a separate constant block.

**Truthiness.** Compare and logic blocks output 1.0 or 0.0. Anything above 0.5 counts as true where a boolean is read (the `logic` block's inputs, the `select` block's condition).

**Proposals and scores.** An action block does not act; it proposes its menu item with the value on its `score` port. Several blocks can propose, and the highest score wins. A rule is therefore "condition times a score into an action": when the condition is 0 the proposal scores 0 and loses to the resting proposal of 0.5.

**The menu.** The 16 actions are the ones the neural brain chooses from (`MENU_NAMES` in [neural.md](neural.md)): rest, drink, eat, hunt, pick_up, heal, attack, flee and eight compass moves. `NeuralBrain.menu_to_action` turns an index into a concrete `Action`, filling in the attack target or the flee direction from the perception, so a block program and a network share one vocabulary.

## Walkthrough

### `BLOCK_KINDS`, `OPERATORS`, `MENU_INDEX`, `INPUT_INDEX`

The table of block kinds. Each entry names the input ports, the output ports, the parameters with their defaults, and a one-line description the editor shows.

| Kind | Inputs | Output | Parameters | Value |
| --- | --- | --- | --- | --- |
| `input` | none | `value` | `index` (0 to 49) | The perception slot, scaled to about -1..1 |
| `const` | none | `value` | `value` | The number |
| `compare` | `a`, `b` | `value` | `op` in `< <= > >= == !=` | 1 if `a op b` else 0 |
| `math` | `a`, `b` | `value` | `op` in `+ - * / min max` | `a op b`; `a / 0` is 0 |
| `logic` | `a`, `b` | `value` | `op` in `and or xor not` | On the truthiness of the inputs; `not` ignores `b` |
| `select` | `if`, `then`, `else` | `value` | none | `then` when `if` is true, else `else` |
| `action` | `score` | none | `index` (0 to 15) | Proposes the menu item with the score |
| `move_toward` | `dx`, `dy`, `score` | none | none | Proposes the compass step nearest to (dx, dy); nothing when both are 0 |

`OPERATORS` lists the operators per kind in the order the editor's combo shows them. `MENU_INDEX` and `INPUT_INDEX` map names to indices so presets read as words.

### `Node` and `Link`

A `Node` is a block: `id`, `kind`, `params` and an optional editor position `pos`. A `Link` is a wire: `src`, `src_port`, `dst`, `dst_port`. Both are dataclasses; `Link` is frozen so it can sit in a set.

### `_truthy`, `_apply`, `direction_toward`

The boolean cut at 0.5; the evaluation of one two-input operator by kind; and the compass step closest to a direction, chosen by the largest dot product with each of the eight unit directions (`None` for the zero vector).

### `BlockProgram`

#### `add(kind, pos=None, **params) -> int`

Adds a block, filling unspecified parameters from the kind's defaults, and returns its id (the next free integer). An unknown kind raises `KeyError`.

#### `link(src, dst, dst_port, src_port="value")`, `unlink(dst, dst_port)`, `remove(node_id)`

Wires one output into one input (an input port holds one wire; a new wire replaces the old), cuts a wire, or removes a block and every wire touching it.

#### `rule(conditions, action, score, toward=None, urgency=None) -> int`

A readable rule in one call: each `(input name, operator, threshold)` becomes a sense block and a compare block; a threshold that names another input compares the two inputs (`("weapon quality", ">=", "threat level")`); the conditions are joined with `and` blocks; the result is multiplied by `score` and wired into an action block for the named menu item, whose own typed score is then 0 so the wire decides. With no conditions the action is proposed with `score` always ("otherwise, rest"). With `toward=("water dx", "water dy")` the proposal is a `move_toward` block fed by those two inputs instead of a menu action. With `urgency="thirst"` the score is also multiplied by one minus that bar (a `-` block with a typed 1 and the bar on `b`, then a `*` block), so an emptier bar proposes harder: the voting brain's urgency in blocks. The presets are written with it.

#### `sinks() -> dict[int, int]`

For every block, the lowest-numbered proposal downstream of it: its rule. A proposal is its own sink, and so is a block feeding nothing. `layout` bands blocks by sink; `rule_parts` reads each rule back from the blocks that drain into one proposal.

#### `rule_parts() -> list[dict]`, `rules() -> list[str]`

The program read back as rules, from the wires rather than from how it was built. A rule's blocks are everything upstream of its proposal (`ancestors(node_id)`, a walk back along the wires), so a block wired into two proposals is read in both. For each proposal: its name, its score (the typed score or the typed `b` of the `*` block feeding it), its urgency (a `1 - bar` block on the score's own chain, feeding the scorer directly or through one `*`, so a subtraction inside a condition is not mistaken for one; or none), its conditions (compare blocks with a sense block on `a`, as text, block id and the input's name), whether they are joined by `and` or `or`, and the labels of any blocks the reading could not name (a select, a `not`, other maths), listed after "also" so nothing is hidden. `rules` turns each into one sentence: `drink (score 3 x (1 - thirst)) when in water > 0.5 and thirst < 0.85`. The dashboard's trace, the rules diagram and the papers use them.

#### `validate()`

Raises `ValueError` with a plain message for an unknown kind, an input or action index out of range, an operator the kind does not have, a wire touching a missing block or a port that does not exist, or a loop. `from_dict` and `BlockBrain.__init__` call it, so a bad program fails at construction rather than mid-game.

#### `order() -> list[int]`, `depths() -> dict[int, int]`

The topological order (Kahn's algorithm, lowest id first among the ready blocks so the order is stable; blocks on a loop are left out, which is how `validate` detects one), and each block's depth: 0 for a block nothing feeds, otherwise one more than its deepest feeder.

#### `layout(column=230.0, row=120.0, margin=20.0, keep_positions=True) -> dict[int, tuple[float, float]]`

A position for every block. The blocks are placed one column per depth, and the rows are grouped rule by rule (`sinks`): the blocks of one rule form a horizontal band as tall as that rule's fullest column, and the next rule starts below. A block with its own `pos` keeps it (still taking a row of its band, so an automatically placed neighbour is not drawn over it) unless `keep_positions` is false, which `plots.block_diagram` passes because it works on a unit grid and a saved editor position is in pixels: read as grid columns, a 1,000-pixel coordinate once made a figure too large to render. The editor and the diagram otherwise draw the same layout.

#### `label(node_id) -> str`

A short label for a block: the input's name, the constant's value, the operator with its typed thresholds (`< b=0.6`), the action's name with its typed score (`rest score=0.5`), `move toward`, or `select`.

#### `evaluate(vector) -> dict[int, float]`

The value of every block on one perception vector, computed in topological order. An input port reads its wire if it has one, else its typed default. Action and move blocks report their score.

#### `proposals(vector)`, `scores(vector)`

Every `(score, menu index, block id)` the action and move blocks propose, and the best score per menu item as a 16-vector with minus infinity for items nothing proposes.

#### `explain(vector) -> list[str]`

One line per block, `id: label = value`, in evaluation order. The dashboard's trace.

#### `gene_slots() -> list[tuple[int, str]]`

Every tunable number as `(block id, parameter)`: constants' values and the typed defaults of every unwired input port, in id order then port order, so the genome has a stable layout.

#### `to_dict()`, `from_dict(data)`, `save(path)`, `load(path)`, `copy()`

The program as plain data (`nodes` with `id`, `kind`, `params`, `pos`; `links` as four-element lists) and back, checked on the way in; pretty-printed JSON on disk; an independent copy through the data form.

### The presets

The presets are the voting brain's instincts ([voting.md](voting.md)) written as blocks, so a reader can set the two side by side. `_survivor_rules` writes the shared rules through `rule`, highest priority first: leave a lethal cell toward safety (score 10) and head inward when the fog is closing within half the vision radius (6); a bar under 0.2 is an emergency, as the voting brain's critical bonus makes it: drink in water (9), walk to known water (8.5), else follow the slope downhill (8), eat from the pack (9); then the everyday needs, each scaled by its urgency: drink in water when thirst is below 0.85 (3 x (1 - thirst)), walk to known water (3 x) or downhill when none is known (2 x), eat from the pack when hunger is below 0.8 (3 x (1 - hunger)), hunt on grass with no rations (2.5 x), walk to known grass (2 x), use a medkit when health is below 0.6 (3 x (1 - health)), rest when slightly hurt and alone (1.5 x); stockpile by hunting on grass with under two rations (1); pick up whatever is here (4) and walk to supplies in sight (1.2); otherwise rest (0.5). `preset_survivor` adds moving off from anyone within half the vision radius (flee, 3) and drifting away from anyone in sight (0.8), so it never fights. `preset_coward` runs harder: flee from anyone close above every need (5), drift from anyone in sight (1.5), and flee above everything but the fog when hurt with anyone in sight (7, the video's flee-at-low-health rule). `preset_brawler` fights: attack anyone in sight while health is above 0.4 and its weapon quality is at least the nearest tribute's threat level (4), finish anyone in sight whose health is below 0.4 (4.5), drift toward the centre while poorly armed (1), and flee only when health is below 0.25 with someone close (7). `PRESETS` maps the names to the builders and `preset(name)` returns a fresh copy. The survivor is 183 blocks and 163 wires, the coward 190 and 169, the brawler 209 and 187.

![The coward preset as rules](../results/block_presets/coward.png)

Measured on 2026-10-01 over 40 seeded games each (seeds 100 to 139, the default 120 by 120 arena, 24 tributes, chaos 0.5): one tribute of each brain among 23 voting opponents (solo), and a whole field of 24 of the same brain. The first draft of the presets, without the hazard, downhill and grass rules, had died in the shrinking circle at 6.2 days solo; the rewrite is what is shipped.

| Brain | Solo: mean placement of 24 | Solo: days survived | Solo: kills | Solo: wins | Field: days survived | Field: kills per game | Field: games with a victor |
| --- | --- | --- | --- | --- | --- | --- | --- |
| voting (the reference) | 11.8 | 9.6 | 0.93 | 2 | 8.2 | 16.7 | 40 |
| random | 17.7 | 4.5 | 0.00 | 0 | 4.1 | 0.0 | 40 |
| survivor | 12.6 | 8.6 | 0.00 | 0 | 11.7 | 0.0 | 11 |
| coward | 11.9 | 9.4 | 0.05 | 2 | 11.1 | 0.0 | 15 |
| brawler | 12.7 | 8.2 | 0.20 | 1 | 9.7 | 10.3 | 40 |

The coward matches the voting brain on survival and placement without fighting (its two wins are draws it outlasted); the survivor is a day short of it; a field of either rarely produces a victor because nobody attacks, which is what the random field's and the brawler field's forty victors each show from the other side. The brawler fights (10 kills per game among its own kind, 0.2 solo against voters who fight back) and pays a day of survival for it. The script that measured this is not in the repository; the numbers are reproduced by a roster of one `blocks` tribute among voting ones, as `tests/test_blocks.py` builds, over seeds 100 to 139.

![The coward thinking with a tribute two cells away](../results/block_presets/coward_threatened.png)

### `BlockBrain`

`name = "blocks"`. The constructor takes a `BlockProgram`, a program dictionary, a preset name or `None` (the survivor), validates it, and keeps `last_scores` and `last_index` for the dashboard. `decide` evaluates the scores; with nothing proposed it rests; with chaos 0 it takes the best, otherwise it samples from a softmax with chaos as the temperature, as the neural brain does; then `NeuralBrain.menu_to_action` makes the concrete action. `genome` and `set_genome` read and write the gene slots (a size mismatch raises). `to_dict` is the program's; `describe` counts blocks by kind and wires.

## How to use it / experiment

```python
import numpy as np
from hunger_games.brain.blocks import BlockBrain, BlockProgram, preset
from hunger_games.config import SimulationConfig
from hunger_games.game import Game

# A rule by hand: flee when anyone is within half the vision radius.
program = preset("survivor")
program.rule([("threat distance", "<", 0.5)], "flee", 3.5)
program.save("my_brain.blocks.json")

# A whole field of brawlers.
game = Game(SimulationConfig(brain_name="blocks", block_program="brawler", seed=1))
game.run()

# What a brain computed on a perception.
brain = BlockBrain(program)
print("\n".join(program.explain(game.players[0].last_perception.to_vector())))
```

`experiments/draw_blocks.py` draws a preset or a saved program as its rules (`plots.rule_diagram`), as its wiring (`--wiring`, `plots.block_diagram`), and thinking on a staged perception (`--situation thirsty`). A roster entry carries a program as its `genome` (`TributeSpec(..., brain_name="blocks", genome=program.to_dict())`), and `SimulationConfig.block_program` names the program every `blocks` tribute without its own plays, so a comparison variant can set `brain_name="blocks", block_program="coward"` through its config overrides and train against cowards. `experiments/draw_blocks.py` draws presets and saved programs as PNGs.

## Gotchas

- **Scores are not probabilities.** The brain takes the highest proposal; the numbers only need to order the rules. The presets use 0.5 for rest and 1 to 4 for everything else so a triggered rule always beats resting.
- **Thirst, hunger and health read 1.0 when full.** A "thirsty" rule is `thirst < 0.6`, not `> 0.6`. The perception's distances read 1.0 when nothing is in range, so `threat distance < 1.0` means "someone in sight".
- **A `move_toward` block with (0, 0) proposes nothing.** The survivor's water walk is silent when no water is known; the resting proposal wins.
- **`not` uses only `a`.** Its `b` port exists so every logic block has the same shape in the editor.
- **One wire per input port.** `link` replaces a wire already on the port; the editor does the same when a second wire is dragged onto a pin.
- **A gated proposal's typed score is 0.** `rule` wires the score in, so unlinking the wire leaves the proposal at 0, not at the rule's score; the genes of a rule are its thresholds, the score multiplier and the urgency's 1.
- **The genes are the typed numbers only.** A program with every port wired has no genes; `set_genome` on it accepts only an empty array.
