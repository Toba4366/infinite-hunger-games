# Promotions

Run `rewards2_farsighted_20261003_123505`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          687 |               119 |         71 |           1 |            0     | merit       |           0.934 | 0.93  |   nan    |
| survive the rules |       687 |           44 |               691 |          7 |           1 |            0     | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       731 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1731 |           75 |              1747 |          5 |           1 |            0     | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      1806 |         1000 |              1949 |          4 |           0 |            0.027 | patience    |           0.467 | 0.733 |     0.5  |
| beat 3            |      2806 |          344 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.467 |     0.25 |

Windows that passed: 87; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.03 expected. Chart: `ppo_cold.png`.

## reinforce_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.774 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1215 |         37 |           0 |                0 | patience    |           0.994 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.013 | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          121 |              3035 |          8 |           1 |                0 | merit       |           0.275 | 0.267 |     0.03 |
| beat 1            |      3121 |           29 |               nan |          0 |           0 |                0 | still there |           0     | 0.733 |     0.5  |

Windows that passed: 45; batches that passed: 1; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_cold.png`.

## reinforce_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          108 |               107 |          1 |           1 |            0     | merit       |           0.953 |   0.93  |  nan     |
| survive the rules |       108 |           10 |               112 |          2 |           1 |            0     | merit       |           0.981 |   0.95  |  nan     |
| hunt 1 passive    |       118 |            5 |               122 |          1 |           1 |            0     | merit       |           0.608 |   0.467 |    0.03  |
| hunt 1 aggressive |       123 |            5 |               127 |          1 |           1 |            0     | merit       |           0.525 |   0.267 |    0.03  |
| beat 1            |       128 |           14 |               136 |          2 |           1 |            0.013 | merit       |           0.767 |   0.733 |    0.5   |
| beat 3            |       142 |          153 |               224 |          3 |           1 |            0.022 | merit       |           0.467 |   0.467 |    0.25  |
| beat 7            |       295 |          693 |               496 |         11 |           1 |            0.066 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |       988 |          186 |               992 |          4 |           1 |            0.014 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      1174 |         1000 |              1259 |          6 |           0 |            0.02  | patience    |           0     |   0.167 |    0.042 |
| generalise        |      2174 |          976 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 31; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.13 expected. Chart: `reinforce_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.