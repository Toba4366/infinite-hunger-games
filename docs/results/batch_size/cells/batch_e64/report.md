# Method comparison: batch_e64

Every variant trained for up to 10 iterations (those short of the win criterion then continued for up to 100000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_episodes_per_epoch_64 | ppo | 2.54 | 0.11 | 260 | 0.20 (0.20) | 812 | 5300 | 1228 |
| 2 | reinforce_episodes_per_epoch_64 | reinforce | -1.44 | 0.00 | 139 | 0.01 (0.01) | 2087 | 10847 | 1072 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| ppo_episodes_per_epoch_64 | 0.17 | 206 | 0.18 (0.04) |
| reinforce_episodes_per_epoch_64 | 0.01 | 122 | 0.04 (0.01) |

**Best in the tournament:** ppo_episodes_per_epoch_64 (ppo) with a mean score of 2.54 and a win rate of 0.11.
**Simplest to implement:** reinforce (1072 lines).
**Fastest to train under this budget:** ppo_episodes_per_epoch_64 (5300 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck alone would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. reinforce_episodes_per_epoch_64: 5 of 30 window games, then 8 of 60 fresh games (0 batches played); ppo_episodes_per_epoch_64: 5 of 30 window games, then 8 of 60 fresh games (3 batches played, 1 passed).

Every variant first trained for up to 10 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 100000 more iterations or 3.0 hours each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce_episodes_per_epoch_64 | no | - | - | 2087 | 2077 | - | 0.00 |
| ppo_episodes_per_epoch_64 | yes | 812 | 5300 | 812 | 802 | - | 0.17 |

## Why the methods differ

- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
