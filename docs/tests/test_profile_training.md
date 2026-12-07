# `test_profile_training.py`

**Source:** [tests/test_profile_training.py](../../tests/test_profile_training.py)
**Tests:** [../experiments/profile_training.md](../experiments/profile_training.md) (the whole script, through its `--quick` command line)

## Purpose

The benchmark instrument has to work on the release tree and on the baseline tree, with worker processes, and write files other people read. This test runs it the way a person does, as a subprocess with `--quick`, and checks that it finishes inside a minute, writes `profile.csv` with every expected column and `profile.md` with its sections, counted the environment steps exactly rather than estimating them, and timed the pool start-up once.

## Concepts you need

**Why a subprocess.** The script spawns worker processes, which re-import the script as `__mp_main__`; that only works when the script is the process's main module. Importing it into pytest's process would also install its `Game.step` wrapper for every later test. `subprocess.run([sys.executable, script, "--quick", "--out", tmp_path], cwd=ROOT, env=...)` with `PYTHONPATH` set to the repo root and `MPLBACKEND=Agg` avoids both.

**The quick shape.** 16 games on 2 workers, 1 rep, 2 iterations, 6 validation games: 44 default-arena games plus two pool spawns. About 37 seconds on the author's laptop; the test's own bound and the subprocess timeout are 60.

**Running it.** `python -m pytest tests/test_profile_training.py -q`. Under a minute, nearly all of it the profile run itself.

## Walkthrough

### `COLUMNS`

The 21 column names of `profile.csv` in order: the cell (`games`, `workers`, `rep`, `iteration`, `phase`), the pool (`pool_init_s`, `pool_timer`), the phases (`rollout_s`, `validation_s`, `update_s`, `total_s`), throughput (`games_per_s`, `env_steps`, `env_steps_per_s`, `steps_method`), resources (`peak_rss_mb`, `cpu_util`) and the machine (`machine`, `cpus`, `python`, `numpy`).

### `test_quick_profile_writes_csv_and_md_in_under_a_minute(tmp_path)`

Runs the script and asserts: exit code 0 (with stderr in the failure message), wall time under 60 s, the last stdout line starting `profile: 16 games x 2 workers`. Reads `profile.csv`: exactly `COLUMNS`, two rows, phases `["cold", "warm"]`, every row at 16 games and 2 workers, `rollout_s + validation_s + update_s <= total_s`, positive `games_per_s` and `env_steps`, `steps_method` equal to `ticks x alive tributes` on both rows, `pool_init_s` positive on the cold row and 0 on the warm one. Reads `profile.md` and checks for the `## Warm iterations`, `## Cold iterations` and `## Pool start-up` headings.

## Gotchas

- **It is a timing test on a shared machine.** A laptop running another training job alongside the suite can push the quick run past 60 seconds; the failure is then the machine, not the code. Run the file alone to confirm.
- **`steps_method` is asserted exact.** A change to how `_collect` dispatches episodes (a new job function name, say) makes the script fall back to the `ticks x players (estimate)` method and this assertion fails on purpose: the instrument would be estimating where it used to count, and the script needs updating to follow the new name.
- **The column list is asserted in full and in order**, so adding a column to the script means adding it here and to the docs table.
