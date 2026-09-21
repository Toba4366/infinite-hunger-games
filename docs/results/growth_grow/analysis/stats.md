# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo | 12 / 75 | 0.160 | 0.094 to 0.259 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4385 | +2.9 | 0 | +0.045 | 0 | -0.031 | 0 | -0.002 | 2.1e-11 |
| ppo | 1354 | +1.7 | 3.82e-06 | +0.180 | 3.81e-112 | -0.052 | 3.89e-183 | -0.009 | 1.18e-06 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
