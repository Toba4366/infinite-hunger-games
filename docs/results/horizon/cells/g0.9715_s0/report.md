# Method comparison: horizon_g0.9715_s0

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 4000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce | reinforce | 0.84 | 0.13 | 232 | 3136 | 11870 | 1022 |
| 2 | ppo | ppo | 1.88 | 0.09 | 259 | 1193 | 6310 | 1178 |

**Best in the tournament:** reinforce (reinforce) with a mean score of 0.84 and a win rate of 0.13.
**Simplest to implement:** reinforce (1022 lines).
**Fastest to train under this budget:** ppo (6310 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 4000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| reinforce | yes | 3136 | 11870 | 3136 | 2986 | 0.50 |
| ppo | yes | 1193 | 6310 | 1193 | 1043 | 0.50 |

## Why the methods differ

- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
