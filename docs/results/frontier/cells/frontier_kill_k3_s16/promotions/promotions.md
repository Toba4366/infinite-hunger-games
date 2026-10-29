# Promotions

Run `frontier_kill_k3_s16_20261008_083701`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |             0    | merit       |           0.976 | 0.93  |   nan    |
| survive the rules |       512 |           43 |               524 |          6 |           1 |             0    | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       555 |         1000 |              1546 |          1 |           0 |             0    | patience    |           0.325 | 0.467 |     0.03 |
| hunt 1 aggressive |      1555 |            5 |              1559 |          1 |           1 |             0    | merit       |           0.562 | 0.267 |     0.03 |
| beat 1            |      1560 |         1000 |              2436 |          3 |           0 |             0.02 | patience    |           0.6   | 0.733 |     0.5  |
| beat 3            |      2560 |          590 |              2890 |          8 |           0 |             0.06 | still there |           0.067 | 0.467 |     0.25 |

Windows that passed: 72; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.08 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          884 |                39 |         58 |           1 |            0     | merit       |           0.933 |   0.93  |  nan     |
| survive the rules |       884 |           10 |               888 |          2 |           1 |            0     | merit       |           0.951 |   0.95  |  nan     |
| hunt 1 passive    |       894 |          354 |              1157 |         16 |           1 |            0     | merit       |           0.592 |   0.467 |    0.03  |
| hunt 1 aggressive |      1248 |            5 |              1252 |          1 |           1 |            0     | merit       |           0.542 |   0.267 |    0.03  |
| beat 1            |      1253 |          117 |              1323 |          5 |           1 |            0.034 | merit       |           0.767 |   0.733 |    0.5   |
| beat 3            |      1370 |          354 |              1500 |          4 |           1 |            0.03  | merit       |           0.467 |   0.467 |    0.25  |
| beat 7            |      1724 |           61 |              1784 |          1 |           1 |            0.006 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |      1785 |           36 |              1820 |          1 |           1 |            0.004 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      1821 |         1000 |              2022 |          3 |           0 |            0.01  | patience    |           0     |   0.167 |    0.042 |
| generalise        |      2821 |          329 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 91; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.08 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.