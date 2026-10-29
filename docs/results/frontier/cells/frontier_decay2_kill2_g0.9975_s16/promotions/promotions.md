# Promotions

Run `frontier_decay2_kill2_g0.9975_s16_20261007_052411`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               116 |        108 |           0 |            0     | patience    |           0.964 | 0.93  |   nan    |
| survive the rules |      1000 |           90 |              1004 |         18 |           1 |            0     | merit       |           0.98  | 0.95  |   nan    |
| hunt 1 passive    |      1090 |         1000 |              1983 |          5 |           0 |            0     | patience    |           0.4   | 0.467 |     0.03 |
| hunt 1 aggressive |      2090 |            5 |              2094 |          1 |           1 |            0     | merit       |           0.588 | 0.267 |     0.03 |
| beat 1            |      2095 |         1000 |              2454 |          5 |           0 |            0.034 | patience    |           0.533 | 0.733 |     0.5  |
| beat 3            |      3095 |           55 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.467 |     0.25 |

Windows that passed: 137; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.03 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          923 |                60 |         62 |           1 |            0     | merit       |           0.944 | 0.93  |  nan     |
| survive the rules |       923 |          175 |               927 |         25 |           1 |            0     | merit       |           0.951 | 0.95  |  nan     |
| hunt 1 passive    |      1098 |          498 |              1359 |         27 |           1 |            0     | merit       |           0.45  | 0.467 |    0.03  |
| hunt 1 aggressive |      1596 |            5 |              1600 |          1 |           1 |            0     | merit       |           0.617 | 0.267 |    0.03  |
| beat 1            |      1601 |         1000 |              1701 |         14 |           0 |            0.094 | patience    |           0.4   | 0.733 |    0.5   |
| beat 3            |      2601 |          474 |              3048 |          3 |           1 |            0.022 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |      3075 |           75 |               nan |          0 |           0 |            0     | still there |           0.2   | 0.3   |    0.125 |

Windows that passed: 132; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.12 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.