# Results: the legality mask on the full lessons (experiment 5, block 4)

**Runs:** `results/legal_on_20261028_094330` and `results/legal_off_20261028_130644`; each run's artefacts are under [cells/](cells/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger and the behaviour vector), the table is [cells_legal_mask.csv](cells_legal_mask.csv).
**Code:** commit `d416034` (tag `exp5-honest-bars-resume`) with the launcher's uncommitted disk-margin fix, no source change; stamped in both `config.json`.
**Command:** block 4 of `experiments/run_experiment5.sh`: `run_comparison.py --methods ppo --curriculum lessons_full --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --seed 16 --extend-iterations 3000 --config reward.discount=0.995`, with `--config neural.legal_mask=True` for the first run; cold PPO only, the cold settings and the retention panel as in [the baseline](../baseline_lessons/README.md).

**Why it exists:** the legality mask (`NeuralConfig.legal_mask`) zeroes the logits of menu items the tribute cannot take in its current state, so the policy never spends probability on an illegal action and the update never learns from one. It was built in 0.8.0 and never run in experiment 4. The full lessons add the recover lesson (loot and heal) to the combat ladder, so the mask has the most to do there.
**Machine:** an 8-core Apple M1, 6 workers, 3.4 and 3.2 hours (2026-10-28 09:43 to 16:21).

## Results

| run | criterion | lessons earned, forced, last lesson | wins of 75 | survival (ticks) | kills a game | population win rate, survival | validation win rate at the cap |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mask on | never (3 runner batches: 5, 7, 6 of 60; 8 needed) | seven earned, hunt 1 passive and beat 1 forced; generalise | **11** | 246 | 0.27 | 0.173, 160 | 0.17 |
| mask off | never | four earned, hunt 1 passive forced; beat 3 | 2 | 189 | 0.24 | 0.053, 138 | 0.50 |

Chance is 3 of 75 solo wins and 0.207 of the population games.

**With the mask on, cold PPO climbed the whole ladder and came within one win of the criterion; without it, it stopped on beat 3.** The masked learner earned seven promotions (122 windows passed, 7 batches, 0.13 lucky expected), was forced through the first hunting lesson and beat 1, passed its beat-23 batch, and at the generalise stage passed three windows and failed three runner batches with 5, 7 and 6 of 60 against the 8 needed. It won 11 of 75 (0.147, interval 0.084 to 0.244; p 0.0003 against chance) to the unmasked learner's 2 (Fisher p 0.017), lived 246 ticks to 189, and its six copies won 0.173 of the population games to 0.053. The unmasked learner's 0.50 validation win rate at the cap is on beat 3, three voters; the masked learner's 0.17 is on the full field.

**One seed, and the largest pair difference in the experiment.** At seed 16 the frontier's cold learners won 0 to 10 of 75 across eleven settings, so a 9-win gap between two cells is within the range one seed can produce; the ladder difference (generalise against beat 3 in the same 3,150 iterations) is the part a seed is less likely to explain, and the thing to repeat first.

**How the two play** (30 replayed games each): both attack when hurt rather than flee (100 percent of 26 and 33 hurt combat decisions), they kill 0.49 and 0.37 a game in the replays, both attack more in the final few than with the field full (2.0 and 3.5 percent against 0.6 and 0.5). The mask did not change the kind of tribute; it changed how far the same kind of tribute got.

## Gotchas

- **One seed, one method.** The mask's cost is nothing (3.4 against 3.2 hours), so a four-seed pair is cheap to add to the next experiment.
- **The full lessons, not the combat lessons**, so these two cells compare with each other and with [growth_masked](../growth_masked/README.md), not with the frontier's cold learners.
