# Results: the survival-against-victory grid (experiment 4, block 7)

**Runs:** twelve folders `results/pareto_s<survival tick>_w<win>_s0_<stamp>`; each cell's artefacts are under [cells/](cells/) and the whole table is [cells_pareto.csv](cells_pareto.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0), stamped in every cell's `config.json`.
**Command:** `experiments/run_pareto.sh` with `GAMMA=0.9975`, `BUDGET=1000`, `PATIENCE=1000`, `SEEDS=0`: the survival tick over 0, 0.001, 0.003 and 0.01 (the default) crossed with the win bonus over 5 (the default), 10 and 20, otherwise the same command as the ablations.

**Why it exists:** the reward-engineering brief's third question. The reward pays a tick of survival and a win, and the ratio between them is the whole argument about hiding: at the defaults a full game of survival (576 ticks at 0.01) pays 5.76 and a win pays 5, so living to the cutoff is worth as much as winning. The grid varies the two against each other and asks where evasion turns into selective aggression, judged by the tournament, survival and kills.
**Machine:** an 8-core Apple M1, 6 workers, 45.3 hours in all (2026-09-16 07:40 to 09-18 05:01), 2.7 to 4.4 hours per cell, no sleep stalls.

## What was run

The same five variants as the ablations (imitation, cold and warm REINFORCE and PPO), the combat lessons, 150 iterations then up to 1,000 more, the 75-game tournament, one seed. Cold REINFORCE won no game in any cell and is left out.

## The cells

Wins of 75, kills per copy and, for cold PPO, survival in ticks. The default cell is survival tick 0.01 with win 5.

| survival tick | win 5 | win 10 | win 20 |
| --- | --- | --- | --- |
| **warm REINFORCE** | | | |
| 0 | 23 wins, 0.37 kills | 26, 0.35 | 4, 0.28 (never, beat 23 forced) |
| 0.001 | 18, 0.36 | 9, 0.30 | 11, 0.40 |
| 0.003 | 17, 0.19 | 7, 0.30 | 2, 0.06 (never, beat 23 forced) |
| 0.01 | 21, 0.45 (the default) | 11, 0.30 | 15, 0.43 |
| **cold PPO** | | | |
| 0 | 7 wins, 0.06 kills, 228 ticks | 22, 0.09, 308 (never) | 23, 0.14, 313 |
| 0.001 | 10, 0.03, 287 | 14, 0.07, 286 (never) | 22, 0.05, 244 |
| 0.003 | 17, 0.08, 300 | 25, 0.12, 317 | 15, 0.06, 264 |
| 0.01 | 18, 0.04, 311 (the default) | 14, 0.05, 316 | 11, 0.04, 302 (never) |
| **warm PPO** | | | |
| 0 | 7 | 2 (beat 23 forced) | 4 |
| 0.001 | 0 (beat 23 forced) | 4 | 5 |
| 0.003 | 2 | 8 | 0 (beat 23 forced) |
| 0.01 | 12 | 6 | 2 |

![Wins and kills by cell](by_cell_pareto.png)

## What the grid says

Pooled over the four survival ticks, 300 games per win bonus, two-sided Fisher exact tests:

- **A bigger win bonus helps cold PPO and hurts warm REINFORCE.** Cold PPO won 52 of 300 at win 5, 75 at win 10 (p = 0.028) and 71 at win 20 (p = 0.068). Warm REINFORCE won 79 at win 5, 53 at win 10 (p = 0.014) and 32 at win 20 (p = 0.000001), and twice ran to the cap without the criterion at win 20. A win bonus of 20 is four times the default and four times the value of a whole game of survival: under it the warm policy's imitation-given habits, which pay steadily, are swamped by a rare large reward, and the sampled REINFORCE gradient goes noisy in the same way the long discounts made it noisy in the sweep.
- **The survival tick barely matters by itself** for cold PPO at this discount: pooled over the three win bonuses it won 52, 46, 57 and 43 of 225 at ticks 0, 0.001, 0.003 and 0.01, all within noise. With the tick at zero and the win at 5 it won 7, and the same cell in the ablations (no survival tick) won 7 too, the run being deterministic.
- **Nowhere on the grid does evasion turn into aggression.** Cold PPO's best fighting cell is survival 0 with win 20, at 0.14 kills per copy, a fifth of the imitation teacher's 0.64; its survival stays between 228 and 317 ticks in every cell. The extra wins at win 10 and 20 come, as in the discount sweep, from outliving the field.
- **Warm PPO ran to the cap in every cell** and won 0 to 12.

## Cost

Twelve cells at 2.7 to 4.4 hours; 45.3 hours in all, the longest of the six sweeps.

## Gotchas

- **One seed.** The two pooled results above clear the test because they pool four cells each; no single cell's difference should be read on its own.
- **The grid does not include the far-sighted block's exact cell.** Experiment 3 ran discount 0.995 with win 10; this grid is at 0.9975. The exact rerun on the fixed lessons is the first block of experiment 5.
- **The default cell** (0.01, 5) is the same run as the ablation baseline and reproduced it.
