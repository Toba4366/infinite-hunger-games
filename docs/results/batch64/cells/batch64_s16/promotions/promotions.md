# Promotions

Run `batch64_s16_20261106_143422`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          114 |                47 |         12 |           1 |            0     | merit       |           0.973 | 0.93  |  nan     |
| survive the rules |       114 |           10 |               118 |          2 |           1 |            0     | merit       |           0.981 | 0.95  |  nan     |
| hunt 1 passive    |       124 |          646 |               713 |          8 |           1 |            0     | merit       |           0.478 | 0.467 |    0.03  |
| hunt 1 aggressive |       770 |            5 |               774 |          1 |           1 |            0     | merit       |           0.684 | 0.267 |    0.03  |
| beat 1            |       775 |          499 |               791 |         19 |           1 |            0.006 | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |      1274 |           47 |              1304 |          2 |           1 |            0.005 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      1321 |         1000 |              1350 |         52 |           0 |            0.005 | patience    |           0.133 | 0.3   |    0.125 |
| beat 11           |      2321 |           41 |              2343 |          3 |           1 |            0.005 | merit       |           0.267 | 0.267 |    0.083 |
| beat 23           |      2362 |          788 |              2460 |         17 |           0 |            0     | still there |           0.2   | 0.233 |    0.042 |

Windows that passed: 116; batches that passed: 7; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.