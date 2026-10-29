# Promotions

Run `frontier_no_placement_s16_20261008_193820`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |                0 | merit       |           0.976 | 0.93  |   nan    |
| survive the rules |       512 |           43 |               524 |          6 |           1 |                0 | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       555 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1555 |         1000 |              1603 |         16 |           0 |                0 | patience    |           0.212 | 0.267 |     0.03 |
| beat 1            |      2555 |          595 |               nan |          0 |           0 |                0 | still there |           0.6   | 0.733 |     0.5  |

Windows that passed: 75; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          884 |                39 |         58 |           1 |            0     | merit       |           0.933 | 0.93  |   nan    |
| survive the rules |       884 |           10 |               888 |          2 |           1 |            0     | merit       |           0.951 | 0.95  |   nan    |
| hunt 1 passive    |       894 |          557 |              1142 |         20 |           1 |            0     | merit       |           0.458 | 0.467 |     0.03 |
| hunt 1 aggressive |      1451 |            5 |              1455 |          1 |           1 |            0     | merit       |           0.517 | 0.267 |     0.03 |
| beat 1            |      1456 |         1000 |              1460 |          7 |           0 |            0.047 | patience    |           0.5   | 0.733 |     0.5  |
| beat 3            |      2456 |          694 |               nan |          0 |           0 |            0     | still there |           0.2   | 0.467 |     0.25 |

Windows that passed: 88; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.05 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.