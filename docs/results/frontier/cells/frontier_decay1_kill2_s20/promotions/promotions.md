# Promotions

Run `frontier_decay1_kill2_s20_20261015_230152`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               157 |        101 |           0 |            0     | patience    |           0.915 | 0.93  |   nan    |
| survive the rules |      1000 |          158 |              1005 |         25 |           1 |            0     | merit       |           0.971 | 0.95  |   nan    |
| hunt 1 passive    |      1158 |          992 |              2013 |          7 |           1 |            0     | merit       |           0.45  | 0.467 |     0.03 |
| hunt 1 aggressive |      2150 |            5 |              2154 |          1 |           1 |            0     | merit       |           0.613 | 0.267 |     0.03 |
| beat 1            |      2155 |          995 |              2191 |         28 |           0 |            0.189 | still there |           0.667 | 0.733 |     0.5  |

Windows that passed: 162; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.19 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          363 |                28 |         29 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |       368 |          200 |               543 |          5 |           1 |            0     | merit       |           0.458 | 0.467 |    0.03  |
| hunt 1 aggressive |       568 |            5 |               572 |          1 |           1 |            0     | merit       |           0.433 | 0.267 |    0.03  |
| beat 1            |       573 |          423 |               725 |          5 |           1 |            0.034 | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |       996 |          565 |              1269 |          4 |           1 |            0.03  | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      1561 |         1000 |              1832 |          2 |           0 |            0.012 | patience    |           0.167 | 0.3   |    0.125 |
| beat 11           |      2561 |          235 |              2584 |          3 |           1 |            0.011 | merit       |           0.267 | 0.267 |    0.083 |
| beat 23           |      2796 |          354 |               nan |          0 |           0 |            0     | still there |           0     | 0.167 |    0.042 |

Windows that passed: 50; batches that passed: 7; confirmations luck alone would have passed over those attempts: 0.09 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.