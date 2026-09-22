# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 7 / 75 | 0.093 | 0.046 to 0.180 |
| ppo | 9 / 75 | 0.120 | 0.064 to 0.213 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 3474 | +3.3 | 0 | +0.057 | 0 | -0.025 | 0 | -0.003 | 1.28e-14 |
| ppo | 4150 | +1.0 | 3.45e-150 | +0.046 | 0 | -0.014 | 0 | +0.000 | 0.738 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
