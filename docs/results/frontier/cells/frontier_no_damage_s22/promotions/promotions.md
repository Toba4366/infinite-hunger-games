# Promotions

Run `frontier_no_damage_s22_20261109_062314`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          730 |               123 |         67 |           1 |                0 | merit       |           0.978 | 0.93  |   nan    |
| survive the rules |       730 |           15 |               734 |          3 |           1 |                0 | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |       745 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1745 |           35 |              1749 |          4 |           1 |                0 | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      1780 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.233 | 0.733 |     0.5  |
| beat 3            |      2780 |          370 |               nan |          0 |           0 |                0 | still there |           0.167 | 0.467 |     0.25 |

Windows that passed: 74; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          256 |                46 |         28 |           1 |            0     | merit       |           0.939 | 0.93  |  nan     |
| survive the rules |       256 |           87 |               263 |          9 |           1 |            0     | merit       |           0.967 | 0.95  |  nan     |
| hunt 1 passive    |       343 |          191 |               475 |         11 |           1 |            0     | merit       |           0.525 | 0.467 |    0.03  |
| hunt 1 aggressive |       534 |            5 |               538 |          1 |           1 |            0     | merit       |           0.558 | 0.267 |    0.03  |
| beat 1            |       539 |         1000 |               586 |          6 |           0 |            0.006 | patience    |           0.467 | 0.733 |    0.5   |
| beat 3            |      1539 |         1000 |              2099 |          3 |           0 |            0.005 | patience    |           0.267 | 0.467 |    0.25  |
| beat 7            |      2539 |          611 |              3134 |          1 |           0 |            0.002 | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 59; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.