# Promotions

Run `frontier_kill_k3_s20_20261016_171120`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               157 |        101 |           0 |            0     | patience    |           0.915 | 0.93  |   nan    |
| survive the rules |      1000 |          158 |              1005 |         25 |           1 |            0     | merit       |           0.971 | 0.95  |   nan    |
| hunt 1 passive    |      1158 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2158 |            5 |              2162 |          1 |           1 |            0     | merit       |           0.613 | 0.267 |     0.03 |
| beat 1            |      2163 |          967 |              2195 |          8 |           1 |            0.054 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      3130 |           20 |               nan |          0 |           0 |            0     | still there |           0.033 | 0.467 |     0.25 |

Windows that passed: 135; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.05 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          363 |                28 |         29 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |       368 |          179 |               506 |          3 |           1 |            0     | merit       |           0.475 | 0.467 |    0.03  |
| hunt 1 aggressive |       547 |            5 |               551 |          1 |           1 |            0     | merit       |           0.392 | 0.267 |    0.03  |
| beat 1            |       552 |          457 |               617 |         23 |           1 |            0.155 | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |      1009 |          890 |              1369 |          3 |           1 |            0.022 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      1899 |         1000 |              1911 |          2 |           0 |            0.012 | patience    |           0.1   | 0.3   |    0.125 |
| beat 11           |      2899 |          251 |              2962 |          2 |           0 |            0.007 | still there |           0     | 0.267 |    0.083 |

Windows that passed: 64; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.20 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.