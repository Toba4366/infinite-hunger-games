# Retention matrices

## imitation_20261010_014327

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261010_044022

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     516 |      0.95 |              nan    |           nan    |              nan    |   nan    |
|                     534 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1364 |      0.70 |                0.85 |             0.20 |              nan    |   nan    |
|                    1369 |      0.59 |                0.53 |             0.40 |                0.20 |   nan    |
|                    2369 |      0.82 |                0.82 |             0.40 |                0.00 |     0.60 |

Forgotten (below the bar): [(1364, 'survive'), (1364, 'survive the rules'), (1364, 'hunt 1 passive'), (1369, 'survive'), (1369, 'survive the rules'), (1369, 'hunt 1 passive'), (1369, 'hunt 1 aggressive'), (2369, 'survive'), (2369, 'survive the rules'), (2369, 'hunt 1 passive'), (2369, 'hunt 1 aggressive')]

![ppo_cold_20261010_044022](ppo_cold.png)

## ppo_warm_20261010_075950

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     609 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     630 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     978 |      0.70 |                0.75 |             0.40 |              nan    |   nan    |   nan    |
|                     983 |      0.80 |                0.86 |             0.40 |                0.40 |   nan    |   nan    |
|                    1983 |      0.82 |                0.82 |             0.60 |                0.80 |     0.80 |   nan    |
|                    2983 |      0.68 |                0.82 |             0.60 |                0.60 |     0.60 |     0.60 |

Forgotten (below the bar): [(978, 'survive'), (978, 'survive the rules'), (978, 'hunt 1 passive'), (983, 'survive'), (983, 'survive the rules'), (983, 'hunt 1 passive'), (1983, 'survive'), (1983, 'survive the rules'), (2983, 'survive'), (2983, 'survive the rules')]

![ppo_warm_20261010_075950](ppo_warm.png)
