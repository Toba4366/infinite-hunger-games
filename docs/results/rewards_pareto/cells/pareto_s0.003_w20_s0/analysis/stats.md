# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 15 / 75 | 0.200 | 0.125 to 0.304 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 2 against 0 of 75 | +0.027 | 0.4966 | no |
| warm against cold | ppo_warm | ppo_cold | 0 against 15 of 75 | -0.200 | 0.0000 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |
| against imitation | ppo_cold | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |
| against imitation | ppo_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.553 | 0.000188 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -1.1 | 0.00146 | -0.256 | 4.86e-179 | -0.051 | 5.39e-210 | -0.052 | 1.26e-95 |
| reinforce_warm | 1150 | +3.2 | 6.68e-22 | +0.003 | 0.669 | +0.030 | 0 | -0.010 | 2.55e-09 |
| ppo_cold | 993 | +11.6 | 6.67e-148 | +0.064 | 1.41e-21 | -0.089 | 1.96e-166 | -0.003 | 0.243 |
| ppo_warm | 1150 | +2.2 | 1.23e-13 | +0.016 | 0.0159 | +0.052 | 1.97e-216 | -0.017 | 3.16e-30 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
