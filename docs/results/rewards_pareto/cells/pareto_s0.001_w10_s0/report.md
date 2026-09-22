# Method comparison: pareto_s0.001_w10_s0

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 1000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_cold | ppo | 2.94 | 0.19 | 286 | 1150 | 5671 | 1178 |
| 2 | imitation | imitation | -0.36 | 0.16 | 174 | 70 | 56 | 525 |
| 3 | reinforce_warm | reinforce | 1.40 | 0.12 | 244 | 756 | 1970 | 1022 |
| 4 | ppo_warm | ppo | 0.32 | 0.05 | 187 | 1150 | 3239 | 1178 |
| 5 | reinforce_cold | reinforce | -1.60 | 0.00 | 103 | 1150 | 3556 | 1022 |

**Best in the tournament:** ppo_cold (ppo) with a mean score of 2.94 and a win rate of 0.19.
**Simplest to implement:** imitation (525 lines).
**Fastest to train under this budget:** imitation (56 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 1000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | yes | 70 | 56 | 70 | 0 | 1.00 |
| reinforce_cold | no | - | - | 1150 | 1000 | 0.00 |
| reinforce_warm | yes | 756 | 1970 | 756 | 606 | 1.00 |
| ppo_cold | no | - | - | 1150 | 1000 | 0.00 |
| ppo_warm | no | - | - | 1150 | 1000 | 0.00 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.19 | 0.05 | - | - | - | - |
| reinforce | 0.00 | 0.12 | - | 756 | - | 1970 |

The variant with the higher tournament win rate in each pair: ppo_cold, reinforce_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
