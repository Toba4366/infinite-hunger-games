# Promotions

Run `frontier_no_placement_s20_20261017_021923`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               157 |        101 |           0 |            0     | patience    |           0.915 | 0.93  |  nan     |
| survive the rules |      1000 |          158 |              1005 |         25 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |      1158 |          733 |              1778 |          5 |           1 |            0     | merit       |           0.475 | 0.467 |    0.03  |
| hunt 1 aggressive |      1891 |            5 |              1895 |          1 |           1 |            0     | merit       |           0.562 | 0.267 |    0.03  |
| beat 1            |      1896 |          980 |              1986 |         26 |           1 |            0.175 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      2876 |          241 |              3007 |          3 |           1 |            0.022 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      3117 |           33 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.3   |    0.125 |

Windows that passed: 161; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.20 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          363 |                28 |         29 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |       368 |          327 |               556 |         16 |           1 |            0     | merit       |           0.55  | 0.467 |    0.03  |
| hunt 1 aggressive |       695 |            5 |               699 |          1 |           1 |            0     | merit       |           0.6   | 0.267 |    0.03  |
| beat 1            |       700 |         1000 |               725 |         20 |           0 |            0.135 | patience    |           0.633 | 0.733 |    0.5   |
| beat 3            |      1700 |         1000 |              2497 |          1 |           0 |            0.007 | patience    |           0.167 | 0.467 |    0.25  |
| beat 7            |      2700 |          450 |               nan |          0 |           0 |            0     | still there |           0.167 | 0.3   |    0.125 |

Windows that passed: 68; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.14 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.