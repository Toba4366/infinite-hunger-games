# Retention matrices

## imitation_20261014_133250

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261014_163123

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     675 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     720 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1720 |      0.82 |                1.00 |             0.00 |              nan    |   nan    |
|                    1725 |      0.63 |                0.82 |             0.00 |                0.00 |   nan    |
|                    2725 |      0.76 |                0.70 |             0.00 |                0.40 |     0.40 |

Forgotten (below the bar): [(1720, 'survive'), (1720, 'hunt 1 passive'), (1725, 'survive'), (1725, 'survive the rules'), (1725, 'hunt 1 passive'), (1725, 'hunt 1 aggressive'), (2725, 'survive'), (2725, 'survive the rules'), (2725, 'hunt 1 passive'), (2725, 'beat 1')]

![ppo_cold_20261014_163123](ppo_cold.png)

## ppo_warm_20261014_195153

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     428 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     623 |      1.00 |                0.98 |           nan    |              nan    |   nan    |   nan    |
|                     988 |      0.99 |                0.61 |             0.60 |              nan    |   nan    |   nan    |
|                     993 |      0.48 |                0.70 |             0.20 |                0.40 |   nan    |   nan    |
|                    1946 |      1.00 |                0.82 |             0.60 |                0.40 |     0.40 |   nan    |
|                    2946 |      0.82 |                0.65 |             0.60 |                0.00 |     0.60 |     0.60 |

Forgotten (below the bar): [(988, 'survive the rules'), (993, 'survive'), (993, 'survive the rules'), (993, 'hunt 1 passive'), (1946, 'survive the rules'), (1946, 'beat 1'), (2946, 'survive'), (2946, 'survive the rules'), (2946, 'hunt 1 aggressive')]

![ppo_warm_20261014_195153](ppo_warm.png)
