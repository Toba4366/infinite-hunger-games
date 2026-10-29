# Method comparison: baseline_s16

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_warm | ppo | 0.88 | 0.07 | 202 | 0.29 (0.29) | 3150 | 12202 | 1228 |
| 2 | ppo_cold | ppo | -0.12 | 0.05 | 183 | 0.19 (0.19) | 3150 | 10947 | 1228 |
| 3 | imitation | imitation | -0.18 | 0.05 | 184 | 0.71 (0.71) | 3150 | 7308 | 561 |
| 4 | reinforce_warm | reinforce | 1.50 | 0.03 | 237 | 0.29 (0.29) | 3150 | 14468 | 1072 |
| 5 | reinforce_cold | reinforce | -1.89 | 0.00 | 105 | 0.01 (0.01) | 3150 | 10148 | 1072 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| ppo_warm | 0.05 | 144 | 0.31 (0.06) |
| ppo_cold | 0.08 | 153 | 0.24 (0.06) |
| imitation | 0.13 | 167 | 0.65 (0.52) |
| reinforce_warm | 0.13 | 216 | 0.22 (0.16) |
| reinforce_cold | 0.00 | 100 | 0.01 (0.01) |

**Best in the tournament:** ppo_warm (ppo) with a mean score of 0.88 and a win rate of 0.07.
**Simplest to implement:** imitation (561 lines).
**Fastest to train under this budget:** imitation (7308 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. imitation: 5 of 30 window games, then 8 of 60 fresh games (3 batches played, 0 passed); reinforce_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); reinforce_warm: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_warm: 5 of 30 window games, then 8 of 60 fresh games (0 batches played).

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | no | - | - | 3150 | 3000 | - | 0.00 |
| reinforce_cold | no | - | - | 3150 | 3000 | - | 0.00 |
| reinforce_warm | no | - | - | 3150 | 3000 | - | 0.00 |
| ppo_cold | no | - | - | 3150 | 3000 | - | 0.17 |
| ppo_warm | no | - | - | 3150 | 3000 | - | 0.33 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.05 | 0.07 | - | - | - | - |
| reinforce | 0.00 | 0.03 | - | - | - | - |

The variant with the higher tournament win rate in each pair: ppo_warm, reinforce_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
