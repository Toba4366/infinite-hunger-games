# Promotions

Run `legal_on_s19_20261108_004414`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          382 |               147 |         36 |           1 |            0     | merit       |           0.975 | 0.93  |  nan     |
| survive the rules |       382 |            5 |               386 |          1 |           1 |            0     | merit       |           0.961 | 0.95  |  nan     |
| hunt 1 passive    |       387 |          385 |               651 |         21 |           1 |            0     | merit       |           0.575 | 0.467 |    0.03  |
| hunt 1 aggressive |       772 |            5 |               776 |          1 |           1 |            0     | merit       |           0.738 | 0.267 |    0.03  |
| beat 1            |       777 |          726 |               983 |         23 |           1 |            0.006 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1503 |          384 |              1535 |         19 |           1 |            0.007 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |      1887 |          494 |              1917 |         29 |           1 |            0.005 | merit       |           0.4   | 0.3   |    0.125 |
| beat 11           |      2381 |           27 |              2388 |          3 |           1 |            0.005 | merit       |           0.3   | 0.267 |    0.083 |
| beat 23           |      2408 |          742 |              2417 |         10 |           0 |            0     | still there |           0.133 | 0.233 |    0.042 |

Windows that passed: 143; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.02 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.