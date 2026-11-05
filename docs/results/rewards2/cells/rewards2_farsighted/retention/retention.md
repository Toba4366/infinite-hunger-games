# Retention matrices

## imitation_20261003_152816

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261004_011653

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     686 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     730 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1730 |      0.86 |                1.00 |             0.00 |              nan    |   nan    |
|                    1805 |      0.82 |                0.82 |             0.00 |                0.00 |   nan    |
|                    2805 |      0.54 |                0.85 |             0.00 |                0.00 |     0.20 |

Forgotten (below the bar): [(1730, 'survive'), (1730, 'hunt 1 passive'), (1805, 'survive'), (1805, 'survive the rules'), (1805, 'hunt 1 passive'), (1805, 'hunt 1 aggressive'), (2805, 'survive'), (2805, 'survive the rules'), (2805, 'hunt 1 passive'), (2805, 'hunt 1 aggressive'), (2805, 'beat 1')]

![ppo_cold_20261004_011653](ppo_cold.png)

## ppo_warm_20261004_043849

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     976 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     986 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1416 |      0.55 |                0.78 |             0.40 |              nan    |   nan    |
|                    1421 |      0.90 |                0.67 |             0.40 |                0.20 |   nan    |
|                    2421 |      0.79 |                0.74 |             0.20 |                0.20 |     0.60 |

Forgotten (below the bar): [(1416, 'survive'), (1416, 'survive the rules'), (1416, 'hunt 1 passive'), (1421, 'survive'), (1421, 'survive the rules'), (1421, 'hunt 1 passive'), (1421, 'hunt 1 aggressive'), (2421, 'survive'), (2421, 'survive the rules'), (2421, 'hunt 1 passive'), (2421, 'hunt 1 aggressive')]

![ppo_warm_20261004_043849](ppo_warm.png)

## reinforce_cold_20261003_181118

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.98 |              nan    |           nan    |              nan    |
|                    1999 |      1.00 |                1.00 |           nan    |              nan    |
|                    2999 |      0.64 |                0.66 |             0.00 |              nan    |
|                    3120 |      0.48 |                0.54 |             0.00 |                0.20 |

Forgotten (below the bar): [(2999, 'survive'), (2999, 'survive the rules'), (2999, 'hunt 1 passive'), (3120, 'survive'), (3120, 'survive the rules'), (3120, 'hunt 1 passive'), (3120, 'hunt 1 aggressive')]

![reinforce_cold_20261003_181118](reinforce_cold.png)

## reinforce_warm_20261003_222219

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                     107 |      0.82 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     117 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     122 |      1.00 |                1.00 |             0.20 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     127 |      1.00 |                1.00 |             0.60 |                0.20 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     141 |      0.86 |                1.00 |             0.60 |                0.40 |     0.60 |   nan    |   nan    |    nan    |    nan    |
|                     294 |      0.88 |                0.93 |             0.40 |                0.40 |     0.60 |     0.80 |   nan    |    nan    |    nan    |
|                     987 |      0.90 |                0.80 |             0.60 |                0.20 |     1.00 |     0.40 |     0.40 |    nan    |    nan    |
|                    1173 |      0.64 |                1.00 |             0.20 |                0.20 |     0.80 |     0.40 |     0.00 |      0.60 |    nan    |
|                    2173 |      0.70 |                0.82 |             0.00 |                0.20 |     0.40 |     0.20 |     0.40 |      0.20 |      0.00 |

Forgotten (below the bar): [(107, 'survive'), (122, 'hunt 1 passive'), (127, 'hunt 1 aggressive'), (141, 'survive'), (294, 'survive'), (294, 'survive the rules'), (294, 'hunt 1 passive'), (987, 'survive'), (987, 'survive the rules'), (987, 'hunt 1 aggressive'), (987, 'beat 3'), (987, 'beat 7'), (1173, 'survive'), (1173, 'hunt 1 passive'), (1173, 'hunt 1 aggressive'), (1173, 'beat 3'), (1173, 'beat 7'), (2173, 'survive'), (2173, 'survive the rules'), (2173, 'hunt 1 passive'), (2173, 'hunt 1 aggressive'), (2173, 'beat 1'), (2173, 'beat 3'), (2173, 'beat 7'), (2173, 'beat 11'), (2173, 'beat 23')]

![reinforce_warm_20261003_222219](reinforce_warm.png)
