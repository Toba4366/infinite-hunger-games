# Promotions

Run `frontier_kill_k2_s19_20261012_041735`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          307 |               108 |         12 |           1 |            0     | merit       |           0.944 | 0.93  |  nan     |
| survive the rules |       307 |            5 |               311 |          1 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       312 |          740 |               708 |         50 |           1 |            0     | merit       |           0.5   | 0.467 |    0.03  |
| hunt 1 aggressive |      1052 |            5 |              1056 |          1 |           1 |            0     | merit       |           0.675 | 0.267 |    0.03  |
| beat 1            |      1057 |          682 |              1331 |         20 |           1 |            0.135 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1739 |         1000 |              2118 |          8 |           0 |            0.06  | patience    |           0.2   | 0.467 |    0.25  |
| beat 7            |      2739 |          411 |              2875 |          1 |           0 |            0.006 | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 93; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.20 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |            5 |                 4 |          1 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |         5 |          667 |                 9 |         22 |           1 |            0     | merit       |           0.952 | 0.95  |  nan     |
| hunt 1 passive    |       672 |          246 |               825 |         14 |           1 |            0     | merit       |           0.567 | 0.467 |    0.03  |
| hunt 1 aggressive |       918 |            5 |               922 |          1 |           1 |            0     | merit       |           0.6   | 0.267 |    0.03  |
| beat 1            |       923 |          431 |              1081 |          7 |           1 |            0.047 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1354 |          492 |              1834 |          2 |           1 |            0.015 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |      1846 |         1000 |              2390 |          1 |           0 |            0.006 | patience    |           0.1   | 0.3   |    0.125 |
| beat 11           |      2846 |          304 |              2941 |          1 |           0 |            0.004 | still there |           0.067 | 0.267 |    0.083 |

Windows that passed: 49; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.07 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.