# Retention matrices

## imitation_20261008_220126

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261009_004633

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     511 |      1.00 |              nan    |           nan    |              nan    |
|                     554 |      1.00 |                1.00 |           nan    |              nan    |
|                    1554 |      0.68 |                1.00 |             0.00 |              nan    |
|                    2554 |      0.22 |                0.36 |             0.00 |                0.00 |

Forgotten (below the bar): [(1554, 'survive'), (1554, 'hunt 1 passive'), (2554, 'survive'), (2554, 'survive the rules'), (2554, 'hunt 1 passive'), (2554, 'hunt 1 aggressive')]

![ppo_cold_20261009_004633](ppo_cold.png)

## ppo_warm_20261009_040315

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     883 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     893 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1450 |      1.00 |                1.00 |             0.40 |              nan    |   nan    |
|                    1455 |      0.74 |                0.93 |             0.20 |                0.60 |   nan    |
|                    2455 |      0.85 |                0.85 |             0.60 |                0.20 |     1.00 |

Forgotten (below the bar): [(1450, 'hunt 1 passive'), (1455, 'survive'), (1455, 'survive the rules'), (1455, 'hunt 1 passive'), (2455, 'survive'), (2455, 'survive the rules'), (2455, 'hunt 1 aggressive')]

![ppo_warm_20261009_040315](ppo_warm.png)
