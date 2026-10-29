# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo_cold | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo_warm | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 7 against 7 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 7 against 5 of 75 | +0.027 | 0.7648 | no |
| against imitation | ppo_warm | imitation | 7 against 5 of 75 | +0.027 | 0.7648 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.5 | 2.29e-08 | -0.018 | 6.63e-14 | -0.008 | 3.77e-319 | -0.001 | 0.000259 |
| ppo_cold | 3150 | -7.6 | 0 | -0.221 | 6.89e-226 | +0.001 | 0.0494 | -0.002 | 3.69e-07 |
| ppo_warm | 3150 | -14.8 | 0 | -0.523 | 0 | -0.036 | 0 | -0.012 | 1.83e-125 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
