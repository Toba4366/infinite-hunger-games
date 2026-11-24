# Retention matrices

## imitation_20261108_235644

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261109_025824

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     729 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     744 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1744 |      0.57 |                0.96 |             0.20 |              nan    |   nan    |
|                    1749 |      0.65 |                0.86 |             0.40 |                0.00 |   nan    |
|                    2721 |      0.77 |                0.70 |             0.40 |                0.60 |     0.80 |

Forgotten (below the bar): [(1744, 'survive'), (1744, 'hunt 1 passive'), (1749, 'survive'), (1749, 'survive the rules'), (1749, 'hunt 1 passive'), (1749, 'hunt 1 aggressive'), (2721, 'survive'), (2721, 'survive the rules'), (2721, 'hunt 1 passive')]

![ppo_cold_20261109_025824](ppo_cold_20261109_025824.png)

## ppo_warm_20261109_062155

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     255 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     342 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     911 |      0.74 |                0.90 |             0.40 |              nan    |   nan    |   nan    |
|                     916 |      1.00 |                1.00 |             0.20 |                0.40 |   nan    |   nan    |
|                    1615 |      0.82 |                0.82 |             0.60 |                0.60 |     0.60 |   nan    |
|                    2615 |      0.69 |                0.95 |             0.60 |                0.60 |     1.00 |     0.60 |

Forgotten (below the bar): [(911, 'survive'), (911, 'survive the rules'), (911, 'hunt 1 passive'), (916, 'hunt 1 passive'), (1615, 'survive'), (1615, 'survive the rules'), (2615, 'survive')]

![ppo_warm_20261109_062155](ppo_warm_20261109_062155.png)
