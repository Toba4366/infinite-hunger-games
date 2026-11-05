# Retention matrices

## imitation_20261018_081144

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261018_110907

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     474 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     512 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1297 |      0.76 |                0.65 |             0.20 |              nan    |   nan    |
|                    1302 |      0.82 |                0.82 |             0.60 |                0.60 |   nan    |
|                    2302 |      0.81 |                0.90 |             0.60 |                0.40 |     1.00 |

Forgotten (below the bar): [(1297, 'survive'), (1297, 'survive the rules'), (1297, 'hunt 1 passive'), (1302, 'survive'), (1302, 'survive the rules'), (2302, 'survive'), (2302, 'survive the rules')]

![ppo_cold_20261018_110907](ppo_cold.png)

## ppo_warm_20261018_144139

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     470 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     475 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     688 |      0.65 |                0.66 |             0.60 |              nan    |   nan    |   nan    |   nan    |
|                     693 |      0.82 |                1.00 |             0.40 |                0.40 |   nan    |   nan    |   nan    |
|                     901 |      0.71 |                0.88 |             0.40 |                0.00 |     0.60 |   nan    |   nan    |
|                    1901 |      0.48 |                0.82 |             0.80 |                0.60 |     0.80 |     0.60 |   nan    |
|                    2901 |      0.75 |                0.79 |             0.60 |                0.80 |     1.00 |     0.40 |     0.60 |

Forgotten (below the bar): [(688, 'survive'), (688, 'survive the rules'), (693, 'survive'), (693, 'hunt 1 passive'), (901, 'survive'), (901, 'survive the rules'), (901, 'hunt 1 passive'), (901, 'hunt 1 aggressive'), (1901, 'survive'), (1901, 'survive the rules'), (2901, 'survive'), (2901, 'survive the rules'), (2901, 'beat 3')]

![ppo_warm_20261018_144139](ppo_warm.png)
