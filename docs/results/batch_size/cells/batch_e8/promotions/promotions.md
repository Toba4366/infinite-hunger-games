# Promotions

Run `batch_e8_20261005_124247`.

## ppo_episodes_per_epoch_8

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          746 |               136 |         74 |           1 |            0     | merit       |           0.956 | 0.93  |   nan    |
| survive the rules |       746 |          101 |               750 |         18 |           1 |            0     | merit       |           0.96  | 0.95  |   nan    |
| hunt 1 passive    |       847 |         1000 |              1211 |         12 |           0 |            0     | patience    |           0.4   | 0.467 |     0.03 |
| hunt 1 aggressive |      1847 |           10 |              1851 |          2 |           1 |            0     | merit       |           0.275 | 0.267 |     0.03 |
| beat 1            |      1857 |         1000 |              2545 |          2 |           0 |            0.013 | patience    |           0.433 | 0.733 |     0.5  |
| beat 3            |      2857 |          365 |               nan |          0 |           0 |            0     | still there |           0.067 | 0.467 |     0.25 |

Windows that passed: 108; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_episodes_per_epoch_8.png`.

## reinforce_episodes_per_epoch_8

| lesson            |   entered |   iterations | first_candidate   |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|:------------------|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                   |          0 |           0 |                0 | patience    |           0.444 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |                   |          0 |           0 |                0 | patience    |           0.694 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |                   |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          412 |                   |          0 |           0 |                0 | still there |           0.05  | 0.267 |     0.03 |

Windows that passed: 0; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_episodes_per_epoch_8.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.