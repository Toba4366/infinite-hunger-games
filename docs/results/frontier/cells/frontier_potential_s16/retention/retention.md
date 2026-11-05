# Retention matrices

## imitation_20261009_163521

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261009_194824

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |
|------------------------:|----------:|--------------------:|-----------------:|
|                     999 |      1.00 |              nan    |           nan    |
|                    1999 |      1.00 |                1.00 |           nan    |
|                    2999 |      0.82 |                0.82 |             0.00 |

Forgotten (below the bar): [(2999, 'survive'), (2999, 'survive the rules'), (2999, 'hunt 1 passive')]

![ppo_cold_20261009_194824](ppo_cold.png)

## ppo_warm_20261009_231718

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|
|                     999 |      1.00 |              nan    |           nan    |              nan    |
|                    1999 |      1.00 |                1.00 |           nan    |              nan    |
|                    2642 |      0.77 |                0.75 |             0.20 |              nan    |
|                    2647 |      0.82 |                0.93 |             0.60 |                0.40 |

Forgotten (below the bar): [(2642, 'survive'), (2642, 'survive the rules'), (2642, 'hunt 1 passive'), (2647, 'survive'), (2647, 'survive the rules')]

![ppo_warm_20261009_231718](ppo_warm.png)
