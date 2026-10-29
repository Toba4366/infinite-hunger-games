# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 4 against 1 of 75 | +0.040 | 0.3665 | no |
| against imitation | ppo_cold | imitation | 1 against 5 of 75 | -0.053 | 0.2092 | no |
| against imitation | ppo_warm | imitation | 4 against 5 of 75 | -0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.018 | 1.56e-10 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -5.1 | 2.04e-138 | -0.123 | 3.16e-62 | -0.028 | 0 | -0.005 | 1.38e-20 |
| ppo_warm | 3150 | -1.4 | 2.58e-21 | -0.269 | 0 | +0.015 | 0 | -0.018 | 0 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
