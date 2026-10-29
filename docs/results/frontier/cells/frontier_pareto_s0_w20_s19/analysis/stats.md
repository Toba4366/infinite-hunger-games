# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 4 of 75 | -0.027 | 0.6811 | no |
| against imitation | ppo_cold | imitation | 4 against 2 of 75 | +0.027 | 0.6811 | no |
| against imitation | ppo_warm | imitation | 2 against 2 of 75 | +0.000 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.056 | 1.08e-44 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -10.2 | 0 | -0.400 | 1.49e-206 | -0.021 | 4.11e-208 | +0.003 | 1.94e-08 |
| ppo_warm | 3150 | -8.7 | 8.29e-284 | -0.559 | 0 | -0.006 | 2.86e-24 | -0.013 | 7.96e-170 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
