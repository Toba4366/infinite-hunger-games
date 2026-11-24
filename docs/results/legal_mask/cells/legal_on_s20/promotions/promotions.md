# Promotions

Run `legal_on_s20_20261108_073026`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          928 |               101 |        114 |           1 |            0     | merit       |           0.947 | 0.93  |   nan    |
| survive the rules |       928 |            8 |               935 |          1 |           1 |            0     | merit       |           0.959 | 0.95  |   nan    |
| hunt 1 passive    |       936 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1936 |           33 |              1940 |          5 |           1 |            0     | merit       |           0.312 | 0.267 |     0.03 |
| beat 1            |      1969 |         1000 |              2563 |          2 |           0 |            0.004 | patience    |           0.7   | 0.733 |     0.5  |
| beat 3            |      2969 |          181 |              3055 |          2 |           0 |            0.005 | still there |           0.467 | 0.467 |     0.25 |

Windows that passed: 124; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.