# Method comparison: horizon_g0.999_lam0.98_s1

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 4000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo | ppo | 2.45 | 0.24 | 286 | 2981 | 15819 | 1178 |

**Best in the tournament:** ppo (ppo) with a mean score of 2.45 and a win rate of 0.24.
**Simplest to implement:** ppo (1178 lines).
**Fastest to train under this budget:** ppo (15819 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 4000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | yes | 2981 | 15819 | 2981 | 2831 | 0.50 |

## Why the methods differ

- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
