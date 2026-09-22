# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 9 / 75 | 0.120 | 0.064 to 0.213 |
| ppo | 15 / 75 | 0.200 | 0.125 to 0.304 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.9 | 0 | +0.059 | 0 | -0.018 | 0 | -0.003 | 3.66e-61 |
| ppo | 1503 | +7.9 | 3.35e-130 | +0.287 | 4.07e-236 | -0.065 | 0 | -0.002 | 0.112 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
