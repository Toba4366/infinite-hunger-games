# Results: the reward-term ablations (experiment 4, block 6)

**Runs:** eight folders `results/ablation_<term>_s0_<stamp>`; each cell's artefacts are under [cells/](cells/) (its `results.csv`, `config.json`, generated report, statistics, behaviour report and lesson chart) and the whole table is [cells_ablation.csv](cells_ablation.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0), stamped in every cell's `config.json`.
**Command:** `experiments/run_ablations.sh` with `GAMMA=0.9975` (chosen by the discount sweep), `BUDGET=1000`, `PATIENCE=1000`, `SEEDS=0`, which runs, for each cell:

```bash
python experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 --extend-iterations 1000 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --games 75 --workers 6 --seed 0 --config reward.discount=0.9975 --config <the one term set to 0> --name ablation_<term>_s0
```

**Why it exists:** the reward-engineering brief's second question. The reward has seven terms (a survival tick, kill, placement, damage taken, death, the need-gain heuristic for drinking and eating, and the win), and nobody had measured what each one teaches. Each cell removes one term at the discount the sweep chose, and one more cell replaces the need-gain heuristic with potential-based shaping on the thirst, hunger and health bars (Ng, Harada and Russell, 1999: a shaping term that cannot change which policy is best). The question for each: does the learner still learn the skill that term was meant to teach?
**Machine:** an 8-core Apple M1, 6 workers, 28.9 hours in all (2026-09-15 02:45 to 09-16 07:40), 2.7 to 4.7 hours per cell, no sleep stalls.

## What was run

Five variants per cell: `imitation` against the full field (the reward does not touch it, so it is the same 12-of-75 champion in every cell), `reinforce_cold` and `ppo_cold` on the cold-start settings, `reinforce_warm` and `ppo_warm` from the imitation champion on the defaults; the combat lessons, 150 iterations then up to 1,000 more until the win criterion (the brief's screening budget), then the 75-game tournament. One seed.

**Cold REINFORCE won no game in any cell**, here or in any of the other 35 sweep runs. At this budget it never gets past the early lessons (survival 102 to 130 ticks in the tournament), so its champion meets the full field for the first time in the tournament; the sweeps say nothing about it and it is left out of the tables below.

## The cells

Wins of 75 in the tournament, the tournament kills per copy, survival in ticks, and from the 30 replayed games per champion the share of copies that died of thirst or hunger and the attack share among the final few. `criterion` is the iteration the win criterion was met, or `never`.

| cell | warm REINFORCE: criterion, wins, kills, survival, need deaths | cold PPO: criterion, wins, kills, survival, need deaths, late attack share | warm PPO: criterion, wins, kills |
| --- | --- | --- | --- |
| baseline (all terms) | 516, **21**, 0.45, 249, 0.34 | 909, 18, 0.04, 311, 0.58, 0.000 | never, 12, 0.17 |
| no survival tick | 115, 23, 0.37, 265, 0.39 | 450, **7**, 0.06, 228, 0.54, 0.005 | never, 7, 0.04 |
| no kill reward | 264, 12, **0.19**, 233, 0.47 | 858, 10, 0.04, 238, 0.55, 0.000 | never (beat 23 forced), 1, 0.00 |
| no placement | never, **5**, 0.06, 224, 0.38 | never, 22, 0.07, **354**, 0.46, 0.002 | never, 3, 0.02 |
| no damage penalty | 488, 17, 0.61, 243, 0.36 | 479, 15, **0.14**, 292, 0.52, 0.003 | never, 2, 0.05 |
| no death penalty | 803, 12, 0.19, 221, 0.33 | 552, 20, 0.13, 260, 0.52, 0.011 | never (beat 23 forced), 0, 0.00 |
| no need gain | 112, 16, 0.36, 245, 0.33 | never, 8, 0.02, 213, **0.75**, 0.000 | never, 5, 0.06 |
| potential shaping instead of need gain | 195, **26**, 0.48, 289, 0.37 | never (hunt 1 passive forced), 11, 0.03, 228, 0.54, 0.001 | never, 10, 0.08 |

![Wins and kills by cell](by_cell_ablation.png)

## What the cells say

Every test is a two-sided Fisher exact test on 75 games against the baseline cell, and on one seed a difference of ten wins is about the edge of significance.

- **The placement bonus is what keeps warm REINFORCE at the top.** Without it the warm learner never met the criterion and won 5 of 75 against 21 (p = 0.001), with its kills down from 0.45 to 0.06 per copy. Cold PPO did not miss it (22 against 18, p = 0.58): it survived longest of any champion in the sweeps, 354 ticks, and 19 percent of its copies were still alive at the cutoff without winning, against 13 percent with the bonus. Placement is the term that tells a survivor that outliving twenty tributes beats outliving ten.
- **The survival tick and the need-gain term are what a cold PPO learns from first.** Without the survival tick cold PPO won 7 (p = 0.027); without the need-gain heuristic it never graduated, won 8 (p = 0.051) and lost three quarters of its copies to thirst or hunger. Warm REINFORCE, which already knows how to drink, lost nothing from either.
- **The kill reward is what keeps the teacher's fighting alive in warm REINFORCE**, and it is not what stops cold PPO from fighting. Without it warm REINFORCE's kills fell from 0.45 to 0.19 per copy and its wins from 21 to 12; cold PPO's kills were 0.04 with the term and 0.04 without. Violence does not emerge from the win objective alone at this budget, which was the brief's question for this cell.
- **Removing the damage or death penalty is the only change that made cold PPO fight more**: kills 0.14 and 0.13 per copy against 0.04, with survival down from 311 to 292 and 260 ticks, and wins unchanged (15 and 20). The penalties for being hurt are what a cold learner reads as "stay away".
- **Potential shaping did not replace the need-gain heuristic.** Warm REINFORCE liked it (26 wins, p = 0.48 against 21, and the longest survival of any warm champion at 289), but cold PPO under it never learned to hunt a passive opponent, was forced on by the patience and won 11. The potentials shape the bars, not the finding of water and grass, and at 1,000 iterations that was not enough.
- **Warm PPO ran to the cap in every cell** and won between 0 and 12, the same drift as in every experiment since the first.

## Learning curves and behaviour

Each cell's `curriculum_by_method.png`, `analysis/` charts and `behaviour/behaviour.md` are under [cells/](cells/). Two patterns hold across the cells: cold PPO's first attack comes after decision 350 to 440 in every cell where it attacks at all, and no cold champion attacks in more than 1.1 percent of its late-game decisions.

## Cost

| cell | hours | | cell | hours |
| --- | --- | --- | --- | --- |
| baseline | 3.7 | | no damage | 3.1 |
| no survival tick | 2.7 | | no death | 3.3 |
| no kill | 3.6 | | no need gain | 4.0 |
| no placement | 4.7 | | potential | 3.8 |

## Gotchas

- **One seed, 75 games.** The placement and survival-tick findings clear the test; the others are directions on one seed. The cells worth repeating at three seeds and a 3,000 budget are no placement, no damage and potential.
- **The discount suits PPO.** 0.9975 was chosen by the sweep's pooled mean, which cold REINFORCE pulled down and cold PPO pushed up; see [../horizon/README.md](../horizon/README.md).
- **The baseline cell is the same configuration as** `pareto_s0.01_w5`, `schedule_decay0_kill0`, `gamemaker_q1.0_d6.0`, `kill_k1`, `damage_d-2` and `placement_p2`, and all seven reproduced the same 21, 18 and 12 wins to the game. One day of compute went to repeats; the next launcher dedupes.
