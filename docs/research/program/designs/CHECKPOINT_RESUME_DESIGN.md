# Checkpoint, suspend and resume under a critical thermal state (TD-080)

Status: design, then implemented default OFF. Date: 2026-12-26. Owner requirement: section 22.4. Debt item: TD-080
in `docs/research/program/TECHNICAL_DEBT.yaml` (depends on TD-059).

## 1. The problem and the goal

Today a critical thermal reading while a cell runs is only logged (`experiments/orchestrate.py`, `sample_thermal`,
lines 459 to 466). The cell keeps heating the machine, and a hardware shutdown or a forced kill would lose it with
no way to continue its trajectory. The goal: on a critical reading the orchestrator asks the running cell to write
a validated checkpoint and exit; after the machine is nominal again the cell is relaunched and continues so that
its learning rows and final genome are **byte-identical** to an uninterrupted run with the same seed. macOS
protections are never disabled or bypassed: the orchestrator only reads the thermal state and stops its own child.

## 2. What state exists

One training variant (`MethodComparison._train_steps`, PPO or REINFORCE) holds the state below. Line numbers are
in the code on branch `main` at 78e897d.

Trainer (`hunger_games/training/reinforce.py`, constructor lines 530 to 595; PPO inherits all of it):

| State | Where | Restored by |
| --- | --- | --- |
| Policy weights and biases, layer sizes (the net can grow, `_grow_for_next_lesson` 755) | `self.policy` 562 | whole-trainer snapshot |
| Value network | `self.value` 567 | snapshot |
| Adam first and second moments `m`, `v`, step count `t`, current learning rate | `self.policy_optimizer` 569, `self.value_optimizer` 571; class `brain/mlp.py` 179 to 201 | snapshot (they reference the networks; one pickle keeps that link) |
| Trainer random generator (training seeds line 1062, widening 769) | `self.rng` 560 | snapshot (numpy `Generator` pickles its exact bit state) |
| Epoch counter, promotion epoch (the lr-lesson clock) | `self.epoch` 575, `self._promotion_epoch` 589 | snapshot |
| Learning-rate schedule position | not stored: derived each epoch from `epoch` and `_promotion_epoch` (`scheduled_learning_rate`, 166; applied 1051 to 1058) | derived |
| Confirmation-batch counter | `self._confirmations` 550 | snapshot |
| Champion tracking | `best_genome` 581, `best_val_return` 583, `best_key` 585, `best_neural` 587, `best_mean_score` 556, `_since_best` (1094) | snapshot |
| Learning rows so far (`learning.json`) | `self.learning_history` 554 (IterationStats, common.py 73) and `self.history` 573 (EpochStats) | snapshot |
| Events, telemetry | `self.events` 552 and the per-row telemetry | snapshot |
| Growth panel and morph KL | `_last_states` 872, `_last_morph_kl` 751 | snapshot |
| Stage config after growth or lessons | `self.config` 540, `_stage_base` 627 | snapshot |
| Diagnostics buffers | `_grad_log` 594, `diag_extras` 595, `update_extras` 591 | snapshot (rebuilt every epoch anyway) |
| Wall-clock start | `_started` 579 | stored as elapsed seconds, re-anchored on load |

Curriculum (`hunger_games/training/common.py`, class at 697): `stage`, `iterations_in_stage`, `recent` (the
window), `failed` (lessons passed on patience), `last_promotion_forced`, `pending_confirmation`,
`_forced_after_confirmation`, `last_confirmation`, `attempts`, `last_judged`. The promotion history is the
`stage`/`lesson` columns of the learning rows plus `failed` plus the `curriculum` events. All are in
`trainer.curriculum`, which is in the snapshot.

Comparison (`hunger_games/research/comparison.py`, constructor 364): `confirmations[name]` (criterion
batches), `last_attempt[name]`, `stalled[name]`, `extended[name]`, `train_seconds[name]`, the phase (first
budget or extension) and the variant's start time. The validation seeds are not state: they are a pure function of
`rl.validation_seed`, the epoch and the rotation flag (`validation_seeds`), and confirmation seeds of
`_confirmations`. Opponent behaviour inside a game is seeded by the per-episode seed the trainer draws, so no
other generator exists. A search of `hunger_games/` finds no `import random`, no global `np.random` call and no
torch. Rollout state: a game never spans an iteration boundary, so there is no mid-game state to save.

### The reproducibility gate: components that must be covered

The owner's gate lists these groups; each is named in `tests/test_checkpoint_resume.py` (`COMPONENTS`) and each is
checked separately after a resume (equal to its value at the checkpoint) and by a mutation (leave it out of the
checkpoint and a test must fail):

| Group (test name) | Attributes | Notes |
| --- | --- | --- |
| RNG states (`rng`) | `trainer.rng` | The only random generator. `random` and torch are not used anywhere in `hunger_games/` (a test greps for it, so a later use fails the gate). Per-episode generators are seeded from `rng`, so they need no storage. |
| Optimiser (`optimiser`) | `policy_optimizer`, `value_optimizer`: `m`, `v`, `t`, learning rate | |
| Networks (`networks`) | `policy`, `value` | Including a grown shape. |
| Curriculum (`curriculum`) | the `Curriculum` object: stage (lesson), window `recent`, `iterations_in_stage`, `attempts`, `failed`, `last_confirmation`, `pending_confirmation`, `last_judged` | Promotion records are also in the learning rows and events. |
| Learning-rate scheduler (`scheduler`) | `_promotion_epoch`, with `epoch` | Stateless function of those two; tested by comparing the next epoch's rate as well. |
| Training counters (`counters`) | `epoch`, `_confirmations`, `best_mean_score` | Validation seeds derive from `epoch`. |
| Champion and validation (`champion_and_validation`) | `best_genome`, `best_key`, `best_val_return`, `best_neural`, `history` | |
| Stagnation and patience (`stagnation`) | `_since_best`; lesson patience is `curriculum.iterations_in_stage` | The test run sets `grow_patience` so the counter changes behaviour. |
| Rows and events (`rows_and_events`) | `learning_history`, `events`, `update_extras`, `diag_extras`, `_last_states`, `config` | |

A catch-all test also compares the whole attribute dictionary (minus caller settings and the clock), so a group the
table forgot is still covered.

## 3. Where a checkpoint is consistent

Only at an **iteration boundary**: the point in `_train_steps` after `trainer.step()` returned and the win
criterion, confirmation batch and stall rule for that iteration have been evaluated (comparison.py 525 to 590).
Nothing is half-updated there: the optimiser has stepped, the curriculum has observed, the row is appended.
Inside an iteration (a PPO pass, a game batch) no checkpoint is taken; a suspend request waits for the boundary.
The cost is one iteration of latency (normally 1.5 to 5 s; the longest on record is 449 s under swap thrash).

## 4. File format, versioning, atomicity

New module `hunger_games/training/checkpoint.py`. One file per variant, `<run folder>/checkpoints/<variant>.ckpt`:

    HGCKPT1\n
    <one line of JSON header>\n
    <pickle bytes>

The header holds `schema` (integer, 1), `config_hash` (SHA-256 of the run's base config, comparison config and
variants, the same three blocks `resume_differences` compares), `commit` (short git hash), `written`, `numpy`, `blas`,
`iteration`, and `body_sha256`/`body_bytes` of the pickle. A reader checks the magic and `schema`
**before** unpickling, then the hash and length of the body, then the config hash, then the commit. Any
mismatch raises `CheckpointError` naming the field; nothing is loaded. A commit mismatch is refused unless the
caller passes `allow_code_change` (the runner flag `--checkpoint-allow-code-change`), because byte-identical
resume is promised only for the same code. The write goes through `atomic_write_bytes`
(`research/artifacts.py`, temp file, fsync, rename), so a kill during the write leaves the previous checkpoint.
The pickle is the trainer's whole `__dict__` except `rl` and `scenario` (those are the caller's settings, checked
by the config hash). Taking everything, instead of a hand-written list, means a field added later is saved by
default; the mutation test below proves the list matters.
Security note: a pickle runs code when loaded. A checkpoint is local output of this program; never load one from
another source. The body hash detects truncation and corruption, not a forged file.

## 5. How the orchestrator requests suspension

Choice: a **flag file** the trainer polls, not a signal. A signal reaches the process group (the orchestrator
signals groups: `terminate_group`, `stall_group`) and the default action of an unhandled one is to kill; a file is
inert unless read. The orchestrator creates `<results>/<cell>.suspend`; the trainer checks `os.path.exists` once
per iteration (one stat per 1.5 s or more).

Manifest budget key `thermal_critical_action`: `"flag"` (default, current behaviour) or `"suspend"`, with
`thermal_suspend_grace_seconds` (default 300). Only with `"suspend"` does the orchestrator pass
`--suspend-file` to the cell. On a critical sample while a cell runs: create the file, record the request, set the
cell's kill reason to `thermal_suspended`, hold launches and stop the queue (exit code 4, as for a thermal pause).
The runner, at the next boundary, writes the checkpoint, exits with code 75 (`EX_TEMPFAIL`). If the runner has not
exited when the grace expires, the orchestrator terminates the group (`terminate_group`), keeping the last
checkpoint, and classifies the attempt `thermal_terminated`.

## 6. Ledger record: a separate class

Classification strings in the ledger, `history` and the report: `completed`, `failed`, `stalled`, `refused`,
`blocked`, `interrupted` (user), and the two new ones, **`thermal_suspended`** (the cell wrote a checkpoint and
exited 75) and **`thermal_terminated`** (the grace expired, killed, last checkpoint kept). Both carry
`error` text naming the state read, and the attempt's `thermal` record already has samples and `max_state`.
Neither is a scientific stop (criterion met, stall rule, patience), stagnation, watchdog `stalled`, algorithmic
instability or `failed` infrastructure; a run that exits with another code while a suspend was pending is
`failed`. The retry policy ignores them (they are resumed, not retried, and do not use up the one retry). The
report counts them on their own line, not in the failed list.

## 7. Resume

On the next invocation the cell is pending; it passes the existing cooldown and the nominal-only thermal gate
(`gate_open`), so a resume never starts while the machine is hot. **Whenever an unfinished run folder of the cell holds
a checkpoint** (thermal stop, orchestrator crash, user interrupt or failure, under either critical action) the
orchestrator adds `--resume <that folder>`; a thermally stopped cell without a checkpoint is also resumed, to keep its
finished variants. If the runner refuses (changed flags, schema, settings, commit, damaged file) it prints
`resume refused: <reason>`; the cell is recorded `refused` with that reason, the other cells continue, and every rerun
tries the same folder again. A fresh folder is never started in its place; to start over, move the old folder away by
hand and pass `--allow-fresh-restart`. For each variant: a complete `runs/` folder is loaded; else its checkpoint is validated, the trainer is rebuilt,
its `__dict__` and the comparison fields are restored and `_train_steps` continues (an extension checkpoint goes
straight to the extension). With no checkpoint and no evidence of progress the variant starts
from scratch. With evidence (the `.started` marker written before iteration 1, saved `learning.json`, a `.damaged`
file, a recovery record) and no usable checkpoint, a REINFORCE or PPO variant is refused, before anything in the
folder is written. A from-scratch relaunch by the orchestrator needs `retry.<class>` (once per cell) or
`--allow-fresh-restart`, and writes a `fresh_restart` record to the ledger and the new folder. A lost checkpoint
(a `.saved` marker without its file) and a completed cell whose folder is gone need the flag; the flag never
overrides a thermal resume. With checkpointing on, a variant waiting for its extension is checkpointed so it
resumes. A registered resume is also checked against `config.json` (`manifest_sha256`, numerics), checkpoint or not.

The orchestrator does not add `--checkpoint-every`. Unless the cell's own flags ask for periodic checkpoints, one
exists only after a suspend, so after a crash there is usually nothing to resume from.

**One writer per folder.** The runner takes an exclusive `fcntl.flock` on `<run folder>/.run.lock` before writing and holds it until the run ends (`research/artifacts.py`, `lock_run_folder`). The lock path is one per resolved (`realpath`) folder and the file is never deleted or replaced. A second runner exits 77 writing nothing. A rerun while an orphan of a crashed orchestrator is alive finds the lock held before launching, starts nothing (with or without a checkpoint) and records the cell `busy`; a runner that exits 77 is `busy` too. `busy` is not a failure and is not retried. The kernel frees the lock when a process dies, so there is no pid check and no false refusal.\n\n`updates_per_iteration` rounds all run inside one `trainer.step()`, so a checkpoint never lands between rounds.

## 7b. Recovery, integrity and the numerical environment

- **Previous checkpoint.** Each write first keeps the latest as `<variant>.ckpt.prev` (hard link plus rename, so the
  latest exists at every instant), unless the latest is damaged.
- **No silent fallback.** A damaged latest, or a missing one beside a previous one, is refused. Only
  `--resume-from previous` (runner or orchestrator) uses the previous file; it appends to `<run>/recovery.jsonl`, moves
  a damaged latest to `.damaged`, and the orchestrator copies the record into the ledger entry. It acts only on
  variants whose latest is unusable.
- **No repeated rows.** Learning rows live in the snapshot, so a resume rewinds them to the checkpoint. The analysed
  files are written when a variant stage ends; folders an earlier attempt left for that stage move to
  `<run>/superseded/`. The text log `results/<cell>.log` is append-only and can repeat progress lines for iterations
  replayed after a kill.
- **Settings and manifest.** The header holds the settings hash and, for an orchestrated cell, the manifest's SHA-256
  (`HG_MANIFEST_SHA256`). Either differing refuses the resume.
- **Numerical environment.** `config.json` (`numerics`, with `earlier_numerics` after a resume) and the header record
  numpy, scipy and torch versions, the BLAS build, the requested thread variables, and the effective thread counts
  (`not observable` without threadpoolctl). The ledger holds the requested values and copies the effective ones. On a
  mismatch a direct run warns; a manifest-registered run refuses. No manifest compatibility rule exists.
- **Opponents.** PPO and REINFORCE store no opponent pool: opponents follow from the curriculum stage and the episode
  seed, both restored.

## 8. Acceptance test

`tests/test_checkpoint_resume.py`: a small PPO run with the `lessons` curriculum and a lesson patience, so it
promotes. Run A: uninterrupted for N iterations. Run B: stop at iteration k (several k, including one before a
promotion, the iteration of the promotion and after it), write the checkpoint, build a fresh trainer in the same
process, load, continue to N. Required: the learning rows equal as JSON text and `policy.genome().tobytes()`
equal, plus the value genome and Adam state. The rows' timing fields (`seconds`, `cumulative_seconds`,
`memory_mb`) are wall-clock measurements that differ between any two runs of identical code, so they are removed
from both sides before comparing; every other column is compared.

**Final outputs (follow-up).** PPO and REINFORCE, with one update per iteration and with two plus
`instrument = "mechanism"`, run to the end uninterrupted and suspended-then-resumed. Compared: `results.csv`,
`summary.json` (table, tournament, population tournament, learning rows), every saved run folder under `runs/` and
`runs_first_budget/` (champion, learning rows, verdict). Champion and other clock-free files are compared byte for
byte; JSON and CSV files after dropping `seconds`, `cumulative_seconds`, `memory_mb`, `train_seconds`, `finished_at`
and the elapsed-time stamp that opens each line of `events.txt`.
Plots, `results_table.tex` and `report.md` print those clocks and are not compared; `config.json` records the folder.
Weights, Adam state, generator, curriculum, learning-rate state and counters are the component tests above.
Scope limit: small arena, one suspension point in the final-output test.

## 9. What cannot be restored exactly, and the recovery protocol

1. Wall-clock fields (above): resumed, they continue from the saved elapsed time; they are not reproducible
   even without an interruption.
2. A **kill with no checkpoint** (power loss, SIGKILL, a grace expiry before the first checkpoint): the state since
   the last checkpoint is gone. Protocol: resume from the last checkpoint if any (periodic checkpoints,
   `--checkpoint-every N`, bound the loss to N iterations; the default 0 writes only on suspend), else restart
   from the start in a new run folder, by explicit decision (section 7). It is deterministic from the seed.
3. A **different worker count or machine**: results do not depend on workers (jobs are self-contained,
   `run_jobs`), but BLAS or numpy version differences can change floating-point results. The header records the numpy version and BLAS build, and a resume
   and the five thread variables, and a resume under different ones loads with a warning in the cell's log; such a run may not be byte-identical.
4. A run **resumed on changed code** (`code_hash` or `trainer_code_hash`; a new commit alone is not a change) is
   refused, registered or direct, unless the override flag is passed (its use is recorded); with the override it is a different experiment
   after the resume point and must be reported as such.
5. Checkpoint size is the in-memory history (each row keeps a genome copy): about 80 KB per iteration for the
   shipped networks, so a 5,000 iteration run writes roughly 400 MB per checkpoint. Hence suspend-only is the
   default and periodic checkpoints are opt-in.
6. The tournament and report phases are not checkpointed: they are short and rerun from the finished variants.
7. Variants other than PPO and REINFORCE (GA, NEAT, imitation) are not covered. As implemented, such a cell
   ignores the suspend flag file, so under `suspend` the orchestrator terminates it at the grace expiry
   (`thermal_terminated`, restart from its start). The checkpoint code skips any trainer that is not a
   `ReinforceTrainer`.
8. Wall-clock caps (`time_budget`, `extended_time_budget`): the first-budget cap continues from the saved elapsed
   seconds, the extension cap restarts in full on resume. A run that stops on a wall-clock cap is not deterministic
   to begin with.
