# Promotions

Run `batch64_s19_20261107_032040`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          189 |                55 |         23 |           1 |            0     | merit       |           0.954 | 0.93  |  nan     |
| survive the rules |       189 |           40 |               193 |          8 |           1 |            0     | merit       |           0.97  | 0.95  |  nan     |
| hunt 1 passive    |       229 |          196 |               424 |          1 |           1 |            0     | merit       |           0.466 | 0.467 |    0.03  |
| hunt 1 aggressive |       425 |            5 |               429 |          1 |           1 |            0     | merit       |           0.647 | 0.267 |    0.03  |
| beat 1            |       430 |         1000 |               596 |         36 |           0 |            0.006 | patience    |           0.567 | 0.733 |    0.5   |
| beat 3            |      1430 |          105 |              1454 |          6 |           1 |            0.006 | merit       |           0.467 | 0.467 |    0.25  |
| beat 7            |      1535 |         1000 |              1550 |         56 |           0 |            0.005 | patience    |           0.167 | 0.3   |    0.125 |
| beat 11           |      2535 |           31 |              2560 |          2 |           1 |            0.005 | merit       |           0.267 | 0.267 |    0.083 |
| beat 23           |      2566 |          584 |              2612 |         20 |           0 |            0     | still there |           0.133 | 0.233 |    0.042 |

Windows that passed: 153; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.