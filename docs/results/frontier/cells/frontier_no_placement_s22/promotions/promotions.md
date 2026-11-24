# Promotions

Run `frontier_no_placement_s22_20261108_201748`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          730 |               123 |         67 |           1 |            0     | merit       |           0.978 | 0.93  |   nan    |
| survive the rules |       730 |           15 |               734 |          3 |           1 |            0     | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |       745 |         1000 |              1388 |         15 |           0 |            0     | patience    |           0.475 | 0.467 |     0.03 |
| hunt 1 aggressive |      1745 |            5 |              1749 |          1 |           1 |            0     | merit       |           0.463 | 0.267 |     0.03 |
| beat 1            |      1750 |          972 |              2093 |          4 |           1 |            0.005 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      2722 |          428 |              3059 |          2 |           0 |            0.005 | still there |           0.333 | 0.467 |     0.25 |

Windows that passed: 92; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          256 |                46 |         28 |           1 |            0     | merit       |           0.939 | 0.93  |  nan     |
| survive the rules |       256 |           87 |               263 |          9 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       343 |          569 |               555 |         28 |           1 |            0     | merit       |           0.575 | 0.467 |    0.03  |
| hunt 1 aggressive |       912 |            5 |               916 |          1 |           1 |            0     | merit       |           0.517 | 0.267 |    0.03  |
| beat 1            |       917 |          699 |              1606 |          2 |           1 |            0.004 | merit       |           0.767 | 0.733 |    0.5   |
| beat 3            |      1616 |         1000 |              1682 |          5 |           0 |            0.006 | patience    |           0.267 | 0.467 |    0.25  |
| beat 7            |      2616 |          534 |              3003 |          1 |           0 |            0.002 | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 74; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.