# Method comparison: rewards2_farsighted

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce_warm | reinforce | 2.17 | 0.09 | 239 | 0.52 (0.52) | 3150 | 15618 | 1072 |
| 2 | imitation | imitation | -0.18 | 0.05 | 184 | 0.71 (0.71) | 3150 | 8059 | 561 |
| 3 | ppo_warm | ppo | -0.11 | 0.01 | 172 | 0.35 (0.35) | 3150 | 12717 | 1228 |
| 4 | ppo_cold | ppo | -0.65 | 0.01 | 171 | 0.05 (0.05) | 3150 | 11016 | 1228 |
| 5 | reinforce_cold | reinforce | -2.34 | 0.00 | 89 | 0.00 (0.00) | 3150 | 10244 | 1072 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| reinforce_warm | 0.28 | 226 | 0.40 (0.31) |
| imitation | 0.13 | 167 | 0.65 (0.52) |
| ppo_warm | 0.04 | 120 | 0.44 (0.17) |
| ppo_cold | 0.03 | 155 | 0.04 (0.03) |
| reinforce_cold | 0.00 | 89 | 0.01 (0.01) |

**Best in the tournament:** reinforce_warm (reinforce) with a mean score of 2.17 and a win rate of 0.09.
**Simplest to implement:** imitation (561 lines).
**Fastest to train under this budget:** imitation (8059 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. imitation: 5 of 30 window games, then 8 of 60 fresh games (3 batches played, 0 passed); reinforce_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); reinforce_warm: 5 of 30 window games, then 8 of 60 fresh games (2 batches played, 0 passed); ppo_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_warm: 5 of 30 window games, then 8 of 60 fresh games (0 batches played).

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | no | - | - | 3150 | 3000 | - | 0.00 |
| reinforce_cold | no | - | - | 3150 | 3000 | - | 0.00 |
| reinforce_warm | no | - | - | 3150 | 3000 | - | 0.00 |
| ppo_cold | no | - | - | 3150 | 3000 | - | 0.17 |
| ppo_warm | no | - | - | 3150 | 3000 | - | 0.00 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.01 | 0.01 | - | - | - | - |
| reinforce | 0.00 | 0.09 | - | - | - | - |

The variant with the higher tournament win rate in each pair: ppo_cold, reinforce_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
