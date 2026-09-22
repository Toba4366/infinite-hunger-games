# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo_cold | 25 / 75 | 0.333 | 0.237 to 0.446 |
| ppo_warm | 8 / 75 | 0.107 | 0.055 to 0.197 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 7 against 0 of 75 | +0.093 | 0.0135 | yes |
| warm against cold | ppo_warm | ppo_cold | 8 against 25 of 75 | -0.227 | 0.0014 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 7 against 12 of 75 | -0.067 | 0.3263 | no |
| against imitation | ppo_cold | imitation | 25 against 12 of 75 | +0.173 | 0.0223 | yes |
| against imitation | ppo_warm | imitation | 8 against 12 of 75 | -0.053 | 0.4720 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.660 | 3.04e-05 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +0.7 | 0.0198 | -0.104 | 2.59e-105 | -0.050 | 4.76e-248 | -0.043 | 3.78e-90 |
| reinforce_warm | 421 | +10.3 | 4.77e-09 | +0.247 | 2.87e-13 | +0.028 | 4.26e-26 | -0.001 | 0.963 |
| ppo_cold | 779 | +19.7 | 1.59e-96 | +0.417 | 1.17e-151 | -0.140 | 2.45e-185 | -0.001 | 0.854 |
| ppo_warm | 1150 | -1.1 | 0.00137 | -0.007 | 0.36 | +0.056 | 0 | -0.018 | 1.37e-16 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
