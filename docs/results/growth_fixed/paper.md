# A lesson that can be passed, a horizon that helps, and a bonus that makes a fighter: experiment 4 on the corrected combat lessons

*Experiment of 2026-09-09 to 2026-09-28. Seventy-four runs produced by `experiments/run_growth.sh` (started 2026-09-09 16:10, GROWTH DONE 2026-09-21), `experiments/run_growth_followup.sh` (2026-09-21 to 09-28, the twelve runs the first launcher's shared settings made the runner refuse) and one plain-NEAT rerun with a rebuilt tournament (2026-09-28), all on the code tagged `exp4-growth` (release 0.9.0, commit `1819a90`; later runs stamp `30acb00`, `8fbef8c` or `0e0ae10`, documentation commits on top of it with no source change). Every number in this paper is in the run pages ([growth_fixed](README.md), [growth_grow](../growth_grow/README.md), [growth_masked](../growth_masked/README.md), [growth_neat](../growth_neat/README.md), [growth_evolution](../growth_evolution/README.md), [horizon](../horizon/README.md), [rewards_ablations](../rewards_ablations/README.md), [rewards_pareto](../rewards_pareto/README.md), [rewards_schedules](../rewards_schedules/README.md), [rewards_kill](../rewards_kill/README.md), [rewards_damage](../rewards_damage/README.md), [rewards_placement](../rewards_placement/README.md)), their `results.csv`, `analysis/stats.md`, `behaviour/behaviour.csv`, `retention/retention.md` and `summary.json.gz`; every chart and GIF is in those folders.*

## Abstract

The third paper found that its hunting lessons could not be passed by hunting, and that the cold-started learners it meant to test spent their whole budget on them. This experiment corrects the lesson, judged on a hunt rate on a small arena with a patience of 1,000 iterations, and then runs the two research programmes the corrected lessons were built for: the growing-network programme (Net2Wider growth for the policy-gradient learners, a per-lesson interface mask, a growing interface and cascade nodes for NEAT, retention tests after every promotion) and the reward-engineering programme (a discount sweep over eight horizons and two seeds with PPO's advantage horizon crossed on top, then six reward sweeps at the discount the sweep chose: term ablations, a survival-against-victory grid, game-phase schedules with an endgame kill bonus, a more impatient Gamemaker, and the kill, injury and placement weights). Seventy-four runs, 19 days of compute on one laptop, every champion on the same 75-game tournament and a 30-game behavioural evaluation vector. The corrected lesson works: every reinforcement learner reached the full field, cold PPO earning all nine promotions and meeting the criterion at 1,429 iterations, cold REINFORCE meeting it at 2,680 with two promotions forced by the patience and winning 17 of 75, the best cold REINFORCE in the project, without attacking once in 47,869 replayed decisions. Growth preserved what was learned: 24 Net2Wider widenings changed the policy by less than one part in a million each and no survival lesson was lost, but growing from 16 units did not beat starting at 64 by 32 (grown PPO 12 of 75 against 8, p = 0.47; grown REINFORCE 7 against 17, p = 0.043), and the interface mask did not change what cold PPO became. Cold PPO wants a horizon of a few hundred ticks: its win rate rose from 0.093 at the default discount to 0.267 at 0.9975 (40 against 14 of 150, p = 0.0001) and fell back at 0.999, by surviving longer, not by fighting, and the hump depends on PPO's short advantage horizon, since lambda 0.99 never met the criterion at either long discount. Cold REINFORCE is the opposite, best at the default and graduating in one of ten cells at 0.99 and above. Of the reward terms, one made a cold learner fight: an endgame kill bonus with survival decaying by the alive fraction raised cold PPO's kills per copy from 0.04 to 0.36 and its wins to 29 of 75, the best cold result in the project (pooled over three decays, 63 against 42 of 225, p = 0.026), at the cost of survival. A kill reward of 2 or 3 bought hunting without wins; the placement bonus is what keeps a warm REINFORCE start winning; violence did not emerge from the win objective alone; the injury penalty moved nothing between -0.5 and -3. The evolutionary methods learned nothing: in five runs of 8,150 generations the three NEAT runs earned one promotion between them and the warm genetic algorithm only the three lessons its imitation start already knew, NEAT's growth rules worked as built and made no difference, its speciation collapsed to one species in every run, and a warm-started genetic algorithm lost the imitation champion's survival skill within a thousand generations on the hunting lesson. We conclude that the survivor is the default product of every reward and horizon tried, that the endgame bonus is the first lever that produced anything else, and we set out the repeats at three seeds, the batch-size and copy-count experiments, and the speciation fix that follow.

## 1. Introduction

### 1.1 Background

The first paper [P1] compared five training methods for one neural tribute in the simulated Hunger Games of the source video [1]: warm starts from an imitation copy of the hand-written voting brain won games, cold starts died of thirst. The second [P2] taught cold starts one lesson at a time and reported the first to graduate, a cold PPO that won 12 of 75 by outliving the field. The third [P3] tried to make that hider fight with a longer reward horizon and a dense shaping term, and found instead that its own hunting lessons, judged on kills per copy against a bar six copies could reach only by killing each other, held six of eight learners for their whole extension. The far-sighted reward could not be judged, the shaped reward made better survivors, and the question the third paper was built to answer stayed open.

### 1.2 The two briefs

Two research briefs written for this project set the programmes this experiment runs. The neuroevolution brief [N] proposes growing networks between lessons rather than starting big: an interface curriculum that hides the inputs and actions a lesson does not need, Net2Net growth [2] for the policy-gradient networks, a growing interface and cascade nodes [3, 4] for NEAT [5], and retention tests after every promotion so that forgetting is measured rather than assumed. The reward-engineering brief [B] argues that hiding is rational under a discount of 0.98, whose half-life is 34 ticks of a 576-tick game, and proposes a discount sweep first, then ablations of each reward term, a survival-against-victory grid, survival that decays as the field thins with an endgame kill bonus, Gamemaker pressure as the alternative cure, and the kill, injury and placement weights each swept on their own, all judged by a behavioural evaluation vector rather than the training return.

### 1.3 What changed since the third paper

Release 0.9.0 added everything the two briefs asked for that the third paper's failure made urgent: the hunting lessons judged on the hunt rate, the share of games in which any learner copy killed anyone, on a 60 by 60 arena; a patience of 1,000 iterations per lesson, after which the lesson is recorded as failed and the learner moves on; a legality mask on the action menu (built, and left off in every run here); a loot-and-recovery lesson in the fine curriculum (built, not run); the reward terms `survive_decay`, `kill_endgame`, potential-based shaping on the need bars, a hazard term and contextual potentials; Net2Wider growth with Adam's moments carried across each widening, triggered at promotion and on plateau, with the KL divergence between the policy before and after logged on 512 recent states; a retention panel of five greedy games per passed lesson after every promotion; NEAT's growing interface and cascade nodes with per-generation node, connection and trainable counts; topology plots; the behaviour vector's first attack, placement and resource competence; `pick_discount.py`, which reads the discount sweep and chooses the discount the reward sweeps run on; and one launcher for the whole experiment.

### 1.4 Research questions and hypotheses

1. **Does the corrected hunting lesson let the cold starts reach the field?** Hypothesis: yes, and the patience bounds the cost of any lesson that still cannot be learned.
2. **Does a network that grows between lessons learn as well as one that starts at the default size, and does growth preserve what was learned?** Hypothesis, from [N]: growth preserves, and a small start learns the first lessons faster.
3. **Does hiding the inputs and actions a lesson does not need change what a cold learner becomes?** Hypothesis: it speeds the early lessons and does not change the champion.
4. **Do the growing interface and cascade nodes let NEAT learn the lessons where plain NEAT cannot?** Hypothesis: the growing interface helps by shrinking the search; freezing protects earlier lessons.
5. **Does a longer discount horizon alone turn the hider into a fighter, and does PPO's advantage horizon need to lengthen with it?** Hypothesis, from [B]: a longer horizon helps; lambda should rise with the discount.
6. **Which reward terms teach which skills, and is there a term or schedule that produces fighting rather than survival?** Hypothesis, from [B]: the endgame kill bonus and a smaller survival weight in a thin field.
7. **Does a warm start help the genetic algorithm on the corrected lessons?** Hypothesis: yes, because it starts with the survive skill the cold GA never finds.

## 2. Materials and methods

### 2.1 The simulator, the learner and the methods

As in [P2] sections 2.1 to 2.3, on version 0.9.0: a 120 by 120 arena, 24 tributes, the Gamemaker circle and sponsors on, 24 days of 24 ticks; one learner network with six copies in learner slots among voting-brain opponents, so a lesson with 23 opponents is a 29-tribute game; imitation, REINFORCE, PPO, a genetic algorithm and NEAT, with the cold-start settings of the sensitivity sweep (16 episodes per epoch, entropy bonus 0.001, REINFORCE learning rate 3e-3) and the defaults for warm starts. The imitation champion is the same network in every run and every paper.

### 2.2 The lessons

The combat curriculum: survive (no opponents, no circle, bar 0.6 survival share), survive the rules (circle and sponsors on, bar 0.3), hunt 1 passive and hunt 1 aggressive (one voting opponent with aggression 0 and caution 1, then aggression 1 and caution 0, on a 60 by 60 arena, judged on the hunt rate against a bar of 0.5), beat 1, 3, 7, 11 and 23 (validation win rate 0.5), generalise. Promotion needs the lesson's metric to average at least its bar over the last five iterations; a lesson that has not been passed after 1,000 iterations is recorded as failed and the learner is moved on. `lessons_full` is the same curriculum with the interface masks: 21 inputs and 12 actions on survive, 27 inputs on the rules, everything from the first hunting lesson on.

### 2.3 The blocks

| block | runs | what varies |
| --- | --- | --- |
| 4a growth_fixed | imitation, cold and warm REINFORCE and PPO at (64, 32) | the control, and the first run of the corrected lessons |
| 4a growth_grow | cold REINFORCE and PPO from (16,), 8 units per widening at promotion and after 300 stalled iterations | Net2Wider growth |
| 4a growth_masked | cold PPO on `lessons_full` | the interface masks |
| 4b growth_evolution, growth_neat | GA cold and warm, NEAT plain, growing interface, cascade | evolution and its growth rules |
| 5 horizon | cold REINFORCE and PPO at eight discounts by two seeds; cold PPO at lambda 0.98 and 0.99 by discounts 0.995 and 0.999 by two seeds | the horizon |
| 6 to 11 reward sweeps | imitation, cold and warm REINFORCE and PPO, one seed, 1,000-iteration budget, at discount 0.9975 | ablations (8), survival by win (12), decay by endgame kill (6), Gamemaker (4), kill (6), injury (4), placement (3) |

The growth blocks ran to an 8,000-iteration extension cap, the discount sweep to 4,000, the reward sweeps to 1,000, the brief's screening budget. Every run ended with the 75-game tournament on seeds 50000 to 50074, and every champion was replayed on 30 of those games for the behaviour vector.

### 2.4 Growth, retention and the interface

Net2Wider [2] adds units to a hidden layer by copying existing ones and splitting their outgoing weights, so the network computes the same function after the widening; the optimiser's first and second moments are copied and split the same way. Each widening logs the KL divergence between the policy before and after on 512 states the learner had just seen. Retention replays every lesson passed so far in five greedy games after each promotion and records the lesson's own metric. NEAT's growing interface starts each genome on the masked survive lesson's 264 connections and unlocks the rest at each promotion with zero weights; the cascade variant freezes all earlier structure at each promotion and adds one trainable cascade node connected to everything.

### 2.5 Criterion, tournament, statistics and behaviour

As in [P3] section 2.4: the win criterion is a validation win rate of 0.5 over five iterations on the last lesson, judged on two greedy games a round; the tournament gives Wilson intervals and two-sided Fisher exact tests; the behaviour vector gives attack and flee shares by field size, attack against flee when hurt and healthy with decision counts, first attack, distance kept, draw rate, placement, thirst at drinking and deaths by cause. Where two cells are pooled over seeds the test is on the pooled counts.

### 2.6 Procedure, hardware and how the run went

```bash
bash experiments/run_growth.sh                      # 2026-09-09 16:10 to 09-21, GROWTH DONE
bash experiments/run_growth_followup.sh             # 2026-09-21 18:18 to 09-28 05:08, FOLLOWUP DONE
# then the plain-NEAT rerun and tournament_from_champions.py on the crashed evolution block, 09-28 05:08 to 16:53
```

One seed except where two are stated; an 8-core Apple M1 with 6 worker processes; nineteen days of wall clock. Three things went wrong and are recorded. The first launcher's shared settings named a REINFORCE learning rate and two batch settings, and the runner refuses a run whose settings name a method it is not running, so the masked run, the three evolution runs and the eight lambda crossings were refused in one second each and ran later from a follow-up launcher; the launcher is corrected and a test now replays the runner's check on every launcher script. The evolution block crashed at NEAT generation 3,459 with the disk under 400 MB free, after both genetic variants had finished; its tournament was rebuilt from the saved champions and plain NEAT rerun. One lambda cell ran at 33 seconds an iteration for 37 hours, against 5 in the others, while another process held the machine's cores; its numbers are valid and its cost is not representative. The main run never slept, the sleep guard being bound to the launcher's shell; the follow-up lost 66 minutes to sleep.

## 3. Results

### 3.1 Data preparation

Every run folder holds `results.csv`, the learning rows, and the analysis, behaviour and retention outputs; the crashed evolution block holds a `REBUILT.md` and no generated report. Seven of the 43 reward-sweep runs are the same default cell, one per sweep script, and all seven reproduced 21, 18 and 12 wins to the game; the seed-0 discount 0.98 cell reproduced the fixed block's cold pair to the digit. The runs are deterministic from their seed.

### 3.2 The corrected lesson (question 1)

Every reinforcement learner reached the field. In the fixed block cold PPO passed both hunting lessons in five iterations each, earned all nine promotions and met the criterion at 1,429; cold REINFORCE met it at 2,680, the first cold REINFORCE to do so on any combat curriculum, with two promotions forced by the patience, hunt 1 passive and beat 7; warm REINFORCE at 115; warm PPO was forced through beat 23 at 1,085 and spent 7,066 iterations on generalise without holding the criterion while its entropy rose from 0.48 to 1.99. In [P3], on the same seeds and settings, three of these four learners never left the first hunting lesson.

Across the 70 runs with a reinforcement learner, 219 REINFORCE and PPO variants, the patience fired 91 times, and 119 of the 219 variants ran to their cap without the criterion; every lesson now has a number, and the largest single budget spent on one lesson fell from [P3]'s 3,104 iterations to 1,000.

### 3.3 The tournament of the fixed block

| variant | criterion | wins / 75 | 95% interval | survival (ticks) | kills per copy |
| --- | --- | --- | --- | --- | --- |
| reinforce_warm | 115 | 22 | 0.202 to 0.404 | 266 | 0.61 |
| reinforce_cold | 2,680, two forced | 17 | 0.147 to 0.333 | 264 | 0.04 |
| imitation | 70 | 12 | 0.094 to 0.259 | 174 | 0.64 |
| ppo_cold | 1,429 | 8 | 0.055 to 0.197 | 272 | 0.03 |
| ppo_warm | never | 4 | 0.021 to 0.129 | 226 | 0.01 |

No pair clears 0.05. Cold REINFORCE's 17 against its [P2] first-budget champion's 7 does (p = 0.043). The behaviour vector is the reading that matters: cold REINFORCE never attacked in 47,869 replayed decisions, never stood in a combat state hurt or healthy, and lost 53 percent of its copies to thirst or hunger; its wins are games in which the voting brains killed each other. The two hunters remain the imitation champion at 0.67 kills per copy and warm REINFORCE at 0.59, which also learned to outlive the teacher, 270 ticks against 179.

### 3.4 Growth against size (question 2)

The grown learners earned every promotion; the fixed cold REINFORCE was forced through two. Grown PPO met the criterion at 1,354 against the fixed 1,429 and won 12 of 75 against 8 (p = 0.47); grown REINFORCE met it at 4,385 against 2,680 and won 7 against 17 (p = 0.043). Across all 24 widenings, 14 for REINFORCE (five on plateaus) and 10 for PPO (one), the KL divergence between the policy before and after stayed between 7.5e-08 and 8.5e-07, the size of the symmetry-breaking noise the morph adds on purpose, and no widening moved the validation win rate or survival in the five iterations after it beyond the surrounding noise. The survive replay rose across the widenings, 0.15 to 0.71 for REINFORCE and 0.20 to 0.79 for PPO, though it stood below its 0.6 bar at most checks for both, as it did for the fixed learners. Grown PPO ended at 96 units in one layer, the fixed learner's count in two; grown REINFORCE at 128. Both grown champions are survivors: kills per copy 0.06 and 0.08, first attack around decision 400, and grown REINFORCE lost 71 percent of its copies to starvation or thirst, the highest need-death share among the gradient learners.

### 3.5 The interface masks (question 3)

Masked cold PPO earned every promotion and met the criterion at 938 against 1,429 unmasked on the same seed, but the lessons it saved on are not the masked ones: survive and the rules took 35 iterations masked against 50, while the differences that add up are on beat 7 (56 against 295) and generalise (124 against 819), where both networks see everything, and it spent 481 iterations on beat 23 where the unmasked learner spent 42. It won the same 8 of 75, with three times the kills per copy (0.09 against 0.03, 16 against 5 in 30 games) and fewer need deaths (40 against 51 percent). Two runs on one seed cannot separate the masks from ordinary variation in when a PPO learner clears an opponent lesson, which across the discount sweep's PPO cells ranged from 381 to 2,704 iterations.

### 3.6 NEAT's growth rules and the genetic algorithm (questions 4 and 7)

In five evolutionary runs of 8,150 generations the three NEAT runs earned one promotion between them, hunt 1 aggressive in the cascade run, where the aggressive opponent walks into the copies, and the warm genetic algorithm earned survive, the rules and hunt 1 aggressive, the lessons its imitation start already knew; every other promotion in the five runs was forced. The population's survival share never exceeded 0.20 in any generation against a bar of 0.6; every champion won 0 of 75 and died of thirst within the first days, 62 to 78 percent of copies to dehydration or starvation.

The growth rules worked as built. The growing interface started at 264 connections and unlocked the rest lesson by lesson; the cascade champion ends with 135 hidden nodes, 1,830 enabled connections and a chain of cascade nodes fifteen deep, of which 187 connections were trainable at the end; plain NEAT pruned its fully connected start from 816 to 423 enabled connections while adding 185 hidden nodes. The frozen structure did keep what little the cascade population had, its survive replay holding between 0.20 and 0.23 across nine promotions where the two unfrozen runs drifted from 0.16 and 0.23 to 0.12. And in every run the compatibility threshold fell to its floor of 0.5 within the first generations with the population counted as one species against a target of eight: the three runs evolved as a single elitist population with no niche protection, which is the defect to fix before NEAT is judged on these lessons.

The warm genetic algorithm started at the imitation champion's level, survival 0.76 to 0.81 on the empty arena, passed survive and the rules in five generations each, and on the first generation of hunt 1 passive measured 0.26, because the lesson had changed to a small arena where six copies of a hunter attack each other. It stayed there for the thousand generations and never found a genome that did better; the retention replays show the champion's survive skill at 0.78 at generation 4, 0.67 at 9 and 0.17 at 1,009, the cold population's level, and from there the warm run behaved like the cold one. The cold genetic algorithm learned nothing in 8,150 generations, survival 0.13 to 0.18.

### 3.7 The horizon (question 5)

![Win rate, survival and kills by discount](../horizon/by_discount.png)

Pooled over two seeds, 150 games per cell:

| discount | 0.95 | 0.9715 | 0.98 | 0.99 | 0.995 | 0.9975 | 0.9979 | 0.999 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cold PPO wins | 18 | 13 | 14 | 26 | 37 | 40 | 30 | 23 |
| cold REINFORCE wins | 17 | 15 | 25 | 10 | 23 | 21 | 7 | 9 |

Cold PPO's win rate climbs from 0.093 at the default to 0.247 at 0.995 and 0.267 at 0.9975 (40 against 14, p = 0.0001; 37 against 14, p = 0.0006) and falls to 0.153 at 0.999 (40 against 23, p = 0.023); both seeds show the hump. Its survival rises from 267 ticks at 0.98 to 324 at 0.999 and its kills per copy stay under 0.08 at every discount: the longer horizon made a longer-lived hider. Cold REINFORCE is best at the default (25 against 7 at 0.9979, p = 0.001) and graduates in one of the ten cells at 0.99 and above, the patience pushing it through beat 1 to beat 11 as the horizon lengthens; a Monte Carlo return over hundreds of rewards is noise its gradient cannot use. The picker chose 0.9975 for the reward sweeps, by 0.203 against 0.200 for 0.995, a discount that suits PPO and not REINFORCE.

The advantage horizon settles the mechanism. Crossing lambda 0.98 and 0.99 with the two long discounts cut cold PPO's wins at 0.995 from 37 to 16 (p = 0.002) and to 2 (p = 3e-10), and at 0.999 with lambda 0.99 from 23 to 9 (p = 0.014); no lambda-0.99 cell met the criterion. The hump exists because the critic with lambda 0.95 keeps the advantage estimate low in variance while the discount decides how far a reward reaches; push lambda towards 1 and PPO inherits REINFORCE's failure.

### 3.8 The reward terms (question 6)

All at discount 0.9975, a 1,000-iteration budget and one seed, so single-cell differences under about ten wins are noise; cold REINFORCE won no game in any of the 43 runs, never leaving the early lessons at that budget, and is left out.

**Ablations.** The placement bonus is what keeps warm REINFORCE winning: without it, never the criterion and 5 of 75 against 21 (p = 0.001), kills down from 0.45 to 0.06; cold PPO did not miss it (22 against 18) and drew in 19 percent of its copies against 13. The survival tick and the need-gain heuristic are what cold PPO learns from first: without them 7 (p = 0.027) and 8 (p = 0.051) wins, and without need gain three quarters of its copies dead of thirst or hunger. The kill reward keeps the teacher's fighting alive in warm REINFORCE (0.45 to 0.19 without it) and is not what stops cold PPO fighting (0.04 with and without). Removing the injury or death penalty is the only ablation that made cold PPO fight more, 0.14 and 0.13 kills per copy. Potential shaping suited warm REINFORCE (26 wins) and left cold PPO unable to hunt a passive opponent at that budget.

**Survival against victory.** A bigger win bonus helps cold PPO, 52 of 300 at win 5 to 75 at win 10 (p = 0.028), and hurts warm REINFORCE, 79 to 32 at win 20 (p = 0.000001), whose imitation-given habits are swamped by a rare large reward. The survival tick barely matters by itself (52, 46, 57, 43 of 225 across its four values), and nowhere on the grid does evasion turn into aggression: cold PPO's best fighting cell is 0.14 kills per copy.

**Schedules.** The endgame kill bonus is the one reward change in the experiment that made a cold learner fight. With `kill_endgame` 2, cold PPO's kills per copy were 0.12, 0.28 and 0.36 at decays 0, 1 and 2 against 0.04, 0.06 and 0.04 without; at decay 2 it attacked in 2.4 percent of its late-game decisions, the most of any cold champion, and won 29 of 75 (0.387, interval 0.285 to 0.500), the best cold result in the project, against the baseline's 18 (p = 0.078 alone; pooled over the three decays, 63 against 42 of 225, p = 0.026). Warm REINFORCE went to 0.64 and 0.66 kills and 27 and 30 wins (pooled 72 against 45, p = 0.005). The decay alone did nothing good. A faster Gamemaker made the lessons harder to pass, not the learners fiercer, and at its fastest setting killed every tribute including the imitation control (0 of 75 against 12, p = 0.0003).

**Kill, injury, placement.** Violence does not emerge from the win objective alone: at kill 0 cold PPO's kills were 0.04, the same as at the default. At kill 2 and 3 it fought, 0.18 and 0.26 kills per copy with an earlier first attack and survival down from 311 to 245 ticks, and won no more (29 against 28 of 150, p = 1.0): the Career phenotype the brief described. The injury penalty moved nothing between -0.5 and -3 (cold PPO 0.04 to 0.05 kills in every cell); the step that matters is from 0 to -0.5, where a hurt warm REINFORCE goes from attacking in 10.8 percent of its combat decisions to 2.5. The placement bonus lowers cold PPO's draw rate from 19 to 13 percent of copies as it rises from 0 to 2 without changing its wins, and warm REINFORCE needs it and not much of it: 5 wins without, 13 at half the default, 27 at 1.

### 3.9 Behaviour across the experiment

Of the 74 runs' champions, three kinds recur. The hunters are the imitation champion and warm REINFORCE in every cell where the placement and kill terms are intact, at 0.4 to 0.67 kills per copy, attacking within the first 100 to 250 decisions. The survivors are the cold policy-gradient champions under every horizon and nearly every reward: typically kills under 0.1, a first attack after decision 350 if ever, and half or more of their copies dead of thirst or hunger, with wins by outliving; the exceptions short of fighting are the no-damage and no-death ablations at 0.13 to 0.14 kills, one discount cell with a first attack at decision 294, and the no-placement cell at 46 percent need deaths. The third kind appeared once, in the decay 2 with endgame bonus cell: a cold PPO with 0.36 kills per copy and 29 wins, surviving 253 ticks instead of 311, the trade the brief hoped for.

### 3.10 Cost

| block | runs | wall clock |
| --- | --- | --- |
| growth_fixed, growth_grow, growth_masked | 3 | 13.1, 7.6, 1.9 hours |
| discount sweep, sixteen cells | 16 | 110 hours |
| lambda crossings | 8 | 70 hours of training, 37 of them one contended cell |
| reward sweeps | 43 | 160 hours |
| NEAT plain, interface, cascade | 3 | 11.7, 15.9, 17.3 hours |
| evolution block to its crash | 1 | 49 hours |

About 450 hours of compute in 19 days. Warm PPO's capped extension was 58 percent of the fixed block; seven repeats of the default cell were about a day; the evolution runs, which learned nothing, were about four days.

## 4. Discussion

### 4.1 Interpretation against the hypotheses

**Question 1 is answered: the corrected lesson can be passed, and the patience bounds the cost of the ones that cannot.** What the lesson did not do is make fighters. Its bar, any copy killing anyone in half the games, is a low bar for a six-copy population, and the cold learners cleared it, cold PPO in five iterations, without becoming anything but survivors.

**Question 2 is answered in two halves.** Growth preserves: that is what the KL numbers and the retention replays say, and it is the property [N] wanted. Growth does not win: on one seed it cost REINFORCE and did nothing visible for PPO, and neither grown champion fights. The brief's premise that a small start learns the first lessons faster was true for PPO (survive in 25 iterations against 17 is a wash; the rules in 31 against 33) and false for REINFORCE (402 against 122).

**Question 3 is open.** The masked learner reached the criterion sooner and fought a little more, on a single pair of runs whose difference is within the variation between seeds elsewhere in the experiment. The legality mask, which was built for this question, was never turned on.

**Question 4 is not testable from these runs, and question 7 is answered in the negative.** With one species, no lesson learned and no champion outliving the first days, the runs cannot say whether a growing interface or frozen structure helps a population that is learning. Freezing did protect what the cascade population had; nothing protected the warm genetic algorithm, whose collapse on the hunting lesson is the clearest measurement of forgetting in the project and the case for frozen structure on the genetic side too. The six-copy fitness is the other half of that story: a population of hunters on a small arena is punished for its one skill.

**Question 5 is answered, and the answer is method-specific.** A longer horizon helps PPO, hurts REINFORCE, and makes a longer-lived hider either way. The advantage-horizon crossing explains why: what carries PPO through a long discount is the critic's low-variance estimate, and lengthening lambda hands it the Monte Carlo return that REINFORCE cannot learn from. The brief's hypothesis that lambda should rise with the discount is refuted at these budgets.

**Question 6 is answered for one term.** The endgame kill bonus with survival decaying as the field thins is the first reward change in four experiments under which a cold learner fought and won more at once. Every other lever either taught survival (the survival tick, need gain, potentials), kept a warm start's inherited habits alive (kill, placement), or bought hunting at the price of wins (kill 2 and 3). The ablations also show that the reward's terms teach different learners different things: placement is warm REINFORCE's keystone and irrelevant to cold PPO; need gain is cold PPO's keystone and irrelevant to warm REINFORCE.

### 4.2 What the retention and growth logs add

Two measurements existed for the first time here. The KL across each morph turns "growth preserves the function" from a claim into a number under one part in a million, 24 times. The retention panels turn "forgetting" into a matrix: they show warm PPO losing every lesson at once when forced through beat 23, the warm genetic algorithm losing survive within a thousand generations, and the cascade population keeping its little. They also show their own limit: five greedy games read below the bar at the very promotion that passed a lesson, so the panel measures trends, not pass or fail, and the next release either documents that or matches the promotion measure.

### 4.3 The budget

The patience did what it was meant to. It also produced the experiment's largest artefact: 91 forced promotions, after which a learner plays lessons it did not learn. The write-ups mark every forced promotion, and the criterion at the final lesson is still a stopping rule on two validation games a round, which a policy near a 0.35 win chance meets by luck within a few thousand iterations. The tournament remains the measurement.

### 4.4 Comparison with the literature

The growth results are the ones Net2Net [2] promises, function preservation and no loss, and the ones its critics expect, no free capacity gain on a task the small network could already do. The NEAT results are a caution about speciation [5]: without it NEAT is a hill-climber with structural mutation, and that is what ran here. The horizon results are a worked example of the bias-variance trade in generalised advantage estimation [6], the return-and-discount trade of [8] in two horizons: the discount and lambda are two horizons, and only one of them can be pushed long. The endgame bonus is the brief's own proposal [B] and, in the literature's terms, a schedule that makes the reward non-stationary in the field size, which the tribute observes; it is not potential-based [7] and it can change which policy is best, which is the point.

### 4.5 Limitations

One seed for every block but the discount sweep and its crossings, so every single-cell comparison in the reward sweeps is between two networks. The reward sweeps ran at a screening budget on which cold REINFORCE never leaves the early lessons, so they say nothing about it. The six-copy design, which the third brief [C] takes apart, makes every win rate in the project a population capture rate and every kill count include copies killing copies; the opponent-only kill count exists in the episode records and is not yet in the tables. The evolution runs are a negative result about NEAT as configured, not about growth rules. Two of the growth question's conditions, the legality mask and the loot lesson, were built and not run.

## 5. Conclusion and next steps

The fourth experiment fixed what the third found wanting and ran the two programmes it was built for. The lesson can now be passed; growth preserves; a longer horizon helps PPO and no one else, by making a longer-lived hider; and one reward schedule, the endgame kill bonus with survival decaying in a thin field, produced the first cold learner that fights and wins more for it. Evolution as configured learned nothing, and the reason, one species and a six-copy fitness that punishes the champion's skill, is specific enough to fix.

The next experiment repeats the cells that matter at three seeds and a 3,000 budget: the endgame-bonus schedules, the kill weights 2 and 3, no placement, no damage, potential shaping, and the survival-against-victory cells at wins 10 and 20; reruns the third experiment's two reward blocks on the corrected lessons, so its findings can be read without the lesson's confound; measures the batch-size trade at equal wall clock; and turns the legality mask on. The release before it adds what this write-up lacked: the lesson name, kills and the lesson's judged value on every progress line and in every learning row, an uncapped event log, a retention measure that matches the promotion measure, a speciation fix for NEAT, and a launcher that does not repeat its default cell. The experiment after that takes the copy count itself apart.

## References

[P1] *Which way should a tribute learn? Imitation, evolution and policy gradients in a simulated Hunger Games.* [../full_methods/paper.md](../full_methods/paper.md), 2026-09-03.

[P2] *Lessons before opponents: can a tribute learn the game from scratch if it is taught one thing at a time?* [../lessons_methods/paper.md](../lessons_methods/paper.md), 2026-09-06.

[P3] *A longer horizon and a denser reward: what changes when the tribute is told to want winning?* [../rewards_farsighted/paper.md](../rewards_farsighted/paper.md), 2026-09-09.

[B] *Reward Engineering for the Infinite Hunger Games: Survival, Spectacle, and Realistic Tribute Strategy.* Research brief prepared for this project, 2026-09-06 (not in the repository).

[N] *Progressive neuroevolution for the Infinite Hunger Games.* Research brief prepared for this project, 2026-09-05 (not in the repository).

[C] *How good is one tribute controlled by this policy when dropped into a Hunger Games?* Research brief prepared for this project, 2026-09-10 (not in the repository).

[1] *Infinite Hunger Games*, the source video. https://youtu.be/dS3tgfNN1HM

[2] Chen, T., Goodfellow, I. and Shlens, J. (2016). Net2Net: accelerating learning via knowledge transfer. *ICLR*.

[3] Fahlman, S. E. and Lebiere, C. (1990). The cascade-correlation learning architecture. *NIPS*.

[4] Rusu, A. A. and others (2016). Progressive neural networks. arXiv:1606.04671.

[5] Stanley, K. O. and Miikkulainen, R. (2002). Evolving neural networks through augmenting topologies. *Evolutionary Computation* 10(2).

[6] Schulman, J., Moritz, P., Levine, S., Jordan, M. and Abbeel, P. (2016). High-dimensional continuous control using generalized advantage estimation. *ICLR*.

[7] Ng, A. Y., Harada, D. and Russell, S. (1999). Policy invariance under reward transformations: theory and application to reward shaping. *ICML*.

[8] Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, second edition. MIT Press.
