# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation | 12 / 75 | 0.160 | 0.094 to 0.259 |
| genetic_cold | 0 / 75 | 0.000 | 0.000 to 0.049 |
| genetic_warm | 0 / 75 | 0.000 | 0.000 to 0.049 |
| neat | 0 / 75 | 0.000 | 0.000 to 0.049 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| warm against cold | genetic_warm | genetic_cold | 0 against 0 of 75 | +0.000 | 1.0000 | no |
| against imitation | genetic_cold | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | genetic_warm | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |
| against imitation | neat | imitation | 0 against 12 of 75 | -0.160 | 0.0003 | yes |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 1.82e-12 | +3.236 | 7.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| genetic_cold | 8150 | +0.4 | 0 | -0.018 | 0 | -0.003 | 2.41e-217 | -0.011 | 0 |
| genetic_warm | 8150 | -0.7 | 0 | -0.019 | 0 | -0.005 | 0 | -0.002 | 7.25e-178 |
| neat | 150 | +0.5 | 0.133 | +0.079 | 0.000206 | -0.267 | 6.65e-22 | -0.000 | 0.997 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
