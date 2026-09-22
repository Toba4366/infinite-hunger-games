# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.302 | 8.06e-06 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +3.8 | 2.09e-37 | -0.017 | 0.000101 | -0.068 | 6.49e-308 | -0.021 | 2.1e-40 |
| reinforce_warm | 401 | +4.4 | 0.0107 | -0.163 | 7.22e-07 | +0.046 | 5.95e-83 | -0.043 | 0.000914 |
| ppo_cold | 856 | +21.2 | 1.06e-143 | +0.504 | 4.38e-155 | -0.147 | 4.72e-281 | +0.008 | 0.0251 |
| ppo_warm | 1150 | +2.6 | 3.88e-17 | +0.052 | 5.66e-21 | +0.052 | 4.92e-298 | -0.015 | 7.42e-25 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
