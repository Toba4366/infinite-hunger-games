# Retention matrices

## imitation_20261026_231912

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261027_022100

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     500 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1500 |      1.00 |                1.00 |             0.00 |              nan    |   nan    |
|                    1587 |      1.00 |                1.00 |             0.00 |                0.20 |   nan    |
|                    2587 |      0.65 |                0.85 |             0.00 |                0.60 |     0.40 |

Forgotten (below the bar): [(1500, 'hunt 1 passive'), (1587, 'hunt 1 passive'), (1587, 'hunt 1 aggressive'), (2587, 'survive'), (2587, 'survive the rules'), (2587, 'hunt 1 passive'), (2587, 'beat 1')]

![ppo_cold_20261027_022100](ppo_cold.png)

## ppo_warm_20261027_055310

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     582 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                    1436 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1890 |      0.65 |                0.85 |             0.20 |              nan    |   nan    |
|                    1895 |      0.56 |                0.77 |             0.20 |                0.40 |   nan    |
|                    2437 |      0.71 |                0.88 |             0.60 |                0.40 |     0.80 |

Forgotten (below the bar): [(1890, 'survive'), (1890, 'survive the rules'), (1890, 'hunt 1 passive'), (1895, 'survive'), (1895, 'survive the rules'), (1895, 'hunt 1 passive'), (2437, 'survive'), (2437, 'survive the rules')]

![ppo_warm_20261027_055310](ppo_warm.png)
