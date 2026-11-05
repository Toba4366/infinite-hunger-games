# Retention matrices

## imitation_20261013_190955

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261013_225618

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |
|------------------------:|----------:|--------------------:|-----------------:|
|                     999 |      1.00 |              nan    |           nan    |
|                    1999 |      1.00 |                1.00 |           nan    |
|                    2999 |      0.82 |                0.82 |             0.00 |

Forgotten (below the bar): [(2999, 'survive'), (2999, 'survive the rules'), (2999, 'hunt 1 passive')]

![ppo_cold_20261013_225618](ppo_cold.png)

## ppo_warm_20261014_022241

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |
|                    1999 |      1.00 |                1.00 |           nan    |              nan    |
|                    2981 |      1.00 |                1.00 |             0.40 |              nan    |
|                    2986 |      0.84 |                1.00 |             0.20 |                0.60 |

Forgotten (below the bar): [(999, 'survive'), (2981, 'hunt 1 passive'), (2986, 'survive'), (2986, 'hunt 1 passive')]

![ppo_warm_20261014_022241](ppo_warm.png)
