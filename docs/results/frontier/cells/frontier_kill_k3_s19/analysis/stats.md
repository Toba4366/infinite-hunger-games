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
| imitation | 3150 | -1.6 | 4.17e-68 | -0.089 | 4.87e-110 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -3.7 | 1.67e-90 | -0.053 | 6.16e-26 | -0.018 | 1.52e-243 | -0.008 | 6.04e-54 |
| ppo_warm | 3150 | -8.7 | 4.42e-295 | -0.347 | 0 | -0.007 | 3.66e-43 | -0.024 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
