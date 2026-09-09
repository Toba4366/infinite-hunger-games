# `test_pick_discount.py`

**Source:** [tests/test_pick_discount.py](../../tests/test_pick_discount.py)
**Tests:** [../experiments/pick_discount.md](../experiments/pick_discount.md) (`horizon_table`, `pick`)

## Purpose

The reward brief's plan runs a discount sweep first, then runs every later sweep (the term ablations, the Pareto grid, the schedules) at whichever discount the horizon sweep favoured, unattended, from a shell script. `pick_discount.py` is the script that makes that choice: it reads every `horizon_g<discount>*` run folder under `results/`, and prints the discount with the best mean cold-learner tournament win rate. These tests check the folder-name parsing (which runs count, which are skipped) and the tie-breaking rule (prefer the shorter horizon) separately from each other.

## Concepts you need

**A horizon run folder's name.** `horizon_g<discount>_s<seed>_<timestamp>`, e.g. `horizon_g0.99_s0_20260910_000000`. A folder with `_lam` in the name is a lambda-crossing run (PPO's advantage horizon, a separate question from the discount) and is never matched. A folder with no `results.csv` at all (a run that never finished) is skipped too.

**Cold learners.** A variant name ending in `_cold`, or the bare names `"reinforce"` / `"ppo"` in a run whose table mixes an imitation-pretrained row with cold ones — `horizon_table` only averages the tournament win rate over these, since a network warm-started from imitation says nothing about the discount's own effect.

**The tie-break.** `pick` ranks by win rate descending, discount ascending, so a tie goes to the *shorter* horizon (the smaller discount), which is the more conservative choice — closer to the project's long-standing default of `0.98`.

**Running it.** `python -m pytest tests/test_pick_discount.py -q`. Well under a second; no games are played, only fake CSV tables.

## Walkthrough

### `test_horizon_table_reads_cold_learners_and_skips_lambda_runs(tmp_path)`

Five fake folders: two seeds of discount `0.99` (`reinforce_cold`, `ppo_cold`), one of `0.995` that mixes an `imitation` row with `reinforce` and `ppo` rows, one lambda-crossing run (`_lam0.98_`), and one folder with no `results.csv` at all. `horizon_table` returns exactly three rows — the lambda run and the tableless folder are absent — covering discounts `{0.99, 0.995}`. The `0.995` row's win rate is the mean of just its `reinforce` and `ppo` rows (`0.3` and `0.1`, averaging to `0.2`), with the `imitation` row's `0.9` correctly excluded. Both `0.99` seeds (`0` and `1`) are recovered from their folder names.

### `test_pick_prefers_the_best_mean_then_the_shorter_horizon_then_the_fallback()`

Three rows: `0.99` averages `0.2` over two seeds (`0.1`, `0.3`); `0.995` scores `0.2` from a single seed. A tie in the mean goes to `0.99`, the smaller discount. Raising the `0.995` seed's score to `0.5` gives it a clear win, and `pick` now returns `0.995`. An empty table (no horizon run ever completed) returns the caller's fallback value untouched.

## Gotchas

- **A run without any cold-learner rows contributes nothing**, even if its folder name parses correctly and its `results.csv` exists — `horizon_table` skips a folder whose cold selection comes back empty, rather than counting it with a placeholder value.
- **The seed defaults to `0` when the folder name has none.** A single-seed sweep (no `_s<seed>` in the name) is treated as seed `0`, not as missing data.
- **Ties are broken by discount, not by seed count or recency.** A `0.995` run with more seeds than a tied `0.99` run still loses the tie to `0.99`, because `pick` only looks at the mean win rate and the discount value.
