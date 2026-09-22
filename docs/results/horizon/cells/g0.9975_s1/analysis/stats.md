# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 11 / 75 | 0.147 | 0.084 to 0.244 |
| ppo | 22 / 75 | 0.293 | 0.202 to 0.404 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.3 | 0 | +0.033 | 5.98e-301 | -0.021 | 0 | -0.004 | 6.23e-90 |
| ppo | 1206 | +15.4 | 1.16e-262 | +0.415 | 0 | -0.075 | 4.32e-223 | -0.011 | 1.51e-06 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
