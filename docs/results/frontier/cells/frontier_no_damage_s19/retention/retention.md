# Retention matrices

## imitation_20261013_095943

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261013_131449

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|
|                     306 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     311 |      0.87 |                0.91 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                    1006 |      0.86 |                0.71 |             0.40 |              nan    |   nan    |   nan    |   nan    |    nan    |
|                    1011 |      0.73 |                0.75 |             0.40 |                0.60 |   nan    |   nan    |   nan    |    nan    |
|                    1862 |      0.86 |                1.00 |             0.40 |                0.60 |     0.40 |   nan    |   nan    |    nan    |
|                    2698 |      0.74 |                0.90 |             0.80 |                0.60 |     1.00 |     0.60 |   nan    |    nan    |
|                    3028 |      1.00 |                1.00 |             0.80 |                0.20 |     0.80 |     1.00 |     0.20 |    nan    |
|                    3062 |      0.82 |                0.82 |             0.40 |                0.60 |     0.80 |     0.40 |     0.20 |      0.40 |

Forgotten (below the bar): [(311, 'survive'), (311, 'survive the rules'), (1006, 'survive'), (1006, 'survive the rules'), (1006, 'hunt 1 passive'), (1011, 'survive'), (1011, 'survive the rules'), (1011, 'hunt 1 passive'), (1862, 'survive'), (1862, 'hunt 1 passive'), (1862, 'beat 1'), (2698, 'survive'), (2698, 'survive the rules'), (3028, 'hunt 1 aggressive'), (3028, 'beat 7'), (3062, 'survive'), (3062, 'survive the rules'), (3062, 'hunt 1 passive'), (3062, 'beat 3'), (3062, 'beat 7'), (3062, 'beat 11')]

![ppo_cold_20261013_131449](ppo_cold.png)

## ppo_warm_20261013_164346

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                       4 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     671 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |
|                    1096 |      0.68 |                0.82 |             0.00 |              nan    |   nan    |   nan    |
|                    1101 |      0.82 |                0.83 |             0.40 |                0.00 |   nan    |   nan    |
|                    1905 |      1.00 |                1.00 |             0.40 |                0.20 |     0.60 |   nan    |
|                    2905 |      0.82 |                0.82 |             0.60 |                0.60 |     0.80 |     0.60 |

Forgotten (below the bar): [(1096, 'survive'), (1096, 'survive the rules'), (1096, 'hunt 1 passive'), (1101, 'survive'), (1101, 'survive the rules'), (1101, 'hunt 1 passive'), (1101, 'hunt 1 aggressive'), (1905, 'hunt 1 passive'), (1905, 'hunt 1 aggressive'), (2905, 'survive'), (2905, 'survive the rules')]

![ppo_warm_20261013_164346](ppo_warm.png)
