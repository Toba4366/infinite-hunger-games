# Retention matrices

## imitation_20261017_134458

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261017_165123

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |   nan    |
|                    1157 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1881 |      0.82 |                0.85 |             0.40 |              nan    |   nan    |
|                    1886 |      0.62 |                0.60 |             0.20 |                0.40 |   nan    |
|                    2341 |      0.80 |                0.97 |             0.40 |                0.40 |     0.40 |

Forgotten (below the bar): [(999, 'survive'), (1881, 'survive'), (1881, 'survive the rules'), (1881, 'hunt 1 passive'), (1886, 'survive'), (1886, 'survive the rules'), (1886, 'hunt 1 passive'), (2341, 'survive'), (2341, 'hunt 1 passive'), (2341, 'beat 1')]

![ppo_cold_20261017_165123](ppo_cold.png)

## ppo_warm_20261017_203012

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     672 |      0.66 |                0.66 |             0.60 |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     677 |      0.82 |                0.82 |             0.20 |                0.80 |   nan    |   nan    |   nan    |    nan    |
|                    1565 |      0.82 |                0.84 |             0.20 |                0.80 |     0.60 |   nan    |   nan    |    nan    |
|                    1734 |      0.76 |                0.82 |             0.60 |                0.40 |     0.60 |     0.40 |   nan    |    nan    |
|                    2049 |      0.82 |                0.82 |             0.40 |                0.60 |     0.40 |     0.60 |     0.40 |    nan    |
|                    3049 |      1.00 |                1.00 |             0.60 |                0.60 |     0.60 |     0.20 |     0.20 |      0.40 |

Forgotten (below the bar): [(672, 'survive'), (672, 'survive the rules'), (677, 'survive'), (677, 'survive the rules'), (677, 'hunt 1 passive'), (1565, 'survive'), (1565, 'survive the rules'), (1565, 'hunt 1 passive'), (1734, 'survive'), (1734, 'survive the rules'), (1734, 'beat 3'), (2049, 'survive'), (2049, 'survive the rules'), (2049, 'hunt 1 passive'), (2049, 'beat 1'), (2049, 'beat 7'), (3049, 'beat 3'), (3049, 'beat 7'), (3049, 'beat 11')]

![ppo_warm_20261017_203012](ppo_warm.png)
