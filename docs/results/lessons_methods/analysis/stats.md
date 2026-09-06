# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| genetic_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| genetic_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |
| neat | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_cold | 7 / 75 | 0.093 | 0.046 to 0.180 |
| reinforce_warm | 22 / 75 | 0.293 | 0.202 to 0.404 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | genetic_warm | genetic_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| warm against cold | reinforce_warm | reinforce_cold | 22 against 7 of 75 | +0.200 | 0.0033 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 1 of 75 | +0.013 | 1.0000 | no |
| against imitation | genetic_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | genetic_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | neat | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_cold | imitation | 7 against 12 of 75 | -0.067 | 0.3263 | no |
| against imitation | reinforce_warm | imitation | 22 against 12 of 75 | +0.133 | 0.0783 | no |
| against imitation | ppo_cold | imitation | 1 against 12 of 75 | -0.147 | 0.0023 | yes |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.236 | 7.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| genetic_cold | 3990 | +3.5 | 0 | +0.062 | 0 | +0.018 | 0 | -0.010 | 1.37e-101 |
| genetic_warm | 2270 | -0.1 | 0.0146 | +0.001 | 0.563 | -0.014 | 1.43e-276 | -0.003 | 1.83e-10 |
| neat | 4375 | +0.9 | 0 | +0.012 | 0 | -0.016 | 0 | +0.002 | 1.75e-08 |
| reinforce_cold | 7296 | +1.3 | 0 | +0.040 | 0 | -0.012 | 0 | -0.001 | 1.73e-12 |
| reinforce_warm | 52 | -248.9 | 0.000492 | -4.332 | 0.00255 | +0.309 | 1.96e-13 | -0.397 | 0.295 |
| ppo_cold | 150 | +36.9 | 1.28e-05 | +0.447 | 0.00181 | -0.730 | 2.75e-72 | -0.290 | 3.2e-05 |
| ppo_warm | 150 | -18.0 | 0.0525 | -0.726 | 0.000169 | +0.494 | 1.5e-81 | -0.385 | 1.69e-11 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
