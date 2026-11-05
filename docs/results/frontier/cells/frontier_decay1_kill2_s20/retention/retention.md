# Retention matrices

## imitation_20261016_012831

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261016_043228

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |
|                    1157 |      1.00 |                1.00 |           nan    |              nan    |
|                    2149 |      0.82 |                1.00 |             0.40 |              nan    |
|                    2154 |      0.80 |                0.82 |             0.20 |                0.60 |

Forgotten (below the bar): [(999, 'survive'), (2149, 'survive'), (2149, 'hunt 1 passive'), (2154, 'survive'), (2154, 'survive the rules'), (2154, 'hunt 1 passive')]

![ppo_cold_20261016_043228](ppo_cold.png)

## ppo_warm_20261016_081225

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     567 |      0.35 |                0.70 |             0.40 |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     572 |      0.75 |                0.60 |             0.40 |                0.20 |   nan    |   nan    |   nan    |    nan    |
|                     995 |      0.82 |                1.00 |             0.40 |                0.60 |     0.80 |   nan    |   nan    |    nan    |
|                    1560 |      0.73 |                0.88 |             0.80 |                0.60 |     0.60 |     0.60 |   nan    |    nan    |
|                    2560 |      0.57 |                0.69 |             0.80 |                0.80 |     0.80 |     0.60 |     0.00 |    nan    |
|                    2795 |      0.75 |                0.85 |             1.00 |                0.40 |     0.60 |     0.20 |     0.20 |      0.40 |

Forgotten (below the bar): [(567, 'survive'), (567, 'survive the rules'), (567, 'hunt 1 passive'), (572, 'survive'), (572, 'survive the rules'), (572, 'hunt 1 passive'), (572, 'hunt 1 aggressive'), (995, 'survive'), (995, 'hunt 1 passive'), (1560, 'survive'), (1560, 'survive the rules'), (2560, 'survive'), (2560, 'survive the rules'), (2560, 'beat 7'), (2795, 'survive'), (2795, 'survive the rules'), (2795, 'beat 3'), (2795, 'beat 7'), (2795, 'beat 11')]

![ppo_warm_20261016_081225](ppo_warm.png)
