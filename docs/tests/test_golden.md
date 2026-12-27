# `test_golden.py`

**Source:** [tests/test_golden.py](../../tests/test_golden.py)
**Tests:** [../experiments/capture_golden.md](../experiments/capture_golden.md) (`capture_games`, `capture_ppo`, `network_captures`, `assemble`, `compare`, `smoke_rows`, `matrix_rows`, `NETWORK_RECORDS`, `SMOKE_RECORDS`) against `tests/golden/baseline.json`

## Purpose

The golden baseline is the project's definition of "the simulation did not change". These tests replay games and tiny trainings from it and demand every fingerprint equal: the terrain, the water and grass fields, every tribute's perception every tick, the learner's actions, rewards and masks, the eliminations, the winner and the placings, and for the trainers every game they played, their numbers and the policy or genome they ended with. A failure names the section, the field, the game's configuration, learner and seed (or the record's name), and both values, so the reader knows which game to replay by hand.

Two sizes. The ordinary run replays 40 games across the matrix, one PPO epoch on one worker and on two, a genetic run against the voting brain, an imitation epoch and the checkpoint round trip, in about 40 s, so it runs with the rest of the suite. The full matrix (149 games; PPO on one, four and six workers, two epochs and three epochs on four workers; the genetic trainer in both modes on one and two workers; NEAT; imitation; the checkpoint) runs only when `HG_GOLDEN_FULL=1` is set, which is what the release gate does.

## Concepts you need

**Exact equality.** Nothing here is compared with a tolerance by default. A float that moves in its last bit changes a hash, and the reward sums and training metrics are compared as exact floats. That is the point: a speed-up that reorders a sum is a change the gate must see, so the author can decide whether it is acceptable rather than have it pass unnoticed.

**Two sections.** The file keeps the games nobody learns in under `simulation` (exact on every platform) and everything a neural network touched, the learner rows and every trainer record, under `network` (exact on the capture machine, platform-dependent in principle). Every finding begins with its section, and the assertion message counts the findings per section. `HG_GOLDEN_NETWORK_TOLERANT=1` lets the network section's clear floats differ by one part in 1e9; the simulation section and every hash stay exact.

**Subset against the full file.** `compare` skips rows and records that only one side has, so the subset test lays its 40 rows and four records out with `assemble` and compares them against the full baseline without recapturing the rest.

**Running it.** `python -m pytest tests/test_golden.py -q` (39 s on the capture machine, an Apple M1); `HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q` (109 s, the full-matrix test itself 77 s).

## Walkthrough

### `_baseline()`, `_assert_same(baseline, fresh)`, `_assert_same_but_workers(baseline, group, reference, record)`, `_section_of(row)`

The file read fresh for each test; the comparison (`compare` on the JSON round trip of the fresh capture, every finding in the assertion message with the per-section counts); the check that a record captured on several workers equals the baseline's one-worker reference once its `workers` field is set aside; and the rule that decides a row's section (learner `none` is simulation, anything else network).

### `test_baseline_file_is_small_and_describes_its_matrix()`

The file is under 2 MB; it has the `header`, `simulation` and `network` sections; the header names its commit, date, platform and the Python and numpy versions; the header's matrix and subset are the script's `matrix_rows()` and `smoke_rows()` and every row is stored in its section; the random policy's and the champions' genome digests in the header equal what the script builds now (so a changed champion file or initializer is caught before any game is played); the header's `network_records` equals the script's `NETWORK_RECORDS`, every record it lists is stored and nothing else is, and the smoke records are a subset of them.

### `test_checkpoint_record_shows_the_restored_champion_plays_the_live_games()`

Reads the stored checkpoint record and checks `match` is true and that the restored genome and action digests equal the live ones. No game is played; the record itself is replayed by the subset test.

### `test_golden_subset_replays_bit_for_bit()`

`smoke_rows()` (between 30 and 50 rows) and `network_captures(full=False)` recaptured, laid out with `assemble` and compared; then one PPO epoch on two workers compared against the stored `workers_1`, so a worker process that plays a different game from the main process fails here.

### `test_every_simulation_game_records_its_final_generator_state()`

Every stored game has a 64-character `rng_final`, the five new brain and mode configurations are in the matrix, and the REINFORCE record exists.

### `test_games_with_every_v2_flag_explicitly_off_replay_the_baseline(monkeypatch)`

Mode two of the simulator v2 exit gate. `row_config` is wrapped so every config carries an explicit all-off `ExtensionConfig`; the simulation-section smoke rows are replayed and compared with the baseline, `rng_final` included.

### `test_golden_full_matrix_replays_bit_for_bit()`

Skipped unless `HG_GOLDEN_FULL=1`. Every row of the matrix and `network_captures(full=True)` compared against the file; then the four-worker and six-worker PPO records against `workers_1`, and the two-worker genetic records against their one-worker references, in both the voting and the self-play mode.

### `test_compare_names_the_section_the_field_the_game_and_both_values()`

Two hand-made captures that differ in one winner (simulation), one learner action (a network game row) and one genome digest (a PPO record) produce exactly three lines, each beginning with its section and naming the row key or record, the field path (list index included) and both values; equal captures produce none. No games are played.

### `test_tolerant_mode_accepts_network_float_jitter_and_rejects_everything_else(monkeypatch)`

A network float moved by one part in 1e10 passes with `tolerant=True` and fails with `tolerant=False`; the default follows `HG_GOLDEN_NETWORK_TOLERANT` (unset is strict, `1` is tolerant); a changed simulation winner, a changed network hash and a float moved by one part in 1e8 all fail in tolerant mode. No games are played.

## How to use it / experiment

- To see a failure, change one action in `tests/golden/baseline.json` under any `actions_head` and run the subset: the message names that row's section and index.
- To add a configuration to the matrix, add it to `MATRIX` and `row_config` in the script; to add a trainer record, write its `capture_*` function, name it in `NETWORK_RECORDS` and place it in `network_captures`. Recapture with `--date`, diff the old file against the new one entry by entry, and say in the changelog why the file changed.

## Gotchas

- **A legitimate change to the simulation fails this test by design.** Recapture with `capture_golden.py --date <today>` and record in the changelog which fields moved; never edit the file by hand to make a test pass.
- **Machine numerics.** The simulation rows are integer and small-float work and have reproduced exactly on the capture machine; the network section involves matrix products whose last bits can depend on the BLAS build. A mismatch confined to `network.` on a different machine should be read with that in mind, and `HG_GOLDEN_NETWORK_TOLERANT=1` shows whether the clear floats agree to nine digits; the hashes cannot be relaxed.
- **Worker processes spawn on macOS**, so the test module must stay importable without side effects; the games are played inside the test functions.
- **The checkpoint test writes a run folder** (plots included) into a temporary directory and deletes it; it needs a writable temp directory and about five seconds.
