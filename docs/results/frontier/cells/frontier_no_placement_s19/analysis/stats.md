# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 8 / 75 | 0.107 | 0.055 to 0.197 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 8 against 1 of 75 | +0.093 | 0.0335 | yes |
| against imitation | ppo_cold | imitation | 1 against 2 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 8 against 2 of 75 | +0.080 | 0.0976 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.049 | 3.71e-94 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -3.2 | 1.7e-75 | -0.166 | 2.58e-263 | -0.017 | 3.41e-213 | -0.013 | 5.58e-167 |
| ppo_warm | 3150 | -9.1 | 0 | -0.419 | 0 | -0.004 | 1.14e-18 | -0.024 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
