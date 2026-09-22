# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 10 / 75 | 0.133 | 0.074 to 0.228 |
| ppo | 7 / 75 | 0.093 | 0.046 to 0.180 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 3136 | +1.5 | 1.06e-146 | +0.024 | 1.21e-75 | -0.032 | 0 | -0.002 | 9.53e-08 |
| ppo | 1193 | -15.2 | 1.67e-73 | -0.370 | 3e-54 | -0.081 | 1.44e-292 | -0.017 | 2.27e-14 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
