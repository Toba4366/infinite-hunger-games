# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 4 against 7 of 75 | -0.040 | 0.5330 | no |
| against imitation | ppo_cold | imitation | 7 against 2 of 75 | +0.067 | 0.1663 | no |
| against imitation | ppo_warm | imitation | 4 against 2 of 75 | +0.027 | 0.6811 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.072 | 2.56e-105 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -2.9 | 7.67e-61 | -0.092 | 1.54e-74 | -0.016 | 5.83e-226 | -0.007 | 1.16e-55 |
| ppo_warm | 3150 | -8.5 | 1.37e-293 | -0.365 | 0 | -0.003 | 1.7e-06 | -0.024 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
