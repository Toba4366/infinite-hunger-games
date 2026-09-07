# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_warm | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 2 against 12 of 75 | -0.133 | 0.0092 | yes |
| against imitation | ppo_cold | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_warm | imitation | 2 against 12 of 75 | -0.133 | 0.0092 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.236 | 7.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| ppo_cold | 1761 | +4.9 | 1.35e-218 | +0.139 | 4.23e-308 | -0.041 | 6.96e-312 | -0.004 | 0.000244 |
| ppo_warm | 16150 | +0.2 | 4.43e-129 | +0.010 | 0 | +0.001 | 0 | +0.000 | 6.18e-11 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
