# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 9 / 75 | 0.120 | 0.064 to 0.213 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 9 of 75 | -0.080 | 0.1296 | no |
| against imitation | ppo_cold | imitation | 9 against 2 of 75 | +0.093 | 0.0558 | no |
| against imitation | ppo_warm | imitation | 3 against 2 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.053 | 7.88e-79 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -2.8 | 2.34e-53 | -0.083 | 4.55e-72 | -0.019 | 7.93e-297 | -0.007 | 1.82e-55 |
| ppo_warm | 3150 | -9.3 | 0 | -0.309 | 0 | -0.009 | 1.23e-65 | -0.020 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
