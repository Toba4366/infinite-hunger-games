# Lessons before opponents: can a tribute learn the game from scratch if it is taught one thing at a time?

*Experiment of 2026-09-03 to 2026-09-06. Run `lessons_methods_20260903_201917`, produced by `experiments/run_lessons.sh` on the code tagged `exp2-lessons`; the tournament was rebuilt from the saved champions on `exp2-lessons-completion` after the run's process was killed (section 2.8). Every number in this paper is in [results.csv](results.csv), [analysis/stats.md](analysis/stats.md) and [summary.json.gz](summary.json.gz); every chart is in this folder. The PPO extensions, which the killed process never reached, were trained again by `experiments/run_lessons_completion.sh` on `exp2-lessons-completion` and are reported in section 3.10 and on [../lessons_ppo/README.md](../lessons_ppo/README.md); the size comparison from the same script is in section 3.11 and on [../lessons_sizes/README.md](../lessons_sizes/README.md).*

## Abstract

The first paper found that no method learned to win this simulated Hunger Games from random weights: every cold start died of thirst on the first rung of an opponent curriculum, and only networks warm-started from an imitation copy of the hand-written voting brain ever won a tournament game. This paper tests the remedy it proposed, a **curriculum of lessons**: survive alone, survive the arena's rules, then beat 1, 3, 7, 11 and 23 opponents, then generalise across layouts and rules, with promotion on the skill each lesson teaches (survival share, then wins) and no timeouts. Five methods (imitation, a genetic algorithm, NEAT, REINFORCE and PPO), cold and warm, trained on it until they graduated or a budget of 16,000 iterations or 14 hours ran out, with the cold starts on the settings a sensitivity sweep had chosen for them. The central result is that the curriculum works for the policy gradient and not for evolution. Cold REINFORCE graduated seven of the eight lessons from random weights (the survival lesson at iteration 121, the full field at 3,798), spent its remaining 3,497 iterations on the last lesson without holding a majority of validation wins, and won 7 of 75 tournament games (95 percent Wilson interval 0.05 to 0.18), the first tournament wins by any cold start in this project (0 of 75 in the first experiment, Fisher p = 0.014). Warm REINFORCE graduated everything in 45 iterations, met the win criterion at 52 and won 22 of 75 (0.20 to 0.40), more than cold REINFORCE (p = 0.003) but not significantly more than imitation's 12 (p = 0.08). Neither evolutionary method learned to drink: the genetic algorithm's copies reached a survival share of 0.39 against the lesson's bar of 0.6 in 3,990 generations and NEAT's 0.20 in 4,375, while NEAT grew 105 hidden nodes and 674 connections that did nothing for survival. The warm genetic algorithm inherited enough to reach the beat-3 lesson in 15 generations and did not pass it in 2,255 more. Cold PPO, trained again after the failure described next, went further still: it graduated all eight lessons and met the win criterion at iteration 1,761 (2.6 hours), the first cold start to do so, and its champion won 12 of 75 (0.09 to 0.26), level with the imitation teacher, while warm PPO ran to its 16,150-iteration cap without holding the criterion and won 2 (p = 0.009 against cold). The original run ended when the kernel killed its process for memory, before the PPO extensions and the tournament: every trainer had kept an 8 MB showcase recording per iteration, and the "stalls" that had inflated the extended variants' wall-clock budgets for two days were that growth thrashing swap. The tournament reported here was replayed from the saved champions on the run's own seeds. We conclude that lessons ordered by skill let a gradient learner bootstrap from nothing, at a cost of two orders of magnitude more iterations than a warm start; that the last lesson and the win criterion are now the bottleneck; that evolution needs a smaller search space rather than more time; and that the run's failure was a bug of the harness, now fixed, not of the machine.

## 1. Introduction

### 1.1 Background

The video *Infinite Hunger Games* [1] builds a Hunger Games simulator one chapter at a time and gives every tribute a **voting brain**: eight hand-tuned weights that score "hunt", "drink", "eat", "loot", "flee" and "rest" every tick. This project re-implements the simulator in Python ([../../../README.md](../../../README.md)) and trains one neural network against copies of that brain with five methods. The first paper ([../full_methods/paper.md](../full_methods/paper.md)) compared them on an opponent curriculum borrowed from a PPO zombie-arena video [2]: one voting opponent, then 3, 7, 11 and 23. It found that imitation plus a small-step policy gradient (REINFORCE) produced the strongest tribute, that PPO's default update un-sharpened a warm-started policy, and that no cold start ever left the first rung: with 5,872 weights, a 50-value perception, a 16-way menu and a reward that pays for surviving, a random network cannot discover that it should walk to water before it dies of thirst on day three.

### 1.2 What changed since the first paper

Three things the first paper's limitations asked for ([../../CHANGELOG.md](../../../CHANGELOG.md), 0.7.0 and Unreleased).

**A curriculum of lessons.** `CurriculumConfig.lessons()` ([../../docs/training/common.md](../../training/common.md)) replaces the opponent ladder with eight lessons, each with its own roster, rules and promotion metric: *survive* (no opponents, no circle, no sponsor gifts; promoted when the learner's six copies survive at least 60 percent of the game, averaged over five iterations), *survive the rules* (circle and gifts on; 30 percent), *beat 1*, *beat 3*, *beat 7*, *beat 11* and *beat 23* (promoted on a majority of validation wins over five iterations), and *generalise* (23 opponents, with the spawn layout, the arena shape and the rules drawn per game from five variants). The two survival bars were measured, not guessed: six copies of the imitation champion survive 65 to 78 percent of a game alone and 30 to 40 percent once the circle is on, because the circle ends the game by driving the copies together; the first bar tried, 0.9, was unreachable even for the teacher.

**Stage-aware champions.** A trainer's champion is now the network with the highest (lesson reached, validation win rate, validation score), so an easy-rung policy can never displace one that played the full field; the first experiment's PPO champions had been chosen by score regardless of stage.

**Fair settings for cold starts.** The sensitivity sweep ([../sensitivity/README.md](../sensitivity/README.md)) showed that cold starts want 16 episodes per epoch, an entropy bonus of 0.001 and, for REINFORCE, a learning rate of 3e-3, while the defaults suit warm starts. `run_comparison.py` gained `--cold-set` and `--warm-set` so each side gets its own settings and the cold-against-warm question is not confounded by settings tuned for one side.

### 1.3 Research questions and hypotheses

1. **Does a curriculum of lessons let a cold start learn the game?** Hypothesis: yes for the gradient methods, because each lesson supplies a dense signal for one skill (survival share, then wins against one opponent) where the opponent ladder supplied only "did you win".
2. **How long does each method need to graduate, and does the warm start's advantage survive a curriculum that teaches survival first?** Hypothesis: warm starts still graduate faster, but the gap narrows, because the lessons supply what imitation used to supply.
3. **Does the lesson curriculum help evolution?** Hypothesis: partly; the survival lesson turns placement into a dense signal, but the search space is unchanged.
4. **Is a champion trained through the lessons stronger in the tournament than one trained through the ladder?** Compared against the first experiment's champions on the same 75 seeds.

## 2. Materials and methods

### 2.1 The simulator

`hunger_games` (version 0.7.0 plus the Unreleased changes named above), Python 3.11, numpy. Arena 120 by 120 cells of Perlin-noise terrain, 24 tributes, ring layout, chaos 0.5, `max_days` 24 (576 ticks; a draw if more than one tribute remains), circle on, sponsors on, cannon-and-sky knowledge of who is left. The perception is a 50-value vector and the menu has 16 items ([../../docs/perception.md](../../perception.md), [../../docs/actions.md](../../actions.md)).

### 2.2 The learner and its opponents

One network per method, six copies in learner slots spread around the roster, the rest voting tributes. A game is won when a copy is the sole survivor. Hidden layers 64 and 32 (5,872 weights), Xavier-uniform initialised, softmax over the menu ([../../docs/brain/neural.md](../../brain/neural.md)). On the survival lessons the roster is the six copies alone; on beat N it is the six copies plus N voting tributes.

### 2.3 The five methods and their settings

| Method | What is learned | Signal | Settings that differ from the first paper |
| --- | --- | --- | --- |
| Imitation | Weights, by supervised learning from the voting brain's choices | Cross-entropy against the teacher | none |
| Genetic algorithm | Weights, by selection, crossover and mutation over 48 genomes | Episode return of each genome as the learner | none |
| NEAT | Weights and topology, with species | Same | none |
| REINFORCE | Weights, by the policy gradient with a value baseline | The reward function of section 2.4 | cold: 16 episodes per epoch, entropy bonus 0.001, learning rate 3e-3 |
| PPO | As REINFORCE with the clipped surrogate, GAE and several passes per batch | Same | cold: 16 episodes per epoch, entropy bonus 0.001 |

### 2.4 The reward

Each tick alive earns 0.01; health lost costs 2 per full bar; thirst or hunger restored while below half earns 0.5 per bar; a kill earns 1; dying costs 3; winning earns 5; placing earns up to 2 in proportion to how late the copy went out; the discount is 0.98 ([../../docs/config.md](../../config.md), `RewardConfig`). Surviving to the cutoff is therefore worth about 5.8 before placement, which the first paper's discussion and a later reward-engineering brief both identify as the reason a trained policy hides; this experiment keeps the reward unchanged so that the curriculum is the only thing under test.

### 2.5 Curriculum, warm starts, criterion and extension

**Lessons.** As in section 1.2. Promotion needs the lesson's metric to average at least its bar over the last five iterations; there is no timeout. Every iteration also plays two greedy validation games on fixed seeds; the validation win rate is what promotion on the beat lessons and the win criterion are judged on.

**Warm and cold.** `_cold` starts from random weights; `_warm` from the imitation champion. NEAT has no warm start.

**Win criterion.** A variant stops when its validation win rate over the last five iterations, all played on the last lesson, reaches 0.5.

**Extension.** Every variant gets 150 iterations first. Any variant short of the criterion then continues, in order, with the same weights or population, for up to 16,000 more iterations or 14 hours of wall clock, after the others have finished. The first paper's extension was 1,000 iterations or two hours; the user asked for a budget large enough to see every method graduate or fail to.

### 2.6 The tournament

Every champion plays the same 75 games (seeds 50000 to 50074), greedily, with six copies among 24 on the base configuration. Recorded: win rate, mean return, mean ticks survived, kills per copy.

### 2.7 Statistics

95 percent Wilson intervals on every tournament win rate; two-sided Fisher exact tests between pairs of champions; straight-line slopes with p-values through survival, score, entropy and validation win rate against the iteration; all from `experiments/analyze_comparison.py` ([analysis/stats.md](analysis/stats.md)). Cross-experiment tests against the first paper's champions use the same Fisher test on the same 75 seeds. Learning curves are rolling means over 10 iterations.

### 2.8 Procedure, hardware and how the run ended

```bash
bash experiments/run_lessons.sh                       # started 2026-09-03 20:19
python experiments/tournament_from_champions.py results/lessons_methods_20260903_201917 --workers 6
python experiments/analyze_comparison.py results/lessons_methods_20260903_201917
python experiments/render_champions.py results/lessons_methods_20260903_201917 --step 4 --max-frames 300
```

One seed (0) per variant. An 8-core Mac, 6 worker processes. The first budgets took 3.5 hours; the extensions of the cold GA, the warm GA, NEAT and cold REINFORCE took 14 to 15 hours each; the process was killed by the kernel (signal 9) at 08:42 on 2026-09-06, 60 hours in, seconds after cold REINFORCE's final folder had been written and before the extensions of cold and warm PPO and the tournament.

The cause was found afterwards. Every trainer records one showcase game per iteration for the dashboard's training feed and keeps it in its history; a recording of a full game is 7.8 MB pickled, and the comparison holds every trainer's history until the end. The main process therefore grew by about 7 MB per iteration, 18,000 iterations in all; the machine's swap filled over two days, single iterations that took 3 to 5 seconds when the machine was healthy took 12 to 23 seconds and once 449, and the four 14-hour caps were spent partly on that thrash. `MethodComparison` now records showcases only when a run saves replays. The tournament and the results table were rebuilt from the saved champions with `experiments/tournament_from_champions.py` ([../../docs/experiments/tournament_from_champions.md](../../experiments/tournament_from_champions.md)), which replays the same 75 seeded games and judges the criterion from the learning rows by the comparison's own rule; the two PPO variants entered it with their first-budget champions, which [results.csv](results.csv) marks in its `champion_from` column.

## 3. Results

### 3.1 Data preparation

The raw outputs are one `learning.json` per variant (one row per iteration: mean score, validation score and win rate, entropy, survival, lesson, opponents, seconds) under `runs/`, with a `runs_first_budget/` snapshot for the extended variants, and the rebuilt `results.csv` and `summary.json`. Three things are cleaned or flagged. The rows of extended variants carry a `cumulative_seconds` that includes the wait for the other variants' first budgets; the tables use the trainers' own clocks. The PPO rows stop at 150 because their extensions never ran, and their champions are first-budget champions. The survival share on the survival lessons is `mean_length / 576`, computed from the rows, because the run's progress lines printed the validation win rate, which is 0 by construction on a lesson with no opponents.

### 3.2 Who graduated, and when

| variant | criterion | iterations | of which extension | hours | lessons passed (first iteration on the next lesson) |
| --- | --- | --- | --- | --- | --- |
| imitation | yes, 70 | 70 | 0 | 0.05 | full field throughout |
| reinforce_warm | yes, 52 | 52 | 0 | 0.04 | all seven: rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 20, beat 11 at 30, beat 23 at 35, generalise at 45 |
| reinforce_cold | no | 7,296 | 7,146 | 14.5 | all seven: rules 122, beat 1 at 184, beat 3 at 859, beat 7 at 1,149, beat 11 at 3,462, beat 23 at 3,629, generalise at 3,799; 3,497 iterations on generalise |
| ppo_warm | no | 150 | 0 | 0.1 | six: rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 20, beat 11 at 45, beat 23 at 51 |
| ppo_cold | no | 150 | 0 | 0.2 | three: rules 17, beat 1 at 50, beat 3 at 146 |
| genetic_warm | no | 2,270 | 2,120 | 15.2 | three: rules 5, beat 1 at 10, beat 3 at 15; then 2,255 generations on beat 3 |
| genetic_cold | no | 3,990 | 3,840 | 14.8 | none: survival share 0.13 to a best of 0.39 (bar 0.6) |
| neat | no | 4,375 | 4,225 | 14.5 | none: survival share 0.13 to 0.20; 105 hidden nodes, 674 connections |

![Lesson reached per iteration](curriculum_by_method.png)

*Figure 1. The lesson each variant was on, per iteration (the axis is linear to 200 and logarithmic beyond). The warm starts climb in the first 50 iterations; cold REINFORCE climbs the same ladder over 3,800; cold PPO's climb was cut at 150 by the kill; the cold GA and NEAT never leave the first lesson.*

The cold REINFORCE timeline is the experiment's main finding, so its shape deserves a closer look. The survival lesson took 121 iterations: the copies' survival share rose from 0.13 (dying of thirst on day three) to the 0.6 bar. The rules lesson took 62. The first opponent took 675 iterations, the next two 290, seven opponents 2,313, eleven only 167, and the full field 170. The hard lessons were the first opponent and the jump from three to seven; once the policy could beat seven, eleven and twenty-three followed within 340 iterations. On generalise, where the layout, shape and rules change from game to game, the validation win rate over 3,497 iterations was mostly 0 with 0.5 in roughly one iteration in six and 1.0 twice; the five-iteration window never averaged 0.5.

### 3.3 Learning curves

![Survival, smoothed](analysis/survival_smoothed.png)

*Figure 2. Ticks survived per iteration, rolling mean over 10 (the axis runs to 7,296 iterations, so the warm starts are compressed at the left). Cold REINFORCE reaches the 345-tick bar of the survival lesson at iteration 121 and, on the beat lessons, settles between 300 and 400. The cold GA climbs slowly and plateaus near 220; NEAT never leaves 100.*

![Validation win rate, smoothed](analysis/val_win_smoothed.png)

*Figure 3. Validation win rate, rolling mean over 10. Two greedy games per iteration make each point 0, 0.5 or 1; the criterion needs a five-iteration mean of 0.5 on the last lesson.*

![Entropy, smoothed](analysis/entropy_smoothed.png)

*Figure 4. Policy entropy (nats; 2.77 is uniform over 16 actions). Cold REINFORCE falls from 2.68 to 0.89 with a minimum of 0.66: a policy that has committed. Warm PPO rises from 0.48 to 1.35 in 150 iterations, the same un-sharpening the first paper measured. The warm GA falls from 1.28 to 0.59.*

![Score, smoothed](analysis/score_smoothed.png)

*Figure 5. Mean training score per iteration; scores on different lessons are not comparable (a survival lesson has no opponents to be killed by).*

Straight-line slopes over each variant's whole run (per 100 iterations, with the slope's p-value):

| variant | iterations | survival slope | p | score slope | p | entropy slope | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation | 70 | +146.0 | 2e-12 | +3.24 | 8e-8 | -1.26 | 4e-21 |
| reinforce_warm | 52 | -248.9 | 5e-4 | -4.33 | 0.003 | +0.31 | 2e-13 |
| reinforce_cold | 7,296 | +1.3 | 0 | +0.040 | 0 | -0.012 | 0 |
| ppo_warm | 150 | -18.0 | 0.05 | -0.73 | 2e-4 | +0.49 | 2e-81 |
| ppo_cold | 150 | +36.9 | 1e-5 | +0.45 | 0.002 | -0.73 | 3e-72 |
| genetic_warm | 2,270 | -0.1 | 0.01 | +0.001 | 0.56 | -0.014 | 1e-276 |
| genetic_cold | 3,990 | +3.5 | 0 | +0.062 | 0 | +0.018 | 0 |
| neat | 4,375 | +0.9 | 0 | +0.012 | 0 | -0.016 | 0 |

The warm starts' negative survival slopes are an artefact of the curriculum: they were promoted to bigger fields every five iterations, where copies die sooner. The cold GA's +3.5 ticks per 100 generations is real and would need about 3,600 more generations to reach the survival bar at that rate, if the rate held; it did not, the curve flattening after generation 1,500.

### 3.4 The tournament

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

*Figure 6. Tournament win rate per champion with 95 percent Wilson intervals. Six copies among 24 equal tributes would win a quarter of the games.*

Cold REINFORCE has the longest survival (256 ticks) and the highest mean score (1.16) of any champion, with 0.03 kills per copy: it wins by outlasting, not by fighting. Warm REINFORCE and imitation kill 0.64 per copy, the teacher's habit.

### 3.5 Statistical tests

| comparison | wins | difference | Fisher p |
| --- | --- | --- | --- |
| reinforce_warm against reinforce_cold | 22 against 7 | +0.200 | **0.003** |
| reinforce_warm against imitation | 22 against 12 | +0.133 | 0.078 |
| reinforce_cold against imitation | 7 against 12 | -0.067 | 0.33 |
| reinforce_cold against ppo_cold (first budget) | 7 against 1 | +0.080 | 0.063 |
| genetic_warm against genetic_cold | 0 against 0 | 0 | 1.00 |
| ppo_warm against ppo_cold (first budgets) | 2 against 1 | +0.013 | 1.00 |
| genetic_cold, genetic_warm, neat against imitation | 0 against 12 | -0.160 | **0.0003** each |
| ppo_cold, ppo_warm against imitation | 1 and 2 against 12 | -0.147, -0.133 | **0.002**, **0.009** |

Against the first experiment's champions on the same seeds: warm REINFORCE 22 against 13 (p = 0.12), cold REINFORCE 7 against 0 (**p = 0.014**), imitation 12 against 12 (the same champion: imitation is unchanged by the curriculum).

### 3.6 Cost

| variant | seconds per iteration | hours | note |
| --- | --- | --- | --- |
| imitation | 2.5 | 0.05 | |
| reinforce_warm | 2.6 | 0.04 | |
| ppo_warm | 3.3 | 0.1 | first budget only |
| ppo_cold | 4.8 | 0.2 | first budget only |
| reinforce_cold | 7.1 | 14.5 | 3 to 5 s when the machine was healthy |
| neat | 12.0 | 14.5 | |
| genetic_cold | 13.4 | 14.8 | |
| genetic_warm | 24.1 | 15.2 | 6.7 hours of its cap went to thrash |

Lines of code are unchanged from the first paper (imitation 525, REINFORCE 753, PPO 894, GA 759, NEAT 981); the curriculum added to the shared module, not to any method.

### 3.7 The champions in action

One tournament game per champion (seed 50000), every fourth tick drawn ([gifs/index.md](gifs/index.md) has the captions). The gold-starred tributes are the champion's copies. The two PPO champions have no GIF because their final folders were never written; the completion run will supply them.

| champion | game | outcome on seed 50000 |
| --- | --- | --- |
| reinforce_warm | ![reinforce_warm](gifs/reinforce_warm.gif) | a copy won; 284 ticks mean survival; 5 kills |
| imitation | ![imitation](gifs/imitation.gif) | no win; 230 ticks; 4 kills |
| reinforce_cold | ![reinforce_cold](gifs/reinforce_cold.gif) | no win; 219 ticks; 0 kills |
| genetic_warm | ![genetic_warm](gifs/genetic_warm.gif) | no win; 120 ticks; 0 kills |
| genetic_cold | ![genetic_cold](gifs/genetic_cold.gif) | no win; 151 ticks; 0 kills |
| neat | ![neat](gifs/neat.gif) | no win; 96 ticks; 0 kills |

The cold REINFORCE game shows what its numbers say: the copies find water, keep away from everyone, and outlast most of the field without a single attack.

### 3.10 The completion run: the PPO extensions

The two PPO variants, retrained by `experiments/run_lessons_completion.sh` on the memory-fixed code with the same seed ([../lessons_ppo/README.md](../lessons_ppo/README.md)). Their first budgets reproduced the killed run promotion for promotion, which is the reproducibility the seeding is meant to give.

| variant | criterion | iterations | hours | lessons (first iteration on each) | wins / 75 | Wilson interval | survival | kills |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ppo_cold | **yes, 1,761** | 1,761 | 2.6 | rules 17, beat 1 at 50, beat 3 at 146, beat 7 at 213, beat 11 at 450, beat 23 at 499, generalise at 912 | 12 | 0.094 to 0.259 | 293 | 0.06 |
| ppo_warm | no | 16,150 (cap) | 13.8 | rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 20, beat 11 at 45, beat 23 at 51, generalise at 9,457 | 2 | 0.007 to 0.092 | 255 | 0.01 |

Cold PPO is the first cold start in this project to graduate the whole curriculum and hold the win criterion: five validation checks on generalise reading 0, 0.5, 0, 1 and 1. It reached the full field at iteration 912 where cold REINFORCE needed 3,798, on the same cold-start settings except the learning rate (PPO kept the default 1e-3; REINFORCE used 3e-3), and its entropy fell from 2.67 to 0.91. In the tournament it ties imitation (12 against 12, p = 1.0), beats warm PPO (12 against 2, p = 0.009) and its own first-budget champion from the killed run (12 against 1, p = 0.002), and is not distinguishable from cold REINFORCE's 7 (p = 0.33) or warm REINFORCE's 22 (p = 0.08). It survives 293 ticks per copy, the longest of any champion, with 0.06 kills: it wins by outlasting.

Warm PPO shows the first paper's un-sharpening at full length. It climbed six lessons in 51 iterations on the teacher's instincts, then sat on "beat 23" for 9,406 iterations while its entropy rose from 0.48 to 1.85, passed it at 9,457, and never held the criterion on generalise in the 6,693 iterations that remained. Its 2 wins are the same 2 the first experiment's warm PPO won (p = 1.0).

### 3.11 The completion run: network size on the lessons

The second block of `experiments/run_lessons_completion.sh`: imitation and warm REINFORCE at hidden layers of 16 (1,088 weights), 64x32 (5,872) and 128x64 (15,824), the same lessons, budgets and criterion ([../lessons_sizes/README.md](../lessons_sizes/README.md)). Every one of the six variants met the criterion.

| variant | criterion at | of which extension | lessons (first iteration on each) | wins / 75 | Wilson interval | survival | kills |
| --- | --- | --- | --- | --- | --- | --- | --- |
| imitation_16 | 842 | 692 | full field throughout | 8 | 0.055 to 0.196 | 155 | 0.55 |
| imitation_64x32 | 70 | 0 | full field throughout | 12 | 0.094 to 0.259 | 174 | 0.64 |
| imitation_128x64 | 60 | 0 | full field throughout | 9 | 0.064 to 0.212 | 172 | 0.61 |
| reinforce_16 | 301 | 151 | rules 5, beat 1 at 10, beat 3 at 22, beat 7 at 35, beat 11 at 146, beat 23 at 232, generalise at 243 | 18 | 0.157 to 0.348 | 237 | 0.36 |
| reinforce_64x32 | 52 | 0 | rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 20, beat 11 at 30, beat 23 at 35, generalise at 45 | **22** | 0.202 to 0.404 | 251 | 0.64 |
| reinforce_128x64 | 102 | 0 | rules 5, beat 1 at 10, beat 3 at 15, beat 7 at 22, beat 11 at 41, beat 23 at 48, generalise at 53 | 11 | 0.084 to 0.245 | 220 | 0.77 |

The 64x32 network is the sweet spot for the warm start on this curriculum: it graduated fastest (52 iterations) and won most (22 of 75), significantly more than 128x64's 11 (p = 0.048) and not distinguishably more than the 16-node network's 18 (p = 0.58). The 16-node imitation copy, which the first experiment wrote off after 80 epochs at 72 percent teacher accuracy, met the criterion given 842; its REINFORCE fine-tune then won 18 games to its own 8 (p = 0.051), the same 18 the first experiment's 16-node PPO won on the opponent ladder (p = 1.0). The biggest network copied the teacher best and won least: its fine-tune has 15,824 weights to move on the same 4 episodes per epoch, and its kills per copy (0.77, the highest of any champion) say it learned the teacher's aggression without the judgement of when to use it.

## 4. Discussion

### 4.1 Interpretation against the hypotheses

**Hypothesis 1 (lessons let a cold gradient learner learn) is supported.** Cold REINFORCE passed seven lessons from random weights and won tournament games, where the first experiment's cold REINFORCE never left one opponent and won none (7 against 0, p = 0.014). The survival lesson is what made the difference: it gives a dense, monotone signal (ticks alive, no opponents to confound it) for the one skill a random network cannot find under the placement reward, and once drinking is learned the beat lessons have something to build on. Cold PPO, in the completion run, did what cold REINFORCE could not: it graduated all eight lessons and held the criterion at iteration 1,761, four times faster to the full field than cold REINFORCE (912 against 3,798), consistent with the sweep's finding that PPO learns faster from scratch. Its several passes per batch and clipped update make more of each batch of 16 episodes than REINFORCE's single pass, which is exactly the property that hurt it as a warm start.

**Hypothesis 2 (warm starts still graduate faster, with a narrower gap) is half supported.** Warm REINFORCE graduated in 45 iterations against cold REINFORCE's 3,798: the gap is two orders of magnitude, not narrower than before, because a warm start skips the lessons the curriculum exists to teach (it passed survive and the rules in five iterations each, the minimum the window allows). Where the gap did narrow is the tournament: 22 against 7 wins is a significant difference (p = 0.003), but 7 is not 0. The two policies are also different animals: the warm one kills like its teacher (0.64 per copy), the cold one hides (0.03) and survives longer than anyone. For PPO the hypothesis is reversed outright: the cold start met the criterion in 1,761 iterations and won 12 of 75, the warm start never met it in 16,150 and won 2 (p = 0.009), because PPO's update erases the copied policy faster than the reward can replace it (entropy 0.48 to 1.85) while it sharpens a random one (2.67 to 0.91).

**Hypothesis 3 (lessons partly help evolution) is not supported.** The survival lesson did give the GA a dense signal, and its survival share rose from 0.13 to 0.39, but at 3.5 ticks per 100 generations, flattening after 1,500. NEAT's share rose to 0.20 while its genomes grew to 105 hidden nodes and 674 connections. Both search the same 5,872-weight space (NEAT a growing one) by random perturbation; the lesson changes what is rewarded, not how many directions there are to try. The warm GA is the sharper diagnosis: it inherited the teacher's instincts, reached beat 3 in 15 generations, and then stood still for 2,255 generations, its entropy falling from 1.28 to 0.59 as selection narrowed the population without finding a better policy. Evolution here needs a smaller network or a smaller interface, which is the growing-network programme queued after this experiment, not more generations.

**Size (section 3.11).** The first paper's finding that 16 hidden nodes fine-tune best was a finding about PPO on the opponent ladder with an 80-iteration imitation budget; on the lessons with REINFORCE and enough imitation epochs, 64x32 wins most and 128x64 least, and the 16-node network is in between. Width helps the copy and hurts the fine-tune, and 64x32 is where the two cross on this reward and batch size.

**Hypothesis 4 (lesson-trained champions are stronger).** Cold REINFORCE, yes (above). Warm REINFORCE's 22 wins against the first experiment's 13 is a difference 75 games cannot establish (p = 0.12); the two champions were trained for 52 and 62 iterations on different curricula and one seed, so the honest statement is that the lesson curriculum did not make the warm start worse and may have made it better.

### 4.2 The last lesson is now the bottleneck

Cold REINFORCE spent 3,497 iterations, almost half its budget, on generalise. Its validation win rate there was 0 in five iterations of six and never held 0.5 over a window. Three things combine. The lesson changes the layout, the shape and the rules from game to game, so the policy that beat 23 opponents on the ring layout meets the cornucopia layout, a round arena and games without a circle, each for a fifth of its episodes. Validation plays two games on fixed seeds, so each iteration's rate is 0, 0.5 or 1 and a window of five needs at least five wins in ten games against the full field. And the reward pays for surviving to the cutoff about as much as for winning, so a policy that hides (this one: 256 ticks, 0.03 kills) is rewarded for a habit that rarely produces a sole survivor. The first two are properties of the criterion; the third is the reward-engineering question the next experiments take up.

### 4.3 The kill, and what the stalls were

The first paper attributed slow stretches to a browser and swapping. This run shows most of it was the harness: 8 MB per iteration, held for the whole run, across 18,000 iterations. It matters for the numbers in two ways. The four 14-hour caps were spent partly on thrash, so the extension lengths (3,990, 2,270, 4,375 and 7,146 iterations) understate what a healthy machine would have given in the same hours by a factor we estimate at two to three from the per-iteration times. And the run died before the PPO extensions, so this paper cannot say whether cold PPO, the sweep's better cold learner, would have graduated. The fix is one line (`record_showcase` off unless replays are saved), tested, and the completion run is on it.

### 4.4 Comparison with the source videos and the literature

The zombie-arena video [2] trains PPO from scratch on a curriculum of zombie counts with a dense reward (every kill scores); this project's opponent ladder failed from scratch because its reward is sparse, and the lesson curriculum succeeded because it makes the early lessons dense. That is Bengio et al.'s curriculum learning [5] in its original sense: easier examples first, ordered by the skill they need. The evolution result agrees with the Monopoly video [3] only in reverse: NEAT worked there on a small network with a dense fitness and did not work here on a 50-by-16 interface with a sparse one, which is the case Stanley and Miikkulainen's complexification [7] was not designed for and Kohl and Miikkulainen's Cascade-NEAT [8] and the interface curricula in the queued programme address.

### 4.5 Limitations

1. **One seed per variant**, as before; the Wilson intervals describe tournament games, not training runs.
2. **The PPO extensions ran in a separate process** (the completion run), so their wall-clock numbers are not comparable with the other extensions' thrash-inflated hours, and their tournament was played by that run rather than rebuilt.
3. **The extended variants' wall-clock budgets were partly spent on the harness's own memory growth**, so iteration counts under the 14-hour caps are lower bounds on what the time buys.
4. **Two validation games per iteration** make the criterion coarse; a window that needs five iterations at 0.5 on a lesson whose games vary is hard to hold by design and by chance.
5. **The reward is unchanged**, so the hiding policy cold REINFORCE learned is the reward's optimum, not a failure of the curriculum.
6. **The tournament was replayed, not recorded during the run.** The games are seeded and the code is tagged, so the numbers are the ones the run would have written; the run's own report and plots do not exist.

## 5. Conclusion and next steps

A curriculum ordered by skill lets a policy-gradient learner bootstrap from random weights in this game: survive, then the rules, then one opponent at a time, and the full field is reached in 3,800 iterations where the opponent ladder gave nothing in 1,150. It does not let evolution bootstrap, and it does not shorten the warm start's path, which was already short. The strongest tribute is still imitation followed by warm REINFORCE, now at 22 of 75 wins; the most interesting ones are the two cold hiders, REINFORCE with 7 wins and PPO, which graduated the whole curriculum in 1,761 iterations and ties the teacher with 12.

Next, in order: the third experiment on the reward (a longer discount horizon and a larger win bonus, shaped against sparse, with combat lessons that teach hunting before the beat lessons); the interface ablation (per-lesson input and action masks); and the growing-network programme for evolution (a growing interface for NEAT, Cascade-NEAT, Net2Wider for the MLP, retention tests), each with its own tag and paper.

## References

1. *Infinite Hunger Games*, YouTube, chapter 4 (the voting brain), https://youtu.be/dS3tgfNN1HM?t=1013.
2. The PPO zombie-arena video summarised in the project's second transcript file: one network against 1, 2, 4, 8 and 16 zombies with a live dashboard. Source of the single-learner framing and the opponent curriculum.
3. The Monopoly NEAT video in the same file: networks evolved with NEAT and ranked by a tournament.
4. This project's first paper: [../full_methods/paper.md](../full_methods/paper.md), and the sensitivity sweep: [../sensitivity/README.md](../sensitivity/README.md).
5. Bengio, Y., Louradour, J., Collobert, R. and Weston, J. (2009). *Curriculum learning*. ICML. Easier examples first, ordered by difficulty.
6. Williams, R. J. (1992). *Simple statistical gradient-following algorithms for connectionist reinforcement learning*. Machine Learning 8, 229 to 256. REINFORCE.
7. Stanley, K. O. and Miikkulainen, R. (2002). *Evolving neural networks through augmenting topologies*. Evolutionary Computation 10(2), 99 to 127. NEAT.
8. Kohl, N. and Miikkulainen, R. (2009). *Evolving neural networks for strategic decision-making problems*. Neural Networks 22(3), 326 to 337. Cascade-NEAT.
9. Schulman, J., Wolski, F., Dhariwal, P., Radford, A. and Klimov, O. (2017). *Proximal Policy Optimization Algorithms*. arXiv:1707.06347.
10. Wilson, E. B. (1927). *Probable inference, the law of succession, and statistical inference*. JASA 22, 209 to 212. Fisher, R. A. (1935). *The Design of Experiments*. Oliver and Boyd.
11. This project's documentation: [../../docs/research/README.md](../../research/README.md) (the curriculum's history and the lesson table), [../../docs/training/common.md](../../training/common.md) (lessons, promotion, champion key), [../../docs/research/comparison.md](../../research/comparison.md) (the comparison and its memory rule), [../../CHANGELOG.md](../../../CHANGELOG.md).
