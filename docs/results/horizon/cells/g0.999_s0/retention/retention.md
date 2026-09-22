# Retention matrices

## ppo_20260912_180631

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                      15 |      0.15 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                      45 |      0.28 |                0.20 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                      50 |      0.20 |                0.26 |             0.00 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                      55 |      0.23 |                0.24 |             0.00 |                0.80 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     392 |      0.57 |                0.53 |             0.00 |                0.80 |     0.40 |   nan    |   nan    |    nan    |    nan    |
|                     402 |      0.47 |                0.63 |             0.00 |                0.80 |     0.60 |     0.20 |   nan    |    nan    |    nan    |
|                     744 |      0.57 |                0.78 |             0.00 |                1.00 |     0.40 |     0.20 |     0.20 |    nan    |    nan    |
|                     884 |      0.41 |                0.50 |             0.00 |                0.80 |     0.40 |     0.40 |     0.60 |      0.00 |    nan    |
|                     978 |      0.49 |                0.60 |             0.00 |                0.60 |     0.40 |     0.20 |     0.20 |      0.40 |      0.20 |

Forgotten (below the bar): [(15, 'survive'), (45, 'survive'), (45, 'survive the rules'), (50, 'survive'), (50, 'survive the rules'), (50, 'hunt 1 passive'), (55, 'survive'), (55, 'survive the rules'), (55, 'hunt 1 passive'), (392, 'survive'), (392, 'hunt 1 passive'), (392, 'beat 1'), (402, 'survive'), (402, 'hunt 1 passive'), (402, 'beat 3'), (744, 'survive'), (744, 'hunt 1 passive'), (744, 'beat 1'), (744, 'beat 3'), (744, 'beat 7'), (884, 'survive'), (884, 'hunt 1 passive'), (884, 'beat 1'), (884, 'beat 3'), (884, 'beat 11'), (978, 'survive'), (978, 'hunt 1 passive'), (978, 'beat 1'), (978, 'beat 3'), (978, 'beat 7'), (978, 'beat 11'), (978, 'beat 23')]

![ppo_20260912_180631](ppo_20260912_180631.png)

## reinforce_20260912_161006

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|
|                     148 |      0.13 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                     214 |      0.12 |                0.14 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |
|                    1214 |      0.23 |                0.24 |             0.00 |              nan    |   nan    |   nan    |   nan    |    nan    |
|                    1219 |      0.22 |                0.24 |             0.00 |                0.60 |   nan    |   nan    |   nan    |    nan    |
|                    1485 |      0.26 |                0.26 |             0.00 |                0.40 |     0.20 |   nan    |   nan    |    nan    |
|                    1500 |      0.26 |                0.26 |             0.00 |                0.60 |     0.40 |     0.20 |   nan    |    nan    |
|                    2500 |      0.36 |                0.51 |             0.00 |                0.80 |     0.20 |     0.20 |     0.00 |    nan    |
|                    3476 |      0.48 |                0.54 |             0.00 |                0.80 |     0.80 |     0.60 |     0.80 |      0.20 |

Forgotten (below the bar): [(148, 'survive'), (214, 'survive'), (214, 'survive the rules'), (1214, 'survive'), (1214, 'survive the rules'), (1214, 'hunt 1 passive'), (1219, 'survive'), (1219, 'survive the rules'), (1219, 'hunt 1 passive'), (1485, 'survive'), (1485, 'survive the rules'), (1485, 'hunt 1 passive'), (1485, 'hunt 1 aggressive'), (1485, 'beat 1'), (1500, 'survive'), (1500, 'survive the rules'), (1500, 'hunt 1 passive'), (1500, 'beat 1'), (1500, 'beat 3'), (2500, 'survive'), (2500, 'hunt 1 passive'), (2500, 'beat 1'), (2500, 'beat 3'), (2500, 'beat 7'), (3476, 'survive'), (3476, 'hunt 1 passive'), (3476, 'beat 11')]

![reinforce_20260912_161006](reinforce_20260912_161006.png)
