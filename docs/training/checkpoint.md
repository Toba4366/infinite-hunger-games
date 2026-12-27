# `checkpoint.py`

Source: `hunger_games/training/checkpoint.py`. Design: `docs/research/program/designs/CHECKPOINT_RESUME_DESIGN.md`.

## Purpose

A training run can take hours, and the orchestrator may need to stop it when the computer reaches a critical thermal
state. This module saves everything a PPO or REINFORCE trainer's future depends on to one file, and loads it into a
freshly built trainer, so the run continues as if it had never stopped: the learning rows and the final genome are
byte-identical to an uninterrupted run with the same seed. It was written for TD-080 (the owner's requirement in
section 22.4).

**Status.** The owner has ruled that recovery must not be relied on during scientific experiments until the three
follow-up requirements (explicit failure of a requested recovery, explicit and identifiable fresh restarts, and the
uninterrupted-against-resumed validation including final outputs) are complete **and reviewed**. They are implemented;
the review is outstanding.

## Concepts you need

- **Iteration boundary.** The moment after one `step()` has finished: the optimiser has stepped, the curriculum has
  judged the iteration, the row is written. A checkpoint is only taken there, so nothing is half done.
- **Deterministic resumption.** Training draws random numbers (episode seeds, network widening). Continuing from the
  same generator state, same weights, same Adam moments and same counters gives the same numbers as before.
- **Adam state.** The optimiser keeps a running average of each gradient (`m`), of its square (`v`) and a step
  count `t`. Without them the first steps after a resume would be different.
- **Pickle.** Python's way to write objects to bytes. It runs code when loading, so only load checkpoints this program
  wrote on your machine. The file carries a SHA-256 of its body, which catches damage, not forgery.

## Walkthrough

- `MAGIC`, `SCHEMA_VERSION`, `EXIT_SUSPENDED`: the first line of the file (its digit is the schema), the version a
  reader accepts, and the runner's exit code 75 after a suspend (conventionally "try again later").
- `SETTINGS_ATTRIBUTES`: `rl` and `scenario`. They are the caller's settings, rebuilt from the flags and proven equal
  by the settings hash, so they are not restored from the file (a changed worker count must not be overridden).
- `CheckpointError`: the file cannot be used. `SuspendRequestedError`: raised after the checkpoint was written because the
  suspend flag file appeared.
- `config_hash(*blocks)`: SHA-256 of the JSON of the run's settings; the comparison feeds it the base config, the
  comparison settings and the variants.
- `trainer_state(trainer)`: the trainer's `vars()` without the settings, with the wall-clock start turned into elapsed
  seconds. Taking every attribute means a field added to the trainer later is saved automatically.
- `restore_trainer(trainer, state)`: sets each saved attribute on a freshly built trainer and re-anchors the clock.
- `write_checkpoint(path, trainer, settings_hash, meta)`: pickles the state and `meta` (the comparison's own
  per-variant state) together, builds the JSON header (schema, settings hash, commit, numpy, BLAS, iteration, body length and
  SHA-256) and writes magic, header, body with `atomic_write_bytes` (temporary file, fsync, rename).
- `read_checkpoint(path, settings_hash, allow_code_change=False)`: checks, in order, the magic line, the header,
  the schema (before the body is looked at), the body length and SHA-256, the settings hash, the code hashes, the
  manifest and the numerical environment, and only then unpickles. Each failure raises `CheckpointError` naming the cause. A different numpy or BLAS only warns.
- `THREAD_VARS`, `numerics(env)` and `RESUME_REFUSED`: the numpy, BLAS and thread-variable record (a resume under other values warns), and the words the runner prints before a refused
  resume so the orchestrator can classify it.

- `trainer_code_hash()` and `REPO`: the hash of the executed Python (see "Which files are hashed").
- `FRESH_RESTART_ENV`: the variable carrying the orchestrator's restart record to the runner.
- `intact(path)`: whether a file's body matches its SHA-256, without unpickling. `write_checkpoint` keeps the file it
  replaces as `<name>.ckpt.prev` only when it is intact.
- `MANIFEST_ENV`, `PREVIOUS`, `NUMERIC_KEYS`: the variable carrying the manifest hash (header `manifest_sha256`; a
  different one is refused), the previous file's suffix, and the environment fields compared on resume. A mismatch in
  them warns, and is refused for a manifest-registered run.

## What is refused

- A direct run warns about a numerical mismatch (versions, BLAS, threads). A **manifest-registered run refuses it**.
- A registered run also refuses a different manifest. The hash covers the file's bytes, so **any edit to a manifest,
  even a comment, strands the existing checkpoints of its cells. There is no override.**
- Both are checked against `config.json` on every registered resume, with or without a checkpoint.
- A REINFORCE or PPO variant that has started (`checkpoints/<name>.started`, written before its first iteration), or
  has earlier progress (saved `learning.json`, a `.damaged` file or a recovery record), but no usable checkpoint is
  refused, never restarted from iteration 1. To start over, use a new run folder.
- Every checkpoint a resume will load is validated before the folder is written to, so a refused resume changes
  nothing (`config.json` included; only the `.run.lock` note is rewritten).
- Changed code refuses every resume, registered or direct, committed or not. A new commit with the same code refuses
  nothing. With `--checkpoint-allow-code-change` the run continues, and every resume that passes the flag appends a
  record to `<run>/code_changes.jsonl` (commit and hashes before and after, and which hashes differ).
- Hashing all of `hunger_games/`, including `ui/`, is conservative on purpose: a UI edit a run never executes still
  refuses its resume.
- A `checkpoints/<name>.saved` marker is written after each checkpoint and removed when the finished variant deletes
  its files. The orchestrator treats a marker with neither `.ckpt` nor `.ckpt.prev` as a lost checkpoint and does not
  retry over it on its own. A folder written before this marker existed has none.
  Under the manifest policy `retry: {policy: once_from_scratch}` this differs: only a thermally suspended attempt is
  resumed, and any other unfinished ending, a lost checkpoint included, starts once more from scratch
  ([../experiments/orchestrate.md](../experiments/orchestrate.md)). The scientific cap (`max_interactions`) is
  checked before the iteration's checkpoint, so the iteration that reaches it writes none.

## Which files are hashed

| Header field | Files |
| --- | --- |
| `code_hash` (M0's environment identity) | `hunger_games/*.py`, `hunger_games/brain/*.py` |
| `trainer_code_hash` | `hunger_games/**/*.py`; `experiments/run_comparison.py` when it is the program running; `experiments/orchestrate.py` for a manifest-launched cell |

Nothing else is read: not `docs/`, not any `.md` file (`CHANGELOG.md`, `docs/research/program/`), not `tests/`, not
the other scripts under `experiments/`, not manifests (the manifest has its own hash). A comment-only edit of a hashed
`.py` file does count, because the hash is over the file's bytes.

- Completing a variant deletes its checkpoints and records that in `<run>/checkpoint_deletions.jsonl`.

## How to use it

Normally through the runner: `--checkpoint-every N`, `--suspend-file PATH` and `--resume RUN_FOLDER` (see
[../experiments/run_comparison.md](../experiments/run_comparison.md)), or through the orchestrator's manifest key
`thermal_critical_action: suspend` ([../experiments/orchestrate.md](../experiments/orchestrate.md)). Directly:
`write_checkpoint(path, trainer, hash)`, then in a new process build the same trainer, `state, meta =
read_checkpoint(path, hash)`, `restore_trainer(trainer, state)`, and call `step()` again.

## What is restored and what is not

Restored exactly: policy and value weights (including after growth), both Adam states and learning rates, the trainer's
random generator, epoch, promotion epoch, curriculum (stage, window, patience counters, confirmations, failed
lessons), champion and its key, confirmation counter, learning rows, epoch history, events, telemetry. Not
reproducible even without an interruption: the `seconds`, `cumulative_seconds` and `memory_mb` columns (wall-clock
measurements), and wall-clock caps (`time_budget`). Not covered: GA, NEAT and imitation trainers; a kill that leaves
no checkpoint (a started REINFORCE or PPO variant is then refused, see above); a different numpy or BLAS build,
which can change floating-point results.

## Gotchas

- A checkpoint holds the whole in-memory history, about 80 KB per iteration (each row keeps a genome copy): a
  5,000 iteration run writes roughly 400 MB. This is why periodic checkpoints are opt-in.
- A run continued on changed code with `--checkpoint-allow-code-change` is a new experiment and must be reported as
  one.
- `trainer_code_hash()` is captured when the module is imported, like `code_hash`. Checkpoints written before it
  existed count as a mismatch.
- Keep run state on the trainer (`self.x`), never in a module global, or it will not be saved.

## Start-up thread check

`thread_refusal(expected, record)` judges a `numerics()` record for the runner's `--require-blas-threads` check. It returns the reason to refuse (prefix `THREAD_REFUSAL`), or `None`. It is not a resume check and is off unless the flag is given.
