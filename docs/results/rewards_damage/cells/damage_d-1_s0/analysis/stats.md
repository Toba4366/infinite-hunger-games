# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 25 / 75 | 0.333 | 0.237 to 0.446 |
| ppo_cold | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo_warm | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 25 against 0 of 75 | +0.333 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 1 against 14 of 75 | -0.173 | 0.0005 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 25 against 12 of 75 | +0.173 | 0.0223 | yes |
| against imitation | ppo_cold | imitation | 14 against 12 of 75 | +0.027 | 0.8296 | no |
| against imitation | ppo_warm | imitation | 1 against 12 of 75 | -0.147 | 0.0023 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +4.041 | 9.95e-11 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +1.0 | 0.000565 | -0.022 | 1.34e-06 | -0.050 | 1.25e-262 | -0.026 | 8.32e-42 |
| reinforce_warm | 241 | +18.3 | 4.18e-05 | +0.205 | 0.023 | +0.074 | 2.26e-67 | -0.104 | 0.000454 |
| ppo_cold | 1150 | +15.7 | 5.36e-208 | +0.456 | 3.27e-236 | -0.096 | 2.88e-212 | -0.006 | 0.00519 |
| ppo_warm | 1150 | +1.8 | 3.09e-09 | +0.055 | 1.84e-18 | +0.062 | 0 | -0.014 | 2.74e-21 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
