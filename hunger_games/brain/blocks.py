"""brain/blocks.py - a brain built from logic blocks, the way the "7 devs simulate survival" video builds its bots.

In that video each developer snaps blocks together like digital Lego: a few blocks that sense the world, blocks
that compare and combine what was sensed, and one block that decides what the character does. No weights, no
training: the rules are written by hand and can be read back by anyone. This file is the same idea for a tribute.
A *program* is a small graph of *nodes* joined by *links*. Sense nodes read one slot of the perception vector
(`VECTOR_NAMES` in perception.py), processing nodes compare, do arithmetic and logic, and action nodes propose
one item of the 16-item action menu (`MENU_NAMES` in brain/neural.py) with a score. Every tick the brain evaluates
the graph on the current perception and takes the action with the highest score.

Three things make this more than a toy. First, a program is plain data (`to_dict`), so it can be saved as JSON,
built in the dashboard's node editor (ui/block_editor.py) and handed to any tribute as its brain. Second, every
unconnected number in a program is a gene (`genome`), so the genetic algorithm can tune a hand-written strategy
without changing its shape. Third, three presets (`PRESETS`) give the experiments readable archetype opponents
(a survivor, a coward, a brawler) whose behaviour is known by construction rather than measured after the fact.
"""

# Dataclasses for the nodes and links, JSON for saving, deque for the topological order.
import json
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

# numpy for the perception vector and the scores.
import numpy as np

# The compass directions, in the order of the action menu's eight move items.
from hunger_games.actions import DIRECTIONS, Action, ActionType

# The base class every brain follows.
from hunger_games.brain.base import Brain

# The action menu: its size, its names, the index of the first move item, and the index-to-action conversion.
from hunger_games.brain.neural import FIRST_MOVE_INDEX, MENU_NAMES, MENU_SIZE, NeuralBrain, softmax

# The perception, its vector size and the name of every slot.
from hunger_games.perception import VECTOR_NAMES, VECTOR_SIZE, Perception

# ---------------------------------------------------------------------------------------------- the block kinds
# Every kind of block: its input ports, its output ports, its parameters and a one-line description. The editor
# reads this table to draw a node, and `BlockProgram.validate` reads it to refuse a program that uses a port that
# does not exist. Parameters named after an input port are the value that port reads when nothing is linked to it.
BLOCK_KINDS: dict[str, dict] = {
    # A sense block: one slot of the perception vector, by index.
    "input": {
        "inputs": (),
        "outputs": ("value",),
        "params": {"index": 0},
        "about": "One of the 50 perception inputs, scaled to about -1..1 (see the Brains tab for the list).",
    },
    # A number.
    "const": {
        "inputs": (),
        "outputs": ("value",),
        "params": {"value": 0.0},
        "about": "A fixed number.",
    },
    # Compare two numbers: 1 when the comparison holds, 0 when it does not.
    "compare": {
        "inputs": ("a", "b"),
        "outputs": ("value",),
        "params": {"op": "<", "a": 0.0, "b": 0.0},
        "about": "1 if a <op> b, else 0.",
    },
    # Arithmetic on two numbers.
    "math": {
        "inputs": ("a", "b"),
        "outputs": ("value",),
        "params": {"op": "+", "a": 0.0, "b": 0.0},
        "about": "a <op> b: + - * / min max (a / 0 is 0).",
    },
    # Boolean logic; anything above 0.5 counts as true.
    "logic": {
        "inputs": ("a", "b"),
        "outputs": ("value",),
        "params": {"op": "and", "a": 0.0, "b": 0.0},
        "about": "and, or, xor of a and b, or not a (true means above 0.5).",
    },
    # Choose between two numbers.
    "select": {
        "inputs": ("if", "then", "else"),
        "outputs": ("value",),
        "params": {"if": 0.0, "then": 1.0, "else": 0.0},
        "about": "then if the condition is true, else otherwise.",
    },
    # Propose one menu item with a score; the highest-scoring proposal is taken.
    "action": {
        "inputs": ("score",),
        "outputs": (),
        "params": {"index": 0, "score": 0.0},
        "about": "Propose one of the 16 menu actions with a score.",
    },
    # Propose a step in the compass direction nearest to (dx, dy), with a score.
    "move_toward": {
        "inputs": ("dx", "dy", "score"),
        "outputs": (),
        "params": {"dx": 0.0, "dy": 0.0, "score": 0.0},
        "about": "Propose a step toward (dx, dy), e.g. the water direction inputs.",
    },
}
# The operators each operator-carrying kind accepts, in the order the editor lists them.
OPERATORS: dict[str, tuple[str, ...]] = {
    "compare": ("<", "<=", ">", ">=", "==", "!="),
    "math": ("+", "-", "*", "/", "min", "max"),
    "logic": ("and", "or", "xor", "not"),
}
# Menu indices of the simple actions, by name, so presets read as words rather than numbers.
MENU_INDEX: dict[str, int] = {name: index for index, name in enumerate(MENU_NAMES)}
# Perception slots by name, for the same reason.
INPUT_INDEX: dict[str, int] = {name: index for index, name in enumerate(VECTOR_NAMES)}


@dataclass
class Node:
    """One block: its kind, its parameters and where the editor draws it."""

    # A number unique within the program.
    id: int
    # One of `BLOCK_KINDS`.
    kind: str
    # The parameters: an input index, an operator, a menu index, and the default of every unlinked input port.
    params: dict = field(default_factory=dict)
    # The editor position (x, y); None lets the editor lay the node out by depth.
    pos: tuple[float, float] | None = None


@dataclass(frozen=True)
class Link:
    """One wire from an output port to an input port."""

    # The node whose output feeds the wire.
    src: int
    # That node's output port name.
    src_port: str
    # The node whose input the wire feeds.
    dst: int
    # That node's input port name.
    dst_port: str


def _truthy(value: float) -> bool:
    """A number read as a boolean: anything above one half is true."""
    # Compare blocks output exactly 0 or 1, so the midpoint is a safe cut.
    return value > 0.5


def _apply(kind: str, op: str, a: float, b: float) -> float:
    """Evaluate one two-input operator."""
    # Comparisons give 1 or 0.
    if kind == "compare":
        return float(
            {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b, "==": a == b, "!=": a != b}[op],
        )
    # Arithmetic; a division by zero reads as zero rather than crashing a game.
    if kind == "math":
        if op == "/":
            return 0.0 if b == 0.0 else a / b
        return {"+": a + b, "-": a - b, "*": a * b, "min": min(a, b), "max": max(a, b)}[op]
    # Logic, on the truthiness of each input.
    ta, tb = _truthy(a), _truthy(b)
    return float({"and": ta and tb, "or": ta or tb, "xor": ta != tb, "not": not ta}[op])


def direction_toward(dx: float, dy: float) -> int | None:
    """The index into `DIRECTIONS` of the compass step closest to (dx, dy), or None when there is no direction."""
    # No direction at all: nothing to step toward.
    if dx == 0.0 and dy == 0.0:
        return None
    # The direction whose unit vector points most the same way (the largest dot product).
    best, best_dot = 0, -np.inf
    for index, (sx, sy) in enumerate(DIRECTIONS):
        dot = (dx * sx + dy * sy) / float(np.hypot(sx, sy))
        if dot > best_dot:
            best, best_dot = index, dot
    # Done.
    return best


class BlockProgram:
    """A graph of blocks: the nodes, the links, and how to evaluate them on a perception vector."""

    def __init__(self, nodes: list[Node] | None = None, links: list[Link] | None = None) -> None:
        """Start with the given nodes and links (or an empty program)."""
        # The nodes, by id.
        self.nodes: dict[int, Node] = {node.id: node for node in (nodes or [])}
        # The links, in the order they were added.
        self.links: list[Link] = list(links or [])

    # ------------------------------------------------------------------------------------------ building

    def add(self, kind: str, pos: tuple[float, float] | None = None, **params) -> int:
        """Add a block of `kind` with the given parameters (the rest take their defaults); return its id."""
        # Unknown kinds are a mistake worth reporting clearly.
        if kind not in BLOCK_KINDS:
            raise KeyError(f"unknown block kind {kind!r}: use one of {', '.join(BLOCK_KINDS)}")
        # The next free id.
        node_id = max(self.nodes, default=-1) + 1
        # Defaults first, then what the caller gave.
        merged = dict(BLOCK_KINDS[kind]["params"])
        merged.update(params)
        # Store.
        self.nodes[node_id] = Node(node_id, kind, merged, pos)
        # Done.
        return node_id

    def link(self, src: int, dst: int, dst_port: str, src_port: str = "value") -> None:
        """Wire `src`'s output into `dst`'s input port, replacing any wire already on that port."""
        # One wire per input port.
        self.links = [link for link in self.links if not (link.dst == dst and link.dst_port == dst_port)]
        # Add the new one.
        self.links.append(Link(src, src_port, dst, dst_port))

    def unlink(self, dst: int, dst_port: str) -> None:
        """Remove the wire on an input port, if any."""
        # Keep everything else.
        self.links = [link for link in self.links if not (link.dst == dst and link.dst_port == dst_port)]

    def remove(self, node_id: int) -> None:
        """Remove a block and every wire touching it."""
        # The node.
        self.nodes.pop(node_id, None)
        # Its wires.
        self.links = [link for link in self.links if link.src != node_id and link.dst != node_id]

    def rule(
        self,
        conditions: list[tuple[str, str, float | str]],
        action: str | int,
        score: float,
        toward: tuple[str, str] | None = None,
        urgency: str | None = None,
    ) -> int:
        """Add a readable rule: when every (input name, operator, threshold) holds, propose `action` with `score`.

        Each condition becomes a compare block on one input; a threshold that names another input compares the
        two inputs (`("weapon quality", ">=", "threat level")`). The conditions are joined with `and` blocks; the
        result is multiplied by `score` and wired into an action block. With no conditions the action is proposed
        with `score` always, which is how a preset says "otherwise, rest". With `toward` naming two direction
        inputs (for example water dx and water dy) the proposal is a `move_toward` block fed by them instead.
        With `urgency` naming a bar (thirst, hunger, health) the score is also multiplied by one minus that bar,
        so an emptier bar proposes harder, which is the voting brain's urgency in blocks.
        """
        # The action block: a menu name or a menu index (unused for a move toward a direction).
        index = 0 if toward is not None else (MENU_INDEX[action] if isinstance(action, str) else int(action))
        # The AND of every condition, built left to right.
        gate: int | None = None
        for name, op, threshold in conditions:
            # The sense block and its comparison against the threshold.
            sense = self.add("input", index=INPUT_INDEX[name] if isinstance(name, str) else int(name))
            test = self.add("compare", op=op, b=0.0 if isinstance(threshold, str) else float(threshold))
            self.link(sense, test, "a")
            # A threshold that names an input: compare the two inputs.
            if isinstance(threshold, str):
                self.link(self.add("input", index=INPUT_INDEX[threshold]), test, "b")
            # Join with the gate so far.
            if gate is None:
                gate = test
            else:
                joined = self.add("logic", op="and")
                self.link(gate, joined, "a")
                self.link(test, joined, "b")
                gate = joined
        # The urgency: one minus the named bar, multiplied into the gate (or standing alone as the gate).
        if urgency is not None:
            bar = self.add("input", index=INPUT_INDEX[urgency])
            inverted = self.add("math", op="-", a=1.0)
            self.link(bar, inverted, "b")
            if gate is None:
                gate = inverted
            else:
                scaled = self.add("math", op="*")
                self.link(gate, scaled, "a")
                self.link(inverted, scaled, "b")
                gate = scaled
        # The proposal: a step toward two direction inputs, or a menu action; scored by the gate, or always.
        typed = float(score) if gate is None else 0.0
        if toward is not None:
            act = self.add("move_toward", score=typed)
            for port, name in zip(("dx", "dy"), toward, strict=True):
                self.link(self.add("input", index=INPUT_INDEX[name]), act, port)
        else:
            act = self.add("action", index=index, score=typed)
        if gate is not None:
            scale = self.add("math", op="*", b=float(score))
            self.link(gate, scale, "a")
            self.link(scale, act, "score")
        # Done.
        return act

    # ------------------------------------------------------------------------------------------ checking

    def validate(self) -> None:
        """Raise ValueError for an unknown kind, a bad port, a dangling wire, an out-of-range index or a cycle."""
        # Every node.
        for node in self.nodes.values():
            if node.kind not in BLOCK_KINDS:
                raise ValueError(f"block {node.id}: unknown kind {node.kind!r}")
            if node.kind == "input" and not 0 <= int(node.params.get("index", 0)) < VECTOR_SIZE:
                raise ValueError(f"block {node.id}: input index {node.params.get('index')} is not 0..{VECTOR_SIZE - 1}")
            if node.kind == "action" and not 0 <= int(node.params.get("index", 0)) < MENU_SIZE:
                raise ValueError(f"block {node.id}: action index {node.params.get('index')} is not 0..{MENU_SIZE - 1}")
            if node.kind in OPERATORS and node.params.get("op") not in OPERATORS[node.kind]:
                raise ValueError(f"block {node.id}: {node.kind} has no operator {node.params.get('op')!r}")
        # Every wire.
        for link in self.links:
            if link.src not in self.nodes or link.dst not in self.nodes:
                raise ValueError(f"wire {link} touches a block that does not exist")
            if link.src_port not in BLOCK_KINDS[self.nodes[link.src].kind]["outputs"]:
                raise ValueError(f"block {link.src} has no output {link.src_port!r}")
            if link.dst_port not in BLOCK_KINDS[self.nodes[link.dst].kind]["inputs"]:
                raise ValueError(f"block {link.dst} has no input {link.dst_port!r}")
        # A cycle leaves nodes unordered.
        if len(self.order()) != len(self.nodes):
            raise ValueError("the wires form a loop; a block cannot feed itself")

    def order(self) -> list[int]:
        """Node ids in an order where every wire runs from an earlier node to a later one (Kahn's algorithm)."""
        # How many wires feed each node, and whom each node feeds.
        incoming = {node_id: 0 for node_id in self.nodes}
        feeds: dict[int, list[int]] = {node_id: [] for node_id in self.nodes}
        for link in self.links:
            if link.src in self.nodes and link.dst in self.nodes:
                incoming[link.dst] += 1
                feeds[link.src].append(link.dst)
        # Start from the nodes nothing feeds, lowest id first so the order is stable.
        ready = deque(sorted(node_id for node_id, count in incoming.items() if count == 0))
        ordered: list[int] = []
        while ready:
            node_id = ready.popleft()
            ordered.append(node_id)
            # Each node this one feeds is ready once all its feeders are placed.
            for other in feeds[node_id]:
                incoming[other] -= 1
                if incoming[other] == 0:
                    ready.append(other)
        # Nodes on a loop never become ready and are left out.
        return ordered

    def depths(self) -> dict[int, int]:
        """How many wires separate each node from the senses: 0 for a node nothing feeds (the editor's columns)."""
        # Walk in topological order; a node's depth is one more than its deepest feeder.
        depth = {node_id: 0 for node_id in self.nodes}
        for node_id in self.order():
            for link in self.links:
                if link.dst == node_id and link.src in depth:
                    depth[node_id] = max(depth[node_id], depth[link.src] + 1)
        # Done.
        return depth

    def layout(
        self, column: float = 230.0, row: float = 120.0, margin: float = 20.0, keep_positions: bool = True
    ) -> dict[int, tuple[float, float]]:
        """A position for every block: its own if it has one, else one column per depth with blocks stacked in id order.

        The editor draws with this and keeps the positions a user set; the diagram passes `keep_positions=False`
        because it works on a unit grid, and a saved editor position is in pixels (a 1,000-pixel coordinate read
        as 1,000 grid columns once made a figure too large to render).
        """
        # Depth of every block (0 for a sense block or a constant, more for blocks fed by them).
        depth = self.depths()
        # Which proposal each block ends up feeding, so a rule's blocks sit in one horizontal band rather than
        # interleaved with the next rule's.
        sink = self.sinks()
        # The blocks of each rule, in id order: a rule is everything that drains into one proposal.
        groups: dict[int, list[int]] = {}
        for node_id in sorted(self.nodes):
            groups.setdefault(sink[node_id], []).append(node_id)
        # The positions.
        positions: dict[int, tuple[float, float]] = {}
        # Each rule takes a horizontal band of rows, as tall as its fullest column, so rules never interleave.
        band_top = 0
        for sink_id in sorted(groups):
            # How many of this rule's blocks are already in each column.
            filled: dict[int, int] = {}
            for node_id in groups[sink_id]:
                # Its column is its depth; a block the user placed stays where it was but still takes a row of the
                # band, so an automatically placed neighbour is not drawn on top of it.
                node = self.nodes[node_id]
                depth_here = depth[node_id]
                if node.pos is not None and keep_positions:
                    positions[node_id] = node.pos
                else:
                    positions[node_id] = (
                        margin + depth_here * column,
                        margin + (band_top + filled.get(depth_here, 0)) * row,
                    )
                filled[depth_here] = filled.get(depth_here, 0) + 1
            # The next rule starts below this one's tallest column.
            band_top += max(filled.values(), default=0)
        # Done.
        return positions

    def sinks(self) -> dict[int, int]:
        """For every block, the lowest-numbered proposal (action or move block) downstream of it: its rule.

        A proposal is its own sink; a block feeding nothing is too. The layout bands blocks by sink and `rules`
        reads a rule back from everything that drains into one proposal.
        """
        # Walk from the proposals backwards: a block's sink is the smallest sink among the blocks it feeds.
        sink = {node_id: node_id for node_id in self.nodes}
        for node_id in reversed(self.order()):
            fed = [sink[link.dst] for link in self.links if link.src == node_id and link.dst in sink]
            if fed:
                sink[node_id] = min(fed)
        # Done.
        return sink

    def ancestors(self, node_id: int) -> set[int]:
        """Every block upstream of `node_id`: the blocks whose values can reach it through the wires."""
        # Walk the wires backwards from the block.
        found: set[int] = set()
        pending = [node_id]
        while pending:
            current = pending.pop()
            for link in self.links:
                if link.dst == current and link.src not in found and link.src in self.nodes:
                    found.add(link.src)
                    pending.append(link.src)
        # Done.
        return found

    def rule_parts(self) -> list[dict]:
        """Every proposal read back from the wires as a rule: the pieces `rules` and the rules diagram are built from.

        Each entry has `proposal` (the block id), `name` (the menu action or "step toward (...)"), `score` (the
        typed score, or the typed `b` of the `*` block feeding it), `urgency` (the bar a `1 - bar` block on the
        score's own chain scales it by, or ""), `conditions` (a list of `(text, compare block id, input name)`
        for compare blocks with a sense block on `a`), `joiner` ("or" when an or block takes part, else "and")
        and `leftovers` (the labels of blocks the sentence could not read, so nothing is hidden). A rule's blocks
        are everything upstream of its proposal (`ancestors`), so a block wired into two proposals is read in
        both rules.
        """
        # What feeds each input port.
        feeding = {(link.dst, link.dst_port): link.src for link in self.links}
        # One entry per proposal, lowest id first.
        parts = []
        for node_id in sorted(self.nodes):
            # Only proposals get an entry.
            node = self.nodes[node_id]
            if node.kind not in ("action", "move_toward"):
                continue
            # The blocks of this rule: everything upstream of the proposal.
            members = sorted(self.ancestors(node_id))
            # The proposal's name.
            if node.kind == "action":
                name = MENU_NAMES[int(node.params["index"])]
            else:
                toward = [self.label(feeding[(node_id, p)]) for p in ("dx", "dy") if (node_id, p) in feeding]
                name = f"step toward ({', '.join(toward)})" if toward else "step toward (nothing wired)"
            # The score: typed, or the multiplier of the `*` block on the score port.
            score = float(node.params.get("score", 0.0))
            scorer = feeding.get((node_id, "score"))
            if scorer is not None and self.nodes[scorer].kind == "math" and self.nodes[scorer].params["op"] == "*":
                score = float(self.nodes[scorer].params.get("b", 0.0))
            # The urgency, if any: a `1 - bar` block on the score's own chain (feeding the scorer's `a` directly,
            # or either side of a `*` block that does), so a subtraction used inside a condition is not mistaken.
            urgency, urgency_block = "", None
            chain = [feeding[(scorer, "a")]] if scorer is not None and (scorer, "a") in feeding else []
            if chain and self.nodes[chain[0]].kind == "math" and self.nodes[chain[0]].params["op"] == "*":
                chain = [feeding[(chain[0], port)] for port in ("a", "b") if (chain[0], port) in feeding]
            for other in chain:
                member = self.nodes[other]
                inverted = member.kind == "math" and member.params["op"] == "-" and (other, "b") in feeding
                if inverted and (other, "a") not in feeding and float(member.params.get("a", 0.0)) == 1.0:
                    urgency, urgency_block = self.label(feeding[(other, "b")]), other
            # The conditions: compare blocks whose `a` is a sense block.
            conditions = []
            for other in members:
                member = self.nodes[other]
                sensed = (other, "a") in feeding and self.nodes[feeding[(other, "a")]].kind == "input"
                if member.kind == "compare" and sensed:
                    # The right-hand side: a wired block's label or the typed number.
                    if (other, "b") in feeding:
                        right = self.label(feeding[(other, "b")])
                    else:
                        right = f"{float(member.params.get('b', 0.0)):g}"
                    left = self.label(feeding[(other, "a")])
                    conditions.append((f"{left} {member.params['op']} {right}", other, left))
            # How they are joined: "or" if any or block takes part, else "and".
            logic_ops = {self.nodes[o].params["op"] for o in members if self.nodes[o].kind == "logic"}
            joiner = "or" if "or" in logic_ops else "and"
            # Exactly the blocks the sentence read: the condition compares with their sense and typed-or-constant
            # sides, the and/or blocks joining them, the score chain (the scorer, its `*` combiner, the urgency's
            # `-` block and bar) and a move block's two direction inputs. Nothing else counts as read.
            readable: set[int] = set()
            for _, block, _ in conditions:
                readable.add(block)
                readable.add(feeding[(block, "a")])
                if (block, "b") in feeding and self.nodes[feeding[(block, "b")]].kind in ("input", "const"):
                    readable.add(feeding[(block, "b")])
            readable |= {
                o for o in members if self.nodes[o].kind == "logic" and self.nodes[o].params["op"] in ("and", "or")
            }
            if scorer is not None:
                readable.add(scorer)
                if (scorer, "a") in feeding and self.nodes[feeding[(scorer, "a")]].params.get("op") == "*":
                    readable.add(feeding[(scorer, "a")])
            if urgency_block is not None:
                readable.add(urgency_block)
                readable.add(feeding[(urgency_block, "b")])
            if node.kind == "move_toward":
                readable |= {feeding[(node_id, port)] for port in ("dx", "dy") if (node_id, port) in feeding}
            # Anything else is named as it is, so nothing is hidden.
            leftovers = [self.label(o) for o in members if o not in readable]
            # The entry.
            parts.append(
                {
                    "proposal": node_id,
                    "name": name,
                    "score": score,
                    "urgency": urgency,
                    "conditions": conditions,
                    "joiner": joiner,
                    "leftovers": leftovers,
                }
            )
        # Done.
        return parts

    def rules(self) -> list[str]:
        """One sentence per proposal, read back from the wires: `flee (score 4) when health < 0.4 and threat distance < 1`.

        Built from `rule_parts`: the score with its urgency (`score 3 x (1 - thirst)`), the conditions joined by
        "and" or "or", "always" with none, and anything unreadable listed after "also" so a hand-wired program
        still gets an honest line.
        """
        # One sentence per entry.
        sentences = []
        for part in self.rule_parts():
            # The score, with its urgency.
            score = f"score {part['score']:g}" + (f" x (1 - {part['urgency']})" if part["urgency"] else "")
            # The conditions.
            when = (
                f" when {(' ' + part['joiner'] + ' ').join(text for text, _, _ in part['conditions'])}"
                if part["conditions"]
                else " always"
            )
            # The leftovers.
            extra = f" [also: {', '.join(part['leftovers'])}]" if part["leftovers"] else ""
            # The sentence.
            sentences.append(f"{part['name']} ({score}){when}{extra}")
        # Done.
        return sentences

    def label(self, node_id: int) -> str:
        """A short human label for one block: the input's name, the operator with its typed numbers, the action."""
        # The block and what is wired into it.
        node = self.nodes[node_id]
        wired = {link.dst_port for link in self.links if link.dst == node_id}
        # The typed (unwired) port numbers, so a diagram shows the thresholds.
        typed = " ".join(
            f"{port}={float(node.params.get(port, 0.0)):g}"
            for port in BLOCK_KINDS[node.kind]["inputs"]
            if port not in wired and node.kind != "select"
        )
        # By kind.
        if node.kind == "input":
            return VECTOR_NAMES[int(node.params["index"])]
        if node.kind == "const":
            return f"{float(node.params['value']):g}"
        if node.kind == "action":
            return f"{MENU_NAMES[int(node.params['index'])]} {typed}".strip()
        if node.kind == "move_toward":
            return f"move toward {typed}".strip()
        if node.kind in OPERATORS:
            return f"{node.params['op']} {typed}".strip()
        # A select block.
        return "select"

    # ------------------------------------------------------------------------------------------ running

    def evaluate(self, vector: np.ndarray) -> dict[int, float]:
        """The output value of every block on one perception vector (action blocks report their score).

        Assumes a validated program: on a loop the blocks left out of the order are never computed, and a wire
        from one reads as the port's typed default. `BlockBrain` and `from_dict` validate first.
        """
        # What feeds each input port.
        feeding = {(link.dst, link.dst_port): (link.src, link.src_port) for link in self.links}
        # Values, filled in topological order.
        values: dict[int, float] = {}

        # Read one input port: the wired value if there is a wire, else the port's own default parameter.
        def read(node: Node, port: str) -> float:
            source = feeding.get((node.id, port))
            if source is not None and source[0] in values:
                return values[source[0]]
            return float(node.params.get(port, 0.0))

        # Each node in order.
        for node_id in self.order():
            node = self.nodes[node_id]
            if node.kind == "input":
                values[node_id] = float(vector[int(node.params["index"])])
            elif node.kind == "const":
                values[node_id] = float(node.params["value"])
            elif node.kind in ("compare", "math", "logic"):
                values[node_id] = _apply(node.kind, node.params["op"], read(node, "a"), read(node, "b"))
            elif node.kind == "select":
                values[node_id] = read(node, "then") if _truthy(read(node, "if")) else read(node, "else")
            else:
                # An action or a move proposal: its value is its score.
                values[node_id] = read(node, "score")
        # Done.
        return values

    def proposals(self, vector: np.ndarray) -> list[tuple[float, int, int]]:
        """Every (score, menu index, block id) the action blocks propose on one perception vector."""
        # The values.
        values = self.evaluate(vector)
        # One proposal per action block.
        out: list[tuple[float, int, int]] = []
        for node in self.nodes.values():
            if node.kind == "action":
                out.append((values[node.id], int(node.params["index"]), node.id))
            elif node.kind == "move_toward":
                # The step toward the node's (dx, dy) inputs; no direction proposes nothing.
                feeding = {(link.dst, link.dst_port): link.src for link in self.links if link.dst == node.id}
                dx = values[feeding[(node.id, "dx")]] if (node.id, "dx") in feeding else float(node.params["dx"])
                dy = values[feeding[(node.id, "dy")]] if (node.id, "dy") in feeding else float(node.params["dy"])
                step = direction_toward(dx, dy)
                if step is not None:
                    out.append((values[node.id], FIRST_MOVE_INDEX + step, node.id))
        # Done.
        return out

    def scores(self, vector: np.ndarray) -> np.ndarray:
        """One score per menu item: the best proposal for each, minus infinity for items nothing proposes."""
        # Nothing proposed yet.
        scores = np.full(MENU_SIZE, -np.inf)
        # The best proposal per item.
        for score, index, _ in self.proposals(vector):
            scores[index] = max(scores[index], score)
        # Done.
        return scores

    def explain(self, vector: np.ndarray) -> list[str]:
        """One line per block with its value on this vector, in evaluation order (the editor's trace)."""
        # The values.
        values = self.evaluate(vector)
        # One line each.
        lines = []
        for node_id in self.order():
            node = self.nodes[node_id]
            if node.kind == "input":
                label = f"input {VECTOR_NAMES[int(node.params['index'])]}"
            elif node.kind in ("action",):
                label = f"action {MENU_NAMES[int(node.params['index'])]}"
            elif node.kind in OPERATORS:
                label = f"{node.kind} {node.params['op']}"
            else:
                label = node.kind
            lines.append(f"{node_id}: {label} = {values[node_id]:.2f}")
        # Done.
        return lines

    # ------------------------------------------------------------------------------------------ genes

    def gene_slots(self) -> list[tuple[int, str]]:
        """Every tunable number as (block id, parameter name): constants and the defaults of unwired input ports."""
        # What is wired.
        wired = {(link.dst, link.dst_port) for link in self.links}
        # In id order, then port order, so the genome has a stable layout.
        slots: list[tuple[int, str]] = []
        for node_id in sorted(self.nodes):
            node = self.nodes[node_id]
            if node.kind == "const":
                slots.append((node_id, "value"))
            for port in BLOCK_KINDS[node.kind]["inputs"]:
                if (node_id, port) not in wired:
                    slots.append((node_id, port))
        # Done.
        return slots

    # ------------------------------------------------------------------------------------------ saving

    def to_dict(self) -> dict:
        """The program as plain data (JSON-friendly)."""
        # Nodes then wires.
        return {
            "nodes": [
                {"id": n.id, "kind": n.kind, "params": dict(n.params), "pos": None if n.pos is None else list(n.pos)}
                for n in self.nodes.values()
            ],
            "links": [[link.src, link.src_port, link.dst, link.dst_port] for link in self.links],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BlockProgram":
        """Rebuild a program from `to_dict`'s data, checking it."""
        # Nodes.
        nodes = [
            Node(
                int(n["id"]),
                str(n["kind"]),
                dict(n.get("params", {})),
                None if n.get("pos") is None else (float(n["pos"][0]), float(n["pos"][1])),
            )
            for n in data.get("nodes", [])
        ]
        # Wires.
        links = [Link(int(a), str(b), int(c), str(d)) for a, b, c, d in data.get("links", [])]
        # Build and check.
        program = cls(nodes, links)
        program.validate()
        return program

    def save(self, path: str | Path) -> Path:
        """Write the program as JSON."""
        # Pretty-printed so it can be read and edited by hand.
        path = Path(path)
        path.write_text(json.dumps(self.to_dict(), indent=2))
        return path

    @classmethod
    def load(cls, path: str | Path) -> "BlockProgram":
        """Read a program written by `save`."""
        # Parse and check.
        return cls.from_dict(json.loads(Path(path).read_text()))

    def copy(self) -> "BlockProgram":
        """An independent copy."""
        # Through the data form, which copies every parameter dictionary.
        return BlockProgram.from_dict(self.to_dict())


# ----------------------------------------------------------------------------------------------- the presets


def _survivor_rules(program: BlockProgram) -> None:
    """The rules every preset shares, the voting brain's instincts written as blocks: escape the game makers,
    drink or walk to water (downhill when none is known), eat, hunt or walk to grass, heal, rest when hurt and
    alone, stockpile on grass, grab and walk to loot, and otherwise rest. The bars read 1.0 when full, so a
    "thirsty" condition is `thirst < 0.85`, and the urgency multiplies a score by one minus the bar.
    """
    # The game makers' circle beats everything: leave a lethal cell, and head inward when the fog is close.
    program.rule([("in danger zone", ">", 0.5)], "move", 10.0, toward=("safe dx", "safe dy"))
    program.rule(
        [("hazard closing", ">", 0.5), ("hazard distance", "<", 0.5)], "move", 6.0, toward=("safe dx", "safe dy")
    )
    # A bar under 0.2 is an emergency (the voting brain's critical bonus): drink, walk to water, or follow the slope.
    program.rule([("in water", ">", 0.5), ("thirst", "<", 0.2)], "drink", 9.0)
    program.rule(
        [("in water", "<", 0.5), ("thirst", "<", 0.2), ("water distance", "<", 1.0)],
        "move",
        8.5,
        toward=("water dx", "water dy"),
    )
    program.rule(
        [("in water", "<", 0.5), ("thirst", "<", 0.2), ("water distance", ">=", 1.0)],
        "move",
        8.0,
        toward=("downhill dx", "downhill dy"),
    )
    program.rule([("hunger", "<", 0.2), ("food carried", ">", 0.0)], "eat", 9.0)
    # Thirst: drink in water, walk to known water, else downhill; harder the emptier the bar.
    program.rule([("in water", ">", 0.5), ("thirst", "<", 0.85)], "drink", 3.0, urgency="thirst")
    program.rule(
        [("in water", "<", 0.5), ("thirst", "<", 0.85), ("water distance", "<", 1.0)],
        "move",
        3.0,
        toward=("water dx", "water dy"),
        urgency="thirst",
    )
    program.rule(
        [("in water", "<", 0.5), ("thirst", "<", 0.85), ("water distance", ">=", 1.0)],
        "move",
        2.0,
        toward=("downhill dx", "downhill dy"),
        urgency="thirst",
    )
    # Hunger: eat from the pack, hunt on grass, or walk to known grass.
    program.rule([("hunger", "<", 0.8), ("food carried", ">", 0.0)], "eat", 3.0, urgency="hunger")
    program.rule(
        [("hunger", "<", 0.8), ("food carried", "<=", 0.0), ("on grass", ">", 0.5)], "hunt", 2.5, urgency="hunger"
    )
    program.rule(
        [("hunger", "<", 0.8), ("food carried", "<=", 0.0), ("on grass", "<", 0.5), ("grass distance", "<", 1.0)],
        "move",
        2.0,
        toward=("grass dx", "grass dy"),
        urgency="hunger",
    )
    # Health: a medkit when wounded, rest when slightly hurt and alone.
    program.rule([("health", "<", 0.6), ("medkits carried", ">", 0.0)], "heal", 3.0, urgency="health")
    program.rule([("health", "<", 0.8), ("players in sight", "<=", 0.0)], "rest", 1.5, urgency="health")
    # Long-term: stockpile rations while standing on grass.
    program.rule([("food carried", "<", 0.3), ("on grass", ">", 0.5), ("hunger", "<", 0.9)], "hunt", 1.0)
    # Loot: picking up is nearly free; walk toward supplies in sight.
    program.rule([("loot here kind", ">", 0.0)], "pick_up", 4.0)
    program.rule([("nearby loot distance", "<", 1.0)], "move", 1.2, toward=("nearby loot dx", "nearby loot dy"))
    # Otherwise rest.
    program.rule([], "rest", 0.5)


def preset_survivor() -> BlockProgram:
    """Looks after its bars, keeps away from everyone, never fights: the baseline every other preset extends."""
    # The shared rules.
    program = BlockProgram()
    _survivor_rules(program)
    # Anyone within half the vision radius: move off; anyone in sight: drift away.
    program.rule([("threat distance", "<", 0.5)], "flee", 3.0)
    program.rule([("threat distance", "<", 1.0)], "flee", 0.8)
    return program


def preset_coward() -> BlockProgram:
    """The survivor that runs harder: flee from anyone close above every need, and flee at all costs when hurt."""
    # The shared rules.
    program = BlockProgram()
    _survivor_rules(program)
    # Anyone within half the vision radius: flee above every need; anyone in sight: drift away.
    program.rule([("threat distance", "<", 0.5)], "flee", 5.0)
    program.rule([("threat distance", "<", 1.0)], "flee", 1.5)
    # Hurt with anyone in sight: flee above everything but the fog (the video's flee-at-low-health rule).
    program.rule([("health", "<", 0.4), ("threat distance", "<", 1.0)], "flee", 7.0)
    return program


def preset_brawler() -> BlockProgram:
    """The survivor that fights: attack anyone in sight while healthy and at least as armed as they are
    dangerous, finish the wounded, hunt for a weapon toward the centre, and flee only when badly hurt.
    """
    # The shared rules.
    program = BlockProgram()
    _survivor_rules(program)
    # Healthy and at least as armed as the nearest tribute is dangerous: attack (close in, then strike).
    program.rule(
        [("threat distance", "<", 1.0), ("health", ">", 0.4), ("weapon quality", ">=", "threat level")], "attack", 4.0
    )
    # Someone in sight who is badly hurt: finish them.
    program.rule([("threat distance", "<", 1.0), ("health", ">", 0.4), ("threat health", "<", 0.4)], "attack", 4.5)
    # Poorly armed: drift toward the centre, where the weapons are.
    program.rule([("weapon quality", "<", 0.6)], "move", 1.0, toward=("centre dx", "centre dy"))
    # Badly hurt with someone close: flee.
    program.rule([("health", "<", 0.25), ("threat distance", "<", 0.5)], "flee", 7.0)
    return program


# The presets by name, in the order the dashboard lists them.
PRESETS: dict[str, Callable[[], "BlockProgram"]] = {
    "survivor": preset_survivor,
    "coward": preset_coward,
    "brawler": preset_brawler,
}


def preset(name: str) -> BlockProgram:
    """A fresh copy of a named preset."""
    # Unknown names are a configuration mistake worth a clear message.
    if name not in PRESETS:
        raise KeyError(f"unknown block preset {name!r}: use one of {', '.join(PRESETS)}")
    # Built fresh each call, so callers can edit it freely.
    return PRESETS[name]()


# ------------------------------------------------------------------------------------------------- the brain


class BlockBrain(Brain):
    """A tribute driven by a block program."""

    # Label for the results CSV and the roster.
    name = "blocks"

    def __init__(self, program: BlockProgram | dict | str | None = None, chaos: float = 0.0) -> None:
        """Wrap a program (or a program dictionary, a preset name, or None for the survivor preset)."""
        # The chaos dial.
        super().__init__(chaos)
        # Resolve what was given.
        if program is None:
            program = preset("survivor")
        elif isinstance(program, str):
            program = preset(program)
        elif isinstance(program, dict):
            program = BlockProgram.from_dict(program)
        # A program is checked once here; a bad one fails at construction, not mid-game.
        program.validate()
        self.program = program
        # The last scores and choice, for the dashboard.
        self.last_scores: np.ndarray | None = None
        self.last_index: int | None = None

    def decide(self, perception: Perception, rng: np.random.Generator) -> Action:
        """Evaluate the program and take the best-scoring proposal (sampled by the chaos dial when it is on)."""
        # The scores.
        scores = self.program.scores(perception.to_vector())
        # Nothing proposed: rest.
        if not np.isfinite(scores).any():
            self.last_scores, self.last_index = scores, 0
            return Action(ActionType.REST)
        # Chaos off: the best; on: a softmax draw with chaos as the temperature, as the neural brain does.
        if self.chaos <= 0.0:
            index = int(np.argmax(scores))
        else:
            index = int(rng.choice(MENU_SIZE, p=softmax(scores, self.chaos)))
        # Remember for the dashboard.
        self.last_scores, self.last_index = scores, index
        # The menu item as a concrete action, targets filled in from the perception.
        return NeuralBrain.menu_to_action(index, perception)

    def genome(self) -> np.ndarray:
        """Every tunable number of the program, in `gene_slots` order."""
        # Read each slot.
        return np.array([float(self.program.nodes[n].params[p]) for n, p in self.program.gene_slots()], dtype=float)

    def set_genome(self, genome: np.ndarray) -> None:
        """Load tunable numbers written by `genome` (the program's shape stays as it is)."""
        # The slots.
        slots = self.program.gene_slots()
        # A size mismatch is a mistake worth a clear message.
        if len(genome) != len(slots):
            raise ValueError(f"the program has {len(slots)} genes, not {len(genome)}")
        # Write each.
        for (node_id, port), value in zip(slots, genome, strict=True):
            self.program.nodes[node_id].params[port] = float(value)

    def to_dict(self) -> dict:
        """The program as plain data, so a roster or a learner spec can carry it."""
        # Delegate.
        return self.program.to_dict()

    def describe(self) -> str:
        """A one-line summary for the dashboard."""
        # Counts by kind.
        kinds = {}
        for node in self.program.nodes.values():
            kinds[node.kind] = kinds.get(node.kind, 0) + 1
        return f"{len(self.program.nodes)} blocks ({', '.join(f'{v} {k}' for k, v in sorted(kinds.items()))}), {len(self.program.links)} wires"
