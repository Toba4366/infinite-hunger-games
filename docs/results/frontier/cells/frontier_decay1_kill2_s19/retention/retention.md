# Retention matrices

## imitation_20261011_215549

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261012_005020

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     306 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     311 |      0.87 |                0.91 |           nan    |              nan    |   nan    |
|                    1311 |      0.96 |                0.82 |             0.00 |              nan    |   nan    |
|                    1316 |      0.65 |                0.65 |             0.00 |                0.40 |   nan    |
|                    2316 |      0.72 |                0.74 |             0.40 |                0.60 |     1.00 |

Forgotten (below the bar): [(311, 'survive'), (311, 'survive the rules'), (1311, 'survive the rules'), (1311, 'hunt 1 passive'), (1316, 'survive'), (1316, 'survive the rules'), (1316, 'hunt 1 passive'), (2316, 'survive'), (2316, 'survive the rules'), (2316, 'hunt 1 passive')]

![ppo_cold_20261012_005020](ppo_cold.png)

## ppo_warm_20261012_041612

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                       4 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     671 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                    1074 |      0.65 |                0.83 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                    1079 |      0.66 |                1.00 |             0.60 |                0.40 |   nan    |   nan    |   nan    |
|                    1475 |      0.80 |                0.85 |             0.60 |                0.60 |     0.80 |   nan    |   nan    |
|                    2475 |      0.73 |                0.92 |             0.80 |                0.60 |     0.80 |     0.60 |   nan    |
|                    3116 |      0.97 |                1.00 |             0.40 |                0.60 |     0.40 |     1.00 |     0.20 |

Forgotten (below the bar): [(1074, 'survive'), (1074, 'survive the rules'), (1074, 'hunt 1 passive'), (1079, 'survive'), (1475, 'survive'), (1475, 'survive the rules'), (2475, 'survive'), (2475, 'survive the rules'), (3116, 'hunt 1 passive'), (3116, 'beat 1'), (3116, 'beat 7')]

![ppo_warm_20261012_041612](ppo_warm.png)
