# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 17 / 75 | 0.227 | 0.147 to 0.333 |
| ppo | 8 / 75 | 0.107 | 0.055 to 0.197 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 2680 | +1.5 | 1.47e-19 | +0.055 | 5.08e-51 | -0.038 | 0 | -0.006 | 3.03e-17 |
| ppo | 1429 | +6.0 | 8.16e-188 | +0.179 | 4.18e-289 | -0.048 | 3e-227 | -0.008 | 1.86e-06 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
