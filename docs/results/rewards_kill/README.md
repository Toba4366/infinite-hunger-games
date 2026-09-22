# Results: the kill reward from 0 to 3 (experiment 4, block 9)

**Runs:** six folders `results/kill_k<kill>_s0_<stamp>`; each cell's artefacts are under [cells/](cells/) and the table is [cells_kill.csv](cells_kill.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0), stamped in every cell's `config.json`.
**Command:** `experiments/run_kill_sweep.sh` with `GAMMA=0.9975`, `BUDGET=1000`, `PATIENCE=1000`, `SEEDS=0`: `reward.kill` over 0, 0.25, 0.5, 1 (the default), 2 and 3, otherwise the same command as the ablations.

**Why it exists:** the reward-engineering brief asks two things of the kill reward. At zero, does violence emerge on its own from the win objective, as an instrument? At 3, three times the default and more than half a win, does the learner become the Career phenotype, a hunter, and what does that cost it? The brief's rule is to label the 3 cell as a phenotype, not as the corrected objective, and to judge by the held-out tournament and the behaviour vector, never by training return.
**Machine:** an 8-core Apple M1, 6 workers, 21.4 hours in all (2026-09-19 18:45 to 09-20 16:10), 3.1 to 3.8 hours per cell, no sleep stalls.

## What was run

The same five variants as the ablations, the combat lessons, 150 iterations then up to 1,000 more, the 75-game tournament, one seed. Cold REINFORCE won no game in any cell and is left out.

## The cells

| kill reward | warm REINFORCE: criterion, wins, kills, need deaths | cold PPO: criterion, wins, kills, survival, first attack (decision), late attack share | warm PPO: criterion, wins, kills |
| --- | --- | --- | --- |
| 0 | 264, 12, 0.19, 0.47 | 858, 10, 0.04, 238, never, 0.000 | never (beat 23 forced), 1, 0.00 |
| 0.25 | never, **4**, **0.01**, 0.56 | 468, 12, 0.02, 227, never, 0.000 | never (beat 23 forced), 0, 0.02 |
| 0.5 | 281, 15, 0.28, 0.40 | 901, 16, 0.06, 289, never, 0.000 | never, 5, 0.01 |
| 1 (the default) | 516, 21, 0.45, 0.34 | 909, 18, 0.04, 311, 354, 0.000 | never, 12, 0.17 |
| 2 | 519, 23, 0.51, 0.57 | 685, 14, **0.18**, 252, 339, 0.011 | 775, 1, 0.07 |
| 3 | 1,017, **4**, 0.39, 0.48 | 448, 15, **0.26**, 245, 257, 0.014 | never, 11, 0.16 |

![Wins and kills by cell](by_cell_kill.png)

## What the sweep says

- **Violence does not emerge from the win objective alone.** At kill 0, cold PPO's kills per copy were 0.04, the same as at the default, and it never attacked in 30 replayed games; warm REINFORCE kept 0.19 of the teacher's 0.64, so the instinct imitation gave it faded but did not vanish.
- **A kill reward of 2 or 3 makes cold PPO fight, and no better at winning.** Its kills per copy rose from 0.04 at the default to 0.18 and 0.26, its first attack came earlier (decision 339 and 257 against 354), and its survival fell from 311 to 252 and 245 ticks; its wins were 14 and 15 against 18 (pooled over the two cells against 0 and 1, 29 against 28 of 150, p = 1.0). That is the Career phenotype the brief described: more hunting, more dying, no more winning, and it should be read as a phenotype, not as a better objective.
- **Warm REINFORCE breaks at both ends.** At 0.25 it never met the criterion, won 4 and stopped killing (0.01 per copy, the lowest of any warm champion in the experiment); at 3 it met the criterion late (1,017) and won 4 with 0.39 kills (both p = 0.0003 against the default's 21). One seed cannot say why 0.25 and not 0 or 0.5; the cell is worth a second seed before anything is made of it.
- **Warm PPO at kill 2 met the criterion at 775, the only cell in all six sweeps where it did**, and then won 1 of 75. Meeting the criterion on two validation games a round is not the same as being good.

## Cost

Six cells at 3.1 to 3.8 hours; 21.4 hours in all.

## Gotchas

- **One seed.** The kill-rate trend for cold PPO is monotonic above the default and is the finding to trust; the warm REINFORCE collapses at 0.25 and 3 are single cells.
- **Kills include copies killing copies.** The behaviour report's kill rate counts every kill by a learner copy; the opponent-only count exists in the episode outcomes but is not yet in these tables (queued for the next release).
- **The default cell** is the same run as the ablation baseline and reproduced it.
