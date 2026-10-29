# Promotions

Run `frontier_kill_k3_s21_20261020_202008`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          395 |               151 |         23 |           1 |            0     | merit       |           0.955 | 0.93  |   nan    |
| survive the rules |       395 |          106 |               399 |         16 |           1 |            0     | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |       501 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1501 |            5 |              1505 |          1 |           1 |            0     | merit       |           0.613 | 0.267 |     0.03 |
| beat 1            |      1506 |         1000 |              1510 |          2 |           0 |            0.013 | patience    |           0.667 | 0.733 |     0.5  |
| beat 3            |      2506 |          644 |              2963 |          1 |           0 |            0.007 | still there |           0.167 | 0.467 |     0.25 |

Windows that passed: 43; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          583 |                27 |         37 |           1 |            0     | merit       |           0.97  | 0.93  |  nan     |
| survive the rules |       583 |          854 |               587 |         85 |           1 |            0     | merit       |           0.957 | 0.95  |  nan     |
| hunt 1 passive    |      1437 |          187 |              1605 |          3 |           1 |            0     | merit       |           0.508 | 0.467 |    0.03  |
| hunt 1 aggressive |      1624 |            5 |              1628 |          1 |           1 |            0     | merit       |           0.558 | 0.267 |    0.03  |
| beat 1            |      1629 |          112 |              1690 |          5 |           1 |            0.034 | merit       |           0.833 | 0.733 |    0.5   |
| beat 3            |      1741 |          619 |              1957 |          9 |           1 |            0.067 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |      2360 |          790 |              2759 |          8 |           0 |            0.048 | still there |           0.067 | 0.3   |    0.125 |

Windows that passed: 148; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.15 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.