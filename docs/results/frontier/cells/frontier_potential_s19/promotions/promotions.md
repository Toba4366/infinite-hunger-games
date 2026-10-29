# Promotions

Run `frontier_potential_s19_20261013_164506`.

## ppo_cold

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               139 |         93 |           0 |                0 | patience    |           0.925 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1004 |        180 |           0 |                0 | patience    |           1     | 0.95  |   nan    |
| hunt 1 passive    |      2000 |         1000 |               nan |          0 |           0 |                0 | patience    |           0     | 0.467 |     0.03 |
| hunt 1 aggressive |      3000 |          150 |               nan |          0 |           0 |                0 | still there |           0.062 | 0.267 |     0.03 |

Windows that passed: 273; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_cold.png`.

## ppo_warm

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |                12 |         98 |           0 |                0 | patience    |           0.932 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1004 |        118 |           0 |                0 | patience    |           0.941 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |          982 |              2446 |         78 |           1 |                0 | merit       |           0.592 | 0.467 |     0.03 |
| hunt 1 aggressive |      2982 |            5 |              2986 |          1 |           1 |                0 | merit       |           0.55  | 0.267 |     0.03 |
| beat 1            |      2987 |          163 |               nan |          0 |           0 |                0 | still there |           0.333 | 0.733 |     0.5  |

Windows that passed: 295; batches that passed: 2; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `ppo_warm.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.