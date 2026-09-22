# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo | 18 / 75 | 0.240 | 0.158 to 0.348 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 3583 | +0.2 | 0.0479 | +0.009 | 3.38e-08 | -0.023 | 0 | -0.003 | 1.12e-22 |
| ppo | 909 | +21.8 | 7.76e-205 | +0.668 | 1.9e-261 | -0.153 | 9.31e-280 | -0.010 | 0.0011 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
