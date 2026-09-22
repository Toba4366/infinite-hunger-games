# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 15 / 75 | 0.200 | 0.125 to 0.304 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 18 / 75 | 0.240 | 0.158 to 0.348 |
| ppo_cold | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 18 against 0 of 75 | +0.240 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 14 of 75 | -0.160 | 0.0025 | yes |
| against imitation | reinforce_cold | imitation | 0 against 15 of 75 | -0.200 | 0.0000 | yes |
| against imitation | reinforce_warm | imitation | 18 against 15 of 75 | +0.040 | 0.6938 | no |
| against imitation | ppo_cold | imitation | 14 against 15 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 2 against 15 of 75 | -0.173 | 0.0013 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 78 | +47.9 | 4.41e-06 | +1.816 | 2.64e-05 | -1.243 | 9.38e-26 | +0.567 | 0.000568 |
| reinforce_cold | 1150 | +20.4 | 1.21e-240 | +0.280 | 1.17e-221 | -0.048 | 7.97e-133 | -0.040 | 1.8e-65 |
| reinforce_warm | 138 | -3.0 | 0.793 | -0.259 | 0.235 | +0.048 | 5.34e-08 | -0.303 | 3.99e-05 |
| ppo_cold | 1150 | +16.8 | 5.3e-192 | +0.477 | 4.8e-225 | -0.117 | 2.19e-294 | -0.005 | 0.0168 |
| ppo_warm | 1150 | +0.6 | 0.0524 | +0.031 | 1.46e-05 | +0.036 | 3.41e-202 | -0.017 | 4.7e-23 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
