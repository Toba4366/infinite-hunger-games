# Promotions

Run `frontier_pareto_s0_w20_s20_20261018_144259`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          973 |               168 |        109 |           1 |                0 | merit       |           0.967 | 0.93  |   nan    |
| survive the rules |       973 |           82 |               977 |         16 |           1 |                0 | merit       |           0.989 | 0.95  |   nan    |
| hunt 1 passive    |      1055 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2055 |          137 |              2116 |          5 |           1 |                0 | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      2192 |          958 |               nan |          0 |           0 |                0 | still there |           0.567 | 0.733 |     0.5  |

Windows that passed: 130; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          666 |                29 |         50 |           1 |            0     | merit       |           0.939 | 0.93  |  nan     |
| survive the rules |       666 |          328 |               670 |         26 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       994 |          494 |              1300 |         21 |           1 |            0     | merit       |           0.542 | 0.467 |    0.03  |
| hunt 1 aggressive |      1488 |            5 |              1492 |          1 |           1 |            0     | merit       |           0.633 | 0.267 |    0.03  |
| beat 1            |      1493 |          660 |              1526 |         33 |           1 |            0.223 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      2153 |          123 |              2269 |          2 |           1 |            0.015 | merit       |           0.533 | 0.467 |    0.25  |
| beat 7            |      2276 |          874 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 133; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.24 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.