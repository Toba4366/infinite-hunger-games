# Retention matrices

## imitation_20261015_163016

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261015_193143

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     722 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     908 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1908 |      0.82 |                0.82 |             0.20 |              nan    |   nan    |
|                    1913 |      0.68 |                0.68 |             0.20 |                0.60 |   nan    |
|                    2785 |      1.00 |                1.00 |             0.60 |                0.20 |     0.80 |

Forgotten (below the bar): [(1908, 'survive'), (1908, 'survive the rules'), (1908, 'hunt 1 passive'), (1913, 'survive'), (1913, 'survive the rules'), (1913, 'hunt 1 passive'), (2785, 'hunt 1 aggressive')]

![ppo_cold_20261015_193143](ppo_cold.png)

## ppo_warm_20261015_230034

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     366 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     371 |      1.00 |                0.86 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     832 |      0.86 |                0.88 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                     837 |      0.53 |                0.66 |             0.20 |                0.20 |   nan    |   nan    |   nan    |
|                    1074 |      1.00 |                1.00 |             0.60 |                0.60 |     1.00 |   nan    |   nan    |
|                    2074 |      0.43 |                0.74 |             0.40 |                0.60 |     0.40 |     0.60 |   nan    |
|                    3074 |      0.46 |                0.82 |             0.40 |                0.80 |     0.60 |     0.20 |     0.20 |

Forgotten (below the bar): [(371, 'survive the rules'), (832, 'survive'), (832, 'survive the rules'), (832, 'hunt 1 passive'), (837, 'survive'), (837, 'survive the rules'), (837, 'hunt 1 passive'), (837, 'hunt 1 aggressive'), (2074, 'survive'), (2074, 'survive the rules'), (2074, 'hunt 1 passive'), (2074, 'beat 1'), (3074, 'survive'), (3074, 'survive the rules'), (3074, 'hunt 1 passive'), (3074, 'beat 3'), (3074, 'beat 7')]

![ppo_warm_20261015_230034](ppo_warm.png)
