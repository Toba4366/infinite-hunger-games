# Results: every method through the lesson curriculum, trained to graduation

**Run:** `results/lessons_methods_20260903_201917` (the `results/` folder is not in the repo; this folder keeps the numbers, the analysis and the charts).
**Code:** git tag `exp2-lessons` (see [../README.md](../README.md) for the tag scheme); the tournament was rebuilt on `exp2-lessons-completion`.
**Command:** `experiments/run_lessons.sh`, first block:

```bash
python experiments/run_comparison.py --methods imitation,genetic,neat,reinforce,ppo --pairs --curriculum lessons \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 16000 --extend-hours 14 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --games 75 --workers 6 --seed 0 --name lessons_methods
```

**Machine:** an 8-core Mac, 6 workers, 60 hours of wall clock (2026-09-03 20:19 to 2026-09-06 08:42).
**How it ended:** the kernel killed the process for memory after cold REINFORCE's extension had been saved and before the two PPO extensions and the tournament. Every trainer kept an 8 MB showcase recording per iteration; the comparison no longer asks for them (`CHANGELOG.md`, Unreleased). The tournament and the results table were rebuilt from the saved champions with `experiments/tournament_from_champions.py` on the same seeds the run would have used; [REBUILT.md](REBUILT.md) records that. The PPO pair and the sizes block are being trained again on the fixed code by `experiments/run_lessons_completion.sh` and will get their own page.
**Files here:** [paper.md](paper.md) (the write-up as a research paper), [gifs/index.md](gifs/index.md) (one tournament game per champion as a GIF), [analysis/stats.md](analysis/stats.md) (intervals, tests and trends), [results.csv](results.csv) (every number, with a `champion_from` column saying which folder each champion came from), [summary.json.gz](summary.json.gz) (every learning row of every variant, gzipped: 18,000 iterations), [config.json](config.json) (the exact configuration), [curriculum_by_method.png](curriculum_by_method.png) (the lesson each variant was on, per iteration).

## What was run

Eight variants. `imitation` trains against the full field (no curriculum). Every other variant climbs the **lesson curriculum**: survive alone (no opponents, no circle, no gifts; promoted when six copies survive 60 percent of the game over five iterations), survive the rules (circle and sponsors on; 30 percent), then beat 1, 3, 7, 11 and 23 voting opponents (promoted on a majority of validation wins), then generalise (23 opponents with the layout, the shape and the rules varying per game). `_cold` starts from random weights with the settings the sensitivity sweep chose for cold starts (16 episodes per epoch, entropy bonus 0.001, and learning rate 3e-3 for REINFORCE); `_warm` starts from the imitation champion with the defaults. Champions are ranked by lesson reached, then validation wins, then score.

Each variant trained for up to 150 iterations, stopping once it won a majority of its validation games over five iterations played on the last lesson (the **win criterion**). Any variant still short of that then kept training, with the same weights or population, for up to 16,000 more iterations or 14 hours, in order, after the others had finished. Every champion then played the same 75 seeded games, greedily, with six copies among 24.

## Where each variant got to

| variant | reached the criterion | iterations | of which extension | hours | last lesson reached (first iteration on each lesson) | champion from |
| --- | --- | --- | --- | --- | --- | --- |
| imitation | yes, at 70 | 70 | 0 | 0.05 | full field throughout | final |
| reinforce_warm | yes, at 52 | 52 | 0 | 0.04 | generalise (rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 20, beat 11 at 30, beat 23 at 35, generalise at 45) | final |
| reinforce_cold | no | 7,296 | 7,146 | 14.5 | generalise (rules 122, beat 1 at 184, beat 3 at 859, beat 7 at 1,149, beat 11 at 3,462, beat 23 at 3,629, generalise at 3,799) | final |
| genetic_warm | no | 2,270 | 2,120 | 15.2 | beat 3 (rules 5, beat 1 at 10, beat 3 at 15; stuck there for 2,255 generations) | final |
| genetic_cold | no | 3,990 | 3,840 | 14.8 | survive (survival share 0.13 to a best of 0.39 against a bar of 0.6) | final |
| neat | no | 4,375 | 4,225 | 14.5 | survive (share 0.13 to 0.20; 105 hidden nodes and 674 connections by the end) | final |
| ppo_warm | no | 150 | 0 (never ran) | 0.1 | beat 23 (rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 20, beat 11 at 45, beat 23 at 51) | first budget |
| ppo_cold | no | 150 | 0 (never ran) | 0.2 | beat 3 (rules 17, beat 1 at 50, beat 3 at 146) | first budget |

The hours of the four extended variants are wall-clock caps and include the swap thrash the run itself caused (see the paper's limitations) and, for cold REINFORCE, two overnight sleeps of 17 and 7 minutes.

![Lesson reached per iteration](curriculum_by_method.png)

## The tournament (rebuilt from the saved champions, 75 games each)

| rank | variant | wins / 75 | win rate | 95% Wilson interval | mean score | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | reinforce_warm | 22 | 0.293 | 0.202 to 0.404 | 0.93 | 251 | 0.64 |
| 2 | imitation | 12 | 0.160 | 0.094 to 0.259 | -0.36 | 174 | 0.64 |
| 3 | reinforce_cold | 7 | 0.093 | 0.046 to 0.180 | 1.16 | 256 | 0.03 |
| 4 | ppo_warm (first budget) | 2 | 0.027 | 0.007 to 0.092 | 0.19 | 203 | 0.06 |
| 5 | ppo_cold (first budget) | 1 | 0.013 | 0.002 to 0.072 | -0.85 | 149 | 0.02 |
| 6 | genetic_warm | 0 | 0.000 | 0.000 to 0.049 | -1.15 | 112 | 0.02 |
| 7 | genetic_cold | 0 | 0.000 | 0.000 to 0.049 | -1.08 | 117 | 0.00 |
| 8 | neat | 0 | 0.000 | 0.000 to 0.049 | -1.28 | 103 | 0.01 |

![Tournament win rate with intervals](analysis/tournament_win_rate_ci.png)

Warm REINFORCE beat cold REINFORCE (22 against 7, Fisher p = 0.003) and the three evolutionary champions (p = 0.0003 each); its 22 wins against imitation's 12 is not significant (p = 0.08). Cold REINFORCE's 7 wins are the first tournament wins by any cold start in this project; against imitation's 12 the difference is not significant (p = 0.33). The full tables are in [analysis/stats.md](analysis/stats.md).

## Learning curves

![Survival, smoothed](analysis/survival_smoothed.png)
![Validation win rate, smoothed](analysis/val_win_smoothed.png)
![Entropy, smoothed](analysis/entropy_smoothed.png)
![Score, smoothed](analysis/score_smoothed.png)

## Cost

| variant | seconds per iteration | hours |
| --- | --- | --- |
| imitation | 2.5 | 0.05 |
| reinforce_warm | 2.6 | 0.04 |
| ppo_warm | 3.3 | 0.1 |
| ppo_cold | 4.8 | 0.2 |
| reinforce_cold | 7.1 | 14.5 |
| neat | 12.0 | 14.5 |
| genetic_cold | 13.4 | 14.8 |
| genetic_warm | 24.1 | 15.2 |

The per-iteration figures of the extended variants are inflated by the swap thrash; cold REINFORCE's iterations took 3 to 5 seconds when the machine was healthy and 12 to 23 when it was not.

## In brief

- The lesson curriculum did what it was built for: a cold policy-gradient learner graduated seven of the eight lessons from random weights (survive at 121, the rules at 183, beat 1 at 858, beat 3 at 1,148, beat 7 at 3,461, beat 11 at 3,628, beat 23 at 3,798) and then won 7 of 75 tournament games. The first experiment's cold starts never left the first rung and won nothing.
- Warm REINFORCE graduated everything in 45 iterations and met the criterion at 52; its champion won 22 of 75, up from 13 in the first experiment (Fisher p = 0.12, so not a demonstrated improvement).
- Neither evolutionary method learned to drink in 4,000 generations: the GA's copies reached a survival share of 0.39 against the 0.6 bar, NEAT's 0.20 while growing 105 hidden nodes. The warm GA reached beat 3 in 15 generations on inherited instincts and did not pass it in 2,255 more.
- Cold REINFORCE spent 3,497 iterations on generalise without meeting the criterion: it wins one validation game in two on the full field now and then, not five iterations in a row.
- The run itself caused the "stalls": 7 MB of showcase recordings per iteration across 18,000 iterations. Fixed for every later run.
