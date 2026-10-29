# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 0 against 5 of 75 | -0.067 | 0.0583 | no |
| against imitation | ppo_warm | imitation | 0 against 5 of 75 | -0.067 | 0.0583 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.014 | 8.4e-11 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -11.7 | 0 | -0.170 | 2.6e-183 | -0.019 | 0 | +0.008 | 9.66e-224 |
| ppo_warm | 3150 | -14.8 | 0 | -0.073 | 1.47e-100 | -0.033 | 0 | +0.015 | 1.1e-257 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
