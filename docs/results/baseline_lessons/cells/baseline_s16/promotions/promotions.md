# Promotions

Run `baseline_s16_20261002_211230`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |            0     | merit       |           0.976 | 0.93  |   nan    |
| survive the rules |       512 |           43 |               524 |          6 |           1 |            0     | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       555 |         1000 |              1078 |         17 |           0 |            0     | patience    |           0.25  | 0.467 |     0.03 |
| hunt 1 aggressive |      1555 |            5 |              1559 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |     0.03 |
| beat 1            |      1560 |         1000 |              1713 |         18 |           0 |            0.121 | patience    |           0.5   | 0.733 |     0.5  |
| beat 3            |      2560 |          590 |               nan |          0 |           0 |            0     | still there |           0.167 | 0.467 |     0.25 |

Windows that passed: 95; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.12 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          884 |                39 |         58 |           1 |            0     | merit       |           0.933 | 0.93  |   nan    |
| survive the rules |       884 |           10 |               888 |          2 |           1 |            0     | merit       |           0.951 | 0.95  |   nan    |
| hunt 1 passive    |       894 |          697 |              1216 |         19 |           1 |            0     | merit       |           0.458 | 0.467 |     0.03 |
| hunt 1 aggressive |      1591 |            5 |              1595 |          1 |           1 |            0     | merit       |           0.425 | 0.267 |     0.03 |
| beat 1            |      1596 |          686 |              1914 |          4 |           1 |            0.027 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      2282 |          868 |               nan |          0 |           0 |            0     | still there |           0.267 | 0.467 |     0.25 |

Windows that passed: 84; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.03 expected. Chart: `ppo_warm.png`.

## reinforce_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.623 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1337 |         14 |           0 |                0 | patience    |           0.783 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          150 |               nan |          0 |           0 |                0 | still there |           0     | 0.267 |     0.03 |

Windows that passed: 14; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_cold.png`.

## reinforce_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |           90 |                44 |          2 |           1 |            0     | merit       |           0.938 | 0.93  |  nan     |
| survive the rules |        90 |           13 |               102 |          1 |           1 |            0     | merit       |           0.951 | 0.95  |  nan     |
| hunt 1 passive    |       103 |           63 |               160 |          2 |           1 |            0     | merit       |           0.558 | 0.467 |    0.03  |
| hunt 1 aggressive |       166 |            5 |               170 |          1 |           1 |            0     | merit       |           0.458 | 0.267 |    0.03  |
| beat 1            |       171 |           28 |               175 |          2 |           1 |            0.013 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |       199 |           29 |               217 |          2 |           1 |            0.015 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |       228 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.033 | 0.3   |    0.125 |
| beat 11           |      1228 |         1000 |              1589 |          5 |           0 |            0.018 | patience    |           0.1   | 0.267 |    0.083 |
| beat 23           |      2228 |          922 |               nan |          0 |           0 |            0     | still there |           0     | 0.167 |    0.042 |

Windows that passed: 15; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.05 expected. Chart: `reinforce_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.