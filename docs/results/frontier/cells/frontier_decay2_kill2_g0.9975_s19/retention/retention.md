# Retention matrices

## imitation_20261011_131001

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261011_160927

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     484 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     559 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1559 |      0.62 |                0.82 |             0.00 |              nan    |   nan    |
|                    1564 |      0.66 |                0.84 |             0.00 |                0.20 |   nan    |
|                    2564 |      1.00 |                1.00 |             0.40 |                0.80 |     0.80 |

Forgotten (below the bar): [(1559, 'survive'), (1559, 'survive the rules'), (1559, 'hunt 1 passive'), (1564, 'survive'), (1564, 'survive the rules'), (1564, 'hunt 1 passive'), (1564, 'hunt 1 aggressive'), (2564, 'hunt 1 passive')]

![ppo_cold_20261011_160927](ppo_cold.png)

## ppo_warm_20261011_193220

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     194 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     569 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     729 |      0.82 |                0.69 |             0.20 |              nan    |   nan    |   nan    |
|                     734 |      0.65 |                0.71 |             0.60 |                0.40 |   nan    |   nan    |
|                    1734 |      0.67 |                0.81 |             0.80 |                0.40 |     0.40 |   nan    |
|                    2734 |      0.65 |                0.82 |             0.40 |                0.80 |     0.60 |     0.80 |

Forgotten (below the bar): [(729, 'survive'), (729, 'survive the rules'), (729, 'hunt 1 passive'), (734, 'survive'), (734, 'survive the rules'), (1734, 'survive'), (1734, 'survive the rules'), (1734, 'beat 1'), (2734, 'survive'), (2734, 'survive the rules'), (2734, 'hunt 1 passive')]

![ppo_warm_20261011_193220](ppo_warm.png)
