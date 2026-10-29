# Promotions

Run `frontier_pareto_s0_w10_s21_20261027_152642`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          361 |               102 |         25 |           1 |            0     | merit       |           0.998 | 0.93  |  nan     |
| survive the rules |       361 |           25 |               365 |          5 |           1 |            0     | merit       |           0.957 | 0.95  |  nan     |
| hunt 1 passive    |       386 |          739 |               989 |          7 |           1 |            0     | merit       |           0.45  | 0.467 |    0.03  |
| hunt 1 aggressive |      1125 |            5 |              1129 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |    0.03  |
| beat 1            |      1130 |         1000 |              1525 |         12 |           0 |            0.081 | patience    |           0.567 | 0.733 |    0.5   |
| beat 3            |      2130 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.1   | 0.467 |    0.25  |
| beat 7            |      3130 |           20 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 50; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.08 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          180 |                74 |         11 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       180 |            6 |               185 |          1 |           1 |            0     | merit       |           0.956 | 0.95  |  nan     |
| hunt 1 passive    |       186 |          112 |               241 |          9 |           1 |            0     | merit       |           0.542 | 0.467 |    0.03  |
| hunt 1 aggressive |       298 |            5 |               302 |          1 |           1 |            0     | merit       |           0.667 | 0.267 |    0.03  |
| beat 1            |       303 |         1000 |               383 |         14 |           0 |            0.094 | patience    |           0.367 | 0.733 |    0.5   |
| beat 3            |      1303 |         1000 |              1639 |          1 |           0 |            0.007 | patience    |           0.033 | 0.467 |    0.25  |
| beat 7            |      2303 |          847 |              2724 |          2 |           0 |            0.012 | still there |           0.167 | 0.3   |    0.125 |

Windows that passed: 39; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.11 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.