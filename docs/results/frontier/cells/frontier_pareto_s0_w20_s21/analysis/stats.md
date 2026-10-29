# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 1 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 1 against 5 of 75 | -0.053 | 0.2092 | no |
| against imitation | ppo_warm | imitation | 2 against 5 of 75 | -0.040 | 0.4419 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.023 | 3.54e-08 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -13.5 | 0 | -0.579 | 0 | -0.011 | 6.91e-71 | +0.010 | 9.85e-78 |
| ppo_warm | 3150 | -15.4 | 0 | -0.368 | 8.41e-252 | -0.036 | 3.15e-318 | +0.014 | 6.33e-185 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
