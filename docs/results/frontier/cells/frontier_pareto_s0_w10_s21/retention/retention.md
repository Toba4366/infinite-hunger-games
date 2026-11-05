# Retention matrices

## imitation_20261027_175559

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261027_205735

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     360 |      0.86 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     385 |      0.82 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1124 |      0.53 |                0.90 |             0.40 |              nan    |   nan    |   nan    |
|                    1129 |      0.89 |                0.74 |             0.40 |                0.60 |   nan    |   nan    |
|                    2129 |      0.84 |                0.51 |             0.60 |                0.60 |     0.40 |   nan    |
|                    3129 |      0.78 |                0.82 |             0.60 |                0.60 |     0.80 |     0.60 |

Forgotten (below the bar): [(360, 'survive'), (385, 'survive'), (1124, 'survive'), (1124, 'survive the rules'), (1124, 'hunt 1 passive'), (1129, 'survive'), (1129, 'survive the rules'), (1129, 'hunt 1 passive'), (2129, 'survive'), (2129, 'survive the rules'), (2129, 'beat 1'), (3129, 'survive'), (3129, 'survive the rules')]

![ppo_cold_20261027_205735](ppo_cold.png)

## ppo_warm_20261028_003023

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     179 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     185 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     297 |      0.74 |                0.77 |             0.60 |              nan    |   nan    |   nan    |
|                     302 |      0.57 |                0.55 |             0.40 |                0.00 |   nan    |   nan    |
|                    1302 |      0.44 |                0.76 |             0.20 |                0.40 |     0.80 |   nan    |
|                    2302 |      0.61 |                0.86 |             0.60 |                0.80 |     0.60 |     0.40 |

Forgotten (below the bar): [(297, 'survive'), (297, 'survive the rules'), (302, 'survive'), (302, 'survive the rules'), (302, 'hunt 1 passive'), (302, 'hunt 1 aggressive'), (1302, 'survive'), (1302, 'survive the rules'), (1302, 'hunt 1 passive'), (2302, 'survive'), (2302, 'survive the rules'), (2302, 'beat 3')]

![ppo_warm_20261028_003023](ppo_warm.png)
