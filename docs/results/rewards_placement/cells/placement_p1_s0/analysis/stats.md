# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 27 / 75 | 0.360 | 0.261 to 0.473 |
| ppo_cold | 16 / 75 | 0.213 | 0.136 to 0.319 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 27 against 0 of 75 | +0.360 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 4 against 16 of 75 | -0.160 | 0.0070 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 27 against 12 of 75 | +0.200 | 0.0087 | yes |
| against imitation | ppo_cold | imitation | 16 against 12 of 75 | +0.053 | 0.5301 | no |
| against imitation | ppo_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.942 | 1.95e-07 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +7.6 | 5.57e-90 | +0.047 | 2.77e-15 | -0.059 | 1.06e-214 | -0.042 | 3.19e-69 |
| reinforce_warm | 185 | +14.6 | 0.0418 | +0.035 | 0.8 | +0.077 | 2.34e-42 | -0.213 | 1.21e-05 |
| ppo_cold | 1150 | +10.2 | 5.28e-102 | +0.294 | 4.5e-120 | -0.096 | 2.01e-223 | -0.005 | 0.0123 |
| ppo_warm | 1150 | +2.7 | 5.54e-22 | +0.085 | 8.05e-45 | +0.051 | 2.51e-295 | -0.019 | 5.24e-29 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
