# Promotions

Run `frontier_kill_k2_s21_20261020_114506`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          395 |               151 |         23 |           1 |            0     | merit       |           0.955 |   0.93  |  nan     |
| survive the rules |       395 |          106 |               399 |         16 |           1 |            0     | merit       |           1     |   0.95  |  nan     |
| hunt 1 passive    |       501 |         1000 |              1482 |          2 |           0 |            0     | patience    |           0.412 |   0.467 |    0.03  |
| hunt 1 aggressive |      1501 |            5 |              1505 |          1 |           1 |            0     | merit       |           0.65  |   0.267 |    0.03  |
| beat 1            |      1506 |          561 |              1602 |         12 |           1 |            0.081 | merit       |           0.833 |   0.733 |    0.5   |
| beat 3            |      2067 |          236 |              2285 |          2 |           1 |            0.015 | merit       |           0.5   |   0.467 |    0.25  |
| beat 7            |      2303 |           91 |              2352 |          4 |           1 |            0.024 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |      2394 |           42 |              2398 |          7 |           1 |            0.025 | merit       |           0.333 |   0.267 |    0.083 |
| beat 23           |      2436 |          131 |              2505 |          4 |           1 |            0.013 | merit       |           0.167 |   0.167 |    0.042 |
| generalise        |      2567 |           11 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 71; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.16 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          583 |                27 |         37 |           1 |            0     | merit       |           0.97  | 0.93  |   nan    |
| survive the rules |       583 |          854 |               587 |         85 |           1 |            0     | merit       |           0.957 | 0.95  |   nan    |
| hunt 1 passive    |      1437 |          261 |              1697 |          1 |           1 |            0     | merit       |           0.475 | 0.467 |     0.03 |
| hunt 1 aggressive |      1698 |            5 |              1702 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |     0.03 |
| beat 1            |      1703 |         1000 |              1725 |         15 |           0 |            0.101 | patience    |           0.533 | 0.733 |     0.5  |
| beat 3            |      2703 |          447 |               nan |          0 |           0 |            0     | still there |           0.233 | 0.467 |     0.25 |

Windows that passed: 139; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.10 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.