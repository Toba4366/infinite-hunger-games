# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 11 / 75 | 0.147 | 0.084 to 0.244 |
| ppo_cold | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo_warm | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 11 against 0 of 75 | +0.147 | 0.0007 | yes |
| warm against cold | ppo_warm | ppo_cold | 6 against 14 of 75 | -0.107 | 0.0908 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 11 against 12 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 14 against 12 of 75 | +0.027 | 0.8296 | no |
| against imitation | ppo_warm | imitation | 6 against 12 of 75 | -0.080 | 0.2082 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.682 | 5.3e-07 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +1.4 | 8.74e-05 | -0.096 | 1.35e-50 | -0.046 | 2.67e-187 | -0.048 | 1.01e-97 |
| reinforce_warm | 436 | -0.7 | 0.678 | -0.110 | 0.00343 | +0.038 | 2.9e-88 | -0.055 | 2.38e-06 |
| ppo_cold | 823 | +20.4 | 3.34e-139 | +0.557 | 1.57e-232 | -0.131 | 1.46e-216 | -0.011 | 0.00236 |
| ppo_warm | 1150 | -0.9 | 0.0119 | -0.019 | 0.0195 | +0.064 | 0 | -0.024 | 1.6e-45 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
