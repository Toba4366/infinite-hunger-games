# Method comparison: rewards_evolution

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 3000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | genetic | genetic | -1.99 | 0.00 | 110 | 3150 | 22062 | 788 |
| 2 | neat | neat | -2.03 | 0.00 | 102 | 3150 | 27250 | 1019 |

**Best in the tournament:** genetic (genetic) with a mean score of -1.99 and a win rate of 0.00.
**Simplest to implement:** genetic (788 lines).
**Fastest to train under this budget:** genetic (22062 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 3000 more iterations each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| genetic | no | - | - | 3150 | 3000 | 0.50 |
| neat | no | - | - | 3150 | 3000 | 1.00 |

## Why the methods differ

- **genetic**: Evolves weights only. No gradients; simple; scales poorly with weight count.
- **neat**: Evolves weights and structure with species. More machinery; small networks; slow per generation.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
