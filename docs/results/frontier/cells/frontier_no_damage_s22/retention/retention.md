# Retention matrices

## imitation_20261109_183750

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261109_214037

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     729 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     744 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1744 |      0.82 |                0.82 |             0.00 |              nan    |   nan    |
|                    1779 |      0.89 |                0.85 |             0.00 |                0.00 |   nan    |
|                    2779 |      0.87 |                0.90 |             0.00 |                0.00 |     0.40 |

Forgotten (below the bar): [(1744, 'survive'), (1744, 'survive the rules'), (1744, 'hunt 1 passive'), (1779, 'survive'), (1779, 'survive the rules'), (1779, 'hunt 1 passive'), (1779, 'hunt 1 aggressive'), (2779, 'survive'), (2779, 'survive the rules'), (2779, 'hunt 1 passive'), (2779, 'hunt 1 aggressive'), (2779, 'beat 1')]

![ppo_cold_20261109_214037](ppo_cold_20261109_214037.png)

## ppo_warm_20261110_011941

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     255 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     342 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     533 |      0.56 |                0.56 |             0.40 |              nan    |   nan    |   nan    |
|                     538 |      1.00 |                1.00 |             0.20 |                0.60 |   nan    |   nan    |
|                    1538 |      0.60 |                0.88 |             0.60 |                0.40 |     0.80 |   nan    |
|                    2538 |      1.00 |                0.82 |             0.60 |                0.20 |     1.00 |     0.20 |

Forgotten (below the bar): [(533, 'survive'), (533, 'survive the rules'), (533, 'hunt 1 passive'), (538, 'hunt 1 passive'), (1538, 'survive'), (1538, 'survive the rules'), (2538, 'survive the rules'), (2538, 'hunt 1 aggressive'), (2538, 'beat 3')]

![ppo_warm_20261110_011941](ppo_warm_20261110_011941.png)
