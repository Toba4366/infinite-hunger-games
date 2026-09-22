# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 14 / 75 | 0.187 | 0.115 to 0.289 |
| ppo | 22 / 75 | 0.293 | 0.202 to 0.404 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.9 | 0 | +0.062 | 0 | -0.019 | 0 | -0.000 | 0.2 |
| ppo | 1458 | +4.9 | 9.29e-47 | +0.197 | 4.67e-122 | -0.055 | 8.38e-228 | -0.003 | 0.0416 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
