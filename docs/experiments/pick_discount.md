# `pick_discount.py`

**Source:** [experiments/pick_discount.py](../../experiments/pick_discount.py)
**Depends on:** `argparse`, `re`, `pathlib` (standard library); `pandas`
**Used by:** [experiments/run_growth.sh](../../experiments/run_growth.sh) (`GAMMA=$(python3 experiments/pick_discount.py results --fallback 0.995)`); `tests/test_pick_discount.py`

## Purpose

The reward-engineering brief's plan is to sweep the discount factor first, then run every other reward experiment (the term ablations, the survival-against-victory grid, the phase schedules, the kill, damage and placement sweeps) at whichever discount that sweep favoured. `experiments/run_growth.sh` runs all of that back to back, unattended, over many hours, so the choice of discount cannot wait for a person to read a table and type a flag. This script makes that choice mechanically: it reads every discount-sweep run folder already on disk, works out which discount gave the cold learners the best mean tournament win rate across the seeds that ran, and prints it in the exact form the shell scripts pass straight into `--config reward.discount=...`.

## Concepts you need

**The discount factor.** How much a reward received several ticks in the future is worth today; see [experiments/run_horizon.sh](../../experiments/run_horizon.sh) for the half-lives the sweep actually tests (13 ticks at 0.95 up to 693 ticks at 0.999). A longer horizon lets a decision now be credited for a payoff many ticks later, which is the mechanism the brief hopes turns a hider into a strategic survivor.

**Horizon run folders.** Each discount sweep run is named `horizon_g<discount>` (a plain sweep) or `horizon_g<discount>_lam<lambda>` (crossed with PPO's GAE lambda, a separate question about how PPO estimates advantages, not about the discount itself), each with an optional `_s<seed>` suffix and the usual timestamp. `FOLDER`, the module's compiled regular expression, parses the discount and seed back out of the name and deliberately does not match a `_lam` folder, so the lambda-crossing runs never enter the discount comparison.

**Cold learners only.** Imitation-pretrained and warm-started variants do not experience the discount the same way a learner trained from nothing does, so only variants whose name ends in `_cold`, or that are named plainly `reinforce` or `ppo` (a run without `--pairs`), count toward the win rate this script compares.

**Tie-break and fallback.** A tie between two discounts' mean win rates goes to the smaller discount, the shorter and more conservative horizon, closer to the project's existing default of 0.98. When no horizon run exists at all (a fresh `results/` folder, or a launch order that reaches this script too early), the script prints a fixed fallback instead of failing, so the scripts after it still run rather than crash the whole `run_growth.sh` chain.

## Walkthrough

### `horizon_table(results)`

Looks at every `results/horizon_g*` folder, in name order. A folder whose name does not match `FOLDER`, or that has no `results.csv` (its process died before writing one, say), is skipped. For a folder that matches, it reads `results.csv`, keeps only the cold rows as described above, and skips the folder entirely if that leaves nothing (a run without a cold learner says nothing about the discount). A kept folder contributes one row: its name, its discount as a float, its seed as an int (0 when the folder name carries none), and the mean of that folder's own `tournament_win_rate` column over its cold rows. Returns a `DataFrame` with these four columns even when no folder qualified, so a caller can group on them without a `KeyError`.

### `pick(table, fallback)`

Returns `fallback` outright if the table is empty. Otherwise it groups the rows by `discount` and takes the mean `win_rate` across every seed and every folder at that discount, then sorts by win rate descending and discount ascending, so the first row after sorting is the highest win rate, ties broken toward the smaller discount. Returns that row's discount as a float.

### `main()`

Command-line entry point. One optional positional argument, the results folder (default `results`); `--fallback` (default `0.995`), the value printed when no horizon run is found; `--table`, to also print the per-run evidence table before the answer. The chosen discount is printed with Python's `g` format (`0.995`, not `0.99500`), the same form `run_growth.sh` embeds directly into `--config reward.discount=$GAMMA` and into every downstream run's folder name.

## How to use it / experiment

```bash
python experiments/pick_discount.py results
python experiments/pick_discount.py results --fallback 0.995 --table
```

`experiments/run_growth.sh` runs this itself, between its discount sweep (block 5) and the reward sweeps that follow (blocks 6 onward): `GAMMA=$(python3 experiments/pick_discount.py results --fallback 0.995)`, then exports `GAMMA` so `run_ablations.sh`, `run_pareto.sh`, `run_schedules.sh`, `run_kill_sweep.sh`, `run_damage_sweep.sh` and `run_placement_sweep.sh` all read the same value through `${GAMMA:-0.995}`. Without this script, that hand-off would need a person to stop the launcher, read the horizon results and restart it with the discount typed in by hand, defeating the point of a run that is meant to go for hours without supervision.

## Gotchas

- **A folder that never wrote `results.csv` is skipped silently**, not reported as missing evidence. If a horizon run's process died partway (as the second experiment's did once, from memory growth), its discount is simply absent from the comparison; check the run finished before trusting the pick.
- **The cold-learner match is a plain string check** (`variant` ends with `_cold`, or is exactly `reinforce` or `ppo`). It is correct for the runs `run_growth.sh` and `run_horizon.sh` produce, but a differently named comparison would need its own check.
- **The mean is over whatever seeds happen to exist.** `SEEDS_HORIZON` in `run_growth.sh` decides how many seeds each discount gets; a discount compared on one seed against others averaged over two is not compared on equal footing until the seed counts match.
- **Ties go to the smaller discount by construction**, not to whichever folder happened to be read first, so the answer only changes if the underlying win rates change.
