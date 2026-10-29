# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_warm | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 1 against 2 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 2 against 4 of 75 | -0.027 | 0.6811 | no |
| against imitation | ppo_warm | imitation | 1 against 4 of 75 | -0.040 | 0.3665 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.019 | 7.09e-12 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -6.6 | 9.49e-271 | -0.194 | 1.77e-183 | -0.012 | 1.41e-128 | -0.013 | 5.29e-167 |
| ppo_warm | 3150 | -7.7 | 1.93e-242 | -0.386 | 0 | +0.004 | 3.35e-09 | -0.019 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
