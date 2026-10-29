# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 5 against 7 of 75 | -0.027 | 0.7648 | no |
| against imitation | ppo_cold | imitation | 7 against 4 of 75 | +0.040 | 0.5330 | no |
| against imitation | ppo_warm | imitation | 5 against 4 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.021 | 4e-15 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -8.2 | 8.7e-286 | -0.200 | 8.14e-164 | -0.036 | 0 | -0.002 | 2.03e-06 |
| ppo_warm | 3150 | -11.1 | 0 | -0.390 | 0 | -0.022 | 1.16e-277 | -0.015 | 3.3e-243 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
