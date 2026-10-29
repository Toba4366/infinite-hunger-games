# Promotions

Run `batch_e32_20261006_004804`.

## ppo_episodes_per_epoch_32

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |          189 |                96 |          8 |           1 |            0     | merit       |           0.932 | 0.93  |  nan     |
| survive the rules |       189 |           30 |               193 |          4 |           1 |            0     | merit       |           0.95  | 0.95  |  nan     |
| hunt 1 passive    |       219 |          465 |               422 |         25 |           1 |            0     | merit       |           0.494 | 0.467 |    0.03  |
| hunt 1 aggressive |       684 |            5 |               688 |          1 |           1 |            0     | merit       |           0.562 | 0.267 |    0.03  |
| beat 1            |       689 |          190 |               811 |          3 |           1 |            0.02  | merit       |           0.733 | 0.733 |    0.5   |
| beat 3            |       879 |            9 |               887 |          1 |           1 |            0.007 | merit       |           0.5   | 0.467 |    0.25  |
| beat 7            |       888 |          970 |              1680 |          5 |           1 |            0.03  | merit       |           0.3   | 0.3   |    0.125 |
| beat 11           |      1858 |          457 |              2055 |          1 |           0 |            0.004 | still there |           0.133 | 0.267 |    0.083 |

Windows that passed: 48; batches that passed: 7; confirmations luck alone would have passed over those attempts: 0.06 expected. Chart: `ppo_episodes_per_epoch_32.png`.

## reinforce_episodes_per_epoch_32

| lesson            |   entered |   iterations |   first_candidate |   attempts |   confirmed |   expected_lucky | exit        |   skill_at_exit |   bar |   chance |
|:------------------|----------:|-------------:|------------------:|-----------:|------------:|-----------------:|:------------|----------------:|------:|---------:|
| survive           |         0 |         1000 |               nan |          0 |           0 |                0 | patience    |           0.765 | 0.93  |   nan    |
| survive the rules |      1000 |         1000 |              1419 |         24 |           0 |                0 | patience    |           0.934 | 0.95  |   nan    |
| hunt 1 passive    |      2000 |          852 |               nan |          0 |           0 |                0 | still there |           0.1   | 0.467 |     0.03 |

Windows that passed: 24; batches that passed: 0; confirmations luck alone would have passed over those attempts: 0.00 expected. Chart: `reinforce_episodes_per_epoch_32.png`.

Columns: `entered` the iteration the lesson began; `first_candidate` the first iteration a window passed; `attempts` windows that passed and owed a batch; `confirmed` batches that passed; `expected_lucky` the sum over those batches of the probability luck alone passes one, a stated limitation of repeated testing; `exit` merit (a passed batch), patience (forced) or still there; `skill_at_exit` the last window's judged value against `bar`; `chance` the lesson's luck rate.