# Promotions

Run `frontier_pareto_s0_w20_s16_20261010_080111`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          423 |               151 |         22 |           1 |                0 | merit       |           0.934 | 0.93  |   nan    |
| survive the rules |       423 |           51 |               427 |          6 |           1 |                0 | merit       |           0.953 | 0.95  |   nan    |
| hunt 1 passive    |       474 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1474 |           13 |              1486 |          1 |           1 |                0 | merit       |           0.263 | 0.267 |     0.03 |
| beat 1            |      1487 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.533 | 0.733 |     0.5  |
| beat 3            |      2487 |          663 |               nan |          0 |           0 |                0 | still there |           0.1   | 0.467 |     0.25 |

Windows that passed: 29; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          475 |                78 |         29 |           1 |            0     | merit       |           0.935 | 0.93  |  nan     |
| survive the rules |       475 |           44 |               497 |          4 |           1 |            0     | merit       |           0.963 | 0.95  |  nan     |
| hunt 1 passive    |       519 |          141 |               633 |          4 |           1 |            0     | merit       |           0.467 | 0.467 |    0.03  |
| hunt 1 aggressive |       660 |            5 |               664 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |    0.03  |
| beat 1            |       665 |          295 |               720 |         14 |           1 |            0.094 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |       960 |         1000 |              1045 |          1 |           0 |            0.007 | patience    |           0.267 | 0.467 |    0.25  |
| beat 7            |      1960 |         1000 |              2494 |          2 |           0 |            0.012 | patience    |           0     | 0.3   |    0.125 |
| beat 11           |      2960 |          190 |               nan |          0 |           0 |            0     | still there |           0     | 0.267 |    0.083 |

Windows that passed: 55; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.11 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.