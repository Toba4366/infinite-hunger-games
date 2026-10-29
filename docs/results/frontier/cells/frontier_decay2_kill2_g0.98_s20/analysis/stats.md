# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 6 / 75 | 0.080 | 0.037 to 0.164 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 6 of 75 | -0.053 | 0.2756 | no |
| against imitation | ppo_cold | imitation | 6 against 3 of 75 | +0.040 | 0.4942 | no |
| against imitation | ppo_warm | imitation | 2 against 3 of 75 | -0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.022 | 2.21e-11 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -6.8 | 4.55e-262 | -0.174 | 1.04e-157 | -0.021 | 1.94e-288 | -0.003 | 3.88e-11 |
| ppo_warm | 3150 | -8.6 | 9.76e-304 | -0.370 | 0 | +0.004 | 4.88e-12 | -0.017 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
