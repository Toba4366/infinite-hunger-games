# Retention matrices

## imitation_20261018_171203

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261018_201323

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     972 |      1.00 |              nan    |           nan    |              nan    |
|                    1054 |      1.00 |                1.00 |           nan    |              nan    |
|                    2054 |      0.72 |                0.85 |             0.00 |              nan    |
|                    2191 |      0.72 |                0.72 |             0.00 |                0.00 |

Forgotten (below the bar): [(2054, 'survive'), (2054, 'survive the rules'), (2054, 'hunt 1 passive'), (2191, 'survive'), (2191, 'survive the rules'), (2191, 'hunt 1 passive'), (2191, 'hunt 1 aggressive')]

![ppo_cold_20261018_201323](ppo_cold.png)

## ppo_warm_20261018_234548

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     665 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     993 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1487 |      0.82 |                1.00 |             0.40 |              nan    |   nan    |   nan    |
|                    1492 |      0.66 |                0.93 |             0.60 |                0.40 |   nan    |   nan    |
|                    2152 |      1.00 |                1.00 |             0.60 |                0.60 |     0.60 |   nan    |
|                    2275 |      0.85 |                1.00 |             0.60 |                0.80 |     0.80 |     0.60 |

Forgotten (below the bar): [(1487, 'survive'), (1487, 'hunt 1 passive'), (1492, 'survive'), (1492, 'survive the rules'), (2275, 'survive')]

![ppo_warm_20261018_234548](ppo_warm.png)
