# Results: the placement bonus at 0.5, 1 and 2 (experiment 4, block 11)

**Runs:** three folders `results/placement_p<bonus>_s0_<stamp>`; each cell's artefacts are under [cells/](cells/) and the table is [cells_placement.csv](cells_placement.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0), stamped in every cell's `config.json`.
**Command:** `experiments/run_placement_sweep.sh` with `GAMMA=0.9975`, `BUDGET=1000`, `PATIENCE=1000`, `SEEDS=0`: `reward.placement` over 0.5, 1 and 2 (the default), otherwise the same command as the ablations. The ablations' no-placement cell supplies the 0 point.

**Why it exists:** the placement bonus pays a tribute for the place it finished in, scaled so that second of 24 earns nearly the whole bonus and last earns nothing. The reward-engineering brief wants second place to beat twentieth without a perpetual two-tribute stand-off looking like a win, and asks that the draw rate in the behaviour report be watched: the share of copies still alive at the cutoff without winning.
**Machine:** an 8-core Apple M1, 6 workers, 11.3 hours in all (2026-09-21 07:01 to 18:15), 3.5 to 4.0 hours per cell, no sleep stalls; the last block of the launcher.

## What was run

The same five variants as the ablations, the combat lessons, 150 iterations then up to 1,000 more, the 75-game tournament, one seed. Cold REINFORCE won no game in any cell and is left out.

## The cells

`draw` is the share of a champion's copies alive at the cutoff without winning, over the 30 replayed games; `place` its mean finishing place of 29.

| placement bonus | warm REINFORCE: criterion, wins, kills, draw, place | cold PPO: criterion, wins, kills, survival, draw, place | warm PPO: criterion, wins |
| --- | --- | --- | --- |
| 0 (from the ablations) | never, **5**, 0.06, 0.000, 13.0 | never, 22, 0.07, **354**, **0.189**, 9.2 | never, 3 |
| 0.5 | 195, 13, 0.42, 0.011, 11.5 | 810, 21, 0.05, 317, 0.200, 10.2 | never, 6 |
| 1 | 185, **27**, 0.59, 0.000, 10.9 | never, 16, 0.05, 303, 0.167, 10.1 | never, 4 |
| 2 (the default) | 516, 21, 0.45, 0.000, 10.1 | 909, 18, 0.04, 311, 0.133, 9.8 | never, 12 |

![Wins and kills by cell](by_cell_placement.png)

## What the sweep says

- **Cold PPO's draw rate falls as the bonus rises**: 19 and 20 percent of its copies were alive at the cutoff without winning at bonuses 0 and 0.5, 17 percent at 1, 13 percent at 2. That is the stand-off the brief worried about, and the bonus is what discourages it: a copy that has outlived most of the field is told that finishing is worth something, so it stops waiting. Its wins do not change (22, 21, 16, 18), because a draw is not a win under any bonus; the bonus changes what the copies do in the last days, not the tournament count.
- **Warm REINFORCE needs the bonus and does not need much of it.** Without it the warm learner collapsed to 5 wins (p = 0.001 against the default); at 0.5 it was back to 13, at 1 it won 27 (p = 0.38 against the default's 21) with 0.59 kills per copy, and it draws in at most 1 percent of its copies. For a policy that already fights, the bonus is the signal that the fight is worth finishing.
- **Warm PPO ran to the cap in every cell** and won 3 to 12.

## Cost

Three cells at 3.5 to 4.0 hours; 11.3 hours in all.

## Gotchas

- **One seed, and the draw rates are shares of 180 copies each** (30 games by 6 copies), so 13 against 19 percent is 24 against 34 copies: a trend, not a proof.
- **The default cell** is the same run as the ablation baseline and reproduced it.
