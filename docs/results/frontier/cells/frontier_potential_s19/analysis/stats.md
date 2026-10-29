# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 0 against 2 of 75 | -0.027 | 0.4966 | no |
| against imitation | ppo_warm | imitation | 0 against 2 of 75 | -0.027 | 0.4966 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -1.6 | 4.17e-68 | -0.039 | 1.5e-79 | -0.007 | 6.74e-295 | -0.001 | 1.76e-13 |
| ppo_cold | 3150 | -11.9 | 0 | -0.199 | 1.53e-231 | -0.005 | 1.81e-29 | +0.004 | 5.4e-35 |
| ppo_warm | 3150 | -15.2 | 0 | -0.091 | 8.25e-97 | -0.019 | 5.21e-156 | +0.010 | 4.49e-118 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
