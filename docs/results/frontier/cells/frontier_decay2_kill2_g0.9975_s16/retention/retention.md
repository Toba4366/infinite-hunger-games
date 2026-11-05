# Retention matrices

## imitation_20261007_074941

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261007_105128

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     999 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                    1089 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    2089 |      0.68 |                0.82 |             0.20 |              nan    |   nan    |
|                    2094 |      0.86 |                0.87 |             0.60 |                0.40 |   nan    |
|                    3094 |      0.82 |                1.00 |             0.20 |                0.20 |     0.60 |

Forgotten (below the bar): [(2089, 'survive'), (2089, 'survive the rules'), (2089, 'hunt 1 passive'), (2094, 'survive'), (2094, 'survive the rules'), (3094, 'survive'), (3094, 'hunt 1 passive'), (3094, 'hunt 1 aggressive')]

![ppo_cold_20261007_105128](ppo_cold.png)

## ppo_warm_20261007_141701

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     922 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                    1097 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |
|                    1595 |      0.82 |                0.74 |             0.60 |              nan    |   nan    |   nan    |
|                    1600 |      0.52 |                0.72 |             0.60 |                0.60 |   nan    |   nan    |
|                    2600 |      0.82 |                0.96 |             0.40 |                0.20 |     0.80 |   nan    |
|                    3074 |      0.68 |                0.90 |             0.60 |                0.60 |     1.00 |     0.60 |

Forgotten (below the bar): [(1595, 'survive'), (1595, 'survive the rules'), (1600, 'survive'), (1600, 'survive the rules'), (2600, 'survive'), (2600, 'hunt 1 passive'), (2600, 'hunt 1 aggressive'), (3074, 'survive'), (3074, 'survive the rules')]

![ppo_warm_20261007_141701](ppo_warm.png)
