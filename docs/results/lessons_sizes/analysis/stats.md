# Statistical analysis

## Tournament win rates with 95% Wilson intervals

| variant | wins / games | win rate | 95% interval |
| --- | --- | --- | --- |
| imitation_16 | 8 / 75 | 0.107 | 0.055 to 0.197 |
| imitation_64x32 | 12 / 75 | 0.160 | 0.094 to 0.259 |
| imitation_128x64 | 9 / 75 | 0.120 | 0.064 to 0.213 |
| reinforce_16 | 18 / 75 | 0.240 | 0.158 to 0.348 |
| reinforce_64x32 | 22 / 75 | 0.293 | 0.202 to 0.404 |
| reinforce_128x64 | 11 / 75 | 0.147 | 0.084 to 0.244 |

## Pairwise Fisher exact tests (two-sided)

| comparison | first | second | wins | difference | p | significant at 0.05 |
| --- | --- | --- | --- | --- | --- | --- |
| against imitation | imitation_64x32 | imitation_16 | 12 against 8 of 75 | +0.053 | 0.4720 | no |
| against imitation | imitation_128x64 | imitation_16 | 9 against 8 of 75 | +0.013 | 1.0000 | no |
| against imitation | reinforce_16 | imitation_16 | 18 against 8 of 75 | +0.133 | 0.0508 | no |
| against imitation | reinforce_64x32 | imitation_16 | 22 against 8 of 75 | +0.187 | 0.0073 | yes |
| against imitation | reinforce_128x64 | imitation_16 | 11 against 8 of 75 | +0.040 | 0.6244 | no |

## Learning trends (straight-line slopes per 100 iterations, whole run)

| variant | iterations | survival slope | p | score slope | p | entropy slope | p | validation win slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation_16 | 842 | +3.5 | 6.29e-17 | +0.014 | 0.262 | -0.056 | 3.03e-125 | +0.016 | 2.14e-07 |
| imitation_64x32 | 70 | +146.0 | 1.82e-12 | +3.236 | 7.72e-08 | -1.262 | 4.47e-21 | +0.535 | 0.00921 |
| imitation_128x64 | 60 | +147.1 | 2.77e-06 | +3.131 | 5.77e-05 | -1.544 | 1.88e-20 | +0.542 | 0.0425 |
| reinforce_16 | 301 | -1.7 | 0.501 | +0.044 | 0.455 | +0.053 | 1.23e-52 | -0.008 | 0.682 |
| reinforce_64x32 | 52 | -248.9 | 0.000492 | -4.332 | 0.00255 | +0.309 | 1.96e-13 | -0.397 | 0.295 |
| reinforce_128x64 | 102 | -56.1 | 0.00893 | -0.128 | 0.761 | +0.108 | 5.11e-14 | -0.206 | 0.0586 |

Smoothed curves use a rolling mean over 10 iterations. Charts: `tournament_win_rate_ci.png`, `survival_smoothed.png`, `score_smoothed.png`, `entropy_smoothed.png`, `val_win_smoothed.png`.
