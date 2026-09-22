# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 4 against 0 of 75 | +0.053 | 0.1200 | no |
| warm against cold | ppo_warm | ppo_cold | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |
| against imitation | ppo_cold | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.230 | 2.44e-05 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +17.5 | 1.69e-226 | +0.247 | 1.06e-212 | -0.059 | 1.1e-244 | -0.025 | 1.26e-34 |
| reinforce_warm | 1150 | +2.9 | 9.64e-15 | +0.080 | 4.5e-27 | +0.037 | 0 | -0.016 | 1.46e-14 |
| ppo_cold | 468 | +21.7 | 2.1e-57 | +0.428 | 5.45e-71 | -0.259 | 3.59e-109 | -0.028 | 0.00467 |
| ppo_warm | 1150 | +1.2 | 0.000122 | +0.065 | 1.09e-23 | +0.061 | 0 | -0.015 | 3.36e-24 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
