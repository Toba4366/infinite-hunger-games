# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_warm | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 6 against 12 of 75 | -0.080 | 0.2082 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 6 against 12 of 75 | -0.080 | 0.2082 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +1.997 | 4.94e-05 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | -0.8 | 0.0335 | -0.066 | 2.32e-49 | -0.023 | 1.36e-41 | -0.048 | 5.68e-88 |
| reinforce_warm | 441 | +0.2 | 0.921 | -0.221 | 2.4e-13 | +0.029 | 2.63e-44 | -0.056 | 4e-07 |
| ppo_cold | 1150 | +7.7 | 1.28e-57 | +0.136 | 3.01e-45 | -0.074 | 5.6e-132 | -0.018 | 3.78e-15 |
| ppo_warm | 1150 | +0.7 | 0.00896 | +0.001 | 0.904 | +0.053 | 0 | -0.023 | 6.69e-44 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
