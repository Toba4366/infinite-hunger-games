# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 21 / 75 | 0.280 | 0.191 to 0.390 |
| ppo_cold | 18 / 75 | 0.240 | 0.158 to 0.348 |
| ppo_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 21 against 0 of 75 | +0.280 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 12 against 18 of 75 | -0.080 | 0.3075 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 21 against 12 of 75 | +0.120 | 0.1140 | no |
| against imitation | ppo_cold | imitation | 18 against 12 of 75 | +0.080 | 0.3075 | no |
| against imitation | ppo_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.236 | 7.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +16.8 | 7.37e-211 | +0.235 | 3.17e-201 | -0.049 | 5.21e-187 | -0.024 | 3.44e-30 |
| reinforce_warm | 516 | +4.4 | 8.17e-05 | +0.186 | 3.12e-12 | +0.049 | 1.57e-129 | -0.018 | 0.0343 |
| ppo_cold | 909 | +21.8 | 7.76e-205 | +0.668 | 1.9e-261 | -0.153 | 9.31e-280 | -0.010 | 0.0011 |
| ppo_warm | 1150 | +0.3 | 0.426 | +0.032 | 0.000193 | +0.062 | 1.91e-303 | -0.018 | 2.58e-30 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
