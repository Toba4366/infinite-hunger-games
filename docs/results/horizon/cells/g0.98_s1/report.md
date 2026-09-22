# Method comparison: horizon_g0.98_s1

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 4000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce | reinforce | 1.21 | 0.11 | 245 | 3543 | 14143 | 1022 |
| 2 | ppo | ppo | 1.64 | 0.08 | 262 | 1973 | 10528 | 1178 |

**Best in the tournament:** reinforce (reinforce) with a mean score of 1.21 and a win rate of 0.11.
**Simplest to implement:** reinforce (1022 lines).
**Fastest to train under this budget:** ppo (10528 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 4000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| reinforce | yes | 3543 | 14143 | 3543 | 3393 | 1.00 |
| ppo | yes | 1973 | 10528 | 1973 | 1823 | 1.00 |

## Why the methods differ

- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
