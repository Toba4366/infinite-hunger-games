# Results: the default reward cell under the 0.10 rules (experiment 5, block 0)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Run:** `results/baseline_s16_20261002_211230`; its artefacts are under [cells/baseline_s16/](cells/baseline_s16/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger and the behaviour vector), the table is [cells_baseline_lessons.csv](cells_baseline_lessons.csv).
**Code:** git tag `exp5-honest-bars` (commit `b7f8b1c`, release 0.10.3), stamped in `config.json`.
**Command:** block 0 of `experiments/run_experiment5.sh`, which is `experiments/run_baseline.sh` with `GAMMA=0.995`, `BUDGET=3000`, `PATIENCE=1000`, `WORKERS=6`, `SEEDS=16`: imitation, cold and warm REINFORCE and cold and warm PPO on the combat lessons, 150 iterations then up to 3,000 more, the cold settings `episodes_per_epoch=16`, `entropy_bonus=0.001` and REINFORCE's learning rate 3e-3, the retention panel on five games, the 75-game solo and population tournaments.

**Why it exists:** every reward block of this experiment changes one thing against this cell, so it had to be run once under the rules that changed in 0.10: one learner per game instead of six copies, every promotion judged against luck and confirmed on fresh games, the non-win lessons' bars at the voting brain's own level, and the population tournament next to the solo one. Experiment 4 ran the equivalent cell at seed 0 seven times, once inside each sweep script; this one ran once, at seed 16, the first of the four seeds the user chose for the experiment.
**Machine:** an 8-core Apple M1, 6 workers, 15.4 hours (2026-10-02 21:12 to 10-03 12:35).

## What was run

Five learners through survive, survive the rules, hunt 1 passive, hunt 1 aggressive, beat 1, 3, 7, 11 and 23, then generalise. The bars, the patience and the criterion are the ones [the frontier page](../frontier/README.md#what-was-run) describes. The imitation control does not use the lessons.

## Results

| variant | criterion | lessons forced by the patience | last lesson at the cap | wins of 75 | survival (ticks) | kills a game | population win rate | training hours |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | never (35 runner batches, 0 to 5 of 60) | none | the field | 4 | 184 | 0.71 | 0.133 | 2.0 |
| cold REINFORCE | never | survive, survive the rules, hunt 1 passive | hunt 1 aggressive | 0 | 105 | 0.01 | 0.000 | 2.8 |
| warm REINFORCE | never | beat 7, beat 11 | beat 23 | 2 | 237 | 0.29 | 0.133 | 4.0 |
| cold PPO | never | hunt 1 passive, beat 1 | beat 3 | 4 | 183 | 0.19 | 0.080 | 3.0 |
| warm PPO | never | none | beat 3 | 5 | 202 | 0.29 | 0.053 | 3.4 |

Chance for one tribute among 24 is 3 of 75 solo wins; for six copies among 18 voters in the same field it is 0.25 of the population games.

**Nothing met the criterion, and nothing beat the control.** The four solo counts between 2 and 5 are the chance rate; the imitation champion's 4 is too. The control's six copies won 0.133 of the population games, under the 0.25 chance line (10 of 75, p 0.01), as did every learner's.

**The ladders.** The promotion ledger ([cells/baseline_s16/promotions/promotions.md](cells/baseline_s16/promotions/promotions.md)) counts cold PPO's 95 passed windows and 3 passed batches with 0.12 lucky batches expected, warm PPO's 84 and 5 (0.03), warm REINFORCE's 15 and 6 (0.05), and cold REINFORCE's 14 windows with no batch passed. Warm REINFORCE went furthest, to beat 23, with beat 7 and beat 11 forced by the patience and a window win rate of 0.00 on beat 23 at the cap; warm PPO earned beat 1 and sat on beat 3 for the rest of the run. Cold REINFORCE was forced through the three lessons it entered and never passed one, which it did in every cell of this experiment.

**How they play** (30 replayed games each, [cells/baseline_s16/behaviour/behaviour.md](cells/baseline_s16/behaviour/behaviour.md)): the imitation champion kills 0.67 a game; cold PPO 0.21, attacking rather than fleeing in all 20 of its hurt combat decisions; warm PPO 0.33; warm REINFORCE 0.29, fleeing when hurt (4 percent of 187). Cold REINFORCE made no combat decision and died of thirst 79 times and of hunger 36 in its 180 deaths: it never learned to drink, which is what its forced survival lessons said.

## Gotchas

- **The retention panel was off in this run.** The run's `config.json` has `retention_games` 0 for every learner and no learning row carries `extra_retention`, so the command line above overstates the record; [cells/baseline_s16/retention/retention.md](cells/baseline_s16/retention/retention.md) lists the five variants with no rows.
- **One seed.** This is the control for a seed-16 comparison; the frontier's imitation control at seeds 19, 20 and 21 won 2, 3 and 5 of 75.
- **The experiment-4 baseline is not comparable.** It ran six copies per game, point bars with no significance test and no confirmation batch; cold PPO won 18 of 75 there. The rule change is in the [0.10.0 changelog](../../../CHANGELOG.md).
- **The imitation control is tested for the criterion every window.** It has no curriculum, so the runner asked for its confirmation batch 35 times across the run and it never passed one (its best batch 5 of the 8 wins needed); with the 1-in-24 chance rate that is 0.12 lucky passes expected, and the repeated test is the stated limitation of the design.
