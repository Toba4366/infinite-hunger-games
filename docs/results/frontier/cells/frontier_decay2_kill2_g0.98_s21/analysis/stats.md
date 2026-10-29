# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 2 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 2 against 5 of 75 | -0.040 | 0.4419 | no |
| against imitation | ppo_warm | imitation | 2 against 5 of 75 | -0.040 | 0.4419 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.022 | 6.53e-14 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -8.5 | 1.59e-282 | -0.224 | 1.37e-204 | -0.007 | 3.08e-33 | -0.009 | 3.61e-70 |
| ppo_warm | 3150 | -11.5 | 0 | -0.427 | 0 | -0.010 | 1.82e-64 | -0.021 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
