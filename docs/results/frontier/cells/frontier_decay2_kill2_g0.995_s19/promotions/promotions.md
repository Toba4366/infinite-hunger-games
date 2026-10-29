# Promotions

Run `frontier_decay2_kill2_g0.995_s19_20261011_013454`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          307 |               108 |         12 |           1 |            0     | merit       |           0.944 | 0.93  |  nan     |
| survive the rules |       307 |            5 |               311 |          1 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       312 |          700 |               858 |         24 |           1 |            0     | merit       |           0.512 | 0.467 |    0.03  |
| hunt 1 aggressive |      1012 |            5 |              1016 |          1 |           1 |            0     | merit       |           0.725 | 0.267 |    0.03  |
| beat 1            |      1017 |          146 |              1113 |          3 |           1 |            0.02  | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1163 |          805 |              1955 |          2 |           1 |            0.015 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      1968 |         1000 |              1982 |         19 |           0 |            0.115 | patience    |           0.167 | 0.3   |    0.125 |
| beat 11           |      2968 |          182 |              2976 |          7 |           0 |            0.025 | still there |           0.133 | 0.267 |    0.083 |

Windows that passed: 69; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.18 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |            5 |                 4 |          1 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |         5 |          667 |                 9 |         22 |           1 |            0     | merit       |           0.952 | 0.95  |  nan     |
| hunt 1 passive    |       672 |          326 |               892 |         14 |           1 |            0     | merit       |           0.525 | 0.467 |    0.03  |
| hunt 1 aggressive |       998 |            5 |              1002 |          1 |           1 |            0     | merit       |           0.608 | 0.267 |    0.03  |
| beat 1            |      1003 |           65 |              1067 |          1 |           1 |            0.007 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1068 |         1000 |              1181 |          2 |           0 |            0.015 | patience    |           0.233 | 0.467 |    0.25  |
| beat 7            |      2068 |          189 |              2256 |          1 |           1 |            0.006 | merit       |           0.3   | 0.3   |    0.125 |
| beat 11           |      2257 |          893 |              2268 |          9 |           0 |            0.032 | still there |           0.167 | 0.267 |    0.083 |

Windows that passed: 51; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.06 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.