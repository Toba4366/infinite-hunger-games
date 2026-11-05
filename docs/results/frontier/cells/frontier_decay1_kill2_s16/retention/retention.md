# Retention matrices

## imitation_20261007_164640

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261007_195419

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     511 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     554 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1554 |      0.84 |                0.86 |             0.00 |              nan    |   nan    |
|                    1559 |      0.48 |                0.66 |             0.00 |                0.20 |   nan    |
|                    2559 |      0.88 |                0.88 |             0.00 |                0.60 |     0.40 |

Forgotten (below the bar): [(1554, 'survive'), (1554, 'survive the rules'), (1554, 'hunt 1 passive'), (1559, 'survive'), (1559, 'survive the rules'), (1559, 'hunt 1 passive'), (1559, 'hunt 1 aggressive'), (2559, 'survive'), (2559, 'survive the rules'), (2559, 'hunt 1 passive'), (2559, 'beat 1')]

![ppo_cold_20261007_195419](ppo_cold.png)

## ppo_warm_20261007_233244

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     883 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     893 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1204 |      1.00 |                1.00 |             0.40 |              nan    |   nan    |   nan    |
|                    1209 |      0.95 |                0.80 |             0.60 |                0.20 |   nan    |   nan    |
|                    1455 |      1.00 |                1.00 |             0.40 |                0.60 |     0.60 |   nan    |
|                    2388 |      0.88 |                1.00 |             0.40 |                0.60 |     0.40 |     0.60 |

Forgotten (below the bar): [(1204, 'hunt 1 passive'), (1209, 'survive the rules'), (1209, 'hunt 1 aggressive'), (1455, 'hunt 1 passive'), (2388, 'survive'), (2388, 'hunt 1 passive'), (2388, 'beat 1')]

![ppo_warm_20261007_233244](ppo_warm.png)
