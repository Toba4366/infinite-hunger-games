"""Tests for hunger_games/environment.py: the environment version id is stable and sensitive to every component."""

# A fresh interpreter, to see what importing alone does.
import subprocess
import sys

# Changing parts of the world to see the id react.
from unittest import mock

# The module itself, so its functions can be replaced, and two of its public functions.
import hunger_games.environment as environment
from hunger_games.config import SimulationConfig
from hunger_games.environment import environment_record, environment_version_id


def test_id_is_stable_and_ignores_the_seed():
    """The same configuration gives the same id, whatever the seed (the seed picks a game, not an environment)."""
    assert environment_version_id(SimulationConfig(seed=1)) == environment_version_id(SimulationConfig(seed=2))
    assert environment_version_id(SimulationConfig()) == environment_version_id(SimulationConfig())
    # The v1 label and the id's shape.
    assert environment_version_id(SimulationConfig()).startswith("hg-env-1.0+")


def test_id_changes_with_the_configuration_and_the_flags():
    """A changed setting changes the id; a flag on changes the label to the v2 one."""
    base = environment_version_id(SimulationConfig())
    assert environment_version_id(SimulationConfig(thirst_days=4.0)) != base
    flagged = SimulationConfig()
    flagged.extensions.climate.enabled = True
    record = environment_record(flagged)
    assert record["env_version_id"] != base and record["label"] == "hg-env-2"
    assert record["extensions"]["climate"]["enabled"] is True


def test_id_changes_with_code_schemas_and_dependencies():
    """Each other component moves the id when it changes (each is replaced in turn)."""
    config = SimulationConfig()
    base = environment_version_id(config)
    for name, replacement in (
        ("code_hash", lambda: "different"),
        ("observation_schema", lambda: {"size": 51, "layout_hash": "x"}),
        ("action_schema", lambda: {"types": [], "directions": [], "menu": 1}),
        ("dependency_versions", lambda: {"python": "0.0", "numpy": "0.0"}),
    ):
        with mock.patch.object(environment, name, replacement):
            assert environment_version_id(config) != base, name


def test_provenance_is_recorded_but_not_hashed():
    """The git commit is in the record and a different commit leaves the id alone."""
    config = SimulationConfig()
    base = environment_record(config)
    assert set(base["provenance"]) == {"commit", "dirty"}
    with mock.patch.object(environment, "git_provenance", lambda: {"commit": "abc", "dirty": True}):
        assert environment_record(config)["env_version_id"] == base["env_version_id"]


def test_code_and_git_state_are_captured_once():
    """After import, neither the source files nor git are read again, so later edits are not recorded."""
    # Any second read or git call would raise.
    boom = AssertionError("read again")
    with mock.patch.object(environment.Path, "read_bytes", side_effect=boom):
        with mock.patch.object(environment.subprocess, "run", side_effect=boom):
            record = environment_record(SimulationConfig())
    assert record["parts"]["code_hash"] == environment.code_hash()


def test_importing_alone_captures_the_code_and_git_state():
    """A fresh process that only imports the module already holds both values, so a later edit cannot reach them."""
    # `currsize` is how many answers the cache holds; nothing here has called either function.
    script = (
        "import hunger_games.environment as e;"
        "print(e.code_hash.cache_info().currsize, e.git_provenance.cache_info().currsize)"
    )
    # Run from the checkout under test.
    root = environment.PACKAGE.parent
    done = subprocess.run([sys.executable, "-c", script], capture_output=True, text=True, check=True, cwd=root)
    assert done.stdout.split() == ["1", "1"]
