# Promotions

Run `frontier_pareto_s0_w10_s20_20261018_054524`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          475 |               204 |         25 |           1 |            0     | merit       |           0.952 | 0.93  |   nan    |
| survive the rules |       475 |           38 |               479 |          6 |           1 |            0     | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       513 |          785 |              1273 |          4 |           1 |            0     | merit       |           0.45  | 0.467 |     0.03 |
| hunt 1 aggressive |      1298 |            5 |              1302 |          1 |           1 |            0     | merit       |           0.588 | 0.267 |     0.03 |
| beat 1            |      1303 |         1000 |              1400 |         16 |           0 |            0.108 | patience    |           0.567 | 0.733 |     0.5  |
| beat 3            |      2303 |          847 |              2741 |          9 |           0 |            0.067 | still there |           0.167 | 0.467 |     0.25 |

Windows that passed: 61; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.17 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          471 |               104 |         25 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       471 |            5 |               475 |          1 |           1 |            0     | merit       |           0.96  | 0.95  |  nan     |
| hunt 1 passive    |       476 |          213 |               597 |          9 |           1 |            0     | merit       |           0.45  | 0.467 |    0.03  |
| hunt 1 aggressive |       689 |            5 |               693 |          1 |           1 |            0     | merit       |           0.508 | 0.267 |    0.03  |
| beat 1            |       694 |          208 |               698 |          9 |           1 |            0.061 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |       902 |         1000 |              1493 |          1 |           0 |            0.007 | patience    |           0.2   | 0.467 |    0.25  |
| beat 7            |      1902 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.133 | 0.3   |    0.125 |
| beat 11           |      2902 |          248 |               nan |          0 |           0 |            0     | still there |           0     | 0.267 |    0.083 |

Windows that passed: 46; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.07 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.