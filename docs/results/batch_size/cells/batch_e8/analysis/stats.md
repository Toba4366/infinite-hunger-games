# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce_episodes_per_epoch_8 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_episodes_per_epoch_8 | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_8 | 3412 | -4.1 | 1.32e-95 | -0.068 | 1.75e-37 | -0.008 | 0 | +0.005 | 5.76e-140 |
| ppo_episodes_per_epoch_8 | 3222 | -11.2 | 0 | -0.292 | 1.23e-304 | -0.038 | 0 | -0.002 | 0.000164 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
