# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 23 / 75 | 0.307 | 0.214 to 0.418 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 4 against 0 of 75 | +0.053 | 0.1200 | no |
| warm against cold | ppo_warm | ppo_cold | 4 against 23 of 75 | -0.253 | 0.0001 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |
| against imitation | ppo_cold | imitation | 23 against 12 of 75 | +0.147 | 0.0526 | no |
| against imitation | ppo_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.115 | 0.000718 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -4.8 | 3.53e-20 | -0.270 | 2.7e-216 | -0.040 | 2.28e-160 | -0.046 | 5.75e-76 |
| reinforce_warm | 1150 | +3.2 | 6.92e-23 | +0.072 | 1.16e-19 | +0.004 | 1.79e-12 | -0.010 | 4.4e-07 |
| ppo_cold | 1080 | +16.7 | 9.75e-248 | +0.238 | 4.44e-173 | -0.082 | 1.97e-226 | +0.002 | 0.396 |
| ppo_warm | 1150 | +1.7 | 1.68e-11 | +0.078 | 4.35e-17 | +0.032 | 7.16e-95 | -0.004 | 0.0441 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
