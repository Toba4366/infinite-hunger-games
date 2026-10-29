# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 0 against 1 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 1 against 4 of 75 | -0.040 | 0.3665 | no |
| against imitation | ppo_warm | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.014 | 2.11e-08 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -7.5 | 2.19e-228 | -0.090 | 6.62e-35 | -0.006 | 1.13e-30 | -0.000 | 0.913 |
| ppo_warm | 3150 | -8.7 | 1.04e-291 | -0.349 | 0 | -0.007 | 7.17e-30 | -0.018 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
