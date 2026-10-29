# Method comparison: frontier_kill_k2_s21

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_cold | ppo | 2.23 | 0.13 | 223 | 0.53 (0.53) | 2578 | 9696 | 1228 |
| 2 | imitation | imitation | 0.23 | 0.07 | 188 | 0.93 (0.93) | 3150 | 7735 | 561 |
| 3 | ppo_warm | ppo | 0.14 | 0.03 | 190 | 0.25 (0.25) | 3150 | 13291 | 1228 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| ppo_cold | 0.19 | 148 | 0.44 (0.13) |
| imitation | 0.20 | 168 | 0.67 (0.55) |
| ppo_warm | 0.13 | 157 | 0.37 (0.13) |

**Best in the tournament:** ppo_cold (ppo) with a mean score of 2.23 and a win rate of 0.13.
**Simplest to implement:** imitation (561 lines).
**Fastest to train under this budget:** imitation (7735 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. imitation: 5 of 30 window games, then 8 of 60 fresh games (15 batches played, 0 passed); ppo_cold: 5 of 30 window games, then 8 of 60 fresh games (1 batch played, 1 passed); ppo_warm: 5 of 30 window games, then 8 of 60 fresh games (0 batches played).

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | no | - | - | 3150 | 3000 | - | 0.00 |
| ppo_cold | yes | 2578 | 9696 | 2578 | 2428 | - | 0.33 |
| ppo_warm | no | - | - | 3150 | 3000 | - | 0.17 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.13 | 0.03 | 2578 | - | 9696 | - |

The variant with the higher tournament win rate in each pair: ppo_cold.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
