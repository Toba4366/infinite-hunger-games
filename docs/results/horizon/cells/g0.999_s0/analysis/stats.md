# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo | 11 / 75 | 0.147 | 0.084 to 0.244 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | -0.1 | 0.28 | +0.002 | 0.1 | -0.022 | 0 | +0.000 | 0.869 |
| ppo | 1319 | +6.0 | 2.79e-39 | +0.237 | 1.78e-123 | -0.080 | 1.08e-312 | +0.003 | 0.0612 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
