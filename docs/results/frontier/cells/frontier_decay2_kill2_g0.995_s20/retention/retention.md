# Retention matrices

## imitation_20261015_065959

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261015_100648

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |   nan    |
|                    1157 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    2157 |      0.68 |                1.00 |             0.00 |              nan    |   nan    |
|                    2162 |      1.00 |                0.68 |             0.00 |                0.20 |   nan    |
|                    3129 |      0.71 |                0.97 |             0.20 |                0.80 |     0.80 |

Forgotten (below the bar): [(999, 'survive'), (2157, 'survive'), (2157, 'hunt 1 passive'), (2162, 'survive the rules'), (2162, 'hunt 1 passive'), (2162, 'hunt 1 aggressive'), (3129, 'survive'), (3129, 'hunt 1 passive')]

![ppo_cold_20261015_100648](ppo_cold.png)

## ppo_warm_20261015_135038

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     620 |      0.68 |                1.00 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                     625 |      0.82 |                1.00 |             0.60 |                0.40 |   nan    |   nan    |   nan    |
|                     814 |      0.84 |                0.84 |             0.20 |                0.40 |     1.00 |   nan    |   nan    |
|                    1814 |      0.44 |                0.92 |             0.40 |                0.60 |     0.60 |     0.20 |   nan    |
|                    2814 |      0.65 |                1.00 |             0.60 |                0.40 |     0.60 |     0.00 |     0.20 |

Forgotten (below the bar): [(620, 'survive'), (620, 'hunt 1 passive'), (625, 'survive'), (814, 'survive'), (814, 'survive the rules'), (814, 'hunt 1 passive'), (1814, 'survive'), (1814, 'survive the rules'), (1814, 'hunt 1 passive'), (1814, 'beat 3'), (2814, 'survive'), (2814, 'beat 3'), (2814, 'beat 7')]

![ppo_warm_20261015_135038](ppo_warm.png)
