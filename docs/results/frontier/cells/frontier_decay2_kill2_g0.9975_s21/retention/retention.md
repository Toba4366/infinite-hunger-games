# Retention matrices

## imitation_20261019_200939

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261019_231841

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      1.00 |              nan    |           nan    |              nan    |
|                    1564 |      0.82 |                0.82 |           nan    |              nan    |
|                    2564 |      0.82 |                0.82 |             0.00 |              nan    |
|                    2579 |      0.82 |                0.68 |             0.00 |                0.20 |

Forgotten (below the bar): [(1564, 'survive'), (1564, 'survive the rules'), (2564, 'survive'), (2564, 'survive the rules'), (2564, 'hunt 1 passive'), (2579, 'survive'), (2579, 'survive the rules'), (2579, 'hunt 1 passive'), (2579, 'hunt 1 aggressive')]

![ppo_cold_20261019_231841](ppo_cold.png)

## ppo_warm_20261020_024406

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |   nan    |
|                    1213 |      0.94 |                1.00 |           nan    |              nan    |   nan    |
|                    1986 |      0.65 |                0.82 |             0.00 |              nan    |   nan    |
|                    1991 |      0.68 |                0.82 |             0.60 |                0.60 |   nan    |
|                    2682 |      0.82 |                0.97 |             0.40 |                0.20 |     0.80 |

Forgotten (below the bar): [(999, 'survive'), (1986, 'survive'), (1986, 'survive the rules'), (1986, 'hunt 1 passive'), (1991, 'survive'), (1991, 'survive the rules'), (2682, 'survive'), (2682, 'hunt 1 passive'), (2682, 'hunt 1 aggressive')]

![ppo_warm_20261020_024406](ppo_warm.png)
