# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 23 / 75 | 0.307 | 0.214 to 0.418 |
| ppo_cold | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo_warm | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 23 against 0 of 75 | +0.307 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 1 against 14 of 75 | -0.173 | 0.0005 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 23 against 12 of 75 | +0.147 | 0.0526 | no |
| against imitation | ppo_cold | imitation | 14 against 12 of 75 | +0.027 | 0.8296 | no |
| against imitation | ppo_warm | imitation | 1 against 12 of 75 | -0.147 | 0.0023 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +4.577 | 3.25e-10 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +16.6 | 4.49e-199 | +0.236 | 5.49e-186 | -0.069 | 1.1e-254 | -0.027 | 3.06e-43 |
| reinforce_warm | 519 | -2.0 | 0.116 | +0.177 | 2.79e-10 | +0.010 | 8.32e-10 | -0.038 | 9.16e-06 |
| ppo_cold | 685 | +14.3 | 4.24e-106 | +0.390 | 2.15e-169 | -0.160 | 8.42e-171 | -0.011 | 0.0521 |
| ppo_warm | 775 | +3.7 | 2.72e-13 | +0.105 | 3.55e-15 | +0.056 | 6.93e-140 | -0.023 | 1.58e-07 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
