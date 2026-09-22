# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 26 / 75 | 0.347 | 0.249 to 0.459 |
| ppo_cold | 11 / 75 | 0.147 | 0.084 to 0.244 |
| ppo_warm | 10 / 75 | 0.133 | 0.074 to 0.228 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 26 against 0 of 75 | +0.347 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 10 against 11 of 75 | -0.013 | 1.0000 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 26 against 12 of 75 | +0.187 | 0.0140 | yes |
| against imitation | ppo_cold | imitation | 11 against 12 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 10 against 12 of 75 | -0.027 | 0.8180 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.013 | 7.08e-05 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +2.0 | 5.39e-14 | -0.072 | 1.54e-44 | -0.055 | 9.5e-271 | -0.025 | 5.86e-54 |
| reinforce_warm | 195 | +25.4 | 0.000297 | +0.285 | 0.00665 | +0.108 | 9.2e-60 | -0.155 | 0.000137 |
| ppo_cold | 1150 | +6.4 | 5.69e-20 | +0.084 | 5.43e-17 | -0.083 | 1.66e-138 | -0.010 | 0.000743 |
| ppo_warm | 1150 | +3.6 | 8.36e-31 | +0.029 | 1.58e-07 | +0.043 | 2.02e-253 | -0.020 | 7.25e-24 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
