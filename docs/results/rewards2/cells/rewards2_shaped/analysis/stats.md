# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 6 / 75 | 0.080 | 0.037 to 0.164 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 6 against 0 of 75 | +0.080 | 0.0282 | yes |
| warm against cold | ppo_warm | ppo_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | reinforce_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | reinforce_warm | imitation | 6 against 4 of 75 | +0.027 | 0.7453 | no |
| against imitation | ppo_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | ppo_warm | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.112 | 2.67e-74 | -0.008 | 0 | +0.000 | 0.775 |
| reinforce_cold | 3150 | -7.4 | 3.56e-186 | +0.347 | 1.26e-12 | -0.059 | 0 | +0.008 | 4.49e-249 |
| reinforce_warm | 2022 | -9.5 | 1.06e-98 | -1.447 | 1.22e-130 | +0.005 | 2.84e-78 | -0.024 | 3.77e-184 |
| ppo_cold | 3150 | -6.7 | 3.97e-240 | -1.198 | 1.26e-139 | -0.012 | 2.52e-118 | -0.001 | 0.0743 |
| ppo_warm | 3150 | -11.3 | 0 | -2.799 | 0 | +0.013 | 0 | -0.003 | 8.12e-17 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
