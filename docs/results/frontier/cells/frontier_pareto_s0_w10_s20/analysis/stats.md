# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 1 against 4 of 75 | -0.040 | 0.3665 | no |
| against imitation | ppo_cold | imitation | 4 against 3 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 1 against 3 of 75 | -0.027 | 0.6199 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.016 | 1.15e-07 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -7.4 | 6.41e-256 | -0.146 | 1.43e-74 | -0.006 | 1.64e-26 | +0.000 | 0.644 |
| ppo_warm | 3150 | -6.6 | 3.51e-220 | -0.363 | 0 | +0.006 | 2.94e-34 | -0.019 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
