# Retention matrices

## imitation_20261011_040050

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261011_070942

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     306 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     311 |      0.87 |                0.91 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                    1011 |      0.68 |                0.82 |             0.60 |              nan    |   nan    |   nan    |   nan    |
|                    1016 |      0.86 |                1.00 |             0.40 |                0.40 |   nan    |   nan    |   nan    |
|                    1162 |      0.82 |                1.00 |             0.60 |                0.40 |     1.00 |   nan    |   nan    |
|                    1967 |      0.91 |                0.85 |             0.80 |                0.80 |     0.60 |     0.40 |   nan    |
|                    2967 |      0.86 |                0.88 |             0.40 |                0.40 |     0.40 |     0.60 |     0.40 |

Forgotten (below the bar): [(311, 'survive'), (311, 'survive the rules'), (1011, 'survive'), (1011, 'survive the rules'), (1016, 'survive'), (1016, 'hunt 1 passive'), (1162, 'survive'), (1967, 'survive'), (1967, 'survive the rules'), (1967, 'beat 3'), (2967, 'survive'), (2967, 'survive the rules'), (2967, 'hunt 1 passive'), (2967, 'beat 1'), (2967, 'beat 7')]

![ppo_cold_20261011_070942](ppo_cold.png)

## ppo_warm_20261011_104443

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                       4 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     671 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     997 |      0.82 |                0.85 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                    1002 |      0.92 |                0.92 |             0.80 |                0.60 |   nan    |   nan    |   nan    |
|                    1067 |      1.00 |                1.00 |             0.60 |                0.60 |     0.80 |   nan    |   nan    |
|                    2067 |      0.80 |                0.68 |             0.40 |                0.40 |     0.80 |     0.40 |   nan    |
|                    2256 |      0.70 |                0.65 |             0.60 |                0.60 |     1.00 |     0.60 |     0.20 |

Forgotten (below the bar): [(997, 'survive'), (997, 'survive the rules'), (997, 'hunt 1 passive'), (1002, 'survive'), (1002, 'survive the rules'), (2067, 'survive'), (2067, 'survive the rules'), (2067, 'hunt 1 passive'), (2067, 'beat 3'), (2256, 'survive'), (2256, 'survive the rules'), (2256, 'beat 7')]

![ppo_warm_20261011_104443](ppo_warm.png)
