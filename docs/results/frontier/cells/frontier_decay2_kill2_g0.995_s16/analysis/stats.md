# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_cold | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 5 against 10 of 75 | -0.067 | 0.2761 | no |
| against imitation | ppo_cold | imitation | 10 against 4 of 75 | +0.080 | 0.1587 | no |
| against imitation | ppo_warm | imitation | 5 against 4 of 75 | +0.013 | 1.0000 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | -0.8 | 4.04e-20 | -0.019 | 7.09e-12 | -0.008 | 0 | +0.000 | 0.775 |
| ppo_cold | 3150 | -7.8 | 2.68e-289 | -0.270 | 5.08e-270 | -0.026 | 0 | -0.013 | 7.31e-116 |
| ppo_warm | 3150 | -10.9 | 0 | -0.423 | 0 | -0.019 | 6.06e-184 | -0.017 | 7.55e-297 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
