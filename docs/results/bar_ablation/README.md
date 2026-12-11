# Results: the beat-1 bar ablation (experiment 5b, block 0)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Runs:** five folders `results/bar_beat1_<rate>_<stamp>` for the rates 0.55, 0.60, 0.67, 0.73 and 0.80; each cell's artefacts are under [cells/](cells/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger, the retention matrix and the behaviour vector), the table is [cells_bar_ablation.csv](cells_bar_ablation.csv).
**Code:** git tag `exp5b-margin` (commit `ea579f6`, release 0.11.1), stamped in every `config.json`.
**Command:** block 0 of `experiments/run_experiment5b.sh`: `run_comparison.py --methods ppo --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --seed 16 --extend-iterations 3000 --config reward.discount=0.995 --lesson-bar "beat 1=<rate>"`, with the cold settings `episodes_per_epoch=16`, `entropy_bonus=0.001` and the retention panel on five games. The 0.11 rules otherwise: alpha spending across confirmation attempts, validation seeds that rotate every iteration, and the criterion's margin of 0.03 (7 of 30 window games, then 10 of 60).

**Why it exists:** in experiment 5 the beat-1 lesson was the cold learner's wall: the patience forced 22 of 44 cold PPO learners through it, and they left it with a mean window win rate of 0.62 against the significance bar of 0.73 (22 of 30 games against one voter at one percent). The analyst's note on the fifth paper asked whether the gate's height changes what the champion becomes: a `--lesson-bar` override judges beat 1 on a plain rate instead, so the window needs ceil(rate x 30) wins (17, 18, 21, 22, 24) and the confirmation batch ceil(rate x 60) (33, 36, 41, 44, 48), with no significance test. The 0.73 cell is the control, since 22 of 30 is the significance count.
**Machine:** an 8-core Apple M1, 6 workers, 24.7 hours in all (2026-11-05 13:46 to 11-06 14:34); 3.1 to 3.4 hours per cell when the machine was free, 6.1 and 9.0 for two cells that shared it with other work.

## Results

| beat-1 bar (window, batch) | beat 1 | lessons forced | last lesson at the cap | wins of 75 | survival (ticks) | kills a game | population win rate |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0.55 (17 of 30, 33 of 60) | earned on its 7th batch, 35 of 60, at 1,844 | hunt 1 passive, beat 3 | beat 7 | **7** | 262 | 0.55 | 0.200 |
| 0.60 (18 of 30, 36 of 60) | earned on its 20th batch, at 2,247 | hunt 1 passive | beat 3 | 3 | 170 | 0.25 | 0.040 |
| 0.67 (21 of 30, 41 of 60) | forced at 2,560 after 5 failed batches | hunt 1 passive, beat 1 | beat 3 | 3 | 208 | 0.16 | 0.093 |
| 0.73 (22 of 30, 44 of 60), the control | the same run as 0.67 | hunt 1 passive, beat 1 | beat 3 | 3 | 208 | 0.16 | 0.093 |
| 0.80 (24 of 30, 48 of 60) | the same run as 0.67 | hunt 1 passive, beat 1 | beat 3 | 3 | 208 | 0.16 | 0.093 |

Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters).

![Solo wins against the beat-1 bar](by_bar.png)

**Above 0.60 the bar did not bind, and the three cells are one run.** The learner's best beat-1 batch under the high bars was 32 of 60, short of 41, 44 and 48 alike, so in all three cells the patience decided at iteration 2,560 and the runs never diverged: the three champions are byte-identical (`champion.json` hashes equal), with the same 3 of 75, the same 208 ticks and the same 0.16 kills. Under the 0.11 rules a run is a deterministic function of its seed, and a gate that never opens changes nothing. The question "does the gate's height matter" has a two-part answer for this learner: not at all above the point where it stops opening, and only through luck below it.

**Below it, the gate opened by luck, and once it did the champion changed.** At 0.55 the learner passed beat 1 on its seventh batch with 35 of 60 (the window had 17 of 30), which under the significance rule is a p of 0.12 against a true rate of one half; the ledger's expected lucky passes over its seven attempts are 1.8, where every other cell in experiments 5 and 5b has under 0.1. It had spent 284 iterations on beat 1; it was then forced through beat 3 by the patience, reached beat 7, and won 7 of 75 (p 0.037 against chance) with 0.55 kills a game, the most aggressive champion of this block. At 0.60 the pass came on the twentieth batch (1.6 lucky passes expected) after 687 iterations on beat 1, with 903 left for beat 3, and the champion was no better than the control's: 3 of 75, 0.25 kills.

**What it says about the ladder.** The two learners that were let through beat 1 early did not become worse champions than the one held at it, and one became the block's best. On one seed that is a direction, not a result, and it is the direction the fifth paper's retention analysis pointed at: the learners were at the level of the early bars rather than losing skill, and time spent on a lesson a learner cannot pass is time not spent on the next. It argues for the patience being the real gate at beat 1 and for testing a shorter patience, not a lower bar, since a lower bar admits luck by construction (1.6 to 1.8 lucky passes here against the 0.05 the significance rule allows).

**How they play** (30 replayed games each, under each cell's `behaviour/`): all three champions attack rather than flee when hurt (81, 93 and 96 percent of 47, 44 and 25 hurt combat decisions), the 0.55 champion kills 0.46 a game in the replays against 0.27 and 0.35, and all die of thirst and in fistfights (dehydration 50, 38, 42 of about 178 deaths; fists 38, 55, 35).

## Cost

| cell | hours | | cell | hours |
| --- | --- | --- | --- | --- |
| 0.55 | 3.4 | | 0.73 | 3.1 |
| 0.60 | 9.0 | | 0.80 | 6.1 |
| 0.67 | 3.1 | | | |

## Gotchas

- **One seed.** The 0.55 champion's 7 of 75 is at p 0.037 against chance on 75 games; a second seed would tell whether the early pass helps or merely happened to here.
- **The override is a luck leak by design.** `expected_lucky` of 1.8 and 1.6 in the two low cells is what a plain-rate bar at one half costs; these cells measure what the gate's height does, not whether their learners earned beat 1.
- **Three identical cells** are reported as three rows because the launcher ran them; they cost 12 hours and carry one measurement. A future ablation should stop at the first bar the learner cannot reach.
- **Validation seeds rotate** under the 0.11 rules, so this block's learners are not reruns of experiment 5's seed-16 cold PPO and their trajectories differ from it from the first iteration.
