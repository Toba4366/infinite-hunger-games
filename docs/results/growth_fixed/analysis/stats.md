# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 17 / 75 | 0.227 | 0.147 to 0.333 |
| reinforce_warm | 22 / 75 | 0.293 | 0.202 to 0.404 |
| ppo_cold | 8 / 75 | 0.107 | 0.055 to 0.197 |
| ppo_warm | 4 / 75 | 0.053 | 0.021 to 0.129 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 22 against 17 of 75 | +0.067 | 0.4568 | no |
| warm against cold | ppo_warm | ppo_cold | 4 against 8 of 75 | -0.053 | 0.3675 | no |
| against imitation | reinforce_cold | imitation | 17 against 12 of 75 | +0.067 | 0.4086 | no |
| against imitation | reinforce_warm | imitation | 22 against 12 of 75 | +0.133 | 0.0783 | no |
| against imitation | ppo_cold | imitation | 8 against 12 of 75 | -0.053 | 0.4720 | no |
| against imitation | ppo_warm | imitation | 4 against 12 of 75 | -0.107 | 0.0614 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.236 | 7.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 2680 | +1.5 | 1.47e-19 | +0.055 | 5.08e-51 | -0.038 | 0 | -0.006 | 3.03e-17 |
| reinforce_warm | 115 | -9.3 | 0.577 | -0.129 | 0.682 | +0.133 | 5.43e-21 | -0.412 | 0.000173 |
| ppo_cold | 1429 | +6.0 | 8.16e-188 | +0.179 | 4.18e-289 | -0.048 | 3e-227 | -0.008 | 1.86e-06 |
| ppo_warm | 8150 | +0.5 | 7.12e-108 | +0.014 | 5.73e-168 | +0.003 | 0 | -0.000 | 1.98e-05 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
