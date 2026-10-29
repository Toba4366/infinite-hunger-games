# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce_episodes_per_epoch_16 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_episodes_per_epoch_16 | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_16 | 3377 | -6.4 | 7.08e-147 | -0.110 | 9.91e-60 | -0.006 | 0 | +0.009 | 8.59e-273 |
| ppo_episodes_per_epoch_16 | 3056 | -7.3 | 2.13e-249 | -0.205 | 4.1e-228 | -0.036 | 0 | -0.008 | 6.83e-49 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
