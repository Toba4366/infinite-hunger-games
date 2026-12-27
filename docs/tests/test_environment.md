# `test_environment.py`

**Source:** [tests/test_environment.py](../../tests/test_environment.py)
**Tests:** [environment.py](../environment.md)

## Purpose

Shows that the environment version id is stable and moves when, and only when, a defining component changes.

## What each test shows

- `test_id_is_stable_and_ignores_the_seed`: equal configurations and different seeds give one id, with the `hg-env-1.0` label.
- `test_id_changes_with_the_configuration_and_the_flags`: a changed setting changes it; a flag on gives the `hg-env-2` label and appears in the record.
- `test_id_changes_with_code_schemas_and_dependencies`: the code hash, observation schema, action schema and dependency versions are each replaced with a stand-in and the id changes every time.
- `test_provenance_is_recorded_but_not_hashed`: a different git commit leaves the id alone.
- `test_code_and_git_state_are_captured_once`: after import, building a record reads no source file and calls no git.
- `test_importing_alone_captures_the_code_and_git_state`: in a fresh process, importing the module fills both caches.

## Gotchas

The replacements patch the module's functions, so the test needs no edit to real source files.
