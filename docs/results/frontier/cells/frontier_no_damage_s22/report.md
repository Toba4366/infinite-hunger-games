# Method comparison: frontier_no_damage_s22

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents, with 1 learner copy per game.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | kills per copy (of which opponents) | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | imitation | imitation | -0.22 | 0.04 | 187 | 0.72 (0.72) | 3150 | 39187 | 588 |
| 2 | ppo_warm | ppo | 0.53 | 0.03 | 195 | 0.15 (0.15) | 3150 | 13790 | 1234 |
| 3 | ppo_cold | ppo | -0.89 | 0.01 | 163 | 0.03 (0.03) | 3150 | 11504 | 1234 |

### Population tournament (6 copies per game; a game is won when any copy wins)

| variant | win rate | survival | kills per copy (of opponents) |
| --- | --- | --- | --- |
| imitation | 0.19 | 188 | 0.78 (0.60) |
| ppo_warm | 0.05 | 163 | 0.31 (0.05) |
| ppo_cold | 0.05 | 169 | 0.02 (0.02) |

**Best in the tournament:** imitation (imitation) with a mean score of -0.22 and a win rate of 0.04.
**Simplest to implement:** imitation (588 lines).
**Fastest to train under this budget:** ppo_cold (11504 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

A win count luck plus a margin of 0.03 would reach with probability at most 0.01 was required, in the window and again in a confirmation batch on fresh seeds. imitation: 7 of 30 window games, then 10 of 60 fresh games (0 batches played); ppo_cold: 7 of 30 window games, then 10 of 60 fresh games (0 batches played); ppo_warm: 7 of 30 window games, then 10 of 60 fresh games (0 batches played). The k-th confirmation attempt on a variant is judged at alpha / (k (k + 1)), so the count a fresh batch needs rises with every retry and the attempts together stay below alpha.

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

A variant that sits on the final lesson for 2 patience windows (2000 iterations) without the criterion is stopped there; the 'stopped' column gives the iteration.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | stopped | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | no | - | - | 3150 | 3000 | - | 0.00 |
| ppo_cold | no | - | - | 3150 | 3000 | - | 0.17 |
| ppo_warm | no | - | - | 3150 | 3000 | - | 0.17 |

## Warm start against cold start

| method | cold: tournament win rate | warm: tournament win rate | cold: iterations to criterion | warm: iterations to criterion | cold: seconds to criterion | warm: seconds to criterion |
| --- | --- | --- | --- | --- | --- | --- |
| ppo | 0.01 | 0.03 | - | - | - | - |

The variant with the higher tournament win rate in each pair: ppo_warm.

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **ppo**: Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
