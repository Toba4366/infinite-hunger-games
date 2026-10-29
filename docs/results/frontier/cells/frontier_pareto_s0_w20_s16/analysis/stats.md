# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 6 / 75 | 0.080 | 0.037 to 0.164 |
| ppo_warm | 3 / 75 | 0.040 | 0.014 to 0.111 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 3 against 6 of 75 | -0.040 | 0.4942 | no |
| against imitation | ppo_cold | imitation | 6 against 4 of 75 | +0.027 | 0.7453 | no |
| against imitation | ppo_warm | imitation | 3 against 4 of 75 | -0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.014 | 0.000306 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -7.1 | 1.08e-223 | -0.302 | 3.08e-142 | -0.019 | 1.04e-210 | -0.003 | 1.8e-14 |
| ppo_warm | 3150 | -7.0 | 1.69e-238 | -0.616 | 0 | +0.003 | 5.42e-11 | -0.018 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
