# `profile_training.py`

**Source:** [experiments/profile_training.py](../../experiments/profile_training.py)
**Depends on:** `argparse`, `cProfile`, `os`, `platform`, `pstats`, `resource`, `sys`, `time`, `concurrent.futures`, `pathlib` (standard library); `numpy`, `pandas`; [../config.md](../config.md) (`SimulationConfig`); [../game.md](../game.md) (`Game`, whose `step` it wraps); [../training/common.md](../training/common.md) (looked at for a `run_jobs` pool helper, used when present); [../training/reinforce.md](../training/reinforce.md) (`play_rl_episode`, and `_run_episode_job`, which it swaps for a counting job); [../training/ppo.md](../training/ppo.md) (`PPOConfig`, `PPOTrainer`)
**Used by:** nobody imports it. It is run from the command line; `tests/test_profile_training.py` runs it with `--quick`.

## Purpose

The project's benchmark instrument. Release 0.12.0 is about making training faster and learning more efficient, and every claim of that kind needs the same measurement on both sides: the code before, the code after, the same machine, the same cells, repeated. This script is that measurement. It builds a `PPOTrainer` on the default arena, runs a few iterations per cell of (games per epoch x worker processes), and records per iteration how long the rollout, the validation and the update took, how many games and environment steps that is per second, how much memory the parent reached and how many CPUs were actually busy. It writes a raw table and a summary page, and prints one line.

It also says where the time goes. With `--breakdown` it runs one more iteration in-process, under Python's own profiler, and splits the simulation's seconds into arena construction, perception, the opponents' decisions, the learner's inference, the update and the rest of a tick. In the 0.12.0 release benchmark on the author's Apple M1 laptop (16 games, one worker, one iteration under cProfile) the update was 0.3 percent of the profiled iteration and the opponents' voting brains 43 percent; that is why 0.12.0 treats PPO's new options as learning levers rather than speed-ups.

The script imports only what exists on the baseline code (the tree at the start of the release), and detects the release's pool helper with `hasattr`, so the one command runs on both trees.

## Concepts you need

**An iteration.** One call of `PPOTrainer.step_epoch`: collect `games` training games (the rollout), run the PPO update on them, play `validation_games` greedy games on fixed seeds, record. The trainer's own defaults apply, `record_showcase` included, so the measurement is of the training path as the experiments run it.

**A cell.** One pair of `(games, workers)`. The default grid is 16, 32, 64 and 128 games against 1, 2, 4 and 6 workers, sixteen cells. A cell is run `--reps` times, each with a fresh trainer, and each rep runs `--iterations` iterations.

**Cold and warm.** The first iteration of a rep is "cold": the worker pool spawns for the first time, the operating system's file cache fills, memory is first allocated. Every later iteration is "warm". The two are reported apart, because a long run lives in the warm regime while a test or a dashboard click lives in the cold one.

**Environment steps.** One living tribute deciding and acting on one tick. A game of 24 tributes over 576 ticks is at most 13,824 steps, far fewer once the field thins. The script counts them exactly: it replaces `Game.step` at import with a wrapper that adds the number of living tributes before each tick, and replaces the trainer's episode job with one that resets the count, plays the episode and returns the count with the experience. Both replacements are made at module level, so a worker process (which re-imports the script under the `spawn` start method) counts its own games and the parent reads the totals out of the results. When a result comes back without the count (a training tree whose collection no longer routes through `_run_episode_job`), the row falls back to `ticks_per_game x num_players` for that game and the `steps_method` column says `ticks x players (estimate)` instead of `ticks x alive tributes`.

**Pool start-up.** With more than one worker, episode collection runs in a process pool. On macOS a new process re-imports the package, which costs seconds. The script times that once per rep, before the cold iteration: the first call of the release's `run_jobs` helper when `training/common.py` has one, otherwise a fresh `ProcessPoolExecutor` running one no-op per worker and shutting down, which is what every `_collect` call pays on the baseline tree. The `pool_timer` column says which was timed.

**CPU utilisation.** `os.times()` gives the CPU seconds of the parent and of its finished children. The difference over an iteration, divided by the wall-clock seconds, is how many cores were busy on average: 1.0 is one core flat out, 2.0 two. Children's time only lands when they are reaped, so a pool that outlives the iteration (a persistent pool) reports its CPU late; the column is exact on the baseline tree, where every pool is shut down inside `_collect`.

**Peak RSS.** `resource.getrusage(RUSAGE_SELF).ru_maxrss`, the most resident memory the parent has had so far. It only ever rises, so later rows of a run carry the maximum of everything before them. macOS reports bytes and Linux kilobytes; the script converts both to MB.

**cProfile categories.** `cProfile` records, for every function, its cumulative time: the seconds spent inside it and everything it called. The breakdown reads the profiler's table and sums the cumulative time of five named functions: `Arena.__init__` (arena construction), `Player.perceive` (perception), `VotingBrain.decide` in `brain/voting.py` (opponent decisions), `NeuralBrain.decide` in `brain/neural.py` (learner inference, which includes its `forward`), and `PPOTrainer._update` (update). "Other simulation" is `Game.step`'s cumulative time less perception, opponent decisions and learner inference, which all happen inside a tick; arena construction and the update do not, so they are not subtracted. "Iteration total" is the profiler's total, so each category can be read as a share. The profiler slows the run down (the breakdown iteration took about twice as long as an unprofiled one), so the shares are the figure to trust, not the seconds.

## Walkthrough

### Module level: `_ENV_STEPS`, `_ORIGINAL_STEP`, `_counting_step(self)`, `Game.step = _counting_step`

`_ENV_STEPS` is a one-element list holding this process's count. `_counting_step` adds `len(self.alive_players)` when the game is not over, then calls the original `Game.step`. The assignment installs it at import, in the parent and in every spawned worker alike.

### `_counting_job(args)`

The replacement for `reinforce._run_episode_job`: zero the count, `play_rl_episode(*args)`, store the count in the result under `"env_steps"`, return it. The `__main__` block assigns it to `reinforce._run_episode_job` before `main` runs; `_collect` looks that name up at call time, and the pool pickles the function by name, so workers resolve it to this script's copy.

### `_noop_job(_args)` and `pool_startup_seconds(workers)`

`_noop_job` does nothing. `pool_startup_seconds` returns `(0.0, "none")` for one worker. Otherwise it starts a clock and, when `common.run_jobs` exists, calls it with one no-op per worker and returns `(seconds, "run_jobs")`; the helper's signature is assumed to be `(function, jobs, workers)`, and a `TypeError` falls through to the executor timing (a `shortcut:` comment marks this). The executor timing spawns a `ProcessPoolExecutor` of `workers`, maps the no-op over `range(workers)` and shuts it down, returning `(seconds, "executor")`.

### `instrument(trainer)`

Replaces `trainer._collect` and `trainer._update` with timed versions and returns the dictionary they fill: `rollout_s`, `validation_s`, `update_s`, `env_steps` and a `counted` flag. The collect wrapper buckets its seconds by the `greedy` argument (`step_epoch` passes `greedy=False` for the rollout and `greedy=True` for validation) and sums `env_steps` out of the results, falling back to `ticks_per_game x num_players` and clearing `counted` for a result without the count. The update wrapper only times.

### `peak_rss_mb()`

`ru_maxrss` scaled to MB by platform.

### `profile_cell(games, workers, iterations, validation_games, seed, rep)`

Builds `PPOTrainer(SimulationConfig(seed=seed), PPOConfig(episodes_per_epoch=games, workers=workers, validation_games=validation_games, seed=seed))`, instruments it, times the pool start-up, then for each iteration: zeroes the phase totals, reads `os.times()` and the clock, calls `step_epoch()`, reads them again, and appends one row. The row's columns:

| Column | Meaning |
| --- | --- |
| `games`, `workers`, `rep`, `iteration` | The cell, the repeat (0 first) and the iteration within it (0 first) |
| `phase` | `cold` for iteration 0, `warm` otherwise |
| `pool_init_s`, `pool_timer` | The pool start-up seconds, on the cold row only (0 elsewhere), and which pool was timed: `run_jobs`, `executor` or `none` |
| `rollout_s`, `validation_s`, `update_s` | Seconds inside `_collect(greedy=False)`, `_collect(greedy=True)` and `_update` |
| `total_s` | Wall-clock seconds of `step_epoch` (the phases plus the record, the telemetry merge and the champion check) |
| `games_per_s` | `(games + validation_games) / total_s` |
| `env_steps`, `env_steps_per_s`, `steps_method` | Tribute-ticks this iteration, per second, and how they were counted |
| `peak_rss_mb` | The parent's peak resident memory so far |
| `cpu_util` | Busy CPU seconds of the parent and reaped children over wall seconds |
| `machine`, `cpus`, `python`, `numpy` | `platform.machine()`, `os.cpu_count()`, the interpreter and numpy versions |

### `CATEGORIES`, `cumulative_seconds(stats, filename, function)` and `breakdown(games, validation_games, seed)`

`CATEGORIES` maps each category name to the `(source file, function name)` it is charged to. `cumulative_seconds` sums the fourth field (cumulative time) of every entry of `pstats.Stats.stats` whose file basename and function name match. `breakdown` builds a fresh one-worker trainer, runs `step_epoch` between `profiler.enable()` and `profiler.disable()`, and returns the category seconds plus `other simulation` and `iteration total` as described above.

### `summarise(frame)`, `markdown_table(table)` and `write_report(frame, breakdowns, out, args)`

`summarise` groups the rows by cell and gives, per cell, the row count `n`, the median of `total_s`, `rollout_s`, `validation_s`, `update_s`, `games_per_s`, `env_steps_per_s` and `cpu_util`, each with a `_range` column of `min-max` as text, and the maximum `peak_rss_mb`. `markdown_table` renders a frame as a Markdown table to three significant figures. `write_report` creates the folder, writes `profile.csv` (every row) and `profile.md` (the machine line, the methodology sentence, the warm table, the cold table, the pool start-up table and one breakdown table per `games` value when asked), and returns the summary line: the largest cell's warm medians (cold when there was only one iteration), the run's peak RSS and the folder.

### `main()`

The flags, the quick shape, the loops over `games`, `workers` and `rep` with a progress line after each rep, the optional breakdowns, the report, the printed line.

| Flag | Default | Meaning |
| --- | --- | --- |
| `--games` | `16 32 64 128` | Games per epoch, one value per cell column |
| `--workers` | `1 2 4 6` | Worker processes, one value per cell row |
| `--reps` | `3` | Repeats of every cell, each with a fresh trainer |
| `--iterations` | `3` | Iterations per rep; the first is reported as cold |
| `--validation-games` | `6` | Greedy validation games per iteration |
| `--seed` | `16` | The arena's and the trainer's seed |
| `--out` | required | Folder for `profile.csv` and `profile.md` |
| `--breakdown` | off | Add the in-process cProfile split, one per `--games` value, at one worker |
| `--quick` | off | 16 games, 2 workers, 1 rep, 2 iterations; what the test runs |

## How to use it / experiment

**Methodology.** The numbers are only as good as the conditions they were taken under.

1. **Run alone on the machine.** Close the dashboard, the browser and any other training run; a second process sharing the cores shows up as slower games and lower `cpu_util`, not as an error.
2. **Repeat.** Three reps is the minimum for a median to mean anything; the `_range` columns show the spread, and a cell whose range is wide was disturbed and should be rerun.
3. **Report medians with their min-max**, never a single iteration, and say the machine, the cell and whether the figure is warm or cold.
4. **Compare like with like.** Before-and-after comparisons use the same grid, the same `--seed`, the same `--validation-games`, the same machine on the same day; the baseline tree is run with the same command.
5. **Warm for throughput, cold for latency.** A long experiment's cost is the warm row times its iterations; a dashboard click or a test feels the cold row and the pool start-up.
6. **Shares, not seconds, from the breakdown.** The profiler slows everything, unevenly; use its table to say where the time goes, and the unprofiled rows to say how much time there is.

**The release comparison.**

```bash
python experiments/profile_training.py --out results/profile_before      # on the baseline tree
python experiments/profile_training.py --out results/profile_after       # on the release tree
python experiments/profile_training.py --games 32 --workers 1 --reps 1 --iterations 2 --breakdown --out results/profile_breakdown
```

**A smoke run.**

```bash
python experiments/profile_training.py --quick --out /tmp/profile
```

On an 8-core arm64 laptop, Python 3.11.4, numpy 1.26.4: `profile: 16 games x 2 workers, warm median 16.7 s/iteration, 1.32 games/s, 6073 env steps/s, cpu 1.39, peak RSS 110 MB`, with the cold iteration at 23.1 s and the two-worker pool taking 5.35 s to start. That was one rep of one cell on the pre-release code, so it is the shape of the numbers, not the numbers. The release benchmark's breakdown on the same laptop (16 games, one worker, one iteration under cProfile, the full grid and its method in `CHANGELOG.md` under 0.12.0) charged the 0.12.0 code 2.2 percent of the profiled iteration to arena construction, 34.4 percent to perception, 43.3 percent to the opponents' decisions, 0.6 percent to learner inference, 0.3 percent to the update and 16.9 percent to the rest of the tick (12.3 s profiled); the 0.11.1 code in the same run: 22.8, 29.1, 29.5, 0.3, 0.5 and 11.5 percent of 19.8 s.

## Gotchas

- **Workers re-import this file.** Under `spawn`, every worker runs the module-level code, which is how the step counter and the `Game.step` wrapper reach them; it is also why `main()` sits behind `if __name__ == "__main__"`. Importing the script from another module installs the `Game.step` wrapper in that process too; nothing else in the project does so.
- **The counting swap is by name.** `_collect` resolves `_run_episode_job` from `reinforce`'s globals at call time, so assigning `reinforce._run_episode_job` in the parent is enough. A training tree that collects episodes through a different function name gets the `ticks x players (estimate)` fallback; the `steps_method` column says so, and the test asserts the exact method on the current tree.
- **`cpu_util` lags a persistent pool.** `os.times()` counts a child's CPU only once it has been reaped. On the baseline tree every `_collect` shuts its pool down, so the column is complete per iteration; with a pool that lives across iterations, its CPU appears when it finally exits.
- **`peak_rss_mb` never falls.** It is the parent's high-water mark, so a small cell measured after a large one inherits the large one's peak. Run cells in increasing size (the default order) or read the first cell's rows.
- **`pool_init_s` sits on the cold row** and is not part of `total_s`: on the baseline tree the cold and warm iterations each pay their own pool spawns inside `rollout_s` and `validation_s` (one pool per `_collect`), and the separate figure says what one spawn costs.
- **`--quick` is still a real measurement**: 22 default-arena games per iteration on two workers, about 40 seconds on the author's laptop. The test allows 60.
- **The `run_jobs` call is a guess** at the helper's signature, `(function, jobs, workers)`, kept behind `try/except TypeError` with a fallback to the executor timing. When the helper lands, replace the guess with the real call and drop the fallback.
- **One trainer per rep, in one process.** Reps share the parent's memory allocator and file cache, so rep 1's cold iteration is colder than rep 2's. The script does not restart Python between reps; a fully cold measurement is a fresh command.
