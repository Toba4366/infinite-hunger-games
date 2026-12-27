"""research/artifacts.py - files that are either whole or absent, and a marker that says a folder is finished.

A run folder is written file by file over hours. A kill in the middle of a `write_text` leaves a truncated file
that parses as nothing, and until 0.12.1 nothing in the folder said whether the run had finished. This module
gives every writer two tools:

- `atomic_write_text`, `atomic_write_bytes` and `atomic_to_csv` write to a temporary file in the same folder and
  rename it over the target. A rename is one operation to the file system, so a reader sees the old file or the
  new one, never half of either.
- `write_complete_marker` writes `complete.json` after the last file of a folder, with the commit, the finish time
  and the size and SHA-256 of every file listed. `is_complete` reads it back and checks the sizes, so a folder with
  no marker (killed) or a mismatched file (edited, or a later write cut short) is never taken for a finished one.
"""

# The run folder lock is closed by a `with` block.
import contextlib

# The kernel's advisory file lock.
import fcntl

# Content hashes.
import hashlib

# The marker is JSON.
import json

# Renames, file descriptors and the git lookup.
import os
import subprocess

# The temporary file beside the target.
import tempfile

# The finish time.
import time

# Paths.
from pathlib import Path

# The marker's file name, shared by every reader.
MARKER = "complete.json"
# The lock file a runner holds while it writes a run folder.
RUN_LOCK = ".run.lock"


class RunFolderLockedError(Exception):
    """Another live process holds the run folder's lock."""


@contextlib.contextmanager
def lock_run_folder(folder: str | Path):
    """Hold an exclusive lock on `folder` for the block, or raise `RunFolderLockedError` at once, writing nothing.

    The kernel drops the lock when its process dies, however it dies, so a leftover lock file never blocks a resume.
    """
    # One lock file per real folder, so a symlink or a relative path cannot lead to a second one. It is never deleted
    # or renamed: a newcomer would lock a new file while the holder kept the old one. Append mode, so opening does not
    # erase the holder's note.
    with open(Path(os.path.realpath(folder)) / RUN_LOCK, "a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RunFolderLockedError(f"run folder in use by another process: {folder}") from None
        # For a person diagnosing only; nothing reads it.
        handle.truncate(0)
        handle.write(f"pid {os.getpid()} since {time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
        handle.flush()
        yield


def folder_is_locked(folder: str | Path) -> bool:
    """Whether a live process holds the folder's run lock. Reads only: nothing is created or written."""
    try:
        with open(Path(os.path.realpath(folder)) / RUN_LOCK) as handle:
            fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except FileNotFoundError:
        return False
    except BlockingIOError:
        return True
    return False


def atomic_write_bytes(path: str | Path, data: bytes) -> None:
    """Write `data` to `path` so that the file is either the old content or the new, never a mix."""
    # Where the file goes.
    target = Path(path)
    # A temporary file in the same folder: a rename only works atomically within one file system.
    handle, temporary = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.", suffix=".tmp")
    # Write, flush to disk, then rename over the target.
    try:
        # The descriptor from mkstemp becomes a normal file object.
        with os.fdopen(handle, "wb") as stream:
            # The bytes.
            stream.write(data)
            # Push them out of Python's buffer and ask the operating system to put them on disk.
            stream.flush()
            os.fsync(stream.fileno())
        # One operation: the target is now the new file.
        os.replace(temporary, target)
        # The rename itself lives in the folder: flush that too, so a power cut cannot undo it.
        folder = os.open(target.parent, os.O_RDONLY)
        try:
            os.fsync(folder)
        finally:
            os.close(folder)
    finally:
        # A failure before the rename leaves the temporary file; remove it so the folder stays clean.
        if os.path.exists(temporary):
            os.unlink(temporary)


def atomic_write_text(path: str | Path, text: str) -> None:
    """`atomic_write_bytes` for a string, written as UTF-8."""
    # Encode and write.
    atomic_write_bytes(path, text.encode("utf-8"))


def atomic_to_csv(frame, path: str | Path, index: bool = False) -> None:
    """Write a pandas DataFrame as CSV through `atomic_write_text` (the same text `frame.to_csv` would write)."""
    # `to_csv` with no path returns the text instead of writing it.
    atomic_write_text(path, frame.to_csv(index=index))


def sha256_of(path: str | Path) -> str:
    """The SHA-256 hex digest of a file's bytes, read in one-megabyte pieces so a large file needs little memory."""
    # The running hash.
    digest = hashlib.sha256()
    # Read piece by piece.
    with open(path, "rb") as stream:
        # An empty piece means the end of the file.
        for piece in iter(lambda: stream.read(1 << 20), b""):
            digest.update(piece)
    # Hex.
    return digest.hexdigest()


def current_commit() -> str:
    """The short git commit of the code running, or "unknown" outside a repository."""
    # Ask git from this file's folder; any failure (no git, no repository, a timeout) gives "unknown".
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            cwd=Path(__file__).resolve().parent,
        )
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    # An empty answer (not a repository) is also "unknown".
    return result.stdout.strip() or "unknown"


def write_complete_marker(folder: str | Path, files: list[str], commit: str | None = None) -> Path:
    """Write `complete.json` into `folder`, listing the size and SHA-256 of every file named (paths relative to it).

    Call it after the last file of the folder is written: its presence is the claim that the folder is finished.
    """
    # The folder.
    folder = Path(folder)
    # The marker's content.
    marker = {
        # Which code wrote the folder.
        "commit": current_commit() if commit is None else commit,
        # When it finished, as an ISO-8601 local time.
        "finished_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
        # Every file's size and hash, so a later reader can tell a whole file from a changed or truncated one.
        "files": {name: {"size": (folder / name).stat().st_size, "sha256": sha256_of(folder / name)} for name in files},
    }
    # The marker itself is written atomically too.
    atomic_write_text(folder / MARKER, json.dumps(marker, indent=2))
    # Where it went.
    return folder / MARKER


def read_complete_marker(folder: str | Path) -> dict | None:
    """The parsed `complete.json` of a folder, or None when there is none (a bad marker raises `JSONDecodeError`)."""
    # The marker's path.
    path = Path(folder) / MARKER
    # No marker.
    if not path.exists():
        return None
    # Parse it.
    return json.loads(path.read_text())


def is_complete(folder: str | Path) -> bool:
    """True when the folder has a readable marker and every file it lists is present with the recorded size."""
    # A marker that is missing or unreadable is no marker.
    try:
        marker = read_complete_marker(folder)
    except (OSError, ValueError):
        return False
    # Missing.
    if marker is None:
        return False
    # Every listed file, at its recorded size.
    folder = Path(folder)
    return all(
        (folder / name).exists() and (folder / name).stat().st_size == entry["size"]
        for name, entry in marker.get("files", {}).items()
    )
