# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce_episodes_per_epoch_4 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_entropy_bonus_0.001 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| reinforce_retention_games_5 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_episodes_per_epoch_4 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_entropy_bonus_0.001 | 4 / 75 | 0.053 | 0.021 to 0.129 |
| ppo_retention_games_5 | 2 / 75 | 0.027 | 0.007 to 0.092 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_4 | 4338 | -4.8 | 2.15e-244 | -0.099 | 1.79e-130 | -0.007 | 0 | +0.002 | 2.59e-86 |
| reinforce_entropy_bonus_0.001 | 3155 | -5.8 | 5.17e-87 | -0.090 | 9.3e-27 | -0.016 | 0 | +0.009 | 7.83e-271 |
| reinforce_retention_games_5 | 3154 | -6.0 | 2.66e-104 | -0.073 | 1.6e-20 | -0.008 | 0 | +0.012 | 2.98e-199 |
| ppo_episodes_per_epoch_4 | 3911 | -12.8 | 0 | -0.403 | 0 | -0.016 | 0 | -0.006 | 3.53e-53 |
| ppo_entropy_bonus_0.001 | 2755 | -7.9 | 1.51e-240 | -0.227 | 5.14e-174 | -0.025 | 0 | -0.015 | 3.95e-119 |
| ppo_retention_games_5 | 2651 | -3.6 | 2.77e-62 | -0.230 | 8.38e-256 | -0.022 | 1.13e-283 | -0.017 | 4.44e-176 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
