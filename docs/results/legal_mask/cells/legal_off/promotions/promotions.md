# Promotions

Run `legal_off_20261028_130644`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          162 |                61 |         14 |           1 |            0     | merit       |           0.967 | 0.93  |   nan    |
| survive the rules |       162 |          128 |               167 |         23 |           1 |            0     | merit       |           0.958 | 0.95  |   nan    |
| hunt 1 passive    |       290 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1290 |            5 |              1294 |          1 |           1 |            0     | merit       |           0.463 | 0.267 |     0.03 |
| beat 1            |      1295 |          929 |              1787 |         16 |           1 |            0.108 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      2224 |          926 |              3128 |          2 |           0 |            0.015 | still there |           0.267 | 0.467 |     0.25 |

Windows that passed: 56; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.12 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.