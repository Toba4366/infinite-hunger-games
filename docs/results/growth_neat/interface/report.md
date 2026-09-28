# Method comparison: growth_neat_interface

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 8000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | neat | neat | -2.08 | 0.00 | 79 | 8150 | 56546 | 1248 |

**Best in the tournament:** neat (neat) with a mean score of -2.08 and a win rate of 0.00.
**Simplest to implement:** neat (1248 lines).
**Fastest to train under this budget:** neat (56546 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 8000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| neat | no | - | - | 8150 | 8000 | 0.00 |

## Why the methods differ

- **neat**: Evolves weights and structure with species. More machinery; small networks; slow per generation.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
