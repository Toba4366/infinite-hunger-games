# Promotions

Run `legal_on_s21_20261108_135241`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          944 |               123 |        127 |           1 |            0     | merit       |           0.971 | 0.93  |   nan    |
| survive the rules |       944 |          169 |               948 |         27 |           1 |            0     | merit       |           0.98  | 0.95  |   nan    |
| hunt 1 passive    |      1113 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.025 | 0.467 |     0.03 |
| hunt 1 aggressive |      2113 |            5 |              2117 |          1 |           1 |            0     | merit       |           0.3   | 0.267 |     0.03 |
| beat 1            |      2118 |          585 |              2702 |          1 |           1 |            0.003 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      2703 |          447 |              2857 |          4 |           0 |            0.006 | still there |           0.3   | 0.467 |     0.25 |

Windows that passed: 160; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.