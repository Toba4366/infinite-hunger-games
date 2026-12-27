# `environment.py`

**Source:** [hunger_games/environment.py](../hunger_games/environment.py)
**Depends on:** `numpy`, [config.py](config.md), [actions.py](actions.md), [perception.py](perception.md), `brain/neural.py`
**Used by:** [training/runs.py](training/runs.md) (the `environment` key of `config.json`), [experiments/benchmark_tick.py](experiments/benchmark_tick.md); tests in [tests/test_environment.py](tests/test_environment.md)

## Purpose

A result can only be compared with another result from the same environment. This module answers "which environment is this?" with one id, for example `hg-env-1.0+3f9c2a1b7d40`, built from everything that defines the environment (owner decision B-16).

## Concepts you need

**Hashing a part.** A SHA-256 hash is a fixed-length fingerprint of some bytes; any change to the bytes changes it. The id is a hash of the parts' hashes, so a change to any part changes the id.

**Provenance versus identity.** The git commit says where the code came from, but putting it in the id would change the id on every commit. It is recorded next to the id and not hashed; the code hash already covers what the code says, committed or not.

## Walkthrough

- `config_hash(config)`: hash of `config.to_dict()` with the seed set to None, so two games of one setup share it.
- `code_hash()`: hash of the names and bytes of the simulation sources (`hunger_games/*.py` and `hunger_games/brain/*.py`) in sorted order. The dashboard, the trainers and the research tools are not part of a game and are left out.
- `observation_schema()`: the vector length and a hash of the source of `Perception.to_vector`, so reordering the 50 numbers changes the id.
- `action_schema()`: the action type names, the eight compass directions and the policy menu size.
- `dependency_versions()`: Python major.minor and numpy's version, since the random generators are numpy's.
- `git_provenance()`: commit and dirty flag, or None when git is unavailable.
- `environment_record(config)`: all of the above, the extension flags, and `env_version_id`. The label is `hg-env-1.0` with every flag off and `hg-env-2` otherwise; the 12 hex digits tell bundles apart.
- `environment_version_id(config)`: only the id string.

## Using it

```python
from hunger_games.environment import environment_version_id
print(environment_version_id(SimulationConfig()))
```

Training runs write the full record under `environment` in `config.json`; the keys already there are unchanged.

## Gotchas

- `code_hash()` and `git_provenance()` are read once, when the module is first imported (the start of the run), and remembered. An edit during a run is not recorded as the code that ran. A worker process started after an edit still imports the new code, so freeze the checkout for registered runs.
- Editing any simulation source file changes every id, on purpose. Comparing ids across a docstring-only change will report a difference.
- The orchestrator does not yet refuse to mix ids in one table (spec 2.3); that is deferred.
- The hash of `Perception.to_vector` uses `inspect.getsource`, so it needs the source file next to the code.
