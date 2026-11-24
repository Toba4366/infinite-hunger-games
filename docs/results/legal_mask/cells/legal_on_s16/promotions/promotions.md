# Promotions

Run `legal_on_s16_20261107_182016`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          678 |                65 |         96 |           1 |            0     | merit       |           0.947 | 0.93  |   nan    |
| survive the rules |       678 |           16 |               682 |          3 |           1 |            0     | merit       |           0.967 | 0.95  |   nan    |
| hunt 1 passive    |       694 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1694 |           10 |              1698 |          2 |           1 |            0     | merit       |           0.3   | 0.267 |     0.03 |
| beat 1            |      1704 |         1000 |              2150 |          4 |           0 |            0.005 | patience    |           0.733 | 0.733 |     0.5  |
| beat 3            |      2704 |          446 |              2741 |         23 |           0 |            0.007 | still there |           0.3   | 0.467 |     0.25 |

Windows that passed: 128; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.