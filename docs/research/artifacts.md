# `artifacts.py`

**Source:** [hunger_games/research/artifacts.py](../../hunger_games/research/artifacts.py)
**Depends on:** `hashlib`, `json`, `os`, `subprocess`, `tempfile`, `time`, `pathlib` (standard library); `pandas` only through the frame handed to `atomic_to_csv`
**Used by:** [training/runs.py](../training/runs.md) (`save_run` writes every record atomically and ends with the marker); [research/comparison.py](comparison.md) (`MethodComparison.run` and `write`, `is_complete` for the resume); [experiments/run_comparison.py](../experiments/run_comparison.md) (`is_complete` for `--resume`); [experiments/check_runs.py](../experiments/check_runs.md) (`read_complete_marker`, `is_complete`); `tests/test_artifacts.py` ([test_artifacts.md](../tests/test_artifacts.md))

## Purpose

A comparison run writes its folder file by file over hours or days. Until 0.12.1 every write was a plain `write_text` or `to_csv`, so a kill in the middle of one left a truncated file that looked like a record and parsed as nothing, and nothing in the folder said whether the run had finished: the launchers took `results.csv` as the sign of a finished cell, and a reader had to open the files to find out. This module is the answer to both problems. Its atomic writers make every record file either the old content or the new, never a mix. Its completion marker, `complete.json`, is written after the last file of a folder with the size and SHA-256 of every record, so a folder without it was never finished and a folder whose files no longer match it has been damaged.

Nothing here touches the simulation or the training arithmetic. The golden baseline (`tests/test_golden.py`) passes unchanged.

## Concepts you need

**Atomic rename.** Writing a file in place means there is a moment when the file is half written. Writing to a temporary file in the same folder and then renaming it over the target avoids that moment: on every file system the project runs on, `os.replace` swaps the directory entry in one step, so another process (or the next launch after a kill) sees the whole old file or the whole new file. The temporary file must be in the same folder because a rename across file systems is a copy, which is not atomic.

**fsync.** Python's `write` hands bytes to the operating system, which may hold them in memory for a while. `flush` empties Python's own buffer and `os.fsync` asks the operating system to put the bytes on the disk before the rename happens, so a power loss right after the rename does not leave a new name pointing at empty content.

**SHA-256.** A fingerprint of a file's bytes: 64 hexadecimal characters that change whenever any byte changes. The marker records it next to the size so a reader can tell a file that was edited by hand from the one the run wrote. `is_complete` checks only sizes, which is cheap; the hash is there for a reader who wants certainty (`sha256_of` gives the current value to compare).

**Completion marker.** A small JSON file, `complete.json`, written last. Its presence is the claim "every file above me was written to the end". The claim is checkable, because the marker lists the files with their sizes.

## Walkthrough

### `MARKER`

The marker's file name, `"complete.json"`, shared by every reader.

### `atomic_write_bytes(path, data: bytes) -> None`

`tempfile.mkstemp` opens a temporary file beside the target (prefix `.<name>.`, suffix `.tmp`), the bytes are written, flushed and synced, and `os.replace` renames the temporary file over the target. A `finally` block removes the temporary file if it still exists, which it only does when something failed before the rename: the target is then still the old file, and the folder is clean. `tests/test_artifacts.py` checks that with a failing `os.replace`.

### `atomic_write_text(path, text: str) -> None`

`atomic_write_bytes` for a string, encoded as UTF-8.

### `atomic_to_csv(frame, path, index=False) -> None`

`frame.to_csv(index=index)` with no path returns the CSV text instead of writing it; that text goes through `atomic_write_text`. The output is byte for byte what `frame.to_csv(path, index=False)` would have written.

### `sha256_of(path) -> str`

The SHA-256 hex digest of a file, read in one-megabyte pieces so a large `summary.json` needs little memory.

### `current_commit() -> str`

`git rev-parse --short HEAD` run from this file's folder, with a five-second timeout; `"unknown"` when git is missing, the folder is not a repository or the command fails. The marker records it so a folder says which code wrote it.

### `write_complete_marker(folder, files: list[str], commit=None) -> Path`

Writes `complete.json` into `folder`:

```json
{
  "commit": "15deb68",
  "finished_at": "2026-12-07T14:03:11",
  "files": {
    "config.json": {"size": 4312, "sha256": "..."},
    "results.csv": {"size": 1180, "sha256": "..."}
  }
}
```

`files` are names relative to the folder; each must exist (a missing one raises `FileNotFoundError`, which is the right outcome: a marker that lists a file that was never written would be a false claim). `commit` defaults to `current_commit()`. The marker itself is written atomically. Call it after the last file; the function does not know what the folder should hold, the caller does.

### `read_complete_marker(folder) -> dict | None`

The parsed marker, or `None` when the folder has none. A marker that does not parse raises `json.JSONDecodeError`, so `check_runs.py` can report it as corrupt rather than as missing.

### `is_complete(folder) -> bool`

True when the marker is present and parses, and every file it lists exists with the recorded size. A missing folder, a missing marker, a marker that does not parse or a file of the wrong size all give `False`; nothing raises. This is the test the launchers' `saved` guard, `--resume` and `check_runs.py` rely on.

## How to use it / experiment

**Write a record the safe way.**

```python
from hunger_games.research.artifacts import atomic_write_text, write_complete_marker

atomic_write_text(folder / "notes.json", json.dumps(notes, indent=2))
atomic_write_text(folder / "table.csv", frame.to_csv(index=False))
write_complete_marker(folder, ["notes.json", "table.csv"])
```

**Ask whether a folder finished.**

```python
from hunger_games.research.artifacts import is_complete
done = [f for f in Path("results").iterdir() if is_complete(f)]
```

**Verify a folder's hashes by hand**, when a size match is not enough:

```python
marker = read_complete_marker(folder)
changed = [name for name, entry in marker["files"].items() if sha256_of(folder / name) != entry["sha256"]]
```

## The run folder lock

`lock_run_folder(folder)` holds an exclusive `fcntl.flock` on `<folder>/.run.lock` for the length of a `with` block, or raises `RunFolderLockedError` at once. `MethodComparison.run` holds it while it writes, so two processes can never write one run folder. The kernel releases it when the process dies, so a leftover `.run.lock` file is harmless and never needs deleting. The pid and start time inside are for diagnosis only. The path is resolved with `realpath`, and the file is never deleted or replaced. `folder_is_locked(folder)` asks without writing; the orchestrator uses it before launching a cell. The runner answers a held lock with exit code 77 and "run folder in use by another process", writing nothing. It is Unix-only and advisory: it stops other runners, not an editor or a script that does not ask.

## Gotchas

- **The marker is a claim about the listed files only.** `save_run` lists its record files (`config.json`, `history.json`, `learning.json`, `events.txt`, `champion.json`, the comparison's `verdict.json`); the PNG and GIF charts under `plots/` are not listed, so a chart cut short by a kill after the records were written is not detected. The run's own marker lists `config.json`, `results.csv`, `summary.json`, `results_table.tex` and `report.md`.
- **Folders written before 0.12.1 have no marker** and `is_complete` says `False` for every one of them. That is correct by the marker's standard and inconvenient in practice; `check_runs.py --legacy` and the launchers' `saved` guard accept `results.csv` as the older sign of a finished run.
- **`champion.json` is still written by each trainer's own `save_champion`**, a plain `write_text`. A kill during that write leaves a truncated champion, but no marker, so the folder is incomplete and `--resume` retrains the variant.
- **`is_complete` checks sizes, not hashes.** A file edited by hand to the same length passes. Use `sha256_of` against the marker when that matters.
- **`atomic_write_bytes` needs write permission on the folder**, not only on the file, because it creates and renames a sibling. A folder made read-only after a run cannot be rewritten, which is the point.
- **Two temporary files in one second are impossible to confuse**: `mkstemp` picks an unused random name, and the file is removed on failure; a leftover `.<name>.XXXX.tmp` in a folder means the process died between the write and the rename and can be deleted.
