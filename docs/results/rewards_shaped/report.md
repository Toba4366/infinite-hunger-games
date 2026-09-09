# Method comparison: rewards_shaped

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_warm | ppo | 1.47 | 0.20 | 245 | 3150 | 8648 | 947 |
| 2 | imitation | imitation | -0.36 | 0.16 | 174 | 70 | 1012 | 525 |
| 3 | reinforce_warm | reinforce | 0.22 | 0.15 | 192 | 3150 | 19135 | 800 |
| 4 | reinforce_cold | reinforce | -0.19 | 0.01 | 189 | 3150 | 14590 | 800 |
| 5 | ppo_cold | ppo | -0.04 | 0.00 | 203 | 3150 | 23634 | 947 |

**Best in the tournament:** ppo_warm (ppo) with a mean score of 1.47 and a win rate of 0.20.
**Simplest to implement:** imitation (525 lines).
**Fastest to train under this budget:** imitation (1012 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | yes | 70 | 1012 | 70 | 0 | 1.00 |
| reinforce_cold | no | - | - | 3150 | 3000 | 0.50 |
| reinforce_warm | no | - | - | 3150 | 3000 | 0.50 |
| ppo_cold | no | - | - | 3150 | 3000 | 0.50 |
| ppo_warm | no | - | - | 3150 | 3000 | 1.00 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.00 | 0.20 | - | - | - | - |
| reinforce | 0.01 | 0.15 | - | - | - | - |

The variant with the higher tournament win rate in each pair: ppo_warm, reinforce_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
