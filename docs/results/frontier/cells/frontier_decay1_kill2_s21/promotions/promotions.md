# Promotions

Run `frontier_decay1_kill2_s21_20261020_024525`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          395 |               151 |         23 |           1 |            0     | merit       |           0.955 | 0.93  |   nan    |
| survive the rules |       395 |          106 |               399 |         16 |           1 |            0     | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |       501 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1501 |            5 |              1505 |          1 |           1 |            0     | merit       |           0.6   | 0.267 |     0.03 |
| beat 1            |      1506 |         1000 |              2017 |          7 |           0 |            0.047 | patience    |           0.6   | 0.733 |     0.5  |
| beat 3            |      2506 |          644 |              3039 |          2 |           0 |            0.015 | still there |           0.233 | 0.467 |     0.25 |

Windows that passed: 49; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.06 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          583 |                27 |         37 |           1 |            0     | merit       |           0.97  | 0.93  |  nan     |
| survive the rules |       583 |          854 |               587 |         85 |           1 |            0     | merit       |           0.957 | 0.95  |  nan     |
| hunt 1 passive    |      1437 |          280 |              1654 |          7 |           1 |            0     | merit       |           0.467 | 0.467 |    0.03  |
| hunt 1 aggressive |      1717 |            5 |              1721 |          1 |           1 |            0     | merit       |           0.533 | 0.267 |    0.03  |
| beat 1            |      1722 |          324 |              1813 |          6 |           1 |            0.04  | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      2046 |         1000 |              2358 |          1 |           0 |            0.007 | patience    |           0.1   | 0.467 |    0.25  |
| beat 7            |      3046 |          104 |               nan |          0 |           0 |            0     | still there |           0     | 0.3   |    0.125 |

Windows that passed: 137; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.05 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.