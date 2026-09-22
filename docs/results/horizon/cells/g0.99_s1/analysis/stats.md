# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +2.4 | 0 | +0.021 | 9.93e-174 | -0.027 | 0 | -0.003 | 3.22e-33 |
| ppo | 2704 | +1.6 | 3.53e-93 | +0.065 | 1.51e-310 | -0.025 | 0 | -0.002 | 0.00039 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
