# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_warm | 8 / 75 | 0.107 | 0.055 to 0.197 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 8 against 5 of 75 | +0.040 | 0.5633 | no |
| against imitation | ppo_cold | imitation | 5 against 2 of 75 | +0.040 | 0.4419 | no |
| against imitation | ppo_warm | imitation | 8 against 2 of 75 | +0.080 | 0.0976 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.060 | 4.94e-92 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -3.8 | 5.6e-112 | -0.159 | 1.31e-218 | -0.013 | 1.5e-158 | -0.012 | 1.16e-148 |
| ppo_warm | 3150 | -8.9 | 0 | -0.383 | 0 | -0.005 | 6.03e-21 | -0.022 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
