# Retention matrices

## imitation_20261017_044640

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261017_075333

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                    1157 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1890 |      0.82 |                1.00 |             0.40 |              nan    |   nan    |   nan    |
|                    1895 |      0.82 |                0.65 |             0.20 |                0.20 |   nan    |   nan    |
|                    2875 |      0.51 |                0.82 |             0.60 |                0.60 |     0.60 |   nan    |
|                    3116 |      0.66 |                1.00 |             0.80 |                0.80 |     0.80 |     1.00 |

Forgotten (below the bar): [(999, 'survive'), (1890, 'survive'), (1890, 'hunt 1 passive'), (1895, 'survive'), (1895, 'survive the rules'), (1895, 'hunt 1 passive'), (1895, 'hunt 1 aggressive'), (2875, 'survive'), (2875, 'survive the rules'), (3116, 'survive')]

![ppo_cold_20261017_075333](ppo_cold.png)

## ppo_warm_20261017_111556

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     694 |      0.79 |                0.82 |             0.40 |              nan    |   nan    |   nan    |
|                     699 |      0.93 |                0.90 |             0.20 |                0.60 |   nan    |   nan    |
|                    1699 |      0.76 |                0.86 |             0.40 |                0.40 |     0.80 |   nan    |
|                    2699 |      0.85 |                0.85 |             0.80 |                0.20 |     0.80 |     0.60 |

Forgotten (below the bar): [(694, 'survive'), (694, 'survive the rules'), (694, 'hunt 1 passive'), (699, 'survive the rules'), (699, 'hunt 1 passive'), (1699, 'survive'), (1699, 'survive the rules'), (1699, 'hunt 1 passive'), (2699, 'survive'), (2699, 'survive the rules'), (2699, 'hunt 1 aggressive')]

![ppo_warm_20261017_111556](ppo_warm.png)
