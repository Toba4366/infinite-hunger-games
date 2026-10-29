# Promotions

Run `frontier_decay1_kill2_s16_20261007_141821`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |            0     | merit       |           0.976 | 0.93  |   nan    |
| survive the rules |       512 |           43 |               524 |          6 |           1 |            0     | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       555 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1555 |            5 |              1559 |          1 |           1 |            0     | merit       |           0.312 | 0.267 |     0.03 |
| beat 1            |      1560 |         1000 |              1984 |          7 |           0 |            0.047 | patience    |           0.433 | 0.733 |     0.5  |
| beat 3            |      2560 |          590 |               nan |          0 |           0 |            0     | still there |           0.2   | 0.467 |     0.25 |

Windows that passed: 67; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.05 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          884 |                39 |         58 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       884 |           10 |               888 |          2 |           1 |            0     | merit       |           0.951 | 0.95  |  nan     |
| hunt 1 passive    |       894 |          311 |              1069 |         16 |           1 |            0     | merit       |           0.592 | 0.467 |    0.03  |
| hunt 1 aggressive |      1205 |            5 |              1209 |          1 |           1 |            0     | merit       |           0.558 | 0.267 |    0.03  |
| beat 1            |      1210 |          246 |              1275 |          6 |           1 |            0.04  | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |      1456 |          933 |              2228 |          3 |           1 |            0.022 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      2389 |          761 |              2488 |         12 |           0 |            0.072 | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 98; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.13 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.