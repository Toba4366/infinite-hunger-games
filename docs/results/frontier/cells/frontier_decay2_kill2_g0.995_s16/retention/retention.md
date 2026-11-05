# Retention matrices

## imitation_20261006_224014

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261007_014750

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     511 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     554 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                    1554 |      0.68 |                0.68 |             0.20 |              nan    |   nan    |   nan    |   nan    |
|                    1559 |      1.00 |                1.00 |             0.20 |                0.40 |   nan    |   nan    |   nan    |
|                    1837 |      1.00 |                0.82 |             0.60 |                0.40 |     1.00 |   nan    |   nan    |
|                    2075 |      0.84 |                1.00 |             0.80 |                0.60 |     0.60 |     0.80 |   nan    |
|                    3075 |      1.00 |                1.00 |             0.40 |                0.80 |     0.60 |     0.40 |     0.00 |

Forgotten (below the bar): [(1554, 'survive'), (1554, 'survive the rules'), (1554, 'hunt 1 passive'), (1559, 'hunt 1 passive'), (1837, 'survive the rules'), (2075, 'survive'), (3075, 'hunt 1 passive'), (3075, 'beat 3'), (3075, 'beat 7')]

![ppo_cold_20261007_014750](ppo_cold.png)

## ppo_warm_20261007_052251

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     883 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     893 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                    1116 |      0.82 |                0.82 |             0.20 |              nan    |   nan    |   nan    |   nan    |
|                    1121 |      0.90 |                0.89 |             0.60 |                0.60 |   nan    |   nan    |   nan    |
|                    1452 |      1.00 |                1.00 |             0.20 |                0.60 |     1.00 |   nan    |   nan    |
|                    2006 |      0.71 |                0.94 |             0.60 |                0.40 |     0.60 |     0.60 |   nan    |
|                    3006 |      0.84 |                0.85 |             0.80 |                0.60 |     0.80 |     0.40 |     0.40 |

Forgotten (below the bar): [(1116, 'survive'), (1116, 'survive the rules'), (1116, 'hunt 1 passive'), (1121, 'survive'), (1121, 'survive the rules'), (1452, 'hunt 1 passive'), (2006, 'survive'), (2006, 'survive the rules'), (3006, 'survive'), (3006, 'survive the rules'), (3006, 'beat 3'), (3006, 'beat 7')]

![ppo_warm_20261007_052251](ppo_warm.png)
