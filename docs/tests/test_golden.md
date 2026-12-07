# `test_golden.py`

**Source:** [tests/test_golden.py](../../tests/test_golden.py)
**Tests:** [../experiments/capture_golden.md](../experiments/capture_golden.md) (`capture_games`, `capture_ppo`, `ppo_captures`, `compare`, `smoke_rows`, `matrix_rows`) against `tests/golden/baseline.json`

## Purpose

The golden baseline is the project's definition of "the simulation did not change". These tests replay games from it and demand every fingerprint equal: the terrain, the water and grass fields, every tribute's perception every tick, the learner's actions, rewards and masks, the eliminations, the winner and the placings, and for PPO the collected episodes, the epoch's numbers and the policy after the update. A failure names the field, the game's configuration, learner and seed, and both values, so the reader knows which game to replay by hand.

Two sizes. The ordinary run replays 24 games across the matrix and one PPO epoch on one worker and on two, in about a minute, so it runs with the rest of the suite. The full matrix (117 games, PPO on one and four workers, two epochs) runs only when `HG_GOLDEN_FULL=1` is set, which is what the release gate does.

## Concepts you need

**Exact equality.** Nothing here is compared with a tolerance. A float that moves in its last bit changes a hash, and the reward sums and PPO metrics are compared as exact floats. That is the point: a speed-up that reorders a sum is a change the gate must see, so the author can decide whether it is acceptable rather than have it pass unnoticed.

**Subset against the full file.** `compare` skips rows that only one side has, so the subset test compares its 24 rows against the full baseline without recapturing the rest.

**Running it.** `python -m pytest tests/test_golden.py -q` (39 s on the capture machine, an Apple M1); `HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q` (145 s, the full-matrix test itself 96 s).

## Walkthrough

### `_baseline()`, `_assert_same(baseline, fresh)`

The file read fresh for each test, and the comparison: `compare` on the JSON round trip of the fresh capture, with every finding in the assertion message.

### `test_baseline_file_is_small_and_describes_its_matrix()`

The file is under 2 MB; it has the `header`, `games` and `ppo` sections; the header's matrix is the script's `matrix_rows()` and every row has a game; the random policy's and the champions' genome digests in the header equal what the script builds now (so a changed champion file or initializer is caught before any game is played); the three PPO records are present.

### `test_golden_subset_replays_bit_for_bit()`

`smoke_rows()` (between 20 and 30 rows) recaptured and compared; then one PPO epoch on one worker compared against the stored `workers_1`; then the same epoch on two workers compared against the same record with its `workers` field set to 1, so a worker process that plays a different game from the main process fails here.

### `test_golden_full_matrix_replays_bit_for_bit()`

Skipped unless `HG_GOLDEN_FULL=1`. Every row of the matrix and `ppo_captures(full=True)` compared against the file, and the four-worker record compared against the one-worker record.

### `test_compare_names_the_field_the_game_and_both_values()`

Two hand-made captures that differ in one learner action, one winner and one genome digest produce exactly three lines, each naming the row key, the field path (list index included) and both values; equal captures produce none. No games are played.

## How to use it / experiment

- To see a failure, change one action in `tests/golden/baseline.json` under any `actions_head` and run the subset: the message names that row and index.
- To add a configuration to the matrix, add it to `MATRIX` and `row_config` in the script, recapture with `--date`, and say in the changelog why the file changed.

## Gotchas

- **A legitimate change to the simulation fails this test by design.** Recapture with `capture_golden.py --date <today>` and record in the changelog which fields moved; never edit the file by hand to make a test pass.
- **Machine numerics.** The game fingerprints are integer and float work on small arrays and have reproduced exactly on the capture machine; the PPO metrics and genome digests involve matrix products whose last bits can depend on the BLAS build. A mismatch confined to `ppo[...]` on a different machine should be read with that in mind.
- **Worker processes spawn on macOS**, so the test module must stay importable without side effects; the games are played inside the test functions.
