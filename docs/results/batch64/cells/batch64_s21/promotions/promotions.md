# Promotions

Run `batch64_s21_20261107_122812`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          102 |                66 |          8 |           1 |            0     | merit       |           0.955 |   0.93  |  nan     |
| survive the rules |       102 |           73 |               106 |         14 |           1 |            0     | merit       |           0.986 |   0.95  |  nan     |
| hunt 1 passive    |       175 |          421 |               461 |         17 |           1 |            0     | merit       |           0.519 |   0.467 |    0.03  |
| hunt 1 aggressive |       596 |            5 |               600 |          1 |           1 |            0     | merit       |           0.709 |   0.267 |    0.03  |
| beat 1            |       601 |          305 |               616 |          9 |           1 |            0.006 | merit       |           0.767 |   0.733 |    0.5   |
| beat 3            |       906 |          645 |               936 |         14 |           1 |            0.007 | merit       |           0.5   |   0.467 |    0.25  |
| beat 7            |      1551 |           76 |              1576 |          6 |           1 |            0.005 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |      1627 |          118 |              1669 |          3 |           1 |            0.005 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      1745 |         1000 |              1754 |         27 |           0 |            0     | patience    |           0.1   |   0.233 |    0.042 |
| generalise        |      2745 |           91 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 99; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.