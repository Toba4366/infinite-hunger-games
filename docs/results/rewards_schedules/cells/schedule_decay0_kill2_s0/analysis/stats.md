# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 15 / 75 | 0.200 | 0.125 to 0.304 |
| ppo_cold | 21 / 75 | 0.280 | 0.191 to 0.390 |
| ppo_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 15 against 0 of 75 | +0.200 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 7 against 21 of 75 | -0.187 | 0.0057 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |
| against imitation | ppo_cold | imitation | 21 against 12 of 75 | +0.120 | 0.1140 | no |
| against imitation | ppo_warm | imitation | 7 against 12 of 75 | -0.067 | 0.3263 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +4.535 | 6.67e-10 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +16.8 | 2.54e-226 | +0.232 | 3.06e-200 | -0.042 | 1.11e-223 | -0.025 | 1.1e-34 |
| reinforce_warm | 111 | -42.3 | 0.00926 | -1.343 | 6.08e-06 | +0.213 | 1.46e-39 | -0.433 | 6.41e-05 |
| ppo_cold | 626 | +17.7 | 7.24e-114 | +0.417 | 1.15e-140 | -0.206 | 5.78e-200 | -0.016 | 0.0111 |
| ppo_warm | 1150 | +1.6 | 5.42e-08 | +0.056 | 1.77e-13 | +0.038 | 1.41e-238 | -0.011 | 2.25e-08 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
