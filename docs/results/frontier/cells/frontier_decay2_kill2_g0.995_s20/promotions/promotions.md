# Promotions

Run `frontier_decay2_kill2_g0.995_s20_20261015_043220`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               157 |        101 |           0 |            0     | patience    |           0.915 | 0.93  |   nan    |
| survive the rules |      1000 |          158 |              1005 |         25 |           1 |            0     | merit       |           0.971 | 0.95  |   nan    |
| hunt 1 passive    |      1158 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.013 | 0.467 |     0.03 |
| hunt 1 aggressive |      2158 |            5 |              2162 |          1 |           1 |            0     | merit       |           0.463 | 0.267 |     0.03 |
| beat 1            |      2163 |          967 |              2675 |         22 |           1 |            0.148 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      3130 |           20 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.467 |     0.25 |

Windows that passed: 149; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.15 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          363 |                28 |         29 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |       368 |          253 |               573 |          7 |           1 |            0     | merit       |           0.55  | 0.467 |    0.03  |
| hunt 1 aggressive |       621 |            5 |               625 |          1 |           1 |            0     | merit       |           0.642 | 0.267 |    0.03  |
| beat 1            |       626 |          189 |               747 |          7 |           1 |            0.047 | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |       815 |         1000 |               935 |          8 |           0 |            0.06  | patience    |           0.067 | 0.467 |    0.25  |
| beat 7            |      1815 |         1000 |              2143 |          3 |           0 |            0.018 | patience    |           0.233 | 0.3   |    0.125 |
| beat 11           |      2815 |          335 |               nan |          0 |           0 |            0     | still there |           0.067 | 0.267 |    0.083 |

Windows that passed: 56; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.12 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.