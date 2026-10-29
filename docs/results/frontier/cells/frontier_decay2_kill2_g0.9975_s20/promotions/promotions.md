# Promotions

Run `frontier_decay2_kill2_g0.9975_s20_20261015_135215`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          723 |               125 |         64 |           1 |            0     | merit       |           0.967 | 0.93  |   nan    |
| survive the rules |       723 |          186 |               728 |         34 |           1 |            0     | merit       |           0.999 | 0.95  |   nan    |
| hunt 1 passive    |       909 |         1000 |              1769 |          3 |           0 |            0     | patience    |           0.35  | 0.467 |     0.03 |
| hunt 1 aggressive |      1909 |            5 |              1913 |          1 |           1 |            0     | merit       |           0.675 | 0.267 |     0.03 |
| beat 1            |      1914 |          872 |              2265 |         22 |           1 |            0.148 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      2786 |          364 |               nan |          0 |           0 |            0     | still there |           0.267 | 0.467 |     0.25 |

Windows that passed: 124; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.15 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          367 |                26 |         42 |           1 |            0     | merit       |           0.942 | 0.93  |  nan     |
| survive the rules |       367 |            5 |               371 |          1 |           1 |            0     | merit       |           0.956 | 0.95  |  nan     |
| hunt 1 passive    |       372 |          461 |               621 |         32 |           1 |            0     | merit       |           0.467 | 0.467 |    0.03  |
| hunt 1 aggressive |       833 |            5 |               837 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |    0.03  |
| beat 1            |       838 |          237 |              1018 |          6 |           1 |            0.04  | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1075 |         1000 |              1387 |          1 |           0 |            0.007 | patience    |           0.167 | 0.467 |    0.25  |
| beat 7            |      2075 |         1000 |              2164 |          3 |           0 |            0.018 | patience    |           0.033 | 0.3   |    0.125 |
| beat 11           |      3075 |           75 |              3079 |          2 |           0 |            0.007 | still there |           0.133 | 0.267 |    0.083 |

Windows that passed: 88; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.07 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.