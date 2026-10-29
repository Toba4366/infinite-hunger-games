# Promotions

Run `frontier_decay2_kill2_g0.98_s21_20261018_234705`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          589 |               298 |         17 |           1 |            0     | merit       |           0.934 | 0.93  |  nan     |
| survive the rules |       589 |          133 |               593 |         18 |           1 |            0     | merit       |           0.978 | 0.95  |  nan     |
| hunt 1 passive    |       722 |          415 |              1023 |         12 |           1 |            0     | merit       |           0.45  | 0.467 |    0.03  |
| hunt 1 aggressive |      1137 |            5 |              1141 |          1 |           1 |            0     | merit       |           0.463 | 0.267 |    0.03  |
| beat 1            |      1142 |         1000 |              1238 |         11 |           0 |            0.074 | patience    |           0.767 | 0.733 |    0.5   |
| beat 3            |      2142 |         1000 |              2375 |         12 |           0 |            0.09  | patience    |           0.233 | 0.467 |    0.25  |
| beat 7            |      3142 |            8 |               nan |          0 |           0 |            0     | still there |           0.067 | 0.3   |    0.125 |

Windows that passed: 71; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.16 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          170 |                24 |         11 |           1 |            0     | merit       |           0.942 | 0.93  |  nan     |
| survive the rules |       170 |          601 |               178 |         27 |           1 |            0     | merit       |           0.975 | 0.95  |  nan     |
| hunt 1 passive    |       771 |          308 |               998 |          6 |           1 |            0     | merit       |           0.508 | 0.467 |    0.03  |
| hunt 1 aggressive |      1079 |            5 |              1083 |          1 |           1 |            0     | merit       |           0.258 | 0.267 |    0.03  |
| beat 1            |      1084 |         1000 |              1204 |          9 |           0 |            0.061 | patience    |           0.433 | 0.733 |    0.5   |
| beat 3            |      2084 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.233 | 0.467 |    0.25  |
| beat 7            |      3084 |           66 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 54; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.06 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.