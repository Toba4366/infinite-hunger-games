# Promotions

Run `frontier_decay2_kill2_g0.98_s19_20261010_165324`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          395 |               143 |         13 |           1 |            0     | merit       |           0.956 | 0.93  |   nan    |
| survive the rules |       395 |            7 |               401 |          1 |           1 |            0     | merit       |           0.961 | 0.95  |   nan    |
| hunt 1 passive    |       402 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.375 | 0.467 |     0.03 |
| hunt 1 aggressive |      1402 |            5 |              1406 |          1 |           1 |            0     | merit       |           0.4   | 0.267 |     0.03 |
| beat 1            |      1407 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.4   | 0.733 |     0.5  |
| beat 3            |      2407 |          743 |              3049 |          2 |           0 |            0.015 | still there |           0.167 | 0.467 |     0.25 |

Windows that passed: 17; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          158 |                88 |         10 |           1 |            0     | merit       |           0.939 | 0.93  |  nan     |
| survive the rules |       158 |            5 |               162 |          1 |           1 |            0     | merit       |           0.966 | 0.95  |  nan     |
| hunt 1 passive    |       163 |           91 |               232 |          3 |           1 |            0     | merit       |           0.458 | 0.467 |    0.03  |
| hunt 1 aggressive |       254 |            5 |               258 |          1 |           1 |            0     | merit       |           0.517 | 0.267 |    0.03  |
| beat 1            |       259 |         1000 |              1137 |          1 |           0 |            0.007 | patience    |           0.5   | 0.733 |    0.5   |
| beat 3            |      1259 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.033 | 0.467 |    0.25  |
| beat 7            |      2259 |          891 |               nan |          0 |           0 |            0     | still there |           0.1   | 0.3   |    0.125 |

Windows that passed: 16; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.