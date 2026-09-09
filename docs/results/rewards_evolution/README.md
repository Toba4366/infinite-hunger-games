# Results: evolution with a survival fitness and a smaller network (experiment 3, block 3)

**Run:** `results/rewards_evolution_20260908_164246` (the `results/` folder is not in the repo; this folder keeps the report, the numbers, the analysis, the behaviour report and the charts).
**Code:** git tag `exp3-rewards` plus one commit (`54a9856`, which added `experiments/analyze_behaviour.py`; no module the run imports changed).
**Command:** `experiments/run_rewards.sh`, third block:

```bash
python experiments/run_comparison.py --methods genetic,neat --curriculum lessons \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 3000 \
  --cold-set genetic.kills_weight=0 --cold-set genetic.days_weight=3 --cold-set rounds_per_generation=3 \
  --config "neural.hidden_layers=(16,)" \
  --games 75 --workers 6 --seed 0 --name rewards_evolution
```

**Why it exists:** in experiment 2 the genetic algorithm and NEAT never left the survive lesson: the GA's copies reached a survival share of 0.39 in 3,990 generations and NEAT's 0.20 in 4,375, against a bar of 0.6, while NEAT grew 105 hidden nodes. This block gives evolution the levers the second paper proposed: a fitness that is the lesson's own metric (days survived weighted 3, kills weighted 0, so the GA is selected for what the lesson judges), a smaller search space (16 hidden nodes for the GA's network instead of 64 and 32), and three rounds of games per generation instead of one, so fitness is less noisy. The plain lessons, not the combat lessons, because neither method had reached a lesson with opponents.
**Machine:** an 8-core Mac, 6 workers, 13.9 hours of wall clock (2026-09-08 16:42 to 2026-09-09 06:33), no sleep stalls.
**Files here:** [report.md](report.md), [gifs/index.md](gifs/index.md), [analysis/stats.md](analysis/stats.md), [behaviour/behaviour.md](behaviour/behaviour.md), [results.csv](results.csv), [summary.json.gz](summary.json.gz), [config.json](config.json), and the run's charts.

## What was run

Two variants, both cold (NEAT has no warm start, and the GA's warm start was not repeated). Population 48; 150 generations first, then up to 3,000 more; the 75-game tournament at the end.

## Where each variant got to

| variant | criterion | generations | of which extension | hours | lesson | survival share, first 50 | last 50 | entropy | topology at the end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| genetic | no | 3,150 | 3,000 (the cap) | 6.1 | survive, never promoted | 0.13 | 0.22 | 1.78 to 0.75 | 16 hidden nodes (fixed) |
| neat | no | 3,150 | 3,000 (the cap) | 7.6 | survive, never promoted | 0.14 | 0.17 | 1.84 to 0.76 | 99 hidden nodes, 694 enabled connections, 1 species |

Neither method learned to drink. The GA's survival share climbed from 0.13 to 0.22 in 3,150 generations (slope +1.3 ticks per 100 generations, p = 0), a slower climb than experiment 2's 0.39 in 3,990 with the default fitness and the bigger network; NEAT's from 0.14 to 0.17, and it again grew a large hidden graph (99 nodes, 694 connections) without a behaviour to show for it, ending with a single species. Both entropies fell from 1.8 to 0.75, so the populations converged, on policies that die of thirst.

![Lesson per iteration](curriculum_by_method.png)

## The tournament (75 games each)

| variant | wins / 75 | win rate | 95% Wilson interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- |
| genetic | 0 | 0.000 | 0.000 to 0.049 | 110 | 0.00 |
| neat | 0 | 0.000 | 0.000 to 0.049 | 102 | 0.00 |

The imitation champion survives 174 ticks on the same games. In 30 replayed games each, 82 of the GA champion's 180 deaths and 82 of NEAT's were dehydration, a further 37 and 42 the arena hazard; the GA champion never chose attack or flee in 30 games, and NEAT's copies fled 42 times and never attacked.

![Tournament win rate with intervals](analysis/tournament_win_rate_ci.png)

## Learning curves

![Survival, smoothed](analysis/survival_smoothed.png)
![Entropy, smoothed](analysis/entropy_smoothed.png)

| variant | survival slope per 100 generations | entropy slope per 100 |
| --- | --- | --- |
| genetic (3,150) | +1.3 (p = 0) | -0.003 (p = 1e-18) |
| neat (3,150) | +0.9 (p = 0) | -0.025 (p = 0) |

## The champions in action

One tournament game per champion, seed 50000 ([gifs/index.md](gifs/index.md)).

| champion | game | on seed 50000 |
| --- | --- | --- |
| genetic | ![genetic](gifs/genetic.gif) | no win; 89 ticks; 0 kills |
| neat | ![neat](gifs/neat.gif) | no win; 113 ticks; 0 kills |

## Cost

| variant | seconds per generation | hours |
| --- | --- | --- |
| genetic | 7.0 | 6.1 |
| neat | 8.6 | 7.6 |

Three rounds per generation triple the games; 48 genomes times 3 rounds is 144 games a generation, 7 to 9 seconds on 6 workers.

## What this block settles

The two levers did not move evolution off the first lesson. A survival fitness, a smaller network and less noisy fitness left the GA below where the default settings had taken it, and NEAT's complexification again added structure without skill. The remaining explanations are the ones the neuroevolution brief names: the 816-connection interface NEAT starts from, and the credit each genome gets from six copies over a whole game. The growing-interface and cascade variants of NEAT, drafted for 0.9.0, test the first; the reward horizon sweep tests the second for the gradient methods.

## Gotchas

- **The GA's warm start was not run**, so this block cannot say whether the survival fitness helps a population seeded from the imitation champion.
- The other blocks: [rewards_farsighted](../rewards_farsighted/README.md) and [rewards_shaped](../rewards_shaped/README.md). The paper covering all three is [../rewards_farsighted/paper.md](../rewards_farsighted/paper.md).
