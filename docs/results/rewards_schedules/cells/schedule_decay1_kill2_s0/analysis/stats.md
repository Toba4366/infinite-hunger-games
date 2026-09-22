# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 27 / 75 | 0.360 | 0.261 to 0.473 |
| ppo_cold | 13 / 75 | 0.173 | 0.104 to 0.274 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 27 against 0 of 75 | +0.360 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 4 against 13 of 75 | -0.120 | 0.0368 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 27 against 12 of 75 | +0.200 | 0.0087 | yes |
| against imitation | ppo_cold | imitation | 13 against 12 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.602 | 2.55e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -0.9 | 0.0013 | -0.133 | 2.27e-178 | -0.062 | 1.37e-307 | -0.020 | 2.3e-33 |
| reinforce_warm | 168 | +7.4 | 0.34 | -0.350 | 0.0174 | +0.101 | 9.82e-30 | -0.161 | 0.00619 |
| ppo_cold | 585 | +18.3 | 4.79e-99 | +0.343 | 8.98e-112 | -0.205 | 1.36e-167 | +0.003 | 0.652 |
| ppo_warm | 1150 | +1.9 | 1.73e-10 | -0.019 | 0.00672 | +0.042 | 8.93e-283 | -0.013 | 6.47e-12 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
