# Promotions

Run `batch_e64_20261006_065053`.

## ppo_episodes_per_epoch_64

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |           90 |                52 |          8 |           1 |            0     | merit       |           0.951 |   0.93  |  nan     |
| survive the rules |        90 |           11 |                94 |          2 |           1 |            0     | merit       |           0.955 |   0.95  |  nan     |
| hunt 1 passive    |       101 |          135 |               217 |          4 |           1 |            0     | merit       |           0.453 |   0.467 |    0.03  |
| hunt 1 aggressive |       236 |            5 |               240 |          1 |           1 |            0     | merit       |           0.481 |   0.267 |    0.03  |
| beat 1            |       241 |           96 |               313 |          3 |           1 |            0.02  | merit       |           0.733 |   0.733 |    0.5   |
| beat 3            |       337 |          122 |               405 |          2 |           1 |            0.015 | merit       |           0.467 |   0.467 |    0.25  |
| beat 7            |       459 |          318 |               481 |          9 |           1 |            0.054 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |       777 |            5 |               781 |          1 |           1 |            0.004 | merit       |           0.3   |   0.267 |    0.083 |
| beat 23           |       782 |            5 |               786 |          1 |           1 |            0.003 | merit       |           0.233 |   0.167 |    0.042 |
| generalise        |       787 |           25 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 31; batches that passed: 9; confirmations luck alone would have passed over those attempts: 0.10 expected. Chart: `ppo_episodes_per_epoch_64.png`.

## reinforce_episodes_per_epoch_64

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.885 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1223 |         89 |           0 |                0 | patience    |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |           87 |               nan |          0 |           0 |                0 | still there |           0.072 | 0.467 |     0.03 |

Windows that passed: 89; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_episodes_per_epoch_64.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.