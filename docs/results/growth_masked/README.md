# Results: cold PPO on the interface curriculum (experiment 4, block 4a, third run)

**Run:** `results/growth_masked_20260921_181812` (the `results/` folder is not in the repo; this folder keeps the report, the numbers, the analysis, the behaviour report, the retention matrix, the topology plot and the charts).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0); the run's `config.json` stamps commit `30acb00`, the docs commit on top of it with no source change, because this run came from the follow-up launcher after the first write-ups landed.
**Command:** `experiments/run_growth_followup.sh`, first run (the original launcher's shared settings made the runner refuse this run, so it ran here, after the main experiment finished):

```bash
python experiments/run_comparison.py --methods ppo --curriculum lessons_full \
  --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set retention_games=5 --warm-set retention_games=5 \
  --seed 0 --extend-iterations 8000 --name growth_masked
```

**Why it exists:** the growing-network brief's first step, the interface curriculum. On the plain combat lessons every network sees all 50 inputs and may pick from all 16 actions from the first iteration, whether or not the lesson involves them. `lessons_full` masks the interface lesson by lesson: on survive the network sees 21 inputs (its own needs, the nearest water and grass, the arena) and may take 12 actions (moves, rest, drink, eat, the rests of the menu), on survive the rules 27 inputs, and from the first hunting lesson on everything. Hidden inputs are replaced by the perception's neutral values and disallowed actions are removed from the policy's menu before sampling and before the update, so the policy is trained on exactly the menu it played with. The question: does a cold PPO learn faster, or differently, when it cannot see or do what the lesson does not need? The control is the unmasked cold PPO of [../growth_fixed/README.md](../growth_fixed/README.md), same seed and settings. The legality mask (`neural.legal_mask`) was off, as in every other run of the experiment; this run tests the lesson masks only.
**Machine:** an 8-core Apple M1, 6 workers, 1.9 hours of wall clock (2026-09-21 18:18 to 20:11), no sleep stalls.
**Files here:** [report.md](report.md), [gifs/index.md](gifs/index.md), [analysis/stats.md](analysis/stats.md), [behaviour/behaviour.md](behaviour/behaviour.md), [retention/retention.md](retention/retention.md), [topology/ppo.png](topology/ppo.png) (hidden width over training, flat at 64 and 32: no growth in this run), [results.csv](results.csv), [summary.json.gz](summary.json.gz), [config.json](config.json), the charts.

## What was run

One variant, `ppo`, from random weights on the cold-start settings, on the ten lessons of `lessons_full` (the combat lessons with the interface masks), hidden shape (64, 32), default reward and discount 0.98, 150 iterations then up to 8,000 more until the win criterion, five retention games per promotion, then the 75-game tournament.

## Where it got to

| variant | criterion | iterations | hours | lessons (iterations spent on each) | entropy |
| --- | --- | --- | --- | --- | --- |
| ppo, masked | **yes, at 938** | 938 | 1.8 | survive 15, rules 20, hunt passive 5, hunt aggressive 5, beat 1 21, beat 3 73, beat 7 56, beat 11 138, beat 23 481, generalise 124 | 2.37 to 1.14 |
| ppo_cold, unmasked (growth_fixed) | yes, at 1,429 | 1,429 | 2.2 | survive 17, rules 33, hunt passive 5, hunt aggressive 5, beat 1 19, beat 3 85, beat 7 295, beat 11 109, beat 23 42, generalise 819 | 2.67 to 1.00 |

**Every promotion was earned**, none forced. The masked learner met the criterion 491 iterations before the unmasked one, but the lessons it saved on are not the masked ones: survive and the rules took 35 iterations masked against 50 unmasked, a saving of 15, while the differences that add up are on beat 7 (56 against 295) and generalise (124 against 819), where both networks see everything. Against that it spent 481 iterations on beat 23 where the unmasked learner spent 42. Two runs on one seed cannot separate the masks' effect on the early lessons from ordinary variation in when a PPO learner clears an opponent lesson; the discount sweep's PPO cells cleared the criterion anywhere between 381 and 2,704 iterations across seeds.

**The starting entropy is lower by construction**: 2.37 against 2.67, because a 12-action menu has a smaller maximum than a 16-action one (ln 12 against ln 16). Normalised entropy, the share of the maximum for the allowed menu, fell from 0.95 to 0.41 over the run.

![Lesson per iteration](curriculum_by_method.png)

## The tournament (75 games)

| variant | wins / 75 | win rate | 95% Wilson interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- |
| ppo, masked | 8 | 0.107 | 0.055 to 0.197 | 288 | 0.07 |
| ppo_cold, unmasked (growth_fixed) | 8 | 0.107 | 0.055 to 0.197 | 272 | 0.03 |

The same eight wins, so no tournament difference to test. Against experiment 2's cold PPO on the plain lessons (12 of 75 at 1,761 iterations) the masked learner is within noise.

## How the champion behaves (30 replayed games)

| variant | kills per copy | survival | attack share, most alive | attack share, final few | attack or flee when hurt | when healthy | first attack (decision) | attacked share | deaths from thirst or hunger | draw rate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ppo, masked | 0.09 | 282 | 0.000 | 0.009 | 0.04 (118 decisions) | 0.01 (2,845) | 403 | 0.06 | 0.40 | 0.011 |
| ppo_cold, unmasked | 0.03 | 274 | 0.000 | 0.002 | 0.02 (93) | 0.00 (1,237) | 412 | 0.02 | 0.51 | 0.017 |

A survivor like every cold champion in the experiment, with a little more fighting than its unmasked twin: three times the kills per copy (16 against 5 in 30 games), an attack in 0.9 percent of late decisions against 0.2, and twice as many combat decisions overall. It also starved less: 40 percent of its copies died of thirst or hunger against 51, and of its 174 deaths 11 were starvation against the unmasked learner's 29. The masked survive lesson, which shows the network only its needs and the nearest water and grass, may have taught eating better; one seed cannot say.

![Attack share by field size](behaviour/attack_by_field.png)
![Fight or flight](behaviour/fight_or_flight.png)

## Retention

Five greedy games per lesson after every promotion ([retention/retention.md](retention/retention.md)), with the same caution as the fixed run's page: the replay is harsher than the promotion measure, so read trends. The survive replay stayed between 0.23 and 0.30 through the masked lessons and the early opponent lessons, then rose to 0.51 and 0.55 at the last two promotions; the rules lesson rose from 0.19 to 0.83 by iteration 194 and held at 0.63 and 0.70; hunt 1 passive reached 0.6 at the last promotion, matching the unmasked learner's best (also 0.6, at iteration 567). Nothing collapsed.

## Learning curves

![Survival, smoothed](analysis/survival_smoothed.png)
![Validation win rate, smoothed](analysis/val_win_smoothed.png)
![Entropy, smoothed](analysis/entropy_smoothed.png)

Survival slope +10.8 ticks per 100 iterations (p = 9e-145), entropy slope -0.086 per 100 (p = 3e-178), over 938 iterations.

## The champion in action

One tournament game, seed 50000 ([gifs/index.md](gifs/index.md)): a copy won, 315 ticks, 2 kills.

![ppo](gifs/ppo.gif)

## Cost

| variant | seconds per iteration | hours |
| --- | --- | --- |
| ppo, masked | 7.2 | 1.8 |

Slower per iteration than the unmasked learner (5.5 seconds), not because of the masks but because its copies lived longer during training, and a longer game is more ticks to simulate.

## Gotchas

- **One variant, one seed, against one control.** The 491-iteration saving and the extra kills are directions, not findings. The interface question wants the same pair at three seeds, and the NEAT version of it (the growing interface, where masking shrinks the network itself) is the next two runs of the follow-up.
- **The legality mask was off.** `lessons_full` masks by lesson; the legality mask, which hides actions that cannot succeed in the current state, is a separate switch that no run of experiment 4 turned on.
- **The masks do not touch the tournament.** The champion plays the tournament with everything visible and allowed, as it did from the first hunting lesson on.
