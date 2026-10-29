# Promotions

Run `frontier_decay1_kill2_s19_20261011_193336`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          307 |               108 |         12 |           1 |            0     | merit       |           0.944 | 0.93  |   nan    |
| survive the rules |       307 |            5 |               311 |          1 |           1 |            0     | merit       |           0.967 | 0.95  |   nan    |
| hunt 1 passive    |       312 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.013 | 0.467 |     0.03 |
| hunt 1 aggressive |      1312 |            5 |              1316 |          1 |           1 |            0     | merit       |           0.675 | 0.267 |     0.03 |
| beat 1            |      1317 |         1000 |              1688 |         21 |           0 |            0.142 | patience    |           0.6   | 0.733 |     0.5  |
| beat 3            |      2317 |          833 |              2435 |          5 |           0 |            0.037 | still there |           0.133 | 0.467 |     0.25 |

Windows that passed: 40; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.18 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |            5 |                 4 |          1 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |         5 |          667 |                 9 |         22 |           1 |            0     | merit       |           0.952 | 0.95  |  nan     |
| hunt 1 passive    |       672 |          403 |               977 |         14 |           1 |            0     | merit       |           0.5   | 0.467 |    0.03  |
| hunt 1 aggressive |      1075 |            5 |              1079 |          1 |           1 |            0     | merit       |           0.683 | 0.267 |    0.03  |
| beat 1            |      1080 |          396 |              1105 |         22 |           1 |            0.148 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1476 |         1000 |              2001 |          2 |           0 |            0.015 | patience    |           0.3   | 0.467 |    0.25  |
| beat 7            |      2476 |          641 |              2649 |          7 |           1 |            0.042 | merit       |           0.3   | 0.3   |    0.125 |
| beat 11           |      3117 |           33 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.267 |    0.083 |

Windows that passed: 69; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.20 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.