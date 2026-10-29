# Promotions

Run `frontier_pareto_s0_w10_s16_20261009_231835`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          517 |               136 |         42 |           1 |            0     | merit       |           0.997 | 0.93  |   nan    |
| survive the rules |       517 |           18 |               521 |          3 |           1 |            0     | merit       |           0.967 | 0.95  |   nan    |
| hunt 1 passive    |       535 |          830 |              1285 |         12 |           1 |            0     | merit       |           0.475 | 0.467 |     0.03 |
| hunt 1 aggressive |      1365 |            5 |              1369 |          1 |           1 |            0     | merit       |           0.65  | 0.267 |     0.03 |
| beat 1            |      1370 |         1000 |              1727 |         35 |           0 |            0.236 | patience    |           0.667 | 0.733 |     0.5  |
| beat 3            |      2370 |          780 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.467 |     0.25 |

Windows that passed: 93; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.24 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          610 |                14 |         49 |           1 |            0     | merit       |           0.935 | 0.93  |  nan     |
| survive the rules |       610 |           21 |               619 |          2 |           1 |            0     | merit       |           0.95  | 0.95  |  nan     |
| hunt 1 passive    |       631 |          348 |               789 |         30 |           1 |            0     | merit       |           0.517 | 0.467 |    0.03  |
| hunt 1 aggressive |       979 |            5 |               983 |          1 |           1 |            0     | merit       |           0.625 | 0.267 |    0.03  |
| beat 1            |       984 |         1000 |              1309 |          9 |           0 |            0.061 | patience    |           0.5   | 0.733 |    0.5   |
| beat 3            |      1984 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.033 | 0.467 |    0.25  |
| beat 7            |      2984 |          166 |               nan |          0 |           0 |            0     | still there |           0     | 0.3   |    0.125 |

Windows that passed: 91; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.06 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.