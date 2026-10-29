# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 4 against 0 of 75 | +0.053 | 0.1200 | no |
| against imitation | ppo_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | ppo_warm | imitation | 4 against 4 of 75 | +0.000 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.016 | 3.12e-12 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -10.9 | 0 | -0.345 | 8.59e-310 | -0.037 | 0 | +0.002 | 1.86e-06 |
| ppo_warm | 3150 | -12.1 | 0 | -0.402 | 0 | -0.024 | 3.46e-322 | -0.010 | 2.3e-97 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
