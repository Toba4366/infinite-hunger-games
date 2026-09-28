# Results: NEAT plain, with a growing interface, and with cascade nodes (experiment 4, block 4b)

**Runs:** three folders, `results/growth_neat_plain_20260928_050759`, `results/growth_neat_interface_20260923_211155` and `results/growth_neat_cascade_20260924_130459`; each run's artefacts are under [plain/](plain/), [interface/](interface/) and [cascade/](cascade/) (report, numbers, statistics, behaviour report, retention matrix, topology plots, GIF).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0); every run's `config.json` stamps `8fbef8c`, a docs commit on top of it with no source change.
**Commands:** the interface and cascade runs are the third and fourth runs of `experiments/run_growth_followup.sh`; the plain run is the same call without the interface flags, run by hand after the evolution block crashed (see [../growth_evolution/README.md](../growth_evolution/README.md)):

```bash
python experiments/run_comparison.py --methods neat --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 \
  --cold-set retention_games=5 --warm-set retention_games=5 --seed 0 --extend-iterations 8000 --name growth_neat_plain
# interface: --curriculum lessons_full --cold-set growing_interface=True --name growth_neat_interface
# cascade:   --curriculum lessons_full --cold-set growing_interface=True --cold-set cascade=True --name growth_neat_cascade
```

**Why it exists:** the growing-network brief's second and third steps, on the evolutionary side of the growth question. Plain NEAT starts every genome fully connected, 50 inputs to 16 outputs, 816 connections, and evolves structure from there. The growing interface starts it on the masked survive lesson's 21 inputs and 12 actions, 264 connections, and unlocks the rest of the interface at each promotion with zero weights, so a lesson's new senses and actions arrive when the lesson does. Cascade-NEAT adds one more rule: at each promotion the structure that earned the earlier lessons is frozen, and a new cascade node, connected to everything and trainable, is added on top, the neuroevolution version of cascade-correlation and progressive networks. The question is whether either of those growth rules lets NEAT learn the combat lessons where plain NEAT cannot.
**Machine:** an 8-core Apple M1, 6 workers; 11.7, 15.9 and 17.3 hours of wall clock for the plain, interface and cascade runs, of which 11.6, 15.7 and 17.1 were training and the rest the tournament.

## What was run

One `neat` variant per run, from a minimal population, on the combat lessons (the interface and cascade runs on `lessons_full`, the same lessons with the per-lesson masks that the growing interface follows), lesson patience 1,000, 150 generations then up to 8,000 more until the win criterion, five retention games per promotion, then the 75-game tournament. Population 48, six copies of each genome per game, one round per generation.

## Where each run got to

| run | generations | hours | lessons (generations spent on each) | hidden nodes | enabled connections | trainable | population survival share, first to last |
| --- | --- | --- | --- | --- | --- | --- | --- |
| plain | 8,150 | 11.6 | every lesson from survive to beat 11 forced at 1,000; on beat 23 at the cap | 0 to 185 | 816 to 423 | all | 0.13 to 0.14 |
| growing interface | 8,150 | 15.7 | the same: every lesson forced, on beat 23 at the cap | 0 to 235 | 264 to 483 | all | 0.13 to 0.13 |
| cascade | 8,150 | 17.1 | every lesson forced except hunt 1 aggressive (10 generations); reached generalise with 140 generations left | 0 to 138 | 264 to 1,823 | 264 to 187 | 0.13 to 0.15 |

**None of the three learned a lesson.** In 24,450 generations across the three runs, one promotion was earned, hunt 1 aggressive in the cascade run, where the aggressive opponent walks into the copies. Every other promotion was the 1,000-generation patience moving the population on. The population's survival share, 0.13 at the first generation of each run, peaked at 0.17, 0.17 and 0.20 in single generations of the plain, interface and cascade runs against the survive lesson's bar of 0.6, and the earlier plain run that crashed at generation 3,459 showed the same flat line before it died.

**The growth rules did what they were built to do, and it made no difference.** The growing interface started at 264 connections and unlocked the rest lesson by lesson; the cascade run's plot shows the steps at every promotion, and its champion ends with 135 hidden nodes, 1,830 enabled connections and a chain of cascade nodes fifteen deep, of which only 187 connections were ever trainable at the end, since everything older was frozen. Plain NEAT went the other way: its disable mutations pruned the fully connected start from 816 to 423 enabled connections while adding 185 hidden nodes.

![Plain NEAT topology over training](plain/topology/topology.png)
![Growing-interface topology over training](interface/topology/topology.png)
![Cascade topology over training](cascade/topology/topology.png)

**Speciation collapsed in all three runs.** NEAT protects new structure by grouping genomes into species and adjusting a compatibility threshold to hold a target number of them, eight here. In every run the threshold fell to its floor of 0.5 within the first generations and stayed there, and the population still counted as one species (two, briefly, in the interface run). With one species there is no niche protection: a genome that adds a node competes at once with the whole population, which is the situation NEAT's speciation exists to prevent. The distance measure between genomes is too small for this genome size, or the floor is too high; either way the three runs evolved as a single elitist population, and that is the first thing to fix before NEAT is judged on these lessons.

![Lesson per generation, plain](plain/curriculum_by_method.png)

## The tournament (75 games each)

| run | wins / 75 | 95% Wilson interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- |
| plain | 0 | 0.000 to 0.049 | 82 | 0.01 |
| growing interface | 0 | 0.000 to 0.049 | 79 | 0.02 |
| cascade | 0 | 0.000 to 0.049 | 103 | 0.01 |

For comparison, the imitation teacher wins 12 of 75 and lives 174 ticks; experiment 3's NEAT with a survival fitness lived 96 ticks and won none.

## How the champions behave (30 replayed games each)

| run | kills per copy | survival | first attack (decision) | deaths from thirst or hunger | of which dehydration | copies alive at the cutoff |
| --- | --- | --- | --- | --- | --- | --- |
| plain | 0.00 | 84 | never | 0.72 | 122 of 180 | 0.000 |
| growing interface | 0.03 | 80 | 57 | 0.77 | 137 of 180 | 0.000 |
| cascade | 0.00 | 104 | 116 | 0.62 | 74 of 180 | 0.000 |

All three champions die of thirst in the first days. The cascade champion lives a little longer and drinks a little more, which is the difference between its 103 ticks and the others' 80; none of the three ever reaches a state the behaviour report could score for fighting or fleeing.

## Retention

Five greedy games per lesson after every promotion. The survive replay, the one lesson these runs might have kept, went from 0.16 to 0.12 for plain, 0.23 to 0.12 for the interface, and held between 0.20 and 0.23 across all nine promotions for the cascade run. The frozen structure did keep what little the cascade population had, while the two unfrozen runs drifted downward. Hunt 1 passive replays at 0.0 to 0.4 everywhere, zero to two games with a kill in five; hunt 1 aggressive replays at 0.4 to 0.8, because the aggressive opponent walks into the copies, the same reason the cascade run earned that one promotion.

## The champions in action

One tournament game each, seed 50000: plain, no win, 83 ticks, 0 kills ([plain/gifs/neat.gif](plain/gifs/neat.gif)); growing interface, no win, 77 ticks, 0 kills ([interface/gifs/neat.gif](interface/gifs/neat.gif)); cascade, no win, 130 ticks, 0 kills ([cascade/gifs/neat.gif](cascade/gifs/neat.gif)).

## Cost

| run | seconds per generation | hours | note |
| --- | --- | --- | --- |
| plain | 5.1 | 11.6 | |
| growing interface | 6.9 | 15.7 | |
| cascade | 7.5 | 17.1 | 1,823 connections to evaluate by the end |

## Gotchas

- **This is a negative result about NEAT as configured, not about growth.** With one species, no lesson learned and no champion outliving the first days, the runs cannot say whether a growing interface or frozen structure helps a population that is learning; the speciation collapse has to be fixed and the runs repeated before that question is open.
- **The plain run is a rerun.** The evolution block's plain NEAT crashed with the block at generation 3,459; this run is the same call started on 2026-09-28 after the follow-up finished, so its code stamp matches the other two and its seed is the same.
- **The interface starts at 264 connections, not 100.** The launcher's comment said 100; 21 inputs by 12 actions plus 12 bias links is 264.
- **The evolution arm of experiment 6** evaluates one genome per game on common seeds instead of six copies in one game, which removes the six-copy noise from the fitness these runs selected on.
