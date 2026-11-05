# Retention matrices

## imitation_20261020_051106

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261020_081154

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     500 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1500 |      0.65 |                1.00 |             0.00 |              nan    |   nan    |
|                    1505 |      1.00 |                0.70 |             0.00 |                0.40 |   nan    |
|                    2505 |      0.86 |                1.00 |             0.20 |                0.40 |     1.00 |

Forgotten (below the bar): [(1500, 'survive'), (1500, 'hunt 1 passive'), (1505, 'survive the rules'), (1505, 'hunt 1 passive'), (2505, 'survive'), (2505, 'hunt 1 passive')]

![ppo_cold_20261020_081154](ppo_cold.png)

## ppo_warm_20261020_114346

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     582 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                    1436 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1716 |      0.64 |                0.65 |             0.20 |              nan    |   nan    |   nan    |
|                    1721 |      0.75 |                0.82 |             0.40 |                0.20 |   nan    |   nan    |
|                    2045 |      0.82 |                0.82 |             0.40 |                0.60 |     0.60 |   nan    |
|                    3045 |      0.82 |                1.00 |             0.60 |                0.40 |     0.80 |     0.60 |

Forgotten (below the bar): [(1716, 'survive'), (1716, 'survive the rules'), (1716, 'hunt 1 passive'), (1721, 'survive'), (1721, 'survive the rules'), (1721, 'hunt 1 passive'), (1721, 'hunt 1 aggressive'), (2045, 'survive'), (2045, 'survive the rules'), (2045, 'hunt 1 passive'), (3045, 'survive')]

![ppo_warm_20261020_114346](ppo_warm.png)
