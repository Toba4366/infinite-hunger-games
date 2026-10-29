# Promotions

Run `frontier_potential_s20_20261017_203130`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               135 |        149 |           0 |                0 | patience    |           0.935 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1004 |        181 |           0 |                0 | patience    |           0.946 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          150 |              3011 |          3 |           0 |                0 | still there |           0.05  | 0.267 |     0.03 |

Windows that passed: 333; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                25 |        106 |           0 |                0 | patience    |           0.974 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1004 |        160 |           0 |                0 | patience    |           0.947 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |          833 |              2420 |         57 |           1 |                0 | merit       |           0.45  | 0.467 |     0.03 |
| hunt 1 aggressive |      2833 |            5 |              2837 |          1 |           1 |                0 | merit       |           0.617 | 0.267 |     0.03 |
| beat 1            |      2838 |          312 |               nan |          0 |           0 |                0 | still there |           0.333 | 0.733 |     0.5  |

Windows that passed: 324; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.