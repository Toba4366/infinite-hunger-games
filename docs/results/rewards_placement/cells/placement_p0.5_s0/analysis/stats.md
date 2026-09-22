# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 13 / 75 | 0.173 | 0.104 to 0.274 |
| ppo_cold | 21 / 75 | 0.280 | 0.191 to 0.390 |
| ppo_warm | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 13 against 0 of 75 | +0.173 | 0.0001 | yes |
| warm against cold | ppo_warm | ppo_cold | 6 against 21 of 75 | -0.200 | 0.0024 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 13 against 12 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 21 against 12 of 75 | +0.120 | 0.1140 | no |
| against imitation | ppo_warm | imitation | 6 against 12 of 75 | -0.080 | 0.2082 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.794 | 3.35e-07 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +7.5 | 1.75e-121 | +0.040 | 6.59e-15 | -0.048 | 1.84e-196 | -0.037 | 3.6e-77 |
| reinforce_warm | 195 | -6.0 | 0.363 | -0.226 | 0.0895 | +0.095 | 1.54e-36 | -0.174 | 3.85e-05 |
| ppo_cold | 810 | +18.5 | 1.26e-102 | +0.580 | 3.9e-165 | -0.175 | 2.93e-319 | -0.008 | 0.0673 |
| ppo_warm | 1150 | -0.0 | 0.889 | +0.027 | 0.000172 | +0.059 | 0 | -0.018 | 4.49e-25 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
