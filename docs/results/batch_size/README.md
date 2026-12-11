# Results: the batch-size trade at equal wall clock (experiment 5, block 2)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Runs:** five folders `results/batch_e<n>_<stamp>` for 4, 8, 16, 32 and 64 games per update; each cell's artefacts are under [cells/](cells/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger, and the behaviour vector for the 64 cell), the table is [cells_batch_size.csv](cells_batch_size.csv).
**Code:** `batch_e4` on commit `f24fbe2`, the other four on `d416034` (tag `exp5-honest-bars-resume`), stamped in each `config.json`; no source change between them.
**Command:** block 2 of `experiments/run_experiment5.sh`: `run_comparison.py --methods reinforce,ppo --curriculum lessons_combat --iterations 10 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --seed 16 --extend-iterations 100000 --extend-hours 3 --set episodes_per_epoch=<n> --config reward.discount=0.995`: ten iterations, then an extension capped by the clock at three hours rather than by a count, so every cell had the same compute and the record shows what each batch size bought per hour. The methods' defaults otherwise (entropy bonus 0.02, the retention panel off).

**Why it exists:** the first experiment's sensitivity sweep found that a cold start wants a bigger batch, at equal iteration counts. A bigger batch costs more per update, so the fair question is what a batch size buys in an hour, and the copy-count brief asked for exactly that curve. Cold REINFORCE and cold PPO only; nothing warm.
**Machine:** an 8-core Apple M1, 6 workers, 40.6 hours in all (2026-10-04 18:13 to 10-06 11:21); the first cell took 18.1 hours because the launcher's first version passed the cold settings as `--set`, which sweeps each named setting as its own variant, so `batch_e4` holds six variants (the two batch ones and four extras); the block was stopped, the launcher fixed, and the other four cells rerun with two variants each, 4.5 to 6.0 hours per cell.

## Results

| games per update | learner | updates in the three hours | lessons earned, forced, last lesson | criterion | wins of 75 | survival (ticks) | kills a game | population win rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | REINFORCE | 4,338 | survive, survive the rules, hunt 1 passive, hunt 1 aggressive all forced; beat 1 | never | 0 | 111 | 0.01 | 0.000 |
| 4 | PPO | 3,911 | survive and survive the rules earned; both hunting lessons forced; beat 1 | never | 0 | 127 | 0.01 | 0.000 |
| 8 | REINFORCE | 3,412 | survive, survive the rules, hunt 1 passive forced; hunt 1 aggressive | never | 0 | 111 | 0.04 | 0.000 |
| 8 | PPO | 3,222 | hunt 1 passive and beat 1 forced; beat 3 | never | 2 | 149 | 0.09 | 0.067 |
| 16 | REINFORCE | 3,377 | survive, survive the rules, hunt 1 passive forced; hunt 1 aggressive | never | 0 | 123 | 0.00 | 0.000 |
| 16 | PPO | 3,056 | beat 1 forced; beat 3 | never | 1 | 158 | 0.21 | 0.067 |
| 32 | REINFORCE | 2,852 | survive and survive the rules forced; hunt 1 passive | never | 0 | 132 | 0.03 | 0.000 |
| 32 | PPO | 2,315 | seven earned, none forced; beat 11 | never | 6 | 261 | 0.28 | 0.213 |
| 64 | REINFORCE | 2,087 | survive and survive the rules forced; hunt 1 passive | never | 0 | 139 | 0.01 | 0.013 |
| 64 | PPO | 812 in 1.47 hours | nine earned, none forced; the criterion | **812** (three runner batches: 4, 2, then 11 of 60) | 8 | 260 | 0.20 | 0.173 |

Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters).

## When each lesson was reached (hours into the run, cold PPO)

| games per update | survive the rules | hunt 1 passive | hunt 1 aggressive | beat 1 | beat 3 | beat 7 | beat 11 | beat 23 | criterion |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 4 | 0.73 | 1.45 | 2.12 | 2.79 | | | | | |
| 8 | 0.76 | 0.86 | 1.66 | 1.67 | 2.57 | | | | |
| 16 | 0.44 | 0.47 | 1.30 | 1.30 | 2.27 | | | | |
| 32 | 0.24 | 0.28 | 0.72 | 0.73 | 0.94 | 0.96 | 2.29 | | |
| 64 | 0.16 | 0.18 | 0.34 | 0.34 | 0.48 | 0.69 | 1.33 | 1.34 | 1.47 |

![The ladder by batch size](cells/batch_e64/curriculum_by_method.png)

**For cold PPO, the bigger batch wins at equal wall clock, monotonically.** The 64-game learner made 812 updates in 1.47 hours (the lesson columns count training time; the criterion column adds the runner's three confirmation batches), earned every lesson by merit (31 windows passed, 9 batches, 0.10 lucky expected), and met the criterion on its third runner batch; the 32-game learner earned seven lessons in its three hours and was on beat 11 at the clock; 16 and 8 games were forced through beat 1 and ended on beat 3; 4 games was forced through both hunting lessons and ended on beat 1. Each halving of the batch bought more updates per hour (3,911 at 4 games against about 1,700 at 64 per three hours) and lost more lessons than the updates bought. The tournament follows the ladder: 0, 2, 1, 6 and 8 of 75; the two top cells are 0.093 and 0.013 against chance and are the only two whose six copies came near the population chance line (0.213 and 0.173, against 0.25).

**Cold REINFORCE learned nothing at any batch size.** It was forced through survive and survive the rules at every size, through the first hunting lesson at 4, 8 and 16 games, and won no game in any cell. The batch did move where it stood at the clock, from hunt 1 aggressive at 4 to hunt 1 passive at 32 and 64, which is the same number of forced lessons reached more slowly.

**What the 64-game champion is** (30 replayed games, [cells/batch_e64/behaviour/behaviour.md](cells/batch_e64/behaviour/behaviour.md)): 0.14 kills a game, attacking in 0.1 percent of its decisions with most of the field alive and 0.4 percent in the final few, attacking rather than fleeing when hurt in 55 percent of 22 decisions, dying of thirst 48 times and hunger 36 in 171 deaths. It earned the ladder as a survivor that fights late, which is the shape every cold PPO champion of this experiment has.

## The six-variant first cell

`batch_e4`'s four extra variants are the cold settings swept one at a time at the default 4 games: REINFORCE with entropy 0.001 (0 of 75), REINFORCE with the retention panel (0), PPO with entropy 0.001 (4 of 75, reached beat 7 with hunt 1 passive forced) and PPO with the retention panel (2, beat 7 with beat 3 forced). They are an accidental sensitivity check at 4 games: the smaller entropy bonus bought PPO two lessons in the same three hours, the retention panel nothing.

## Gotchas

- **One seed per cell**, and the 64-game cell's criterion is one pass in three runner batches at the generalise stage (0.010 lucky passes expected).
- **The clock, not the count, capped the extension**, so the cells differ in iteration counts by design; `train_seconds` is 3.0 hours for every variant but the one that stopped on the criterion.
- **The `batch_e4` cell ran under more load** than the others (six variants on 6 workers), so its per-hour numbers are a lower bound on what 4 games would have bought alone.
