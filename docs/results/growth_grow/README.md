# Results: growing the network between lessons (experiment 4, block 4a, second run)

**Run:** `results/growth_grow_20260910_051600` (the `results/` folder is not in the repo; this folder keeps the report, the numbers, the analysis, the behaviour report, the retention matrices, the topology plots and the charts).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0; see [../README.md](../README.md) for the tag scheme). The run's `config.json` stamps the same commit.
**Command:** `experiments/run_growth.sh`, second block, with its shared settings written out:

```bash
python experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --cold-set retention_games=5 --warm-set retention_games=5 \
  --cold-config 'neural.hidden_layers=(16,)' --cold-set grow_on_promotion=8 --cold-set grow_patience=300 \
  --games 75 --workers 6 --seed 0 --extend-iterations 8000 --name growth_grow
```

**Why it exists:** the growing-network brief's fourth step. A network that starts big learns the first lesson slowly; one that starts small may lack the capacity for later ones. Net2WiderNet (Chen, Goodfellow and Shlens, 2016) adds units to a layer without changing what the network computes, so the curriculum progress earned so far is kept. Here the two cold learners start at a single hidden layer of 16 units and widen it by 8 at every promotion and after 300 iterations without a validation improvement, against the fixed 64-by-32 learners of [../growth_fixed/README.md](../growth_fixed/README.md), which ran the same lessons, seeds and settings just before. Every widening logs the KL divergence between the policy before and after it on 512 recent states, which is how the morph's function preservation is checked.
**Machine:** an 8-core Apple M1, 6 workers, 7.6 hours of wall clock (2026-09-10 05:16 to 12:54), no sleep stalls.
**Files here:** [report.md](report.md), [gifs/index.md](gifs/index.md), [analysis/stats.md](analysis/stats.md), [behaviour/behaviour.md](behaviour/behaviour.md), [retention/retention.md](retention/retention.md), [topology/growth_events.md](topology/growth_events.md) (every widening, with its reason and KL), [topology/reinforce.png](topology/reinforce.png) and [topology/ppo.png](topology/ppo.png) (hidden width over training), [results.csv](results.csv), [summary.json.gz](summary.json.gz), [config.json](config.json), the charts.

## What was run

Two cold variants, `reinforce` and `ppo`, from random weights on the cold-start settings, on the combat lessons with the default reward, at hidden shape `(16,)` with `grow_on_promotion=8` and `grow_patience=300`. 150 iterations first, then up to 8,000 more until the win criterion, then the 75-game tournament. No imitation and no warm starts: the fixed run supplies those.

## Where each variant got to

| variant | criterion | iterations | hours | final shape | widenings | lessons (iterations spent on each) | entropy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | **yes, at 4,385** | 4,385 | 5.4 | (128,) | 14 (5 on plateaus) | survive 402, rules 144, hunt passive 5, hunt aggressive 5, beat 1 694, beat 3 723, beat 7 869, beat 11 502, beat 23 972, generalise 69 | 2.67 to 1.01 |
| ppo | **yes, at 1,354** | 1,354 | 2.0 | (96,) | 10 (1 on a plateau) | survive 25, rules 31, hunt passive 166, hunt aggressive 5, beat 1 15, beat 3 24, beat 7 113, beat 11 109, beat 23 294, generalise 572 | 2.67 to 0.89 |

**Both grown learners earned every promotion.** Neither lesson was forced by the patience, where the fixed cold REINFORCE was pushed through two. The grown REINFORCE took 694 to 972 iterations on each of the five opponent lessons, always under the 1,000 bar, and 4,385 in all against the fixed learner's 2,680. The grown PPO met the criterion at 1,354, 75 iterations before the fixed one, but spent 166 iterations on hunt 1 passive where the fixed learner spent 5.

![Lesson per iteration](curriculum_by_method.png)

## How the networks grew

![REINFORCE hidden width](topology/reinforce.png)
![PPO hidden width](topology/ppo.png)

| variant | widenings | on promotion | on plateau | KL range over the widenings | width at the criterion |
| --- | --- | --- | --- | --- | --- |
| reinforce | 14 | 9 | 5 (iterations 379, 1,033, 1,645, 3,863, 4,282) | 7.5e-08 to 8.5e-07 | 128 |
| ppo | 10 | 9 | 1 (iteration 1,085) | 8.1e-08 to 6.2e-07 | 96 |

**The morphs preserved the policy.** Across all 24 widenings the KL divergence between the policy before and after, on 512 states the learner had just seen, stayed below one part in a million, which is the size of the symmetry-breaking noise the morph adds on purpose. No widening moved the validation win rate or the survival in the five iterations after it in a way the surrounding noise does not. The full table is [topology/growth_events.md](topology/growth_events.md); it is rebuilt from the learning rows, because the run's event log keeps only its last 500 lines and the earlier growth events scrolled out of it.

**Growth on plateau fired six times**, five of them for REINFORCE, at the stalls the fixed learner would have sat through unchanged. Whether the extra units are what ended those stalls cannot be told from one seed; the REINFORCE stalls on beat 1 to beat 23 ended 100 to 400 iterations after each widening, which is also how long the fixed learner's earned promotions took.

**The grown PPO ended at 96 units in one layer, the same count as the fixed learner's 64 plus 32 in two.** The grown REINFORCE ended at 128. Normalised entropy (entropy as a share of the maximum for the allowed menu) fell from 0.96 to 0.36 for REINFORCE and 0.32 for PPO over the run.

## The tournament (75 games each)

| rank | variant | wins / 75 | win rate | 95% Wilson interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | ppo (grown) | 12 | 0.160 | 0.094 to 0.259 | 289 | 0.06 |
| 2 | reinforce (grown) | 7 | 0.093 | 0.046 to 0.180 | 237 | 0.04 |

![Tournament win rate with intervals](analysis/tournament_win_rate_ci.png)

Against the fixed cold learners of the run before, on the same 75 seeds (Fisher exact, two-sided): grown PPO 12 against fixed 8, p = 0.47; grown REINFORCE 7 against fixed 17, p = 0.043. So on this seed growing did not help PPO in a way the tournament can see, and it cost REINFORCE: the fixed learner that was forced through two lessons won more games than the grown one that earned all of them. Against experiment 2's cold PPO on the plain lessons (12 of 75 after 1,761 iterations), the grown PPO matches it exactly after 1,354.

## How the champions behave (30 replayed games each)

| variant | kills per copy | survival | attack share, most alive | attack share, final few | attack or flee when hurt | when healthy | first attack (decision) | attacked share | deaths from thirst or hunger |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| reinforce | 0.06 | 236 | 0.000 | 0.010 | 0.02 (110 decisions) | 0.00 (5,614) | 387 | 0.04 | 0.71 |
| ppo | 0.08 | 290 | 0.000 | 0.007 | 0.02 (214) | 0.00 (3,338) | 403 | 0.06 | 0.51 |

Both are survivors, not fighters, like the fixed cold learners: an attack in one of 100 to 150 decisions among the final few, none with most of the field alive, and a first attack around decision 400. The grown REINFORCE lost 71 percent of its copies to thirst or hunger, 103 of them to starvation in 30 games, the highest need-death share of any champion in the experiment so far; it survives the arena and then starves in it. The grown PPO outlived every champion of the fixed run (290 ticks against 274 for the fixed cold PPO).

![Attack share by field size](behaviour/attack_by_field.png)
![Fight or flight](behaviour/fight_or_flight.png)

## Retention

Five greedy games per lesson after every promotion ([retention/retention.md](retention/retention.md)); read the caution in the fixed run's page about the replay being harsher than the promotion measure.

- **The survival replays rose across the widenings rather than falling.** Survive climbed from 0.15 to 0.71 (REINFORCE) and 0.20 to 0.79 (PPO) across the promotions, and the rules lesson from 0.22 to 0.41 and 0.21 to 0.54, while the network was widened ten to fourteen times. Survive stood below its 0.6 bar at most checks for both (7 of 9 and 8 of 9), as it did for the fixed cold learners, and REINFORCE's replay dipped from 0.62 at iteration 2,841 to 0.41 at 3,343; no drop in either panel lines up with a widening, and the KL numbers say the widenings themselves changed nothing, but one seed of five-game replays cannot rule forgetting out.
- **Hunting stayed weak in greedy play**, as for the fixed learners: hunt 1 passive between 0.0 and 0.6 at every promotion for both, and the grown PPO's aggressive lesson fell to 0.0 at its last promotion.
- **Win-rate lessons drift in steps of 0.2** on five games; no grown learner shows the across-the-board collapse the fixed run's warm PPO did.

## Learning curves

![Survival, smoothed](analysis/survival_smoothed.png)
![Validation win rate, smoothed](analysis/val_win_smoothed.png)
![Entropy, smoothed](analysis/entropy_smoothed.png)

| variant | survival slope per 100 iterations | entropy slope per 100 |
| --- | --- | --- |
| reinforce (4,385) | +2.9 (p = 0) | -0.031 (p = 0) |
| ppo (1,354) | +1.7 (p = 4e-06) | -0.052 (p = 4e-183) |

## The champions in action

One tournament game per champion, seed 50000 ([gifs/index.md](gifs/index.md)).

| champion | game | on seed 50000 |
| --- | --- | --- |
| ppo | ![ppo](gifs/ppo.gif) | no win; 329 ticks; 0 kills |
| reinforce | ![reinforce](gifs/reinforce.gif) | no win; 236 ticks; 0 kills |

## Cost

| variant | seconds per iteration | hours | note |
| --- | --- | --- | --- |
| reinforce | 4.4 | 5.4 | 16 episodes per epoch; 5 retention games per promotion |
| ppo | 5.4 | 2.0 | 16 episodes per epoch |

A widening itself costs nothing visible: the 512-state KL check and the copy of the optimiser's moments take under a second. The small network did not make iterations cheaper either; the simulation, not the network, sets the cost (4.4 and 5.4 seconds per iteration here against 3.6 and 5.5 for the fixed learners).

## Gotchas

- **One seed.** The two comparisons that look like findings, grown PPO 12 against fixed 8 and grown REINFORCE 7 against fixed 17, rest on one training seed each; only the second is significant at 0.05, and a second seed could reverse either.
- **Growing did not make a fighter.** The question this run answers is whether growth keeps what was learned (it does) and whether a small start hurts (not for PPO, yes for REINFORCE on this seed), not whether more capacity teaches hunting.
- **Deepening was not exercised.** `deepen` is ReLU-only and the project's activation is tanh, so every growth event here is a widening of the one hidden layer.
- **The event log is capped at 500 lines**, so a run with thousands of iterations loses its early events; the learning rows keep the shape and the KL per iteration, and the table here is built from those.
