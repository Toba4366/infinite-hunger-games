# Retention matrices

## imitation_20261004_071921

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261004_144849

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     314 |      1.00 |              nan    |           nan    |              nan    |
|                     362 |      0.98 |                1.00 |           nan    |              nan    |
|                    1362 |      0.75 |                0.82 |             0.00 |              nan    |
|                    2362 |      0.16 |                0.48 |             0.00 |                0.00 |

Forgotten (below the bar): [(1362, 'survive'), (1362, 'survive the rules'), (1362, 'hunt 1 passive'), (2362, 'survive'), (2362, 'survive the rules'), (2362, 'hunt 1 passive'), (2362, 'hunt 1 aggressive')]

![ppo_cold_20261004_144849](ppo_cold.png)

## ppo_warm_20261004_181130

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |
|                    1853 |      1.00 |                1.00 |           nan    |              nan    |
|                    2853 |      0.36 |                0.76 |             0.00 |              nan    |
|                    2858 |      0.48 |                0.51 |             0.00 |                0.40 |

Forgotten (below the bar): [(999, 'survive'), (2853, 'survive'), (2853, 'survive the rules'), (2853, 'hunt 1 passive'), (2858, 'survive'), (2858, 'survive the rules'), (2858, 'hunt 1 passive')]

![ppo_warm_20261004_181130](ppo_warm.png)

## reinforce_cold_20261004_095918

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      0.82 |              nan    |           nan    |              nan    |
|                    1999 |      0.73 |                1.00 |           nan    |              nan    |
|                    2999 |      0.16 |                0.25 |             0.00 |              nan    |
|                    3055 |      0.16 |                0.40 |             0.00 |                0.00 |

Forgotten (below the bar): [(999, 'survive'), (1999, 'survive'), (2999, 'survive'), (2999, 'survive the rules'), (2999, 'hunt 1 passive'), (3055, 'survive'), (3055, 'survive the rules'), (3055, 'hunt 1 passive'), (3055, 'hunt 1 aggressive')]

![reinforce_cold_20261004_095918](reinforce_cold.png)

## reinforce_warm_20261004_120728

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                     362 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     367 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     461 |      0.74 |                0.84 |             0.60 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     466 |      0.81 |                0.85 |             0.40 |                0.20 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     827 |      0.58 |                0.81 |             0.40 |                0.00 |     0.40 |   nan    |   nan    |    nan    |    nan    |
|                    1382 |      0.99 |                0.99 |             0.40 |                0.60 |     0.80 |     0.40 |   nan    |    nan    |    nan    |
|                    1773 |      0.90 |                1.00 |             0.80 |                0.80 |     0.80 |     1.00 |     0.20 |    nan    |    nan    |
|                    1793 |      1.00 |                1.00 |             0.60 |                0.80 |     0.80 |     0.60 |     0.20 |      0.20 |    nan    |
|                    1814 |      1.00 |                1.00 |             0.40 |                1.00 |     0.80 |     0.40 |     0.20 |      0.00 |      0.20 |

Forgotten (below the bar): [(461, 'survive'), (461, 'survive the rules'), (466, 'survive'), (466, 'survive the rules'), (466, 'hunt 1 passive'), (466, 'hunt 1 aggressive'), (827, 'survive'), (827, 'survive the rules'), (827, 'hunt 1 passive'), (827, 'hunt 1 aggressive'), (827, 'beat 1'), (1382, 'hunt 1 passive'), (1382, 'beat 3'), (1773, 'survive'), (1773, 'beat 7'), (1793, 'beat 7'), (1793, 'beat 11'), (1814, 'hunt 1 passive'), (1814, 'beat 3'), (1814, 'beat 7'), (1814, 'beat 11'), (1814, 'beat 23')]

![reinforce_warm_20261004_120728](reinforce_warm.png)
