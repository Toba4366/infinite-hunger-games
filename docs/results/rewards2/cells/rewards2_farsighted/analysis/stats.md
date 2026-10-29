# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 7 against 0 of 75 | +0.093 | 0.0135 | yes |
| warm against cold | ppo_warm | ppo_cold | 1 against 1 of 75 | +0.000 | 1.0000 | no |
| against imitation | reinforce_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | reinforce_warm | imitation | 7 against 4 of 75 | +0.040 | 0.5330 | no |
| against imitation | ppo_cold | imitation | 1 against 4 of 75 | -0.040 | 0.3665 | no |
| against imitation | ppo_warm | imitation | 1 against 4 of 75 | -0.040 | 0.3665 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.022 | 1.5e-12 | -0.008 | 0 | +0.000 | 0.775 |
| reinforce_cold | 3150 | -7.8 | 1.24e-129 | -0.217 | 1.51e-73 | -0.008 | 1.26e-68 | +0.005 | 1.38e-116 |
| reinforce_warm | 3150 | -1.9 | 7.61e-63 | -0.155 | 1.32e-266 | +0.032 | 0 | -0.010 | 1.96e-225 |
| ppo_cold | 3150 | -11.0 | 0 | -0.481 | 0 | -0.012 | 8.33e-76 | +0.001 | 0.294 |
| ppo_warm | 3150 | -13.0 | 0 | -0.446 | 0 | -0.025 | 2.55e-279 | -0.005 | 4.16e-18 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
