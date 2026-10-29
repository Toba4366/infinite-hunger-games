# Promotions

Run `batch_e16_20261005_184524`.

## ppo_episodes_per_epoch_16

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          429 |               142 |         31 |           1 |            0     | merit       |           0.943 | 0.93  |   nan    |
| survive the rules |       429 |           27 |               435 |          5 |           1 |            0     | merit       |           0.996 | 0.95  |   nan    |
| hunt 1 passive    |       456 |          949 |               920 |         45 |           1 |            0     | merit       |           0.475 | 0.467 |     0.03 |
| hunt 1 aggressive |      1405 |            5 |              1409 |          1 |           1 |            0     | merit       |           0.575 | 0.267 |     0.03 |
| beat 1            |      1410 |         1000 |              1525 |         20 |           0 |            0.135 | patience    |           0.467 | 0.733 |     0.5  |
| beat 3            |      2410 |          646 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.467 |     0.25 |

Windows that passed: 102; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.14 expected. Chart: `ppo_episodes_per_epoch_16.png`.

## reinforce_episodes_per_epoch_16

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.714 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1251 |          8 |           0 |                0 | patience    |           0.885 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.15  | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          377 |               nan |          0 |           0 |                0 | still there |           0.087 | 0.267 |     0.03 |

Windows that passed: 8; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_episodes_per_epoch_16.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.