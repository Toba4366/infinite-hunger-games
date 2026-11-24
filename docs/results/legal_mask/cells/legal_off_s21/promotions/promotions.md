# Promotions

Run `legal_off_s21_20261108_171001`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          244 |                53 |         29 |           1 |            0     | merit       |           0.981 | 0.93  |   nan    |
| survive the rules |       244 |            5 |               248 |          1 |           1 |            0     | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |       249 |         1000 |               910 |         17 |           0 |            0     | patience    |           0.463 | 0.467 |     0.03 |
| hunt 1 aggressive |      1249 |            5 |              1253 |          1 |           1 |            0     | merit       |           0.525 | 0.267 |     0.03 |
| beat 1            |      1254 |         1000 |              1292 |         11 |           0 |            0.006 | patience    |           0.667 | 0.733 |     0.5  |
| beat 3            |      2254 |          896 |              2380 |         17 |           0 |            0.007 | still there |           0.267 | 0.467 |     0.25 |

Windows that passed: 76; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.