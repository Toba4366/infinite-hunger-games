# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 7 against 4 of 75 | +0.040 | 0.5330 | no |
| against imitation | ppo_cold | imitation | 4 against 5 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 7 against 5 of 75 | +0.027 | 0.7648 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.022 | 6.53e-14 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -7.7 | 2.52e-311 | -0.196 | 4.93e-169 | -0.003 | 6.62e-09 | -0.004 | 4.2e-11 |
| ppo_warm | 3150 | -14.6 | 0 | -0.477 | 0 | -0.032 | 0 | -0.012 | 8.97e-144 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
