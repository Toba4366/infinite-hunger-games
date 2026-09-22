# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 6 / 75 | 0.080 | 0.037 to 0.164 |
| ppo | 20 / 75 | 0.267 | 0.180 to 0.376 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +3.3 | 0 | +0.077 | 0 | -0.025 | 0 | -0.002 | 4.15e-33 |
| ppo | 381 | +25.3 | 4.16e-54 | +0.563 | 1.17e-68 | -0.317 | 1.56e-150 | +0.040 | 0.000495 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
