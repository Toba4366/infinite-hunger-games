# Results: cold PPO against a field of block-program archetypes (experiment 5, block 5)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Runs:** `results/archetype_brawler_20261028_162135` and `results/archetype_coward_20261028_193555`; each run's artefacts are under [cells/](cells/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger and the behaviour vector), the table is [cells_archetypes.csv](cells_archetypes.csv), the coward champion's game is under [gifs/](gifs/index.md).
**Code:** commit `d416034` (tag `exp5-honest-bars-resume`) with the launcher's uncommitted disk-margin fix, no source change; stamped in both `config.json`.
**Command:** block 5 of `experiments/run_experiment5.sh`: `run_comparison.py --methods ppo --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --seed 16 --extend-iterations 3000 --config reward.discount=0.995 --config brain_name=blocks --config block_program=<brawler or coward>`; cold PPO only, the cold settings and the retention panel as in [the baseline](../baseline_lessons/README.md). The opponents on every lesson and in both tournaments run the named preset of the block editor instead of the voting brain.

**Why it exists:** the video's developers build their bots by snapping blocks together, and 0.10.0 gave this project the same editor and three presets written as the voting brain's instincts: the survivor, the brawler (the survivor that fights: it attacks anyone in sight while healthy and at least as armed as they are dangerous, finishes the wounded, hunts for a weapon toward the centre, and flees only when badly hurt) and the coward (the survivor that runs harder: it flees from anyone close above every need, and at all costs when hurt). The question is whether what cold PPO learns depends on who it learns against: a field that charges, or a field that runs.

![The brawler's rules](brawler.png)

![The coward's rules](coward.png)

**Machine:** an 8-core Apple M1, 6 workers, 3.2 and 3.1 hours (2026-10-28 16:21 to 22:41).

## Results

| field | criterion | lessons earned, forced, last lesson | wins of 75 | survival (ticks) | kills a game | population win rate, survival |
| --- | --- | --- | --- | --- | --- | --- |
| brawlers | never | survive and the rules earned; both hunting lessons forced; beat 1 | 0 | 155 | 0.01 | 0.000, 150 |
| cowards | **2,762** (one runner batch, 11 of 60) | eight earned, hunt 1 passive forced; the criterion | **12** | 233 | 0.35 | 0.080, 163 |

The tournaments are against the same archetype field, so chance is still 3 of 75 for the solo champion and 0.25 for six copies, and the counts compare with each other and not with the voter cells.

**Against cowards, cold PPO met the criterion; against brawlers it never reached the field.** The coward cell is the fastest criterion pass of the experiment's cold learners after the 64-game batch cell: eight promotions earned (85 windows passed, 8 batches, 0.05 lucky expected), the first hunting lesson forced, then beat 7, beat 11 and beat 23 each passed within 5 to 13 iterations of being entered, and the runner's batch passed at the first attempt with 11 of 60, at iteration 2,762. Its champion won 12 of 75 (0.160, interval 0.094 to 0.259; p 0.00006 against chance) with 0.35 kills a game. The brawler cell's learner passed the two survival lessons, was forced through both hunting lessons without ever meeting the hunt-rate bar (its window value at exit on the passive lesson was 0.00 against the 0.47 bar), and spent its last 595 iterations on beat 1 with a window win rate of 0.63 against the 0.73 bar, six windows passed and none of their batches. It won nothing and killed 0.01 a game.

**A field that runs is a field that can be hunted; a field that charges kills the learner before it can learn to hunt.** The hunting lessons are judged on a hunt rate, how often the learner closes on and kills its one opponent in a small arena. A coward flees, and a learner that has learned to walk toward it catches it; a brawler closes first, and the brawler cell's learner lived 155 ticks a game in the tournament, dying in fistfights 53 times, of thirst 41, of the arena hazard 25 and of hunger 23 in its 180 replayed deaths; the hazard and hunger deaths are the first-lesson deaths the other learners stopped having. The coward champion dies to the bow (26) and in fistfights (43) and of thirst (48), like the frontier's cold champions among voters.

**The coward champion fights like the voter cells' champions.** In 30 replayed games it attacked rather than fled when hurt in 100 percent of 3 decisions and 82 percent of 93 healthy ones, attacked in 1.1 percent of its final-few decisions and in none with the field full, and killed 0.21 a game ([cells/archetype_coward/behaviour/behaviour.md](cells/archetype_coward/behaviour/behaviour.md)). The one game in [gifs/](gifs/index.md) shows it living 367 ticks and not winning.

## Gotchas

- **Both learners stayed below the hunting bars after passing them.** In the retention panels (five games per passed lesson after each promotion, under each cell's `retention/`) the two hunting lessons were below their bars at every one of the 16 checkpoints that measured them, and the beat lessons at 2 of 15, where the frontier's learners held the second hunting lesson at three checkpoints in four.
- **One seed, one method, and a field no other page uses.** The two cells say that the field's temperament changes what the ladder can teach; they do not say how the coward champion would do among voters, which the next experiment's cross-tournament should.
- **The presets are the voting brain's instincts re-weighted**, not learned policies, so a "brawler" is as strong as the voting brain plus its willingness to fight. The 0.10.0 measurements of the presets against the voting brain are in the [changelog](../../../CHANGELOG.md), and their rule diagrams under [block_presets](../block_presets/).
