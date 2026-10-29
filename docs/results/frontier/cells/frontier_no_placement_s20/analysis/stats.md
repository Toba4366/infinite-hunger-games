# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_warm | 9 / 75 | 0.120 | 0.064 to 0.213 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 9 against 5 of 75 | +0.053 | 0.4007 | no |
| against imitation | ppo_cold | imitation | 5 against 3 of 75 | +0.027 | 0.7190 | no |
| against imitation | ppo_warm | imitation | 9 against 3 of 75 | +0.080 | 0.1296 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.019 | 1.5e-12 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -13.8 | 0 | -0.264 | 1.89e-305 | -0.002 | 0.0101 | +0.011 | 1.84e-122 |
| ppo_warm | 3150 | -4.9 | 1.45e-131 | -0.273 | 0 | -0.001 | 0.136 | -0.020 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
