# Promotions

Run `rewards2_shaped_20261004_044046`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          315 |               191 |          8 |           1 |            0     | merit       |           0.933 | 0.93  |   nan    |
| survive the rules |       315 |           48 |               319 |          4 |           1 |            0     | merit       |           0.957 | 0.95  |   nan    |
| hunt 1 passive    |       363 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1363 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.267 |     0.03 |
| beat 1            |      2363 |          787 |              3043 |          1 |           0 |            0.007 | still there |           0.4   | 0.733 |     0.5  |

Windows that passed: 13; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                53 |         23 |           0 |                0 | patience    |           0.871 | 0.93  |   nan    |
| survive the rules |      1000 |          854 |              1099 |         24 |           1 |                0 | merit       |           0.961 | 0.95  |   nan    |
| hunt 1 passive    |      1854 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2854 |            5 |              2858 |          1 |           1 |                0 | merit       |           0.308 | 0.267 |     0.03 |
| beat 1            |      2859 |          291 |               nan |          0 |           0 |                0 | still there |           0.5   | 0.733 |     0.5  |

Windows that passed: 48; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_warm.png`.

## reinforce_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.721 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1728 |          5 |           0 |                0 | patience    |           0.896 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |           56 |              3033 |          2 |           1 |                0 | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      3056 |           94 |               nan |          0 |           0 |                0 | still there |           0     | 0.733 |     0.5  |

Windows that passed: 7; batches that passed: 1; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_cold.png`.

## reinforce_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          363 |               155 |         13 |           1 |            0     | merit       |           0.945 |   0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.966 |   0.95  |  nan     |
| hunt 1 passive    |       368 |           94 |               461 |          1 |           1 |            0     | merit       |           0.45  |   0.467 |    0.03  |
| hunt 1 aggressive |       462 |            5 |               466 |          1 |           1 |            0     | merit       |           0.533 |   0.267 |    0.03  |
| beat 1            |       467 |          361 |               699 |          5 |           1 |            0.034 | merit       |           0.767 |   0.733 |    0.5   |
| beat 3            |       828 |          555 |               989 |          5 |           1 |            0.037 | merit       |           0.467 |   0.467 |    0.25  |
| beat 7            |      1383 |          391 |              1421 |          8 |           1 |            0.048 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |      1774 |           20 |              1793 |          1 |           1 |            0.004 | merit       |           0.3   |   0.267 |    0.083 |
| beat 23           |      1794 |           21 |              1804 |          3 |           1 |            0.01  | merit       |           0.167 |   0.167 |    0.042 |
| generalise        |      1815 |          207 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 38; batches that passed: 9; confirmations luck alone would have passed over those attempts: 0.13 expected. Chart: `reinforce_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.