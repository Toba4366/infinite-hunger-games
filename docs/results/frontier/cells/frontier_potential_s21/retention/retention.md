# Retention matrices

## imitation_20261027_082350

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261027_114229

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.65 |              nan    |           nan    |              nan    |
|                    1999 |      1.00 |                1.00 |           nan    |              nan    |
|                    2999 |      0.82 |                1.00 |             0.00 |              nan    |
|                    3021 |      1.00 |                1.00 |             0.00 |                0.00 |

Forgotten (below the bar): [(999, 'survive'), (2999, 'survive'), (2999, 'hunt 1 passive'), (3021, 'hunt 1 passive'), (3021, 'hunt 1 aggressive')]

![ppo_cold_20261027_114229](ppo_cold.png)

## ppo_warm_20261027_152522

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      1.00 |              nan    |           nan    |              nan    |
|                    1999 |      0.82 |                1.00 |           nan    |              nan    |
|                    2731 |      0.84 |                1.00 |             0.40 |              nan    |
|                    2736 |      0.90 |                0.83 |             0.20 |                0.60 |

Forgotten (below the bar): [(1999, 'survive'), (2731, 'survive'), (2731, 'hunt 1 passive'), (2736, 'survive'), (2736, 'survive the rules'), (2736, 'hunt 1 passive')]

![ppo_warm_20261027_152522](ppo_warm.png)
