# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 1 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 1 against 3 of 75 | -0.027 | 0.6199 | no |
| against imitation | ppo_warm | imitation | 2 against 3 of 75 | -0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | +0.2 | 0.0816 | +0.005 | 0.0853 | -0.008 | 6.31e-304 | +0.000 | 0.0275 |
| ppo_cold | 3150 | -10.4 | 0 | -0.318 | 7.19e-317 | -0.034 | 0 | -0.007 | 3.95e-42 |
| ppo_warm | 3150 | -4.2 | 9.33e-97 | -0.236 | 0 | +0.014 | 2.3e-273 | -0.019 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
