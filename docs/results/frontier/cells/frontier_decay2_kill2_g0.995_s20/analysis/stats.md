# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 7 against 2 of 75 | +0.067 | 0.1663 | no |
| against imitation | ppo_cold | imitation | 2 against 3 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 7 against 3 of 75 | +0.053 | 0.3268 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.022 | 2.21e-11 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -12.0 | 0 | -0.180 | 2.7e-154 | -0.012 | 2.96e-72 | +0.016 | 2.83e-300 |
| ppo_warm | 3150 | -5.0 | 2.06e-156 | -0.280 | 0 | +0.002 | 3.17e-05 | -0.018 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
