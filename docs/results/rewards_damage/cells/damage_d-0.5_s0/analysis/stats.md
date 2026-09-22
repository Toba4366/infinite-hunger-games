# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 18 / 75 | 0.240 | 0.158 to 0.348 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 4 against 18 of 75 | -0.187 | 0.0021 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 18 against 12 of 75 | +0.080 | 0.3075 | no |
| against imitation | ppo_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +4.444 | 4.52e-12 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +1.4 | 8.72e-07 | -0.075 | 3.16e-60 | -0.051 | 3.38e-212 | -0.041 | 5.58e-68 |
| reinforce_warm | 413 | +2.9 | 0.0687 | +0.004 | 0.914 | +0.033 | 9.69e-39 | -0.025 | 0.0469 |
| ppo_cold | 632 | +37.8 | 1.04e-194 | +1.110 | 3.08e-238 | -0.211 | 2.55e-168 | -0.009 | 0.18 |
| ppo_warm | 1150 | +1.4 | 1.1e-06 | +0.039 | 4.06e-10 | +0.062 | 0 | -0.016 | 9.69e-23 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
