# Retention matrices

## imitation_20261020_141833

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261020_165028

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     500 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1500 |      0.98 |                0.82 |             0.60 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1505 |      0.65 |                0.82 |             0.40 |                0.40 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    2066 |      1.00 |                1.00 |             0.40 |                0.80 |     0.40 |   nan    |   nan    |    nan    |    nan    |
|                    2302 |      1.00 |                1.00 |             0.40 |                1.00 |     0.80 |     0.80 |   nan    |    nan    |    nan    |
|                    2393 |      0.53 |                0.91 |             0.40 |                0.80 |     0.80 |     0.80 |     0.80 |    nan    |    nan    |
|                    2435 |      0.86 |                1.00 |             0.80 |                0.40 |     0.80 |     0.80 |     0.20 |      0.40 |    nan    |
|                    2566 |      0.86 |                1.00 |             0.80 |                0.60 |     0.80 |     0.40 |     0.60 |      0.20 |      0.00 |

Forgotten (below the bar): [(1500, 'survive the rules'), (1505, 'survive'), (1505, 'survive the rules'), (1505, 'hunt 1 passive'), (2066, 'hunt 1 passive'), (2066, 'beat 1'), (2302, 'hunt 1 passive'), (2393, 'survive'), (2393, 'survive the rules'), (2393, 'hunt 1 passive'), (2435, 'survive'), (2435, 'beat 7'), (2435, 'beat 11'), (2566, 'survive'), (2566, 'beat 3'), (2566, 'beat 11'), (2566, 'beat 23')]

![ppo_cold_20261020_165028](ppo_cold.png)

## ppo_warm_20261020_201850

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     582 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                    1436 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1697 |      0.65 |                0.82 |             0.40 |              nan    |   nan    |
|                    1702 |      0.65 |                0.65 |             0.20 |                0.20 |   nan    |
|                    2702 |      0.82 |                1.00 |             0.20 |                0.40 |     0.80 |

Forgotten (below the bar): [(1697, 'survive'), (1697, 'survive the rules'), (1697, 'hunt 1 passive'), (1702, 'survive'), (1702, 'survive the rules'), (1702, 'hunt 1 passive'), (1702, 'hunt 1 aggressive'), (2702, 'survive'), (2702, 'hunt 1 passive')]

![ppo_warm_20261020_201850](ppo_warm.png)
