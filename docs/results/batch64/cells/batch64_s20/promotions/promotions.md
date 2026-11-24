# Promotions

Run `batch64_s20_20261107_092533`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |           93 |                37 |          9 |           1 |            0     | merit       |           0.985 |   0.93  |  nan     |
| survive the rules |        93 |            5 |                97 |          1 |           1 |            0     | merit       |           0.997 |   0.95  |  nan     |
| hunt 1 passive    |        98 |          364 |               363 |         12 |           1 |            0     | merit       |           0.516 |   0.467 |    0.03  |
| hunt 1 aggressive |       462 |            5 |               466 |          1 |           1 |            0     | merit       |           0.7   |   0.267 |    0.03  |
| beat 1            |       467 |           85 |               551 |          1 |           1 |            0.003 | merit       |           0.733 |   0.733 |    0.5   |
| beat 3            |       552 |         1000 |               596 |         25 |           0 |            0.007 | patience    |           0.5   |   0.467 |    0.25  |
| beat 7            |      1552 |          130 |              1577 |          8 |           1 |            0.005 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |      1682 |           28 |              1697 |          2 |           1 |            0.005 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      1710 |           60 |              1769 |          1 |           1 |            0     | merit       |           0.233 |   0.233 |    0.042 |
| generalise        |      1770 |           38 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 60; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.