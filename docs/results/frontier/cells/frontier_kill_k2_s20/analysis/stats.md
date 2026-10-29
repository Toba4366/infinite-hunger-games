# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 4 against 1 of 75 | +0.040 | 0.3665 | no |
| against imitation | ppo_cold | imitation | 1 against 3 of 75 | -0.027 | 0.6199 | no |
| against imitation | ppo_warm | imitation | 4 against 3 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.034 | 4.46e-22 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -11.4 | 0 | -0.171 | 9.21e-144 | -0.009 | 1.85e-41 | +0.016 | 1.51e-296 |
| ppo_warm | 3150 | -4.4 | 1.48e-105 | -0.231 | 0 | -0.002 | 4.05e-09 | -0.018 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
