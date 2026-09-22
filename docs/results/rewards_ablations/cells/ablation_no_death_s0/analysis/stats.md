# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 20 / 75 | 0.267 | 0.180 to 0.376 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 0 against 20 of 75 | -0.267 | 0.0000 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 20 against 12 of 75 | +0.107 | 0.1623 | no |
| against imitation | ppo_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.968 | 2.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +1.6 | 5.04e-07 | -0.061 | 2.07e-43 | -0.045 | 6.87e-262 | -0.044 | 3.48e-73 |
| reinforce_warm | 803 | -1.8 | 0.000887 | -0.030 | 0.00273 | +0.017 | 4.81e-90 | -0.019 | 1.54e-06 |
| ppo_cold | 552 | +22.1 | 3.44e-113 | +0.489 | 1.89e-149 | -0.241 | 1.53e-165 | -0.011 | 0.164 |
| ppo_warm | 1150 | +0.8 | 0.00761 | +0.034 | 3.23e-10 | +0.055 | 8.92e-301 | -0.016 | 1.12e-25 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
