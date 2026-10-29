# Promotions

Run `frontier_decay2_kill2_g0.9975_s21_20261019_174339`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               147 |         91 |           0 |            0     | patience    |           0.944 | 0.93  |   nan    |
| survive the rules |      1000 |          565 |              1007 |         90 |           1 |            0     | merit       |           1     | 0.95  |   nan    |
| hunt 1 passive    |      1565 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      2565 |           15 |              2569 |          3 |           1 |            0     | merit       |           0.375 | 0.267 |     0.03 |
| beat 1            |      2580 |          570 |              3069 |          1 |           0 |            0.007 | still there |           0.367 | 0.733 |     0.5  |

Windows that passed: 185; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.01 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               166 |         90 |           0 |            0     | patience    |           0.91  | 0.93  |   nan    |
| survive the rules |      1000 |          214 |              1005 |         26 |           1 |            0     | merit       |           0.958 | 0.95  |   nan    |
| hunt 1 passive    |      1214 |          773 |              1857 |         10 |           1 |            0     | merit       |           0.45  | 0.467 |     0.03 |
| hunt 1 aggressive |      1987 |            5 |              1991 |          1 |           1 |            0     | merit       |           0.65  | 0.267 |     0.03 |
| beat 1            |      1992 |          691 |              2266 |         19 |           1 |            0.128 | merit       |           0.767 | 0.733 |     0.5  |
| beat 3            |      2683 |          467 |               nan |          0 |           0 |            0     | still there |           0.133 | 0.467 |     0.25 |

Windows that passed: 146; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.13 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.