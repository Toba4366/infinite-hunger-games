# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 18 / 75 | 0.240 | 0.158 to 0.348 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 8 / 75 | 0.107 | 0.055 to 0.197 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 8 against 4 of 75 | +0.053 | 0.3675 | no |
| against imitation | reinforce_cold | imitation | 0 against 18 of 75 | -0.240 | 0.0000 | yes |
| against imitation | reinforce_warm | imitation | 12 against 18 of 75 | -0.080 | 0.3075 | no |
| against imitation | ppo_cold | imitation | 4 against 18 of 75 | -0.187 | 0.0021 | yes |
| against imitation | ppo_warm | imitation | 8 against 18 of 75 | -0.133 | 0.0508 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 172 | +21.1 | 4.3e-06 | +0.431 | 0.00357 | -0.490 | 2.91e-41 | +0.128 | 0.014 |
| reinforce_cold | 1150 | +21.6 | 4.91e-250 | +0.301 | 5.8e-228 | -0.047 | 7.92e-140 | -0.050 | 7.75e-83 |
| reinforce_warm | 1074 | +0.9 | 0.000735 | -0.004 | 0.363 | +0.012 | 1.46e-84 | -0.015 | 3.36e-16 |
| ppo_cold | 1150 | +7.9 | 2.07e-21 | +0.301 | 3.58e-43 | -0.093 | 5.99e-151 | -0.029 | 1.28e-22 |
| ppo_warm | 1150 | +1.0 | 1.32e-05 | -0.001 | 0.876 | +0.012 | 2.79e-50 | -0.036 | 9.91e-56 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
