# `benchmark_tick.py`

**Source:** [experiments/benchmark_tick.py](../../experiments/benchmark_tick.py)
**Depends on:** [research/thermal.py](../research/thermal.md); [environment.py](../environment.md) when a tree has it
**Used by:** the simulator v2 performance gate; tests in [tests/test_benchmark_tick.py](../tests/test_benchmark_tick.md)

## Purpose

Simulator v2 must not slow the all-flags-off path by more than 2 percent (owner decision B-15). This script compares two checkouts ("trees"), for example main and a branch, and says whether the second is slower by 2 percent or more.

## Concepts you need

**Pairing.** Both trees play the same seeds in the same round, and each seed gives one ratio: B's seconds per tick over A's. Differences between games cancel out.

**Interleaving.** Round 1 starts tree A's process then B's, round 2 the other way round, so heat or a background job hits both.

**A/A run.** The same tree twice. The true ratio is 1, so what you see is the noise of the machine. Run it first.

**Upper bound.** The script resamples whole rounds with replacement 10,000 times. 95 percent of the resampled ratios lie below the upper bound. The gate passes only if that bound is below 1.02.

## Walkthrough

- `thermal_module()`: imports this checkout's `research/thermal.py` late, so a worker imports only its own tree's package.
- `cool_down(cooldown, sleep)`: waits the fixed cooldown (default 210 s), then, if the thermal state cannot be read and the cooldown was under 210 s, waits the rest of 210 s (`CONSERVATIVE_COOLDOWN_SECONDS`, the owner's policy of 2026-12-27, counted in `extra_thermal_wait_seconds`), then polls until the thermal state is below serious (at most 600 s).
- `worker(tree, seeds, size, players, max_days)`: runs in a child process; imports `hunger_games` from `tree`, checks it really came from there, and times one game per seed. Only settings every checkout has are used. The environment id is recorded if the tree has `environment.py`.
- `run_tree(...)`: starts the child process and reads its JSON line.
- `git_commit(tree)`: the tree's commit, or None.
- `git_dirty(tree)`: whether the tree has uncommitted or untracked files, or None outside git.
- `paired_ratio(a, b)`: geometric mean of the per-seed ratios and the one-sided 95 percent upper bound.
- `main(argv)`: options `--tree-a`, `--tree-b`, `--rounds` (20), `--games` (2), `--seed` (100), `--size`, `--players`, `--max-days`, `--cooldown` (210), `--out`, `--allow-dirty`. With the defaults the seeds are 100 to 139. The JSON report holds the ratio, the bound, `verdict`, `passed` (false on any tick mismatch; otherwise null under 20 rounds, or with a dirty tree and no `--allow-dirty`), each tree's dirty flag, the tick mismatches, each tree's path, commit and environment id, the raw samples, the thermal state at each round and the settings.

## Using it

```bash
python experiments/benchmark_tick.py --out aa.json                                              # A/A first
python experiments/benchmark_tick.py --tree-a /path/to/main --tree-b /path/to/branch --out ab.json
```

## Gotchas

- Measure on a quiet machine. If the A/A run fails or lands far from 1, the A/B result means nothing.
- A non-zero `tick_mismatches` means the trees did not play the same games, so the change is not only about speed; it is a FAIL.
- A tree with uncommitted changes, or outside git, gets no verdict unless `--allow-dirty` is given; the verdict line then says so.
- Seconds per tick times the game loop only. Building the game is recorded as `build_s` and is not part of the ratio.
- A/A and A/B measure the trees as they are on disk, so do not edit either during a run.
