# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 2 against 10 of 75 | -0.107 | 0.0312 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 10 against 12 of 75 | -0.027 | 0.8180 | no |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.682 | 5.3e-07 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 3150 | +0.9 | 1.02e-71 | -0.000 | 0.592 | -0.011 | 1.33e-238 | -0.009 | 4.41e-123 |
| reinforce_warm | 709 | +9.5 | 1.58e-38 | -0.009 | 0.611 | +0.033 | 3.32e-151 | -0.072 | 5.56e-31 |
| ppo_cold | 3150 | +4.9 | 6.22e-311 | +0.161 | 0 | -0.036 | 0 | +0.006 | 2.92e-40 |
| ppo_warm | 3150 | +1.5 | 1.17e-126 | +0.031 | 9.58e-119 | +0.017 | 0 | -0.003 | 5.95e-22 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
