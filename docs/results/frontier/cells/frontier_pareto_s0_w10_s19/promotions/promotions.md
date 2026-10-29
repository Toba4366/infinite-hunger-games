# Promotions

Run `frontier_pareto_s0_w10_s19_20261014_022358`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          490 |               132 |         50 |           1 |                0 | merit       |           0.969 | 0.93  |   nan    |
| survive the rules |       490 |          648 |               494 |        101 |           1 |                0 | merit       |           0.98  | 0.95  |   nan    |
| hunt 1 passive    |      1138 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2138 |          389 |              2186 |          4 |           1 |                0 | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      2527 |          623 |               nan |          0 |           0 |                0 | still there |           0.2   | 0.733 |     0.5  |

Windows that passed: 155; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          411 |                46 |         15 |           1 |            0     | merit       |           0.939 | 0.93  |  nan     |
| survive the rules |       411 |          183 |               424 |         14 |           1 |            0     | merit       |           0.955 | 0.95  |  nan     |
| hunt 1 passive    |       594 |          278 |               821 |          8 |           1 |            0     | merit       |           0.45  | 0.467 |    0.03  |
| hunt 1 aggressive |       872 |            5 |               876 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |    0.03  |
| beat 1            |       877 |         1000 |              1258 |         12 |           0 |            0.081 | patience    |           0.6   | 0.733 |    0.5   |
| beat 3            |      1877 |         1000 |              2207 |         17 |           0 |            0.127 | patience    |           0.2   | 0.467 |    0.25  |
| beat 7            |      2877 |          273 |               nan |          0 |           0 |            0     | still there |           0.033 | 0.3   |    0.125 |

Windows that passed: 67; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.21 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.