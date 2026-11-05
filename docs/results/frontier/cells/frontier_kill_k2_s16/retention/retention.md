# Retention matrices

## imitation_20261008_020354

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261008_050726

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     511 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     554 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1554 |      0.68 |                1.00 |             0.00 |              nan    |   nan    |   nan    |
|                    1559 |      0.82 |                0.82 |             0.00 |                0.40 |   nan    |   nan    |
|                    2559 |      0.98 |                0.72 |             0.80 |                0.20 |     1.00 |   nan    |
|                    2899 |      0.82 |                0.82 |             0.60 |                0.60 |     0.60 |     0.20 |

Forgotten (below the bar): [(1554, 'survive'), (1554, 'hunt 1 passive'), (1559, 'survive'), (1559, 'survive the rules'), (1559, 'hunt 1 passive'), (2559, 'survive the rules'), (2559, 'hunt 1 aggressive'), (2899, 'survive'), (2899, 'survive the rules'), (2899, 'beat 3')]

![ppo_cold_20261008_050726](ppo_cold.png)

## ppo_warm_20261008_083543

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     883 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     893 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1370 |      0.91 |                0.81 |             0.20 |              nan    |   nan    |   nan    |
|                    1375 |      0.82 |                1.00 |             0.40 |                0.40 |   nan    |   nan    |
|                    1621 |      0.96 |                0.91 |             0.40 |                0.40 |     0.40 |   nan    |
|                    2621 |      0.85 |                0.87 |             0.80 |                0.60 |     0.60 |     0.00 |

Forgotten (below the bar): [(1370, 'survive'), (1370, 'survive the rules'), (1370, 'hunt 1 passive'), (1375, 'survive'), (1375, 'hunt 1 passive'), (1621, 'survive the rules'), (1621, 'hunt 1 passive'), (1621, 'beat 1'), (2621, 'survive'), (2621, 'survive the rules'), (2621, 'beat 3')]

![ppo_warm_20261008_083543](ppo_warm.png)
