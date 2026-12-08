# `test_artifacts.py`

**Source:** [tests/test_artifacts.py](../../tests/test_artifacts.py)
**Tests:** [../research/artifacts.md](../research/artifacts.md) (`atomic_write_text`, `write_complete_marker`, `read_complete_marker`, `is_complete`, `sha256_of`), [../experiments/check_runs.md](../experiments/check_runs.md) (`classify`, `main`), [../research/comparison.md](../research/comparison.md) (`MethodComparison.run(resume_from=...)`, `load_champion_spec`), [../experiments/run_comparison.md](../experiments/run_comparison.md) (`resume_differences`), [../training/runs.md](../training/runs.md) (`save_run` and its marker)

## Purpose

Release 0.12.1 made a run folder trustworthy after a kill: atomic writes, a completion marker, a checker and a resume that reuses finished variants. These tests pin down each promise with a real failure: a rename that fails, a file that is truncated, folders in each of the checker's three classes, a comparison killed between its variants, and a champion read back from disk.

## Concepts you need

**Monkeypatching.** pytest's `monkeypatch` swaps a function for the length of a test (or of a `with monkeypatch.context()` block) and puts the original back afterwards. Here it makes `os.replace` fail and makes `MethodComparison._build` raise on the second variant, which is how a kill is simulated without killing anything.

**The tiny simulation.** `SimulationConfig(seed=3, width=40, height=40, max_days=3)`, one iteration per variant, one worker: the same settings `tests/test_comparison.py` uses, so a real comparison runs in a few seconds.

**Running it.** `MPLBACKEND=Agg python -m pytest tests/test_artifacts.py -q`. About 12 seconds; two tiny comparisons and one tiny REINFORCE epoch are trained for real.

## Walkthrough

### `tiny_variants()`, `tiny_comparison(tmp_path)`, `fabricate_run(folder, marker=True)`

Helpers. Fresh `Variant` objects every call (the trainers mutate their settings, and a resume is launched with fresh objects in real life too); a `ComparisonConfig` with no win criterion, two tournament games and four learner copies; and a fake comparison folder with the five record files, one variant folder under `runs/` with its own marker, and the run's marker unless `marker=False`.

### `test_atomic_write_keeps_the_old_file_when_the_rename_fails(tmp_path, monkeypatch)`

`results.csv` holds `old`. With `os.replace` patched to raise, `atomic_write_text` raises, the file still reads `old`, and the folder holds nothing else (the temporary file was removed). With the patch undone the same write succeeds.

### `test_marker_lists_every_file_with_its_hash_and_flips_when_one_is_truncated(tmp_path)`

Two files, a marker with commit `deadbeef`. The marker lists both with their sizes and SHA-256 digests (`hello` hashes to the well-known `2cf24dba...`), and `is_complete` is true. Truncating `a.json` makes it false; a folder that does not exist is false too.

### `test_check_runs_classifies_complete_incomplete_and_corrupt(tmp_path, capsys)`

Four fabricated folders: `done_1` (marker and files agree), `killed_1` (no marker), `broken_1` (marker, `results.csv` rewritten to a different size) and `torn_1` (no marker, `summary.json` cut mid-object). `classify` gives `complete`, `incomplete` (detail `1/1 variants complete`), `corrupt` (`results.csv is not the size the marker recorded`) and `corrupt` (`summary.json does not parse`). With `legacy=True` the killed folder is complete. `main` over the whole folder prints `4 folders: 1 complete, 1 incomplete, 2 corrupt` and returns 0; with `--strict` it returns 1; `--strict` on the complete folder alone returns 0. The killed folder's listing is unchanged afterwards: the checker wrote nothing.

### `test_killed_comparison_resumes_from_its_complete_variant(tmp_path, monkeypatch)`

The kill: `_build` is patched to raise `RuntimeError` for `reinforce_warm`, so the first launch trains and saves `imitation`, then dies. What that leaves is checked: no `results.csv`, no run marker, exactly one complete `imitation_*` folder with a `verdict.json` whose criterion is `[None, None]`. The runner's check is exercised on the folder: the same settings give no differences, a config with `iterations=2` gives `["comparison.iterations"]`. Then a fresh `MethodComparison` runs with `resume_from=folder`: the callback reports imitation as restored, the imitation folder and its `learning.json` are the same bytes as before, the comparison's rows and `train_seconds` equal the saved ones, exactly one `reinforce_warm_*` folder appears, both variants have two tournament games, `results.csv` has two rows, `config.json` records `resumed_from`, `resumed_variants == ["imitation"]` and a `finished_at`, and the folder is complete by `is_complete` and by `check_runs.classify`. Finally a third comparison resumes the complete folder: the only message is `<folder> is complete: nothing to do` and no file's modification time changed.

### `test_champion_saved_and_reloaded_plays_the_same_seeded_game(tmp_path)`

One REINFORCE epoch on the tiny config, saved with `save_run` (the folder is complete). `load_champion_spec` reads `champion.json` back; the spec is neural with the same `NeuralConfig`. Both specs play the same greedy game (seed 50000, four learner copies) through `play_rl_episode`, and every learner's sequence of chosen action indices is identical and non-empty.

## Gotchas

- **Real games are played**, so the tiny config matters; a larger one makes the resume test slow.
- **`tiny_variants()` must return fresh objects.** `_build` sets `record_showcase`, `workers` and `seed` on a variant's settings, so reusing the first launch's objects would make `resume_differences` report `variants[0].settings.record_showcase`, exactly as it should for a changed setting.
- **The modification-time check at the end** relies on the idempotent path returning before any write; a future `run` that rewrites `config.json` on a complete folder would fail it, which is the intended alarm.
