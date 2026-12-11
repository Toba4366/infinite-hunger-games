# Bars that luck cannot pass: experiment 5 on the frontier cells at four seeds, the batch-size trade, and what a criterion pass is worth

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

*Experiment of 2026-10-02 to 2026-10-28. Fifty-six runs produced by `experiments/run_experiment5.sh` (started 2026-10-02 21:12; resumed 2026-10-05 after its batch block was found to run six variants per cell; `EXPERIMENT5 DONE` 2026-10-21 05:26 with its last nine cells refused by the runner's disk check; resumed 2026-10-26 10:20 with the margin lowered and done 2026-10-28 22:41), on the code tagged `exp5-honest-bars` (release 0.10.3, commit `b7f8b1c`) for the baseline, `f24fbe2` for the experiment-3 reruns and the first batch cell (one analysis script added, no source change), and `exp5-honest-bars-resume` (commit `d416034`, the launcher's batch fix) for everything after. Every number in this paper is in the run pages ([frontier](README.md), [baseline_lessons](../baseline_lessons/README.md), [rewards2](../rewards2/README.md), [batch_size](../batch_size/README.md), [legal_mask](../legal_mask/README.md), [archetypes](../archetypes/README.md)) and their cell folders.*

## Abstract

The fourth paper named the reward cells worth repeating and the rules its own write-up lacked: a promotion that must beat luck and be confirmed on fresh games, one learner per game instead of six copies, non-win bars at the opponent's own level, and the population tournament next to the solo one. Release 0.10 built those rules, and this experiment runs the fourth paper's frontier under them: eleven reward settings by four seeds with imitation, cold PPO and warm PPO (44 cells), the default cell once, the third paper's two reward blocks rerun on the corrected lessons, the batch-size trade at equal wall clock, the legality mask, and cold PPO against two block-program archetype fields; 56 runs, 118 curriculum learners, 500 hours. Under bars that luck cannot pass, four learners of 118 met the win criterion, and their tournament rates were 6, 8, 10 and 12 of 75 against a chance rate of 3: a criterion pass certifies a learner that beats luck, not one with a reliable edge over the voting tribute. The promotions were earned: over 9,502 passed windows and 362 passed confirmation batches, luck alone would have passed 8, and the promotion ledger locates the wall at beat 1 for the cold learner and beat 3 for the warm one. Pooled over four seeds, three of 22 setting-and-learner pairs beat chance after correction (warm PPO without the placement bonus, 28 of 300; warm PPO on the endgame kill bonus at discount 0.995, 27; cold PPO without the injury penalty, 25) and none beats the imitation control after it; the fourth paper's standout, cold PPO on the endgame bonus at discount 0.9975, won 29 of 75 on one seed there and 0, 4, 1 and 0 on four seeds here (10, 5, 2 and 4 at 0.995). Health-potential shaping scored 0 of 600 and failed the survival lessons at every seed. At equal wall clock the bigger batch wins monotonically for cold PPO, and 64 games per update met the criterion in 812 updates and 1.4 hours where 4 games was forced through both hunting lessons and stopped on beat 1. The legality mask took cold PPO up the whole ladder on one seed (11 of 75 against 2 without). A field of cowards let cold PPO meet the criterion; a field of brawlers never let it hunt. No learner's six copies beat the voting brain in the population tournament. We conclude that the honest bars work as designed, that the design now measures how far from the voting brain the learners still are rather than whether they got lucky, and that the next experiment should replace the pass-or-fail criterion with an effect-size one and test the champions against each other.

## 1. Introduction

### 1.1 Background

The simulator, the voting-brain opponent, the five methods and the lesson curriculum are described in the first two papers [P1, P2]; the reward-engineering programme and the combat lessons in the third [P3]; the corrected hunting lessons, growth, the horizon and the reward sweeps in the fourth [P4]. The fourth paper's conclusion listed what the next experiment should do: repeat the cells that mattered at more seeds and a larger budget, rerun the third experiment's reward blocks without the lesson confound, measure the batch-size trade at equal wall clock, and turn the legality mask on. Its release section listed what the record lacked, and the copy-count brief [C] argued for a change to the design itself: the learner should be one tribute among the voting brain's copies, not six copies of itself, because a six-copy fitness punishes the champion's skill. A reviewer's note on the fourth paper argued for another: a promotion should be a statistical test, because a point bar on a five-iteration window is passed by luck often enough that the ladder's record cannot be read.

### 1.2 What changed since the fourth paper

Release 0.10 made four changes to the rules every run plays under, all of them before this experiment was launched and none of them during it.

**One learner per game.** The lessons and the validation games field one learner among the voting brain's copies (the hunting lessons one learner against one opponent on a small arena). The copy count is now a setting, not the design.

**Promotions that beat luck and are confirmed.** A lesson's window must contain more validation wins than luck would produce at a one-percent level, given the roster (for one learner among 24 the chance rate is 1 in 24; a window of 30 games needs 5 wins against 23 voters, 8 against 11, 9 against 7, 14 against 3, 22 against 1), and a passed window owes a confirmation batch of 60 games on fresh seeds that must beat luck again (8 of 60 against 23 voters, 40 of 60 against one). A learner the 1,000-iteration patience promotes without a pass is recorded as forced. The survival lessons' bars are the voting brain's own survival shares on the same lesson (0.93 and 0.95), and the hunting and loot lessons are judged on measured rates against measured chance rates (a random tribute hunts 3 percent of its opponents and loots 42 percent of the time). The win criterion is the same test at the top of the ladder: a passed window at the generalise stage, then a 60-game confirmation batch the runner plays itself on seeds no lesson used (a runner batch, below, as against a lesson's batch).

**The promotion ledger.** `experiments/analyze_promotions.py` reads a run back and reports, per lesson and learner, when the first window passed, how many windows passed, how many batches passed, the sum over those batches of the probability that luck alone passes one, how the lesson ended, and the learner's judged value at exit against the bar. The repeated-testing wrinkle the reviewer's note raised is a stated number rather than a hidden one.

**Both tournaments.** Every run ends with the 75-game solo tournament (the champion among 23 voters, seeds 50000 to 50074; chance 1 in 24) and the 75-game population tournament (six copies among 18 voters in the same 24-tribute field; chance 6 in 24).

A fifth change was to the record: the lesson name, the judged value and its bar, kills and the copy kills on every progress line and learning row; an uncapped event log; the retention panel replaying every earlier lesson after each promotion.

### 1.3 Research questions and hypotheses

1. **Does the fourth paper's frontier replicate at four seeds under the honest bars?** H1: the endgame kill bonus with decaying survival at discount 0.995 pools above chance and above the imitation control for cold PPO.
2. **Are promotions under the new bars learning rather than luck?** H2: the expected number of lucky confirmations across the experiment is below one per hundred passed batches, and the patience-forced exits sit on identifiable lessons.
3. **Is a criterion pass a tournament edge?** H3: a learner that meets the criterion wins more than chance and more than the control in the tournament.
4. **What does a batch size buy per hour?** H4: at equal wall clock the larger batch reaches more lessons for cold PPO; cold REINFORCE does not benefit.
5. **Do the third paper's reward findings survive the corrected lessons?** H5: the dense approach term raises survival and lowers fighting for every learner, as in [P3].
6. **Does the legality mask help a cold start?** H6: it does, by removing wasted probability on illegal actions.
7. **Does the field's temperament change what is learned?** H7: a field that flees is easier to hunt and a field that charges harder, and the champion's kind follows the field.

## 2. Materials and methods

### 2.1 The simulator, the learner and the methods

As in [P4] section 2.1: the 60 by 60 Perlin arena, 24 tributes in 12 districts, the voting brain as the opponent and the teacher, the 50-value perception, the 16-item action menu, a (64, 32) network, imitation, REINFORCE and PPO with their 0.9.0 settings, and the cold settings 16 games per update, entropy bonus 0.001 and REINFORCE's learning rate 3e-3 everywhere but the batch block. The discount is 0.995 everywhere but the three discount cells.

### 2.2 The lessons and the bars

The combat lessons (survive, survive the rules, hunt 1 passive, hunt 1 aggressive, beat 1, 3, 7, 11 and 23, then generalise) for every block but the legality pair, which uses the full lessons with the recover lesson. Section 1.2 gives the bars. The patience is 1,000 iterations per lesson.

### 2.3 The blocks

| block | runs | what varies |
| --- | --- | --- |
| 0 baseline_lessons | imitation, cold and warm REINFORCE and PPO, seed 16 | the control under the 0.10 rules |
| 1 rewards2 | the same five learners, seed 16 | the third paper's far-sighted reward (discount 0.995, win 10) and the same with the approach term 0.5 |
| 2 batch_size | cold REINFORCE and PPO at 4, 8, 16, 32 and 64 games per update, seed 16, three hours of extension each | the batch size at equal wall clock |
| 3 frontier | imitation, cold and warm PPO; eleven settings by seeds 16, 19, 20, 21 | the endgame kill bonus with decay 2 at discounts 0.98, 0.995 and 0.9975; decay 1 with the bonus; kill reward 2 and 3; no placement bonus; no injury penalty; health-potential shaping; survival tick 0 with win 10 and 20 |
| 4 legal_mask | cold PPO on the full lessons, seed 16 | the legality mask on and off |
| 5 archetypes | cold PPO, seed 16 | a field of brawler or coward block programs instead of voters |

Every run but the batch block trains 150 iterations and then up to 3,000 more, stopping on the criterion; the batch block trains ten iterations and then until three hours of training have passed. Every run ends with both tournaments on seeds 50000 to 50074, and every champion of the baseline, the shaped rerun, the 64-game cell, the legality pair, the archetypes and eight frontier cells was replayed on 30 of those games for the behaviour vector.

### 2.4 Criterion, tournament, statistics and behaviour

The criterion and the bars are section 1.2's. The tournament gives Wilson intervals and two-sided Fisher exact tests, as in [P3] section 2.4; a learner's count against the chance rate is a binomial tail. The frontier pools each setting's four seeds (300 games per learner) and corrects the 22 setting-and-learner pairs by Bonferroni (line 0.0023); the experiment-wide correction counts those 22 and the 26 single-seed curriculum learners of the other blocks (line 0.00104). The behaviour vector is [P3]'s: attack and flee shares by field size, attack against flee when hurt and when healthy with decision counts, first attack, distance kept, draw rate, placement and deaths by cause. The promotion ledger is section 1.2's.

### 2.5 Procedure, hardware and how the run went

An 8-core Apple M1 with 6 workers, 500 hours of compute in 27 days, nothing else on the machine but the dashboard's tutorial screenshots, which starved and were deferred. Three things went wrong with the launcher and none with the runs. The batch block's first cell passed the cold settings through `--set`, which sweeps each named setting as its own variant, so `batch_e4` ran six variants for 18 hours; the block was stopped, the launcher fixed and resumed at the second cell (tag `exp5-honest-bars-resume`). The runner's disk check, a 30 GB margin sized for the fourth experiment's GIF-heavy runs, refused the last nine cells with 28.7 GB free on 2026-10-21, and the launcher printed its done marker; the launcher now takes `MIN_FREE_GB` and skips any cell whose results exist, and the nine cells ran a week later on the same commit. Each frontier cell took 8.4 to 11.0 hours; every cell ran to its cap, or its clock in the batch block, but the four that stopped on the criterion.

## 3. Results

### 3.1 Data preparation

Every run folder holds `results.csv`, the learning rows, the report, the statistics (`analyze_comparison.py`), the promotion ledger (`analyze_promotions.py`) and, where taken, the behaviour vector. The imitation control is the same network for every cell of a seed (it does not see the reward or the lessons), and it reproduced its tournament to the game across the eleven settings of each seed: 4, 2, 3 and 5 of 75 at seeds 16, 19, 20 and 21. The runs are deterministic from their seed.

### 3.2 The frontier at four seeds (question 1)

Of the 88 PPO learners, one met the criterion: cold PPO with kill reward 2 at seed 21, at iteration 2,578, which won 10 of 75. Pooled over the four seeds, 300 solo games per learner and setting, three of the 22 pairs beat the 1-in-24 chance rate after the Bonferroni correction: warm PPO without the placement bonus (28 of 300, 0.093, interval 0.065 to 0.132, p 0.00007), warm PPO on the endgame bonus at discount 0.995 (27, p 0.00017) and cold PPO without the injury penalty (25, p 0.0009). Against the imitation control of the same seeds (14 of 300 in every setting, 0.047, the chance rate to the digit) they are at Fisher p 0.036, 0.051 and 0.097, none under the correction. The endgame bonus at 0.995 is the one setting whose two learners are both above chance (cold 21 of 300, p 0.015); its cold learner won 10, 5, 2 and 4 here. The fourth paper's standout was this schedule at discount 0.9975, where cold PPO won 29 of 75 on seed 0 at a 1,000 budget; at that discount here it won 0, 4, 1 and 0. The spread within a setting is as large as the spread between settings (no-damage cold PPO 7, 9, 5, 4; kill 2 cold PPO 4, 7, 1, 10), and a fifth of the cells would have been reported as a finding at one seed.

Two settings are robustly bad. The health-potential shaping scored 0 of 600 for its two learners and failed the two survival lessons at every seed; its champions die of the arena hazard and of starvation. The longest discount, 0.9975, is the worst of the three for the cold learner (5 of 300 against 21 at 0.995, p 0.002), so the horizon hump of [P4] holds at four seeds with its peak at 0.995, not 0.9975. H1 is half supported: the cell is above chance for both learners, and not above the control.

### 3.3 The ladder under honest bars (question 2)

![Where the patience fired](forced_by_lesson.png)

The 88 frontier learners passed 9,502 windows and 362 confirmation batches, and luck alone would have passed 8.0 of those batches, 5.7 of them on beat 1, where a batch asks for 40 of 60 at a chance rate of one half. The survival and hunting lessons, whose bars are the opponent's own level and a measured rate, carry no luck: 288 batches passed with zero expected. H2 is supported, at 2.2 lucky batches per hundred rather than one.

The patience fired where the ledger can name. The cold learner was forced through the first hunting lesson in 32 of its 44 cells and through beat 1 in 22; thirteen cold learners were forced through the very first survival lesson, ten of them at seeds 20 and 21. The warm learner, which starts with the teacher's instincts, passed the hunting lessons every time and was forced through beat 3 in 22 cells and beat 1 in 13. Learners left beat 1 with a mean window win rate of 0.62 against the 0.73 bar and beat 3 with 0.26 against 0.47. Seven learners reached beat 23, three earned it (0.05 lucky passes expected over 14 attempts), and one of the four at the generalise stage held the runner's own batch. Across the whole experiment, 118 curriculum learners passed 11,118 windows and 459 batches with 9.5 lucky passes expected.

### 3.4 What a criterion pass is worth (question 3)

Four learners of 118 met the criterion: warm REINFORCE under the shaped reward at iteration 2,022 (on its eleventh runner batch), cold PPO at 64 games per update at 812 (on its third), cold PPO with kill reward 2 at seed 21 at 2,578 (on its first) and cold PPO against cowards at 2,762 (on its first). Their solo tournaments were 6, 8, 10 and 12 of 75 (0.08 to 0.16), three of them above chance on their own (8, 10 and 12 of 75: p 0.013, 0.0011 and 0.00006) and none of the three among voters above the control after correction. Their six copies won 0.17, 0.17, 0.19 and 0.08 of the population games against a chance line of 0.25. A criterion pass at a one-percent level with 60 confirmation games is a statement that the learner beats luck; the learners that pass it win about one game in nine against 23 voting tributes, which the voting brain's own copy also does. H3 is not supported.

### 3.5 The batch size at equal wall clock (question 4)

For cold PPO the ladder is monotone in the batch: with three hours each, 4 games per update was forced through both hunting lessons and ended on beat 1 (3,911 updates); 8 games was forced through hunt 1 passive and beat 1 and 16 games through beat 1 alone, and both ended on beat 3; 32 games earned seven lessons and was on beat 11 at the clock (2,315 updates); 64 games earned every lesson by merit and met the criterion in 812 updates and 1.47 hours. The tournament follows: 0, 2, 1, 6 and 8 of 75. Each halving of the batch bought updates and lost lessons. Cold REINFORCE earned nothing at any size; it was forced through the two survival lessons in every cell, through the first hunting lesson at 4, 8 and 16 games as well, and won no game. H4 is supported.

### 3.6 The third paper's rewards on the corrected lessons (question 5)

Under the far-sighted reward alone, warm REINFORCE was forced through beat 23, failed two runner batches and won 7 of 75; its six copies won 0.280 of the population games, the experiment's highest population rate and the only one above the 0.25 chance line (21 of 75, p 0.31). Under the reward with the approach term it earned every lesson, met the criterion at 2,022 and won 6. Warm PPO, the third paper's winner under the term with 15 of 75 without attacking, was forced through the first survival lesson and the first hunting lesson under it here and won nothing; the term's beneficiary, warm REINFORCE, kills 0.60 a game, near its teacher's 0.71. The cold learners did not reach the field under either reward. H5 is not supported on these lessons and this copy count; the two cells differ from [P3]'s in the lessons, the copy count and the bars, so the comparison is reported as a direction.

### 3.7 The legality mask (question 6)

With the mask, cold PPO on the full lessons earned seven promotions, passed its beat-23 batch, and failed three runner batches at the generalise stage with 5, 7 and 6 of 60 against the 8 needed; without it, the same learner on the same seed stopped on beat 3. The tournament was 11 of 75 against 2 (0.147, interval 0.084 to 0.244; Fisher p 0.017; the 11 is at p 0.0003 against chance and under the experiment-wide correction). The two champions play the same way: both attack when hurt in every one of their 26 and 33 hurt combat decisions, they kill 0.49 and 0.37 a game in the replays. H6 is supported in direction on one seed.

### 3.8 The field's temperament (question 7)

Against 23 coward block programs, cold PPO earned eight promotions, passed beat 7, beat 11 and beat 23 within 5 to 13 iterations of entering each, met the criterion at 2,762 on its first runner batch, and won 12 of 75 (0.160, p 0.00006 against chance, under the experiment-wide correction) with 0.35 kills a game. Against 23 brawlers it passed the two survival lessons, never met the hunt-rate bar (window value 0.00 at exit against 0.47), was forced through both hunting lessons, and ended on beat 1 with 0 of 75, living 155 ticks and dying in fistfights, of thirst, of the arena hazard and of hunger (53, 41, 25 and 23 of 180), the last two being deaths the other learners stopped having. A field that runs can be hunted; a field that charges ends the learner's games before the part where hunting is learned. H7 is supported.

### 3.9 How the champions play

The cold PPO champions among voters are one kind of tribute at every setting that produced one: they attack in about half a percent of their decisions with most of the field alive and in 1 to 4 percent in the final few, attack rather than flee when hurt in 86 to 100 percent of those decisions (32 to 67 decisions each across the eight sampled frontier champions, where the imitation champion flees in 94 to 96 percent of 407 to 533), kill 0.24 to 0.63 a game in the replays against the teacher's 0.64 to 0.76, and die to the bow (40 and 51 of about 175 deaths for two of the four endgame-bonus champions; the other two in fistfights, 69 and 48) where the teacher dies in fistfights (62 to 82). The 64-game champion and the coward-field champion have the same shape. The potential champion made no combat decision in 30 games. The fourth paper's hider, cold PPO with 0.04 kills a game and a 311-tick life, does not appear in this experiment: under one learner per game and the hunt-rate lessons every cold PPO that reached the field fights late and dies to archers.

### 3.10 The population tournament

Six copies of no champion beat the voting brain. The imitation control's copies won 0.13 to 0.21 of the population games by seed and the frontier's PPO learners between 0.00 and 0.19 (pooled by setting), all under the 6-in-24 chance line of 0.25; the one rate above it, warm REINFORCE under the far-sighted reward at 0.28 (21 of 75, p 0.31), is not significant. A solo champion at twice the solo chance rate makes a team under the team chance rate.

### 3.11 Cost

| block | runs | wall clock |
| --- | --- | --- |
| baseline | 1 | 15.4 hours |
| rewards2 | 2 | 29.6 hours |
| batch_size | 5 | 40.6 hours (18.1 of them the six-variant first cell) |
| frontier | 44 | 401 hours, 9.1 per cell |
| legal_mask | 2 | 6.6 hours |
| archetypes | 2 | 6.3 hours |

Five hundred hours in 27 calendar days, 21 of them computing. A frontier cell is three learners through 3,150 iterations with the confirmation batches and the two tournaments; the imitation control is a fifth of it.

### 3.12 Retention

The 88 frontier PPO learners replayed five games on every passed lesson after each of their 498 promotions, and at 343 of those checkpoints (0.69, the same share for the 228 cold and the 270 warm) at least one passed lesson was below its bar; counting only the lessons passed before the one just left, 702 of 1,237 cells were below, 0.56 cold and 0.57 warm. The two survival lessons were below their bars at 0.57 of their checkpoints and the first hunting lesson at 0.66 (63 of its 212 slips with no hunt in five games), while the second hunting lesson and beat 1 held at 0.73 and 0.78. Of the 898 cells below a bar, 498 were one game short of it, which five games cannot tell from a pass, and of the 629 with a later checkpoint 345 (0.55; cold 0.53, warm 0.56) were above the bar again later. The matrices show learners that stayed at the level of the first bars rather than ones that lost a skill as they climbed; the tables, heatmaps and per-learner CSVs are under each cell's `retention/` and the counts in the run page's Retention section ([README.md](README.md)).

## 4. Discussion

### 4.1 Interpretation against the hypotheses

The honest bars did what they were built to do, and what they revealed is uncomfortable. Under the fourth paper's rules, 219 variants produced 100 criterion passes and tournament rates up to 0.39; under these rules, 118 learners produced four, with rates up to 0.16. The difference is not that the learners got worse; the baseline cell's cold PPO and the frontier's champions fight more than the fourth paper's hider did. The difference is that the earlier bars could be passed by luck and the earlier tournaments were played by six copies that could win by crowding the field, and the fourth paper's standout, 29 of 75 on one seed, was in the part of the distribution that four seeds flatten to 0, 4, 1 and 0.

The ledger answers the second brief's objection in numbers. Eight lucky batches in 362 is a design that works; 5.7 of those eight on beat 1 says where a stricter batch would go (a 60-game batch against one voter at a one-percent level asks for 40 wins, which is 0.67, and a learner at 0.62 passes one batch in four); and the forced exits, named per lesson, say what the learners could not do: the cold learner cannot reliably hunt one opponent in a small arena, and cannot beat one voter 22 times in 30; the warm learner can, and cannot beat three 14 times in 30. Those are the two lessons the next curriculum should spend its budget on, and the lessons after them were, in this experiment, mostly passed in a handful of iterations once reached.

The third question's answer reframes the project's criterion. A pass certifies a learner that beats luck, and the learners that beat luck win one game in nine where the teacher wins one in twenty-one; both are far from the one in two the project's original `--until-win 0.5` named. The criterion is a floor, not a target, and the tournament result the project wants, a learner that beats the voting brain by a margin, needs an effect-size test: a lower bound on the win rate above the control's, with a sample sized for it.

The batch result is the cleanest of the experiment and the one with the most practical weight. Thirty-two and sixty-four games per update are not the project's defaults, and the sensitivity sweep of [P1] found the direction at equal iterations; this block finds it at equal hours, where the bigger batch's cost per update should have hurt it and did not. The 64-game cell is also the experiment's fastest criterion pass among voters, and the obvious frontier cell to add at four seeds.

The legality mask's one-seed result is in the direction H6 predicted, with the ladder (generalise against beat 3) less likely to be seed noise than the tournament (11 against 2). The archetype result is the one that says most about the lessons: the hunting lessons teach a learner to close on a fleeing opponent, and a field that closes first removes the lesson's premise. The brawler cell's learner is the only cold PPO of the experiment that never fought, and it is the one that was fought most.

### 4.2 Comparison with the literature

The repeated-testing wrinkle and its ledger are the sequential-testing problem in its simplest form [3]: a test applied every window spends its alpha many times, and the ledger's expected-lucky column is the bookkeeping a group-sequential design would do in advance. The experiment-wide Bonferroni correction is the blunt instrument; an alpha-spending function or an anytime-valid test [4] is the sharper one, and the next release should carry it. The batch result is the standard sample-efficiency-against-compute trade of policy-gradient methods [2], and the direction agrees with the large-batch findings of the PPO literature [5]: the variance of a 4-game gradient against a 23-voter field is what the small batches spent their updates on. The population result, that copies of a strong solo policy make a weak team, is the self-play and population-diversity observation of [6] seen from the losing side: six identical policies crowd the same water and the same weapons.

### 4.3 Limitations

- **Four seeds pooled, and the settings chosen on a fifth.** The pooled tests are honest; the choice of the eleven settings was made on seed-0 results that are not in the tests. A setting that was nothing on seed 0 and would be something at four seeds was not run.
- **One seed for blocks 0, 1, 2, 4 and 5.** Their findings are directions, and the batch and mask blocks are the two to repeat first.
- **The criterion is a floor.** Section 4.1. The experiment does not measure how far above the voting brain any learner is, because no learner is.
- **The imitation control is the comparison that matters, and it is at chance** in the solo tournament. A control at chance cannot be beaten by a margin that the correction accepts on 300 games; the next experiment needs either more games per pair or a stronger control.
- **The retention panel is five games per lesson**, so one game moves a cell across its bar; the analysis is in section 3.12 and in the run page's Retention section, with a matrix and a CSV per learner under each cell's `retention/`.
- **The behaviour vector was taken for fifteen runs**, chosen after the tournaments; the claims in section 3.9 are about those champions.
- **The launcher's two stops** changed nothing in the runs (the runs are deterministic from their seed, and the resumed cells stamp the same code), but the record of the experiment is three log segments rather than one.

## 5. Conclusion and next steps

The fifth experiment put the fourth's frontier under bars that luck cannot pass, and most of the frontier went away: three settings beat chance at four seeds, none beats the control, and the one cell the fourth paper called its strongest is at chance for its cold learner at its own discount and above chance for both learners one discount shorter, far below its one-seed number either way. The ladder is honest and the ledger says where it is hard. A criterion pass is worth one win in nine. The bigger batch wins per hour, the mask helps on one seed, the field's temperament decides whether hunting can be learned, and six copies of no champion beat the voting brain.

The next experiment changes the criterion before it changes anything else: an effect-size test against the control with a sample sized for a stated margin, an alpha-spending or anytime-valid confirmation in place of the window-and-batch pair, validation seeds that rotate so the window cannot overfit the same thirty games, and the retention heatmap per checkpoint. On that criterion it runs the 64-game cold PPO at four seeds, the legality pair at four seeds, the no-placement and no-damage cells at a fifth seed, and a cross-tournament of this experiment's champions against each other and against the archetype fields, so that "beats the voting brain" and "beats the other learners" are two measured things.

## 6. Addendum: experiment 5b, the follow-ups on the 0.11 rules

*Nineteen cells by `experiments/run_experiment5b.sh`, 2026-11-05 13:46 to 11-10 00:21, 106 hours, on the code tagged `exp5b-margin` (release 0.11.1, commit `ea579f6`): alpha spending across confirmation attempts, validation seeds that rotate every iteration, and a margin of 0.03 on the criterion (one learner among 23 needs 7 of 30 window games, then 10 of 60 on a first batch). Pages: [bar_ablation](../bar_ablation/README.md), [batch64](../batch64/README.md), [legal_mask](../legal_mask/README.md) (its four-seed section), and the fifth-seed section of [the frontier page](README.md).*

**The beat-1 bar above 0.60 did not bind; below it, it leaked luck.** Cold PPO at seed 16 with the beat-1 bar set to 0.67, 0.73 and 0.80 produced one byte-identical run three times: its best batch was 32 of 60 against 41, 44 and 48, the patience decided at iteration 2,560 each time, and the three champions are the same network (3 of 75). At 0.55 and 0.60 the learner passed beat 1 by luck (1.8 and 1.6 lucky passes expected over its 7 and 20 attempts) and the 0.55 champion then won 7 of 75 with 0.55 kills a game. On one seed, the gate at beat 1 is the patience, not the bar, and the lever to test next is a shorter patience rather than a lower bar.

**Cold PPO at 64 games per update is the best cold setting of the project, at four seeds.** 11, 9, 5 and 12 of 75, 37 of 300 pooled (0.123, interval 0.091 to 0.165), p 5 x 10^-9 against chance, p 0.001 against the criterion's null of 0.072, and p 0.0011 by Fisher against the imitation control's 14 of 300, at the experiment-wide Bonferroni line rather than under it. Two of the four met the criterion (at 1,808 and 2,836), as many as the whole 88-learner frontier produced in one, and the four six-copy teams won 75 of 300 population games (0.25, exactly the 6-in-24 chance line; interval 0.202 to 0.303), the first teams not under it. The alpha-spending rule showed its edge here: the seed-16 and seed-19 learners made 17 and 20 attempts at beat 23 against a bar that rose from 11 to 15 of 60, and 16 of those 37 batches would have passed the fixed 8 of 60 of the 0.10 rules. Two of the four champions are a kind the 16-game cells did not produce, staying near the field and rarely attacking, with 1,844 and 2,983 healthy combat decisions in 30 games where seven of the frontier's eight sampled cold champions had 147 to 683 and the potential champion none.

**The legality mask's gap did not survive four seeds.** Mask on 26 of 300, mask off 16 (Fisher p 0.149); the direction held at two seeds, tied at one and reversed at one, and the seed-16 pair's 11 against 2 in experiment 5 was mostly seed noise. The masked learner at seed 19 was the only one of eight to climb to beat 23.

**One of the frontier's three survivors held at a fifth seed and one dropped out.** Warm PPO without the placement bonus, 33 of 375 (p 0.00006), stays under the correction; cold PPO without the injury penalty, 26 of 375 (p 0.009), does not.

**What experiment 6 inherits.** Cold learners at 64 games per update; the legality mask as a paired control rather than a default; the beat-1 patience as the variable to test, not the bar; a cross-tournament of this experiment's champions, because the 64-game champions and the frontier's are now two kinds of tribute whose tournaments against the voting brain say nothing about each other; and the rule-set caveat on every cross-experiment comparison, since the 0.11 ladders are not the 0.10 ladders.

## References

[P1] *Which way should a tribute learn? Imitation, evolution and policy gradients in a simulated Hunger Games.* [../full_methods/paper.md](../full_methods/paper.md), 2026-09-03.

[P2] *Lessons before opponents: can a tribute learn the game from scratch if it is taught one thing at a time?* [../lessons_methods/paper.md](../lessons_methods/paper.md), 2026-09-06.

[P3] *A longer horizon and a denser reward: what changes when the tribute is told to want winning?* [../rewards_farsighted/paper.md](../rewards_farsighted/paper.md), 2026-09-09.

[P4] *A lesson that can be passed, a horizon that helps, and a bonus that makes a fighter: experiment 4 on the corrected combat lessons.* [../growth_fixed/paper.md](../growth_fixed/paper.md), 2026-09-28.

[B] *Reward Engineering for the Infinite Hunger Games: Survival, Spectacle, and Realistic Tribute Strategy.* Research brief prepared for this project, 2026-09-06 (not in the repository).

[C] *How good is one tribute controlled by this policy when dropped into a Hunger Games?* Research brief prepared for this project, 2026-09-10 (not in the repository).

[1] *Infinite Hunger Games*, the source video. https://youtu.be/dS3tgfNN1HM

[2] Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, second edition. MIT Press.

[3] Armitage, P., McPherson, C. K. and Rowe, B. C. (1969). Repeated significance tests on accumulating data. *Journal of the Royal Statistical Society A* 132(2).

[4] Howard, S. R., Ramdas, A., McAuliffe, J. and Sekhon, J. (2021). Time-uniform, nonparametric, nonasymptotic confidence sequences. *Annals of Statistics* 49(2).

[5] McCandlish, S., Kaplan, J., Amodei, D. and the OpenAI Dota team (2018). An empirical model of large-batch training. arXiv:1812.06162.

[6] Vinyals, O. and others (2019). Grandmaster level in StarCraft II using multi-agent reinforcement learning. *Nature* 575.
