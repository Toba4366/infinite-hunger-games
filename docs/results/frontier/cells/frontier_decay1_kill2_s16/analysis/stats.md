# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 5 of 75 | -0.040 | 0.4419 | no |
| against imitation | ppo_cold | imitation | 5 against 4 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 2 against 4 of 75 | -0.027 | 0.6811 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.021 | 5.16e-13 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -6.3 | 4.86e-180 | -0.188 | 6.62e-130 | -0.030 | 0 | -0.001 | 0.00257 |
| ppo_warm | 3150 | -11.1 | 0 | -0.403 | 0 | -0.018 | 1.92e-176 | -0.016 | 3.16e-247 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
