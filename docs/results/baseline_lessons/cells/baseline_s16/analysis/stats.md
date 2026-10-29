# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 2 against 0 of 75 | +0.027 | 0.4966 | no |
| warm against cold | ppo_warm | ppo_cold | 5 against 4 of 75 | +0.013 | 1.0000 | no |
| against imitation | reinforce_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | reinforce_warm | imitation | 2 against 4 of 75 | -0.027 | 0.6811 | no |
| against imitation | ppo_cold | imitation | 4 against 4 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 5 against 4 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.022 | 6.89e-18 | -0.008 | 0 | +0.000 | 0.775 |
| reinforce_cold | 3150 | -7.8 | 8.49e-158 | -0.165 | 1.25e-84 | -0.022 | 3.3e-288 | +0.004 | 2.24e-124 |
| reinforce_warm | 3150 | -0.9 | 1.98e-13 | -0.081 | 4.34e-90 | +0.031 | 0 | -0.008 | 1.51e-135 |
| ppo_cold | 3150 | -8.3 | 1.17e-279 | -0.219 | 3.01e-181 | -0.034 | 0 | -0.005 | 1.45e-19 |
| ppo_warm | 3150 | -11.9 | 0 | -0.361 | 0 | -0.024 | 0 | -0.011 | 4.32e-131 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
