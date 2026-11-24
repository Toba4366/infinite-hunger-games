# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo_cold | 6 / 75 | 0.080 | 0.037 to 0.164 |
| ppo_warm | 5 / 75 | 0.067 | 0.029 to 0.147 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | ppo_warm | ppo_cold | 5 against 6 of 75 | -0.013 | 1.0000 | no |
| against imitation | ppo_cold | imitation | 6 against 3 of 75 | +0.040 | 0.4942 | no |
| against imitation | ppo_warm | imitation | 5 against 3 of 75 | +0.027 | 0.7190 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 3150 | +0.2 | 0.0816 | +0.003 | 0.219 | -0.008 | 6.31e-304 | +0.000 | 0.0275 |
| ppo_cold | 3150 | -10.1 | 0 | -0.254 | 5.76e-209 | -0.028 | 0 | -0.000 | 0.977 |
| ppo_warm | 3150 | -5.0 | 1.55e-145 | -0.294 | 0 | +0.008 | 1.44e-121 | -0.017 | 1.43e-316 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
