# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 23 / 75 | 0.307 | 0.214 to 0.418 |
| ppo_cold | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 23 against 0 of 75 | +0.307 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 7 against 7 of 75 | +0.000 | 1.0000 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 23 against 12 of 75 | +0.147 | 0.0526 | no |
| against imitation | ppo_cold | imitation | 7 against 12 of 75 | -0.067 | 0.3263 | no |
| against imitation | ppo_warm | imitation | 7 against 12 of 75 | -0.067 | 0.3263 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +1.776 | 0.000101 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +13.3 | 3.13e-173 | +0.024 | 4.54e-13 | -0.050 | 1.14e-216 | -0.026 | 2.98e-47 |
| reinforce_warm | 115 | -0.2 | 0.989 | -0.261 | 0.18 | +0.126 | 2.73e-18 | -0.271 | 0.00817 |
| ppo_cold | 450 | +18.7 | 3.34e-55 | +0.199 | 1.68e-42 | -0.290 | 7.8e-163 | -0.050 | 1.74e-06 |
| ppo_warm | 1150 | +2.3 | 2.54e-16 | +0.056 | 2.76e-34 | +0.052 | 0 | -0.022 | 2.92e-28 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
