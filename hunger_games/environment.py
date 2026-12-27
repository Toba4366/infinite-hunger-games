"""environment.py - the environment version id: one short label for "which simulator, with which settings".

A result is only comparable with another result if both came from the same environment. This module builds a record
of everything that defines the environment, hashes each part, and hashes the parts together into an id such as
`hg-env-1.0+3f9c2a1b7d40`. The parts (owner decision B-16):

- the configuration (the seed is left out: it picks a game, it does not define the environment),
- the simulation code (a hash of the package's simulation source files, so an edit changes it even uncommitted),
- the observation schema (the vector's length and the source of the function that builds it),
- the action schema (the action types and the size of the policy's menu),
- the versions of the dependencies the simulation draws numbers with (Python and numpy),
- provenance: the git commit and whether the tree was dirty. This is recorded but NOT hashed, because the code hash
  already covers the code and a commit id would change the version id on every commit.
"""

# Hashing and JSON.
import hashlib
import inspect
import json

# Python's own version.
import platform

# Asking git for the commit.
import subprocess

# `cache` remembers a function's first answer.
from functools import cache

# Paths.
from pathlib import Path

# numpy's version is part of the environment: the random generators are numpy's.
import numpy as np

# The action vocabulary and the policy menu size.
from hunger_games.actions import DIRECTIONS, ActionType
from hunger_games.brain.neural import MENU_SIZE

# The settings.
from hunger_games.config import SimulationConfig

# The observation.
from hunger_games.perception import VECTOR_SIZE, Perception

# The package folder, whose simulation sources are hashed.
PACKAGE = Path(__file__).resolve().parent
# The label of the v1 environment (spec 2.1); anything with a flag on is labelled 2.
V1_LABEL = "hg-env-1.0"
V2_LABEL = "hg-env-2"


def _sha(text: str) -> str:
    """The SHA-256 hex digest of a text."""
    return hashlib.sha256(text.encode()).hexdigest()


def config_hash(config: SimulationConfig) -> str:
    """Hash of the configuration with the seed removed, so two games of one setup share it."""
    # The dictionary form, minus the seed; sorted keys make the text canonical.
    data = config.to_dict()
    data["seed"] = None
    return _sha(json.dumps(data, sort_keys=True, default=str))


@cache
def code_hash() -> str:
    """Hash of the simulation source files: the top-level modules and the brains, in sorted path order."""
    # The user interface, the trainers and the research tools do not change what a game is, so they are left out.
    paths = sorted([*PACKAGE.glob("*.py"), *(PACKAGE / "brain").glob("*.py")])
    hasher = hashlib.sha256()
    for path in paths:
        # The relative name goes in too, so renaming a file changes the hash.
        hasher.update(str(path.relative_to(PACKAGE)).encode())
        hasher.update(path.read_bytes())
    return hasher.hexdigest()


def observation_schema() -> dict:
    """The observation's length and a hash of the code that lays the numbers out."""
    return {"size": VECTOR_SIZE, "layout_hash": _sha(inspect.getsource(Perception.to_vector))}


def action_schema() -> dict:
    """The action types, the compass directions and the policy menu size."""
    return {"types": [kind.name for kind in ActionType], "directions": [list(d) for d in DIRECTIONS], "menu": MENU_SIZE}


def dependency_versions() -> dict:
    """The versions that can change a random draw: Python (major.minor) and numpy."""
    major, minor, _ = platform.python_version_tuple()
    return {"python": f"{major}.{minor}", "numpy": np.__version__}


@cache
def git_provenance() -> dict:
    """The git commit and dirty flag of the code folder, or None for both outside a repository."""

    def ask(*args: str) -> str | None:
        # Any failure (no git, no repository, slow answer) means "unknown", never an error.
        try:
            done = subprocess.run(
                ["git", "--no-optional-locks", *args],
                capture_output=True,
                text=True,
                timeout=5,
                cwd=PACKAGE,
                check=True,
            )
        except (OSError, subprocess.SubprocessError):
            return None
        return done.stdout.strip()

    status = ask("status", "--porcelain")
    return {"commit": ask("rev-parse", "HEAD") or None, "dirty": None if status is None else bool(status)}


# Read the code and the git state now, at import (the start of the run), so a file edited while a run is going is not
# recorded as the code that ran.
# shortcut: a worker process started after an edit imports the new code; freeze the checkout for registered runs.
code_hash()
git_provenance()


def environment_record(config: SimulationConfig) -> dict:
    """Everything that defines the environment of `config`: the hashed parts, the id, and the provenance."""
    # The hashed parts.
    parts = {
        "config_hash": config_hash(config),
        "code_hash": code_hash(),
        "observation": observation_schema(),
        "actions": action_schema(),
        "dependencies": dependency_versions(),
    }
    # The label says "1.0" with every flag off and "2" otherwise; the hash tells two v2 bundles apart.
    label = V2_LABEL if config.extensions.any_enabled() else V1_LABEL
    digest = _sha(json.dumps(parts, sort_keys=True))[:12]
    return {
        "env_version_id": f"{label}+{digest}",
        "label": label,
        "parts": parts,
        "extensions": config.extensions.to_dict(),
        "provenance": git_provenance(),
    }


def environment_version_id(config: SimulationConfig) -> str:
    """Just the id string of `environment_record`."""
    return environment_record(config)["env_version_id"]
