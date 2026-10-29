# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 4 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 4 against 5 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 3 against 5 of 75 | -0.027 | 0.7190 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.040 | 6.37e-25 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -7.0 | 3.25e-284 | -0.143 | 1.88e-101 | -0.007 | 3.7e-42 | -0.004 | 2.59e-12 |
| ppo_warm | 3150 | -14.1 | 0 | -0.453 | 0 | -0.036 | 0 | -0.014 | 3.33e-176 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
