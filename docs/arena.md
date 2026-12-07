# `arena.py`

**Source:** [hunger_games/arena.py](../hunger_games/arena.py)
**Depends on:** [config.py](config.md) (`ArenaShape`, `SimulationConfig`), [noise.py](noise.md) (`PerlinNoise`), [resources.py](resources.md) (`ResourceGrid`), [terrain.py](terrain.md) (`HUNT_DIFFICULTY`, `MOVE_SUCCESS`, `TerrainType`, `classify_heights`), `numpy`, and the standard library (`math`).
**Used by:** [game.py](game.md) (builds one per game), [gamemaker.py](gamemaker.md), [player.py](player.md) (`Arena`, `sign`), the dashboard's `ui/painter.py` (`Arena._heights_from_terrain`), [tests/test_arena.md](tests/test_arena.md) and [tests/test_arena_equivalence.md](tests/test_arena_equivalence.md) (keeps the 0.11 implementations as references and proves the 0.12.0 rewrite returns the same values).

## Purpose

An `Arena` is the world. It owns the height map, the terrain grid, the supply grid, and two pre-computed navigation maps ("how far to the nearest water, and which way") that tributes use to find a drink or a hunting ground. It also knows its own geometry, so the 74th-games open field and the 75th-games round arena are both just a setting.

This is the chapter 4 pipeline: Perlin noise makes a height map, the height map is classified into water, sand, grass and rock, and a round arena is carved out of the square grid by marking the corners `VOID`. The arena then builds breadth-first-search distance fields so a player anywhere can take one step toward water without doing any pathfinding of their own.

New in this version is the **painted terrain override**. The dashboard lets a game maker paint a map by hand. `Arena(config, rng, terrain=grid)` skips generation and adopts the painted grid, then gives it plausible heights from `PAINTED_HEIGHTS` plus a little noise so "downhill" still means something. `Game` passes `scenario.terrain` here (see [scenario.md](scenario.md)).

Also new: `snap_to_walkable` and `snap_to_podium`, which support the `allow_water_podiums` setting, and `move_success_at`, which lets `Player.move` fail a step into water or rock.

Release 0.12.0 made the arena fast without changing a single value it returns. Before, every `is_walkable` call built a `TerrainType` enum from the grid, and the two distance fields walked the grid cell by cell with 2 million of those calls per game, a third of a game's whole running time. Now `set_terrain` builds boolean grids (`walkable`, `water`, `land`) and plain Python list copies once, the lookups read those, and `_distance_field` expands the search one whole layer at a time with numpy while carrying enough bookkeeping to break every tie exactly as the old cell-by-cell search did. The benchmark and the profile are under `_distance_field` below.

## Concepts you need

**numpy grids indexed `[y, x]`.** Row first. Every public method takes `(x, y)` and flips it internally.

**Boolean masks.** `self.terrain[outside] = 0` writes to every cell where the boolean array `outside` is `True`. `heights[terrain == 3] = 0.5` is the same trick.

**`np.indices` and `np.hypot`.** `np.indices((h, w))` gives two grids holding each cell's row and column. `np.hypot(a, b)` is `sqrt(a*a + b*b)` for whole arrays at once.

**Chebyshev rings.** `max(abs(dx), abs(dy)) == ring` picks the square ring of cells exactly `ring` steps out. The snap methods search these rings from small to large.

**Breadth-first search (BFS).** Start from every target cell at distance 0, expand to unvisited neighbours one layer at a time using a queue. The first time BFS reaches a cell it has found the shortest path. The classic version takes one cell off the front of the queue, looks at its four neighbours, and appends the new ones to the back.

**Layered BFS with a frontier.** Every cell at distance `d` is the *frontier*. All four neighbours of all frontier cells can be offered at once with numpy array arithmetic, and the ones that are walkable and unreached become the next frontier at distance `d + 1`. That gives the same distances as the classic version with far fewer Python steps.

**Tie-breaking.** When two frontier cells both touch the same new cell, the classic BFS gives the new cell the direction of whichever parent came out of the queue first, and, for one parent, whichever of its four steps comes first in `CROSS_STEPS`. The layered version reproduces this by giving every candidate a *key*: `parent's position in the frontier * 4 + step index`. The lowest key wins, and the new frontier is kept sorted by key, which is exactly the order the classic queue would hold it in. See `_distance_field`.

**Padding.** `np.pad(grid, 1)` adds a one-cell border of zeros. With the border in place a neighbour index can never fall off the edge of the flat array, so no bounds checks are needed inside the search.

**Lists of lists versus numpy scalars.** Reading one element of a numpy array (`grid[y, x]`) costs about a tenth of a microsecond and hands back a numpy scalar that then needs converting. Reading `rows[y][x]` from a plain list of lists is several times faster and gives a real Python `bool` or `float`. `set_terrain` makes these list copies with `.tolist()`; the hot lookups read them.

**Class attributes and `classmethod`.** `PAINTED_HEIGHTS` lives on the class, not on each instance. `_heights_from_terrain` is a `@classmethod` so the dashboard's painter can call it without building an `Arena`.

**Leading underscore.** `_carve_circle`, `_heights_from_terrain` and `_distance_field` are internal helpers. Nothing stops you calling them, but they are not the public interface.

## Walkthrough

### `NEIGHBOUR_STEPS`

```python
NEIGHBOUR_STEPS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
```

The eight surrounding cells as `(dx, dy)` steps. Used by `downhill_direction`.

### `CROSS_STEPS`

```python
CROSS_STEPS = [(0, -1), (-1, 0), (1, 0), (0, 1)]
```

The four orthogonal neighbours. The distance-field BFS uses these so "distance" counts whole steps.

### `REVERSE_STEPS`

```python
REVERSE_STEPS = np.array([(-dx, -dy) for dx, dy in CROSS_STEPS] + [(0, 0)], dtype=np.int8)
```

Five rows: for each `CROSS_STEPS` index the step *back* toward the source, and a fifth row `(0, 0)` for cells the search never reached. `_distance_field` records a step index per cell and turns the whole grid into directions with one fancy-indexing lookup, `REVERSE_STEPS[codes]`.

### `TYPE_BY_CODE`, `HUNT_BY_CODE`, `MOVE_BY_CODE`

```python
TYPE_BY_CODE = [TerrainType(code) for code in range(len(TerrainType))]
HUNT_BY_CODE = [HUNT_DIFFICULTY[kind] for kind in TYPE_BY_CODE]
MOVE_BY_CODE = [MOVE_SUCCESS[kind] for kind in TYPE_BY_CODE]
```

Lists indexed by the int8 terrain code. Calling `TerrainType(3)` costs about a microsecond; `TYPE_BY_CODE[3]` is the same enum member for a fraction of that. The two tables hold the same numbers as the enum-keyed dictionaries in `terrain.py`, just in code order.

### `sign`

```python
def sign(value: float) -> int
```

Returns `-1`, `0` or `1`. The trick `(value > 0) - (value < 0)` subtracts two booleans. `Player` imports it too.

### `Arena.PAINTED_HEIGHTS`

```python
PAINTED_HEIGHTS = {
    TerrainType.VOID: 0.0,
    TerrainType.WATER: 0.1,
    TerrainType.SAND: 0.3,
    TerrainType.GRASS: 0.5,
    TerrainType.ROCK: 0.8,
}
```

| Terrain | Base height |
| --- | --- |
| `VOID` | `0.0` |
| `WATER` | `0.1` |
| `SAND` | `0.3` |
| `GRASS` | `0.5` |
| `ROCK` | `0.8` |

A gentle height for each painted terrain type. Water is lowest and rock highest, in the same order the generated thresholds produce, so `downhill_direction` still leads toward water on a hand-made map.

### `Arena.__init__`

```python
def __init__(self, config: SimulationConfig, rng: np.random.Generator, terrain: np.ndarray | None = None) -> None
```

Builds the world. Step by step:

1. Stores `config`, `width`, `height`, `center_x = width // 2`, `center_y = height // 2` and `radius = min(width, height) / 2.0 - 1.0`.
2. Draws a noise seed from `rng` and builds a `PerlinNoise`.
3. Computes `persistence = config.noise.persistence + 0.25 * config.chaos`, so more chaos means rougher land.
4. Generates the `0..1` height map with `noise.grid(width, height, scale, octaves, persistence, lacunarity)`.
5. **If `terrain` is given:** copies it into an `int8` grid and replaces the heights with `_heights_from_terrain(terrain, heights)`. No classification and no circle carving happen; the painted map is taken as is.
6. **Otherwise:** classifies the heights with `classify_heights(heights, config.terrain)` and, if `config.shape is ArenaShape.ROUND`, calls `_carve_circle`.
7. Creates an empty `ResourceGrid` (a layout fills it later).
8. Calls `set_terrain(self.terrain)`, which builds the lookup grids and pre-computes `water_distance, water_direction` and `grass_distance, grass_direction` with `_distance_field`.

The noise is generated even for a painted map. That keeps the random stream identical either way and gives the painted map its texture.

### `Arena.set_terrain`

```python
def set_terrain(self, terrain: np.ndarray) -> None
```

The one way terrain changes after construction, and the last step of construction itself. It copies the grid into `self.terrain` (int8), then rebuilds everything that depends on it:

| Attribute | What it holds |
| --- | --- |
| `walkable` | boolean grid, `terrain != VOID` |
| `water` | boolean grid, `terrain == WATER` |
| `land` | boolean grid, `walkable & ~water` |
| `_code_rows`, `_walkable_rows`, `_water_rows`, `_land_rows`, `_height_rows` | the same grids, and the heights, as plain lists of lists for the scalar lookups |
| `water_distance`, `water_direction`, `grass_distance`, `grass_direction` | the two distance fields |

If you ever paint a cell of a live arena, do it by copying `arena.terrain`, editing the copy and calling `arena.set_terrain(copy)`. Writing into `arena.terrain` directly leaves every cache stale. Nothing in the package does that: the dashboard's painter owns its own grid and builds a fresh `Arena` from it, and the game makers' circle does not touch terrain. `tests/test_arena_equivalence.py::test_set_terrain_refreshes_every_lookup` paints a cell and checks every view of it changes together.

### `Arena._carve_circle`

```python
def _carve_circle(self) -> None
```

Builds row and column index grids, measures every cell's distance from the centre with `np.hypot`, and marks cells beyond `radius` as `VOID` with height `0.0`. Only called for generated round arenas.

### `Arena._heights_from_terrain`

```python
@classmethod
def _heights_from_terrain(cls, terrain: np.ndarray, noise: np.ndarray) -> np.ndarray
```

Gives a painted map plausible heights. Starts flat, writes each type's `PAINTED_HEIGHTS` base into the matching cells, adds `0.1 * (noise - 0.5)` so slopes exist within a terrain type, forces `VOID` back to `0.0`, and clips to `0..1`. `ui/painter.py` calls this directly so the dashboard preview shades hills the same way a game will.

### `Arena.in_bounds`

```python
def in_bounds(self, x: int, y: int) -> bool
```

`0 <= x < width and 0 <= y < height`.

### `Arena.terrain_code_at`

```python
def terrain_code_at(self, x: int, y: int) -> int
```

The int8 code of a cell as a plain `int`, `0` (`VOID`) off the grid. This is the one bounds check the other lookups share; it reads `_code_rows[y][x]`.

### `Arena.terrain_at`

```python
def terrain_at(self, x: int, y: int) -> TerrainType
```

The cell's `TerrainType`, or `VOID` if off the grid: `TYPE_BY_CODE[self.terrain_code_at(x, y)]`. Because off-grid is `VOID`, callers rarely need to check bounds themselves. Keep using this when you need the enum member (the perception's `terrain_here`, the renderer); the three predicates below are cheaper when you only need a yes or no.

### `Arena.is_walkable`

```python
def is_walkable(self, x: int, y: int) -> bool
```

Anything but `VOID`, so water counts as walkable. Off-grid is `False`. Reads `_walkable_rows` after an inline bounds check, so no enum is built.

### `Arena.is_water`

```python
def is_water(self, x: int, y: int) -> bool
```

True when the cell is `WATER`; `False` off the grid. Reads `_water_rows`.

### `Arena.is_land`

```python
def is_land(self, x: int, y: int) -> bool
```

Walkable and not water; `False` off the grid. Reads `_land_rows`. Layouts only scatter loot on land.

### `Arena.height_at`

```python
def height_at(self, x: int, y: int) -> float
```

The `0..1` height from `_height_rows`, already a Python float. No bounds check, so keep `x, y` inside the grid.

### `Arena.hunt_difficulty_at`

```python
def hunt_difficulty_at(self, x: int, y: int) -> float
```

`HUNT_BY_CODE[self.terrain_code_at(x, y)]`: grass `0.2`, water `0.6`, sand `0.8`, rock `0.9`, void `1.0`.

### `Arena.move_success_at`

```python
def move_success_at(self, x: int, y: int) -> float
```

`MOVE_BY_CODE[self.terrain_code_at(x, y)]`: the chance a step *into* this cell succeeds.

| Terrain | Chance |
| --- | --- |
| `GRASS` | `1.0` |
| `SAND` | `0.85` |
| `ROCK` | `0.6` |
| `WATER` | `0.5` |
| `VOID` | `0.0` |

`Player.move` rolls `rng.random() > arena.move_success_at(nx, ny)` and stays put on a failure. Wading and climbing are slow, which is how chases get resolved.

### `Arena.distance_from_center`

```python
def distance_from_center(self, x: int, y: int) -> float
```

Straight-line distance in cells, via `math.hypot`.

### `Arena.normalized_distance_from_center`

```python
def normalized_distance_from_center(self, x: int, y: int) -> float
```

Distance divided by `radius`, capped at `1.0` so the corners of a square arena never exceed the edge. `RingLayout` builds its whole gradient from this.

### `Arena.direction_to_center`

```python
def direction_to_center(self, x: int, y: int) -> tuple[int, int]
```

`(sign(center_x - x), sign(center_y - y))`: one diagonal-allowed step toward the middle.

### `Arena.downhill_direction`

```python
def downhill_direction(self, x: int, y: int) -> tuple[int, int]
```

Checks all eight walkable neighbours and returns the step to the lowest one, or `(0, 0)` if none is lower than where you stand. Water lies in the valleys, so this is a cheap way to look for it without a map. Every tribute calls it every tick, so the loop binds `_walkable_rows`, `_height_rows`, `width` and `height` to local names once and does the bounds check inline instead of calling `is_walkable` and `height_at` eight times. Strictly lower (`<`) wins, so among equal heights the first neighbour in `NEIGHBOUR_STEPS` order keeps the step, as before.

### `Arena.direction_to_water` and `Arena.distance_to_water`

```python
def direction_to_water(self, x: int, y: int) -> tuple[int, int]
def distance_to_water(self, x: int, y: int) -> float
```

Read the pre-computed maps. Distance is in steps; it is `inf` if no water is reachable. Direction is `(0, 0)` on a water cell or an unreachable one.

### `Arena.direction_to_grass` and `Arena.distance_to_grass`

```python
def direction_to_grass(self, x: int, y: int) -> tuple[int, int]
def distance_to_grass(self, x: int, y: int) -> float
```

The same for grass, the best hunting ground.

### `Arena.snap_to_land`

```python
def snap_to_land(self, x: int, y: int) -> tuple[int, int]
```

Returns `(x, y)` if it is already dry land. Otherwise searches Chebyshev rings of growing size and returns the first land cell found. Falls back to the centre if the arena has no land at all.

### `Arena.snap_to_walkable`

```python
def snap_to_walkable(self, x: int, y: int) -> tuple[int, int]
```

Identical search, but accepts any non-`VOID` cell including water. Used when a podium is allowed to stand in the sea.

### `Arena.snap_to_podium`

```python
def snap_to_podium(self, x: int, y: int) -> tuple[int, int]
```

The single place that reads `config.allow_water_podiums`: `True` calls `snap_to_walkable`, `False` calls `snap_to_land`. Both layouts and `Game._place_players` (for roster podiums from a scenario) go through this, so the setting is honoured everywhere.

### `Arena.edge_positions`

```python
def edge_positions(self, count: int) -> list[tuple[int, int]]
```

Evenly spaced podiums along the outer edge. For `ROUND` arenas it walks a circle of radius `radius - 3.0`. For open fields it walks the perimeter of a rectangle inset `3` cells from the border, converting a distance `t` along the perimeter into a point on the top, right, bottom or left edge in turn. Every point is passed through `snap_to_podium`.

### `Arena._distance_field`

```python
def _distance_field(self, target: TerrainType) -> tuple[np.ndarray, np.ndarray]
```

Breadth-first search from every cell of `target` type at once. Returns two grids: `distance` (`float`, `inf` where unreachable) and `direction` (shape `(height, width, 2)`, `int8`). When the search steps from a cell to a neighbour with `(dx, dy)`, the neighbour's direction is recorded as `(-dx, -dy)`, the reverse step, because that is the way *back* toward the source. Only walkable cells are expanded, so paths never cross `VOID`. Unreachable cells keep `inf` and `(0, 0)`.

**What the 0.11 version did.** A `deque` of `(x, y)` cells. Pop the front, try the four `CROSS_STEPS` in order, and for each walkable, unreached neighbour write the distance and the reverse step and append it. On a 120 by 120 arena that is about 86,000 `is_walkable` calls per field, each building an enum, which is why two fields took a third of a game. The exact code is kept as `reference_distance_field` in `tests/test_arena_equivalence.py`.

**What the 0.12.0 version does.** The same search, one layer at a time, on a flat padded array:

1. `walkable = np.pad(self.walkable, 1).ravel()`: the boolean grid with a border of `False`, flattened. In the padded grid the four neighbours of flat index `i` are `i - (width + 2)`, `i - 1`, `i + 1`, `i + (width + 2)`; these `offsets` are in `CROSS_STEPS` order.
2. `steps` starts at `-1` everywhere (unreached) and `code` at `4` (the "no direction" row of `REVERSE_STEPS`). The first frontier is every target cell, in row-major order, the same order the old seeding loop queued them.
3. Each round: `candidates = frontier + offsets` for all four offsets at once, and for each candidate a `key = parent position in the frontier * 4 + step index`. Drop candidates that are not walkable or already reached. Sort the rest by key (`np.argsort(..., kind="stable")`) and keep the first mention of each distinct cell (`np.unique(..., return_index=True)`). Those cells, in key order, are the next frontier; they get `steps = level` and `code = key % 4`.
4. When a round reaches nothing new, unpad, turn `-1` into `inf`, and map the codes to arrows with `REVERSE_STEPS[code]`.

Why the key reproduces the old ties: in the old search a cell is claimed by the first parent to come off the queue that touches it, and within one parent by the first `CROSS_STEPS` step. "First off the queue" is "lowest position in the frontier", and keeping the new frontier in key order makes positions in the *next* frontier match the old queue order too, so the argument carries from layer to layer.

**Benchmark.** Three candidates were timed against the 0.11 search on generated arenas (one round, one open field per size, both targets, 7 repetitions each, medians), all producing identical distance and direction grids on those arenas and on 200 random grids: (a) the same cell-by-cell search over a padded flat `bytearray` with a `deque`, (b) the numpy layered search above, (c) like (a) but iterating a growing list instead of popping a deque.

| Arena size | 0.11 deque BFS | (a) flat bytearray + deque | (b) numpy layered | (c) flat bytearray + list |
| --- | --- | --- | --- | --- |
| 30 | 1.85 ms | 0.29 ms | 0.23 ms | 0.25 ms |
| 60 | 8.16 ms | 1.08 ms | 0.53 ms | 0.98 ms |
| 120 | 31.74 ms | 4.56 ms | 1.62 ms | 3.95 ms |
| 160 | 60.74 ms | 8.41 ms | 2.66 ms | 7.11 ms |

(b) was chosen: fastest at every size, 20 times faster than 0.11 at the default 120, and exact. The pure-Python candidates were seven to eight times faster than 0.11 and would have been an acceptable fallback had the layered version failed the tie test.

**Profile, 12 default games, cProfile, one process.** Both columns were measured back to back on the same busy machine (load average above 10), so the absolute numbers are inflated and only the ratio is reliable; the task's own baseline on a quiet machine was about 13 s for the same 12 games.

| Function | Before: calls | Before: cumulative s | After: calls | After: cumulative s |
| --- | --- | --- | --- | --- |
| whole run (profiled) | | 12.44 | | 7.67 |
| whole run (no profiler, wall) | | 6.82 | | 3.58 |
| `Arena.__init__` | 12 | 2.66 | 12 | 0.16 |
| `Arena._distance_field` | 24 | 2.57 | 24 | 0.05 |
| `Arena.is_walkable` | 2,072,710 | 2.74 | 45,622 | 0.02 |
| `Arena.terrain_at` | 2,469,759 | 2.77 | 58,986 | 0.04 |
| `Game.step` | 5,371 | 9.21 | 5,371 | 7.37 |
| `Player.perceive` | 58,986 | 3.79 | 58,986 | 2.68 |
| `Player._scan_resources` | 58,986 | 0.83 | 58,986 | 0.88 |
| `Arena.downhill_direction` | 58,986 | 1.08 | 58,986 | 0.20 |
| `VotingBrain.decide` | 58,986 | 4.09 | 58,986 | 3.52 |
| `Ballot.winner` | 58,986 | 1.74 | 58,986 | 1.69 |
| `VotingBrain.urgency` | 60,460 | 0.42 | 60,460 | 0.07 |

Arena construction went from a fifth of the run to two percent. What remains is `Game.step`: the `Perception` dataclass itself and `rng.choice` in `Ballot.winner` (the chaos draw, which must stay exactly as it is), neither of which this release touches. `_scan_resources` did not move measurably; its cost is `np.nonzero` on the window, not the arithmetic after it.

## How to use it / experiment

Generate an arena and inspect it:

```python
import numpy as np
from hunger_games.arena import Arena
from hunger_games.config import ArenaShape, SimulationConfig
from hunger_games.terrain import TerrainType

config = SimulationConfig(width=60, height=60, shape=ArenaShape.ROUND, seed=1)
arena = Arena(config, np.random.default_rng(1))
print(arena.terrain_at(0, 0).name)                     # VOID
print(arena.distance_to_water(arena.center_x, arena.center_y))
print(arena.direction_to_water(arena.center_x, arena.center_y))
```

Build an arena from a painted map:

```python
painted = np.full((40, 40), int(TerrainType.GRASS), dtype=np.int8)
painted[15:25, 15:25] = int(TerrainType.WATER)
arena = Arena(SimulationConfig(width=40, height=40), np.random.default_rng(0), terrain=painted)
print(arena.is_water(20, 20), arena.height_at(20, 20) < arena.height_at(5, 5))  # True True
```

See the podium setting in action:

```python
dry = Arena(SimulationConfig(width=40, height=40, allow_water_podiums=False, seed=2), np.random.default_rng(2))
assert all(dry.is_land(x, y) for x, y in dry.edge_positions(24))
```

Test how terrain slows movement on the painted map above:

```python
print(arena.move_success_at(20, 20))   # 0.5, a water cell
print(arena.move_success_at(5, 5))     # 1.0, a grass cell
```

## Gotchas

- **A painted map is never carved.** `config.shape` is ignored when `terrain` is given. If you want a round painted arena, paint the `VOID` corners yourself.
- **A painted map must match `config.width` and `config.height`.** The arena reads its size from the config, not from the array. A mismatch breaks the distance fields and the renderer.
- **`is_walkable` includes water.** Use `is_land` when you mean dry ground.
- **`height_at` does no bounds check.** Off-grid coordinates raise `IndexError`; `terrain_at` is the safe one.
- **`distance_to_water` can be `inf`.** An arena with no water, or a painted island of `VOID`, gives infinite distance and a `(0, 0)` direction. The voting brain treats `inf` as "no water known".
- **Chaos changes the map.** `persistence` gets `0.25 * chaos` added, so `chaos` is not just about dice.
- **Every cache hangs off `set_terrain`.** If you write into `arena.terrain` or `arena.heights` directly after construction, `is_walkable`, `height_at`, `downhill_direction` and the distance fields all keep answering from the old grid. Edit a copy and call `set_terrain(copy)`, or build a new arena.
- **`_distance_field` depends on `self.walkable` and `self.terrain`.** It is only valid to call from `set_terrain`, after those are set. The boolean grids are also public: `arena.land` is handy for "every dry cell" without a Python loop.
- **Direction ties are part of the contract.** A faster distance field that gives a different but equally short arrow is not the same simulation: thirsty tributes would walk different paths and every seeded replay would change. `tests/test_arena_equivalence.py` compares against the original cell-by-cell search on 240 grids and three stored games.
- **`radius` is measured from the shorter side.** In a non-square grid the round arena is a circle, not an ellipse, and `normalized_distance_from_center` caps at `1.0` past it.
