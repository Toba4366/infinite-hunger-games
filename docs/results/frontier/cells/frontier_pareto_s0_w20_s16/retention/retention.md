# Retention matrices

## imitation_20261010_102623

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261010_131946

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     422 |      0.82 |              nan    |           nan    |              nan    |   nan    |
|                     473 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1473 |      0.82 |                0.70 |             0.00 |              nan    |   nan    |
|                    1486 |      0.85 |                0.85 |             0.00 |                0.20 |   nan    |
|                    2486 |      0.68 |                0.86 |             0.00 |                0.40 |     0.20 |

Forgotten (below the bar): [(422, 'survive'), (1473, 'survive'), (1473, 'survive the rules'), (1473, 'hunt 1 passive'), (1486, 'survive'), (1486, 'survive the rules'), (1486, 'hunt 1 passive'), (1486, 'hunt 1 aggressive'), (2486, 'survive'), (2486, 'survive the rules'), (2486, 'hunt 1 passive'), (2486, 'beat 1')]

![ppo_cold_20261010_131946](ppo_cold.png)

## ppo_warm_20261010_165207

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |   beat 7 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|---------:|
|                     474 |      1.00 |              nan    |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     518 |      1.00 |                0.82 |           nan    |              nan    |   nan    |   nan    |   nan    |
|                     659 |      0.78 |                1.00 |             0.40 |              nan    |   nan    |   nan    |   nan    |
|                     664 |      0.75 |                0.79 |             0.40 |                0.40 |   nan    |   nan    |   nan    |
|                     959 |      0.91 |                0.93 |             0.40 |                0.60 |     0.80 |   nan    |   nan    |
|                    1959 |      0.85 |                1.00 |             0.40 |                0.20 |     0.60 |     0.40 |   nan    |
|                    2959 |      0.65 |                0.82 |             0.60 |                0.40 |     0.60 |     0.40 |     0.20 |

Forgotten (below the bar): [(518, 'survive the rules'), (659, 'survive'), (659, 'hunt 1 passive'), (664, 'survive'), (664, 'survive the rules'), (664, 'hunt 1 passive'), (959, 'survive'), (959, 'survive the rules'), (959, 'hunt 1 passive'), (1959, 'survive'), (1959, 'hunt 1 passive'), (1959, 'hunt 1 aggressive'), (1959, 'beat 3'), (2959, 'survive'), (2959, 'survive the rules'), (2959, 'beat 3'), (2959, 'beat 7')]

![ppo_warm_20261010_165207](ppo_warm.png)
