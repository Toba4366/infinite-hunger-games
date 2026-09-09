# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 1 / 75 | 0.013 | 0.002 to 0.072 |
| reinforce_warm | 11 / 75 | 0.147 | 0.084 to 0.244 |
| ppo_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_warm | 15 / 75 | 0.200 | 0.125 to 0.304 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 11 against 1 of 75 | +0.133 | 0.0046 | yes |
| warm against cold | ppo_warm | ppo_cold | 15 against 0 of 75 | +0.200 | 0.0000 | yes |
| against imitation | reinforce_cold | imitation | 1 against 12 of 75 | -0.147 | 0.0023 | yes |
| against imitation | reinforce_warm | imitation | 11 against 12 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | ppo_warm | imitation | 15 against 12 of 75 | +0.040 | 0.6714 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +8.531 | 2.61e-09 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 3150 | +5.1 | 0 | +1.064 | 0 | -0.040 | 0 | +0.004 | 1.99e-20 |
| reinforce_warm | 3150 | +2.9 | 2.15e-230 | +0.463 | 0 | +0.017 | 0 | -0.000 | 0.839 |
| ppo_cold | 3150 | +3.2 | 1.74e-149 | +1.012 | 2.08e-249 | -0.012 | 2.96e-131 | +0.003 | 2.2e-11 |
| ppo_warm | 3150 | +6.1 | 0 | +1.514 | 0 | -0.000 | 0.17 | -0.009 | 1.07e-79 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
