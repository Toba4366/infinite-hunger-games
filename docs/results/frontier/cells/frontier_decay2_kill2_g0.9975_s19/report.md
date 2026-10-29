# Method comparison: frontier_decay2_kill2_g0.9975_s19

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_warm | ppo | 0.84 | 0.05 | 202 | 0.47 (0.47) | 3150 | 12812 | 1228 |
| 2 | ppo_cold | ppo | 0.46 | 0.05 | 194 | 0.31 (0.31) | 3150 | 11293 | 1228 |
| 3 | imitation | imitation | -0.79 | 0.03 | 168 | 0.56 (0.56) | 3150 | 7376 | 561 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| ppo_warm | 0.08 | 143 | 0.45 (0.14) |
| ppo_cold | 0.13 | 147 | 0.36 (0.09) |
| imitation | 0.21 | 182 | 0.76 (0.58) |

**Best in the tournament:** ppo_warm (ppo) with a mean score of 0.84 and a win rate of 0.05.
**Simplest to implement:** imitation (561 lines).
**Fastest to train under this budget:** imitation (7376 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. imitation: 5 of 30 window games, then 8 of 60 fresh games (7 batches played, 0 passed); ppo_cold: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_warm: 5 of 30 window games, then 8 of 60 fresh games (0 batches played).

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | no | - | - | 3150 | 3000 | - | 0.00 |
| ppo_cold | no | - | - | 3150 | 3000 | - | 0.17 |
| ppo_warm | no | - | - | 3150 | 3000 | - | 0.33 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.05 | 0.05 | - | - | - | - |

The variant with the higher tournament win rate in each pair: ppo_cold.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
