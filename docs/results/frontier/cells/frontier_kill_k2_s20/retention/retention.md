# Retention matrices

## imitation_20261016_103855

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261016_134349

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |
|                    1157 |      1.00 |                1.00 |           nan    |              nan    |
|                    2157 |      0.65 |                0.84 |             0.00 |              nan    |
|                    2162 |      0.65 |                0.82 |             0.00 |                0.60 |

Forgotten (below the bar): [(999, 'survive'), (2157, 'survive'), (2157, 'survive the rules'), (2157, 'hunt 1 passive'), (2162, 'survive'), (2162, 'survive the rules'), (2162, 'hunt 1 passive')]

![ppo_cold_20261016_134349](ppo_cold.png)

## ppo_warm_20261016_171000

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     608 |      0.66 |                0.84 |             0.60 |              nan    |   nan    |   nan    |
|                     613 |      0.65 |                0.82 |             0.40 |                0.60 |   nan    |   nan    |
|                    1613 |      0.82 |                0.84 |             0.60 |                0.80 |     0.60 |   nan    |
|                    2566 |      0.82 |                1.00 |             0.60 |                0.20 |     0.80 |     0.80 |

Forgotten (below the bar): [(608, 'survive'), (608, 'survive the rules'), (613, 'survive'), (613, 'survive the rules'), (613, 'hunt 1 passive'), (1613, 'survive'), (1613, 'survive the rules'), (2566, 'survive'), (2566, 'hunt 1 aggressive')]

![ppo_warm_20261016_171000](ppo_warm.png)
