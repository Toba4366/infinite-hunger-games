# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_cold | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| warm against cold | ppo_warm | ppo_cold | 0 against 5 of 75 | -0.067 | 0.0583 | no |
| against imitation | reinforce_cold | imitation | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | reinforce_warm | imitation | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 5 against 0 of 75 | +0.067 | 0.0583 | no |
| against imitation | ppo_warm | imitation | 0 against 0 of 75 | +0.000 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 41 | +29.8 | 0.105 | +1.227 | 0.153 | -2.436 | 6.53e-18 | +1.010 | 0.009 |
| reinforce_cold | 1150 | +21.9 | 1.77e-239 | +0.316 | 1.75e-220 | -0.017 | 1.04e-13 | -0.045 | 5.86e-61 |
| reinforce_warm | 1065 | -0.9 | 0.000164 | -0.004 | 0.391 | +0.035 | 9.55e-279 | -0.011 | 2e-08 |
| ppo_cold | 1150 | +8.7 | 2.52e-21 | +0.332 | 2.15e-48 | -0.088 | 3.21e-139 | -0.024 | 8.98e-18 |
| ppo_warm | 1150 | -0.6 | 0.00915 | -0.020 | 4.85e-05 | +0.009 | 3.13e-36 | -0.037 | 2.27e-39 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
