# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 9 / 75 | 0.120 | 0.064 to 0.213 |
| ppo_cold | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 9 against 0 of 75 | +0.120 | 0.0030 | yes |
| warm against cold | ppo_warm | ppo_cold | 4 against 14 of 75 | -0.133 | 0.0216 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 9 against 12 of 75 | -0.040 | 0.6388 | no |
| against imitation | ppo_cold | imitation | 14 against 12 of 75 | +0.027 | 0.8296 | no |
| against imitation | ppo_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.368 | 0.000114 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +0.2 | 0.628 | -0.160 | 8.19e-177 | -0.011 | 1.17e-18 | -0.040 | 2.38e-72 |
| reinforce_warm | 756 | +4.3 | 3.02e-12 | +0.115 | 5.63e-21 | +0.027 | 2.34e-100 | -0.008 | 0.0741 |
| ppo_cold | 1150 | +18.4 | 0 | +0.287 | 0 | -0.091 | 0 | -0.011 | 4.53e-07 |
| ppo_warm | 1150 | +2.8 | 2.39e-25 | +0.041 | 2.1e-11 | +0.044 | 4.49e-279 | -0.016 | 8.87e-16 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
