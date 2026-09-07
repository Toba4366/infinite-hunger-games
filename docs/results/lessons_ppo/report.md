# Method comparison: lessons_ppo

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 16000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_cold | ppo | 2.50 | 0.16 | 293 | 1761 | 9361 | 915 |
| 2 | imitation | imitation | -0.36 | 0.16 | 174 | 70 | 94 | 525 |
| 3 | ppo_warm | ppo | 1.51 | 0.03 | 255 | 16150 | 49726 | 915 |

**Best in the tournament:** ppo_cold (ppo) with a mean score of 2.50 and a win rate of 0.16.
**Simplest to implement:** imitation (525 lines).
**Fastest to train under this budget:** imitation (94 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 16000 more iterations or 14.0 hours each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | yes | 70 | 94 | 70 | 0 | 1.00 |
| ppo_cold | yes | 1761 | 9361 | 1761 | 1611 | 1.00 |
| ppo_warm | no | - | - | 16150 | 16000 | 0.00 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.16 | 0.03 | 1761 | - | 9361 | - |

The variant with the higher tournament win rate in each pair: ppo_cold.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
