# Retention matrices

## imitation_20261014_221845

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261015_011122

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     399 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1399 |      0.86 |                0.72 |             0.00 |              nan    |   nan    |
|                    1692 |      0.86 |                0.88 |             0.00 |                0.00 |   nan    |
|                    2692 |      0.94 |                0.74 |             0.00 |                0.00 |     0.40 |

Forgotten (below the bar): [(1399, 'survive'), (1399, 'survive the rules'), (1399, 'hunt 1 passive'), (1692, 'survive'), (1692, 'survive the rules'), (1692, 'hunt 1 passive'), (1692, 'hunt 1 aggressive'), (2692, 'survive the rules'), (2692, 'hunt 1 passive'), (2692, 'hunt 1 aggressive'), (2692, 'beat 1')]

![ppo_cold_20261015_011122](ppo_cold.png)

## ppo_warm_20261015_043058

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     572 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     577 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     942 |      0.47 |                0.86 |             0.20 |              nan    |   nan    |   nan    |
|                     947 |      0.65 |                0.79 |             0.40 |                0.00 |   nan    |   nan    |
|                    1947 |      0.68 |                0.64 |             0.40 |                0.20 |     0.80 |   nan    |
|                    2947 |      0.71 |                1.00 |             0.40 |                0.40 |     0.40 |     0.20 |

Forgotten (below the bar): [(942, 'survive'), (942, 'survive the rules'), (942, 'hunt 1 passive'), (947, 'survive'), (947, 'survive the rules'), (947, 'hunt 1 passive'), (947, 'hunt 1 aggressive'), (1947, 'survive'), (1947, 'survive the rules'), (1947, 'hunt 1 passive'), (1947, 'hunt 1 aggressive'), (2947, 'survive'), (2947, 'hunt 1 passive'), (2947, 'beat 1'), (2947, 'beat 3')]

![ppo_warm_20261015_043058](ppo_warm.png)
