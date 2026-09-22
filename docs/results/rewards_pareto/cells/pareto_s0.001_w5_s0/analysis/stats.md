# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 18 / 75 | 0.240 | 0.158 to 0.348 |
| ppo_cold | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 18 against 0 of 75 | +0.240 | 0.0000 | yes |
| warm against cold | ppo_warm | ppo_cold | 0 against 10 of 75 | -0.133 | 0.0014 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 18 against 12 of 75 | +0.080 | 0.3075 | no |
| against imitation | ppo_cold | imitation | 10 against 12 of 75 | -0.027 | 0.8180 | no |
| against imitation | ppo_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +1.922 | 4.2e-05 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +0.9 | 0.00327 | -0.087 | 3.4e-118 | -0.048 | 4.85e-173 | -0.035 | 7.24e-58 |
| reinforce_warm | 248 | +5.6 | 0.185 | +0.064 | 0.254 | +0.073 | 2.27e-60 | -0.107 | 0.00018 |
| ppo_cold | 456 | +36.2 | 7.27e-78 | +0.674 | 1.18e-134 | -0.204 | 4.71e-75 | -0.010 | 0.347 |
| ppo_warm | 1150 | +0.0 | 0.932 | +0.022 | 5.31e-08 | +0.056 | 0 | -0.017 | 3.66e-26 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
