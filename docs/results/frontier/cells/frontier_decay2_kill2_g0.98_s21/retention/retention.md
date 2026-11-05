# Retention matrices

## imitation_20261019_021143

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261019_051315

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     588 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     721 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1136 |      0.92 |                1.00 |             0.20 |              nan    |   nan    |   nan    |
|                    1141 |      0.82 |                0.82 |             0.60 |                0.40 |   nan    |   nan    |
|                    2141 |      1.00 |                1.00 |             0.40 |                0.20 |     0.40 |   nan    |
|                    3141 |      0.86 |                0.99 |             0.40 |                0.20 |     0.80 |     0.60 |

Forgotten (below the bar): [(1136, 'survive'), (1136, 'hunt 1 passive'), (1141, 'survive'), (1141, 'survive the rules'), (2141, 'hunt 1 passive'), (2141, 'hunt 1 aggressive'), (2141, 'beat 1'), (3141, 'survive'), (3141, 'hunt 1 passive'), (3141, 'hunt 1 aggressive')]

![ppo_cold_20261019_051315](ppo_cold.png)

## ppo_warm_20261019_083309

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     169 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     770 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                    1078 |      0.69 |                0.79 |             0.60 |              nan    |   nan    |   nan    |
|                    1083 |      0.74 |                0.81 |             0.40 |                0.20 |   nan    |   nan    |
|                    2083 |      0.65 |                0.81 |             0.40 |                0.00 |     0.60 |   nan    |
|                    3083 |      0.44 |                0.60 |             0.20 |                0.20 |     1.00 |     0.20 |

Forgotten (below the bar): [(1078, 'survive'), (1078, 'survive the rules'), (1083, 'survive'), (1083, 'survive the rules'), (1083, 'hunt 1 passive'), (1083, 'hunt 1 aggressive'), (2083, 'survive'), (2083, 'survive the rules'), (2083, 'hunt 1 passive'), (2083, 'hunt 1 aggressive'), (3083, 'survive'), (3083, 'survive the rules'), (3083, 'hunt 1 passive'), (3083, 'hunt 1 aggressive'), (3083, 'beat 3')]

![ppo_warm_20261019_083309](ppo_warm.png)
