"""training/checkpoint.py - save a trainer at an iteration boundary and load it back so the run continues exactly.

Why this exists: a long training run can be interrupted (the orchestrator stops it when the machine reaches a
critical thermal state, see `experiments/orchestrate.py`). Without a checkpoint the run would start over. With one
it continues, and because the checkpoint carries every number the run's future depends on (weights, Adam moments,
random-number generator, curriculum, counters) the continued run is byte-identical to one that was never stopped.
The design is in `docs/research/program/designs/CHECKPOINT_RESUME_DESIGN.md`.

The file is a magic line, one JSON header line, then a pickle. The header is read first, so a file written by a
different schema, config or code version is refused before any of the pickle is loaded.
"""

# Hashing the settings and the pickle.
import hashlib

# Package versions without importing the packages (torch and scipy may be absent).
import importlib.metadata

# The header is JSON.
import json

# The thread settings in the environment.
import os

# Pickling the trainer's state.
import pickle

# Which program is running.
import sys

# The elapsed-time bookkeeping and the header's timestamp.
import time

# A resume on other numerical libraries is warned about.
import warnings

# The trainer hash is computed once.
from functools import cache

# Paths.
from pathlib import Path

# The numpy version that wrote a checkpoint.
import numpy as np

# The hash of the simulation sources, captured when the run started.
from hunger_games.environment import code_hash

# Atomic writes, and the commit of the code that wrote the file.
from hunger_games.research.artifacts import atomic_write_bytes, current_commit

# The first line of every checkpoint file; the digit is the schema version.
MAGIC = b"HGCKPT1\n"
# Bump this whenever the meaning of a saved field changes; an older file is then refused, never guessed at.
SCHEMA_VERSION = 1
# Trainer attributes that are the caller's settings rather than run state: they are rebuilt from the flags, and the
# config hash proves the flags match, so restoring them from the file would only let an old worker count win.
SETTINGS_ATTRIBUTES = ("rl", "scenario")


# The exit code of a runner that stopped after a suspend request: 75 is EX_TEMPFAIL, "try again later", the
# conventional code for a stop that is not a failure. The orchestrator reads it.
EXIT_SUSPENDED = 75
# The words a runner puts in front of a refused resume; the orchestrator looks for them in the cell's log.
RESUME_REFUSED = "resume refused"
# The words in front of a refused start (--require-blas-threads); the orchestrator stops the queue on them.
THREAD_REFUSAL = "thread check refused"
# The runner's exit code when another process holds the run folder's lock.
EXIT_FOLDER_LOCKED = 77


# The environment variable through which the orchestrator tells a cell which manifest registered it.
MANIFEST_ENV = "HG_MANIFEST_SHA256"
# The environment variable through which the orchestrator tells a cell that it restarts from scratch (JSON).
FRESH_RESTART_ENV = "HG_FRESH_RESTART"
# The repository root, where the hashed source files live.
REPO = Path(__file__).resolve().parents[2]
# The suffix of the checkpoint kept from the write before the latest one.
PREVIOUS = ".prev"
# The header fields that describe the numerical environment.
NUMERIC_KEYS = ("numpy", "scipy", "torch", "blas", "thread_env", "threads_effective")


# Computed once per process.
@cache
def trainer_code_hash() -> str:
    """Hash of the Python a run executes, which `code_hash` (the environment's identity) covers only in part.

    `hunger_games/**/*.py`, plus `experiments/run_comparison.py` when it is the program running and
    `experiments/orchestrate.py` for a manifest-launched cell. Documentation and tests are never read.
    """
    # Every Python file of the package, the UI included (more than a run needs, which errs towards refusing).
    paths = sorted((REPO / "hunger_games").rglob("*.py"))
    # The runner script, when it is the program that is running.
    if Path(sys.argv[0]).name == "run_comparison.py":
        paths.append(REPO / "experiments" / "run_comparison.py")
    # The orchestrator, when it launched this cell (it sets the manifest variable).
    if os.environ.get(MANIFEST_ENV) is not None:
        paths.append(REPO / "experiments" / "orchestrate.py")
    # One hash over all of them, in a fixed order.
    hasher = hashlib.sha256()
    for path in paths:
        # The relative name goes in too, so renaming a file changes the hash.
        hasher.update(path.relative_to(REPO).as_posix().encode())
        # Then the file's bytes.
        hasher.update(path.read_bytes())
    # As a hex string, to store in JSON.
    return hasher.hexdigest()


# Captured at import, like `code_hash`: an edit made while a run is going must not relabel it.
trainer_code_hash()


def _version(package: str) -> str | None:
    """An installed package's version, or None."""
    try:
        return importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return None


def _effective_threads() -> list | str:
    """The thread counts the loaded maths libraries report, where threadpoolctl is installed to ask them."""
    try:
        import threadpoolctl
    except ImportError:
        return "not observable"
    # Distinct (kind, count) pairs, so a second library with the same count loaded later changes nothing.
    return [list(pair) for pair in sorted({(i["user_api"], i["num_threads"]) for i in threadpoolctl.threadpool_info()})]


# The environment variables that set how many threads the maths libraries use; the count changes the results.
THREAD_VARS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)


def numerics(env: dict | None = None) -> dict:
    """Library versions, BLAS build, requested thread variables of `env` and this process's effective thread counts."""
    env = os.environ if env is None else env
    try:
        blas = np.show_config(mode="dicts")["Build Dependencies"]["blas"]
        blas = f"{blas.get('name')} {blas.get('version')} {blas.get('openblas configuration', '')}".strip()
    except (TypeError, KeyError):
        # numpy before 1.25 has no machine-readable build record.
        blas = "unknown"
    return {
        "numpy": np.__version__,
        "scipy": _version("scipy"),
        "torch": _version("torch"),
        "blas": blas,
        # As requested: unset variables are recorded too (as None), since "unset" is a setting of its own.
        "thread_env": {name: env.get(name) for name in THREAD_VARS},
        "threads_effective": _effective_threads(),
    }


def thread_refusal(expected: int, record: dict) -> str | None:
    """Why a run that declares `expected` BLAS threads may not start under this `numerics()` record (None: it may)."""
    # The record holds (library kind, thread count) pairs, or a string where they cannot be observed.
    effective = record["threads_effective"]
    # Only the BLAS libraries' counts matter; an unobservable record gives none.
    counts = [count for kind, count in effective if kind == "blas"] if isinstance(effective, list) else []
    # Something was observed and every BLAS library agrees with the declaration.
    if counts and all(count == expected for count in counts):
        return None
    # Say what was asked and what was seen (an unobservable count is refused: it cannot be verified).
    return f"{THREAD_REFUSAL}: {expected} BLAS thread(s) required, effective {effective!r} (needs threadpoolctl)"


def intact(path: str | Path) -> bool:
    """Whether a file is a checkpoint whose body matches its recorded SHA-256 (nothing is unpickled)."""
    try:
        magic, head, body = Path(path).read_bytes().split(b"\n", 2)
        return magic + b"\n" == MAGIC and json.loads(head)["body_sha256"] == hashlib.sha256(body).hexdigest()
    except (OSError, ValueError, KeyError, TypeError):
        return False


class CheckpointError(Exception):
    """A checkpoint that cannot be used: damaged, from another version, or made with other settings."""


class SuspendRequestedError(Exception):
    """Raised after a checkpoint was written because the suspend flag file appeared; the runner then exits."""


def config_hash(*blocks: object) -> str:
    """A SHA-256 of the run's settings: the JSON of every block, keys sorted, anything odd written as its string."""
    # One canonical text, so the same settings always give the same hash.
    text = json.dumps(list(blocks), sort_keys=True, default=str)
    return hashlib.sha256(text.encode()).hexdigest()


def trainer_state(trainer) -> dict:
    """Everything the trainer's future depends on: its attribute dictionary without the caller's settings."""
    # Taking all attributes (not a hand-picked list) means a field added later is saved without anyone remembering.
    state = {key: value for key, value in vars(trainer).items() if key not in SETTINGS_ATTRIBUTES}
    # The wall-clock start is meaningless on another day; keep the seconds trained so far and re-anchor on load.
    started = state.pop("_started", None)
    state["_elapsed"] = None if started is None else time.time() - started
    return state


def restore_trainer(trainer, state: dict) -> None:
    """Replace a freshly built trainer's attributes with a saved state (its settings stay the caller's)."""
    # Work on a copy so the caller's dictionary is not changed.
    state = dict(state)
    # Re-anchor the clock so `cumulative_seconds` continues from the saved elapsed time.
    elapsed = state.pop("_elapsed", None)
    state["_started"] = None if elapsed is None else time.time() - elapsed
    # Put every saved attribute back (the generator, networks, optimisers, history, curriculum and counters).
    for key, value in state.items():
        setattr(trainer, key, value)


def write_checkpoint(path: str | Path, trainer, settings_hash: str, meta: dict | None = None) -> None:
    """Write the trainer's state and `meta` (the comparison's own per-variant state) atomically to `path`."""
    # The body: the state and the caller's extra state in one pickle, so they can never come from different moments.
    body = pickle.dumps({"trainer": trainer_state(trainer), "meta": meta or {}}, protocol=pickle.HIGHEST_PROTOCOL)
    # The header that is checked before the body is trusted.
    header = {
        "schema": SCHEMA_VERSION,
        "config_hash": settings_hash,
        "commit": current_commit(),
        "code_hash": code_hash(),
        "trainer_code_hash": trainer_code_hash(),
        **numerics(),
        "manifest_sha256": os.environ.get(MANIFEST_ENV),
        "written": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "iteration": len(getattr(trainer, "learning_history", [])),
        "body_bytes": len(body),
        "body_sha256": hashlib.sha256(body).hexdigest(),
    }
    # The folder may not exist yet on the first checkpoint.
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    # Keep the checkpoint being replaced, unless it is damaged (it must not overwrite a good previous one). A hard
    # link leaves the latest in place at every instant.
    if intact(path):
        link = Path(f"{path}{PREVIOUS}.tmp")
        link.unlink(missing_ok=True)
        os.link(path, link)
        os.replace(link, f"{path}{PREVIOUS}")
    # Magic, header line, body; written to a temporary file and renamed, so a kill leaves the previous checkpoint.
    atomic_write_bytes(path, MAGIC + json.dumps(header).encode() + b"\n" + body)


def read_checkpoint(path: str | Path, settings_hash: str, allow_code_change: bool = False) -> tuple[dict, dict]:
    """Validate the file and return `(trainer_state, meta)`; raise `CheckpointError` naming what is wrong."""
    # The whole file.
    data = Path(path).read_bytes()
    # The magic line says this is one of ours at all.
    if not data.startswith(MAGIC):
        raise CheckpointError(f"{path}: not a checkpoint file (bad magic line)")
    # The header is the next line; a file cut inside it has no newline.
    rest = data[len(MAGIC) :]
    newline = rest.find(b"\n")
    if newline < 0:
        raise CheckpointError(f"{path}: truncated before the end of the header")
    try:
        header = json.loads(rest[:newline])
    except ValueError as error:
        raise CheckpointError(f"{path}: the header is not JSON ({error})") from error
    body = rest[newline + 1 :]
    # The schema first: a different version may mean different fields, so the body is not even looked at.
    if header.get("schema") != SCHEMA_VERSION:
        raise CheckpointError(f"{path}: schema {header.get('schema')!r}, this code reads schema {SCHEMA_VERSION}")
    # Truncation or corruption of the body.
    if len(body) != header.get("body_bytes") or hashlib.sha256(body).hexdigest() != header.get("body_sha256"):
        raise CheckpointError(f"{path}: the body does not match its recorded length and SHA-256 (damaged file)")
    # Resuming with other settings would continue a different experiment.
    if header.get("config_hash") != settings_hash:
        raise CheckpointError(f"{path}: written under different settings (config hash mismatch); pass the same flags")
    # A manifest-registered run is tied to the manifest that registered it.
    manifest = os.environ.get(MANIFEST_ENV)
    # Byte-identical resume is promised only for the same code. The two hashes (the environment's, then everything a
    # run executes) decide what "the same" is, so a commit that only edits documentation or tests refuses nothing.
    hashes = {"code_hash": code_hash(), "trainer_code_hash": trainer_code_hash()}
    # The names of the hashes that differ from the ones in the header.
    edited = [key for key, value in hashes.items() if header.get(key) != value]
    # Changed code refuses every run, registered or direct, unless the caller accepts a new experiment.
    if edited and not allow_code_change:
        raise CheckpointError(
            f"{path}: the code changed since it was written ({', '.join(edited)} differs; written by commit "
            f"{header.get('commit')}, this is {current_commit()}); pass --checkpoint-allow-code-change to continue "
            "(the result is then a new experiment)"
        )
    if header.get("manifest_sha256") != manifest:
        raise CheckpointError(f"{path}: written under manifest {header.get('manifest_sha256')}, this is {manifest}")
    # Other numerical settings can change the results. A registered run refuses (no manifest compatibility rule
    # exists yet); ordinary development is warned.
    now = numerics()
    changed = [f"{key} {header.get(key)} -> {now[key]}" for key in NUMERIC_KEYS if header.get(key) != now[key]]
    if changed:
        message = f"{path}: numerical environment changed ({'; '.join(changed)}); may not be byte-identical"
        if manifest is not None:
            raise CheckpointError(message)
        warnings.warn(message, stacklevel=2)
    # Trusted now: load it.
    saved = pickle.loads(body)
    return saved["trainer"], saved["meta"]
