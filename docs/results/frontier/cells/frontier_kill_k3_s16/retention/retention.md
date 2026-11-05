# Retention matrices

## imitation_20261008_110244

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261008_141248

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     511 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     554 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1554 |      0.62 |                0.85 |             0.00 |              nan    |   nan    |
|                    1559 |      0.83 |                0.79 |             0.20 |                0.80 |   nan    |
|                    2559 |      0.82 |                0.75 |             0.60 |                0.60 |     0.80 |

Forgotten (below the bar): [(1554, 'survive'), (1554, 'survive the rules'), (1554, 'hunt 1 passive'), (1559, 'survive'), (1559, 'survive the rules'), (1559, 'hunt 1 passive'), (2559, 'survive'), (2559, 'survive the rules')]

![ppo_cold_20261008_141248](ppo_cold.png)

## ppo_warm_20261008_193701

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                     883 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     893 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1247 |      1.00 |                0.82 |             0.40 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1252 |      0.82 |                0.82 |             0.80 |                0.40 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1369 |      1.00 |                0.86 |             0.80 |                0.20 |     0.40 |   nan    |   nan    |    nan    |    nan    |
|                    1723 |      0.69 |                1.00 |             0.40 |                0.40 |     0.60 |     0.80 |   nan    |    nan    |    nan    |
|                    1784 |      0.99 |                0.99 |             0.40 |                0.60 |     0.80 |     0.60 |     0.40 |    nan    |    nan    |
|                    1820 |      1.00 |                1.00 |             1.00 |                0.60 |     0.80 |     0.60 |     0.00 |      0.20 |    nan    |
|                    2820 |      0.51 |                0.85 |             0.20 |                0.20 |     0.20 |     0.20 |     0.00 |      0.00 |      0.00 |

Forgotten (below the bar): [(1247, 'survive the rules'), (1247, 'hunt 1 passive'), (1252, 'survive'), (1252, 'survive the rules'), (1369, 'survive the rules'), (1369, 'hunt 1 aggressive'), (1369, 'beat 1'), (1723, 'survive'), (1723, 'hunt 1 passive'), (1784, 'hunt 1 passive'), (1784, 'beat 7'), (1820, 'beat 7'), (1820, 'beat 11'), (2820, 'survive'), (2820, 'survive the rules'), (2820, 'hunt 1 passive'), (2820, 'hunt 1 aggressive'), (2820, 'beat 1'), (2820, 'beat 3'), (2820, 'beat 7'), (2820, 'beat 11'), (2820, 'beat 23')]

![ppo_warm_20261008_193701](ppo_warm.png)
