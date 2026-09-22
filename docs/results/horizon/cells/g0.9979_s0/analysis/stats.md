# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo | 15 / 75 | 0.200 | 0.125 to 0.304 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.3 | 0 | +0.031 | 0 | -0.015 | 0 | -0.005 | 2.11e-116 |
| ppo | 2689 | +5.2 | 4.16e-283 | +0.152 | 0 | -0.025 | 3.31e-289 | -0.002 | 0.000594 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
