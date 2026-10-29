# Promotions

Run `legal_on_20261028_094330`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          678 |                65 |         96 |           1 |            0     | merit       |           0.947 |   0.93  |  nan     |
| survive the rules |       678 |           16 |               682 |          3 |           1 |            0     | merit       |           0.967 |   0.95  |  nan     |
| hunt 1 passive    |       694 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     |   0.467 |    0.03  |
| hunt 1 aggressive |      1694 |           10 |              1698 |          2 |           1 |            0     | merit       |           0.3   |   0.267 |    0.03  |
| beat 1            |      1704 |         1000 |              2116 |         11 |           0 |            0.074 | patience    |           0.733 |   0.733 |    0.5   |
| beat 3            |      2704 |          302 |              2780 |          4 |           1 |            0.03  | merit       |           0.467 |   0.467 |    0.25  |
| beat 7            |      3006 |           15 |              3020 |          1 |           1 |            0.006 | merit       |           0.333 |   0.3   |    0.125 |
| beat 11           |      3021 |           24 |              3039 |          2 |           1 |            0.007 | merit       |           0.3   |   0.267 |    0.083 |
| beat 23           |      3045 |           52 |              3049 |          3 |           1 |            0.01  | merit       |           0.2   |   0.167 |    0.042 |
| generalise        |      3097 |           53 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 122; batches that passed: 7; confirmations luck alone would have passed over those attempts: 0.13 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.