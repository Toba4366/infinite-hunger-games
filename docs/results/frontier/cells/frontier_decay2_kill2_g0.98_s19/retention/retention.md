# Retention matrices

## imitation_20261010_191721

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261010_221025

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     394 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     401 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1401 |      1.00 |                1.00 |             0.00 |              nan    |   nan    |
|                    1406 |      0.35 |                0.43 |             0.20 |                0.40 |   nan    |
|                    2406 |      0.65 |                0.84 |             0.60 |                0.40 |     0.80 |

Forgotten (below the bar): [(1401, 'hunt 1 passive'), (1406, 'survive'), (1406, 'survive the rules'), (1406, 'hunt 1 passive'), (2406, 'survive'), (2406, 'survive the rules')]

![ppo_cold_20261010_221025](ppo_cold.png)

## ppo_warm_20261011_013336

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     157 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     162 |      0.82 |                0.82 |           nan    |              nan    |   nan    |   nan    |
|                     253 |      1.00 |                0.93 |             0.40 |              nan    |   nan    |   nan    |
|                     258 |      0.82 |                0.97 |             0.40 |                0.40 |   nan    |   nan    |
|                    1258 |      0.59 |                0.63 |             0.40 |                0.40 |     0.80 |   nan    |
|                    2258 |      1.00 |                1.00 |             0.00 |                0.20 |     0.20 |     0.00 |

Forgotten (below the bar): [(162, 'survive'), (162, 'survive the rules'), (253, 'survive the rules'), (253, 'hunt 1 passive'), (258, 'survive'), (258, 'hunt 1 passive'), (1258, 'survive'), (1258, 'survive the rules'), (1258, 'hunt 1 passive'), (2258, 'hunt 1 passive'), (2258, 'hunt 1 aggressive'), (2258, 'beat 1'), (2258, 'beat 3')]

![ppo_warm_20261011_013336](ppo_warm.png)
