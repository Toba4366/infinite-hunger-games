# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 9 / 75 | 0.120 | 0.064 to 0.213 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 9 against 4 of 75 | +0.067 | 0.2451 | no |
| against imitation | ppo_cold | imitation | 4 against 3 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 9 against 3 of 75 | +0.080 | 0.1296 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.3 | 1.25e-40 | -0.041 | 1.12e-22 | -0.008 | 4.44e-305 | -0.000 | 0.0709 |
| ppo_cold | 3150 | -11.9 | 0 | -0.161 | 3.73e-129 | -0.009 | 7.23e-47 | +0.015 | 5.9e-229 |
| ppo_warm | 3150 | -4.5 | 9.16e-117 | -0.208 | 2.78e-259 | +0.001 | 0.0111 | -0.019 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
