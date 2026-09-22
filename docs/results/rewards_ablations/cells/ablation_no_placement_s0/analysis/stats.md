# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 22 / 75 | 0.293 | 0.202 to 0.404 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 5 against 0 of 75 | +0.067 | 0.0583 | no |
| warm against cold | ppo_warm | ppo_cold | 3 against 22 of 75 | -0.253 | 0.0000 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 5 against 12 of 75 | -0.093 | 0.1203 | no |
| against imitation | ppo_cold | imitation | 22 against 12 of 75 | +0.133 | 0.0783 | no |
| against imitation | ppo_warm | imitation | 3 against 12 of 75 | -0.120 | 0.0266 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.647 | 6.09e-07 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +20.5 | 5.87e-307 | +0.295 | 6.62e-288 | -0.058 | 0 | -0.032 | 1.93e-42 |
| reinforce_warm | 1150 | +2.5 | 4.56e-10 | +0.011 | 0.164 | +0.014 | 2.73e-161 | -0.013 | 8.24e-09 |
| ppo_cold | 1150 | +18.2 | 3.76e-246 | +0.527 | 1.33e-310 | -0.098 | 8.55e-289 | -0.005 | 0.0139 |
| ppo_warm | 1150 | +1.1 | 9.29e-05 | +0.013 | 0.0153 | +0.060 | 0 | -0.021 | 3e-32 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
