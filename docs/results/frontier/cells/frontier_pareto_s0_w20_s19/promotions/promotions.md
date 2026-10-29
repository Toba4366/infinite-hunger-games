# Promotions

Run `frontier_pareto_s0_w20_s19_20261014_110740`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          676 |               113 |         85 |           1 |                0 | merit       |           0.956 | 0.93  |   nan    |
| survive the rules |       676 |           45 |               680 |          9 |           1 |                0 | merit       |           0.986 | 0.95  |   nan    |
| hunt 1 passive    |       721 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      1721 |            5 |              1725 |          1 |           1 |                0 | merit       |           0.25  | 0.267 |     0.03 |
| beat 1            |      1726 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.4   | 0.733 |     0.5  |
| beat 3            |      2726 |          424 |               nan |          0 |           0 |                0 | still there |           0.067 | 0.467 |     0.25 |

Windows that passed: 95; batches that passed: 3; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          429 |                17 |         28 |           1 |            0     | merit       |           0.93  | 0.93  |  nan     |
| survive the rules |       429 |          195 |               433 |         28 |           1 |            0     | merit       |           0.954 | 0.95  |  nan     |
| hunt 1 passive    |       624 |          365 |               773 |         21 |           1 |            0     | merit       |           0.558 | 0.467 |    0.03  |
| hunt 1 aggressive |       989 |            5 |               993 |          1 |           1 |            0     | merit       |           0.642 | 0.267 |    0.03  |
| beat 1            |       994 |          953 |              1454 |         20 |           1 |            0.135 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1947 |         1000 |              2010 |          7 |           0 |            0.052 | patience    |           0.2   | 0.467 |    0.25  |
| beat 7            |      2947 |          203 |               nan |          0 |           0 |            0     | still there |           0.067 | 0.3   |    0.125 |

Windows that passed: 105; batches that passed: 5; confirmations luck alone would have passed over those attempts: 0.19 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.