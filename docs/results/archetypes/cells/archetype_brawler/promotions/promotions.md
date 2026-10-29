# Promotions

Run `archetype_brawler_20261028_162135`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |             0    | merit       |           0.976 | 0.93  |   nan    |
| survive the rules |       512 |           43 |               524 |          6 |           1 |             0    | merit       |           0.956 | 0.95  |   nan    |
| hunt 1 passive    |       555 |         1000 |               nan |          0 |           0 |             0    | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1555 |         1000 |               nan |          0 |           0 |             0    | patience    |           0     | 0.267 |     0.03 |
| beat 1            |      2555 |          595 |              2612 |          6 |           0 |             0.04 | still there |           0.633 | 0.733 |     0.5  |

Windows that passed: 65; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.04 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.