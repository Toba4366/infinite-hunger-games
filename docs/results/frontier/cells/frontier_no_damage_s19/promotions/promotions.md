# Promotions

Run `frontier_no_damage_s19_20261013_073620`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          307 |               108 |         12 |           1 |            0     | merit       |           0.944 | 0.93  |  nan     |
| survive the rules |       307 |            5 |               311 |          1 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       312 |          695 |               717 |         24 |           1 |            0     | merit       |           0.463 | 0.467 |    0.03  |
| hunt 1 aggressive |      1007 |            5 |              1011 |          1 |           1 |            0     | merit       |           0.725 | 0.267 |    0.03  |
| beat 1            |      1012 |          851 |              1637 |          6 |           1 |            0.04  | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |      1863 |          836 |              2698 |          1 |           1 |            0.007 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      2699 |          330 |              2904 |          5 |           1 |            0.03  | merit       |           0.3   | 0.3   |    0.125 |
| beat 11           |      3029 |           34 |              3057 |          2 |           1 |            0.007 | merit       |           0.333 | 0.267 |    0.083 |
| beat 23           |      3063 |           87 |              3095 |          2 |           0 |            0.007 | still there |           0.133 | 0.167 |    0.042 |

Windows that passed: 54; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.09 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |            5 |                 4 |          1 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |         5 |          667 |                 9 |         22 |           1 |            0     | merit       |           0.952 | 0.95  |  nan     |
| hunt 1 passive    |       672 |          425 |               953 |         21 |           1 |            0     | merit       |           0.475 | 0.467 |    0.03  |
| hunt 1 aggressive |      1097 |            5 |              1101 |          1 |           1 |            0     | merit       |           0.55  | 0.267 |    0.03  |
| beat 1            |      1102 |          804 |              1342 |         29 |           1 |            0.196 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1906 |         1000 |              2382 |          1 |           0 |            0.007 | patience    |           0.233 | 0.467 |    0.25  |
| beat 7            |      2906 |          244 |               nan |          0 |           0 |            0     | still there |           0.167 | 0.3   |    0.125 |

Windows that passed: 75; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.20 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.