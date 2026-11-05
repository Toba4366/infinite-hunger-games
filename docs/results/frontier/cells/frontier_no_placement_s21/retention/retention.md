# Retention matrices

## imitation_20261026_133143

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261026_164851

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     500 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1500 |      0.65 |                0.82 |             0.00 |              nan    |   nan    |
|                    1505 |      1.00 |                1.00 |             0.00 |                0.60 |   nan    |
|                    2505 |      1.00 |                1.00 |             0.40 |                0.80 |     0.80 |

Forgotten (below the bar): [(1500, 'survive'), (1500, 'survive the rules'), (1500, 'hunt 1 passive'), (1505, 'hunt 1 passive'), (2505, 'hunt 1 passive')]

![ppo_cold_20261026_164851](ppo_cold.png)

## ppo_warm_20261026_204844

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     582 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                    1436 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1743 |      0.77 |                1.00 |             0.20 |              nan    |   nan    |   nan    |
|                    1748 |      0.73 |                0.74 |             0.40 |                0.20 |   nan    |   nan    |
|                    2061 |      0.75 |                0.92 |             0.40 |                0.40 |     0.60 |   nan    |
|                    3061 |      0.88 |                0.82 |             0.40 |                0.60 |     0.40 |     0.80 |

Forgotten (below the bar): [(1743, 'survive'), (1743, 'hunt 1 passive'), (1748, 'survive'), (1748, 'survive the rules'), (1748, 'hunt 1 passive'), (1748, 'hunt 1 aggressive'), (2061, 'survive'), (2061, 'survive the rules'), (2061, 'hunt 1 passive'), (3061, 'survive'), (3061, 'survive the rules'), (3061, 'hunt 1 passive'), (3061, 'beat 1')]

![ppo_warm_20261026_204844](ppo_warm.png)
