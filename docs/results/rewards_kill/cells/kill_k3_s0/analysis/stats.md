# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 15 / 75 | 0.200 | 0.125 to 0.304 |
| ppo_warm | 11 / 75 | 0.147 | 0.084 to 0.244 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 4 against 0 of 75 | +0.053 | 0.1200 | no |
| warm against cold | ppo_warm | ppo_cold | 11 against 15 of 75 | -0.053 | 0.5182 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |
| against imitation | ppo_cold | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |
| against imitation | ppo_warm | imitation | 11 against 12 of 75 | -0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +5.918 | 1.21e-11 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -1.4 | 1.06e-06 | -0.004 | 0.414 | -0.065 | 0 | -0.034 | 1.79e-63 |
| reinforce_warm | 1017 | +0.9 | 0.0406 | +0.137 | 5.28e-32 | +0.010 | 6.2e-61 | -0.011 | 1.94e-05 |
| ppo_cold | 448 | +13.5 | 4.15e-33 | +0.284 | 4.89e-36 | -0.316 | 1.45e-184 | -0.018 | 0.108 |
| ppo_warm | 1150 | +0.6 | 0.032 | +0.056 | 4.29e-12 | +0.041 | 1.12e-240 | -0.013 | 2.77e-11 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
