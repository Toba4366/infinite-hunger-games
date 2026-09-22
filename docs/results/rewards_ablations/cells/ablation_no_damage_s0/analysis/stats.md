# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 17 / 75 | 0.227 | 0.147 to 0.333 |
| ppo_cold | 15 / 75 | 0.200 | 0.125 to 0.304 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 17 against 0 of 75 | +0.227 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 15 of 75 | -0.173 | 0.0013 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 17 against 12 of 75 | +0.067 | 0.4086 | no |
| against imitation | ppo_cold | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +4.847 | 2.71e-13 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +4.0 | 2.83e-35 | +0.004 | 0.371 | -0.062 | 1.27e-279 | -0.027 | 6.06e-45 |
| reinforce_warm | 488 | -6.6 | 1.28e-05 | -0.062 | 0.0328 | +0.033 | 8.92e-65 | -0.041 | 1.22e-05 |
| ppo_cold | 479 | +39.7 | 4.03e-105 | +0.990 | 6.52e-183 | -0.279 | 1.65e-167 | -0.011 | 0.249 |
| ppo_warm | 1150 | +1.9 | 4.3e-13 | +0.063 | 2.31e-21 | +0.048 | 1.98e-296 | -0.018 | 2.33e-18 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
