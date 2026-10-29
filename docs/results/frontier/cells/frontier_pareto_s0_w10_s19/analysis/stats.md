# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 0 of 75 | +0.040 | 0.2450 | no |
| against imitation | ppo_cold | imitation | 0 against 2 of 75 | -0.027 | 0.4966 | no |
| against imitation | ppo_warm | imitation | 3 against 2 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.045 | 1.02e-65 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -14.8 | 0 | -0.439 | 0 | -0.009 | 1.05e-53 | +0.002 | 2.23e-07 |
| ppo_warm | 3150 | -8.1 | 1.08e-256 | -0.326 | 0 | -0.004 | 5.09e-12 | -0.014 | 5.55e-213 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
