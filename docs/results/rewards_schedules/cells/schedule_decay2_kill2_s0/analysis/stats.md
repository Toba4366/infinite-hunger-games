# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 30 / 75 | 0.400 | 0.297 to 0.513 |
| ppo_cold | 29 / 75 | 0.387 | 0.285 to 0.500 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 30 against 0 of 75 | +0.400 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 5 against 29 of 75 | -0.320 | 0.0000 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 30 against 12 of 75 | +0.240 | 0.0018 | yes |
| against imitation | ppo_cold | imitation | 29 against 12 of 75 | +0.227 | 0.0031 | yes |
| against imitation | ppo_warm | imitation | 5 against 12 of 75 | -0.093 | 0.1203 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.296 | 1.21e-07 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -0.8 | 0.01 | -0.044 | 3.42e-21 | -0.059 | 3.12e-279 | -0.043 | 1.26e-88 |
| reinforce_warm | 291 | +13.1 | 3.9e-05 | +0.336 | 6.12e-07 | +0.048 | 1.61e-58 | +0.020 | 0.375 |
| ppo_cold | 835 | +14.4 | 1.26e-193 | +0.217 | 5.65e-152 | -0.128 | 2.1e-189 | -0.009 | 0.0155 |
| ppo_warm | 1150 | -0.1 | 0.682 | -0.028 | 1.55e-05 | +0.022 | 3.95e-104 | -0.017 | 1.39e-16 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
