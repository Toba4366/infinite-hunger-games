# Retention matrices

## imitation_20261017_225755

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261018_021232

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |
|------------------------:|----------:|--------------------:|-----------------:|
|                     999 |      1.00 |              nan    |           nan    |
|                    1999 |      1.00 |                1.00 |           nan    |
|                    2999 |      0.85 |                0.67 |             0.00 |

Forgotten (below the bar): [(2999, 'survive'), (2999, 'survive the rules'), (2999, 'hunt 1 passive')]

![ppo_cold_20261018_021232](ppo_cold.png)

## ppo_warm_20261018_054359

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      1.00 |              nan    |           nan    |              nan    |
|                    1999 |      1.00 |                0.85 |           nan    |              nan    |
|                    2832 |      0.82 |                0.82 |             0.20 |              nan    |
|                    2837 |      0.88 |                0.88 |             0.20 |                0.20 |

Forgotten (below the bar): [(1999, 'survive the rules'), (2832, 'survive'), (2832, 'survive the rules'), (2832, 'hunt 1 passive'), (2837, 'survive'), (2837, 'survive the rules'), (2837, 'hunt 1 passive'), (2837, 'hunt 1 aggressive')]

![ppo_warm_20261018_054359](ppo_warm.png)
