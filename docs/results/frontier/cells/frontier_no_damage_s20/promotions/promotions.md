# Promotions

Run `frontier_no_damage_s20_20261017_111713`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               157 |        101 |           0 |            0     | patience    |           0.915 | 0.93  |   nan    |
| survive the rules |      1000 |          158 |              1005 |         25 |           1 |            0     | merit       |           0.971 | 0.95  |   nan    |
| hunt 1 passive    |      1158 |          724 |              1636 |         19 |           1 |            0     | merit       |           0.6   | 0.467 |     0.03 |
| hunt 1 aggressive |      1882 |            5 |              1886 |          1 |           1 |            0     | merit       |           0.512 | 0.267 |     0.03 |
| beat 1            |      1887 |          455 |              1987 |         10 |           1 |            0.067 | merit       |           0.733 | 0.733 |     0.5  |
| beat 3            |      2342 |          808 |              2715 |          2 |           0 |            0.015 | still there |           0.133 | 0.467 |     0.25 |

Windows that passed: 158; batches that passed: 4; confirmations luck alone would have passed over those attempts: 0.08 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          363 |                28 |         29 |           1 |            0     | merit       |           0.933 | 0.93  |  nan     |
| survive the rules |       363 |            5 |               367 |          1 |           1 |            0     | merit       |           0.971 | 0.95  |  nan     |
| hunt 1 passive    |       368 |          305 |               581 |          5 |           1 |            0     | merit       |           0.483 | 0.467 |    0.03  |
| hunt 1 aggressive |       673 |            5 |               677 |          1 |           1 |            0     | merit       |           0.5   | 0.267 |    0.03  |
| beat 1            |       678 |          888 |               767 |         21 |           1 |            0.142 | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |      1566 |          169 |              1734 |          1 |           1 |            0.007 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |      1735 |          315 |              2049 |          1 |           1 |            0.006 | merit       |           0.3   | 0.3   |    0.125 |
| beat 11           |      2050 |         1000 |              2059 |         23 |           0 |            0.082 | patience    |           0.233 | 0.267 |    0.083 |
| beat 23           |      3050 |          100 |               nan |          0 |           0 |            0     | still there |           0     | 0.167 |    0.042 |

Windows that passed: 82; batches that passed: 7; confirmations luck alone would have passed over those attempts: 0.24 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.