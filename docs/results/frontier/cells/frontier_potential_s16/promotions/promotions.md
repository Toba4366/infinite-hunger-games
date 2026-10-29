# Promotions

Run `frontier_potential_s16_20261009_125810`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                94 |        148 |           0 |                0 | patience    |           0.934 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1007 |        180 |           0 |                0 | patience    |           0.958 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          150 |               nan |          0 |           0 |                0 | still there |           0.125 | 0.267 |     0.03 |

Windows that passed: 328; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                24 |         76 |           0 |            0     | patience    |           0.956 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1004 |        169 |           0 |            0     | patience    |           0.948 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |          643 |              2376 |         35 |           1 |            0     | merit       |           0.508 | 0.467 |     0.03 |
| hunt 1 aggressive |      2643 |            5 |              2647 |          1 |           1 |            0     | merit       |           0.567 | 0.267 |     0.03 |
| beat 1            |      2648 |          502 |              3023 |          1 |           0 |            0.007 | still there |           0.2   | 0.733 |     0.5  |

Windows that passed: 282; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.