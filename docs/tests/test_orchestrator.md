# `test_orchestrator.py`

**Source:** [tests/test_orchestrator.py](../../tests/test_orchestrator.py)
**Tests:** [../research/manifest.md](../research/manifest.md) (`load_manifest`, `merge`, `order_cells`, `estimate_hours`, `file_sha256`) and [../experiments/orchestrate.md](../experiments/orchestrate.md) (`main`, the queue, the watchdog, the ledger, the report, the confirmatory check)

## Purpose

The orchestrator will be trusted with three-day experiments, so its paths are exercised here in a few seconds with a fake runner: a twenty-line Python script, written to the test's temporary folder and passed through `--runner`, that reads `--name` and `--results`, makes a run folder the way `make_run_dir` does, and then behaves by its name. `ok_*` sleeps 0.3 seconds and writes `results.csv` and `summary.json`; `flaky_*` starts a `sleep 60` child and raises on its first attempt (a marker file remembers) and succeeds on the second; `stall_*` starts a `sleep 60` child in its process group and sleeps, silent, past any watchdog; `chatty_*` prints a line every 0.2 seconds for three seconds and then completes; `refuse_*` prints the runner's disk-refusal message and exits 1 on its first attempt and raises `RuntimeError: boom` on its second. Every queue manifest here sets `cooldown_seconds: 0` and `thermal_gate: false`, so the shipped 210-second cooldown and the real thermal reader stay out of these tests (the thermal behaviour is in [test_thermal.md](test_thermal.md)). The whole file runs in about fifteen seconds, five of them the stall kill's stack-dump wait.

The other half of the file checks the manifest format against the one thing it must not lose: experiment 5b's launcher.

## Walkthrough

### `test_loader_expands_groups_by_seeds_and_inherits_with_overrides(tmp_path)`

A control and a treatment at seeds 1 and 2 give four cells, the control's first because the treatment depends on the group. The control's argument list is checked word for word in the loader's fixed order. The treatment shows every merge rule: `episodes_per_epoch` overridden to 64 while `entropy_bonus` is kept, `warm_set: null` dropping the warm side, `--pairs` appended after the base flags. Roles, estimates, the group dependency expanded to both control cells, the budget defaults (including `progress_timeout` 900 and the thermal defaults, cooldown 210 s), the status, the retry defaults and the cost model (10 iterations at 4.41 s) are checked.

### `test_loader_rejects_unknown_keys_cycles_missing_seeds_and_settings_a_method_lacks(tmp_path)`

Ten refusals, each by editing the shared manifest text: an unknown top-level key, a misspelt `seedz` in a group, a cycle (the control depending on the treatment that depends on it), a manifest with no seeds, a cold setting PPO does not have, a `reinforce.`-prefixed setting when only PPO runs, a group renamed `control_s1` (whose cells `control_s1_s1` would share the folder pattern of the control's `control_s1`), a status outside the vocabulary, a `progress_timeout` of -5, and an `after_cell` hook with a `{bogus}` placeholder (ten refusals in all).

### `test_experiment5b_manifest_expands_to_the_launchers_nineteen_commands()`

Reuses `_invocations` from `test_runner_flags.py` to read `run_experiment5b.sh` with its variables substituted, then expands the launcher's two loop variables itself (`$seed` over 16, 19, 20, 21 and `${rate}` over 0.55, 0.60, 0.67, 0.73, 0.80, the script's defaults) into nineteen commands keyed by `--name`. Each command is reduced to its sorted (flag, value) pairs, so flag order does not matter, and the manifest's nineteen cells must equal them pair for pair.

### `test_every_shipped_manifest_loads(path)`

Parametrised over `experiments/manifests/*.yaml`: each loads, which runs every check including the settings check the launcher lint test makes.

### `test_dry_run_of_the_pilot_prints_four_cells_under_two_hours(tmp_path, capsys)`

`--dry-run` on `exp6_pilot.yaml` prints the four arms (`control`, `klmonitor`, `cosine`, `lesson`) with their commands (the levers reach the cold side as `--cold-set target_kl=10.0`, `--cold-set lr_schedule=cosine --cold-set lr_min=1e-4 --cold-set lr_horizon=300`) and a total between 0 and 2.0 hours (the manifest's own estimate: 0.40 h an arm, 1.6 h in all). With `--seconds-per-iteration 4.41`, the default-field cost model over the arms' 300 iterations each, the total is about 1.5 hours and still fits the budget; at `7`, a loaded machine's per-iteration time, the four arms are about 2.3 hours and the budget refuses them with `SystemExit`. `--max-concurrent 0` is refused rather than read as the manifest's value. No ledger is written by a dry run.

### `test_queue_completes_retries_stalls_blocks_and_resumes(tmp_path, capsys)`

Four cells at concurrency 2 with a watchdog of 0.0003 hours (about one second), `retry: {failed: true, stalled: false}`: `ok` completes in one attempt; `flaky` fails once with `RuntimeError: boom` as the recorded error and completes on its second attempt; `stall` is terminated and classed `stalled` after one attempt; `after_stall`, which depends on it, is `blocked`. The exit code is 1. The stalled fake's process group, and the group of the flaky cell's first attempt (its pid is in the attempt's `history` entry; its `sleep 60` child outlived the crash), are then probed with signal 0 and must be gone (either `ESRCH` or, for a group of zombies on macOS, `EPERM`). The `ok` entry carries a commit, a CPU count and the checksums of both result files; the log and the status report exist and the report counts two of four done. A second invocation with `--skip stall` prints `skip ok_s0: complete` and `skip flaky_s0: complete` and leaves both cells' attempts unchanged; `--status` prints the table without running anything. The whole test is bounded at 30 seconds and runs in about four.

### `test_progress_watchdog_kills_a_silent_cell_and_spares_a_chatty_one(tmp_path, monkeypatch)`

Two cells at concurrency 2 with `progress_timeout: 1` and no `max_hours_per_cell`; `PROGRESS_POLL_SECONDS` is patched from 60 to 0.2 so the silence check runs five times a second. The silent `stall` cell is classed `stalled` after one attempt with the error `no log output for 1 s` (the silence reason, not the wall-clock one), and its process group is gone. The fake has no SIGUSR1 handler, so the signal itself ends it; the orchestrator then waits its five seconds and terminates the group anyway, which is why the test takes about seven seconds. The `chatty` cell, which wrote fifteen lines over three times the timeout, completes with all fifteen in its log. The ledger's budget records `progress_timeout` 1, the run overran the manifest's `max_hours` of 0.0001 (0.36 s), and the status report ends with the `**Warning**: hours used` line.

### `test_an_attempt_is_classified_from_its_own_log_text_only(tmp_path)`

One `refuse` cell. The first invocation sees the runner's `free on the disk holding` message, classifies the attempt `refused` and stops with exit code 3. The second invocation reruns the cell, whose attempt now raises after a few lines; the old refusal is still in the log, within the 4,000-byte tail window, but above this attempt's offset, so the attempt is `failed` with `boom` in its error and the exit code is 1. Before the offset this attempt was misclassified `refused` (TD-065).

### `test_a_confirmatory_manifest_that_changed_after_its_ledger_is_refused(tmp_path)`

The same manifest as `confirmatory`, run on its `ok` cell only: the ledger records the file's sha256. Appending a comment to the file makes the next invocation refuse with a message naming `confirmatory`. The same edit on the file re-labelled `pilot` runs, and the ledger keeps the old digest under `manifest_changed_from`.

### `test_find_folder_needs_the_whole_remainder_to_be_a_stamp(tmp_path)`

With only `control_long_20250101_120000/` complete in a folder, `find_folder` for `control` returns `None` (so the cell is not complete) and for `control_long` returns that folder. This is the exactness the resume rule and the ledger rely on in a `results/` folder shared by every experiment.

### `test_hooks_run_once_the_lock_is_held_and_an_edited_pilot_records_its_new_config(tmp_path, capsys)`

A one-cell pilot manifest whose `after_cell` hook is a small script that exits 7 unless `{run}` arrived as exactly one argument naming a folder, and whose `after_manifest` hook is an `echo`. The results folder is `with space/results`, as the repository's own path has a space, so the test proves the hook values are shell-quoted. A lock file naming the test's own (live) pid makes the run refuse with `SystemExit`. The lock is then overwritten with `not a pid`, which counts as stale: the first run renames it to `one.lock.stale.<timestamp>` (exactly one such file, still holding `not a pid`), takes the lock over, completes the cell, leaves exactly two header lines in `one.analysis.log` (one hook each), records exit code 0 for both hooks and removes the lock. A second run skips the cell, prints `Estimated total 0.00 h to run` (a complete cell no longer counts against the budget) and adds no hook line. Then the manifest is edited to `iterations: 2` and the cell's folder removed: the third run reruns the cell, and the ledger's `config.iterations`, `args` and `command` all say 2 with `attempts` 2; the `after_cell` hook ran again (three lines) and the `after_manifest` hook did not.

### The `once_from_scratch` tests

`ONCE_RUNNER` is a fake cell whose n-th attempt does the n-th word of `FAKE_SCRIPT`. Each test also asks the 6G analysis script (`interruptions`, `cell_state`, `stop_category`) to read the ledger the orchestrator wrote.

- `test_once_policy_never_retries_a_finished_run`: completed, scientific cap and stall rule are one attempt each.
- `test_once_policy_retries_a_failure_once_from_scratch`: user interrupt, kill signal, hung process, orchestrator death, failure with and without a folder, each followed by a recorded retry.
- `test_once_policy_records_missing_after_the_retry_and_never_runs_it_again`: two failures, also under `--allow-fresh-restart`.
- `test_once_policy_thermal_stops_keep_the_retry_and_only_a_suspension_resumes`: suspend and resume; suspend, failure, retry; termination; failure, retry, suspend, resume (which the analysis accepts only for the retry's own folder).
- `test_once_policy_accepts_a_run_that_finished_after_its_orchestrator_died`: the ledger is repaired to `completed`.
- `test_a_death_while_starting_is_never_a_silent_restart`: the orchestrator dies inside `provenance` (nothing saved, nothing started) or `Popen` (attempt saved), on a first attempt and on a retry, under both policies.
- `test_once_policy_a_lost_suspension_checkpoint_needs_a_person`.
- `test_the_once_policy_is_validated` and `test_a_manifest_can_set_the_scientific_cap`: the loader.

## Gotchas

- The fake runner's `stall` cell leaves a `sleep 60` child; the test waits up to five seconds for the group to disappear. If a platform reparents and reaps more slowly than that, the probe would fail; macOS and Linux reap within milliseconds.
- `signal.signal` works in the main thread only. These tests call `orchestrate.main` directly in pytest's main thread; running them under a thread-based plugin would break the handler installation.
- The 5b test hard-codes the launcher's default seeds and rates. Changing `FRONTIER_SEEDS` or `BAR_RATES` in the script without changing the manifest fails the test, which is the point.

## Thread check

A runner's thread refusal is classified `refused` and stops the queue.

The enforced budget: below it both cells launch, past it the second is refused while the first finishes, unenforced it only warns, a retry is held back, and the 6F manifests do not enforce (5 cases). One more case: a dead attempt is charged from its log and the refusal reaches the status file.
