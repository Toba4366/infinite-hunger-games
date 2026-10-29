# Promotions

Run `frontier_kill_k3_s19_20261012_133229`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          307 |               108 |         12 |           1 |            0     | merit       |           0.944 | 0.93  |  nan     |
| survive the rules |       307 |            5 |               311 |          1 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       312 |          802 |               562 |         92 |           1 |            0     | merit       |           0.575 | 0.467 |    0.03  |
| hunt 1 aggressive |      1114 |            5 |              1118 |          1 |           1 |            0     | merit       |           0.637 | 0.267 |    0.03  |
| beat 1            |      1119 |         1000 |              1400 |         22 |           0 |            0.148 | patience    |           0.6   | 0.733 |    0.5   |
| beat 3            |      2119 |         1000 |              2707 |          1 |           0 |            0.007 | patience    |           0     | 0.467 |    0.25  |
| beat 7            |      3119 |           31 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 129; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.15 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |            5 |                 4 |          1 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |         5 |          667 |                 9 |         22 |           1 |            0     | merit       |           0.952 | 0.95  |  nan     |
| hunt 1 passive    |       672 |          285 |               871 |         14 |           1 |            0     | merit       |           0.5   | 0.467 |    0.03  |
| hunt 1 aggressive |       957 |            5 |               961 |          1 |           1 |            0     | merit       |           0.667 | 0.267 |    0.03  |
| beat 1            |       962 |          803 |              1018 |         30 |           1 |            0.202 | merit       |           0.8   | 0.733 |    0.5   |
| beat 3            |      1765 |          102 |              1866 |          1 |           1 |            0.007 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      1867 |         1000 |              2493 |          1 |           0 |            0.006 | patience    |           0     | 0.3   |    0.125 |
| beat 11           |      2867 |          283 |               nan |          0 |           0 |            0     | still there |           0.033 | 0.267 |    0.083 |

Windows that passed: 70; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.22 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.