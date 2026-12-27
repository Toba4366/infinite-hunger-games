# `extensions.py`

**Source:** [hunger_games/extensions.py](../hunger_games/extensions.py)
**Depends on:** `numpy`
**Used by:** [config.py](config.md) (the `extensions` field), [game.py](game.md) (`Game.family_rngs`), [environment.py](environment.md); tests in [tests/test_extensions.py](tests/test_extensions.md)

## Purpose

Simulator v2 will add optional mechanics (attributes, beliefs, inventory, chests, climate, alliances, sponsor rules, game maker rules), each called a family. This file holds the two pieces every family needs before any of them exists: the switches that turn a family on, and the random-number generators a family draws from. Nothing here changes a game. Every switch is off by default, and with every switch off the simulator is the version 1 simulator, draw for draw.

## Concepts you need

**Feature flag.** A boolean setting that turns a piece of behaviour on. Here the default is always off, so code written later for a family can sit behind its flag without touching the old path.

**Why separate generators.** The simulator draws all its random numbers from one generator, `Game.rng`, in a fixed order. If a new family drew from it too, switching the family on would shift every draw that follows, and a comparison of "family on" against "family off" would differ in far more than the family. Each family therefore gets its own generator, derived from the game's seed. `numpy.random.SeedSequence` mixes the seed with the family's name into the starting state; unlike Python's `hash()`, it gives the same numbers in every process.

## Walkthrough

### The family dataclasses

`AttributesExtension`, `InventoryExtension`, `ChestsExtension`, `ClimateExtension`, `AlliancesExtension`, `SponsorRulesExtension` and `GamemakerRulesExtension` each hold `enabled: bool = False`. `BeliefsExtension` has three separate flags (`perception_noise`, `belief_update`, `entity_records`) because the spec requires the three mechanisms to be switchable apart. No parameters or tier presets exist yet: those depend on decisions not made.

### `FAMILIES`

The family names in their fixed order, which the observation and action blocks will follow later.

### `ExtensionConfig`

One field per family. `family_enabled(name)` is true if any flag of that family is on; `any_enabled()` if any family is. `validate()` raises `ValueError` naming every missing prerequisite (chests need inventory; alliances need entity records and inventory; belief update needs entity records); it never repairs a configuration silently. `to_dict()` writes nested plain dictionaries. `parse_flag(value)` accepts a real bool or the text "true" or "false" in any case and raises `ValueError` otherwise. `from_dict(data)` starts from all-off, applies the values given, rejects unknown family or flag names, then validates; a missing or empty dictionary gives all-off, so every historical run folder loads as version 1.

### `FamilyGenerators`

`FamilyGenerators(seed)` builds nothing. `get(name)` builds that family's generator on the first request and returns the same object afterwards; an unknown name raises `KeyError`. `Game` creates one as `self.family_rngs` from its own seed.

## Using it

```python
config = SimulationConfig()
config.extensions.beliefs.entity_records = True      # turn one flag on
game = Game(config, 0)
noise = game.family_rngs.get("beliefs").normal()      # never game.rng
```

## Gotchas

- A family's code must draw only from `game.family_rngs.get(its_name)`, never from `game.rng`; a test in `test_extensions.py` and the golden `rng_final` field catch a violation.
- A family that must interleave draws with a v1 event uses `Game.rng` only when its flag is on (spec V2).
- `SimulationConfig.to_dict()` leaves `extensions` out while everything is off, so a v1 configuration serialises exactly as before.
