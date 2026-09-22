# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 3 / 75 | 0.040 | 0.014 to 0.111 |
| ppo | 15 / 75 | 0.200 | 0.125 to 0.304 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +3.3 | 0 | +0.063 | 0 | -0.017 | 0 | -0.003 | 2.24e-34 |
| ppo | 554 | +35.7 | 6.87e-138 | +0.711 | 2.81e-143 | -0.199 | 1.16e-113 | -0.027 | 0.000405 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
