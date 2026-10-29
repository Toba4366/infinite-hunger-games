# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 5 of 75 | -0.027 | 0.7190 | no |
| against imitation | ppo_cold | imitation | 5 against 3 of 75 | +0.027 | 0.7190 | no |
| against imitation | ppo_warm | imitation | 3 against 3 of 75 | +0.000 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.032 | 2.19e-25 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -12.9 | 0 | -0.207 | 1.33e-203 | -0.005 | 2.64e-17 | +0.004 | 2.3e-15 |
| ppo_warm | 3150 | -3.9 | 2.01e-84 | -0.257 | 0 | +0.005 | 2.18e-32 | -0.021 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
