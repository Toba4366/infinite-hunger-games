# Promotions

Run `frontier_kill_k2_s20_20261016_081342`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               157 |        101 |           0 |            0     | patience    |           0.915 | 0.93  |   nan    |
| survive the rules |      1000 |          158 |              1005 |         25 |           1 |            0     | merit       |           0.971 | 0.95  |   nan    |
| hunt 1 passive    |      1158 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2158 |            5 |              2162 |          1 |           1 |            0     | merit       |           0.588 | 0.267 |     0.03 |
| beat 1            |      2163 |          987 |              2509 |         12 |           0 |            0.081 | still there |           0.8   | 0.733 |     0.5  |

Windows that passed: 139; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.08 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          363 |                28 |         29 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |       368 |          241 |               510 |          8 |           1 |            0     | merit       |           0.467 | 0.467 |    0.03  |
| hunt 1 aggressive |       609 |            5 |               613 |          1 |           1 |            0     | merit       |           0.442 | 0.267 |    0.03  |
| beat 1            |       614 |         1000 |               618 |         26 |           0 |            0.175 | patience    |           0.7   | 0.733 |    0.5   |
| beat 3            |      1614 |          953 |              1756 |          7 |           1 |            0.052 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      2567 |          583 |              3143 |          1 |           0 |            0.006 | still there |           0.2   | 0.3   |    0.125 |

Windows that passed: 73; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.23 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.