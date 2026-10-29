# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 0 of 75 | +0.040 | 0.2450 | no |
| against imitation | ppo_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | ppo_warm | imitation | 3 against 4 of 75 | -0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.019 | 7.09e-12 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -14.2 | 0 | -0.262 | 7.9e-215 | -0.007 | 2.83e-47 | +0.008 | 3.38e-60 |
| ppo_warm | 3150 | -13.7 | 0 | -0.382 | 0 | -0.027 | 0 | -0.006 | 6.05e-37 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
