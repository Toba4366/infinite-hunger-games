# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 11 / 75 | 0.147 | 0.084 to 0.244 |
| ppo_cold | 22 / 75 | 0.293 | 0.202 to 0.404 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 11 against 0 of 75 | +0.147 | 0.0007 | yes |
| warm against cold | ppo_warm | ppo_cold | 5 against 22 of 75 | -0.227 | 0.0005 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 11 against 12 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 22 against 12 of 75 | +0.133 | 0.0783 | no |
| against imitation | ppo_warm | imitation | 5 against 12 of 75 | -0.093 | 0.1203 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.261 | 0.000459 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -2.8 | 7.74e-10 | -0.292 | 3.01e-252 | -0.058 | 8.44e-247 | -0.053 | 6.17e-71 |
| reinforce_warm | 447 | -10.3 | 9.89e-11 | -0.217 | 1.29e-10 | +0.028 | 1.35e-43 | -0.071 | 3.51e-11 |
| ppo_cold | 759 | +24.1 | 1.26e-138 | +0.247 | 1.93e-79 | -0.132 | 7.55e-163 | -0.007 | 0.107 |
| ppo_warm | 1150 | -0.5 | 0.0509 | -0.031 | 2.57e-05 | +0.065 | 5.6e-316 | -0.026 | 5.76e-48 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
