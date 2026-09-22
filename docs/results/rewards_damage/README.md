# Results: the injury penalty from -0.5 to -3 (experiment 4, block 10)

**Runs:** four folders `results/damage_d<penalty>_s0_<stamp>`; each cell's artefacts are under [cells/](cells/) and the table is [cells_damage.csv](cells_damage.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0), stamped in every cell's `config.json`.
**Command:** `experiments/run_damage_sweep.sh` with `GAMMA=0.9975`, `BUDGET=1000`, `PATIENCE=1000`, `SEEDS=0`: `reward.damage_taken` over -0.5, -1, -2 (the default) and -3, otherwise the same command as the ablations. The ablations' no-damage cell supplies the 0 point.

**Why it exists:** the reward-engineering brief's reading of the injury penalty: near zero a learner should trade health for kills, and at -3, as much as a death, it should hide. The brief wants the measure to be how the attack-or-flee choice depends on health, weapon advantage and field size, from the behaviour report, not the raw attack count.
**Machine:** an 8-core Apple M1, 6 workers, 14.9 hours in all (2026-09-20 16:10 to 09-21 07:01), 3.4 to 4.1 hours per cell, no sleep stalls.

## What was run

The same five variants as the ablations, the combat lessons, 150 iterations then up to 1,000 more, the 75-game tournament, one seed. Cold REINFORCE won no game in any cell and is left out.

## The cells

| damage penalty | warm REINFORCE: criterion, wins, kills, survival | cold PPO: criterion, wins, kills, survival, late attack share | warm PPO: criterion, wins, kills |
| --- | --- | --- | --- |
| 0 (from the ablations) | 488, 17, **0.61**, 243 | 479, 15, **0.14**, 292, 0.003 | never, 2, 0.05 |
| -0.5 | 413, 12, 0.42, 232 | 632, 18, 0.04, 311, 0.001 | never (beat 23 forced), 4, 0.01 |
| -1 | 241, 25, 0.45, 262 | never, 14, 0.05, 323, 0.001 | never (beat 23 forced), 1, 0.01 |
| -2 (the default) | 516, 21, 0.45, 249 | 909, 18, 0.04, 311, 0.000 | never, 12, 0.17 |
| -3 | 147, 13, 0.38, 225 | 761, 14, 0.04, 268, 0.000 | never (beat 11 forced), 6, 0.08 |

![Wins and kills by cell](by_cell_damage.png)

## What the sweep says

- **Between -0.5 and -3 the penalty moved nothing that the tournament or the behaviour vector can see.** Cold PPO's kills per copy were 0.04, 0.05, 0.04 and 0.04 across the four cells and its late attack share stayed at or under 0.1 percent; warm REINFORCE's kills were 0.42, 0.45, 0.45 and 0.38, and its wins 12, 25, 21 and 13 (-1 against the default p = 0.60; two of the six pairs clear 0.05, -0.5 against -1 at p = 0.022 and -1 against -3 at p = 0.038, which on one seed reads as the noise of 75-game counts rather than a trend, since the penalty between them is the one that changed least).
- **The step that matters is between 0 and -0.5.** With no penalty at all, cold PPO's kills were 0.14 and warm REINFORCE's 0.61, the highest either reached outside the endgame-bonus cells. The first half-point of penalty removes that, and the next two and a half points add nothing. A cold learner that meets an opponent so rarely has few injuries to learn from, so the size of the penalty is not what it learns; whether there is one is.
- **The attack-or-flee choice when hurt cannot be measured for the cold learners here.** Across the four cells cold PPO made between 2 and 14 combat decisions while hurt in 30 games, too few to give the interaction the brief asks for. The warm REINFORCE champion made 282 to 407 and attacked in 1.4 to 2.5 percent of them at every penalty, against 10.8 percent of 185 with no penalty at all: the one place the penalty's size shows is in how often a hurt warm learner keeps fighting, and it shows only between 0 and -0.5.

## Cost

Four cells at 3.4 to 4.1 hours; 14.9 hours in all.

## Gotchas

- **One seed, and a flat result.** Four cells that do not differ on one seed could still differ on three; the -0.5 cell against the 0 cell is the pair to repeat.
- **The default cell** is the same run as the ablation baseline and reproduced it.
