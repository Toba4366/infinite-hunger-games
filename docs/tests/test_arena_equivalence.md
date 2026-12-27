# `test_arena_equivalence.py`

**Source:** [tests/test_arena_equivalence.py](../../tests/test_arena_equivalence.py)
**Data:** [tests/golden_arena/reference.json](../../tests/golden_arena/reference.json) (98 KB, captured from the untouched 0.11 code)
**Tests:** [../arena.md](../arena.md) (`Arena.set_terrain`, `_distance_field`, `terrain_at`, `is_walkable`, `is_water`, `is_land`, `height_at`, `hunt_difficulty_at`, `move_success_at`, `downhill_direction`), [../player.md](../player.md) (`Player._scan_resources`, `perceive`), [../brain/voting.md](../brain/voting.md) (`VotingBrain.urgency`, `gene`, `Ballot.winner`), [../game.md](../game.md) (whole seeded games)

## Purpose

Release 0.12.0 made arena construction, terrain lookups, perception and the voting brain faster. The rule for that release was that no value anywhere may change: the same seed must give the same arena, the same perception vectors, the same actions, the same deaths and the same winner, bit for bit. A speedup that changes a tie-break in the distance field or a last digit in a vote is not a speedup, it is a different simulation, and every result in `docs/results/` would stop being reproducible.

This file is the proof. It does two things. First, it keeps the **original 0.11 implementations** of everything that was rewritten as plain functions at the top (`reference_distance_field`, `reference_terrain_at`, `reference_downhill_direction`, `reference_scan_resources`, `reference_urgency`) and compares the live code against them on hundreds of random inputs. Second, it compares the live code against **stored outputs** in `golden_arena/reference.json`, which were written by the 0.11 code before any change was made: hashes of the four distance and direction fields of 40 random grids, three 7 by 7 grids with their fields written out in full, and for three seeded games (seeds 16, 19, 42; 24 voting tributes; 60 by 60 arena) one hash per tick of every tribute's perception vector for 200 ticks, every action, every elimination and the winner.

The random comparisons catch a wrong rewrite directly and say which function is wrong. The stored games catch anything the targeted tests missed, including a change in random-number consumption: a single extra or missing `rng` call shifts every later draw and the action sequence diverges within a tick or two.

## Concepts you need

**Reference implementation.** A copy of the old code kept only to be compared against. It is slow and that is fine; it runs once in the test suite, not 59,000 times a game.

**Hashing an array.** `digest()` takes the raw bytes of a numpy array (`tobytes()`) and runs SHA-256 over them, keeping 24 hex characters. Two arrays with the same dtype, shape and every value identical give the same digest; one bit different and the digest is unrelated. This is how a 160 by 160 field fits in the JSON as 24 characters.

**Why `inf` is `null`.** JSON has no infinity. The three grids stored in clear write `None` where the distance is infinite and the test turns it back into `np.inf`.

**Decision hooks.** `Game.decision_hooks` is a list of callables the game calls as `hook(player, perception, action)` after every decision. `play_recorded_game` uses one to record each tribute's `perception.to_vector()` and action without touching the game's random stream.

**Tie-breaking as a tested property.** `np.array_equal(direction, ref_direction)` compares the arrows, not just the distances. Two different arrows can both be shortest paths; the test insists on the old one.

## Walkthrough

### The reference functions

`reference_distance_field(terrain, target)` is the 0.11 `Arena._distance_field` with `is_walkable` inlined as "inside the grid and not VOID". `reference_terrain_at` builds `TerrainType(int(grid[y, x]))` as before. `reference_downhill_direction` goes through `reference_terrain_at` for all eight neighbours. `reference_scan_resources` is the numpy version with `np.maximum`, `np.argmin` and `ResourceKind(int(...))`. `reference_urgency` uses `np.clip` and reads the power gene by position `7`.

### `grid_spec(index)` and `make_grid(spec)`

The 40 stored grids are not stored; their recipes are. `grid_spec` turns an index 0 to 39 into `{seed, size, void, kind}`: sizes cycle through 20, 33, 47, 60, 80, 100, 120, 160; the void fraction cycles 0.0 to 0.6; indices 7, 17, 27, 37 have no water at all, 8, 18, 28, 38 no grass, and 9 and 29 are entirely void. `make_grid` draws the grid from `default_rng(seed)`. The JSON also stores a digest of each grid, so a change in numpy's sampling would be reported as "the grid differs", not as "the field differs".

### `digest`, `painted_arena`, `small_example`, `action_code`

Small helpers: the hash above; an `Arena` built around a painted grid with a config of the grid's own size; the three 7 by 7 grids (seeds 5, 6, 7, 30 percent void); and a compact text form of an action such as `ME:1,0,` (move east) or `AK:0,0,7` (attack player 7).

### `play_recorded_game(seed)`

Builds `Game(SimulationConfig(width=60, height=60, seed=seed, brain_name="voting"))`, attaches a decision hook, steps 200 ticks, and for each tick records one SHA-256 over every tribute's `player_id` plus the 50 doubles of their perception vector, and the tick's actions as one line. Then it removes the hook and `run()`s the game to the end, returning the eliminations as `[tick, victim, method, weapon, killer, x, y, placement]` rows, the winner and the final tick count.

### `capture_reference()` and the `__main__` block

Everything the JSON holds, computed from the live code. Running the file as a script (`python tests/test_arena_equivalence.py`) rewrites `reference.json`. Only do that when a change to the simulation's outputs is intended, reviewed and recorded in the changelog; otherwise the file is the memory of what 0.11 produced and must not be touched.

### `test_distance_fields_match_stored_hashes()`

For each of the 40 recipes: rebuild the grid, check its digest, build the arena, and check the digests of `water_distance`, `water_direction`, `grass_distance`, `grass_direction`. Covers sizes up to 160, heavy void, no-target grids (all `inf`) and all-void grids.

### `test_distance_fields_match_reference_on_fresh_random_grids()`

200 grids of random size 3 to 69 with 30 percent void, both targets, compared to `reference_distance_field` with `np.array_equal` on both arrays and a dtype check. These grids are not in the JSON; they guard the algorithm, not a stored snapshot.

### `test_stored_examples_in_clear()`

The three tiny grids: terrain, distances (with `null` as `inf`) and arrows compared cell by cell. If a hash test fails, these show you what changed.

### `test_unreachable_cells_stay_infinite_with_no_direction()`

An all-void grid and a no-water grid: every water distance is `inf` and no arrow is set.

### `test_lookups_match_the_enum_reference_everywhere_including_off_grid()`

A round 60 by 60 arena, every cell plus a two-cell ring outside the grid. `terrain_at` must return the very same enum member (`is`), `is_walkable`, `is_water` and `is_land` must return real `bool`s with the old meaning (`is True`/`is False`, so a numpy bool would fail), and the hunt and move tables must give the enum-keyed numbers. Off-grid is `VOID`: not walkable, not water, not land.

### `test_downhill_direction_matches_reference()`

Every cell of the round arena: the same step, and `height_at` equal to `float(heights[y, x])`.

### `test_scan_resources_matches_reference()`

Both layouts applied to the round arena so the supply grid is busy, then 400 random positions and three sight radii (1, 8, 30): the direction, distance and kind must be equal and the kind must be the same enum member.

### `test_urgency_matches_reference()`

Three urgency powers (2.0, 0.5, 3.7), scores at the clamp edges (-0.1, 0.0, 1.0, 1.2), at the critical threshold (0.2, 0.19999) and 200 random ones. Also `gene("urgency_power") == float(genes[7])`.

### `test_set_terrain_refreshes_every_lookup()`

Finds a land cell more than two steps from water, paints it water through `set_terrain`, and checks `is_water`, `is_land`, `is_walkable`, `terrain_at`, the `water` boolean grid and `distance_to_water` all changed together. Paints it void and checks it is unwalkable and infinitely far. Finally edits the caller's array again and checks the arena did not follow: `set_terrain` copies.

### `test_seeded_games_match_stored_perceptions_actions_and_results()`

Replays seeds 16, 19 and 42 with `play_recorded_game` and compares to the JSON: 200 ticks recorded, every per-tick perception hash (the failure message names the first differing tick), every action line, the elimination rows, the winner and the final tick. The three games run 259, 292 and 334 ticks and take about a second each.

### `test_final_generator_state_is_the_same_with_v2_flags_off_and_after_family_draws()`

For seeds 16, 19 and 42, the state of `Game.rng` after a whole game is the same for a v1 config, the same config played twice, an explicit all-off `ExtensionConfig`, and a game whose family generators were all drawn from first. A stray draw on the shared generator would change it.

## How to use it / experiment

Run only this file:

```bash
MPLBACKEND=Agg python -m pytest tests/test_arena_equivalence.py -q
```

Try a deliberately wrong rewrite to see the tests work: in `hunger_games/arena.py` swap the first two entries of `CROSS_STEPS` and run the file. The distances still match but `test_distance_fields_match_reference_on_fresh_random_grids` fails on the arrows, and the stored games diverge within a few ticks. Put it back.

When a change to the simulation is intended (a new rule, say), regenerate the snapshot after the change is reviewed:

```bash
python tests/test_arena_equivalence.py
```

and say so in the changelog, because every stored result in `docs/results/` was produced by the previous behaviour.

## Gotchas

- The JSON is the memory of the 0.11 code. Regenerating it to make a failing test pass defeats the file. Find out why the values changed first.
- `test_lookups_match...` uses `is` on booleans. A rewrite that returns `np.bool_` from `is_walkable` is a real API change (`x is True` breaks for callers) and the test is meant to fail on it.
- The stored games use chaos 0.5 (the default), so `Ballot.winner` draws from `rng.choice` on every decision. That is deliberate: the chaos path is the one that must be left exactly alone.
- The three games take a few seconds together. If the suite ever needs to be faster, shorten `RECORDED_TICKS` and regenerate, but 200 ticks is what catches a divergence that starts late in the game.
- A failing hash says nothing about *where* the field differs. Use the three clear examples, or compare `arena.water_direction` against `reference_distance_field` on the failing recipe with `np.argwhere(a != b)`.
