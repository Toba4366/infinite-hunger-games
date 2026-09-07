# Method comparison: lessons_sizes

Every variant trained for up to 150 iterations (those short of the win criterion then continued for up to 16000 more), then each champion played 75 seeded games as the learner against voting opponents.

## Ranking by tournament score

| rank | variant | method | tournament score | tournament win rate | survival | iterations | train seconds | lines of code |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce_64x32 | reinforce | 1.34 | 0.29 | 251 | 52 | 130 | 774 |
| 2 | reinforce_16 | reinforce | 1.05 | 0.24 | 237 | 301 | 1170 | 774 |
| 3 | imitation_64x32 | imitation | -0.36 | 0.16 | 174 | 70 | 56 | 525 |
| 4 | reinforce_128x64 | reinforce | 0.53 | 0.15 | 220 | 102 | 296 | 774 |
| 5 | imitation_128x64 | imitation | -0.64 | 0.12 | 172 | 60 | 60 | 525 |
| 6 | imitation_16 | imitation | -0.90 | 0.11 | 155 | 842 | 2154 | 525 |

**Best in the tournament:** reinforce_64x32 (reinforce) with a mean score of 1.34 and a win rate of 0.29.
**Simplest to implement:** imitation (525 lines).
**Fastest to train under this budget:** imitation_64x32 (56 seconds).

## Training to the win criterion (50% of validation games over 5 iterations, at the final curriculum stage)

Every variant first trained for up to 150 iterations. Those that had not met the criterion by then kept training afterwards, with the same population or weights, for up to 16000 more iterations or 8.0 hours each. The 'extended' column counts those extra iterations; the run folders under `runs_first_budget/` keep the first-budget snapshot.

| variant | reached | iterations to criterion | seconds to criterion | iterations trained | extended | final validation win rate |
| --- | --- | --- | --- | --- | --- | --- |
| imitation_16 | yes | 842 | 2154 | 842 | 692 | 1.00 |
| imitation_64x32 | yes | 70 | 56 | 70 | 0 | 1.00 |
| imitation_128x64 | yes | 60 | 61 | 60 | 0 | 1.00 |
| reinforce_16 | yes | 301 | 1170 | 301 | 151 | 1.00 |
| reinforce_64x32 | yes | 52 | 130 | 52 | 0 | 1.00 |
| reinforce_128x64 | yes | 102 | 296 | 102 | 0 | 0.50 |

## Why the methods differ

- **imitation**: Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it.
- **reinforce**: Policy gradient with a value baseline. One pass per batch; high variance.

## Charts

`plots/score_by_method.png`, `plots/score_by_time.png`, `plots/validation_by_method.png`, `plots/entropy_by_method.png`, `plots/length_by_method.png`, `plots/tournament_*.png`, `plots/lines_of_code.png`, `plots/train_seconds.png`. Each variant's own run folder is under `runs/`.
