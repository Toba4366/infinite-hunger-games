"""Tests for the block brain (brain/blocks.py), its diagram and the dashboard's block editor (ui/block_editor.py)."""

# Arrays and the random generator.
import numpy as np

# The brain registry.
from hunger_games.brain import BRAIN_REGISTRY, create_brain

# The block brain, its program, the presets and the direction helper.
from hunger_games.brain.blocks import PRESETS, BlockBrain, BlockProgram, direction_toward, preset

# The action menu's names and move offset.
from hunger_games.brain.neural import FIRST_MOVE_INDEX, MENU_NAMES

# A game to perceive from.
from hunger_games.config import SimulationConfig
from hunger_games.game import Game

# The perception's input names.
from hunger_games.perception import VECTOR_NAMES

# The diagram.
from hunger_games.research.plots import block_diagram, rule_diagram

# The roster.
from hunger_games.scenario import Scenario, TributeSpec

# The learner spec a worker rebuilds a brain from.
from hunger_games.training.common import LearnerSpec, build_learner


def first_perception():
    """The first tribute's perception at the start of a seeded game."""
    # A small arena.
    game = Game(SimulationConfig(width=60, height=60, seed=5))
    # The tribute.
    player = game.players[0]
    # What it senses.
    return player.perceive(game.arena, game.players, False, 0.0, 1.0, game.config.vision_radius)


def test_blocks_evaluate_compare_math_logic_and_select():
    """A hand-built program computes what its blocks say, in wire order, with typed defaults on unwired ports."""
    # thirst < 0.5, in water > 0.5, both, times 3 into drink; a select picks 7 or 9 on the same condition.
    program = BlockProgram()
    thirst = program.add("input", index=VECTOR_NAMES.index("thirst"))
    water = program.add("input", index=VECTOR_NAMES.index("in water"))
    dry = program.add("compare", op="<", b=0.5)
    wet = program.add("compare", op=">", b=0.5)
    both = program.add("logic", op="and")
    scale = program.add("math", op="*", b=3.0)
    drink = program.add("action", index=MENU_NAMES.index("drink"))
    pick = program.add("select", then=7.0, **{"else": 9.0})
    # Wires.
    program.link(thirst, dry, "a")
    program.link(water, wet, "a")
    program.link(dry, both, "a")
    program.link(wet, both, "b")
    program.link(both, scale, "a")
    program.link(scale, drink, "score")
    program.link(both, pick, "if")
    # Valid.
    program.validate()
    # A vector: thirsty and in water.
    vector = np.zeros(len(VECTOR_NAMES))
    vector[VECTOR_NAMES.index("thirst")] = 0.2
    vector[VECTOR_NAMES.index("in water")] = 1.0
    values = program.evaluate(vector)
    # Each block's value.
    assert values[dry] == 1.0 and values[wet] == 1.0 and values[both] == 1.0
    assert values[scale] == 3.0 and values[drink] == 3.0 and values[pick] == 7.0
    # Drink scores 3 and nothing else is proposed.
    scores = program.scores(vector)
    assert scores[MENU_NAMES.index("drink")] == 3.0 and np.isinf(scores).sum() == len(MENU_NAMES) - 1
    # Not thirsty: the gate is 0, the select picks the else branch.
    vector[VECTOR_NAMES.index("thirst")] = 0.9
    values = program.evaluate(vector)
    assert values[both] == 0.0 and values[drink] == 0.0 and values[pick] == 9.0
    # Division by zero reads as zero, and `not` ignores its second input.
    maths = BlockProgram()
    div = maths.add("math", op="/", a=1.0, b=0.0)
    inv = maths.add("logic", op="not", a=0.0, b=1.0)
    assert maths.evaluate(vector)[div] == 0.0 and maths.evaluate(vector)[inv] == 1.0


def test_validate_rejects_loops_bad_ports_and_bad_indices():
    """A wire loop, a wire to a port that does not exist, and an out-of-range index are refused with a message."""
    # A loop.
    loop = BlockProgram()
    a = loop.add("math", op="+")
    b = loop.add("math", op="+")
    loop.link(a, b, "a")
    loop.link(b, a, "a")
    try:
        loop.validate()
        raise AssertionError("a loop was accepted")
    except ValueError as error:
        assert "loop" in str(error)
    # A bad port.
    port = BlockProgram()
    c = port.add("const", value=1.0)
    d = port.add("action", index=0)
    port.link(c, d, "nope")
    try:
        port.validate()
        raise AssertionError("a bad port was accepted")
    except ValueError as error:
        assert "nope" in str(error)
    # A bad input index.
    index = BlockProgram()
    index.add("input", index=99)
    try:
        index.validate()
        raise AssertionError("a bad index was accepted")
    except ValueError as error:
        assert "99" in str(error)
    # Unknown kinds fail at `add`.
    try:
        BlockProgram().add("teleport")
        raise AssertionError("an unknown kind was accepted")
    except KeyError:
        pass


def test_presets_round_trip_through_json_and_act_on_a_real_perception(tmp_path):
    """Every preset validates, survives save and load exactly, has genes, and returns an action."""
    # A real perception and a generator.
    perception = first_perception()
    rng = np.random.default_rng(0)
    # Each preset.
    for name in PRESETS:
        # Build and check.
        program = preset(name)
        program.validate()
        # Save and load.
        path = program.save(tmp_path / f"{name}.blocks.json")
        assert BlockProgram.load(path).to_dict() == program.to_dict()
        # The brain decides, with and without chaos.
        for chaos in (0.0, 0.7):
            brain = BlockBrain(name, chaos=chaos)
            brain.decide(perception, rng)
            assert brain.last_index is not None and brain.last_scores is not None
        # The genes are the typed numbers: changing them changes the brain, and they load back.
        brain = BlockBrain(program)
        genes = brain.genome()
        assert len(genes) > 0
        brain.set_genome(genes + 0.25)
        assert np.allclose(brain.genome(), genes + 0.25)
        # A description.
        assert "blocks" in brain.describe() and "wires" in brain.describe()
    # A preset the registry does not know fails loudly.
    try:
        preset("hero")
        raise AssertionError("an unknown preset was accepted")
    except KeyError:
        pass


def test_survivor_drinks_when_thirsty_in_water_and_walks_to_water_when_dry():
    """The survivor's first two rules: drink in water when thirsty, otherwise step toward the water."""
    # Thirsty, in water, alone.
    perception = first_perception()
    perception.thirst = 0.1
    perception.in_water = True
    perception.nearby_players = []
    # Drink.
    rng = np.random.default_rng(0)
    assert BlockBrain("survivor").decide(perception, rng).kind.value == "drink"
    # Thirsty on dry land with water to the south-east: a move in that direction.
    perception.in_water = False
    perception.water_direction = (1, 1)
    action = BlockBrain("survivor").decide(perception, rng)
    assert action.kind.value == "move" and (action.dx, action.dy) == (1, 1)
    # The direction helper picks the nearest compass step and has no answer for (0, 0).
    assert direction_toward(0.0, 0.0) is None
    assert FIRST_MOVE_INDEX + direction_toward(0.0, -1.0) == MENU_NAMES.index("move up")


def test_coward_flees_and_brawler_attacks_the_same_threat():
    """Against a nearby tribute, the coward runs and the healthy, armed brawler closes in."""
    # A perception with someone two cells away.
    perception = first_perception()
    perception.thirst = perception.hunger = perception.health = 0.9
    perception.weapon_quality = 0.8
    perception.in_water = False
    threat = type(perception.nearby_players[0])(99, 2, 0, 2.0, 0.5, 0.9) if perception.nearby_players else None
    # Build one by hand when nobody is in sight at the start.
    if threat is None:
        from hunger_games.perception import NearbyPlayer

        threat = NearbyPlayer(99, 2, 0, 2.0, 0.5, 0.9)
    perception.nearby_players = [threat]
    # The coward flees.
    rng = np.random.default_rng(0)
    assert BlockBrain("coward").decide(perception, rng).kind.value == "flee"
    # The brawler attacks (closes in: two cells is beyond reach 1, so it moves toward).
    action = BlockBrain("brawler").decide(perception, rng)
    assert action.kind.value in ("attack", "move")


def test_block_brain_plays_through_the_registry_the_roster_and_a_learner_spec():
    """`create_brain`, a roster entry carrying a program, the config's block_program and `build_learner` all work."""
    # The registry.
    assert "blocks" in BRAIN_REGISTRY
    rng = np.random.default_rng(1)
    assert isinstance(create_brain("blocks", 0.0, rng), BlockBrain)
    assert create_brain("blocks", 0.0, rng, block_program="brawler").describe().startswith("209 blocks")
    # A whole field of cowards from the config, a game of two days.
    config = SimulationConfig(width=50, height=50, seed=7, max_days=2, brain_name="blocks", block_program="coward")
    game = Game(config)
    game.run()
    assert all(player.brain.name == "blocks" for player in game.players)
    # The config saves and loads the program name.
    assert SimulationConfig.from_dict(config.to_dict()).block_program == "coward"
    # A roster entry carrying its own program dictionary.
    roster = Scenario(
        tributes=[
            TributeSpec(0, "A", 1, "F", 6, 0.5, "blocks", preset("brawler").to_dict(), podium=(10, 10)),
            TributeSpec(1, "B", 1, "M", 6, 0.5, "voting", podium=(30, 30)),
        ]
    )
    game = Game(SimulationConfig(width=50, height=50, seed=8, max_days=1, num_players=2), scenario=roster)
    assert isinstance(game.players[0].brain, BlockBrain) and len(game.players[0].brain.program.nodes) == 209
    game.run()
    # A learner spec rebuilds the brain in a worker.
    brain = build_learner(LearnerSpec("blocks", preset("survivor").to_dict()), 0.0, rng)
    assert isinstance(brain, BlockBrain) and len(brain.program.nodes) == 183


def test_program_edits_rules_and_genes():
    """`unlink`, `remove`, `copy`, a move toward (0, 0), a genome of the wrong size, and the rules in words."""
    # A rule with an urgency and an input-against-input comparison.
    program = BlockProgram()
    program.rule([("weapon quality", ">=", "threat level"), ("health", ">", 0.4)], "attack", 4.0, urgency="health")
    program.rule([], "rest", 0.5)
    # A perception vector with a healthy, armed tribute.
    vector = np.zeros(len(VECTOR_NAMES))
    vector[VECTOR_NAMES.index("health")] = 0.9
    vector[VECTOR_NAMES.index("weapon quality")] = 0.9
    # The thinking rules diagram reads the two-word threshold's input.
    assert rule_diagram(program, "/tmp/claude_rules_check.png", vector=vector).exists()
    # A subtraction inside a condition is not an urgency, and a block wired into two proposals is read in both.
    shared = BlockProgram()
    bar = shared.add("input", index=VECTOR_NAMES.index("thirst"))
    inverted = shared.add("math", op="-", a=1.0)
    shared.link(bar, inverted, "b")
    test = shared.add("compare", op=">", b=0.3)
    shared.link(inverted, test, "a")
    for item in ("rest", "drink"):
        act = shared.add("action", index=MENU_NAMES.index(item))
        scale = shared.add("math", op="*", b=2.0)
        shared.link(test, scale, "a")
        shared.link(scale, act, "score")
    parts = shared.rule_parts()
    assert [part["urgency"] for part in parts] == ["", ""]
    assert all(any("thirst" in label or "-" in label for label in part["leftovers"]) for part in parts)
    assert shared.rules()[0].startswith("rest (score 2)") and shared.rules()[1].startswith("drink (score 2)")
    # The sentence names the comparison, the score and the urgency.
    sentences = program.rules()
    assert sentences[0] == "attack (score 4 x (1 - health)) when weapon quality >= threat level and health > 0.4"
    assert sentences[1] == "rest (score 0.5) always"
    # Unlinking the attack's score leaves it at its typed default of 0; copying is independent.
    attack = next(
        n
        for n in program.nodes
        if program.nodes[n].kind == "action" and program.nodes[n].params["index"] == MENU_NAMES.index("attack")
    )
    twin = program.copy()
    program.unlink(attack, "score")
    assert program.evaluate(vector)[attack] == 0.0 and twin.evaluate(vector)[attack] > 0.0
    # Removing a block takes its wires with it.
    program.remove(attack)
    assert all(link.dst != attack and link.src != attack for link in program.links)
    # A move toward (0, 0) proposes nothing.
    still = BlockProgram()
    still.add("move_toward", score=5.0)
    assert (
        still.proposals(vector) == []
        and BlockBrain(still).decide(first_perception(), np.random.default_rng(0)).kind.value == "rest"
    )
    # A genome of the wrong size is refused.
    brain = BlockBrain(twin)
    try:
        brain.set_genome(np.zeros(len(brain.genome()) + 1))
        raise AssertionError("a wrong-sized genome was accepted")
    except ValueError as error:
        assert "genes" in str(error)


def test_block_diagram_and_layout(tmp_path):
    """The layout puts sense blocks in the first column and actions last, and the diagram writes a PNG."""
    # The coward.
    program = preset("coward")
    positions = program.layout(column=1.0, row=1.0, margin=0.0)
    # Every sense block at depth 0; every action block to the right of what feeds it.
    for node in program.nodes.values():
        if node.kind == "input":
            assert positions[node.id][0] == 0.0
    for link in program.links:
        assert positions[link.dst][0] > positions[link.src][0]
    # Labels read as rules.
    labels = [program.label(node_id) for node_id in program.nodes]
    assert "thirst" in labels and any(label.startswith("< b=0.6") for label in labels)
    # The diagram, plain and with a perception (values on every block, the chosen proposal named).
    assert block_diagram(program, tmp_path / "coward.png", title="coward").exists()
    assert block_diagram(program, tmp_path / "coward_thinking.png", vector=first_perception().to_vector()).exists()
    # The rules view, plain and thinking, and for a program with no proposals.
    assert rule_diagram(program, tmp_path / "coward_rules.png", title="coward").exists()
    assert rule_diagram(program, tmp_path / "coward_rules_thinking.png", vector=first_perception().to_vector()).exists()
    assert rule_diagram(BlockProgram(), tmp_path / "none.png").exists()
    # An empty program draws too.
    assert block_diagram(BlockProgram(), tmp_path / "empty.png").exists()


def test_block_editor_round_trips_a_program_headless(tmp_path):
    """The dashboard's editor draws a program and reads the same program back, without a viewport."""
    # Dear PyGui builds widgets without a window on screen.
    import dearpygui.dearpygui as dpg

    from hunger_games.ui.app import Dashboard

    # The whole dashboard, as `run` builds it, minus the viewport.
    dashboard = Dashboard()
    dpg.create_context()
    try:
        dashboard.build()
        editor = dashboard.blocks
        # The survivor is drawn.
        assert len(editor.node_items) == 183 and len(editor.link_items) == 163
        # It reads back with the same blocks, parameters and wires (positions come from the layout).
        back = editor.read()
        back.validate()
        for node_id, node in editor.program.nodes.items():
            assert back.nodes[node_id].kind == node.kind and back.nodes[node_id].params == node.params
        assert back.to_dict()["links"] == editor.program.to_dict()["links"]
        # A preset loads and the summary names it.
        editor.load_preset("brawler")
        assert dpg.get_value("block_summary").startswith("209 blocks")
        # Giving it to everyone writes the roster.
        editor.give_all()
        assert all(spec.brain_name == "blocks" and spec.genome is not None for spec in dashboard.session.tributes)
        # The tutorial step plays the coward and the trace shows the selected tribute's blocks.
        dashboard._tutorial_action("blocks")
        for _ in range(3):
            dashboard.session.update(0.5)
        editor.refresh()
        assert dpg.get_value("block_trace").startswith("chosen:")
        # Adding a block to the coward (190) makes 191.
        dpg.set_value("block_add_kind", "const")
        editor._on_add()
        assert len(editor.read().nodes) == 191
        # A wire that would make a loop is refused: wire the new constant's output into itself through a math block.
        editor.load_preset("survivor")
        dpg.set_value("block_add_kind", "math")
        editor._on_add()
        editor._on_add()
        first, second = sorted(editor.node_items)[-2:]
        out_first = next(a for a, (n, p, d) in editor.ports.items() if (n, p, d) == (first, "value", "out"))
        in_second = next(a for a, (n, p, d) in editor.ports.items() if (n, p, d) == (second, "a", "in"))
        out_second = next(a for a, (n, p, d) in editor.ports.items() if (n, p, d) == (second, "value", "out"))
        in_first = next(a for a, (n, p, d) in editor.ports.items() if (n, p, d) == (first, "a", "in"))
        editor._on_link("block_editor", (out_first, in_second))
        wires = len(editor.link_items)
        editor._on_link("block_editor", (out_second, in_first))
        assert len(editor.link_items) == wires and "loop" in dashboard.session.status
        # Zooming scales the drawing but not the program: it reads back the same at half size.
        unzoomed = editor.read().to_dict()
        editor.set_zoom(0.5)
        assert editor.zoom == 0.5 and dpg.get_value("block_zoom") == "50%" and editor.read().to_dict() == unzoomed
        assert editor._next_zoom(1) == 0.65 and editor._next_zoom(-1) == 0.5
        editor.set_zoom(1.0)
        # The export writes the rules view and the wiring view.
        editor.export(str(tmp_path / "rules.png"), "rules")
        editor.export(str(tmp_path / "wiring.png"), "wiring")
        assert (tmp_path / "rules.png").exists() and (tmp_path / "wiring.png").exists()
        # Tidy drops the positions and redraws the same program; delete with nothing selected changes nothing.
        before = editor.read().to_dict()["links"]
        editor._on_tidy()
        editor._on_delete()
        assert editor.read().to_dict()["links"] == before and len(editor.node_items) == 185
    finally:
        dpg.destroy_context()
