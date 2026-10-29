# Promotions

Run `frontier_decay2_kill2_g0.98_s16_20261006_112126`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          374 |               186 |         29 |           1 |            0     | merit       |           0.942 | 0.93  |   nan    |
| survive the rules |       374 |            5 |               378 |          1 |           1 |            0     | merit       |           0.991 | 0.95  |   nan    |
| hunt 1 passive    |       379 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1379 |           39 |              1388 |          4 |           1 |            0     | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      1418 |         1000 |              2007 |          1 |           0 |            0.007 | patience    |           0.4   | 0.733 |     0.5  |
| beat 3            |      2418 |          732 |              3004 |          2 |           0 |            0.015 | still there |           0.233 | 0.467 |     0.25 |

Windows that passed: 37; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          135 |                68 |          6 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       135 |          413 |               141 |         17 |           1 |            0     | merit       |           0.958 | 0.95  |  nan     |
| hunt 1 passive    |       548 |          178 |               671 |          8 |           1 |            0     | merit       |           0.467 | 0.467 |    0.03  |
| hunt 1 aggressive |       726 |            5 |               730 |          1 |           1 |            0     | merit       |           0.592 | 0.267 |    0.03  |
| beat 1            |       731 |         1000 |               810 |         17 |           0 |            0.115 | patience    |           0.567 | 0.733 |    0.5   |
| beat 3            |      1731 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.1   | 0.467 |    0.25  |
| beat 7            |      2731 |          419 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 49; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.12 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.