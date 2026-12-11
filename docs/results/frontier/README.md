# Results: the frontier cells of experiment 4 over four seeds (experiment 5, block 3)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Runs:** 44 folders `results/frontier_<setting>_s<seed>_<stamp>`, eleven reward settings by the seeds 16, 19, 20 and 21; each cell's artefacts are under [cells/](cells/) (its `results.csv`, `config.json`, report, ladder chart, statistics and promotion ledger), the per-cell table is [cells_frontier.csv](cells_frontier.csv), the pooled numbers [pooled.csv](pooled.csv) and the tests [pooled_tests.csv](pooled_tests.csv).
**Code:** git tag `exp5-honest-bars-resume` (commit `d416034`, release 0.10.3 plus the launcher's resume fix), stamped in every cell's `config.json`; the last five seed-21 cells ran on the same commit with the uncommitted disk-margin fix to the launcher, no source change.
**Command:** block 3 of `experiments/run_experiment5.sh`: `run_comparison.py --methods imitation,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --extend-iterations 3000 --seed <seed> --config reward.discount=0.995 --config <the setting>`, with the cold settings `episodes_per_epoch=16`, `entropy_bonus=0.001` and the retention panel on five games for both PPO learners. The discount is 0.995 everywhere except the three discount cells of the endgame-bonus schedule.

**Why it exists:** experiment 4 found its reward results on one seed and a 1,000-iteration budget, and its own write-up named the cells to repeat at more seeds: the endgame kill bonus with survival decaying in a thin field (the first reward change under which a cold learner fought and won more), the kill weights 2 and 3, the placement and injury terms removed, the health-potential shaping, and the survival-against-victory grid's win 10 and win 20 at survival tick 0. This block reruns those eleven cells at four seeds and a 3,000-iteration extension, with imitation, cold PPO and warm PPO only (cold REINFORCE earned nothing in any experiment-4 sweep and was left out), on the 0.10.x rules: one learner per game, every promotion judged against luck and confirmed on fresh games, and the solo and the population tournament for every champion.
**Machine:** an 8-core Apple M1, 6 workers, 401 hours of wall clock in all (2026-10-06 11:21 to 10-21 05:26, then 10-26 10:20 to 10-28 09:43 for the five seed-21 cells the runner's disk check had refused), 8.4 to 11.0 hours per cell, 9.1 on average, no sleep stalls.

## What was run

Each cell trains three learners on the combat lessons (survive, survive the rules, hunt 1 passive, hunt 1 aggressive, beat 1, 3, 7, 11 and 23, then generalise): the imitation control, which does not use the lessons and is the same network for every setting of a seed, and the cold and warm PPO learners. A lesson is passed when a window of five validation iterations beats luck at one percent (22 of 30 games against one voter, 14 of 30 against three, 9 against seven, 8 against eleven, 5 against 23; the voting brain's own survival shares on the survival lessons; measured hunt and loot rates on the hunting lessons) and a batch of 60 fresh games beats it again. The 1,000-iteration patience promotes a learner that has not passed, and records the lesson as forced. The win criterion needs the whole ladder and then a passed window and a passed confirmation batch the runner plays itself at the generalise stage (a runner batch, below, as against a lesson's batch). Every run ends with the 75-game solo tournament (one champion among 23 voting tributes, seeds 50000 to 50074; a tribute wins 1 in 24 by luck) and the population tournament (six copies among 18 voters in the same 24-tribute field; a copy's team wins 6 in 24 by luck).

## Every cell

Wins are of 75 solo games; survival is the champion's mean ticks alive; kills are per game; the forced column lists the lessons the patience pushed the learner through (hunt-p and hunt-a are the two hunting lessons, b1 to b23 the opponent counts).

| setting | seed | cold PPO: wins, survival, kills, forced | warm PPO: wins, survival, kills, forced | imitation wins |
| --- | --- | --- | --- | --- |
| decay 2, endgame kill 2, discount 0.98 | 16 | 2, 172, 0.27, hunt-p b1 | 1, 188, 0.28, b1 b3 | 4 |
| decay 2, endgame kill 2, discount 0.98 | 19 | 3, 189, 0.32, hunt-p b1 | 3, 198, 0.09, b1 b3 | 2 |
| decay 2, endgame kill 2, discount 0.98 | 20 | 6, 227, 0.27, hunt-p b1 | 2, 198, 0.27, b1 b3 | 3 |
| decay 2, endgame kill 2, discount 0.98 | 21 | 2, 193, 0.29, b1 b3 | 2, 156, 0.08, b1 b3 | 5 |
| decay 2, endgame kill 2, discount 0.995 | 16 | 10, 261, 0.47, hunt-p b7 | 5, 222, 0.23, b7 | 4 |
| decay 2, endgame kill 2, discount 0.995 | 19 | 5, 232, 0.40, b7 | 8, 235, 0.40, b3 | 2 |
| decay 2, endgame kill 2, discount 0.995 | 20 | 2, 164, 0.16, survive hunt-p | 7, 228, 0.28, b3 b7 | 3 |
| decay 2, endgame kill 2, discount 0.995 | 21 | 4, 236, 0.39, hunt-p b1 | 7, 210, 0.21, none | 5 |
| decay 2, endgame kill 2, discount 0.9975 | 16 | 0, 151, 0.11, survive hunt-p b1 | 3, 191, 0.24, b1 | 4 |
| decay 2, endgame kill 2, discount 0.9975 | 19 | 4, 194, 0.31, hunt-p b1 | 4, 202, 0.47, b1 b3 | 2 |
| decay 2, endgame kill 2, discount 0.9975 | 20 | 1, 183, 0.15, hunt-p | 4, 232, 0.31, b3 b7 | 3 |
| decay 2, endgame kill 2, discount 0.9975 | 21 | 0, 145, 0.04, survive hunt-p | 4, 189, 0.21, survive | 5 |
| decay 1, endgame kill 2 | 16 | 5, 179, 0.04, hunt-p b1 | 2, 220, 0.36, none | 4 |
| decay 1, endgame kill 2 | 19 | 4, 208, 0.31, hunt-p b1 | 7, 191, 0.32, b3 | 2 |
| decay 1, endgame kill 2 | 20 | 1, 148, 0.15, survive | 6, 195, 0.35, b7 | 3 |
| decay 1, endgame kill 2 | 21 | 4, 193, 0.28, hunt-p b1 | 5, 178, 0.25, b3 | 5 |
| kill reward 2 | 16 | 4, 234, 0.43, hunt-p b1 | 7, 198, 0.37, b3 | 4 |
| kill reward 2 | 19 | 7, 241, 0.49, b3 | 4, 227, 0.36, b7 | 2 |
| kill reward 2 | 20 | 1, 167, 0.04, survive hunt-p | 4, 224, 0.41, b1 | 3 |
| kill reward 2 | 21 | 10, 223, 0.53, hunt-p (criterion at 2,578) | 2, 190, 0.25, b1 | 5 |
| kill reward 3 | 16 | 2, 186, 0.36, hunt-p b1 | 5, 245, 0.17, b23 | 4 |
| kill reward 3 | 19 | 3, 214, 0.37, b1 b3 | 3, 209, 0.40, b7 | 2 |
| kill reward 3 | 20 | 4, 199, 0.16, survive hunt-p | 9, 205, 0.53, b7 | 3 |
| kill reward 3 | 21 | 4, 228, 0.19, hunt-p b1 | 3, 204, 0.24, none | 5 |
| no placement bonus | 16 | 0, 139, 0.04, hunt-p hunt-a | 4, 184, 0.20, b1 | 4 |
| no placement bonus | 19 | 1, 206, 0.13, b3 | 8, 221, 0.29, b3 | 2 |
| no placement bonus | 20 | 5, 222, 0.28, survive | 9, 203, 0.36, b1 b3 | 3 |
| no placement bonus | 21 | 7, 248, 0.19, hunt-p b1 | 7, 199, 0.41, b3 | 5 |
| no injury penalty | 16 | 7, 199, 0.27, hunt-p b1 | 5, 215, 0.19, b3 | 4 |
| no injury penalty | 19 | 9, 237, 0.44, none | 3, 215, 0.19, b3 | 2 |
| no injury penalty | 20 | 5, 212, 0.41, survive | 3, 214, 0.16, b11 | 3 |
| no injury penalty | 21 | 4, 200, 0.13, hunt-p b1 | 7, 195, 0.20, none | 5 |
| health potential shaping | 16 | 0, 148, 0.01, survive rules hunt-p | 0, 144, 0.13, survive rules | 4 |
| health potential shaping | 19 | 0, 139, 0.01, survive rules hunt-p | 0, 150, 0.12, survive rules | 2 |
| health potential shaping | 20 | 0, 125, 0.01, survive rules hunt-p | 0, 141, 0.04, survive rules | 3 |
| health potential shaping | 21 | 0, 121, 0.04, survive rules hunt-p | 0, 157, 0.09, survive rules | 5 |
| survival tick 0, win 10 | 16 | 1, 203, 0.21, b1 | 0, 180, 0.16, b1 b3 | 4 |
| survival tick 0, win 10 | 19 | 0, 151, 0.01, hunt-p | 3, 182, 0.25, b1 b3 | 2 |
| survival tick 0, win 10 | 20 | 4, 212, 0.24, b1 | 1, 184, 0.08, b3 b7 | 3 |
| survival tick 0, win 10 | 21 | 1, 208, 0.19, b1 b3 | 4, 189, 0.11, b1 b3 | 5 |
| survival tick 0, win 20 | 16 | 6, 169, 0.12, hunt-p b1 | 3, 199, 0.17, b3 b7 | 4 |
| survival tick 0, win 20 | 19 | 4, 196, 0.17, hunt-p b1 | 2, 179, 0.17, b3 | 2 |
| survival tick 0, win 20 | 20 | 0, 133, 0.01, hunt-p | 5, 190, 0.19, none | 3 |
| survival tick 0, win 20 | 21 | 1, 142, 0.03, survive hunt-p | 2, 147, 0.15, survive rules | 5 |

![Pooled solo win rate by setting](by_setting.png)

## Pooled over the four seeds

Each learner has 300 solo games per setting. The p-value is the binomial tail against the 1-in-24 chance rate; 22 learner-and-setting pairs are tested, so the Bonferroni line is 0.0023 and the pairs under it are in bold. The imitation control won 14 of 300 in every setting (0.047, interval 0.028 to 0.077), the chance rate to the digit.

| setting | cold PPO: wins of 300, interval, p against chance | warm PPO: wins of 300, interval, p against chance | cold against warm, p | survival cold, warm | kills cold, warm |
| --- | --- | --- | --- | --- | --- |
| decay 2, endgame kill 2, discount 0.98 | 13, 0.025 to 0.073, 0.4822 | 8, 0.014 to 0.052, 0.9342 | 0.375 | 195, 185 | 0.29, 0.18 |
| decay 2, endgame kill 2, discount 0.995 | 21, 0.046 to 0.105, 0.0153 | **27**, 0.063 to 0.128, 0.0002 | 0.452 | 223, 224 | 0.36, 0.28 |
| decay 2, endgame kill 2, discount 0.9975 | 5, 0.007 to 0.038, 0.9953 | 15, 0.031 to 0.081, 0.2718 | 0.038 | 168, 204 | 0.15, 0.31 |
| decay 1, endgame kill 2 | 14, 0.028 to 0.077, 0.3710 | 20, 0.044 to 0.101, 0.0277 | 0.378 | 182, 196 | 0.20, 0.32 |
| kill reward 2 | 22, 0.049 to 0.109, 0.0080 | 17, 0.036 to 0.089, 0.1260 | 0.508 | 216, 210 | 0.37, 0.35 |
| kill reward 3 | 13, 0.025 to 0.073, 0.4822 | 20, 0.044 to 0.101, 0.0277 | 0.282 | 207, 216 | 0.27, 0.34 |
| no placement bonus | 13, 0.025 to 0.073, 0.4822 | **28**, 0.065 to 0.132, 0.0001 | 0.022 | 204, 202 | 0.16, 0.32 |
| no injury penalty | **25**, 0.057 to 0.120, 0.0009 | 18, 0.038 to 0.093, 0.0797 | 0.342 | 212, 210 | 0.31, 0.18 |
| health potential shaping | 0, 0.000 to 0.013, 1.0000 | 0, 0.000 to 0.013, 1.0000 | 1.000 | 133, 148 | 0.02, 0.10 |
| survival tick 0, win 10 | 6, 0.009 to 0.043, 0.9866 | 8, 0.014 to 0.052, 0.9342 | 0.788 | 194, 184 | 0.16, 0.15 |
| survival tick 0, win 20 | 11, 0.021 to 0.064, 0.7080 | 12, 0.023 to 0.069, 0.5977 | 1.000 | 160, 179 | 0.08, 0.17 |

**Three pairs beat chance after the correction, and no setting repeats the experiment-4 result.** Warm PPO without the placement bonus (28 of 300, interval 0.065 to 0.132), warm PPO on the endgame bonus at discount 0.995 (27) and cold PPO without the injury penalty (25) are the three; their rate is about twice chance, one win in eleven games against 23 voting tributes. Against the imitation control, which is the comparison the experiment-4 pages drew, none of them clears the correction (Fisher p 0.036, 0.051 and 0.097). The endgame bonus at 0.995 is the only setting whose two learners are both above chance (cold 21 of 300, p 0.015), The cell experiment 4 named as its strongest is the same schedule at discount 0.9975, where cold PPO won 29 of 75 on one seed and a 1,000 budget; here, at that discount, it won 0, 4, 1 and 0 on four seeds and a 3,000 budget, and 10, 5, 2 and 4 at 0.995.

**One seed is not a result.** The seed-16 cold learner of that cell, 10 of 75, looked like the experiment's standout until seeds 19 and 20 gave 5 and 2. Across the 88 PPO learners the per-cell spread at a fixed setting is as large as the spread between settings: no-damage cold PPO went 7, 9, 5, 4; no-placement warm 4, 8, 9, 7; kill 2 cold 4, 7, 1, 10. Nothing in this block would have been a finding at one seed that survives four.

**Two settings are robustly bad.** The health-potential shaping scored 0 of 600 games for its two learners and failed the two survival lessons at every seed (the patience forced survive and survive the rules for both learners in all four cells; the cold learner was forced through the first hunting lesson too). Its champions die of the arena hazard and of starvation, which the other learners learned to avoid in the first lesson. The longest discount of the schedule, 0.9975, is the worst of the three for the cold learner (5 of 300 against 21 at 0.995, p 0.002 by Fisher), and the shortest, 0.98, is level with chance for both learners; the horizon result of experiment 4, that cold PPO wants a few hundred ticks, holds at four seeds with the hump at 0.995 rather than 0.9975.

**The population tournament says every learner is worse than one voter.** Six copies among 18 voters in the 24-tribute field win 6 in 24 games by luck (0.25). The imitation control's copies won 0.18 and the PPO learners' between 0.00 and 0.19 (the pooled table in `pooled.csv`), all under the chance line (the highest, warm PPO without the injury penalty at 56 of 300, is under it at p 0.006), where the solo champion of the same network is at or above it. A champion chosen for how it plays alone among voters does not make a team that beats them.

## The ladder: how 88 learners were promoted

The promotion ledger of every cell ([`analyze_promotions.py`](../../experiments/analyze_promotions.md)) counts, per lesson, the windows that passed and owed a batch, the batches that passed, the sum over those batches of the chance that luck alone passes one, and how the lesson ended.

| lesson | learners that entered | windows that passed | batches that passed | lucky passes expected | earned | forced | still there at the cap | mean judged value at exit, bar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| survive | 88 | 4,125 | 69 | 0.00 | 69 | 19 | 0 | 0.94, 0.93 |
| survive the rules | 88 | 2,929 | 79 | 0.00 | 79 | 9 | 0 | 0.97, 0.95 |
| hunt 1 passive | 88 | 1,086 | 56 | 0.00 | 56 | 32 | 0 | 0.34, 0.47 |
| hunt 1 aggressive | 88 | 140 | 84 | 0.00 | 84 | 1 | 3 | 0.50, 0.27 |
| beat 1 | 85 | 852 | 37 | 5.74 | 37 | 35 | 13 | 0.62, 0.73 |
| beat 3 | 72 | 174 | 20 | 1.29 | 20 | 27 | 25 | 0.26, 0.47 |
| beat 7 | 47 | 115 | 8 | 0.69 | 8 | 11 | 28 | 0.13, 0.30 |
| beat 11 | 19 | 67 | 6 | 0.24 | 6 | 1 | 12 | 0.15, 0.27 |
| beat 23 | 7 | 14 | 3 | 0.05 | 3 | 1 | 3 | 0.10, 0.17 |
| generalise | 4 | 0 | 0 | 0.00 | 0 | 0 | 4 | the criterion |

![Where the patience fired](forced_by_lesson.png)

**The promotions were earned, not lucky.** Over 9,502 passed windows and 362 passed batches, luck alone would have been expected to pass 8.0 batches, and 5.7 of those sit on beat 1, where the chance rate is one half and a batch asks for 40 of 60. The survival and hunting lessons carry no luck at all: their bars are the voting brain's own level and a measured rate, and the batches on them were passed 288 times with zero expected by chance.

**The wall is beat 1 for the cold learner and beat 3 for the warm one.** The cold learner was forced through the first hunting lesson in 32 of its 44 cells, and through beat 1 in 22; the warm learner, which starts with the teacher's instincts, passed the hunting lessons every time and was forced through beat 3 in 22 cells and beat 1 in 13. Thirteen cold learners were forced through the very first survival lesson, ten of them at seeds 20 and 21. The mean judged value at exit says how far off they were: learners left beat 1 with a mean window win rate of 0.62 against a bar of 0.73, and beat 3 with 0.26 against 0.47.

**Seven learners reached beat 23 and three earned it.** The ladder narrows from 88 at the hunting lessons to 47 at beat 7, 19 at beat 11 and 7 at beat 23. Of those seven, three passed the beat-23 batch (cold PPO on kill 2 at seed 21 and on the endgame bonus at seed 21, warm PPO without the injury penalty at seed 16; 0.05 lucky passes expected over the 14 attempts), one was forced through by the patience (warm PPO on kill 3 at seed 16), and the other three were still there at the cap. Of the four at the generalise stage, one held the runner's own confirmation: cold PPO on kill 2 at seed 21, at iteration 2,578, 9 of 60 fresh games, which then won 10 of 75 in the tournament. The warm learner without the injury penalty passed three windows at generalise and failed all three runner batches with 4 of 60 each. The experiment's only frontier criterion pass is therefore one learner of 88, and its tournament rate, 0.133, is the window bar.

**What the earned ladder shows.** Cold PPO without the injury penalty at seed 19 earned every lesson through beat 11 with nothing forced (54 windows passed, 8 batches, 0.09 lucky expected), the only cold learner to do so, and then held a window win rate of 0.13 on beat 23 against the 0.17 bar for 87 iterations until the cap. It won 9 of 75. The best learners of this block sit just under the last bar, which places the bar at the edge of what 3,150 iterations reach, not far past it.

## How the champions play

The behaviour vector (30 replayed games per champion) was taken for the four endgame-bonus cells at 0.995, the kill-2 cell at seed 21, the no-damage cell at seed 19, the no-placement cell at seed 20 and the potential cell at seed 16 (under each cell's `behaviour/`). The cold PPO champions of the 0.995 cells kill 0.24 to 0.63 a game against the imitation teacher's 0.64 to 0.76, attack in 0.5 percent of their decisions with most of the field alive and 1.2 to 3.7 percent in the final few, and when hurt in combat attack rather than flee in 86 to 100 percent of those decisions (32 to 65 decisions each), where the imitation champion flees (attack share 4 to 6 percent of 407 to 533 hurt decisions). Two of the four die to the bow more than to anything else (40 and 51 of about 175 deaths; the seed-20 and seed-21 champions die in fistfights, 69 and 48), where the imitation champion dies in fistfights (62 to 82). The potential champion at seed 16 made no combat decision in 30 games and died of the arena hazard 29 times and of starvation 32, the first-lesson deaths the other learners stopped having.

## Retention

After every promotion each PPO learner replayed five games on every lesson it had passed so far, the one it had just passed included ([`training/retention.py`](../../training/retention.md)), and judged each on the lesson's own metric against the lesson's bar: survival share against 0.93 and 0.95, hunt rate against 0.44 and 0.25, win rate against 0.5 for the beat lessons (the lesson's rate, not the 30-game significance count the window uses). [`analyze_retention.py`](../../experiments/analyze_retention.md) turns the rows into one matrix per learner; the tables, the heatmaps and a `<learner>_values.csv` and `<learner>_forgotten.csv` per learner sit under each cell's `retention/`, and every number here was computed from those CSVs. The table counts, per lesson, the checkpoints at which it was measured and the checkpoints at which it sat below its bar.

| lesson | cold: below bar / measured | warm: below bar / measured | pooled share |
| --- | --- | --- | --- |
| survive | 127 / 228 (0.56) | 156 / 270 (0.58) | 0.57 |
| survive the rules | 96 / 184 (0.52) | 137 / 226 (0.61) | 0.57 |
| hunt 1 passive | 103 / 140 (0.74) | 109 / 182 (0.60) | 0.66 |
| hunt 1 aggressive | 28 / 96 (0.29) | 35 / 138 (0.25) | 0.27 |
| beat 1 | 15 / 55 (0.27) | 18 / 94 (0.19) | 0.22 |
| beat 3 | 7 / 22 (0.32) | 28 / 55 (0.51) | 0.45 |
| beat 7 | 8 / 10 (0.80) | 17 / 20 (0.85) | 0.83 |
| beat 11 | 5 / 5 (1.00) | 5 / 6 (0.83) | 0.91 |
| beat 23 | 2 / 2 (1.00) | 2 / 2 (1.00) | 1.00 |

**Most checkpoints have a lesson below its bar, cold and warm alike.** The 88 learners made 498 promotions (228 cold, 270 warm); at 343 of them, 0.69, at least one passed lesson was below its bar, and the share is 0.69 for both learners and 0.59 to 0.73 across the eleven settings. Every one of the 88 learners has at least one such checkpoint. Counting only lessons passed earlier than the one just promoted from, 702 of 1,237 cells are below the bar, 0.56 cold and 0.57 warm. The lessons that slip most are the two survival lessons and the first hunting lesson: hunt 1 passive is below 0.44 at two of every three checkpoints after it was passed, and at 63 of its 212 slips the learner hunted in none of the five games. The second hunting lesson and beat 1 hold at about three checkpoints in four; the beat-7 and later rows are near 1.0 but rest on 4 to 30 measurements by the few learners that reached them.

**Half the slips are one game short, and half of the rest come back.** The panel is five games, so a hunting lesson is judged at 0, 0.2, 0.4 or more and a win lesson the same; 498 of the 898 cells below a bar are one game short of it (a hunt-passive or beat lesson at 2 of 5, hunt-aggressive at 1 of 5, survival between 0.80 and 0.92), which a five-game panel cannot tell from a pass. Of the 629 slips that had a later checkpoint to recover at, 345 (0.55) were above the bar again at some later promotion and 284 never were; cold recovers 140 of 265 (0.53) and warm 205 of 364 (0.56). The other 269 slips were at the learner's final promotion, with nothing after them to show.

**What the matrices say.** A learner on the beat lessons still survives and still hunts at about the level it was promoted at, with a five-game panel's noise on top, and the hunting rate of the cold learner in particular sits at the bar rather than above it. The heatmap below is the one learner that passed the criterion, cold PPO on kill 2 at seed 21 ([its table](cells/frontier_kill_k2_s21/retention/retention.md)): hunt 1 passive at 0.4 from iteration 1,505 to 2,393 and 0.8 at the last two checkpoints, survive at 0.53 and 0.65 at two of nine checkpoints, and the beat-3, beat-11 and beat-23 rows below 0.5 at the end, where the learner was promoted by the batch, not the panel. The retention panel does not show a learner that forgot how to survive while it learned to fight; it shows one that was never far above the first bars.

![Retention of cold PPO on kill 2 at seed 21](cells/frontier_kill_k2_s21/retention/ppo_cold.png)

## A fifth seed for two settings (experiment 5b, block 3)

The two settings that beat chance for one learner after the correction were run at seed 22 on the 0.11 rules (git tag `exp5b-margin`, commit `ea579f6`; block 3 of `experiments/run_experiment5b.sh`; 10.1 and 18.0 hours, 2026-11-08 20:17 to 11-10 00:21; cells under [cells/](cells/), table [cells_frontier_s22.csv](cells_frontier_s22.csv)). The imitation control won 3 of 75 at seed 22.

| setting | cold PPO: wins, survival, kills, forced | warm PPO: wins, survival, kills, forced | five seeds pooled, 375 games: cold | warm |
| --- | --- | --- | --- | --- |
| no placement bonus | 6, 216, 0.21, hunt-p | 5, 213, 0.21, b3 | 19 (0.051, p 0.22) | **33** (0.088, interval 0.063 to 0.121, p 0.00006) |
| no injury penalty | 1, 163, 0.03, hunt-p b1 | 2, 195, 0.15, b1 b3 | 26 (0.069, interval 0.048 to 0.100, p 0.009) | 20 (0.053, p 0.16) |

Warm PPO without the placement bonus stays under the Bonferroni line at five seeds; cold PPO without the injury penalty does not (p 0.009 against the line of 0.0023), so of the frontier's three survivors one has been repeated and held and one has been repeated and dropped out. The fifth seed ran under the 0.11 rules (alpha spending, rotating validation seeds, the margin on the top lesson), so its ladders are not pooled with the four-seed ladders above; the tournament counts are.

## Cost

| family | cells | hours | per cell |
| --- | --- | --- | --- |
| endgame bonus, three discounts | 12 | 107.8 | 9.0 |
| decay 1, kill 2 | 4 | 36.2 | 9.0 |
| kill 2 and 3 | 8 | 74.2 | 9.3 |
| no placement, no damage | 8 | 73.1 | 9.1 |
| potential | 4 | 38.6 | 9.6 |
| survival 0 by win 10 and 20 | 8 | 71.5 | 8.9 |

Every cell ran to its cap but one (kill 2 at seed 21, which stopped on the criterion at 2,578), so the cost is flat: about 9 hours for three learners through 3,150 iterations, the two PPO learners 3.0 to 3.4 hours of training each and the imitation control 2.0, with the two tournaments and the confirmation batches making up the rest.

## Gotchas

- **The comparison that matters is against the control, and it does not clear the correction.** The three bold pairs beat the 1-in-24 chance rate; against the imitation champion of the same seed they are at p 0.036 to 0.097 on 300 games each. A fifth seed per setting would settle the no-placement and endgame-bonus cells either way.
- **The settings were chosen on seed 0 and are tested on seeds 16 to 21.** The experiment-4 numbers they were picked for do not enter these tests, so there is no selection effect in the pooled p-values; there is one in the choice of which eleven cells were run.
- **Twenty-two tests, and more in the paper.** The Bonferroni line counts this block's pairs only. The paper's correction counts every learner it tests across the experiment.
- **The retention panel is five games.** A hunt or win lesson is judged in steps of 0.2, so one game decides whether a cell is below its bar; the Retention section counts the one-game-short cells separately for that reason, and a slip at the final checkpoint has nothing after it to show a recovery.
- **The five seed-21 cells after kill 3 ran a week later** than the rest, after the runner's 30 GB disk margin refused them with 28.7 GB free. Same commit, same seeds, same settings; the launcher now takes `MIN_FREE_GB`.
