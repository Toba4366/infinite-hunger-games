# Promotions

Run `bar_beat1_0.55_20261105_134659`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |            0     | merit       |           0.976 | 0.93  |  nan     |
| survive the rules |       512 |           43 |               524 |          6 |           1 |            0     | merit       |           0.956 | 0.95  |  nan     |
| hunt 1 passive    |       555 |         1000 |              1078 |         17 |           0 |            0     | patience    |           0.25  | 0.467 |    0.03  |
| hunt 1 aggressive |      1555 |            5 |              1559 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |    0.03  |
| beat 1            |      1560 |          284 |              1692 |          7 |           1 |            1.816 | merit       |           0.633 | 0.567 |    0.5   |
| beat 3            |      1844 |         1000 |              2658 |          2 |           0 |            0.005 | patience    |           0.233 | 0.467 |    0.25  |
| beat 7            |      2844 |          306 |              3035 |          4 |           0 |            0.004 | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 90; batches that passed: 4; confirmations luck alone would have passed over those attempts: 1.82 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.