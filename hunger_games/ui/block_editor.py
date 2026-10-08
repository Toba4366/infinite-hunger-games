"""ui/block_editor.py - the dashboard's node editor for block brains (brain/blocks.py).

The "7 devs simulate survival" video has its developers snap logic blocks together on screen; this is that screen
for a tribute. A `BlockProgram` is drawn as nodes in a Dear PyGui node editor: a sense block reads one of the 50
perception inputs, processing blocks compare and combine, and action blocks propose menu items with a score.
Wires are dragged between ports; a parameter is typed into the node. The editor reads the drawing back into a
program (`read`), which can be saved as JSON, given to the selected tribute or to the whole roster, or set as the
program every "blocks" opponent runs. During a live game the trace shows what each block of the selected tribute
computed on its last perception and which action won, so a rule can be watched working.

The editor keeps its own bookkeeping of which editor item is which block and port, rather than parsing labels,
so a program survives the round trip through the widgets exactly (`tests/test_blocks.py` checks it headless). The
layout by depth is the program's own (`BlockProgram.layout`), shared with the diagram `plots.block_diagram` draws.
"""

# The callback types.
from collections.abc import Callable

# Dear PyGui, the dashboard's GUI library.
import dearpygui.dearpygui as dpg

# The block brain, its program, the block table, the operators and the presets.
from hunger_games.brain.blocks import BLOCK_KINDS, OPERATORS, PRESETS, BlockBrain, BlockProgram, preset

# The action menu names.
from hunger_games.brain.neural import MENU_NAMES

# The perception input names.
from hunger_games.perception import VECTOR_NAMES

# The two diagrams the tab can export.
from hunger_games.research.plots import block_diagram, rule_diagram

# The dashboard's design tokens.
from hunger_games.ui.theme import GOLD, MUTED

# The grey the dashboard uses for explanations.
NOTE = MUTED
# The zoom levels the editor steps through (1.0 is the dashboard's own size).
ZOOM_LEVELS = (0.5, 0.65, 0.8, 1.0, 1.25, 1.5)
# The font size at zoom 1.0 (the dashboard's).
BASE_FONT_SIZE = 15


class BlockEditor:
    """The block editor window and its toolbar tab."""

    def __init__(
        self,
        session,
        file_dialog: Callable[[Callable[[str], None], str, str | None], None],
        on_roster_changed: Callable[[], None],
        font_path: str | None = None,
    ) -> None:
        """Hold the dashboard's session, its file dialog, the roster-table callback and the font file for zooming."""
        # The dashboard state (config, roster, live game, selection).
        self.session = session
        # The dashboard's file dialog: file_dialog(callback, extension, default_filename).
        self.file_dialog = file_dialog
        # Called after a program is given to tributes, so the roster table shows "blocks".
        self.on_roster_changed = on_roster_changed
        # The program being edited: the survivor preset to start with.
        self.program: BlockProgram = preset("survivor")
        # Editor attribute item -> (block id, port name, "in" or "out").
        self.ports: dict[int, tuple[int, str, str]] = {}
        # (block id, parameter name) -> the widget holding its value.
        self.widgets: dict[tuple[int, str], int] = {}
        # Block id -> the node item drawing it.
        self.node_items: dict[int, int] = {}
        # Link item -> (src, src_port, dst, dst_port).
        self.link_items: dict[int, tuple[int, str, int, str]] = {}
        # The zoom: node spacing and widths scale with it, and the window's font when a font file is known.
        self.zoom = 1.0
        # The font file the dashboard uses (None when no system font was found: zoom then scales spacing only).
        self.font_path = font_path
        # Fonts already made, by size.
        self.fonts: dict[int, int] = {}

    # ------------------------------------------------------------------------------------------- building

    def build_tab(self) -> None:
        """The toolbar that lives in the left panel's Blocks tab."""
        # What this is.
        dpg.add_text(
            "Build a brain from logic blocks, as the video's developers do: sense, compare, combine, act. "
            "The highest-scoring action block wins each tick.",
            wrap=360,
            color=NOTE,
        )
        # The editor window is separate, because a node graph needs room.
        dpg.add_button(label="Open the block editor", callback=lambda: dpg.configure_item("block_window", show=True))
        # A line.
        dpg.add_separator()
        # The presets: a combo and a button.
        with dpg.group(horizontal=True):
            # Which preset.
            dpg.add_combo(list(PRESETS), default_value="survivor", tag="block_preset", width=140)
            # Load it.
            dpg.add_button(label="Load preset", callback=lambda: self.load_preset())
        # What the presets are.
        dpg.add_text(
            "survivor: drinks, eats, heals, never fights. coward: the survivor that runs from anyone close. "
            "brawler: the survivor that attacks while healthy and armed.",
            wrap=360,
            color=NOTE,
        )
        # A line.
        dpg.add_separator()
        # Give the program to the selected tribute.
        dpg.add_button(label="Give to the selected tribute", callback=self._on_give_selected)
        # Or to everyone.
        dpg.add_button(label="Give to every tribute", callback=self.give_all)
        # Or make it the config's opponents' program.
        dpg.add_button(label="Use as the opponents' program", callback=self._on_use_as_opponents)
        # What those do.
        dpg.add_text(
            "The first two write the program into the roster (brain 'blocks'). The third sets the config's "
            "block_program, so every 'blocks' tribute without its own program, and every opponent in a training "
            "run with brain_name 'blocks', plays it.",
            wrap=360,
            color=NOTE,
        )
        # A line.
        dpg.add_separator()
        # Save and load.
        with dpg.group(horizontal=True):
            # Save the drawing as JSON.
            dpg.add_button(
                label="Save JSON", callback=lambda: self.file_dialog(self._save, ".blocks.json", "brain.blocks.json")
            )
            # Load a JSON program.
            dpg.add_button(label="Load JSON", callback=lambda: self.file_dialog(self._load, ".blocks.json", None))
        # Export as a picture: the rules view (one row per rule) or the wiring view (every block and wire).
        with dpg.group(horizontal=True):
            # The rules.
            dpg.add_button(
                label="Export rules PNG",
                callback=lambda: self.file_dialog(lambda path: self.export(path, "rules"), ".png", "brain_rules.png"),
            )
            # The wiring.
            dpg.add_button(
                label="Export wiring PNG",
                callback=lambda: self.file_dialog(lambda path: self.export(path, "wiring"), ".png", "brain_wiring.png"),
            )
        # What the export shows.
        dpg.add_text(
            "The PNGs show the whole program at once; during a game with a blocks tribute selected they show it "
            "thinking on that tribute's last perception, with the winning rule marked.",
            wrap=360,
            color=NOTE,
        )
        # A line.
        dpg.add_separator()
        # The live trace.
        dpg.add_text("Trace (select a blocks tribute during a game)", color=GOLD)
        # Filled by `refresh`.
        dpg.add_text("", tag="block_trace", wrap=360)

    def build_window(self) -> None:
        """The floating editor window: the add-block toolbar and the node editor."""
        # A window of its own, hidden until asked for.
        with dpg.window(label="Block editor", tag="block_window", width=960, height=640, show=False, pos=(420, 60)):
            # The toolbar.
            with dpg.group(horizontal=True):
                # Which kind of block to add; the line under the toolbar says what the chosen kind does.
                dpg.add_combo(
                    list(BLOCK_KINDS),
                    default_value="input",
                    tag="block_add_kind",
                    width=120,
                    callback=lambda s, a: dpg.set_value("block_kind_about", f"{a}: {BLOCK_KINDS[a]['about']}"),
                )
                # Add one.
                dpg.add_button(label="Add block", callback=self._on_add)
                # Delete the selected blocks.
                dpg.add_button(label="Delete selected", callback=self._on_delete)
                # Lay everything out again.
                dpg.add_button(label="Tidy layout", callback=self._on_tidy)
                # Zoom out, in, and back to the dashboard's size.
                dpg.add_button(label="Zoom -", callback=lambda: self.set_zoom(self._next_zoom(-1)))
                dpg.add_button(label="Zoom +", callback=lambda: self.set_zoom(self._next_zoom(1)))
                dpg.add_button(label="100%", callback=lambda: self.set_zoom(1.0))
                # The current zoom.
                dpg.add_text("100%", tag="block_zoom")
                # The block and wire counts.
                dpg.add_text("", tag="block_summary", color=NOTE)
            # What the chosen kind does.
            dpg.add_text(f"input: {BLOCK_KINDS['input']['about']}", tag="block_kind_about", wrap=940, color=NOTE)
            # How to use it.
            dpg.add_text(
                "Drag from an output (right) to an input (left) to wire blocks; click a wire and press Delete to cut it. "
                "An unwired input reads the number typed in it. Hover a block's title row for what it does.",
                wrap=940,
                color=NOTE,
            )
            # The node editor itself; `callback` fires on a new wire, `delink_callback` on a cut one.
            dpg.add_node_editor(
                tag="block_editor", callback=self._on_link, delink_callback=self._on_delink, minimap=True, height=540
            )
        # Draw the starting program.
        self.show(self.program)

    # -------------------------------------------------------------------------------------------- drawing

    def show(self, program: BlockProgram) -> None:
        """Replace the drawing with `program`."""
        # Keep it.
        self.program = program
        # Clear the editor.
        dpg.delete_item("block_editor", children_only=True)
        # And the bookkeeping.
        self.ports.clear()
        self.widgets.clear()
        self.node_items.clear()
        self.link_items.clear()
        # Where every block goes, in the program's own (zoom 1) coordinates.
        positions = program.layout()
        # Draw every block, scaled by the zoom.
        for node_id in sorted(program.nodes):
            self._draw_node(program.nodes[node_id], positions[node_id])
        # Then every wire (both ends must exist first).
        for link in program.links:
            self._draw_link(link.src, link.src_port, link.dst, link.dst_port)
        # The counts.
        self._summarise()

    def _draw_node(self, node, pos: tuple[float, float]) -> None:
        """Draw one block: its parameters, then an attribute per input port and per output port."""
        # The block's row in the kind table.
        spec = BLOCK_KINDS[node.kind]
        # The node, labelled with its id and kind, placed at the program's coordinates scaled by the zoom.
        z = self.zoom
        item = dpg.add_node(
            label=f"{node.id}: {node.kind}", pos=(float(pos[0]) * z, float(pos[1]) * z), parent="block_editor"
        )
        # Remember which block it draws.
        self.node_items[node.id] = item
        # A static attribute holds the parameters that are not port defaults, and a tooltip saying what the kind does.
        static = dpg.add_node_attribute(attribute_type=dpg.mvNode_Attr_Static, parent=item)
        with dpg.tooltip(
            parent=dpg.add_text(
                spec["about"][:60] + ("..." if len(spec["about"]) > 60 else ""), parent=static, color=NOTE
            )
        ):
            dpg.add_text(spec["about"], wrap=360)
        # A sense block picks its perception input by name.
        if node.kind == "input":
            self.widgets[(node.id, "index")] = dpg.add_combo(
                VECTOR_NAMES, default_value=VECTOR_NAMES[int(node.params["index"])], width=int(150 * z), parent=static
            )
        # A constant is typed.
        elif node.kind == "const":
            self.widgets[(node.id, "value")] = dpg.add_input_float(
                default_value=float(node.params["value"]), width=int(100 * z), parent=static, format="%.3f"
            )
        # An action block picks its menu item by name.
        elif node.kind == "action":
            self.widgets[(node.id, "index")] = dpg.add_combo(
                list(MENU_NAMES), default_value=MENU_NAMES[int(node.params["index"])], width=int(150 * z), parent=static
            )
        # Compare, math and logic blocks pick their operator.
        if node.kind in OPERATORS:
            self.widgets[(node.id, "op")] = dpg.add_combo(
                list(OPERATORS[node.kind]), default_value=str(node.params["op"]), width=int(70 * z), parent=static
            )
        # One input attribute per input port, holding the number the port reads when nothing is wired to it.
        for port in spec["inputs"]:
            # The attribute (the pin a wire can land on).
            attribute = dpg.add_node_attribute(attribute_type=dpg.mvNode_Attr_Input, parent=item)
            # Remember which port it is.
            self.ports[attribute] = (node.id, port, "in")
            # The default number.
            self.widgets[(node.id, port)] = dpg.add_input_float(
                label=port,
                default_value=float(node.params.get(port, 0.0)),
                width=int(80 * z),
                parent=attribute,
                format="%.2f",
            )
        # One output attribute per output port.
        for port in spec["outputs"]:
            # The pin a wire can start from.
            attribute = dpg.add_node_attribute(attribute_type=dpg.mvNode_Attr_Output, parent=item)
            # Remember which port it is.
            self.ports[attribute] = (node.id, port, "out")
            # Its name.
            dpg.add_text(port, parent=attribute)

    def _draw_link(self, src: int, src_port: str, dst: int, dst_port: str) -> None:
        """Draw one wire between two ports."""
        # The output pin.
        out_attr = next(a for a, (n, p, d) in self.ports.items() if (n, p, d) == (src, src_port, "out"))
        # The input pin.
        in_attr = next(a for a, (n, p, d) in self.ports.items() if (n, p, d) == (dst, dst_port, "in"))
        # Draw and remember.
        self.link_items[dpg.add_node_link(out_attr, in_attr, parent="block_editor")] = (src, src_port, dst, dst_port)

    def _summarise(self) -> None:
        """Show the block and wire counts in the editor window."""
        # Only once the window exists (the tab can be built first).
        if dpg.does_item_exist("block_summary"):
            dpg.set_value("block_summary", BlockBrain(self.read()).describe())

    # -------------------------------------------------------------------------------------------- reading

    def read(self) -> BlockProgram:
        """The program as drawn: the widgets' values, the nodes' positions and the wires."""
        # A fresh program with the same blocks.
        program = BlockProgram()
        # Every drawn block.
        for node_id, item in self.node_items.items():
            # The block as last shown.
            old = self.program.nodes[node_id]
            # Its parameters, to be overwritten from the widgets.
            params = dict(old.params)
            # Every widget of this block.
            for (owner, name), widget in self.widgets.items():
                # Another block's widget.
                if owner != node_id:
                    continue
                # The widget's value.
                value = dpg.get_value(widget)
                # A name chosen from a list becomes its index.
                if name == "index":
                    params[name] = (VECTOR_NAMES if old.kind == "input" else list(MENU_NAMES)).index(value)
                # An operator stays a string.
                elif name == "op":
                    params[name] = str(value)
                # Everything else is a number; the widget holds a float32, so 0.6 comes back as 0.60000002 and
                # is rounded to six decimals, which makes a typed number survive the round trip exactly.
                else:
                    params[name] = round(float(value), 6)
            # Where the node sits now, back in the program's own (zoom 1) coordinates.
            pos = dpg.get_item_pos(item)
            # The block, rebuilt.
            program.nodes[node_id] = type(old)(
                node_id, old.kind, params, (float(pos[0]) / self.zoom, float(pos[1]) / self.zoom)
            )
        # The wires.
        for src, src_port, dst, dst_port in self.link_items.values():
            program.link(src, dst, dst_port, src_port)
        # Done.
        return program

    # ------------------------------------------------------------------------------------------ callbacks

    def _on_link(self, sender, app_data) -> None:
        """A wire was dragged between two attributes."""
        # The two ends, in whichever order the editor reports them.
        first, second = self.ports.get(app_data[0]), self.ports.get(app_data[1])
        # Not ours.
        if first is None or second is None:
            return
        # Output end first.
        out_end, in_end = (first, second) if first[2] == "out" else (second, first)
        # Only output to input.
        if out_end[2] != "out" or in_end[2] != "in":
            return
        # One wire per input port: cut any wire already there.
        for item, (_, _, dst, dst_port) in list(self.link_items.items()):
            if (dst, dst_port) == (in_end[0], in_end[1]):
                dpg.delete_item(item)
                del self.link_items[item]
        # A wire that would make a loop is refused.
        trial = self.read()
        trial.link(out_end[0], in_end[0], in_end[1], out_end[1])
        if len(trial.order()) != len(trial.nodes):
            self.session.status = "That wire would make a loop; a block cannot feed itself"
            return
        # Draw it.
        self._draw_link(out_end[0], out_end[1], in_end[0], in_end[1])
        # The counts.
        self._summarise()

    def _on_delink(self, sender, app_data) -> None:
        """A wire was deleted in the editor."""
        # Forget it.
        self.link_items.pop(app_data, None)
        # Remove it.
        dpg.delete_item(app_data)
        # The counts.
        self._summarise()

    def _on_add(self) -> None:
        """Add a block of the chosen kind at the top left."""
        # Read the drawing so the new block gets the next id.
        program = self.read()
        # Add it.
        node_id = program.add(dpg.get_value("block_add_kind"), pos=(20.0, 20.0))
        # Keep the program and draw the one new node.
        self.program = program
        self._draw_node(program.nodes[node_id], (20.0, 20.0))
        # The counts.
        self._summarise()

    def _on_delete(self) -> None:
        """Delete the selected blocks and their wires."""
        # The selected node items.
        selected = set(dpg.get_selected_nodes("block_editor"))
        # Nothing selected.
        if not selected:
            return
        # Read the drawing.
        program = self.read()
        # Remove every selected block.
        for node_id, item in list(self.node_items.items()):
            if item in selected:
                program.remove(node_id)
        # Redraw.
        self.show(program)

    def _next_zoom(self, step: int) -> float:
        """The zoom level one step up or down from the current one (clamped at the ends)."""
        # The nearest level to the current zoom, then one step along.
        nearest = min(range(len(ZOOM_LEVELS)), key=lambda i: abs(ZOOM_LEVELS[i] - self.zoom))
        return ZOOM_LEVELS[max(0, min(len(ZOOM_LEVELS) - 1, nearest + step))]

    def set_zoom(self, zoom: float) -> None:
        """Redraw the program at a zoom: spacing and widths scale, and the window's font when a font file is known."""
        # Read the drawing first so edits and positions survive.
        program = self.read()
        # The new zoom.
        self.zoom = float(zoom)
        # The window's font, made once per size when a font file is known.
        if self.font_path is not None and dpg.does_item_exist("block_window"):
            size = int(round(BASE_FONT_SIZE * self.zoom))
            if size not in self.fonts:
                with dpg.font_registry():
                    self.fonts[size] = dpg.add_font(self.font_path, size)
            dpg.bind_item_font("block_window", self.fonts[size])
        # The readout.
        if dpg.does_item_exist("block_zoom"):
            dpg.set_value("block_zoom", f"{self.zoom:.0%}")
        # Redraw.
        self.show(program)

    def export(self, path: str, view: str = "rules") -> None:
        """Write the program as a PNG: the rules view or the wiring view, thinking on the selected tribute if one plays."""
        # A usable program.
        program = self._checked()
        if program is None:
            return
        # The selected blocks tribute's last perception, if a game is live.
        vector = None
        game, pid = self.session.game, self.session.selected_id
        if game is not None and pid is not None and pid in game.player_by_id:
            player = game.player_by_id[pid]
            if isinstance(player.brain, BlockBrain) and player.last_perception is not None:
                vector = player.last_perception.to_vector()
        # Draw; a view name that is neither is a programming mistake worth a clear message.
        if view not in ("rules", "wiring"):
            raise ValueError(f"unknown view {view!r}: use 'rules' or 'wiring'")
        draw = block_diagram if view == "wiring" else rule_diagram
        draw(program, path, title=f"{len(program.nodes)} blocks", vector=vector)
        # Say so.
        self.session.status = f"Exported the {view} view to {path}"

    def _on_tidy(self) -> None:
        """Lay every block out again by depth."""
        # Read the drawing.
        program = self.read()
        # Drop the positions.
        for node in program.nodes.values():
            node.pos = None
        # Redraw with the automatic layout.
        self.show(program)

    def load_preset(self, name: str | None = None) -> None:
        """Replace the drawing with a preset (the combo's choice when no name is given)."""
        # Which one.
        name = name or dpg.get_value("block_preset")
        # A fresh copy of it.
        self.show(preset(name))
        # The combo shows it.
        dpg.set_value("block_preset", name)
        # Say so.
        self.session.status = f"Loaded the {name} preset"

    def _checked(self) -> BlockProgram | None:
        """The drawn program, validated; None (with a status message) when it is not usable."""
        # Read it.
        program = self.read()
        # Check it.
        try:
            program.validate()
        except ValueError as error:
            self.session.status = f"The program is not usable: {error}"
            return None
        # Usable.
        return program

    def _on_give_selected(self) -> None:
        """Write the program into the selected tribute's roster entry."""
        # The selected tribute, if any.
        spec = self.session.tribute(self.session.selected_id) if self.session.selected_id is not None else None
        # Need one.
        if spec is None:
            self.session.status = "Select a tribute first"
            return
        # And a usable program.
        program = self._checked()
        if program is None:
            return
        # The roster carries the program as the tribute's genome.
        spec.brain_name, spec.genome = "blocks", program.to_dict()
        # The table shows it.
        self.on_roster_changed()
        # Say so.
        self.session.status = f"{spec.name} now runs the block program"

    def give_all(self) -> None:
        """Write the program into every roster entry."""
        # A usable program.
        program = self._checked()
        if program is None:
            return
        # Every tribute.
        for spec in self.session.tributes:
            spec.brain_name, spec.genome = "blocks", program.to_dict()
        # The table shows it.
        self.on_roster_changed()
        # Say so.
        self.session.status = "Every tribute now runs the block program"

    def _on_use_as_opponents(self) -> None:
        """Set the program as the config's default block program and make blocks the default brain."""
        # A usable program.
        program = self._checked()
        if program is None:
            return
        # The config's program and default brain.
        self.session.config.block_program = program.to_dict()
        self.session.config.brain_name = "blocks"
        # The Brains tab's combo shows it.
        if dpg.does_item_exist("cfg_brain"):
            dpg.set_value("cfg_brain", "blocks")
        # Say so.
        self.session.status = "The config's opponents now run the block program"

    def _save(self, path: str) -> None:
        """Save the drawn program as JSON."""
        # A usable program.
        program = self._checked()
        if program is None:
            return
        # Write it.
        program.save(path)
        # Say so.
        self.session.status = f"Saved the block program to {path}"

    def _load(self, path: str) -> None:
        """Load a JSON program into the editor."""
        # Checked on load; a bad file raises and the file dialog shows the error.
        self.show(BlockProgram.load(path))
        # Say so.
        self.session.status = f"Loaded the block program from {path}"

    # ------------------------------------------------------------------------------------------- refresh

    def refresh(self) -> None:
        """Show what the selected tribute's block brain computed on its last perception."""
        # The live game and the selection.
        game, pid = self.session.game, self.session.selected_id
        # Need both, and the tribute must be in the game.
        if game is None or pid is None or pid not in game.player_by_id:
            dpg.set_value("block_trace", "")
            return
        # The tribute.
        player = game.player_by_id[pid]
        # Need a block brain that has perceived something.
        if not isinstance(player.brain, BlockBrain) or player.last_perception is None:
            dpg.set_value("block_trace", "")
            return
        # The program's rules with the score each reached on this perception, so the trace reads as the strategy
        # rather than as 180 block values; the rule that won is marked.
        program = player.brain.program
        values = program.evaluate(player.last_perception.to_vector())
        proposals = program.proposals(player.last_perception.to_vector())
        winner = max(proposals)[2] if proposals else None
        lines = []
        for part in program.rule_parts():
            # The sentence and the score reached.
            when = (
                f" when {(' ' + part['joiner'] + ' ').join(t for t, _, _ in part['conditions'])}"
                if part["conditions"]
                else ""
            )
            mark = ">> " if part["proposal"] == winner else "   "
            lines.append(f"{mark}{part['name']} = {values[part['proposal']]:.2f}{when}")
        # The action that won.
        chosen = "" if player.brain.last_index is None else f"chosen: {MENU_NAMES[player.brain.last_index]}"
        # Show.
        dpg.set_value("block_trace", "\n".join([chosen, *lines]))
