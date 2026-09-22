# Method comparison: ablation_no_survive_s0

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 1000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce_warm | reinforce | 1.34 | 0.31 | 265 | 115 | 276 | 1022 |
| 2 | imitation | imitation | -0.36 | 0.16 | 174 | 70 | 61 | 525 |
| 3 | ppo_cold | ppo | 1.18 | 0.09 | 228 | 450 | 2068 | 1178 |
| 4 | ppo_warm | ppo | 0.59 | 0.09 | 199 | 1150 | 3348 | 1178 |
| 5 | reinforce_cold | reinforce | -1.74 | 0.00 | 108 | 1150 | 3424 | 1022 |

**Best in the tournament:** reinforce_warm (reinforce) with a mean score of 1.34 and a win rate of 0.31.
**Simplest to implement:** imitation (525 lines).
**Fastest to train under this budget:** imitation (61 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 1000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | yes | 70 | 61 | 70 | 0 | 1.00 |
| reinforce_cold | no | - | - | 1150 | 1000 | 0.00 |
| reinforce_warm | yes | 115 | 276 | 115 | 0 | 1.00 |
| ppo_cold | yes | 450 | 2068 | 450 | 300 | 0.50 |
| ppo_warm | no | - | - | 1150 | 1000 | 0.00 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.09 | 0.09 | 450 | - | 2068 | - |
| reinforce | 0.00 | 0.31 | - | 115 | - | 276 |

The variant with the higher tournament win rate in each pair: ppo_cold, reinforce_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
