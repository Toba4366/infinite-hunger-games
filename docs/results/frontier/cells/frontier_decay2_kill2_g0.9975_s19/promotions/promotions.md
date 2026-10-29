# Promotions

Run `frontier_decay2_kill2_g0.9975_s19_20261011_104601`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          485 |                72 |         47 |           1 |            0     | merit       |           0.961 | 0.93  |   nan    |
| survive the rules |       485 |           75 |               489 |         15 |           1 |            0     | merit       |           0.967 | 0.95  |   nan    |
| hunt 1 passive    |       560 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1560 |            5 |              1564 |          1 |           1 |            0     | merit       |           0.487 | 0.267 |     0.03 |
| beat 1            |      1565 |         1000 |              1994 |         13 |           0 |            0.088 | patience    |           0.633 | 0.733 |     0.5  |
| beat 3            |      2565 |          585 |              2732 |          1 |           0 |            0.007 | still there |           0.233 | 0.467 |     0.25 |

Windows that passed: 77; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.10 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          195 |                 6 |         14 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |       195 |          375 |               199 |         22 |           1 |            0     | merit       |           0.955 | 0.95  |  nan     |
| hunt 1 passive    |       570 |          160 |               700 |          2 |           1 |            0     | merit       |           0.458 | 0.467 |    0.03  |
| hunt 1 aggressive |       730 |            5 |               734 |          1 |           1 |            0     | merit       |           0.492 | 0.267 |    0.03  |
| beat 1            |       735 |         1000 |               971 |         14 |           0 |            0.094 | patience    |           0.667 | 0.733 |    0.5   |
| beat 3            |      1735 |         1000 |              1850 |          6 |           0 |            0.045 | patience    |           0.033 | 0.467 |    0.25  |
| beat 7            |      2735 |          415 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 59; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.14 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.