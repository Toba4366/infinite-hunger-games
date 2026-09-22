# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 2 / 75 | 0.027 | 0.007 to 0.092 |
| ppo | 12 / 75 | 0.160 | 0.094 to 0.259 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.7 | 0 | +0.037 | 0 | -0.016 | 0 | -0.004 | 1.56e-77 |
| ppo | 1855 | +2.3 | 9.56e-25 | +0.096 | 4.3e-62 | -0.048 | 3.51e-249 | -0.007 | 6.2e-14 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
