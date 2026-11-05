# Retention matrices

## imitation_20261014_044747

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261014_074523

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     489 |      1.00 |              nan    |           nan    |              nan    |
|                    1137 |      1.00 |                1.00 |           nan    |              nan    |
|                    2137 |      0.82 |                0.84 |             0.00 |              nan    |
|                    2526 |      0.46 |                0.58 |             0.00 |                0.00 |

Forgotten (below the bar): [(2137, 'survive'), (2137, 'survive the rules'), (2137, 'hunt 1 passive'), (2526, 'survive'), (2526, 'survive the rules'), (2526, 'hunt 1 passive'), (2526, 'hunt 1 aggressive')]

![ppo_cold_20261014_074523](ppo_cold.png)

## ppo_warm_20261014_110621

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     410 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     593 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     871 |      0.65 |                0.84 |             0.40 |              nan    |   nan    |   nan    |
|                     876 |      0.82 |                1.00 |             0.20 |                0.20 |   nan    |   nan    |
|                    1876 |      0.89 |                0.89 |             0.40 |                0.60 |     0.40 |   nan    |
|                    2876 |      0.66 |                0.68 |             0.80 |                0.20 |     0.80 |     0.20 |

Forgotten (below the bar): [(871, 'survive'), (871, 'survive the rules'), (871, 'hunt 1 passive'), (876, 'survive'), (876, 'hunt 1 passive'), (876, 'hunt 1 aggressive'), (1876, 'survive'), (1876, 'survive the rules'), (1876, 'hunt 1 passive'), (1876, 'beat 1'), (2876, 'survive'), (2876, 'survive the rules'), (2876, 'hunt 1 aggressive'), (2876, 'beat 3')]

![ppo_warm_20261014_110621](ppo_warm.png)
