# Results: the shaped reward on the combat lessons (experiment 3, block 2)

**Run:** `results/rewards_shaped_20260907_213943` (the `results/` folder is not in the repo; this folder keeps the report, the numbers, the analysis, the behaviour report and the charts).
**Code:** git tag `exp3-rewards` plus one commit (`54a9856`, which added `experiments/analyze_behaviour.py` and its tests while block 1 was running; no module the run imports changed).
**Command:** `experiments/run_rewards.sh`, second block:

```bash
python experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --config reward.discount=0.995 --config reward.win=10 --config reward.approach=0.5 \
  --games 75 --workers 6 --seed 0 --name rewards_shaped
```

**Why it exists:** the same far-sighted reward as [block 1](../rewards_farsighted/README.md) plus the dense `approach` shaping term (0.5 per cell of progress toward water while thirsty and toward grass while hungry, off by default), everything else equal: shaped against sparse.
**Machine:** an 8-core Mac, 6 workers, 19.0 hours of wall clock (2026-09-07 21:39 to 2026-09-08 16:42), of which 5.6 hours were the Mac asleep: the sleep guard had been bound to block 1's process and died with it, so this block slept 46 times, in stretches of up to 17 minutes, until a guard was bound to the script's shell at 10:05 on 2026-09-08. No iteration was lost; only wall clock.
**Files here:** [report.md](report.md), [gifs/index.md](gifs/index.md), [analysis/stats.md](analysis/stats.md), [behaviour/behaviour.md](behaviour/behaviour.md), [results.csv](results.csv), [summary.json.gz](summary.json.gz), [config.json](config.json), and the run's charts.

## What was run

The same five variants, settings, lessons, budgets and tournament as block 1, with `reward.approach` at 0.5. The imitation champion is unchanged by the reward and is the same network as in block 1.

## Where each variant got to

| variant | criterion | iterations | of which extension | hours | lessons (first iteration on each) | entropy |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | yes, at 70 | 70 | 0 | 0.2 | full field throughout | 1.97 to 0.48 |
| reinforce_cold | no | 3,150 | 3,000 (the cap) | 4.1 | rules at 111, hunt 1 passive at 201, then 2,950 iterations on it | 2.68 to 0.58 |
| reinforce_warm | no | 3,150 | 3,000 (the cap) | 5.3 | rules 6, hunt 1 passive at 11, then 3,140 iterations on it | 0.48 to 1.25 |
| ppo_cold | no | 3,150 | 3,000 (the cap) | 6.6 | rules at 16, hunt 1 passive at 71, then 3,080 iterations on it | 2.67 to 0.48 |
| ppo_warm | no | 3,150 | 3,000 (the cap) | 2.4 | rules 6, hunt 1 passive at 11, then 3,140 iterations on it | 0.49 to 0.99 |

No reinforcement learner met the criterion, and all four spent their extension on the passive hunting lesson (the flaw is described on [block 1's page](../rewards_farsighted/README.md)). The difference from block 1 is that the two warm starts did not pass it by killing each other this time: under the shaped reward the copies spread out toward water and grass instead of meeting.

![Lesson per iteration](curriculum_by_method.png)

**What the shaped reward taught instead.** Survival on the hunting lesson, as 50-iteration means at the start and the end of each learner's time there:

| variant | survival share, first 50 | last 50 | mean training score, first 50 | last 50 |
| --- | --- | --- | --- | --- |
| reinforce_cold | 0.32 | 0.56 | 2.2 | 33.3 |
| reinforce_warm | 0.35 | 0.53 | 9.9 | 24.3 |
| ppo_cold | 0.34 | 0.75 | 22.5 | 81.5 |
| ppo_warm | 0.35 | 0.70 | 10.6 | 49.3 |

In block 1 the same learners' survival on that lesson stayed within two points of where it started, except cold PPO's. The approach term is worth more to every learner than the kill it never scores.

## The tournament (75 games each)

| rank | variant | wins / 75 | win rate | 95% Wilson interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo_warm | 15 | 0.200 | 0.125 to 0.304 | 245 | 0.06 |
| 2 | imitation | 12 | 0.160 | 0.094 to 0.259 | 174 | 0.64 |
| 3 | reinforce_warm | 11 | 0.147 | 0.084 to 0.244 | 192 | 0.11 |
| 4 | reinforce_cold | 1 | 0.013 | 0.002 to 0.072 | 189 | 0.02 |
| 5 | ppo_cold | 0 | 0.000 | 0.000 to 0.049 | 203 | 0.02 |

![Tournament win rate with intervals](analysis/tournament_win_rate_ci.png)

Fisher exact tests, two-sided: warm PPO against imitation 15 against 12, p = 0.67; warm PPO against cold PPO 15 against 0, p = 0.00002; warm REINFORCE against cold REINFORCE 11 against 1, p = 0.005; warm REINFORCE against imitation 11 against 12, p = 1.0. Across the two blocks on the same seeds: warm PPO shaped against far-sighted 15 against 2, p = 0.001; cold PPO shaped against far-sighted 0 against 10, p = 0.001.

Warm PPO is the block's winner and the only reinforcement learner in experiment 3 to beat the imitation champion's count, by three wins that the interval does not separate from a tie. It got there without leaving the passive hunting lesson.

## How the champions behave (30 replayed games each)

| variant | kills per copy | survival | attack share, most alive | attack share, final few | attack or flee when hurt | when healthy | distance kept, early | late | draws | deaths from thirst or hunger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 0.67 | 179 | 0.013 | 0.012 | 0.05 (478) | 0.08 (4,027) | 4.2 | 5.1 | 0.00 | 39 of 175 |
| ppo_warm | 0.04 | 242 | 0.000 | 0.000 | unmeasured (0) | unmeasured (0) | 4.2 | 3.0 | 0.06 | 41 of 161 |
| reinforce_warm | 0.13 | 189 | 0.000 | 0.005 | 0.00 (29) | 0.03 (883) | 4.5 | 3.6 | 0.01 | 69 of 174 |
| reinforce_cold | 0.03 | 181 | 0.000 | 0.000 | unmeasured (0) | unmeasured (0) | 3.0 | 3.7 | 0.00 | 42 of 179 |
| ppo_cold | 0.03 | 198 | 0.000 | 0.000 | 1.00 (1) | 1.00 (1) | 3.3 | 1.2 | 0.00 | 19 of 180 |

Three of the four reinforcement learners never chose attack or flee at all in 30 games (their combat decision counts are 0 or 1): they move, drink, eat, rest and pick up, and their kills are opponents who died attacking them. Cold PPO ends its games 1.2 cells from the nearest tribute and dies to weapons or fists (154 of its 180 deaths), the profile of a policy that walks toward others and never fights. Warm PPO survives longest, draws 6 percent of its copies at the cutoff, and wins by outlasting. The shaped reward lowered deaths from thirst and hunger for every learner against block 1 (cold REINFORCE from 122 to 42 of 180), which is what the approach term pays for.

## Learning curves

![Survival, smoothed](analysis/survival_smoothed.png)
![Validation win rate, smoothed](analysis/val_win_smoothed.png)
![Entropy, smoothed](analysis/entropy_smoothed.png)

| variant | survival slope per 100 iterations | entropy slope per 100 |
| --- | --- | --- |
| reinforce_cold (3,150) | +5.1 (p = 0) | -0.040 (p = 0) |
| reinforce_warm (3,150) | +2.9 (p = 2e-230) | +0.017 (p = 0) |
| ppo_cold (3,150) | +3.2 (p = 2e-149) | -0.012 (p = 3e-131) |
| ppo_warm (3,150) | +6.1 (p = 0) | -0.000 (p = 0.17) |

## The champions in action

One tournament game per champion, seed 50000 ([gifs/index.md](gifs/index.md)).

| champion | game | on seed 50000 |
| --- | --- | --- |
| ppo_warm | ![ppo_warm](gifs/ppo_warm.gif) | no win; 278 ticks; 0 kills |
| imitation | ![imitation](gifs/imitation.gif) | no win; 230 ticks; 4 kills |
| reinforce_warm | ![reinforce_warm](gifs/reinforce_warm.gif) | no win; 184 ticks; 0 kills |
| reinforce_cold | ![reinforce_cold](gifs/reinforce_cold.gif) | no win; 201 ticks; 0 kills |
| ppo_cold | ![ppo_cold](gifs/ppo_cold.gif) | no win; 224 ticks; 0 kills |

## Cost

| variant | seconds per iteration | hours | note |
| --- | --- | --- | --- |
| imitation | 9.2 | 0.2 | |
| reinforce_cold | 4.6 | 4.1 | 16 episodes per epoch |
| reinforce_warm | 6.1 | 5.3 | 4 episodes per epoch; the 5.6 hours of sleep fell mostly here and in cold PPO |
| ppo_cold | 7.5 | 6.6 | 16 episodes per epoch |
| ppo_warm | 2.7 | 2.4 | 4 episodes per epoch |

Seconds per iteration include the sleeps, which show as single iterations of 4 to 17 minutes in the learning rows. The main process peaked at 1.8 GB during warm REINFORCE's save (the score animation) and stayed under 0.6 GB otherwise.

## Gotchas

- **Sleep guards must be bound to the script, not the block.** `caffeinate -w` exits with the process it watches; a multi-block script starts one process per block. Use `caffeinate -s -i -w <pid of the script's shell>`; `-i` alone does not hold a Mac that is already in a dark-wake cycle.
- **The unmeasured cells are real.** A champion that never chose attack or flee in 30 games has no injury response to report; the report says "unmeasured" rather than 0.
- The other blocks: [rewards_farsighted](../rewards_farsighted/README.md) and [rewards_evolution](../rewards_evolution/README.md). The paper covering all three is [../rewards_farsighted/paper.md](../rewards_farsighted/paper.md).
