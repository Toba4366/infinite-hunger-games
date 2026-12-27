# `test_checkpoint_resume.py`

Source: `tests/test_checkpoint_resume.py`. Covers `hunger_games/training/checkpoint.py`, the checkpoint code in
`hunger_games/research/comparison.py`, and the suspend path in `experiments/orchestrate.py` (TD-080).

## What it checks

- `test_resume_is_byte_identical_to_an_uninterrupted_run` (k = 1, 2, 3, 5, 6): an 8-iteration PPO run on a
  three-lesson curriculum that promotes by patience at iterations 3 and 6, grows its network on promotion and uses the
  lesson learning-rate schedule. It is stopped after k iterations, saved to a file, loaded into a new trainer and
  finished. Rows (without the three wall-clock columns), both genomes, both Adam states, the champion and the
  generator state must match the uninterrupted run byte for byte. The k values sit before, at and after both
  promotions.
- `test_each_state_component_equals_what_it_was_before_the_checkpoint` (nine groups: rng, optimiser, networks,
  curriculum, scheduler, counters, champion and validation, stagnation, rows and events) and
  `test_the_whole_attribute_dictionary_is_equal_after_a_resume`: after a resume past a promotion, every group (and the
  whole attribute dictionary) equals its value at the checkpoint, bit for bit, plus the scheduler's next rate.
  `test_no_other_random_source_exists_in_the_package` checks that no `random` or torch import exists.
- `test_dropping_any_component_is_caught` (one case per group): the mutation guard. Leaving a group out of the
  checkpoint must fail both the component comparison and the byte-identity of the finished run.
- `test_a_failed_write_leaves_the_previous_checkpoint_whole`: a crash at the rename leaves the old file valid and no
  temporary file.
- `test_damaged_files_are_refused_before_anything_is_loaded`: truncated, one flipped byte, not a checkpoint.
- `test_schema_settings_and_code_mismatches_are_refused`: schema, settings hash and commit; the code override passes
  only the commit.
- `test_the_comparison_resumes_across_the_first_budget_and_the_extension` (k = 1 to 4): a suspend inside the first
  budget, at its last iteration and inside the extension, then a new `MethodComparison` finishes; rows, champion
  and extension length equal an uninterrupted comparison, and the checkpoint is deleted when the variant finishes.
- `test_critical_with_suspend_checkpoints_the_cell_and_resumes_it_only_when_nominal`: with a fake thermal reader and a
  fake runner, a critical sample gives class `thermal_suspended`, exit code 4, the ledger's `thermal.interruption`
  and a status line; a rerun under `serious` does not launch it; a rerun under `nominal` launches it with
  `--resume` and it completes.
- `test_the_default_action_still_only_flags_a_critical_state`: with the default `"flag"` the cell completes and gets
  no `--suspend-file`.

- Two updates per iteration: a suspend asked for during the first round waits for the iteration to end; the trainer
  and the comparison both resume byte-identically.
- The header records numpy and BLAS and a mismatch warns.
- A suspend ends as `thermal_suspended` (exit 75), `thermal_terminated` (grace expiry) or `failed` (other exit); the
  thermal classes are not retried.
- A checkpoint left by a crash is resumed under the default action; a refused resume is `refused` with its reason and
  starts no new folder.
- `suspend` without the gate or sampling is rejected by the loader.

- Locking: the real runner exits 77 and changes no file while another process holds the lock, and resumes after that
  process is SIGKILLed; symlink and relative paths meet the same lock; an orchestrator rerun beside a live holder
  records `busy` and starts nothing, with or without a checkpoint.
- A real run SIGKILLed mid-run resumes to the same rows with no iteration repeated.
- Four suspend and resume cycles match the uninterrupted run at every iteration (learner bytes and row), leaving one
  saved folder per stage.
- A damaged or missing latest is refused until `--resume-from previous`; a damaged latest never replaces a good
  previous; a registered run refuses another manifest or thread setting.

- No silent restart: a damaged checkpoint without a previous one is refused on every rerun; a `.damaged` file, a
  recovery record or saved rows without a checkpoint are refused.
- Checkpoint deletions are recorded; a registered resume is checked against `config.json` with no checkpoint; a live
  orphan is seen by its pid and arguments before it has locked.
- `instrument="mechanism"`: the Adam step count and previous direction are restored and the columns continue.
- Follow-up: `--resume-from previous` with nothing to recover from raises and changes no file; a started variant with
  no checkpoint is refused; results, summary, champion and saved runs match after a resume (PPO and REINFORCE, two
  updates and mechanism diagnostics included); docs and test edits leave the hashes alone, a trainer edit does not; a
  restart from scratch needs the retry field or the flag and is recorded in the ledger and the new folder.
- Review follow-up: a lost saved checkpoint is not retried by policy; the flag does not override a thermal resume; a
  completed cell whose folder was removed needs the flag; a replaced folder is never resumed; a direct resume on
  edited trainer code is refused, and the flag's use is recorded.
- A disk refusal after a thermal stop does not restart a folder with progress; a thermal resume never picks a
- The scientific cap stops at the same iteration with and without a suspend and resume (end of the first budget and in the extension), writes `capped` to `verdict.json`, and the 6G analysis reads it as scientific censoring.
- With the cap off the settings hash is the one from before the option existed.
- The cap is off by default, refused for a non-positive value or a method that counts no interactions, and a run folder recorded before the option existed still passes the resume flag comparison.
  replaced folder.

## Gotchas

The comparison tests train on a 40 by 40 arena for one day, so they take a few seconds each; the orchestrator tests
use real subprocesses and take a few seconds each.

## Thread check

The thread check of `--require-blas-threads`: a match starts, a mismatch or an unobservable count refuses before training, and without the flag the record is never read (6 cases).
