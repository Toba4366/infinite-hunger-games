# Method comparison: batch64_s20

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo | ppo | 3.01 | 0.07 | 294 | 0.29 (0.29) | 1808 | 10904 | 1234 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| ppo | 0.24 | 188 | 0.34 (0.10) |

**Best in the tournament:** ppo (ppo) with a mean score of 3.01 and a win rate of 0.07.
**Simplest to implement:** ppo (1234 lines).
**Fastest to train under this budget:** ppo (10904 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck plus a margin of 0.03 would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. ppo: 7 of 30 window games, then 10 of 60 fresh games (3 batches played, 1 passed). The k-th confirmation attempt on a variant is judged at alpha / (k (k + 1)), so the count a fresh batch needs rises with every retry and the attempts together stay below alpha.

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ppo | yes | 1808 | 10904 | 1808 | 1658 | - | 0.33 |

## Why the methods differ

- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
