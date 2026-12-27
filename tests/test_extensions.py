"""Tests for hunger_games/extensions.py: the v2 flags default off, round-trip, validate, and the family generators."""

# The generator state is compared as text.
import json

# Old checkpoints are pickles.
import pickle

# The path of the script folder.
from pathlib import Path

# numpy for comparing draws.
import numpy as np

# pytest for the expected errors.
import pytest

# The code under test.
from hunger_games.config import SimulationConfig
from hunger_games.extensions import FAMILIES, ExtensionConfig, FamilyGenerators
from hunger_games.game import Game
from hunger_games.research.comparison import set_overrides
from hunger_games.training.common import apply_overrides


def test_every_flag_defaults_off():
    """A fresh container has no family on, and a fresh SimulationConfig carries one."""
    assert not ExtensionConfig().any_enabled()
    assert not any(ExtensionConfig().family_enabled(name) for name in FAMILIES)
    assert not SimulationConfig().extensions.any_enabled()


def test_v1_config_dict_has_no_extensions_key_and_old_dicts_load():
    """To_dict leaves the key out while all is off (so v1 bytes are unchanged); from_dict accepts a dict without it."""
    data = SimulationConfig().to_dict()
    assert "extensions" not in data
    assert SimulationConfig.from_dict(data) == SimulationConfig()


def test_flags_round_trip_through_a_dictionary():
    """A config with a flag on writes it, and reads it back equal."""
    config = SimulationConfig()
    config.extensions.beliefs.entity_records = True
    data = config.to_dict()
    assert data["extensions"]["beliefs"]["entity_records"] is True
    assert SimulationConfig.from_dict(data) == config


def test_missing_prerequisites_are_refused_and_unknown_names_too():
    """Chests without inventory, belief update without records, and unknown families or flags raise ValueError."""
    with pytest.raises(ValueError, match="chests need inventory"):
        ExtensionConfig.from_dict({"chests": {"enabled": True}})
    with pytest.raises(ValueError, match="belief_update needs"):
        ExtensionConfig.from_dict({"beliefs": {"belief_update": True}})
    with pytest.raises(ValueError, match="unknown extension family"):
        ExtensionConfig.from_dict({"weather": {"enabled": True}})
    with pytest.raises(ValueError, match="unknown flag"):
        ExtensionConfig.from_dict({"chests": {"gold": True}})
    # The satisfied combination is accepted.
    assert ExtensionConfig.from_dict({"inventory": {"enabled": True}, "chests": {"enabled": True}}).any_enabled()


def test_family_generators_are_reproducible_and_independent_of_each_other():
    """The same seed and family give the same numbers; different families differ; draw order does not matter."""
    first = FamilyGenerators(7)
    a_then_b = (first.get("climate").random(5), first.get("chests").random(5))
    second = FamilyGenerators(7)
    b_then_a = (second.get("chests").random(5), second.get("climate").random(5))
    assert np.array_equal(a_then_b[0], b_then_a[1]) and np.array_equal(a_then_b[1], b_then_a[0])
    assert not np.array_equal(a_then_b[0], a_then_b[1])
    # A different seed gives different numbers.
    assert not np.array_equal(FamilyGenerators(8).get("climate").random(5), a_then_b[0])
    with pytest.raises(KeyError):
        first.get("weather")


def test_family_generators_never_touch_game_rng():
    """Creating a game, building and drawing from every family leaves Game.rng exactly where it started."""
    game = Game(SimulationConfig(seed=3, width=40, height=40), 0)
    before = json.dumps(game.rng.bit_generator.state, sort_keys=True)
    for name in FAMILIES:
        game.family_rngs.get(name).random(1000)
    assert json.dumps(game.rng.bit_generator.state, sort_keys=True) == before
    # Nothing is built until asked: a fresh container holds no generator.
    assert FamilyGenerators(1)._generators == {}


def test_overrides_reach_extension_fields_while_the_key_is_left_out(monkeypatch):
    """Dotted "extensions.*" overrides work on an all-off config in all three override paths."""
    # Import the script by path.
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parent.parent / "experiments"))
    from run_comparison import parse_config_overrides

    base = SimulationConfig()
    name = "extensions.climate.enabled"
    # The trainers' path, the orchestrator's path and the command line's path.
    assert apply_overrides(base, {name: True}).extensions.climate.enabled
    assert set_overrides(base, {name: "true"}).extensions.climate.enabled
    assert parse_config_overrides([f"{name}=True"], base) == {name: True}
    # "false" stays off, and the base config is untouched with no key written.
    assert not set_overrides(base, {name: "false"}).extensions.any_enabled()
    assert "extensions" not in base.to_dict()


def test_flag_text_is_parsed_strictly():
    """The text "false" is off, "TRUE" is on, and anything else is refused."""
    off = ExtensionConfig.from_dict({"climate": {"enabled": "False"}})
    assert off.climate.enabled is False
    assert ExtensionConfig.from_dict({"climate": {"enabled": "TRUE"}}).climate.enabled is True
    for bad in ("no", 1, 0, None):
        with pytest.raises(ValueError, match="true or false"):
            ExtensionConfig.from_dict({"climate": {"enabled": bad}})


def test_a_config_pickled_without_extensions_loads_as_all_off():
    """A checkpoint made before milestone M0 has no `extensions` attribute."""
    old = SimulationConfig()
    # Make it look like an old object.
    del old.__dict__["extensions"]
    loaded = pickle.loads(pickle.dumps(old))
    assert not loaded.extensions.any_enabled()
    assert "extensions" not in loaded.to_dict()
