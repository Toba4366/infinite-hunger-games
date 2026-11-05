# Retention matrices

## imitation_20261016_193834

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261016_224425

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |   nan    |
|                    1157 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    2157 |      0.82 |                0.84 |             0.00 |              nan    |   nan    |
|                    2162 |      1.00 |                1.00 |             0.00 |                0.00 |   nan    |
|                    3129 |      0.82 |                1.00 |             0.60 |                0.40 |     0.80 |

Forgotten (below the bar): [(999, 'survive'), (2157, 'survive'), (2157, 'survive the rules'), (2157, 'hunt 1 passive'), (2162, 'hunt 1 passive'), (2162, 'hunt 1 aggressive'), (3129, 'survive')]

![ppo_cold_20261016_224425](ppo_cold.png)

## ppo_warm_20261017_021805

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     546 |      0.60 |                0.68 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                     551 |      0.54 |                0.70 |             0.40 |                0.40 |   nan    |   nan    |   nan    |
|                    1008 |      1.00 |                0.93 |             0.40 |                0.20 |     0.80 |   nan    |   nan    |
|                    1898 |      1.00 |                0.82 |             0.60 |                0.80 |     0.60 |     0.40 |   nan    |
|                    2898 |      1.00 |                0.88 |             1.00 |                0.60 |     0.40 |     0.60 |     0.20 |

Forgotten (below the bar): [(546, 'survive'), (546, 'survive the rules'), (546, 'hunt 1 passive'), (551, 'survive'), (551, 'survive the rules'), (551, 'hunt 1 passive'), (1008, 'survive the rules'), (1008, 'hunt 1 passive'), (1008, 'hunt 1 aggressive'), (1898, 'survive the rules'), (1898, 'beat 3'), (2898, 'survive the rules'), (2898, 'beat 1'), (2898, 'beat 7')]

![ppo_warm_20261017_021805](ppo_warm.png)
