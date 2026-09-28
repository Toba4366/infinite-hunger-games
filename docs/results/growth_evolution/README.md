# Results: the genetic algorithm cold and warm on the combat lessons (experiment 4, block 4b, rebuilt)

**Run:** `results/growth_evolution_plain_20260921_201156` (this folder keeps the rebuilt numbers, the statistics, the behaviour report, the retention matrices and the GIFs; the run never wrote its own report or charts, see below).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0); the run's `config.json` stamps `0e0ae10`, a docs commit on top of it with no source change.
**Command:** `experiments/run_growth_followup.sh`, second run:

```bash
python experiments/run_comparison.py --methods imitation,genetic,neat --pairs --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --games 75 --workers 6 \
  --cold-set retention_games=5 --warm-set retention_games=5 --seed 0 --extend-iterations 8000 --name growth_evolution_plain
```

**Why it exists:** the control for the growth question on the evolutionary side, and the first run of the genetic algorithm on the fixed combat lessons: cold from random genomes, and warm from the imitation champion, with plain NEAT beside them. Experiments 2 and 3 had shown the genetic algorithm stalling on the survive lesson; this run asks whether the fixed lessons, the patience and a warm start change that.
**What happened to it:** the run crashed on 2026-09-23 at 21:11, at NEAT generation 3,459, after both genetic variants had run to their cap. The log shows the start of a Python traceback and nothing more, which is a process dying while formatting an error; the Mac's disk had under 400 MB free at the time and its swap was full. The block saved every finished champion but never ran its tournament, so `results.csv` and `summary.json` were rebuilt on 2026-09-28 with `experiments/tournament_from_champions.py`, the same way experiment 2's tournament was, on the same 75 seeds ([REBUILT.md](REBUILT.md)). NEAT's champion in the rebuild is its first-budget one, 150 generations; its full run is the plain run of [../growth_neat/README.md](../growth_neat/README.md).
**Machine:** an 8-core Apple M1, 6 workers, 49 hours from launch to the crash (2026-09-21 20:12 to 09-23 21:11).

## What was run

Four variants: `imitation` (the same 12-of-75 champion as in every run on seed 0), `genetic_cold` from random genomes, `genetic_warm` from the imitation champion, and `neat`; the combat lessons, 150 iterations then up to 8,000 more, five retention games per promotion. Genetic settings: population 48, the best five kept each generation, crossover rate 0.5, a tenth of the weights nudged by a tenth of their scale in every child, two rounds of six copies per genome per generation, the population's mean return as fitness.

## Where each variant got to

| variant | generations | hours | lessons (generations spent on each) | population survival share, first to last |
| --- | --- | --- | --- | --- |
| imitation | 70 | 0.04 | full field throughout; criterion at 70 | |
| genetic_cold | 8,150 | 13.5 | every lesson from survive to beat 11 forced at 1,000; on beat 23 at the cap | 0.13 to 0.18 |
| genetic_warm | 8,150 | 29.3 | survive 5, rules 5, **hunt 1 passive 1,000 (forced)**, hunt aggressive 11, then beat 1 to beat 23 forced at 1,000 each, 2,129 on generalise | 0.81 to 0.15 |
| neat | 150 then 3,459 of the extension, lost in the crash | 0.2 | survive at the crash, 1,000 forced twice by then | 0.13 |

**The cold genetic algorithm learned nothing in 8,150 generations.** Its survival share went from 0.13 to 0.18 and every promotion was forced. Experiment 2's cold GA never left the survive lesson in 3,990 generations on the plain lessons, reaching a survival share of 0.39 against the bar of 0.6; here it did not pass it in 1,000, and nothing later either.

**The warm start lost the champion's skill within its first thousand generations, and the lesson change is what triggered it.** The warm population started at the imitation champion's level, survival 0.76 to 0.81 on the empty survive arena, and passed survive and the rules in five generations each. On the first generation of hunt 1 passive its survival share was 0.26, not because anything had changed in the population but because the lesson had: a 60-by-60 arena with one opponent and six copies of a hunter that attack each other. It stayed at roughly 0.21 to 0.29 for the whole thousand generations and never found a genome that did better, and the retention replays show what happened to the champion meanwhile: on the empty survive arena it scored 0.78 at generation 4, 0.67 at 9, and 0.17 at 1,009, the cold population's level. Forty-three of every forty-eight genomes take a large random step each generation, only five are kept unchanged, and a fitness that punishes the champion's one strength gave selection nothing to keep. From there the warm run behaved exactly like the cold one.

![Warm GA retention](retention/genetic_warm_20260923_163258.png)

## The tournament (75 games each, rebuilt from the saved champions)

| variant | wins / 75 | win rate | 95% Wilson interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- |
| imitation | 12 | 0.160 | 0.094 to 0.259 | 174 | 0.64 |
| genetic_cold | 0 | 0.000 | 0.000 to 0.049 | 113 | 0.01 |
| genetic_warm | 0 | 0.000 | 0.000 to 0.049 | 114 | 0.01 |
| neat (first-budget champion) | 0 | 0.000 | 0.000 to 0.049 | 97 | 0.01 |

Experiment 3's genetic algorithm with a survival fitness, 16 hidden nodes and three rounds per generation also won none of 75; so did experiment 2's on the plain lessons.

## How the champions behave (30 replayed games each)

| variant | kills per copy | survival | first attack (decision) | attacked share | deaths from thirst or hunger | of which dehydration |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | 0.67 | 179 | 97 | 0.58 | 0.22 | 37 of 180 |
| genetic_cold | 0.01 | 111 | 49 | 0.01 | 0.76 | 87 of 180 |
| genetic_warm | 0.00 | 116 | never | 0.00 | 0.78 | 93 of 180 |

Both genetic champions die of thirst before the field reaches them: three quarters of their copies to dehydration or starvation, against one in five for the teacher the warm one started from. The warm champion never attacked in 30 games. The NEAT first-budget champion is not in the behaviour report, which reads only the final champions.

## Retention

Five greedy games per lesson after every promotion ([retention/retention.md](retention/retention.md)). The cold GA's survive replay sat between 0.13 and 0.18 at all eight promotions. The warm GA's is the run's one clear measurement: 0.78, 0.67, then 0.17 and 0.14 to 0.20 for the rest of the run, the drop landing in the thousand generations on the first hunting lesson.

## The champions in action

One tournament game each, seed 50000 ([gifs/index.md](gifs/index.md)): imitation, no win, 230 ticks, 4 kills; genetic_cold, no win, 125 ticks, 0 kills; genetic_warm, no win, 141 ticks, 0 kills.

## Cost

| variant | seconds per generation | hours |
| --- | --- | --- |
| genetic_cold | 6.0 | 13.5 |
| genetic_warm | 12.9 | 29.3 |

The warm run's generations were slower because its copies reached the later lessons, with more opponents to simulate, from the start.

## Gotchas

- **The tournament was rebuilt, not run by the comparison.** The champions are the ones the run saved; the games are the same 75 seeds every champion in the project has played; the criterion was judged from the learning rows as the comparison judges it. There is no generated report or learning-curve chart for this block.
- **The warm start's collapse is a measurement, not a guess:** the retention rows were written by the run at each promotion, before the crash.
- **What would change it** is on the experiment 6 list: one genome per game on common seeds, so the fitness is not a six-copy brawl on a small arena, and smaller mutation steps from a warm start. Frozen structure, which Cascade-NEAT has and the genetic algorithm does not, addressed the drift on the NEAT side and could be added here.
