# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 15 / 75 | 0.200 | 0.125 to 0.304 |
| ppo_cold | 16 / 75 | 0.213 | 0.136 to 0.319 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 15 against 0 of 75 | +0.200 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 5 against 16 of 75 | -0.147 | 0.0170 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |
| against imitation | ppo_cold | imitation | 16 against 12 of 75 | +0.053 | 0.5301 | no |
| against imitation | ppo_warm | imitation | 5 against 12 of 75 | -0.093 | 0.1203 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.566 | 3.15e-06 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +16.5 | 3.31e-199 | +0.231 | 7.95e-188 | -0.060 | 5.5e-229 | -0.031 | 1.01e-49 |
| reinforce_warm | 281 | +21.2 | 2.06e-08 | +0.212 | 0.00361 | +0.077 | 6.35e-60 | -0.114 | 2.02e-06 |
| ppo_cold | 901 | +22.0 | 2.61e-244 | +0.647 | 8.99e-290 | -0.164 | 0 | -0.000 | 0.904 |
| ppo_warm | 1150 | +1.2 | 2.51e-05 | +0.031 | 2.18e-06 | +0.064 | 0 | -0.024 | 2.5e-40 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
