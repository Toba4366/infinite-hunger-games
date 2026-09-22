# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 26 / 75 | 0.347 | 0.249 to 0.459 |
| ppo_cold | 22 / 75 | 0.293 | 0.202 to 0.404 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 26 against 0 of 75 | +0.347 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 22 of 75 | -0.267 | 0.0000 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 26 against 12 of 75 | +0.187 | 0.0140 | yes |
| against imitation | ppo_cold | imitation | 22 against 12 of 75 | +0.133 | 0.0783 | no |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.222 | 0.000225 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -1.4 | 1.6e-05 | -0.099 | 2.47e-88 | -0.032 | 4.47e-166 | -0.042 | 1.64e-72 |
| reinforce_warm | 878 | +2.9 | 1.57e-11 | +0.101 | 3.18e-29 | +0.016 | 6.09e-115 | -0.005 | 0.157 |
| ppo_cold | 1150 | +16.7 | 7.63e-281 | +0.275 | 3.01e-311 | -0.068 | 2.49e-222 | -0.002 | 0.438 |
| ppo_warm | 1150 | +1.6 | 6.3e-08 | +0.046 | 2.28e-23 | +0.050 | 5.04e-265 | -0.017 | 1.06e-26 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
