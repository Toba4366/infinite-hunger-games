# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce_episodes_per_epoch_64 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_episodes_per_epoch_64 | 8 / 75 | 0.107 | 0.055 to 0.197 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_64 | 2087 | +11.3 | 7e-160 | +0.522 | 1.18e-269 | -0.009 | 0 | +0.031 | 8.63e-219 |
| ppo_episodes_per_epoch_64 | 812 | -14.8 | 1.66e-24 | -0.865 | 1.7e-77 | -0.082 | 2.54e-120 | -0.061 | 8.24e-56 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
