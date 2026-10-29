# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 3 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 3 against 2 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 3 against 2 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.060 | 4.94e-92 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -7.6 | 0 | -0.145 | 1.15e-156 | -0.014 | 4.96e-183 | -0.002 | 5.47e-08 |
| ppo_warm | 3150 | -1.3 | 4.54e-19 | -0.269 | 0 | +0.036 | 0 | -0.020 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
