# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |
| against imitation | ppo_warm | imitation | 0 against 4 of 75 | -0.053 | 0.1200 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.013 | 1.53e-10 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -12.3 | 0 | -0.189 | 2.76e-206 | -0.012 | 2.21e-168 | +0.015 | 0 |
| ppo_warm | 3150 | -15.1 | 0 | -0.102 | 4.44e-165 | -0.031 | 7.32e-267 | +0.010 | 7.72e-96 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
