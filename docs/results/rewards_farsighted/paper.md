# A longer horizon and a denser reward: what changes when the tribute is told to want winning?

*Experiment of 2026-09-07 to 2026-09-09. Runs `rewards_farsighted_20260907_055546`, `rewards_shaped_20260907_213943` and `rewards_evolution_20260908_164246`, produced by `experiments/run_rewards.sh` on the code tagged `exp3-rewards` (release 0.8.0, commit `8ec28c5`; the second and third blocks ran on `54a9856`, one commit later, which added only the behaviour report script). Every number in this paper is in the three run pages ([rewards_farsighted](README.md), [rewards_shaped](../rewards_shaped/README.md), [rewards_evolution](../rewards_evolution/README.md)), their `results.csv`, `analysis/stats.md`, `behaviour/behaviour.csv` and `summary.json.gz`; every chart and GIF is in those folders.*

## Abstract

The second paper ended with a hider: a cold-started PPO that graduated the lesson curriculum and won 12 of 75 tournament games by outlasting the field with 0.06 kills per copy. A reward-engineering brief argued the reason is temporal: with a discount of 0.98 a reward loses half its value every 34 ticks of a 576-tick game, so the win at the end is invisible to the decisions at the start while every survival tick pays at once. This paper tests the brief's first two levers, a discount of 0.995 (half-life 138 ticks) with a win bonus of 10 instead of 5, and the same with a dense shaping term that pays progress toward water and grass, on a curriculum extended with two **hunting lessons** (a passive, then an aggressive opponent) before the opponent ladder, for REINFORCE and PPO from cold and warm starts. A third block gives the two evolutionary methods a survival fitness, a smaller network and three rounds of games per generation on the plain lessons. Fifteen variants trained for up to 3,150 iterations each, 49 hours of compute; every champion played the same 75 tournament games and 30 replayed games under a behavioural evaluation vector. Two results are clear and one is not. First, the hunting lessons were mis-specified: their bar of 0.5 kills per copy cannot be met by hunting one opponent with six copies, so it was passed only by copies killing each other (the two warm starts in the far-sighted block, in 5 and 25 iterations) and it held every other reinforcement learner for its whole extension. Second, the dense shaping term teaches survival, not hunting: under it every learner's survival share on the hunting lesson rose by 18 to 41 points, deaths from thirst and hunger fell (cold REINFORCE from 122 to 42 of 180), and warm PPO won the shaped block with 15 of 75 (0.20, 95 percent interval 0.125 to 0.304) against 2 under the sparse far-sighted reward (p = 0.001), while attacking in none of its 40,680 replayed decisions. Third, and unresolved, the far-sighted reward itself: the only reinforcement learner that reached the full field under it, warm REINFORCE, won 12 of 75 with 0.28 kills per copy, against 22 with 0.30 on the plain lessons and default reward in the second paper (p = 0.08), and no champion in any block attacked more in the final few than with the field full. Evolution did not move: the survival fitness left the genetic algorithm at a survival share of 0.22 after 3,150 generations and NEAT at 0.17 with 99 hidden nodes, below the second paper's 0.39 and 0.20. The imitation champion, unchanged by any reward, remains the only hunter in the project at 0.64 kills per copy. We conclude that the horizon question is still open, because the lesson that was meant to teach fighting instead consumed the budget, and we set out the corrected lesson (a hunt rate on a small arena), a per-lesson patience, and the discount sweep that the next experiment runs.

## 1. Introduction

### 1.1 Background

The first paper [P1] compared five training methods for one neural tribute in the simulated Hunger Games of the source video [1] and found that no cold start won a game: warm starts from an imitation copy of the hand-written voting brain won, cold starts died of thirst on the first opponent rung. The second paper [P2] replaced the opponent ladder with a curriculum of lessons and reported the first cold starts to graduate it, cold REINFORCE to seven lessons and cold PPO to the win criterion (12 of 75), and the evolutionary methods that never learned to drink. It also reported what the winners did: cold PPO survived 293 ticks per copy with 0.06 kills, the longest survival of any champion and one of the lowest kill rates. The tribute that learned to win learned to hide.

### 1.2 The reward-engineering brief

A brief written for this project after the second paper [B] makes two arguments. The technical one is about time. The reward is a sum of components (survival 0.01 a tick, need restoration, kill 1, damage taken, death, win 5, placement up to 2), discounted at 0.98; the half-life of a reward under that discount is 34 ticks, about 1.4 game days, and the effective horizon 50 ticks, so a win 500 ticks away contributes 0.00005 to the return of the opening decision while the next survival tick contributes 0.01. PPO's generalised advantage estimate, with lambda 0.95, shortens the directly propagated horizon to under ten ticks. Prudence is far easier to learn than victory. The design argument is that the tribute and the Gamemakers want different things: the tribute wants to survive and win, the Gamemakers want a legible, dramatic game; the books' tributes hide until hiding becomes expensive, and it is the arena, not the tribute's utility, that makes it expensive. The brief's first recommended experiment is a discount sweep with the reward weights fixed; its first levers are a longer horizon and a win bonus that unmistakably beats lasting; and it asks that realism be judged from behaviour, an evaluation vector of attack shares by field size, fight-or-flight by health, distance kept and draws, rather than from the training return.

### 1.3 What changed since the second paper

Release 0.8.0 added, for this experiment: per-side configuration overrides on the runner (`--config`, `--cold-config`, `--warm-config`), so a reward weight can be changed for a run without touching a default; **combat lessons** (`--curriculum lessons_combat`), two hunting lessons against a single voting opponent whose genes are set to never attack (passive) or always attack (aggressive), judged on kills per copy per game against a bar of 0.5, placed between "survive the rules" and "beat 1"; a survival share on every progress line; the code version stamped into every run's `config.json`; and, during the run, `experiments/analyze_behaviour.py`, the evaluation vector the brief asks for, replayed from every champion on the tournament seeds.

### 1.4 Research questions and hypotheses

1. **Does a longer horizon with a larger win bonus turn the hider into a fighter?** Hypothesis, from the brief: yes, at least in the final few, where the win is near enough to be worth acting on; measured as the attack share in the final few against with the field full, and kills per copy in the tournament.
2. **Does dense shaping toward water and grass help or hurt, everything else equal?** Hypothesis: it speeds the survival lessons and does not change what the tournament champion does against the field.
3. **Can the evolutionary methods learn the survive lesson given a fitness that is the lesson's own metric, a smaller network and less noisy fitness?** Hypothesis: the genetic algorithm can; NEAT's search space is the problem.
4. **Do the hunting lessons teach hunting?** This was not a question when the run was launched; it became one on its first day (section 3.2).

## 2. Materials and methods

### 2.1 The simulator, the learner and the methods

As in [P2] sections 2.1 to 2.3, on version 0.8.0: a 120 by 120 arena of Perlin terrain, 24 tributes in a ring, the game maker circle and sponsors on, 24 days of 24 ticks; one learner network with six copies in learner slots among voting-brain opponents; imitation, REINFORCE, PPO, a genetic algorithm and NEAT, with the cold-start settings the sensitivity sweep chose (16 episodes per epoch, entropy bonus 0.001, REINFORCE learning rate 3e-3) and the defaults for warm starts. The imitation champion is trained on the full field without a curriculum and does not use the reward; it is the same network in every block and in the second paper.

### 2.2 The rewards

| component | default | far-sighted block | shaped block |
| --- | --- | --- | --- |
| discount | 0.98 (half-life 34 ticks) | **0.995** (138 ticks) | 0.995 |
| win | 5 | **10** | 10 |
| approach (progress toward water while thirsty, grass while hungry, per cell) | 0 | 0 | **0.5** |
| survival per tick, need gain, kill, damage, death, placement | 0.01, 0.5, 1, -2, -3, 2 | unchanged | unchanged |

The evolution block used the default reward and changed the fitness instead: days survived weighted 3 and kills weighted 0 in the genetic algorithm's fitness, three rounds of games per generation for both methods, and a 16-node hidden layer for the genetic algorithm's network.

### 2.3 The lessons

The combat curriculum: survive (no opponents, no circle, bar 0.6 survival share), survive the rules (circle and sponsors on, bar 0.3), **hunt 1 passive** (one opponent with aggression 0 and caution 1, judged on kills per copy per game against 0.5), **hunt 1 aggressive** (aggression 1, caution 0, the same bar), beat 1, 3, 7, 11 and 23 (validation win rate 0.5), generalise (random layouts and rules). Promotion needs the lesson's metric to average at least its bar over the last five iterations; there is no timeout. The evolution block used the plain lessons of [P2], without the hunting lessons, because neither method had reached a lesson with opponents.

### 2.4 Criterion, extension, tournament, statistics and behaviour

As in [P2] sections 2.5 to 2.7: 150 iterations first, then up to 3,000 more for a variant short of the win criterion (validation win rate 0.5 over five iterations, all on the last lesson), capped by iterations only; the 75-game tournament on seeds 50000 to 50074 with Wilson intervals and Fisher tests from `analyze_comparison.py`. New here: `analyze_behaviour.py` replays every champion on 30 of the tournament's seeded games with six copies and reports the attack and flee shares with most of the field alive and in the final few, attack as a share of attack-or-flee decisions when hurt (health under 40 percent) and healthy (over 60 percent) with the counts behind them, the mean distance to the nearest visible tribute early and late, the draw rate (alive at the cutoff without winning), and deaths by cause. A share over no decisions is reported as unmeasured, not as zero.

### 2.5 Procedure, hardware and how the run went

```bash
bash experiments/run_rewards.sh                     # started 2026-09-07 05:55, REWARDS DONE 2026-09-09 06:33
python experiments/analyze_comparison.py results/rewards_<block>_<stamp>
python experiments/analyze_behaviour.py results/rewards_<block>_<stamp> --games 30 --workers 6
python experiments/render_champions.py results/rewards_<block>_<stamp> --max-frames 200
```

One seed (0) per variant; an 8-core Mac with 6 worker processes; 48.6 hours of wall clock over three blocks (15.7, 19.0 and 13.9 hours). The second block lost 5.6 hours to the Mac sleeping: the sleep guard had been bound to the first block's process and exited with it, and the machine entered 46 maintenance sleeps of up to 17 minutes until a guard was bound to the script's shell; the sleeps cost wall clock only, because the extension is capped by iterations. The main process stayed under 0.8 GB except during saves, which peaked at 1.8 GB while rendering the score animation of a 3,150-row run; the memory failure of [P2] did not recur.

## 3. Results

### 3.1 Data preparation

Every learning row of every variant is in each page's `summary.json.gz`; promotions are read from the stage column (the first iteration on each stage); the tables below use the `results.csv` each run wrote and the statistics in `analysis/stats.md`. Survival on a lesson is compared as 50-iteration means at the start and the end of a learner's time on it.

### 3.2 The hunting lessons, and who passed them

| block | variant | criterion | iterations | first iteration on each lesson |
| --- | --- | --- | --- | --- |
| far-sighted | reinforce_cold | no | 3,150 | rules 187, hunt passive 376, then 2,775 iterations there |
| far-sighted | reinforce_warm | **yes, 709** | 709 | rules 6, hunt passive 11, hunt aggressive 139, beat 1 at 144, 3 at 149, 7 at 154, 11 at 168, 23 at 331, generalise 665 |
| far-sighted | ppo_cold | no | 3,150 | rules 18, hunt passive 47, then 3,104 there |
| far-sighted | ppo_warm | no | 3,150 | rules 6, hunt passive 11, hunt aggressive 36, beat 1 at 41, 3 at 46, 7 at 51, 11 at 61, 23 at 106, then 3,044 there |
| shaped | reinforce_cold | no | 3,150 | rules 111, hunt passive 201, then 2,950 there |
| shaped | reinforce_warm | no | 3,150 | rules 6, hunt passive 11, then 3,140 there |
| shaped | ppo_cold | no | 3,150 | rules 16, hunt passive 71, then 3,080 there |
| shaped | ppo_warm | no | 3,150 | rules 6, hunt passive 11, then 3,140 there |
| evolution | genetic | no | 3,150 | survive throughout |
| evolution | neat | no | 3,150 | survive throughout |

The passive hunting lesson held six of the eight reinforcement learners for their whole extension, 18,000 of the 24,000 extension iterations in the two blocks. The two that passed it, the warm starts of the far-sighted block, passed in 5 and 25 iterations. The arithmetic explains both. A copy's kills count every tribute it kills, other copies included; with six copies and one opponent, hunting the opponent can yield at most one kill per game, 0.17 per copy, below the bar of 0.5, so the bar can only be met by copies killing each other. The warm starts inherit the imitation champion's willingness to fight whoever is in reach, and in the far-sighted block they met each other; under the shaped reward they spread out toward water and grass and did not. The cold starts, which do not fight, sat on a lesson they could not pass: cold REINFORCE's best five-iteration mean was 0.49 kills per copy. The lesson was designed on the first day of the run and its flaw was noticed on the same day, from the user's observation that the opponent seemed too far away; the run was allowed to finish so that the reward blocks could be read as they were, and the fix is in section 5.

Warm REINFORCE, the one reinforcement learner that graduated, then climbed the opponent ladder in 24 iterations (144 to 168) and needed 163 more for beat 23 and 44 for generalise; it met the criterion at 709. Warm PPO in the same block climbed to beat 23 by iteration 106 and sat there for 3,044 iterations while its entropy rose from 0.48 to 1.73, the un-sharpening [P1] reported for warm PPO on the defaults.

### 3.3 Learning curves

| block | variant | survival on the hunting lesson, first 50 | last 50 | entropy start | end | survival slope per 100 iterations |
| --- | --- | --- | --- | --- | --- | --- |
| far-sighted | reinforce_cold | 0.33 | 0.34 | 2.68 | 1.64 | +0.9 (p = 1e-71) |
| far-sighted | ppo_cold | 0.36 | 0.78 | 2.68 | 0.48 | +4.9 (p = 6e-311) |
| far-sighted | reinforce_warm | 0.36 | 0.36 | 0.48 | 0.74 | +9.5 (p = 2e-38) |
| far-sighted | ppo_warm | 0.37 | 0.37 | 0.48 | 1.73 | +1.5 (p = 1e-126) |
| shaped | reinforce_cold | 0.32 | 0.56 | 2.68 | 0.58 | +5.1 (p = 0) |
| shaped | ppo_cold | 0.34 | 0.75 | 2.67 | 0.48 | +3.2 (p = 2e-149) |
| shaped | reinforce_warm | 0.35 | 0.53 | 0.48 | 1.25 | +2.9 (p = 2e-230) |
| shaped | ppo_warm | 0.35 | 0.70 | 0.49 | 0.99 | +6.1 (p = 0) |
| evolution | genetic | 0.13 (survive) | 0.22 | 1.78 | 0.75 | +1.3 (p = 0) |
| evolution | neat | 0.14 (survive) | 0.17 | 1.84 | 0.76 | +0.9 (p = 0) |

Under the sparse far-sighted reward, three of the four learners' survival on the hunting lesson did not move in 3,000 iterations; only cold PPO, whose entropy fell to the imitation champion's 0.48, learned to survive that arena (0.36 to 0.78). Under the shaped reward every learner's survival rose, by 18 to 41 points, and cold REINFORCE's training score by a factor of fifteen (2.2 to 33.3); the approach term pays for something every learner can do. The charts are on each block's page (`analysis/survival_smoothed.png`, `entropy_smoothed.png`).

### 3.4 The tournament

75 games per champion, six copies against 23 voting brains, win rate with the 95 percent Wilson interval, mean survival in ticks and kills per copy per game.

| block | variant | wins / 75 | win rate | interval | survival | kills |
| --- | --- | --- | --- | --- | --- | --- |
| both | imitation | 12 | 0.160 | 0.094 to 0.259 | 174 | 0.64 |
| far-sighted | reinforce_warm | 12 | 0.160 | 0.094 to 0.259 | 278 | 0.28 |
| far-sighted | ppo_cold | 10 | 0.133 | 0.074 to 0.228 | 237 | 0.05 |
| far-sighted | ppo_warm | 2 | 0.027 | 0.007 to 0.092 | 228 | 0.00 |
| far-sighted | reinforce_cold | 0 | 0.000 | 0.000 to 0.049 | 126 | 0.04 |
| shaped | **ppo_warm** | **15** | **0.200** | 0.125 to 0.304 | 245 | 0.06 |
| shaped | reinforce_warm | 11 | 0.147 | 0.084 to 0.244 | 192 | 0.11 |
| shaped | reinforce_cold | 1 | 0.013 | 0.002 to 0.072 | 189 | 0.02 |
| shaped | ppo_cold | 0 | 0.000 | 0.000 to 0.049 | 203 | 0.02 |
| evolution | genetic | 0 | 0.000 | 0.000 to 0.049 | 110 | 0.00 |
| evolution | neat | 0 | 0.000 | 0.000 to 0.049 | 102 | 0.00 |

![Far-sighted block](analysis/tournament_win_rate_ci.png)

### 3.5 Statistical tests

Two-sided Fisher exact tests on wins of 75, within and across runs on the same seeds.

| comparison | wins | p |
| --- | --- | --- |
| warm PPO, shaped against far-sighted | 15 against 2 | 0.001 |
| warm PPO, shaped against the second paper's warm PPO on the plain lessons | 15 against 2 | 0.001 |
| warm PPO, shaped against imitation | 15 against 12 | 0.67 |
| warm PPO, shaped against the second paper's warm REINFORCE | 15 against 22 | 0.26 |
| cold PPO, far-sighted against shaped | 10 against 0 | 0.001 |
| cold PPO, far-sighted against the second paper's cold PPO (graduated) | 10 against 12 | 0.82 |
| warm REINFORCE, far-sighted against the second paper's on the plain lessons | 12 against 22 | 0.08 |
| warm REINFORCE, shaped against the same | 11 against 22 | 0.048 |
| warm REINFORCE, far-sighted against shaped | 12 against 11 | 1.0 |
| cold REINFORCE, far-sighted against the second paper's (graduated seven lessons) | 0 against 7 | 0.014 |
| warm against cold, far-sighted: REINFORCE; PPO | 12 against 0; 2 against 10 | 0.0003; 0.031 |
| warm against cold, shaped: REINFORCE; PPO | 11 against 1; 15 against 0 | 0.005; 0.00002 |

### 3.6 Behaviour

Thirty replayed games per champion, six copies each. The attack share is the share of all decisions that attack, with most of the field alive and in the final few; attack or flee is attack as a share of attack-or-flee decisions with someone in sight, when hurt and when healthy, with the count of such decisions; distance is to the nearest visible tribute in cells; need deaths are deaths from thirst or hunger of all deaths.

| block | variant | kills | attack share, most alive | final few | attack or flee, hurt | healthy | distance, early | late | draws | need deaths |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| both | imitation | 0.67 | 0.013 | 0.012 | 0.05 (478) | 0.08 (4,027) | 4.2 | 5.1 | 0.00 | 39 of 175 |
| far-sighted | reinforce_warm | 0.31 | 0.000 | 0.003 | 0.01 (180) | 0.01 (8,877) | 6.4 | 5.6 | 0.00 | 70 of 172 |
| far-sighted | ppo_cold | 0.04 | 0.000 | 0.001 | unmeasured | 0.04 (48) | 3.1 | 2.1 | 0.08 | 58 of 164 |
| far-sighted | ppo_warm | 0.00 | 0.000 | 0.000 | 0.08 (25) | 0.00 (753) | 6.4 | 6.4 | 0.00 | 106 of 178 |
| far-sighted | reinforce_cold | 0.05 | 0.000 | unmeasured | unmeasured | 0.13 (70) | 4.7 | unmeasured | 0.00 | 122 of 180 |
| shaped | ppo_warm | 0.04 | 0.000 | 0.000 | unmeasured | unmeasured | 4.2 | 3.0 | 0.06 | 41 of 161 |
| shaped | reinforce_warm | 0.13 | 0.000 | 0.005 | 0.00 (29) | 0.03 (883) | 4.5 | 3.6 | 0.01 | 69 of 174 |
| shaped | reinforce_cold | 0.03 | 0.000 | 0.000 | unmeasured | unmeasured | 3.0 | 3.7 | 0.00 | 42 of 179 |
| shaped | ppo_cold | 0.03 | 0.000 | 0.000 | 1.00 (1) | 1.00 (1) | 3.3 | 1.2 | 0.00 | 19 of 180 |
| evolution | genetic | 0.00 | 0.000 | unmeasured | unmeasured | unmeasured | 4.8 | unmeasured | 0.00 | 98 of 180 |
| evolution | neat | 0.01 | 0.000 | unmeasured | 0.00 (3) | 0.00 (39) | 4.3 | unmeasured | 0.00 | 97 of 180 |

Three patterns. No champion's attack share is higher in the final few than with the field full; the late convergence the brief hoped a longer horizon would produce did not appear in either block. The reinforcement learners' kills are not their choices: warm REINFORCE in the far-sighted block, at 0.31 kills per copy, attacks in 1 percent of its 9,057 combat decisions, and five of the eight learners never chose attack or flee at all in 30 games, so their kills are opponents who died attacking them (cold PPO in the shaped block ends its games 1.2 cells from the nearest tribute and dies to weapons or fists in 154 of 180 deaths). The shaped reward's effect is on the needs column: need deaths fell for every learner against the far-sighted block, most for cold REINFORCE (122 to 42 of 180) and warm PPO (106 to 41). The imitation champion is the only policy in the table that both attacks when healthy and kills: 0.67 per copy, 8 percent of its healthy combat decisions.

### 3.7 The champions in action

One tournament game per champion on seed 50000, at most 200 frames, in each page's `gifs/` folder. None of the eleven champions won that game. The imitation champion killed four tributes in 230 ticks; warm REINFORCE (far-sighted) survived 351 ticks with no kill; warm PPO (shaped) 278 ticks with no kill; the genetic algorithm's champion 89 ticks and NEAT's 113, both dead of thirst before the first day was over twice.

### 3.8 Cost

| block | variant | seconds per iteration | hours |
| --- | --- | --- | --- |
| far-sighted | reinforce_cold; ppo_cold | 7.7; 5.6 | 6.7; 4.9 |
| far-sighted | reinforce_warm; ppo_warm | 3.7; 3.2 | 0.7; 2.8 |
| shaped | reinforce_cold; ppo_cold | 4.6; 7.5 | 4.1; 6.6 |
| shaped | reinforce_warm; ppo_warm | 6.1; 2.7 | 5.3; 2.4 |
| evolution | genetic; neat | 7.0; 8.6 | 6.1; 7.6 |

Forty-nine hours of training, of which about 42 were spent on lessons that were not passed: 18,000 iterations on the hunting lesson and 6,000 generations on survive. The shaped block's seconds include the 5.6 hours of sleep.

## 4. Discussion

### 4.1 Interpretation against the hypotheses

**Question 1, the horizon, is not answered.** The far-sighted reward could only be read on the two learners that reached the full field, and one of them, warm PPO, spent its budget stalled on beat 23 with a rising entropy, as it does on the defaults. Warm REINFORCE reached the criterion and won 12 of 75 with 0.28 kills per copy; on the plain lessons with the default reward it won 22 with 0.30, and it attacked in 1 percent of its combat decisions under both. If the longer horizon and larger win bonus changed anything in its behaviour, the evaluation vector did not see it; the difference in wins (p = 0.08) is as consistent with the different curriculum, which cost it 657 more iterations to graduate, as with the reward. The cold starts never left the hunting lesson, so their tournament games were their first sight of the full field and say nothing about the reward.

**Question 2, shaping, is answered, and not as hypothesised.** The approach term did not speed the survival lessons (cold REINFORCE reached the rules at 111 against 187, cold PPO at 16 against 18; the warm starts reached them at 6 in both blocks) and it did change what the champions do: every learner survived longer on the hunting arena, died less of thirst and hunger, and fought no more. Warm PPO under shaping is the block's winner, at 15 of 75 against 2 without shaping, by surviving 245 ticks and drawing 6 percent of its copies at the cutoff. The dense term made better survivors. It made no hunters, and the brief's warning that shaping injects the designer's assumptions about what is useful is the reading: the assumption paid was that water and grass matter, and the learners agreed.

**Question 3, evolution, is answered in the negative.** A survival fitness, a 16-node network and three rounds per generation left the genetic algorithm at a survival share of 0.22, below the 0.39 the default settings reached in [P2] in a similar number of generations, and NEAT at 0.17 with 99 hidden nodes. Both populations converged (entropy 1.8 to 0.75) on policies that die of thirst. The hypothesis that the search space was NEAT's problem is untested here, because the network was made smaller for the genetic algorithm only; the growing-interface variant of NEAT that starts from 100 connections instead of 816 is the test, and it is drafted for the next release.

**Question 4, the hunting lessons, is answered.** They do not teach hunting. A bar that six copies can reach only by killing each other selects for fighting one's own kind, which the warm starts do and the cold starts do not, and the cold starts' 12,000 iterations on it taught them the arena and nothing about the opponent. The one measurable effect of the lesson is that cold PPO in the far-sighted block, which spent 3,104 iterations on it, learned to keep 2 cells from the nearest tribute and still not attack.

### 4.2 What the behaviour vector adds

The tournament table alone would have ranked the shaped warm PPO first and called the shaped reward a success. The behaviour table shows a policy that never attacks, never flees, draws 6 percent of its games and wins the rest by outliving the field, which is the hider of the second paper with better hydration. It also shows that kills per copy in the tournament table are not a measure of aggression for these learners: warm REINFORCE's 0.28 come from being attacked. The brief's point, that two policies can share a kill rate and differ completely, is borne out within one run: imitation and warm REINFORCE in the far-sighted block both win 12, and one of them chooses to attack while the other does not.

### 4.3 The budget

Every extension in this experiment ran to its cap, and 42 of 49 hours went to lessons that were not passed. The extension is a single budget per variant with no per-lesson limit, by the user's earlier decision that cold starts should keep learning until they graduate; with a lesson that cannot be passed, that decision spends the whole budget in one place. The next release replaces it with a patience per lesson (1,000 iterations without promotion, then the lesson is recorded as failed and the learner moves on), which bounds the cost of a bad lesson and gives every lesson a number.

### 4.4 Comparison with the source videos and the literature

The zombie-arena video [2] that shaped this project's PPO never needed a hunting lesson: its arena has one kind of enemy that comes to the player, so survival and fighting are the same skill. Here they are different skills with different rewards, and the results are the ordinary story of reward shaping [3]: a dense term is learned first and can be learned instead. Potential-based shaping [4], which the brief recommends and which is drafted for the next release, is the principled alternative, because it cannot change which policy is optimal; the approach term used here is not potential-based and did change what was learned. The brief's horizon argument is a standard one [5]; it remains untested here for the reason given in 4.1.

### 4.5 Limitations

One seed per variant, as before, so every difference between variants is a difference between two networks. Thirty replayed games per champion for the behaviour vector are enough for the shares (thousands of decisions each) and not for the win and draw rates, which are taken from the 75-game tournament. Three of the eleven champions never reached a state the vector measures, so their rows carry unmeasured cells rather than numbers. The far-sighted and shaped blocks differ in one weight and the evolution block in three settings and a curriculum, so the evolution block is not a controlled comparison with [P2]. The second block's 5.6 hours of sleep affected wall clock only, but the seconds-per-iteration column of that block includes them.

## 5. Conclusion and next steps

The third experiment set out to test the reward brief's horizon argument and instead measured its own curriculum: the hunting lessons it introduced cannot be passed by hunting, and they consumed the budget that would have carried the cold starts to the full field. Within that constraint the shaped reward's effect is clear and specific: it teaches survival, lowers deaths from thirst and hunger, raises the tournament win rate of the warm PPO start to the best of the experiment (15 of 75), and produces no fighting at all. The far-sighted reward's effect on fighting is not visible in the one learner that reached the field under it, and evolution did not respond to a survival fitness.

The next release (0.9.0, drafted and checked during this run) changes what this experiment found wanting, in this order: the hunting lessons are judged on a hunt rate, the share of games in which a copy killed anyone, on a 60 by 60 arena; every lesson has a patience of 1,000 iterations, after which it is recorded as failed and the learner moves on; a legality mask forbids actions the world cannot execute; a loot-and-recovery lesson joins the fine lessons; the reward gains the brief's field-decayed survival, endgame kill bonus, potential-based shaping, a hazard term and contextual potentials; the behaviour vector gains time of first attack, placement and resource competence; growth on plateau, the policy change across every network morph, and topology charts join the growing-network programme. Experiment 4 then runs three blocks back to back on the corrected lessons: growth against size for the gradient methods with masks on for PPO, NEAT plain against growing-interface against cascade with the genetic algorithm as reference, and the discount sweep the brief asked for first, at 0.95, 0.9715, 0.98, 0.99, 0.995, 0.9975, 0.9979 and 0.999 with PPO's lambda crossed at the two long horizons, judged by the tournament and the behaviour vector.

## References

[P1] *Which way should a tribute learn? Imitation, evolution and policy gradients in a simulated Hunger Games.* [../full_methods/paper.md](../full_methods/paper.md), 2026-09-03.

[P2] *Lessons before opponents: can a tribute learn the game from scratch if it is taught one thing at a time?* [../lessons_methods/paper.md](../lessons_methods/paper.md), 2026-09-06.

[B] *Reward Engineering for the Infinite Hunger Games: Survival, Spectacle, and Realistic Tribute Strategy.* Research brief prepared for this project, 2026-09-06 (not in the repository).

[1] *Infinite Hunger Games*, the source video. https://youtu.be/dS3tgfNN1HM

[2] The PPO zombie-arena video that shaped the training dashboard and curriculum (see [P1], reference 2).

[3] Randløv, J. and Alstrøm, P. (1998). Learning to drive a bicycle using reinforcement learning and shaping. *ICML*.

[4] Ng, A. Y., Harada, D. and Russell, S. (1999). Policy invariance under reward transformations: theory and application to reward shaping. *ICML*.

[5] Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*, second edition, chapter 3 (returns and discounting). MIT Press.
