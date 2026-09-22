# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 16 / 75 | 0.213 | 0.136 to 0.319 |
| ppo_cold | 8 / 75 | 0.107 | 0.055 to 0.197 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 16 against 0 of 75 | +0.213 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 5 against 8 of 75 | -0.040 | 0.5633 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 16 against 12 of 75 | +0.053 | 0.5301 | no |
| against imitation | ppo_cold | imitation | 8 against 12 of 75 | -0.053 | 0.4720 | no |
| against imitation | ppo_warm | imitation | 5 against 12 of 75 | -0.093 | 0.1203 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.493 | 1.98e-06 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +1.1 | 0.000604 | -0.055 | 3.82e-25 | -0.045 | 6.95e-186 | -0.047 | 4.17e-92 |
| reinforce_warm | 112 | +8.1 | 0.651 | -0.323 | 0.327 | +0.207 | 2.27e-27 | -0.227 | 0.036 |
| ppo_cold | 1150 | +11.2 | 1.49e-170 | +0.187 | 1.96e-169 | -0.055 | 4.21e-131 | -0.012 | 7.32e-09 |
| ppo_warm | 1150 | +2.6 | 4.32e-19 | +0.013 | 0.0051 | +0.044 | 3.14e-250 | -0.021 | 1.41e-39 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
