# Retention matrices

## imitation_20261009_062822

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261009_092300

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     511 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     554 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1554 |      0.71 |                1.00 |             0.00 |              nan    |   nan    |
|                    1740 |      0.70 |                1.00 |             0.00 |                0.00 |   nan    |
|                    2740 |      1.00 |                1.00 |             0.00 |                0.40 |     0.20 |

Forgotten (below the bar): [(1554, 'survive'), (1554, 'hunt 1 passive'), (1740, 'survive'), (1740, 'hunt 1 passive'), (1740, 'hunt 1 aggressive'), (2740, 'hunt 1 passive'), (2740, 'beat 1')]

![ppo_cold_20261009_092300](ppo_cold.png)

## ppo_warm_20261009_125647

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                     883 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     893 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1320 |      1.00 |                1.00 |             0.60 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1325 |      0.86 |                0.72 |             0.20 |                0.60 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1508 |      0.82 |                1.00 |             0.40 |                0.80 |     0.80 |   nan    |   nan    |    nan    |    nan    |
|                    2508 |      0.55 |                0.84 |             0.60 |                0.40 |     1.00 |     0.20 |   nan    |    nan    |    nan    |
|                    2683 |      0.82 |                0.85 |             0.60 |                0.20 |     0.60 |     0.20 |     0.20 |    nan    |    nan    |
|                    3086 |      0.86 |                1.00 |             0.20 |                0.60 |     0.80 |     0.40 |     0.60 |      0.60 |    nan    |
|                    3096 |      0.86 |                1.00 |             0.20 |                0.60 |     0.80 |     0.20 |     0.20 |      0.40 |      0.20 |

Forgotten (below the bar): [(1325, 'survive'), (1325, 'survive the rules'), (1325, 'hunt 1 passive'), (1508, 'survive'), (1508, 'hunt 1 passive'), (2508, 'survive'), (2508, 'survive the rules'), (2508, 'beat 3'), (2683, 'survive'), (2683, 'survive the rules'), (2683, 'hunt 1 aggressive'), (2683, 'beat 3'), (2683, 'beat 7'), (3086, 'survive'), (3086, 'hunt 1 passive'), (3086, 'beat 3'), (3096, 'survive'), (3096, 'hunt 1 passive'), (3096, 'beat 3'), (3096, 'beat 7'), (3096, 'beat 11'), (3096, 'beat 23')]

![ppo_warm_20261009_125647](ppo_warm.png)
