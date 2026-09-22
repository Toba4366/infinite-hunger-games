# Retention matrices

## ppo_20260915_024140

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                      15 |      0.14 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                      45 |      0.23 |                0.21 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                      50 |      0.20 |                0.22 |             0.00 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                      55 |      0.22 |                0.25 |             0.00 |                0.60 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     230 |      0.31 |                0.40 |             0.00 |                1.00 |     0.60 |   nan    |   nan    |    nan    |    nan    |
|                     244 |      0.48 |                0.37 |             0.00 |                1.00 |     0.40 |     0.20 |   nan    |    nan    |    nan    |
|                     326 |      0.43 |                0.56 |             0.00 |                1.00 |     0.60 |     0.20 |     0.00 |    nan    |    nan    |
|                     571 |      0.57 |                0.61 |             0.00 |                0.80 |     0.20 |     0.40 |     0.20 |      0.20 |    nan    |
|                    1571 |      0.60 |                0.61 |             0.00 |                1.00 |     0.20 |     0.20 |     0.20 |      0.20 |      0.20 |

Forgotten (below the bar): [(15, 'survive'), (45, 'survive'), (45, 'survive the rules'), (50, 'survive'), (50, 'survive the rules'), (50, 'hunt 1 passive'), (55, 'survive'), (55, 'survive the rules'), (55, 'hunt 1 passive'), (230, 'survive'), (230, 'hunt 1 passive'), (244, 'survive'), (244, 'hunt 1 passive'), (244, 'beat 1'), (244, 'beat 3'), (326, 'survive'), (326, 'hunt 1 passive'), (326, 'beat 3'), (326, 'beat 7'), (571, 'survive'), (571, 'hunt 1 passive'), (571, 'beat 1'), (571, 'beat 3'), (571, 'beat 7'), (571, 'beat 11'), (1571, 'hunt 1 passive'), (1571, 'beat 1'), (1571, 'beat 3'), (1571, 'beat 7'), (1571, 'beat 11'), (1571, 'beat 23')]

![ppo_20260915_024140](ppo_20260915_024140.png)

## reinforce_20260914_233634

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     121 |      0.25 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     321 |      0.13 |                0.14 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     326 |      0.14 |                0.22 |             0.00 |              nan    |   nan    |   nan    |   nan    |
|                     331 |      0.14 |                0.19 |             0.00 |                0.20 |   nan    |   nan    |   nan    |
|                    1331 |      0.19 |                0.20 |             0.00 |                0.80 |     0.20 |   nan    |   nan    |
|                    2331 |      0.25 |                0.26 |             0.00 |                0.60 |     0.00 |     0.00 |   nan    |
|                    3331 |      0.27 |                0.30 |             0.00 |                0.60 |     0.40 |     0.20 |     0.20 |

Forgotten (below the bar): [(121, 'survive'), (321, 'survive'), (321, 'survive the rules'), (326, 'survive'), (326, 'survive the rules'), (326, 'hunt 1 passive'), (331, 'survive'), (331, 'survive the rules'), (331, 'hunt 1 passive'), (331, 'hunt 1 aggressive'), (1331, 'survive'), (1331, 'survive the rules'), (1331, 'hunt 1 passive'), (1331, 'beat 1'), (2331, 'survive'), (2331, 'survive the rules'), (2331, 'hunt 1 passive'), (2331, 'beat 1'), (2331, 'beat 3'), (3331, 'survive'), (3331, 'survive the rules'), (3331, 'hunt 1 passive'), (3331, 'beat 1'), (3331, 'beat 3'), (3331, 'beat 7')]

![reinforce_20260914_233634](reinforce_20260914_233634.png)
