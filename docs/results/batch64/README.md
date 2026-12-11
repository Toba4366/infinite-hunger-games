# Results: cold PPO at 64 games per update, four seeds (experiment 5b, block 1)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Runs:** four folders `results/batch64_s<seed>_<stamp>` for seeds 16, 19, 20 and 21; each cell's artefacts are under [cells/](cells/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger, the retention matrix and the behaviour vector), the table is [cells_batch64.csv](cells_batch64.csv).
**Code:** git tag `exp5b-margin` (commit `ea579f6`, release 0.11.1), stamped in every `config.json`.
**Command:** block 1 of `experiments/run_experiment5b.sh`: `run_comparison.py --methods ppo --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --seed <seed> --extend-iterations 3000 --config reward.discount=0.995`, with the cold settings `episodes_per_epoch=64`, `entropy_bonus=0.001` and the retention panel on five games. The 0.11 rules: alpha spending across confirmation attempts, validation seeds that rotate every iteration, and the criterion's margin of 0.03 (7 of 30 window games, then 10 of 60 on the first attempt and more on later ones).

**Why it exists:** experiment 5's batch block found, at equal wall clock and on one seed, that cold PPO's ladder is monotone in the batch size and that 64 games per update met the criterion in 812 updates. The frontier ran every cold learner at 16 games. These four cells run the 64-game learner with the frontier's other settings at the frontier's four seeds, so the batch size can be compared with the frontier's eleven reward settings on the same footing (300 solo games per learner).
**Machine:** an 8-core Apple M1, 6 workers, 27.8 hours in all (2026-11-06 14:34 to 11-07 18:20); 3.0 to 6.1 hours per cell when the machine was free, 12.8 for the first, which shared it with other work.

## Results

| seed | criterion | lessons forced | last lesson | wins of 75 | survival (ticks) | kills a game | population win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 16 | never (17 beat-23 batches, best 12 against a bar that rose from 11 to 15) | beat 7 | beat 23 | 11 | 257 | 0.32 | 0.280 |
| 19 | never (20 beat-23 batches, best 11 against 11 to 15) | beat 1, beat 7 | beat 23 | 9 | 270 | 0.24 | 0.200 |
| 20 | **1,808** (beat 23 earned first time, 16 of 60; the runner's batches 7, 9, then 15 of 60) | beat 3 | the criterion | 5 | 294 | 0.29 | 0.240 |
| 21 | **2,836** (beat 23 forced after 27 batches; the runner's batches 6, 8, 7, then 17 of 60) | beat 23 | the criterion | 12 | 280 | 0.25 | 0.280 |

Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters in the 24-tribute field).

![Wins by seed](by_seed.png)

**Pooled over the four seeds, 37 of 300** (0.123, Wilson interval 0.091 to 0.165): p 5 x 10^-9 against chance, p 0.001 against the criterion's own null rate of 0.072, and p 0.0011 by Fisher against the imitation control's 14 of 300 on the same seeds, at the experiment-wide Bonferroni line of 0.00104 rather than under it. That is the best cold result of experiments 5 and 5b by every test, above the frontier's best setting at 16 games (no injury penalty, 25 of 300), and the closest any cold learner has come to clearing the imitation control after correction (the frontier's three survivors were at p 0.036 to 0.097 against it). Two of the four learners met the criterion, as many as the whole 88-learner frontier produced in one.

**The six-copy teams are the first not under the population chance line.** 0.28, 0.20, 0.24 and 0.28 of the population games, 75 of 300 pooled (0.25, exactly the 6-in-24 line; interval 0.202 to 0.303). Every six-copy team in experiment 5 was under the line but one, warm REINFORCE under the far-sighted reward at 0.28 (p 0.31).

**What the alpha spending did at the top.** Under the 0.11 rules the k-th confirmation batch on a lesson is judged at alpha / (k (k + 1)), so the bar on beat 23 rose with every failed attempt: 11 of 60 on the first batch, 12 on the second, 13, then 14 and 15. The seed-16 and seed-19 learners made 17 and 20 attempts with best batches of 12 and 11, each at a time when the bar stood at 13 or 14; 16 of their 37 attempts would have passed the fixed 0.10.3 bar of 8 of 60. That is the rule working as designed: a learner near 0.15 is not certified by retrying. The seed-20 learner passed beat 23 at its first batch (16 of 60) and the runner's criterion at its third (15 of 60 against 13); the seed-21 learner was forced through beat 23 by the patience and then passed the runner's fourth batch with 17 of 60 against 13, at alpha 0.0005.

**The ladder.** Every learner earned the two survival lessons and both hunting lessons; three of four earned beat 1 (seed 19 was forced through it after 36 windows and no batch). The patience fired once or twice per learner, on beat 7 twice (seeds 16 and 19, both with over 50 passed windows and no passed batch), on beat 3 once and on beat 23 once. Expected lucky batches: 0.02 per learner.

**How they play** (30 replayed games each): the four champions kill 0.21 to 0.34 a game and live 185 to 212 ticks in the replays, and two of them are a kind the 16-game cells did not produce. The seed-16 and seed-21 champions flee rather than attack when hurt (attack in 36 and 19 percent of 58 and 57 hurt combat decisions) and attack in 5 and 3 percent of 1,844 and 2,983 healthy combat decisions, against 147 to 683 for seven of the frontier's eight sampled cold champions (the potential champion had none): they stay near other tributes and rarely strike. The seed-20 champion is the frontier's kind (attack when hurt in 94 percent of 18). Three of the four die of starvation or thirst more than of weapons; the seed-16 champion dies to the bow (54 of 173).

## Cost

| seed | hours | iterations |
| --- | --- | --- |
| 16 | 12.8 (shared machine) | 3,150 |
| 19 | 6.1 | 3,150 |
| 20 | 3.0 | 1,808 (stopped on the criterion) |
| 21 | 5.9 | 2,836 (stopped on the criterion) |

About two hours per thousand iterations on a free machine, against about one for the 16-game cells of the legality block that ran the same week: four times the games per update cost about twice the wall clock, because the games of one update run in parallel on the six workers.

## Gotchas

- **Four seeds, one setting.** The comparison with the frontier's 16-game cells is across experiments 5 and 5b and therefore across the 0.10 and 0.11 rules (fixed against rotating validation seeds, a fixed against a rising confirmation bar); the tournament numbers are comparable, the ladders less so.
- **The criterion passes came late and after the patience.** The seed-21 learner was pushed through beat 23 and then passed the runner's own test; the fifth paper's reading, that a pass certifies "beats luck plus the margin" rather than mastery, holds, with 12 of 75 as what a pass looks like.
- **Two of the four champions are a new kind**, close to the field and rarely attacking; the behaviour section says so from 30 games each, and a cross-tournament against the frontier's champions would say whether that kind beats the other.
