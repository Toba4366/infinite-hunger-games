# Retention matrices

## imitation_20261019_105811

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261019_140639

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |   beat 11 |   beat 23 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|----------:|----------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                     500 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1500 |      0.82 |                0.82 |             0.00 |              nan    |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    1514 |      0.82 |                1.00 |             0.00 |                0.20 |   nan    |   nan    |   nan    |    nan    |    nan    |
|                    2514 |      1.00 |                1.00 |             0.20 |                0.20 |     0.60 |   nan    |   nan    |    nan    |    nan    |
|                    2623 |      0.82 |                0.82 |             0.60 |                0.80 |     0.40 |     0.20 |   nan    |    nan    |    nan    |
|                    3071 |      0.82 |                1.00 |             0.60 |                0.40 |     0.80 |     1.00 |     0.40 |    nan    |    nan    |
|                    3077 |      0.68 |                0.82 |             0.60 |                0.40 |     0.60 |     0.60 |     0.40 |      0.20 |    nan    |
|                    3137 |      1.00 |                1.00 |             0.60 |                0.80 |     0.60 |     0.60 |     0.20 |      0.40 |      0.40 |

Forgotten (below the bar): [(1500, 'survive'), (1500, 'survive the rules'), (1500, 'hunt 1 passive'), (1514, 'survive'), (1514, 'hunt 1 passive'), (1514, 'hunt 1 aggressive'), (2514, 'hunt 1 passive'), (2514, 'hunt 1 aggressive'), (2623, 'survive'), (2623, 'survive the rules'), (2623, 'beat 1'), (2623, 'beat 3'), (3071, 'survive'), (3071, 'beat 7'), (3077, 'survive'), (3077, 'survive the rules'), (3077, 'beat 7'), (3077, 'beat 11'), (3137, 'beat 7'), (3137, 'beat 11'), (3137, 'beat 23')]

![ppo_cold_20261019_140639](ppo_cold.png)

## ppo_warm_20261019_174220

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     582 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                    1436 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1675 |      0.82 |                0.84 |             0.20 |              nan    |   nan    |   nan    |
|                    1680 |      0.56 |                0.67 |             0.40 |                0.40 |   nan    |   nan    |
|                    1908 |      1.00 |                0.90 |             0.40 |                0.40 |     0.20 |   nan    |
|                    2743 |      0.82 |                1.00 |             0.60 |                0.80 |     0.40 |     0.40 |

Forgotten (below the bar): [(1675, 'survive'), (1675, 'survive the rules'), (1675, 'hunt 1 passive'), (1680, 'survive'), (1680, 'survive the rules'), (1680, 'hunt 1 passive'), (1908, 'survive the rules'), (1908, 'hunt 1 passive'), (1908, 'beat 1'), (2743, 'survive'), (2743, 'beat 1'), (2743, 'beat 3')]

![ppo_warm_20261019_174220](ppo_warm.png)
