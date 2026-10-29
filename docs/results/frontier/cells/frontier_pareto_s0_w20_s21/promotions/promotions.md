# Promotions

Run `frontier_pareto_s0_w20_s21_20261028_003146`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               186 |         76 |           0 |            0     | patience    |           0.965 | 0.93  |   nan    |
| survive the rules |      1000 |          275 |              1004 |         46 |           1 |            0     | merit       |           0.978 | 0.95  |   nan    |
| hunt 1 passive    |      1275 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2275 |            5 |              2279 |          1 |           1 |            0     | merit       |           0.275 | 0.267 |     0.03 |
| beat 1            |      2280 |          870 |              2957 |          1 |           0 |            0.007 | still there |           0.3   | 0.733 |     0.5  |

Windows that passed: 124; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                78 |         82 |           0 |             0    | patience    |           0.915 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1005 |        144 |           0 |             0    | patience    |           0.943 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |          660 |              2295 |         36 |           1 |             0    | merit       |           0.525 | 0.467 |     0.03 |
| hunt 1 aggressive |      2660 |            5 |              2664 |          1 |           1 |             0    | merit       |           0.65  | 0.267 |     0.03 |
| beat 1            |      2665 |          485 |              2935 |          3 |           0 |             0.02 | still there |           0.5   | 0.733 |     0.5  |

Windows that passed: 266; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.