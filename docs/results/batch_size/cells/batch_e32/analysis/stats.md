# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| reinforce_episodes_per_epoch_32 | 0 / 75 | 0.000 | 0.000 to 0.049 |
| ppo_episodes_per_epoch_32 | 6 / 75 | 0.080 | 0.037 to 0.164 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_32 | 2852 | -2.9 | 9.43e-20 | +0.049 | 2.16e-07 | -0.010 | 0 | +0.014 | 1.07e-173 |
| ppo_episodes_per_epoch_32 | 2315 | -3.2 | 9.32e-34 | -0.288 | 4.49e-231 | -0.025 | 9.89e-268 | -0.023 | 4.84e-205 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
