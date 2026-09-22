# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| reinforce_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_warm | 13 / 75 | 0.173 | 0.104 to 0.274 |
| ppo_cold | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo_warm | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | reinforce_warm | reinforce_cold | 13 against 0 of 75 | +0.173 | 0.0001 | yes |
| warm against cold | ppo_warm | ppo_cold | 6 against 14 of 75 | -0.107 | 0.0908 | no |
| against imitation | reinforce_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | reinforce_warm | imitation | 13 against 12 of 75 | +0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 14 against 12 of 75 | +0.027 | 0.8296 | no |
| against imitation | ppo_warm | imitation | 6 against 12 of 75 | -0.080 | 0.2082 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +2.431 | 4.7e-05 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| reinforce_cold | 1150 | +16.8 | 5.19e-205 | +0.229 | 6.01e-169 | -0.046 | 7.57e-145 | -0.026 | 1.24e-34 |
| reinforce_warm | 147 | -28.7 | 0.00538 | +0.051 | 0.827 | +0.098 | 9.13e-20 | -0.182 | 0.0049 |
| ppo_cold | 761 | +15.6 | 5.31e-52 | +0.476 | 1.15e-78 | -0.193 | 3.16e-235 | -0.015 | 0.00119 |
| ppo_warm | 1150 | +1.1 | 4.12e-05 | +0.056 | 3.32e-15 | +0.049 | 0 | -0.011 | 2.29e-07 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
