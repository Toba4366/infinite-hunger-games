# Results: the legality mask on the full lessons (experiment 5, block 4)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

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

Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters).

**With the mask on, cold PPO climbed the whole ladder and came within one win of the criterion; without it, it stopped on beat 3.** The masked learner earned seven promotions (122 windows passed, 7 batches, 0.13 lucky expected), was forced through the first hunting lesson and beat 1, passed its beat-23 batch, and at the generalise stage passed three windows and failed three runner batches with 5, 7 and 6 of 60 against the 8 needed. It won 11 of 75 (0.147, interval 0.084 to 0.244; p 0.0003 against chance) to the unmasked learner's 2 (Fisher p 0.017), lived 246 ticks to 189, and its six copies won 0.173 of the population games to 0.053. The unmasked learner's 0.50 validation win rate at the cap is on beat 3, three voters; the masked learner's 0.17 is on the full field.

**One seed, and the largest pair difference in the experiment.** At seed 16 the frontier's cold learners won 0 to 10 of 75 across eleven settings, so a 9-win gap between two cells is within the range one seed can produce; the ladder difference (generalise against beat 3 in the same 3,150 iterations) is the part a seed is less likely to explain, and the thing to repeat first.

**How the two play** (30 replayed games each): both attack when hurt rather than flee (100 percent of 26 and 33 hurt combat decisions), they kill 0.49 and 0.37 a game in the replays, both attack more in the final few than with the field full (2.0 and 3.5 percent against 0.6 and 0.5). The mask did not change the kind of tribute; it changed how far the same kind of tribute got.

## Four seeds (experiment 5b, block 2)

**Runs:** eight folders `results/legal_on_s<seed>_<stamp>` and `results/legal_off_s<seed>_<stamp>` for seeds 16, 19, 20 and 21, under [cells/](cells/) with the same artefacts as above plus the retention matrix; the table is [cells_legal_mask_seeds.csv](cells_legal_mask_seeds.csv). Code: git tag `exp5b-margin` (commit `ea579f6`, release 0.11.1). Command: block 2 of `experiments/run_experiment5b.sh`, the same flags as above at each seed, on the 0.11 rules (alpha spending, rotating validation seeds, the criterion's margin of 0.03). 25.8 hours in all (2026-11-07 18:20 to 11-08 20:17), 3.1 to 3.6 per cell.

| seed | mask on: criterion, lessons forced, last lesson | wins of 75 | survival, kills, population | mask off: criterion, lessons forced, last lesson | wins of 75 | survival, kills, population |
| --- | --- | --- | --- | --- | --- | --- |
| 16 | never; hunt 1 passive, beat 1; beat 3 | 10 | 241, 0.41, 0.173 | never; hunt 1 passive, beat 1; beat 3 | 0 | 174, 0.23, 0.067 |
| 19 | never; none forced; beat 23 | 12 | 269, 0.48, 0.240 | never; beat 1; beat 3 | 5 | 207, 0.32, 0.147 |
| 20 | never; hunt 1 passive, beat 1; beat 3 | 2 | 140, 0.21, 0.067 | never; hunt 1 passive, beat 1; beat 3 | 9 | 223, 0.08, 0.147 |
| 21 | never; hunt 1 passive; beat 3 | 2 | 177, 0.64, 0.080 | never; hunt 1 passive, beat 1; beat 3 | 2 | 207, 0.43, 0.107 |

![Wins by seed](by_seed.png)

**Pooled, the mask is ahead and the difference is not significant.** Mask on 26 of 300 (0.087, interval 0.060 to 0.124; p 0.0004 against chance), mask off 16 of 300 (0.053, interval 0.033 to 0.085; p 0.19 against chance); Fisher p 0.149 between them. The direction of the seed-16 pair of experiment 5 (11 against 2) held at two seeds, tied at seed 21 (2 against 2) and reversed at seed 20 (2 against 9). The masked learner at seed 19 is the one of the eight that climbed the ladder, earning eight promotions with nothing forced and reaching beat 23, where it was at the cap; the other seven stopped on beat 3, most forced through hunt 1 passive and beat 1. The mask's effect, if there is one, is smaller than one seed's noise at 75 games, and the experiment-5 pair's 9-win gap was mostly that noise.

**The 0.11 rules changed the seed-16 runs.** These cells are not reruns of experiment 5's pair: validation seeds rotate and the confirmation bar rises with each attempt, so the seed-16 learners took different paths from their first iteration (10 against 0 here, 11 against 2 there). The ledgers show what the mask bought on the ladder: the masked learners passed 124 to 160 windows each against 54 to 97 without it, with three or four batches passed either way (eight for the masked seed-19 learner that reached beat 23), which is more windows at the bar and, at three seeds of four, no more over it.

**How they play** (30 replayed games each): seven of the eight champions attack rather than flee when hurt in 98 to 100 percent of their hurt combat decisions (the masked seed-19 champion in 67 percent of 42), they kill 0.17 to 0.59 a game in the replays, and all die in fistfights more than any other way (42 to 78 of about 175 deaths).

## Gotchas

- **One seed, one method** in the experiment-5 pair above; the four-seed block below it is the repeat, and it did not confirm the gap.
- **The full lessons, not the combat lessons**, so these two cells compare with each other and with [growth_masked](../growth_masked/README.md), not with the frontier's cold learners.
