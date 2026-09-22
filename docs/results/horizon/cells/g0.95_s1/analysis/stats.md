# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo | 9 / 75 | 0.120 | 0.064 to 0.213 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.8 | 0 | +0.069 | 0 | -0.020 | 0 | +0.000 | 0.44 |
| ppo | 1365 | +6.1 | 5.03e-159 | +0.142 | 1.71e-220 | -0.048 | 4.33e-201 | -0.008 | 7.64e-07 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
