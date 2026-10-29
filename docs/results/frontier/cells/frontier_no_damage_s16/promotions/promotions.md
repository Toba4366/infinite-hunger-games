# Promotions

Run `frontier_no_damage_s16_20261009_040438`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |             0    | merit       |           0.976 | 0.93  |   nan    |
| survive the rules |       512 |           43 |               524 |          6 |           1 |             0    | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       555 |         1000 |               nan |          0 |           0 |             0    | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1555 |          186 |              1605 |         15 |           1 |             0    | merit       |           0.263 | 0.267 |     0.03 |
| beat 1            |      1741 |         1000 |              2461 |          3 |           0 |             0.02 | patience    |           0.5   | 0.733 |     0.5  |
| beat 3            |      2741 |          409 |               nan |          0 |           0 |             0    | still there |           0.2   | 0.467 |     0.25 |

Windows that passed: 77; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          884 |                39 |         58 |           1 |            0     | merit       |           0.933 |   0.93  |  nan     |
| survive the rules |       884 |           10 |               888 |          2 |           1 |            0     | merit       |           0.951 |   0.95  |  nan     |
| hunt 1 passive    |       894 |          427 |              1136 |         24 |           1 |            0     | merit       |           0.467 |   0.467 |    0.03  |
| hunt 1 aggressive |      1321 |            5 |              1325 |          1 |           1 |            0     | merit       |           0.65  |   0.267 |    0.03  |
| beat 1            |      1326 |          183 |              1395 |          5 |           1 |            0.034 | merit       |           0.733 |   0.733 |    0.5   |
| beat 3            |      1509 |         1000 |              1539 |          3 |           0 |            0.022 | patience    |           0.433 |   0.467 |    0.25  |
| beat 7            |      2509 |          175 |              2551 |          2 |           1 |            0.012 | merit       |           0.333 |   0.3   |    0.125 |
| beat 11           |      2684 |          403 |              2799 |          4 |           1 |            0.014 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      3087 |           10 |              3096 |          1 |           1 |            0.003 | merit       |           0.167 |   0.167 |    0.042 |
| generalise        |      3097 |           53 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 100; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.09 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.