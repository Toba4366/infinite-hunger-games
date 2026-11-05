# Retention matrices

## imitation_20261012_161034

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261012_190946

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     306 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     311 |      0.87 |                0.91 |           nan    |              nan    |   nan    |   nan    |
|                    1113 |      0.97 |                1.00 |             0.40 |              nan    |   nan    |   nan    |
|                    1118 |      0.36 |                0.64 |             0.60 |                0.80 |   nan    |   nan    |
|                    2118 |      1.00 |                0.93 |             0.60 |                0.60 |     1.00 |   nan    |
|                    3118 |      0.82 |                1.00 |             0.80 |                0.80 |     1.00 |     0.40 |

Forgotten (below the bar): [(311, 'survive'), (311, 'survive the rules'), (1113, 'hunt 1 passive'), (1118, 'survive'), (1118, 'survive the rules'), (2118, 'survive the rules'), (3118, 'survive'), (3118, 'beat 3')]

![ppo_cold_20261012_190946](ppo_cold.png)

## ppo_warm_20261012_224102

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                       4 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     671 |      1.00 |                0.99 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     956 |      0.82 |                0.82 |             0.80 |              nan    |   nan    |   nan    |   nan    |
|                     961 |      0.73 |                0.86 |             0.80 |                0.20 |   nan    |   nan    |   nan    |
|                    1764 |      0.61 |                0.76 |             0.80 |                0.60 |     1.00 |   nan    |   nan    |
|                    1866 |      1.00 |                1.00 |             0.80 |                0.40 |     0.80 |     0.40 |   nan    |
|                    2866 |      1.00 |                1.00 |             0.80 |                0.80 |     0.60 |     0.20 |     0.60 |

Forgotten (below the bar): [(956, 'survive'), (956, 'survive the rules'), (961, 'survive'), (961, 'survive the rules'), (961, 'hunt 1 aggressive'), (1764, 'survive'), (1764, 'survive the rules'), (1866, 'beat 3'), (2866, 'beat 3')]

![ppo_warm_20261012_224102](ppo_warm.png)
