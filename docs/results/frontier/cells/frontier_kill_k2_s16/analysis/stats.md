# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 7 against 4 of 75 | +0.040 | 0.5330 | no |
| against imitation | ppo_cold | imitation | 4 against 4 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 7 against 4 of 75 | +0.040 | 0.5330 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.026 | 9.28e-16 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -8.7 | 0 | -0.207 | 7.05e-170 | -0.034 | 0 | -0.005 | 9.37e-26 |
| ppo_warm | 3150 | -11.0 | 0 | -0.377 | 0 | -0.021 | 1.02e-243 | -0.015 | 2.71e-234 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
