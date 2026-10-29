# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 10 of 75 | -0.107 | 0.0312 | yes |
| against imitation | ppo_cold | imitation | 10 against 5 of 75 | +0.067 | 0.2761 | no |
| against imitation | ppo_warm | imitation | 2 against 5 of 75 | -0.040 | 0.4419 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.030 | 5.41e-20 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 2578 | -11.1 | 4.13e-321 | -0.256 | 9.16e-143 | -0.004 | 2.44e-07 | +0.001 | 0.175 |
| ppo_warm | 3150 | -15.8 | 0 | -0.410 | 0 | -0.039 | 0 | -0.006 | 1.4e-34 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
