# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 12 / 75 | 0.160 | 0.094 to 0.259 |
| ppo_cold | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo_warm | 1 / 75 | 0.013 | 0.002 to 0.072 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 12 against 0 of 75 | +0.160 | 0.0003 | yes |
| warm against cold | ppo_warm | ppo_cold | 1 against 10 of 75 | -0.120 | 0.0090 | yes |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 12 against 12 of 75 | +0.000 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 10 against 12 of 75 | -0.027 | 0.8180 | no |
| against imitation | ppo_warm | imitation | 1 against 12 of 75 | -0.147 | 0.0023 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +1.895 | 0.000199 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +18.3 | 4.42e-228 | +0.260 | 1.43e-220 | -0.076 | 0 | -0.026 | 4.52e-40 |
| reinforce_warm | 264 | +0.3 | 0.934 | +0.109 | 0.142 | +0.060 | 2.29e-35 | -0.031 | 0.224 |
| ppo_cold | 858 | +11.9 | 9.81e-89 | +0.409 | 1.82e-187 | -0.136 | 5.27e-198 | -0.009 | 0.0102 |
| ppo_warm | 1150 | -0.0 | 0.966 | +0.024 | 3.93e-05 | +0.059 | 0 | -0.019 | 1.21e-36 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
