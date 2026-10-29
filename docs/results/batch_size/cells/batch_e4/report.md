# Method comparison: batch_e4

Every variant trained for up to 10 iterations (those short of the win criterion then continued for up to 100000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_entropy_bonus_0.001 | ppo | 0.85 | 0.05 | 211 | 0.21 (0.21) | 2755 | 10840 | 1228 |
| 2 | ppo_retention_games_5 | ppo | -0.27 | 0.03 | 169 | 0.15 (0.15) | 2651 | 10836 | 1228 |
| 3 | reinforce_retention_games_5 | reinforce | -1.37 | 0.00 | 123 | 0.01 (0.01) | 3154 | 10834 | 1072 |
| 4 | ppo_episodes_per_epoch_4 | ppo | -1.56 | 0.00 | 127 | 0.01 (0.01) | 3911 | 10827 | 1228 |
| 5 | reinforce_entropy_bonus_0.001 | reinforce | -1.60 | 0.00 | 134 | 0.01 (0.01) | 3155 | 10835 | 1072 |
| 6 | reinforce_episodes_per_epoch_4 | reinforce | -1.74 | 0.00 | 111 | 0.01 (0.01) | 4338 | 10827 | 1072 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| ppo_entropy_bonus_0.001 | 0.13 | 154 | 0.42 (0.10) |
| ppo_retention_games_5 | 0.11 | 138 | 0.39 (0.08) |
| reinforce_retention_games_5 | 0.00 | 123 | 0.01 (0.00) |
| ppo_episodes_per_epoch_4 | 0.00 | 118 | 0.02 (0.02) |
| reinforce_entropy_bonus_0.001 | 0.00 | 129 | 0.02 (0.02) |
| reinforce_episodes_per_epoch_4 | 0.00 | 105 | 0.02 (0.02) |

**Best in the tournament:** ppo_entropy_bonus_0.001 (ppo) with a mean score of 0.85 and a win rate of 0.05.
**Simplest to implement:** reinforce (1072 lines).
**Fastest to train under this budget:** reinforce_episodes_per_epoch_4 (10827 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. reinforce_episodes_per_epoch_4: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); reinforce_entropy_bonus_0.001: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); reinforce_retention_games_5: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_episodes_per_epoch_4: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_entropy_bonus_0.001: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_retention_games_5: 5 of 30 window games, then 8 of 60 fresh games (0 batches played).

Every variant first trained for up to 10 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 100000 more iterations or 3.0 hours each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_4 | no | - | - | 4338 | 4328 | - | 0.00 |
| reinforce_entropy_bonus_0.001 | no | - | - | 3155 | 3145 | - | 0.00 |
| reinforce_retention_games_5 | no | - | - | 3154 | 3144 | - | 0.00 |
| ppo_episodes_per_epoch_4 | no | - | - | 3911 | 3901 | - | 0.00 |
| ppo_entropy_bonus_0.001 | no | - | - | 2755 | 2745 | - | 0.17 |
| ppo_retention_games_5 | no | - | - | 2651 | 2641 | - | 0.00 |

## Why the methods differ

- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
