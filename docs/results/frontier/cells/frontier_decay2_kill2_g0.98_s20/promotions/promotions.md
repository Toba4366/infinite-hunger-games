# Promotions

Run `frontier_decay2_kill2_g0.98_s20_20261014_195312`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          395 |               169 |         28 |           1 |            0     | merit       |           0.956 | 0.93  |   nan    |
| survive the rules |       395 |            5 |               399 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |   nan    |
| hunt 1 passive    |       400 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1400 |          293 |              1645 |          4 |           1 |            0     | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      1693 |         1000 |              2171 |          1 |           0 |            0.007 | patience    |           0.433 | 0.733 |     0.5  |
| beat 3            |      2693 |          457 |               nan |          0 |           0 |            0     | still there |           0.233 | 0.467 |     0.25 |

Windows that passed: 34; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          573 |                34 |         42 |           1 |            0     | merit       |           0.93  | 0.93  |  nan     |
| survive the rules |       573 |            5 |               577 |          1 |           1 |            0     | merit       |           0.962 | 0.95  |  nan     |
| hunt 1 passive    |       578 |          365 |               803 |         11 |           1 |            0     | merit       |           0.45  | 0.467 |    0.03  |
| hunt 1 aggressive |       943 |            5 |               947 |          1 |           1 |            0     | merit       |           0.308 | 0.267 |    0.03  |
| beat 1            |       948 |         1000 |              1547 |          4 |           0 |            0.027 | patience    |           0.6   | 0.733 |    0.5   |
| beat 3            |      1948 |         1000 |              2562 |          1 |           0 |            0.007 | patience    |           0.167 | 0.467 |    0.25  |
| beat 7            |      2948 |          202 |               nan |          0 |           0 |            0     | still there |           0.033 | 0.3   |    0.125 |

Windows that passed: 60; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.03 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.