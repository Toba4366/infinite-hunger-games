# Retention matrices

## imitation_20261020_224518

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261021_014709

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     500 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1500 |      0.82 |                0.82 |             0.00 |              nan    |   nan    |
|                    1505 |      1.00 |                1.00 |             0.00 |                0.40 |   nan    |
|                    2505 |      1.00 |                0.94 |             0.00 |                0.60 |     0.40 |

Forgotten (below the bar): [(1500, 'survive'), (1500, 'survive the rules'), (1500, 'hunt 1 passive'), (1505, 'hunt 1 passive'), (2505, 'survive the rules'), (2505, 'hunt 1 passive'), (2505, 'beat 1')]

![ppo_cold_20261021_014709](ppo_cold.png)

## ppo_warm_20261021_052456

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     582 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                    1436 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1623 |      0.82 |                1.00 |             0.40 |              nan    |   nan    |   nan    |
|                    1628 |      0.91 |                0.90 |             0.40 |                0.40 |   nan    |   nan    |
|                    1740 |      0.67 |                0.67 |             0.40 |                0.20 |     1.00 |   nan    |
|                    2359 |      0.54 |                0.74 |             0.60 |                0.60 |     1.00 |     0.80 |

Forgotten (below the bar): [(1623, 'survive'), (1623, 'hunt 1 passive'), (1628, 'survive'), (1628, 'survive the rules'), (1628, 'hunt 1 passive'), (1740, 'survive'), (1740, 'survive the rules'), (1740, 'hunt 1 passive'), (1740, 'hunt 1 aggressive'), (2359, 'survive'), (2359, 'survive the rules')]

![ppo_warm_20261021_052456](ppo_warm.png)
