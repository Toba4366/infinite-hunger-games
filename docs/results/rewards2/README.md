# Results: experiment 3's reward blocks rerun on the fixed lessons (experiment 5, block 1)

**Erratum, 2026-12-11.** This page first stated the population tournament's chance line as 6 in 29 (0.207), the "six copies among 23 voters" line. The tournament seats the six copies in the ordinary 24-tribute field, so they play 18 voters and a copy's team wins 6 in 24 (0.25) by luck (`hunger_games/research/comparison.py`, `_play_tournament`; `config.json`, `num_players` 24). The sentences below have been corrected to the 0.25 line; the population rates themselves, every solo result, every promotion and the criterion are unchanged. The correction is recorded in [ERRATUM_2026-12.md](../ERRATUM_2026-12.md), in `CHANGELOG.md` and in `docs/research/program/designs/ERRATUM_POPULATION_CHANCE.md`.

**Runs:** `results/rewards2_farsighted_20261003_123505` and `results/rewards2_shaped_20261004_044046`; each run's artefacts are under [cells/](cells/) (`results.csv`, `config.json`, the report, the ladder chart, the statistics, the promotion ledger, and the behaviour vector for the shaped run), the table is [cells_rewards2.csv](cells_rewards2.csv).
**Code:** commit `f24fbe2` (release 0.10.3 plus `analyze_promotions.py`, no source change from tag `exp5-honest-bars`), stamped in both `config.json`.
**Command:** block 1 of `experiments/run_experiment5.sh`: `run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 --seed 16 --extend-iterations 3000 --config reward.discount=0.995 --config reward.win=10`, the second run with `--config reward.approach=0.5` as well; the same cold settings and retention panel as [the baseline](../baseline_lessons/README.md).

**Why it exists:** the third paper's two reward blocks, the far-sighted sparse reward (discount 0.995, win bonus 10) and the same with the dense approach term, were run on the first combat lessons, whose hunting bar could not be met by hunting, so its cold learners never reached the field and its findings carried that confound. Experiment 4's write-up asked for the two blocks again on the corrected lessons. This is that rerun, on the 0.10 rules as well.
**Machine:** an 8-core Apple M1, 6 workers, 16.1 and 13.5 hours (2026-10-03 12:35 to 10-04 18:10).

## Results

| run | variant | criterion | lessons forced | last lesson at the cap | wins of 75 | survival (ticks) | kills a game | population win rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| far-sighted | imitation | never | none | the field | 4 | 184 | 0.71 | 0.133 |
| far-sighted | cold REINFORCE | never | survive, survive the rules, hunt 1 passive | beat 1 | 0 | 89 | 0.00 | 0.000 |
| far-sighted | warm REINFORCE | never (2 runner batches, 3 and 4 of 60) | beat 23 | generalise | 7 | 239 | 0.52 | **0.280** |
| far-sighted | cold PPO | never | hunt 1 passive, beat 1 | beat 3 | 1 | 171 | 0.05 | 0.027 |
| far-sighted | warm PPO | never | beat 1 | beat 1 | 1 | 172 | 0.35 | 0.040 |
| shaped | imitation | never | none | the field | 4 | 184 | 0.71 | 0.133 |
| shaped | cold REINFORCE | never | survive, survive the rules, hunt 1 passive | beat 1 | 0 | 97 | 0.00 | 0.000 |
| shaped | warm REINFORCE | **2,022** (11 runner batches, the last 11 of 60) | none | the criterion | 6 | 229 | 0.60 | 0.173 |
| shaped | cold PPO | never | hunt 1 passive, hunt 1 aggressive | beat 1 | 0 | 154 | 0.01 | 0.000 |
| shaped | warm PPO | never | survive, hunt 1 passive | beat 1 | 0 | 127 | 0.04 | 0.013 |

Chance is 3 of 75 solo wins and 0.25 of the population games (six copies among 18 voters).

**Warm REINFORCE met the criterion under the dense term and not without it, and neither champion beat chance in the tournament.** Under the shaped reward it earned all nine promotions (38 windows passed, 9 batches, 0.13 lucky expected, nothing forced), passed its beat-23 batch, and then needed eleven runner batches at the generalise stage before one passed (5, 2, 6, 5, 1, 3, 3, 6, 6, 3, then 11 of 60 at iteration 2,022). It won 6 of 75 (p 0.09 against chance). Under the far-sighted reward alone it earned eight promotions, was forced through beat 23 by the patience, failed two runner batches and won 7 of 75; its six copies won 0.280 of the population games, the highest population rate in the experiment and the only one above the 0.25 chance line (21 of 75, p 0.31).

**The third paper's shaping result did not repeat on the corrected lessons.** In experiment 3 the approach term raised every learner's survival and made warm PPO the block's winner with 15 of 75 without attacking once. Here warm PPO under the term was forced through the first survival lesson and the first hunting lesson, sat on beat 1 for the rest of its budget, and won nothing; the term's beneficiary is warm REINFORCE, which kills 0.60 a game, near its teacher's 0.71, and attacks in 2.4 percent of its final-few decisions (30 replayed games, [cells/rewards2_shaped/behaviour/behaviour.md](cells/rewards2_shaped/behaviour/behaviour.md)). The experiment-3 cell had six copies per game and the old bars, so the two runs differ in more than the lessons, which is why the block is reported and not read as a replication failure of the earlier paper.

**The cold learners did not reach the field under either reward.** Cold REINFORCE was forced through survive, survive the rules and hunt 1 passive in both runs, then earned hunt 1 aggressive, and was still on beat 1 at the cap. Cold PPO passed the survival lessons, was forced through both hunting lessons under the shaped reward and through hunt 1 passive alone under the far-sighted one, then sat on beat 1 or beat 3. On the baseline reward at the same seed cold PPO also stopped on beat 3 with 4 of 75; the far-sighted reward did not change where it stops.

## Cost

| run | hours | imitation | cold REINFORCE | warm REINFORCE | cold PPO | warm PPO |
| --- | --- | --- | --- | --- | --- | --- |
| far-sighted | 16.1 | 2.2 | 2.8 | 4.3 | 3.1 | 3.5 |
| shaped | 13.5 | 2.0 | 2.8 | 2.3 (stopped at 2,022) | 2.8 | 3.5 |

## Gotchas

- **The cold learners never recovered a slipped lesson.** In the retention panels (five games per passed lesson after each promotion, under each cell's `retention/`) the four cold learners of the two runs recovered 0 of the 17 lessons that fell below a bar and had a later checkpoint to recover at, while the two warm REINFORCE learners, both of which reached beat 23, recovered 20 of 34; the far-sighted one was below the bar on all nine of its passed lessons at its last promotion, iteration 2,173.
- **One seed, and a changed design.** The comparison with experiment 3 crosses the lesson fix, the copy count and the bars at once; only the direction of each finding is read.
- **The imitation control is the same network in both runs** (it does not see the reward), so its 4 of 75 is one measurement reported twice.
- **The criterion pass is one of eleven attempts.** Luck alone passes a 60-game batch at the 1-in-24 rate with probability 0.0034, so 0.04 passes were expected over the eleven; the pass is real, and the champion it produced is at chance in the tournament, which is the gap the frontier page measures across 88 learners.
