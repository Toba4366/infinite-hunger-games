# Retention matrices

## imitation_20261028_025935

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261028_060546

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      1.00 |              nan    |           nan    |              nan    |
|                    1274 |      1.00 |                1.00 |           nan    |              nan    |
|                    2274 |      0.92 |                0.76 |             0.00 |              nan    |
|                    2279 |      0.82 |                0.60 |             0.00 |                0.20 |

Forgotten (below the bar): [(2274, 'survive'), (2274, 'survive the rules'), (2274, 'hunt 1 passive'), (2279, 'survive'), (2279, 'survive the rules'), (2279, 'hunt 1 passive'), (2279, 'hunt 1 aggressive')]

![ppo_cold_20261028_060546](ppo_cold.png)

## ppo_warm_20261028_094209

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.89 |              nan    |           nan    |              nan    |
|                    1999 |      1.00 |                1.00 |           nan    |              nan    |
|                    2659 |      0.92 |                0.81 |             0.40 |              nan    |
|                    2664 |      0.66 |                0.92 |             0.60 |                0.60 |

Forgotten (below the bar): [(999, 'survive'), (2659, 'survive'), (2659, 'survive the rules'), (2659, 'hunt 1 passive'), (2664, 'survive'), (2664, 'survive the rules')]

![ppo_warm_20261028_094209](ppo_warm.png)
