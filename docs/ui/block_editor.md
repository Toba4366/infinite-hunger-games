# `ui/block_editor.py`

**Source:** [hunger_games/ui/block_editor.py](../../hunger_games/ui/block_editor.py)
**Depends on:** `collections.abc.Callable`, `dearpygui.dearpygui as dpg`; [../brain/blocks.md](../brain/blocks.md) (`BLOCK_KINDS`, `OPERATORS`, `PRESETS`, `BlockBrain`, `BlockProgram`, `preset`); [../brain/neural.md](../brain/neural.md) (`MENU_NAMES`); [../perception.md](../perception.md) (`VECTOR_NAMES`)
**Used by:** [app.md](app.md) (`Dashboard` builds one, puts its toolbar in the Blocks tab, builds its window, and calls `refresh` every frame; the tutorial's step 10 calls `load_preset` and `give_all`)

## Purpose

The video's developers build their bots by snapping blocks together on screen. This is that screen for a tribute: a Dear PyGui node editor that draws a `BlockProgram` as nodes with pins, lets wires be dragged between pins and numbers typed into blocks, and reads the drawing back into a program that can be saved as JSON, handed to the selected tribute or to the whole roster, or set as the program every `blocks` opponent runs. During a live game the Blocks tab's trace lists the selected tribute's rules with the score each reached on its last perception and marks the one that won, so a rule can be watched working.

![The block editor with the coward preset, the trace on the left](../tutorial/images/10_blocks.png)

## Concepts you need

**Node editor, nodes, attributes, links.** In Dear PyGui a `node_editor` holds `node`s; each node holds `node_attribute`s, which are the rows of a node and carry a pin on the left (an input attribute), on the right (an output attribute) or none (a static attribute); a `node_link` is a wire between an output attribute and an input attribute. Widgets live inside attributes. The editor's `callback` fires with the two attribute ids when a wire is dragged, and its `delink_callback` with the link id when one is deleted.

**Bookkeeping instead of parsing.** The editor remembers which attribute is which block and port (`ports`), which widget holds which parameter (`widgets`), which node draws which block (`node_items`) and which link is which wire (`link_items`). Reading the program back walks those tables; nothing is parsed from labels, so a program survives the round trip exactly. Dear PyGui's float widgets hold 32-bit floats, so a typed 0.6 comes back as 0.60000002 and `read` rounds to six decimals.

**Headless.** Dear PyGui builds widgets without a viewport, so the whole editor can be built and read in a test without opening a window (`tests/test_blocks.py`).

## Walkthrough

### `NOTE`

The grey the dashboard uses for explanations: `MUTED` from [theme.md](theme.md) since 0.11.0.

### `BlockEditor(session, file_dialog, on_roster_changed)`

Holds the dashboard's `Session`, its file dialog (`file_dialog(callback, extension, default_filename)`), the callback that redraws the roster table and, once the dashboard has loaded its font, the font file (`font_path`) the zoom scales text with. Starts on the survivor preset at zoom 1.

#### `build_tab()`

The Blocks tab's content: an explanation, "Open the block editor" (shows the window), the preset combo and "Load preset" with a line on what the presets are, "Give to the selected tribute", "Give to every tribute", "Use as the opponents' program" with a line on the difference, "Save JSON" and "Load JSON" through the file dialog (extension `.blocks.json`), "Export rules PNG" and "Export wiring PNG" (`export`), and the trace text.

#### `build_window()`

The floating window `block_window` (960 by 640, hidden until asked for): a toolbar with the add-block kind combo, "Add block", "Delete selected", "Tidy layout", "Zoom -", "Zoom +", "100%" with the zoom readout (`block_zoom`), and the block and wire counts; a line saying what the chosen kind does (`block_kind_about`, from `BLOCK_KINDS[kind]["about"]`, updated by the combo); a line on how to wire; and the `node_editor` `block_editor` with a minimap. Draws the starting program.

#### `show(program)`

Replaces the drawing: clears the editor and the bookkeeping, places every block with `program.layout()`, draws the blocks, then the wires, then the counts.

#### `_draw_node(node, pos)`

One node labelled `id: kind`. A static attribute holds a short grey line of the kind's description, with the full description as a tooltip, then the parameters that are not port defaults: an input block's perception slot as a combo of `VECTOR_NAMES`, a constant's number, an action block's menu item as a combo of `MENU_NAMES`, and the operator combo for compare, math and logic blocks. Then one input attribute per input port with a float field holding the port's typed default, and one output attribute per output port with its name.

#### `_draw_link(src, src_port, dst, dst_port)`

Finds the two attributes in `ports`, adds the link and records it.

#### `read() -> BlockProgram`

The program as drawn: for every block, the parameters from its widgets (a chosen name becomes its index, an operator stays a string, numbers are rounded to six decimals), the node's current position from `dpg.get_item_pos`, and the wires from `link_items`.

#### `_on_link`, `_on_delink`

A dragged wire: the two ends are sorted into output and input (the editor can report them in either order), any wire already on that input is cut (one wire per port), a wire that would make a loop is refused with a status message, otherwise it is drawn. A deleted wire is forgotten.

#### `_on_add`, `_on_delete`, `_on_tidy`

Add a block of the chosen kind at the top left (the program is read first so the new block gets the next id); delete the selected nodes and their wires and redraw; drop every position and redraw with the automatic layout.

#### `_next_zoom(step)`, `set_zoom(zoom)`

The zoom levels are 50, 65, 80, 100, 125 and 150 percent (`ZOOM_LEVELS`). `set_zoom` reads the drawing, sets the zoom, binds a font of `15 x zoom` pixels to the window when the dashboard found a font file (`font_path`, made once per size), updates the readout and redraws. A program's coordinates are always at zoom 1: `_draw_node` multiplies positions and widget widths by the zoom and `read` divides positions back, so zooming never changes the program (the test checks the round trip at half size). Without a font file the text keeps its size and only the spacing and the widths change.

#### `export(path, view="rules")`

Writes the program as a PNG through `plots.rule_diagram` (one row per rule) or, with `view="wiring"`, `plots.block_diagram` (every block and wire); any other view name raises `ValueError`. During a live game with a blocks tribute selected, the picture shows the program thinking on that tribute's last perception, with every value and the winning rule marked. This is how to see the whole program at once; the window is a viewport onto it.

#### `load_preset(name=None)`

Show a fresh copy of the named preset (the combo's choice when no name is given) and say so in the status line.

#### `_checked() -> BlockProgram | None`

The drawn program after `validate`, or `None` with the error in the status line.

#### `_on_give_selected`, `give_all`, `_on_use_as_opponents`

Write the program into the selected tribute's roster entry (`brain_name="blocks"`, `genome=program.to_dict()`), into every entry, or into the config (`block_program` and `brain_name="blocks"`, and the Brains tab's combo).

#### `_save(path)`, `_load(path)`

JSON out and in; a bad file raises, and the dashboard's file dialog shows the error in the status line.

#### `refresh()`

Every frame: if a game is live and the selected tribute has a `BlockBrain` that has perceived something, the trace shows `chosen: <action>` and then one line per rule from `program.rule_parts`, with the score the rule reached on that perception and its conditions, the winning rule marked with `>>`; otherwise it is blank. (The first draft listed every block's value through `program.explain`, 183 lines for the survivor, which no panel can show.)

## How to use it

Open the Blocks tab, load a preset, open the editor, drag a wire from a pin on the right of one block to a pin on the left of another, type a threshold into an unwired pin, then "Give to every tribute" and press Play on the Play tab. Select a tribute and read the trace. Save the program as JSON to load it later or to hand it to a comparison through `SimulationConfig.block_program`.

## Gotchas

- **The window is separate from the tab** because a node graph needs more room than the 400-pixel left panel. Closing the window hides it; the drawing is kept.
- **Deleting a node in the editor's own way is not wired up.** Use "Delete selected"; the editor's selection is read with `dpg.get_selected_nodes`.
- **Positions are saved with the program.** A program saved from the editor loads back with its blocks where they were; "Tidy layout" discards them.
- **A loop is refused at wiring time, not at save time.** The trial program is read and ordered before the wire is drawn.
