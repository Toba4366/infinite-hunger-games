# Promotions

Run `frontier_decay2_kill2_g0.995_s21_20261019_083428`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |     bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|--------:|---------:|
| survive           |         0 |          395 |               151 |         23 |           1 |            0     | merit       |           0.955 |   0.93  |  nan     |
| survive the rules |       395 |          106 |               399 |         16 |           1 |            0     | merit       |           1     |   0.95  |  nan     |
| hunt 1 passive    |       501 |         1000 |               nan |          0 |           0 |            0     | patience    |           0     |   0.467 |    0.03  |
| hunt 1 aggressive |      1501 |           14 |              1509 |          2 |           1 |            0     | merit       |           0.287 |   0.267 |    0.03  |
| beat 1            |      1515 |         1000 |              1696 |          9 |           0 |            0.061 | patience    |           0.667 |   0.733 |    0.5   |
| beat 3            |      2515 |          109 |              2623 |          1 |           1 |            0.007 | merit       |           0.5   |   0.467 |    0.25  |
| beat 7            |      2624 |          448 |              2636 |          8 |           1 |            0.048 | merit       |           0.367 |   0.3   |    0.125 |
| beat 11           |      3072 |            6 |              3077 |          1 |           1 |            0.004 | merit       |           0.267 |   0.267 |    0.083 |
| beat 23           |      3078 |           60 |              3087 |          4 |           1 |            0.013 | merit       |           0.2   |   0.167 |    0.042 |
| generalise        |      3138 |           12 |               nan |          0 |           0 |            0     | still there |         nan     | nan     |    0.042 |

Windows that passed: 64; batches that passed: 7; confirmations luck alone would have passed over those attempts: 0.13 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          583 |                27 |         37 |           1 |             0    | merit       |           0.97  | 0.93  |  nan     |
| survive the rules |       583 |          854 |               587 |         85 |           1 |             0    | merit       |           0.957 | 0.95  |  nan     |
| hunt 1 passive    |      1437 |          239 |              1647 |          6 |           1 |             0    | merit       |           0.458 | 0.467 |    0.03  |
| hunt 1 aggressive |      1676 |            5 |              1680 |          1 |           1 |             0    | merit       |           0.433 | 0.267 |    0.03  |
| beat 1            |      1681 |          228 |              1896 |          3 |           1 |             0.02 | merit       |           0.833 | 0.733 |    0.5   |
| beat 3            |      1909 |          835 |              2035 |          4 |           1 |             0.03 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |      2744 |          406 |              2748 |          5 |           0 |             0.03 | still there |           0.033 | 0.3   |    0.125 |

Windows that passed: 141; batches that passed: 6; confirmations luck alone would have passed over those attempts: 0.08 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.