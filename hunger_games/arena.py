"""arena.py - the world the tributes fight in.

An `Arena` owns the height map, the terrain grid, the supply grid, and some
pre-computed "where is the nearest water / grass" maps that players use to
navigate. It also knows its own shape, so the 74th-games open field and the
75th-games round arena are both just settings.
"""

# Trigonometry for placing podiums around a circle.
import math

# numpy for the grids.
import numpy as np

# The settings this module reads.
from hunger_games.config import ArenaShape, SimulationConfig

# The noise generator that shapes the land.
from hunger_games.noise import PerlinNoise

# The supply grids.
from hunger_games.resources import ResourceGrid

# The terrain types and the classifier.
from hunger_games.terrain import HUNT_DIFFICULTY, MOVE_SUCCESS, TerrainType, classify_heights

# The eight neighbouring cells around any cell, as (dx, dy) steps.
NEIGHBOUR_STEPS = [(-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0), (-1, 1), (0, 1), (1, 1)]
# The four orthogonal neighbours, used by the distance-map search.
CROSS_STEPS = [(0, -1), (-1, 0), (1, 0), (0, 1)]
# The step back toward the source for each CROSS_STEPS index, plus (0, 0) at index 4 for "never reached".
REVERSE_STEPS = np.array([(-dx, -dy) for dx, dy in CROSS_STEPS] + [(0, 0)], dtype=np.int8)
# The terrain type for each int8 code, so a lookup is a list index instead of an enum call.
TYPE_BY_CODE = [TerrainType(code) for code in range(len(TerrainType))]
# The hunting difficulty and the step-success chance by terrain code (the same numbers as the enum-keyed tables).
HUNT_BY_CODE = [HUNT_DIFFICULTY[kind] for kind in TYPE_BY_CODE]
MOVE_BY_CODE = [MOVE_SUCCESS[kind] for kind in TYPE_BY_CODE]


def sign(value: float) -> int:
    """Return -1, 0 or +1 depending on the sign of `value`."""
    # Positive numbers become +1, negatives -1, zero stays 0.
    return (value > 0) - (value < 0)


class Arena:
    """The terrain, supplies and geometry of one Hunger Games arena."""

    # A gentle height for each painted terrain type, so downhill still means something on hand-made maps.
    PAINTED_HEIGHTS = {
        TerrainType.VOID: 0.0,
        TerrainType.WATER: 0.1,
        TerrainType.SAND: 0.3,
        TerrainType.GRASS: 0.5,
        TerrainType.ROCK: 0.8,
    }

    def __init__(self, config: SimulationConfig, rng: np.random.Generator, terrain: np.ndarray | None = None) -> None:
        """Generate a fresh arena from the config, or build one around a painted terrain grid."""
        # Keep the config around for later lookups.
        self.config = config
        # Width in cells.
        self.width = config.width
        # Height in cells.
        self.height = config.height
        # The x coordinate of the middle cell.
        self.center_x = self.width // 2
        # The y coordinate of the middle cell.
        self.center_y = self.height // 2
        # Half the shorter side: the radius of the largest circle that fits the grid.
        self.radius = min(self.width, self.height) / 2.0 - 1.0
        # Give the noise its own seed drawn from the game's generator.
        noise_seed = int(rng.integers(0, 2**31 - 1))
        # Build the Perlin noise generator.
        self.noise = PerlinNoise(noise_seed)
        # More chaos means rougher terrain (extra detail layers stay louder).
        persistence = config.noise.persistence + 0.25 * config.chaos
        # Generate the 0-to-1 height map.
        self.heights = self.noise.grid(
            self.width,
            self.height,
            config.noise.scale,
            config.noise.octaves,
            persistence,
            config.noise.lacunarity,
        )
        # A painted map replaces the generated terrain entirely.
        if terrain is not None:
            # Use the painted grid (copied so later painting does not change a running game).
            self.terrain = np.array(terrain, dtype=np.int8)
            # Height comes from the terrain type plus a little noise for texture.
            self.heights = self._heights_from_terrain(self.terrain, self.heights)
        # Otherwise interpret the generated heights as terrain types.
        else:
            # Classify.
            self.terrain = classify_heights(self.heights, config.terrain)
            # If this is a round arena, cut away the corners of the square grid.
            if config.shape is ArenaShape.ROUND:
                # Mark everything outside the circle as VOID.
                self._carve_circle()
        # Start with an empty supply grid; a layout fills it in later.
        self.resources = ResourceGrid(self.width, self.height)
        # Build the lookup grids and the navigation maps from the finished terrain.
        self.set_terrain(self.terrain)

    def set_terrain(self, terrain: np.ndarray) -> None:
        """Adopt a terrain grid and rebuild every cache that depends on it.

        This is the one way to change terrain after construction: the boolean
        lookup grids, the plain-list copies the hot lookups read, and the
        water and grass distance fields are all rebuilt here.
        """
        # The int8 terrain code grid (a copy, so the caller's array stays theirs).
        self.terrain = np.array(terrain, dtype=np.int8)
        # Boolean grids: anywhere a tribute can stand, where the water is, and dry land inside the arena.
        self.walkable = self.terrain != int(TerrainType.VOID)
        self.water = self.terrain == int(TerrainType.WATER)
        self.land = self.walkable & ~self.water
        # Plain nested lists of the same grids: indexing a list of lists is several times faster than a numpy
        # scalar read, and it hands back real Python bools and floats.
        self._code_rows = self.terrain.tolist()
        self._walkable_rows = self.walkable.tolist()
        self._water_rows = self.water.tolist()
        self._land_rows = self.land.tolist()
        self._height_rows = self.heights.tolist()
        # Pre-compute how far every cell is from water and which way to walk.
        self.water_distance, self.water_direction = self._distance_field(TerrainType.WATER)
        # Same for grass, the best hunting ground.
        self.grass_distance, self.grass_direction = self._distance_field(TerrainType.GRASS)

    # ------------------------------------------------------------------ shape

    def _carve_circle(self) -> None:
        """Turn the square grid into a round arena by voiding the corners."""
        # Row and column index grids for every cell.
        ys, xs = np.indices((self.height, self.width))
        # Straight-line distance of every cell from the centre.
        distance = np.hypot(xs - self.center_x, ys - self.center_y)
        # Cells beyond the radius are outside the arena.
        outside = distance > self.radius
        # Mark them as VOID so nobody can stand there.
        self.terrain[outside] = int(TerrainType.VOID)
        # Flatten their height so the renderer shades them evenly.
        self.heights[outside] = 0.0

    @classmethod
    def _heights_from_terrain(cls, terrain: np.ndarray, noise: np.ndarray) -> np.ndarray:
        """Give a painted map plausible heights: a base per terrain type plus 10% noise."""
        # Start flat.
        heights = np.zeros(terrain.shape, dtype=float)
        # Fill in the base height of each terrain type.
        for kind, base in cls.PAINTED_HEIGHTS.items():
            # Cells of this type.
            heights[terrain == int(kind)] = base
        # Add a little of the generated noise so slopes exist within a terrain type.
        heights = heights + 0.1 * (noise - 0.5)
        # Keep the void flat and everything in range.
        heights[terrain == int(TerrainType.VOID)] = 0.0
        # Clamp to 0..1.
        return np.clip(heights, 0.0, 1.0)

    # ---------------------------------------------------------------- queries

    def in_bounds(self, x: int, y: int) -> bool:
        """Is (x, y) inside the grid?"""
        # Check both axes against the grid size.
        return 0 <= x < self.width and 0 <= y < self.height

    def terrain_code_at(self, x: int, y: int) -> int:
        """The int8 terrain code of a cell (0, VOID, if off the grid)."""
        # Off-grid counts as void.
        if not (0 <= x < self.width and 0 <= y < self.height):
            return 0
        # Read the list copy of the grid (note: grids are indexed [row][column] = [y][x]).
        return self._code_rows[y][x]

    def terrain_at(self, x: int, y: int) -> TerrainType:
        """The terrain type of a cell (VOID if off the grid)."""
        # Turn the code into the enum member by list index, not by calling the enum.
        return TYPE_BY_CODE[self.terrain_code_at(x, y)]

    def is_walkable(self, x: int, y: int) -> bool:
        """Can a player stand here? (Everything but VOID.)"""
        # Off-grid is void, so not walkable; otherwise read the pre-computed grid.
        return 0 <= x < self.width and 0 <= y < self.height and self._walkable_rows[y][x]

    def is_water(self, x: int, y: int) -> bool:
        """Is this cell water?"""
        # Off-grid is void, so not water; otherwise read the pre-computed grid.
        return 0 <= x < self.width and 0 <= y < self.height and self._water_rows[y][x]

    def is_land(self, x: int, y: int) -> bool:
        """Is this cell dry land inside the arena?"""
        # Walkable and not water, from the pre-computed grid.
        return 0 <= x < self.width and 0 <= y < self.height and self._land_rows[y][x]

    def height_at(self, x: int, y: int) -> float:
        """The 0-to-1 height of a cell."""
        # Read the list copy of the height map (already Python floats).
        return self._height_rows[y][x]

    def hunt_difficulty_at(self, x: int, y: int) -> float:
        """How hard it is to find food in this cell."""
        # Look the terrain code's difficulty up in the table.
        return HUNT_BY_CODE[self.terrain_code_at(x, y)]

    def move_success_at(self, x: int, y: int) -> float:
        """The chance that a step into this cell succeeds."""
        # Look the terrain code's speed up in the table.
        return MOVE_BY_CODE[self.terrain_code_at(x, y)]

    def distance_from_center(self, x: int, y: int) -> float:
        """Straight-line distance from the centre, in cells."""
        # Pythagoras.
        return math.hypot(x - self.center_x, y - self.center_y)

    def normalized_distance_from_center(self, x: int, y: int) -> float:
        """Distance from the centre as a fraction: 0.0 at the middle, 1.0 at the edge."""
        # Divide by the radius and clamp so square corners never exceed 1.0.
        return min(1.0, self.distance_from_center(x, y) / self.radius)

    def direction_to_center(self, x: int, y: int) -> tuple[int, int]:
        """A single (dx, dy) step toward the centre."""
        # Step in the direction of the centre along each axis.
        return sign(self.center_x - x), sign(self.center_y - y)

    def downhill_direction(self, x: int, y: int) -> tuple[int, int]:
        """The neighbouring step that drops the most height, or (0, 0) if none is lower."""
        # The best step found so far (none yet).
        best_step = (0, 0)
        # The height to beat: the height where we stand.
        lowest = self._height_rows[y][x]
        # Local names for the grids and the bounds, so the loop does not look them up eight times.
        walkable_rows, height_rows, width, height = self._walkable_rows, self._height_rows, self.width, self.height
        # Try each of the eight neighbours.
        for dx, dy in NEIGHBOUR_STEPS:
            # The neighbour's coordinates.
            nx, ny = x + dx, y + dy
            # Skip neighbours off the grid or that we cannot stand on.
            if not (0 <= nx < width and 0 <= ny < height and walkable_rows[ny][nx]):
                continue
            # The neighbour's height.
            candidate = height_rows[ny][nx]
            # If it is lower than anything seen so far, remember it.
            if candidate < lowest:
                # New lowest height.
                lowest = candidate
                # New best step.
                best_step = (dx, dy)
        # Return the steepest downhill step.
        return best_step

    def direction_to_water(self, x: int, y: int) -> tuple[int, int]:
        """A single (dx, dy) step along the shortest path to water."""
        # Read the pre-computed direction map.
        return int(self.water_direction[y, x, 0]), int(self.water_direction[y, x, 1])

    def distance_to_water(self, x: int, y: int) -> float:
        """Number of steps to the nearest water cell."""
        # Read the pre-computed distance map.
        return float(self.water_distance[y, x])

    def direction_to_grass(self, x: int, y: int) -> tuple[int, int]:
        """A single (dx, dy) step along the shortest path to grass."""
        # Read the pre-computed direction map.
        return int(self.grass_direction[y, x, 0]), int(self.grass_direction[y, x, 1])

    def distance_to_grass(self, x: int, y: int) -> float:
        """Number of steps to the nearest grass cell."""
        # Read the pre-computed distance map.
        return float(self.grass_distance[y, x])

    # -------------------------------------------------------------- placement

    def snap_to_land(self, x: int, y: int) -> tuple[int, int]:
        """Return the nearest dry-land cell to (x, y), searching in growing rings."""
        # If we are already on land, nothing to do.
        if self.is_land(x, y):
            return x, y
        # Search rings of increasing size around the point.
        for ring in range(1, max(self.width, self.height)):
            # Check every cell whose Chebyshev distance equals `ring`.
            for dx in range(-ring, ring + 1):
                # Only the two edge rows of the ring need the full sweep.
                for dy in range(-ring, ring + 1):
                    # Skip cells strictly inside the ring (already checked).
                    if max(abs(dx), abs(dy)) != ring:
                        continue
                    # The candidate cell.
                    nx, ny = x + dx, y + dy
                    # First dry cell found wins.
                    if self.is_land(nx, ny):
                        return nx, ny
        # An arena with no land at all falls back to the centre.
        return self.center_x, self.center_y

    def snap_to_walkable(self, x: int, y: int) -> tuple[int, int]:
        """Return the nearest cell inside the arena (water allowed), searching in growing rings."""
        # Already inside.
        if self.is_walkable(x, y):
            return x, y
        # Search rings of increasing size around the point.
        for ring in range(1, max(self.width, self.height)):
            # Every cell on the ring.
            for dx in range(-ring, ring + 1):
                # Both axes.
                for dy in range(-ring, ring + 1):
                    # Skip cells strictly inside the ring (already checked).
                    if max(abs(dx), abs(dy)) != ring:
                        continue
                    # The candidate cell.
                    nx, ny = x + dx, y + dy
                    # First walkable cell wins.
                    if self.is_walkable(nx, ny):
                        return nx, ny
        # Fall back to the centre.
        return self.center_x, self.center_y

    def snap_to_podium(self, x: int, y: int) -> tuple[int, int]:
        """Snap a podium onto a legal cell: any arena cell if water podiums are allowed, else dry land."""
        # The config decides whether tributes may start in the water.
        if self.config.allow_water_podiums:
            return self.snap_to_walkable(x, y)
        # Otherwise dry land only.
        return self.snap_to_land(x, y)

    def edge_positions(self, count: int) -> list[tuple[int, int]]:
        """Evenly spaced podiums along the outer edge of the arena."""
        # Collect the positions here.
        positions = []
        # Round arenas: walk around a circle just inside the boundary.
        if self.config.shape is ArenaShape.ROUND:
            # One podium per player.
            for index in range(count):
                # Angle around the circle for this podium.
                angle = 2.0 * math.pi * index / count
                # Stay a few cells inside the boundary.
                ring_radius = self.radius - 3.0
                # x position on the circle.
                x = int(round(self.center_x + math.cos(angle) * ring_radius))
                # y position on the circle.
                y = int(round(self.center_y + math.sin(angle) * ring_radius))
                # Nudge onto the arena if needed.
                positions.append(self.snap_to_podium(x, y))
            # Done with the round case.
            return positions
        # Open-field arenas: walk around the rectangle a few cells inside the edge.
        inset = 3
        # The rectangle's inner width and height.
        inner_w = self.width - 2 * inset
        # Inner height.
        inner_h = self.height - 2 * inset
        # Total length of the rectangle's perimeter.
        perimeter = 2 * (inner_w + inner_h)
        # One podium per player.
        for index in range(count):
            # How far along the perimeter this podium sits.
            t = perimeter * index / count
            # Top edge, left to right.
            if t < inner_w:
                x, y = inset + t, inset
            # Right edge, top to bottom.
            elif t < inner_w + inner_h:
                x, y = inset + inner_w, inset + (t - inner_w)
            # Bottom edge, right to left.
            elif t < 2 * inner_w + inner_h:
                x, y = inset + inner_w - (t - inner_w - inner_h), inset + inner_h
            # Left edge, bottom to top.
            else:
                x, y = inset, inset + inner_h - (t - 2 * inner_w - inner_h)
            # Nudge onto the arena if needed.
            positions.append(self.snap_to_podium(int(round(x)), int(round(y))))
        # Hand back all the podiums.
        return positions

    # ----------------------------------------------------------- navigation

    def _distance_field(self, target: TerrainType) -> tuple[np.ndarray, np.ndarray]:
        """Breadth-first search outward from every cell of `target` type.

        Returns two grids: the number of steps from each cell to the nearest
        target cell, and the (dx, dy) step that leads there.

        The search is done one whole layer at a time with numpy: every cell at
        distance d is a "frontier", and all four neighbours of every frontier
        cell are offered at once. A plain cell-by-cell BFS gives each cell the
        direction of the first neighbour that reached it, in queue order; to
        reproduce that exactly, each candidate carries a key made of its
        parent's position in the frontier and the step index, and the lowest
        key claims the cell. The new frontier is kept in key order, which is
        the order the plain BFS would have queued it, so the next layer's ties
        break the same way too.
        """
        # Pad the grid with one ring of void so a neighbour index can never fall off the edge.
        padded_width = self.width + 2
        # Flat walkable mask over the padded grid (the padding ring is False).
        walkable = np.pad(self.walkable, 1).ravel()
        # Flat index offsets of the four CROSS_STEPS neighbours, in the same order as the plain BFS.
        offsets = np.array([dy * padded_width + dx for dx, dy in CROSS_STEPS], dtype=np.int64)
        # The step index of the four offsets, 0 to 3, matching CROSS_STEPS.
        step_indices = np.arange(4, dtype=np.int64)
        # Every cell starts unreached (-1 steps) with the "never reached" direction code 4.
        steps = np.full(walkable.shape, -1, dtype=np.int64)
        code = np.full(walkable.shape, 4, dtype=np.uint8)
        # The first frontier is every target cell, in row-major order like the plain BFS's seeding loop.
        frontier = np.flatnonzero(np.pad(self.terrain == int(target), 1))
        # Sources are zero steps from themselves.
        steps[frontier] = 0
        # Expand layer by layer until a layer reaches nothing new.
        level = 0
        while frontier.size:
            # This layer sits one step further out.
            level += 1
            # Every frontier cell offers its four neighbours: candidate index = parent index + offset.
            candidates = (frontier[None, :] + offsets[:, None]).ravel()
            # The claim key: parent's queue position times four, plus the step index (lower wins, as in the plain BFS).
            keys = (np.arange(frontier.size, dtype=np.int64)[None, :] * 4 + step_indices[:, None]).ravel()
            # Keep only walkable cells nobody has reached yet.
            usable = walkable[candidates] & (steps[candidates] < 0)
            candidates, keys = candidates[usable], keys[usable]
            # Sort the candidates by key, so the first mention of a cell is its rightful claimant.
            order = np.argsort(keys, kind="stable")
            candidates, keys = candidates[order], keys[order]
            # Mark the first mention of each distinct cell (np.unique returns the index of the first occurrence).
            first = np.zeros(candidates.size, dtype=bool)
            first[np.unique(candidates, return_index=True)[1]] = True
            # The new frontier, in claim order, is the plain BFS's queue order for this layer.
            frontier = candidates[first]
            # Record the distance and the step index that reached each new cell.
            steps[frontier] = level
            code[frontier] = keys[first] % 4
        # Unpad the step counts; unreached cells (-1) become infinitely far.
        distance = steps.reshape(self.height + 2, padded_width)[1:-1, 1:-1].astype(float)
        distance[distance < 0] = np.inf
        # Turn each cell's step index into the reverse step back toward the source ((0, 0) where never reached).
        direction = REVERSE_STEPS[code.reshape(self.height + 2, padded_width)[1:-1, 1:-1]]
        # Return both maps.
        return distance, direction
