# Promotions

Run `archetype_coward_20261028_193555`.

## ppo

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          512 |                99 |         53 |           1 |            0     | merit       |           0.976 |   0.93  |  nan     |
| survive the rules |       512 |           43 |               524 |          6 |           1 |            0     | merit       |           0.956 |   0.95  |  nan     |
| hunt 1 passive    |       555 |         1000 |               nan |          0 |           0 |            0     | patience    |           0.163 |   0.467 |    0.03  |
| hunt 1 aggressive |      1555 |          476 |              1773 |         18 |           1 |            0     | merit       |           0.25  |   0.267 |    0.03  |
| beat 1            |      2031 |          561 |              2306 |          3 |           1 |            0.02  | merit       |           0.733 |   0.733 |    0.5   |
| beat 3            |      2592 |          141 |              2697 |          2 |           1 |            0.015 | merit       |           0.467 |   0.467 |    0.25  |
| beat 7            |      2733 |            6 |              2738 |          1 |           1 |            0.006 | merit       |           0.3   |   0.3   |    0.125 |
| beat 11           |      2739 |           13 |              2751 |          1 |           1 |            0.004 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      2752 |            5 |              2756 |          1 |           1 |            0.003 | merit       |           0.2   |   0.167 |    0.042 |
| generalise        |      2757 |            5 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 85; batches that passed: 8; confirmations luck alone would have passed over those attempts: 0.05 expected. Chart: `ppo.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.