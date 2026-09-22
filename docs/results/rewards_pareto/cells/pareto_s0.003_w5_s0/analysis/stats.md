# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 17 / 75 | 0.227 | 0.147 to 0.333 |
| ppo_cold | 17 / 75 | 0.227 | 0.147 to 0.333 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 17 against 0 of 75 | +0.227 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 17 of 75 | -0.200 | 0.0003 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 17 against 12 of 75 | +0.067 | 0.4086 | no |
| against imitation | ppo_cold | imitation | 17 against 12 of 75 | +0.067 | 0.4086 | no |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.214 | 8.01e-06 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +2.9 | 1.09e-24 | -0.074 | 6.21e-79 | -0.038 | 2.36e-94 | -0.034 | 1.99e-56 |
| reinforce_warm | 480 | +4.9 | 0.00147 | +0.077 | 0.0022 | +0.041 | 5.79e-65 | -0.042 | 2.28e-06 |
| ppo_cold | 952 | +18.4 | 5.62e-225 | +0.362 | 7.01e-298 | -0.080 | 1.38e-154 | -0.006 | 0.0555 |
| ppo_warm | 1150 | +2.1 | 1e-14 | +0.046 | 1.56e-20 | +0.044 | 1.43e-282 | -0.022 | 3.52e-30 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
