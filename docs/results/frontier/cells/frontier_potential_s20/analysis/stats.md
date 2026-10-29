# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 0 against 3 of 75 | -0.040 | 0.2450 | no |
| against imitation | ppo_warm | imitation | 0 against 3 of 75 | -0.040 | 0.2450 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.020 | 2.22e-16 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -12.8 | 0 | -0.198 | 4.74e-220 | -0.014 | 3.93e-266 | +0.007 | 3.53e-122 |
| ppo_warm | 3150 | -15.1 | 0 | -0.090 | 4.2e-98 | -0.033 | 0 | +0.012 | 1.8e-121 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
