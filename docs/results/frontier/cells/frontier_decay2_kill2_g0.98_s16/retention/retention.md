# Retention matrices

## imitation_20261006_135522

No retention rows: no promotion measured retention in this run.

## ppo_cold_20261006_165259

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|
|                     373 |      1.00 |              nan    |           nan    |              nan    |   nan    |
|                     378 |      1.00 |                1.00 |           nan    |              nan    |   nan    |
|                    1378 |      0.86 |                1.00 |             0.00 |              nan    |   nan    |
|                    1417 |      0.90 |                0.82 |             0.00 |                0.20 |   nan    |
|                    2417 |      0.94 |                1.00 |             0.00 |                0.40 |     0.20 |

Forgotten (below the bar): [(1378, 'survive'), (1378, 'hunt 1 passive'), (1417, 'survive'), (1417, 'survive the rules'), (1417, 'hunt 1 passive'), (1417, 'hunt 1 aggressive'), (2417, 'hunt 1 passive'), (2417, 'beat 1')]

![ppo_cold_20261006_165259](ppo_cold.png)

## ppo_warm_20261006_201510

|   promoted at iteration |   survive |   survive the rules |   hunt 1 passive |   hunt 1 aggressive |   beat 1 |   beat 3 |
|------------------------:|----------:|--------------------:|-----------------:|--------------------:|---------:|---------:|
|                     134 |      0.82 |              nan    |           nan    |              nan    |   nan    |   nan    |
|                     547 |      1.00 |                1.00 |           nan    |              nan    |   nan    |   nan    |
|                     725 |      0.59 |                0.70 |             0.60 |              nan    |   nan    |   nan    |
|                     730 |      0.48 |                0.49 |             0.60 |                0.40 |   nan    |   nan    |
|                    1730 |      0.55 |                0.78 |             0.60 |                0.20 |     0.60 |   nan    |
|                    2730 |      0.60 |                0.86 |             0.40 |                0.20 |     0.40 |     0.40 |

Forgotten (below the bar): [(134, 'survive'), (725, 'survive'), (725, 'survive the rules'), (730, 'survive'), (730, 'survive the rules'), (1730, 'survive'), (1730, 'survive the rules'), (1730, 'hunt 1 aggressive'), (2730, 'survive'), (2730, 'survive the rules'), (2730, 'hunt 1 passive'), (2730, 'hunt 1 aggressive'), (2730, 'beat 1'), (2730, 'beat 3')]

![ppo_warm_20261006_201510](ppo_warm.png)
