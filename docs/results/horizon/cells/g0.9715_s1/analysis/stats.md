# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce | 5 / 75 | 0.067 | 0.029 to 0.147 |
| ppo | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 4150 | +3.2 | 0 | +0.073 | 0 | -0.017 | 0 | +0.000 | 0.975 |
| ppo | 1702 | +4.3 | 5.23e-165 | +0.120 | 3.18e-314 | -0.031 | 3.8e-190 | -0.005 | 7.37e-06 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
