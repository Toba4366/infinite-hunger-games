"""Exactness tests for the 0.12.0 speedups of the arena, perception and voting brain.

Release 0.12.0 rewrote the arena's distance fields, its terrain lookups, the
player's supply scan and the voting brain's gene reads for speed. None of that
may change a single value. This file keeps the ORIGINAL implementations as
reference functions and compares the live code against them on random inputs,
and against `tests/golden_arena/reference.json`, which was captured from the
untouched 0.11 code: hashes of the distance fields of 40 random grids, three
tiny grids written out in full, and for three seeded games the hash of every
tribute's perception vector per tick, the action sequence, the eliminations and
the winner.

Run this file as a script to regenerate the JSON from the live code (only do
that when a change to the simulation's outputs is intended and reviewed).
"""

# Hashing the arrays, reading the JSON, the original BFS queue, locating the JSON next to this file.
import hashlib
import json
from collections import deque
from pathlib import Path

# numpy for the grids and the random generators.
import numpy as np

# The code under test.
from hunger_games.arena import CROSS_STEPS, NEIGHBOUR_STEPS, Arena, sign
from hunger_games.brain.voting import VotingBrain
from hunger_games.config import ArenaShape, LayoutName, SimulationConfig
from hunger_games.game import Game
from hunger_games.player import Player
from hunger_games.resources import ResourceKind, build_layout
from hunger_games.terrain import HUNT_DIFFICULTY, MOVE_SUCCESS, TerrainType

# Where the captured reference lives.
GOLDEN = Path(__file__).parent / "golden_arena" / "reference.json"
# The seeds of the three stored games.
GAME_SEEDS = (16, 19, 42)
# How many ticks of each game were recorded.
RECORDED_TICKS = 200


# ----------------------------------------------------------------- the original implementations (0.11)


def reference_distance_field(terrain: np.ndarray, target: TerrainType) -> tuple[np.ndarray, np.ndarray]:
    """The original `Arena._distance_field`: a cell-by-cell breadth-first search with a deque."""
    # Grid size.
    height, width = terrain.shape
    # Start every cell at "infinitely far" with no direction.
    distance = np.full((height, width), np.inf, dtype=float)
    direction = np.zeros((height, width, 2), dtype=np.int8)
    # Every target cell is a source at distance zero, queued in row-major order.
    source_ys, source_xs = np.nonzero(terrain == int(target))
    queue = deque()
    # Seed the queue.
    for sx, sy in zip(source_xs.tolist(), source_ys.tolist(), strict=False):
        distance[sy, sx] = 0.0
        queue.append((sx, sy))
    # Expand the oldest cell first, offering its four neighbours in CROSS_STEPS order.
    while queue:
        x, y = queue.popleft()
        # The four neighbours.
        for dx, dy in CROSS_STEPS:
            nx, ny = x + dx, y + dy
            # The original went through is_walkable: off-grid or VOID cells are skipped.
            if not (0 <= nx < width and 0 <= ny < height) or terrain[ny, nx] == int(TerrainType.VOID):
                continue
            # Already reached by a shorter (or equal, earlier) path.
            if distance[ny, nx] != np.inf:
                continue
            # One step further, pointing back the way we came.
            distance[ny, nx] = distance[y, x] + 1.0
            direction[ny, nx] = (-dx, -dy)
            queue.append((nx, ny))
    # Both maps.
    return distance, direction


def reference_terrain_at(arena: Arena, x: int, y: int) -> TerrainType:
    """The original `Arena.terrain_at`: bounds check, then construct the enum from the grid value."""
    # Off-grid counts as void.
    if not (0 <= x < arena.width and 0 <= y < arena.height):
        return TerrainType.VOID
    # The enum built from the int8 code.
    return TerrainType(int(arena.terrain[y, x]))


def reference_downhill_direction(arena: Arena, x: int, y: int) -> tuple[int, int]:
    """The original `Arena.downhill_direction`, going through `terrain_at` for every neighbour."""
    # Nothing lower found yet; the height to beat is where we stand.
    best_step, lowest = (0, 0), float(arena.heights[y, x])
    # Eight neighbours in NEIGHBOUR_STEPS order.
    for dx, dy in NEIGHBOUR_STEPS:
        nx, ny = x + dx, y + dy
        # Skip void and off-grid.
        if reference_terrain_at(arena, nx, ny) is TerrainType.VOID:
            continue
        # A strictly lower neighbour becomes the new best.
        candidate = float(arena.heights[ny, nx])
        if candidate < lowest:
            lowest, best_step = candidate, (dx, dy)
    # The steepest downhill step.
    return best_step


def reference_scan_resources(player: Player, arena: Arena, vision_radius: int) -> tuple:
    """The original `Player._scan_resources`: numpy window, argmin, enum construction."""
    # The window clipped to the grid.
    x0, x1 = max(0, player.x - vision_radius), min(arena.width, player.x + vision_radius + 1)
    y0, y1 = max(0, player.y - vision_radius), min(arena.height, player.y + vision_radius + 1)
    window = arena.resources.kind[y0:y1, x0:x1]
    # Every non-empty cell.
    ys, xs = np.nonzero(window)
    # Nothing in sight.
    if len(xs) == 0:
        return (0, 0), float("inf"), ResourceKind.NONE
    # Offsets, king-move distances, first minimum.
    dxs, dys = xs + x0 - player.x, ys + y0 - player.y
    distances = np.maximum(np.abs(dxs), np.abs(dys))
    index = int(np.argmin(distances))
    # Direction, distance and kind.
    direction = (sign(int(dxs[index])), sign(int(dys[index])))
    return direction, float(distances[index]), ResourceKind(int(window[ys[index], xs[index]]))


def reference_urgency(brain: VotingBrain, score: float) -> float:
    """The original `VotingBrain.urgency`, with `np.clip` and the gene read by list index."""
    # Clamp with numpy, as before.
    score = float(np.clip(score, 0.0, 1.0))
    # The gene by position in the vector.
    power = float(brain.genes[7])
    # Invert, sharpen, scale to ten votes, add the emergency bonus.
    votes = ((1.0 - score) ** power) * 10.0
    if score < brain.CRITICAL_LEVEL:
        votes += brain.CRITICAL_BONUS
    # Done.
    return votes


# ----------------------------------------------------------------- helpers shared by the tests and the capture


def grid_spec(index: int) -> dict:
    """The recipe for stored grid number `index`: seed, size, void fraction and a special kind."""
    # Sizes cycle through the range the task asked for.
    sizes = [20, 33, 47, 60, 80, 100, 120, 160]
    # Most grids are ordinary; a few have no water, no grass, or are entirely void.
    kind = "normal"
    if index % 10 == 7:
        kind = "no_water"
    if index % 10 == 8:
        kind = "no_grass"
    if index in (9, 29):
        kind = "all_void"
    # The recipe.
    return {"seed": 1000 + index, "size": sizes[index % len(sizes)], "void": (index % 7) / 10.0, "kind": kind}


def make_grid(spec: dict) -> np.ndarray:
    """Build the random terrain grid a recipe describes."""
    # A generator seeded by the recipe.
    rng = np.random.default_rng(spec["seed"])
    n = spec["size"]
    # Which terrain types may appear.
    choices = [int(TerrainType.WATER), int(TerrainType.SAND), int(TerrainType.GRASS), int(TerrainType.ROCK)]
    if spec["kind"] == "no_water":
        choices = choices[1:]
    if spec["kind"] == "no_grass":
        choices = [1, 2, 4]
    # Uniform random terrain, then a random fraction of void.
    grid = rng.choice(np.array(choices, dtype=np.int8), size=(n, n))
    grid[rng.random((n, n)) < spec["void"]] = int(TerrainType.VOID)
    # The fully void case.
    if spec["kind"] == "all_void":
        grid[:] = int(TerrainType.VOID)
    # As int8, like the arena stores it.
    return grid.astype(np.int8)


def digest(array: np.ndarray) -> str:
    """A short SHA-256 of an array's bytes."""
    # Contiguous bytes, hashed, shortened.
    return hashlib.sha256(np.ascontiguousarray(array).tobytes()).hexdigest()[:24]


def painted_arena(grid: np.ndarray) -> Arena:
    """An arena built around a painted grid of the grid's own size."""
    # The config must match the grid.
    return Arena(SimulationConfig(width=grid.shape[1], height=grid.shape[0]), np.random.default_rng(0), terrain=grid)


def small_example(seed: int) -> np.ndarray:
    """One of the three 7 by 7 grids stored in clear."""
    # Lots of void so unreachable cells appear.
    rng = np.random.default_rng(seed)
    return rng.choice(np.array([0, 1, 2, 3, 4], dtype=np.int8), size=(7, 7), p=[0.3, 0.15, 0.2, 0.2, 0.15])


def action_code(action) -> str:
    """A compact text form of an action: kind initials, step and target."""
    # E.g. "ME:1,0," for a move east, "AK:0,0,7" for an attack on player 7.
    target = "" if action.target_id is None else action.target_id
    return f"{action.kind.name[0]}{action.kind.name[-1]}:{action.dx},{action.dy},{target}"


def play_recorded_game(seed: int) -> dict:
    """Play one stored game: perception hashes and actions for 200 ticks, then the eliminations and winner."""
    # The default 24-player voting config on a 60 by 60 arena.
    game = Game(SimulationConfig(width=60, height=60, seed=seed, brain_name="voting"))
    # Per-tick records, and the current tick's pieces.
    hashes, actions, current_vectors, current_actions = [], [], [], []

    # A decision hook sees every (player, perception, action) in decision order.
    def hook(player, perception, action):
        # The player's id followed by the 50 doubles of their perception vector.
        current_vectors.append(player.player_id.to_bytes(2, "big") + perception.to_vector().tobytes())
        # The action as text.
        current_actions.append(f"{player.player_id}:{action_code(action)}")

    # Record 200 ticks (fewer if the game ends first).
    game.decision_hooks.append(hook)
    while game.tick < RECORDED_TICKS and not game.is_over:
        game.step()
        # One hash per tick over every tribute's vector, and the tick's actions in one line.
        hashes.append(hashlib.sha256(b"".join(current_vectors)).hexdigest()[:24])
        actions.append(" ".join(current_actions))
        current_vectors.clear()
        current_actions.clear()
    # Then play to the end without the hook.
    game.decision_hooks.clear()
    result = game.run()
    # Everything the test compares.
    return {
        "perception_hashes": hashes,
        "actions": actions,
        "ticks_recorded": len(hashes),
        "eliminations": [
            [e.tick, e.victim_id, e.method, e.weapon, e.killer_id, e.x, e.y, e.placement] for e in result.eliminations
        ],
        "winner_id": result.winner_id,
        "ticks": result.ticks,
    }


def capture_reference() -> dict:
    """Everything the JSON stores, computed from the live code."""
    # The 40 grids as hashes.
    grids = []
    for index in range(40):
        # Build the grid and its arena.
        spec = grid_spec(index)
        grid = make_grid(spec)
        arena = painted_arena(grid)
        # The recipe plus five hashes.
        grids.append(
            {
                **spec,
                "terrain": digest(grid),
                "water_distance": digest(arena.water_distance),
                "water_direction": digest(arena.water_direction),
                "grass_distance": digest(arena.grass_distance),
                "grass_direction": digest(arena.grass_direction),
            }
        )
    # Three small grids in clear (inf is not valid JSON, so it is stored as null).
    examples = []
    for seed in (5, 6, 7):
        grid = small_example(seed)
        arena = painted_arena(grid)
        # None where the distance is infinite.
        distance = [[None if np.isinf(v) else v for v in row] for row in arena.water_distance.tolist()]
        examples.append(
            {"terrain": grid.tolist(), "water_distance": distance, "water_direction": arena.water_direction.tolist()}
        )
    # The three games.
    games = {str(seed): play_recorded_game(seed) for seed in GAME_SEEDS}
    # Bundle.
    return {"grids": grids, "examples": examples, "games": games}


def load_golden() -> dict:
    """Read the stored reference."""
    # Plain JSON.
    return json.loads(GOLDEN.read_text())


# ----------------------------------------------------------------- distance fields


def test_distance_fields_match_stored_hashes():
    """All four fields of the 40 stored grids hash to the values captured from the 0.11 code."""
    for stored in load_golden()["grids"]:
        # Rebuild the grid from its recipe and make sure it is the same grid.
        grid = make_grid(grid_spec(stored["seed"] - 1000))
        assert digest(grid) == stored["terrain"], stored
        # The live arena's fields, hashed the same way.
        arena = painted_arena(grid)
        assert digest(arena.water_distance) == stored["water_distance"], stored
        assert digest(arena.water_direction) == stored["water_direction"], stored
        assert digest(arena.grass_distance) == stored["grass_distance"], stored
        assert digest(arena.grass_direction) == stored["grass_direction"], stored


def test_distance_fields_match_reference_on_fresh_random_grids():
    """200 fresh random grids: the live fields equal the original BFS, value for value and tie for tie."""
    rng = np.random.default_rng(2024)
    for _ in range(200):
        # Random size and a random mix with plenty of void.
        n = int(rng.integers(3, 70))
        grid = rng.choice(np.array([0, 1, 2, 3, 4], dtype=np.int8), size=(n, n), p=[0.3, 0.15, 0.2, 0.2, 0.15])
        arena = painted_arena(grid)
        # Both targets.
        for target, distance, direction in (
            (TerrainType.WATER, arena.water_distance, arena.water_direction),
            (TerrainType.GRASS, arena.grass_distance, arena.grass_direction),
        ):
            # The original BFS on the same grid.
            ref_distance, ref_direction = reference_distance_field(grid, target)
            # Same values, same dtypes.
            assert np.array_equal(distance, ref_distance)
            assert np.array_equal(direction, ref_direction)
            assert direction.dtype == ref_direction.dtype and distance.dtype == ref_distance.dtype


def test_stored_examples_in_clear():
    """The three tiny grids stored in full still produce the same distances and arrows."""
    for seed, stored in zip((5, 6, 7), load_golden()["examples"], strict=True):
        # The same grid.
        grid = small_example(seed)
        assert grid.tolist() == stored["terrain"]
        arena = painted_arena(grid)
        # null in the JSON stands for inf.
        expected = np.array([[np.inf if v is None else v for v in row] for row in stored["water_distance"]])
        assert np.array_equal(arena.water_distance, expected)
        # The arrows, cell by cell.
        assert arena.water_direction.tolist() == stored["water_direction"]


def test_unreachable_cells_stay_infinite_with_no_direction():
    """An all-void grid and a grid with no water: every cell is inf and (0, 0)."""
    for spec in (grid_spec(9), grid_spec(7)):
        arena = painted_arena(make_grid(spec))
        # No water anywhere means no finite distance and no arrow.
        assert np.all(np.isinf(arena.water_distance))
        assert not arena.water_direction.any()


# ----------------------------------------------------------------- lookups and perception pieces


def round_arena() -> Arena:
    """A generated round arena, so void, water and land all occur."""
    # Seeded so the test is repeatable.
    return Arena(SimulationConfig(width=60, height=60, shape=ArenaShape.ROUND), np.random.default_rng(11))


def test_lookups_match_the_enum_reference_everywhere_including_off_grid():
    """terrain_at, is_walkable, is_water, is_land, hunt and move tables agree with the enum-based originals."""
    arena = round_arena()
    # Every cell, plus a ring of off-grid cells all round.
    for y in range(-2, arena.height + 2):
        for x in range(-2, arena.width + 2):
            # What the original would have said.
            kind = reference_terrain_at(arena, x, y)
            # The enum member itself, and real bools from the three predicates.
            assert arena.terrain_at(x, y) is kind
            assert arena.is_walkable(x, y) is (kind is not TerrainType.VOID)
            assert arena.is_water(x, y) is (kind is TerrainType.WATER)
            assert arena.is_land(x, y) is (kind not in (TerrainType.VOID, TerrainType.WATER))
            # The tables still give the enum-keyed numbers.
            assert arena.hunt_difficulty_at(x, y) == HUNT_DIFFICULTY[kind]
            assert arena.move_success_at(x, y) == MOVE_SUCCESS[kind]


def test_downhill_direction_matches_reference():
    """The steepest downhill step is the same for every cell of a round arena."""
    arena = round_arena()
    # Every cell.
    for y in range(arena.height):
        for x in range(arena.width):
            # Same step, same height value.
            assert arena.downhill_direction(x, y) == reference_downhill_direction(arena, x, y)
            assert arena.height_at(x, y) == float(arena.heights[y, x])


def test_scan_resources_matches_reference():
    """The nearest visible supply, its distance and kind match the numpy original from 400 positions."""
    arena = round_arena()
    # Scatter loot with both layouts so the grid is busy.
    for name in LayoutName:
        build_layout(name).apply(arena, np.random.default_rng(1))
    # A tribute to look from.
    player = Player(0, "scout", 1, 5, 0.5, VotingBrain())
    rng = np.random.default_rng(3)
    for _ in range(400):
        # A random cell and three sight radii.
        player.x, player.y = int(rng.integers(arena.width)), int(rng.integers(arena.height))
        for radius in (1, 8, 30):
            live = player._scan_resources(arena, radius)
            ref = reference_scan_resources(player, arena, radius)
            # Same direction, distance and kind (the kind as the very same enum member).
            assert live == ref
            assert live[2] is ref[2]


def test_urgency_matches_reference():
    """Urgency votes are bit-identical for edge scores, random scores and an evolved power gene."""
    for power in (2.0, 0.5, 3.7):
        # A brain with this urgency power.
        brain = VotingBrain(genome=np.array([1.0, 1.0, 1.0, 1.5, 0.6, 0.5, 0.5, power]))
        # Edges of the clamp, the critical threshold, and 200 random scores.
        scores = [0.0, 1.0, -0.1, 1.2, 0.2, 0.19999, *np.random.default_rng(4).random(200).tolist()]
        for score in scores:
            assert brain.urgency(score) == reference_urgency(brain, score)
        # The gene read agrees with the vector.
        assert brain.gene("urgency_power") == float(brain.genes[7])


def test_set_terrain_refreshes_every_lookup():
    """Painting a cell through set_terrain changes the lookups, the boolean grids and the distance fields."""
    arena = Arena(SimulationConfig(width=20, height=20), np.random.default_rng(0))
    # Find a land cell with no water next to it, and make it water.
    land_ys, land_xs = np.nonzero(arena.land & (arena.water_distance > 2))
    x, y = int(land_xs[0]), int(land_ys[0])
    assert arena.is_land(x, y) and not arena.is_water(x, y) and arena.distance_to_water(x, y) > 2
    # Paint.
    painted = arena.terrain.copy()
    painted[y, x] = int(TerrainType.WATER)
    arena.set_terrain(painted)
    # Every view of the cell changed together.
    assert arena.is_water(x, y) and not arena.is_land(x, y) and arena.is_walkable(x, y)
    assert arena.terrain_at(x, y) is TerrainType.WATER and bool(arena.water[y, x])
    assert arena.distance_to_water(x, y) == 0.0
    # Painting void makes the cell unwalkable and unreachable.
    painted[y, x] = int(TerrainType.VOID)
    arena.set_terrain(painted)
    assert not arena.is_walkable(x, y) and arena.terrain_at(x, y) is TerrainType.VOID
    assert np.isinf(arena.distance_to_water(x, y))
    # The caller's array is copied, not aliased.
    painted[y, x] = int(TerrainType.GRASS)
    assert arena.terrain_at(x, y) is TerrainType.VOID


# ----------------------------------------------------------------- whole games


def test_seeded_games_match_stored_perceptions_actions_and_results():
    """Seeds 16, 19 and 42: every perception hash, every action, every elimination and the winner are unchanged."""
    golden = load_golden()["games"]
    for seed in GAME_SEEDS:
        # Replay and compare.
        stored, live = golden[str(seed)], play_recorded_game(seed)
        assert live["ticks_recorded"] == stored["ticks_recorded"] == RECORDED_TICKS
        # Report the first differing tick, not a 200-line diff.
        for tick, (a, b) in enumerate(zip(live["perception_hashes"], stored["perception_hashes"], strict=True)):
            assert a == b, f"seed {seed}: perception differs at tick {tick}"
        for tick, (a, b) in enumerate(zip(live["actions"], stored["actions"], strict=True)):
            assert a == b, f"seed {seed}: actions differ at tick {tick}"
        # The rest of the game, played without recording.
        assert live["eliminations"] == stored["eliminations"], f"seed {seed}"
        assert live["winner_id"] == stored["winner_id"] and live["ticks"] == stored["ticks"], f"seed {seed}"


def _final_rng_state(config: SimulationConfig) -> str:
    """The generator state after a whole game, as text."""
    # Play the game to its end, then read the shared generator.
    game = Game(config, 0)
    game.run()
    return json.dumps(game.rng.bit_generator.state, sort_keys=True)


def test_final_generator_state_is_the_same_with_v2_flags_off_and_after_family_draws():
    """The state of Game.rng after a game is identical for a v1 config, an explicit all-off config, and a game whose
    family generators were drawn from first (a stray draw on the shared generator would change it).
    """
    # The v2 flags, imported here because only this test uses them.
    from hunger_games.extensions import FAMILIES, ExtensionConfig

    for seed in GAME_SEEDS:
        # The v1 config.
        reference = _final_rng_state(SimulationConfig(seed=seed))
        # The same game played again is the same.
        assert _final_rng_state(SimulationConfig(seed=seed)) == reference
        # An explicit all-off extension block.
        assert _final_rng_state(SimulationConfig(seed=seed, extensions=ExtensionConfig())) == reference
        # Draw from every family generator before and during the game: Game.rng must not notice.
        game = Game(SimulationConfig(seed=seed), 0)
        for name in FAMILIES:
            game.family_rngs.get(name).random(100)
        game.run()
        assert json.dumps(game.rng.bit_generator.state, sort_keys=True) == reference


# Regenerate the JSON from the live code (an intended change to the simulation only).
if __name__ == "__main__":
    GOLDEN.write_text(json.dumps(capture_reference(), separators=(",", ":")))
    print(f"wrote {GOLDEN} ({GOLDEN.stat().st_size} bytes)")
