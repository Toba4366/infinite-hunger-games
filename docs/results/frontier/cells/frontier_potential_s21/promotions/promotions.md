# Promotions

Run `frontier_potential_s21_20261027_055436`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                76 |        116 |           0 |                0 | patience    |           0.948 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1006 |        177 |           0 |                0 | patience    |           0.992 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |           22 |              3016 |          2 |           1 |                0 | merit       |           0.287 | 0.267 |     0.03 |
| beat 1            |      3022 |          128 |               nan |          0 |           0 |                0 | still there |           0.167 | 0.733 |     0.5  |

Windows that passed: 295; batches that passed: 1; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                14 |         58 |           0 |                0 | patience    |           0.889 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1020 |        106 |           0 |                0 | patience    |           0.96  | 0.95  |   nan    |
| hunt 1 passive    |      2000 |          732 |              2296 |         57 |           1 |                0 | merit       |           0.5   | 0.467 |     0.03 |
| hunt 1 aggressive |      2732 |            5 |              2736 |          1 |           1 |                0 | merit       |           0.55  | 0.267 |     0.03 |
| beat 1            |      2737 |          413 |               nan |          0 |           0 |                0 | still there |           0.433 | 0.733 |     0.5  |

Windows that passed: 222; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.