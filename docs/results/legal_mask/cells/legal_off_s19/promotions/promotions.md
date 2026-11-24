# Promotions

Run `legal_off_s19_20261108_042143`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          469 |               111 |         50 |           1 |            0     | merit       |           0.965 | 0.93  |   nan    |
| survive the rules |       469 |           15 |               473 |          3 |           1 |            0     | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |       484 |          946 |              1143 |         27 |           1 |            0     | merit       |           0.45  | 0.467 |     0.03 |
| hunt 1 aggressive |      1430 |            5 |              1434 |          1 |           1 |            0     | merit       |           0.575 | 0.267 |     0.03 |
| beat 1            |      1435 |         1000 |              1727 |          6 |           0 |            0.006 | patience    |           0.567 | 0.733 |     0.5  |
| beat 3            |      2435 |          715 |              2569 |         10 |           0 |            0.006 | still there |           0.3   | 0.467 |     0.25 |

Windows that passed: 97; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.