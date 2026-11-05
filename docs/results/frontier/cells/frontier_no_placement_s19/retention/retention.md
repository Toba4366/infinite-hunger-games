# Retention matrices

## imitation_20261013_010726

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261013_041119

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     306 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     311 |      0.87 |                0.91 |           nan    |              nan    |   nan    |   nan    |
|                     949 |      0.92 |                0.80 |             0.00 |              nan    |   nan    |   nan    |
|                     954 |      0.41 |                0.64 |             0.40 |                0.40 |   nan    |   nan    |
|                    1645 |      0.82 |                0.68 |             0.80 |                0.60 |     0.80 |   nan    |
|                    2645 |      0.70 |                1.00 |             0.80 |                0.60 |     0.80 |     1.00 |

Forgotten (below the bar): [(311, 'survive'), (311, 'survive the rules'), (949, 'survive'), (949, 'survive the rules'), (949, 'hunt 1 passive'), (954, 'survive'), (954, 'survive the rules'), (954, 'hunt 1 passive'), (1645, 'survive'), (1645, 'survive the rules'), (2645, 'survive')]

![ppo_cold_20261013_041119](ppo_cold.png)

## ppo_warm_20261013_073501

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                       4 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     671 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |
|                    1242 |      0.80 |                0.82 |             0.20 |              nan    |   nan    |   nan    |
|                    1247 |      0.62 |                0.52 |             0.40 |                0.40 |   nan    |   nan    |
|                    1357 |      0.91 |                0.53 |             0.40 |                0.40 |     0.80 |   nan    |
|                    2357 |      0.77 |                0.72 |             0.80 |                0.60 |     0.60 |     0.20 |

Forgotten (below the bar): [(1242, 'survive'), (1242, 'survive the rules'), (1242, 'hunt 1 passive'), (1247, 'survive'), (1247, 'survive the rules'), (1247, 'hunt 1 passive'), (1357, 'survive'), (1357, 'survive the rules'), (1357, 'hunt 1 passive'), (2357, 'survive'), (2357, 'survive the rules'), (2357, 'beat 3')]

![ppo_warm_20261013_073501](ppo_warm.png)
