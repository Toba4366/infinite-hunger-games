"""extensions.py - the simulator v2 feature flags and the per-family random generators.

Simulator v2 (docs/research/program/designs/SIMULATOR_V2_SPEC.md) will add optional mechanics, each in a "family".
This file holds only the switches and the random-number plumbing those families will need. No family does anything
yet: every flag is False, and with every flag False the simulator is exactly the version 1 simulator.
"""

# `dataclass` writes the boring __init__ method for us from a list of fields; `fields` lists them.
from dataclasses import dataclass, field, fields

# numpy provides the seeded random generators.
import numpy as np


def parse_flag(value: object) -> bool:
    """A real bool, or the text "true" or "false" in any case; anything else raises ValueError."""
    # `bool("false")` is True, so text is matched by name instead.
    if isinstance(value, bool):
        return value
    if isinstance(value, str) and value.lower() in ("true", "false"):
        return value.lower() == "true"
    raise ValueError(f"an extension flag must be true or false (got {value!r})")


@dataclass
class AttributesExtension:
    """Per-tribute attributes family (not built yet)."""

    # Off means this family's code never runs and it draws no random number.
    enabled: bool = False


@dataclass
class BeliefsExtension:
    """Perception noise, belief updating and entity records: three separate switches (spec 2.2, 4.1)."""

    # Noisy perception of other tributes.
    perception_noise: bool = False
    # A belief about each other tribute that is updated as evidence arrives.
    belief_update: bool = False
    # A stored record per other tribute (position last seen, trust and so on).
    entity_records: bool = False


@dataclass
class InventoryExtension:
    """Carried items and weights family (not built yet)."""

    # Off means absent.
    enabled: bool = False


@dataclass
class ChestsExtension:
    """Chests holding supplies (not built yet); needs the inventory family."""

    # Off means absent.
    enabled: bool = False


@dataclass
class ClimateExtension:
    """Climate regions, light and temperature (not built yet)."""

    # Off means absent.
    enabled: bool = False


@dataclass
class AlliancesExtension:
    """Alliances between tributes (not built yet); needs entity records and the inventory family."""

    # Off means absent.
    enabled: bool = False


@dataclass
class SponsorRulesExtension:
    """Extra sponsor rules (not built yet)."""

    # Off means absent.
    enabled: bool = False


@dataclass
class GamemakerRulesExtension:
    """Extra game maker rules (not built yet)."""

    # Off means absent.
    enabled: bool = False


# The family names in their fixed order (the order observation and action blocks will follow, spec V4 and V5).
FAMILIES = (
    "attributes",
    "beliefs",
    "inventory",
    "chests",
    "climate",
    "alliances",
    "sponsor_rules",
    "gamemaker_rules",
)


@dataclass
class ExtensionConfig:
    """Every v2 feature flag, grouped by family. The default is all off, which is the v1 simulator."""

    # One nested settings object per family; each needs a default factory because it is a dataclass.
    attributes: AttributesExtension = field(default_factory=AttributesExtension)
    beliefs: BeliefsExtension = field(default_factory=BeliefsExtension)
    inventory: InventoryExtension = field(default_factory=InventoryExtension)
    chests: ChestsExtension = field(default_factory=ChestsExtension)
    climate: ClimateExtension = field(default_factory=ClimateExtension)
    alliances: AlliancesExtension = field(default_factory=AlliancesExtension)
    sponsor_rules: SponsorRulesExtension = field(default_factory=SponsorRulesExtension)
    gamemaker_rules: GamemakerRulesExtension = field(default_factory=GamemakerRulesExtension)

    def family_enabled(self, name: str) -> bool:
        """Whether any switch of the family `name` is on."""
        # Every flag of the family's settings object (all of them are booleans).
        family = getattr(self, name)
        return any(getattr(family, f.name) for f in fields(family))

    def any_enabled(self) -> bool:
        """Whether any flag of any family is on."""
        return any(self.family_enabled(name) for name in FAMILIES)

    def validate(self) -> None:
        """Raise ValueError when a family is on without the families it needs (spec V6); never repairs silently."""
        # Collect every problem so one error message names them all.
        problems = []
        if self.family_enabled("chests") and not self.family_enabled("inventory"):
            problems.append("chests need inventory")
        if self.family_enabled("alliances"):
            if not self.beliefs.entity_records:
                problems.append("alliances need beliefs.entity_records")
            if not self.family_enabled("inventory"):
                problems.append("alliances need inventory")
        if self.beliefs.belief_update and not self.beliefs.entity_records:
            problems.append("beliefs.belief_update needs beliefs.entity_records")
        if problems:
            raise ValueError("invalid extension flags: " + "; ".join(problems))

    def to_dict(self) -> dict:
        """The flags as nested plain dictionaries (JSON-friendly)."""
        return {
            name: {f.name: getattr(getattr(self, name), f.name) for f in fields(getattr(self, name))}
            for name in FAMILIES
        }

    @classmethod
    def from_dict(cls, data: dict | None) -> "ExtensionConfig":
        """Rebuild from `to_dict` output; a missing or empty dictionary gives all-off (spec V3)."""
        # Start from the defaults so a missing family or flag stays off.
        config = cls()
        for name, values in (data or {}).items():
            # An unknown family name is a mistake worth reporting, not silently ignoring.
            if name not in FAMILIES:
                raise ValueError(f"unknown extension family '{name}'")
            family = getattr(config, name)
            for flag, value in values.items():
                if flag not in {f.name for f in fields(family)}:
                    raise ValueError(f"unknown flag '{flag}' in extension family '{name}'")
                setattr(family, flag, parse_flag(value))
        # Refuse a combination that is missing a prerequisite.
        config.validate()
        return config


class FamilyGenerators:
    """One independent random generator per family, derived from the game seed and never from `Game.rng`.

    Why: if a family drew from the shared generator, switching it on would shift every later draw of every other
    mechanic, and ablations (one family on versus off) would differ in more than that family. A generator per
    family keeps the streams apart. A generator is built on first use, so with all flags off none exists.
    """

    def __init__(self, seed: int):
        """Remember the game's seed; build nothing yet."""
        # The seed is the game's own (already offset by its game id), so each game of a batch gets its own streams.
        self.seed = int(seed)
        # Generators built so far, by family name.
        self._generators: dict[str, np.random.Generator] = {}

    def get(self, name: str) -> np.random.Generator:
        """The generator of family `name`, built on first request."""
        # Only the known families have a stream.
        if name not in FAMILIES:
            raise KeyError(f"unknown extension family '{name}'")
        if name not in self._generators:
            # SeedSequence mixes the seed and the name's bytes; unlike Python's hash() it gives the same numbers in
            # every process, so runs reproduce.
            self._generators[name] = np.random.default_rng(np.random.SeedSequence([self.seed, *name.encode()]))
        return self._generators[name]
