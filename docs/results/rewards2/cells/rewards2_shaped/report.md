# Method comparison: rewards2_shaped

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce_warm | reinforce | 1.81 | 0.08 | 229 | 0.60 (0.60) | 2022 | 8230 | 1072 |
| 2 | imitation | imitation | -0.18 | 0.05 | 184 | 0.71 (0.71) | 3150 | 7222 | 561 |
| 3 | ppo_cold | ppo | -0.79 | 0.00 | 154 | 0.01 (0.01) | 3150 | 10197 | 1228 |
| 4 | ppo_warm | ppo | -1.34 | 0.00 | 127 | 0.04 (0.04) | 3150 | 12771 | 1228 |
| 5 | reinforce_cold | reinforce | -1.93 | 0.00 | 97 | 0.00 (0.00) | 3150 | 10061 | 1072 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| reinforce_warm | 0.17 | 188 | 0.62 (0.38) |
| imitation | 0.13 | 167 | 0.65 (0.52) |
| ppo_cold | 0.00 | 153 | 0.02 (0.02) |
| ppo_warm | 0.01 | 136 | 0.02 (0.02) |
| reinforce_cold | 0.00 | 90 | 0.01 (0.01) |

**Best in the tournament:** reinforce_warm (reinforce) with a mean score of 1.81 and a win rate of 0.08.
**Simplest to implement:** imitation (561 lines).
**Fastest to train under this budget:** imitation (7222 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. imitation: 5 of 30 window games, then 8 of 60 fresh games (3 batches played, 0 passed); reinforce_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); reinforce_warm: 5 of 30 window games, then 8 of 60 fresh games (11 batches played, 1 passed); ppo_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_warm: 5 of 30 window games, then 8 of 60 fresh games (0 batches played).

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | no | - | - | 3150 | 3000 | - | 0.00 |
| reinforce_cold | no | - | - | 3150 | 3000 | - | 0.00 |
| reinforce_warm | yes | 2022 | 8230 | 2022 | 1872 | - | 0.33 |
| ppo_cold | no | - | - | 3150 | 3000 | - | 0.33 |
| ppo_warm | no | - | - | 3150 | 3000 | - | 0.50 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.00 | 0.00 | - | - | - | - |
| reinforce | 0.00 | 0.08 | - | 2022 | - | 8230 |

The variant with the higher tournament win rate in each pair: ppo_cold, reinforce_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
