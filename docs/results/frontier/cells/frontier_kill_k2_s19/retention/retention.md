# Retention matrices

## imitation_20261012_064116

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261012_094136

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     306 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     311 |      0.87 |                0.91 |           nan    |              nan    |   nan    |   nan    |
|                    1051 |      0.53 |                0.67 |             0.80 |              nan    |   nan    |   nan    |
|                    1056 |      0.66 |                0.58 |             0.60 |                0.60 |   nan    |   nan    |
|                    1738 |      0.88 |                0.98 |             0.60 |                1.00 |     0.80 |   nan    |
|                    2738 |      0.68 |                0.86 |             0.60 |                1.00 |     1.00 |     0.80 |

Forgotten (below the bar): [(311, 'survive'), (311, 'survive the rules'), (1051, 'survive'), (1051, 'survive the rules'), (1056, 'survive'), (1056, 'survive the rules'), (1738, 'survive'), (2738, 'survive'), (2738, 'survive the rules')]

![ppo_cold_20261012_094136](ppo_cold.png)

## ppo_warm_20261012_133104

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                       4 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     671 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     917 |      0.66 |                0.68 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                     922 |      1.00 |                1.00 |             0.40 |                0.40 |   nan    |   nan    |   nan    |
|                    1353 |      1.00 |                1.00 |             0.60 |                0.20 |     1.00 |   nan    |   nan    |
|                    1845 |      1.00 |                1.00 |             0.80 |                0.40 |     0.80 |     0.80 |   nan    |
|                    2845 |      0.70 |                0.85 |             0.40 |                0.40 |     0.40 |     1.00 |     0.40 |

Forgotten (below the bar): [(917, 'survive'), (917, 'survive the rules'), (917, 'hunt 1 passive'), (922, 'hunt 1 passive'), (1353, 'hunt 1 aggressive'), (2845, 'survive'), (2845, 'survive the rules'), (2845, 'hunt 1 passive'), (2845, 'beat 1'), (2845, 'beat 7')]

![ppo_warm_20261012_133104](ppo_warm.png)
