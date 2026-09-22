# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 15 / 75 | 0.200 | 0.125 to 0.304 |
| ppo_cold | 11 / 75 | 0.147 | 0.084 to 0.244 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 15 against 0 of 75 | +0.200 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 11 of 75 | -0.120 | 0.0171 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |
| against imitation | ppo_cold | imitation | 11 against 12 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +4.575 | 9.6e-06 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +2.0 | 4.78e-12 | -0.201 | 7.57e-126 | -0.038 | 2.32e-123 | -0.051 | 8.44e-89 |
| reinforce_warm | 135 | -41.8 | 0.000397 | -1.948 | 2.34e-10 | +0.049 | 9.83e-09 | -0.292 | 0.000442 |
| ppo_cold | 1150 | +16.0 | 8.55e-254 | +0.347 | 0 | -0.061 | 4.74e-113 | -0.006 | 0.00214 |
| ppo_warm | 1150 | +1.3 | 9.2e-07 | -0.019 | 0.012 | +0.061 | 1.29e-309 | -0.015 | 2.97e-23 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
