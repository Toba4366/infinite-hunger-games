# Results: game-phase schedules and Gamemaker pressure (experiment 4, block 8)

**Runs:** six folders `results/schedule_decay<d>_kill<k>_s0_<stamp>` and four `results/gamemaker_q<quiet>_d<days>_s0_<stamp>`; each cell's artefacts are under [cells/](cells/), the tables are [cells_schedule.csv](cells_schedule.csv) and [cells_gamemaker.csv](cells_gamemaker.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0), stamped in every cell's `config.json`.
**Command:** `experiments/run_schedules.sh` with `GAMMA=0.9975`, `BUDGET=1000`, `PATIENCE=1000`, `SEEDS=0`. Block 1 sets `reward.survive_decay` to 0, 1 or 2 and `reward.kill_endgame` to 0 or 2; block 2 keeps the default reward and sets the Gamemaker's `quiet_days_before_intervention` to 1.0 or 0.5 and `intervention_days` to 6.0 or 3.0. Otherwise the same command as the ablations.

**Why it exists:** the reward-engineering brief's fourth question. If hiding is rational because survival pays the same in a crowded arena as in an empty one, pay it less as the field thins: `survive_decay` multiplies the survival tick by the alive fraction raised to that power (0 is the flat default, 2 pays a quarter of the tick with half the field left). And if a kill late in the game is worth more than one early, `kill_endgame` adds that much on top of the kill reward, scaled by how few tributes remain. The second block asks whether boring play is better cured by changing what the tribute wants or the world it wants it in: a Gamemaker that waits half as long before intervening and closes the arena in half the time.
**Machine:** an 8-core Apple M1, 6 workers, 37.8 hours in all (2026-09-18 05:01 to 09-19 18:45), 3.0 to 4.4 hours per cell, no sleep stalls.

## What was run

The same five variants as the ablations, the combat lessons, 150 iterations then up to 1,000 more, the 75-game tournament, one seed. Cold REINFORCE won no game in any cell and is left out. In the Gamemaker cells the changed rules apply to the tournament too, so those win rates are not comparable with any other cell's; the imitation champion, the same network everywhere, is the control for that.

## Block 1: survival decay against an endgame kill bonus

| decay, endgame kill | warm REINFORCE: criterion, wins, kills | cold PPO: criterion, wins, kills, survival, late attack share | warm PPO: criterion, wins, kills |
| --- | --- | --- | --- |
| 0, 0 (the default) | 516, 21, 0.45 | 909, 18, 0.04, 311, 0.000 | never, 12, 0.17 |
| 0, 2 | 111, 15, 0.33 | 626, 21, 0.12, 252, 0.014 | never (beat 23 forced), 7, 0.19 |
| 1, 0 | 401, 12, 0.15 | 856, 12, 0.06, 256, 0.000 | never (beat 23 forced), 0, 0.02 |
| 1, 2 | 168, **27**, **0.66** | 585, 13, **0.28**, 236, 0.008 | never, 4, 0.14 |
| 2, 0 | 441, 12, 0.36 | never, 12, 0.04, 284, 0.000 | never, 6, 0.08 |
| 2, 2 | 291, **30**, **0.64** | 835, **29**, **0.36**, 253, **0.024** | never, 5, 0.09 |

![Wins and kills by cell](by_cell_schedule.png)

**The endgame kill bonus is the one reward change in experiment 4 that made a cold learner fight.** With it, cold PPO's kills per copy were 0.12, 0.28 and 0.36 at decays 0, 1 and 2, against 0.04, 0.06 and 0.04 without; at decay 2 it attacked in 2.4 percent of its late-game decisions, the most of any cold champion in the experiment, and won 29 of 75 (0.387, Wilson interval 0.285 to 0.500), the best cold result in the project, against the baseline's 18 (p = 0.078 on 75 games; pooled over the three decays, 63 against 42 of 225, p = 0.026). Warm REINFORCE's kills went from 0.45 to 0.64 and 0.66 and its wins to 27 and 30 (pooled 72 against 45 of 225, p = 0.005). Its survival fell as it fought (cold PPO 311 to 253 ticks), which is the trade the brief hoped to see.

**The decay alone does nothing good.** At decays 1 and 2 without the bonus, warm REINFORCE won 12 and 12 and cold PPO 12 and 12; warm PPO at decay 1 lost 84 percent of its copies to thirst or hunger and won nothing. Paying survival less in a thin field removes a reason to live without adding a reason to fight; the bonus adds the reason, and the two together are the best cell.

## Block 2: a more impatient Gamemaker

`quiet` is the number of days the Gamemaker waits before its first intervention; `days` is how long it takes to close the arena. The default is 1.0 and 6.0.

| quiet, days | imitation: criterion, wins, survival, kills | warm REINFORCE: criterion, wins, kills | cold PPO: criterion, wins, survival | warm PPO: criterion, wins |
| --- | --- | --- | --- | --- |
| 1.0, 6.0 (the default) | 70, 12, 174, 0.64 | 516, 21, 0.45 | 909, 18, 311 | never, 12 |
| 1.0, 3.0 | 172, 18, 183, 0.69 | 1,074 (rules forced), 12, 0.52 | never (hunt 1 passive forced), 4, 252 | never (rules forced), 8 |
| 0.5, 6.0 | 78, 15, 166, 0.58 | 138, 18, 0.34 | never, 14, 350 | never, 2 |
| 0.5, 3.0 | 41, **0**, 135, 0.28 | 1,065 (rules forced), **0**, 0.16 | never (hunt 1 passive forced), 5, 233 | never (rules forced), 0 |

![Wins and kills by cell](by_cell_gamemaker.png)

**A faster circle changes the game more than the learners.** With the arena closing in three days, the survive-the-rules lesson could not be passed by either warm learner within its patience, and cold PPO was forced through the first hunting lesson. With the quiet period halved as well, the imitation champion, which wins 12 of 75 under the default rules, won none (p = 0.0003) and lived 135 ticks against 174 under the default rules; its recorded deaths there are starvation and fights rather than the hazard itself, so the faster circle kills by crowding the field together before anyone has eaten, not by catching tributes in it. That cell measures the arena, not the policies. A faster circle alone (1.0, 3.0) left the imitation champion at 18 wins and the warm REINFORCE at 12 with its kills intact, so a harsher world did not make the learners fight more; it made the lessons harder to pass.

## Cost

| cell | hours | | cell | hours |
| --- | --- | --- | --- | --- |
| decay 0, kill 0 | 3.9 | | Gamemaker 1.0, 6.0 | 3.9 |
| decay 0, kill 2 | 3.1 | | Gamemaker 1.0, 3.0 | 4.2 |
| decay 1, kill 0 | 3.7 | | Gamemaker 0.5, 6.0 | 3.9 |
| decay 1, kill 2 | 3.0 | | Gamemaker 0.5, 3.0 | 4.2 |
| decay 2, kill 0 | 4.4 | | | |
| decay 2, kill 2 | 3.5 | | | |

## Gotchas

- **One seed.** The endgame-bonus result is the strongest single-cell finding of the sweeps and still rests on one training seed per cell; the pooled tests over the three decays are what clear the bar. The decay 2, kill 2 cell is the first thing to repeat at three seeds and a 3,000 budget.
- **The Gamemaker cells' tournaments run under the changed rules**, so their win counts compare with each other and with the imitation control, not with the other sweeps.
- **The default cells** of both blocks are the same run as the ablation baseline and reproduced it.
