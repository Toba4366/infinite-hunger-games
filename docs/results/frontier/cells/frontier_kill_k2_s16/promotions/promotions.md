# Promotions

Run `frontier_kill_k2_s16_20261007_233405`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |            0     | merit       |           0.976 | 0.93  |  nan     |
| survive the rules |       512 |           43 |               524 |          6 |           1 |            0     | merit       |           0.956 | 0.95  |  nan     |
| hunt 1 passive    |       555 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |    0.03  |
| hunt 1 aggressive |      1555 |            5 |              1559 |          1 |           1 |            0     | merit       |           0.4   | 0.267 |    0.03  |
| beat 1            |      1560 |         1000 |              2041 |          2 |           0 |            0.013 | patience    |           0.4   | 0.733 |    0.5   |
| beat 3            |      2560 |          340 |              2767 |          6 |           1 |            0.045 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      2900 |          250 |              2909 |          5 |           0 |            0.03  | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 73; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.09 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          884 |                39 |         58 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       884 |           10 |               888 |          2 |           1 |            0     | merit       |           0.951 | 0.95  |  nan     |
| hunt 1 passive    |       894 |          477 |              1121 |         34 |           1 |            0     | merit       |           0.467 | 0.467 |    0.03  |
| hunt 1 aggressive |      1371 |            5 |              1375 |          1 |           1 |            0     | merit       |           0.55  | 0.267 |    0.03  |
| beat 1            |      1376 |          246 |              1445 |          8 |           1 |            0.054 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1622 |         1000 |              1748 |          1 |           0 |            0.007 | patience    |           0.167 | 0.467 |    0.25  |
| beat 7            |      2622 |          528 |              2879 |          2 |           0 |            0.012 | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 106; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.07 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.