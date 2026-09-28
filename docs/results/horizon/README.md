# Results: the discount sweep (experiment 4, block 5)

**Runs:** sixteen folders `results/horizon_g<discount>_s<seed>_<stamp>`, eight discounts by two seeds; the per-cell artefacts are under [cells/](cells/) (one folder per cell with its `results.csv`, `config.json`, generated report, statistics, behaviour report and retention matrices), the whole table is [cells.csv](cells.csv) and the two seeds pooled are [pooled.csv](pooled.csv).
**Code:** git tag `exp4-growth` (commit `1819a90`, release 0.9.0). Every cell's `config.json` stamps that commit.
**Command:** `experiments/run_growth.sh`, block 5, with the shared settings written out (`$g` over the eight discounts, `$seed` over 0 and 1):

```bash
python experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_combat \
  --iterations 150 --until-win 0.5 --window 5 --lesson-patience 1000 \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3 \
  --cold-set retention_games=5 --warm-set retention_games=5 \
  --games 75 --workers 6 --seed $seed --extend-iterations 4000 --config reward.discount=$g --name horizon_g${g}_s${seed}
```

**Why it exists:** the reward-engineering brief's first question. The discount sets how far ahead a decision can see: with the default 0.98 a reward loses half its value every 34 ticks, so a win 500 ticks away is worth almost nothing to an opening move while the next survival tick pays at once, and the brief calls hiding the rational policy under that horizon. Experiment 3 tried one alternative (0.995 with a bigger win bonus) and could not judge it, because its cold learners never left the first hunting lesson. This block sweeps the discount alone, with every other reward weight at its default, on the fixed lessons, for the two cold learners, over two seeds: 0.95 (half-life 13 ticks), 0.9715 (24 ticks, one game day), 0.98 (34), 0.99 (69), 0.995 (138), 0.9975 (277), 0.9979 (330, a reward one day away keeps 95 percent of its value) and 0.999 (693, longer than the 576-tick game). It also chose the discount the reward sweeps of blocks 6 to 11 ran on: `experiments/pick_discount.py` took the mean cold win rate over both seeds and picked 0.9975.
**Machine:** an 8-core Apple M1, 6 workers, 4.9 to 10.5 hours per cell, 110 hours in all (2026-09-10 12:54 to 09-15 02:45, the seed-0 0.98 cell included), no sleep stalls.
**Also here:** PPO's advantage horizon, GAE lambda 0.98 and 0.99 crossed with discounts 0.995 and 0.999 over the same two seeds, eight cells that the launcher refused and `run_growth_followup.sh` ran between 2026-09-25 and 09-28 (section below; table in [lambda_cells.csv](lambda_cells.csv)).

## What was run

Two cold variants per cell, `reinforce` and `ppo`, from random weights on the cold-start settings, on the combat lessons (survive, survive the rules, hunt 1 passive, hunt 1 aggressive, beat 1, 3, 7, 11 and 23, generalise), lesson patience 1,000, 150 iterations then up to 4,000 more until the win criterion, then the 75-game tournament on the project's fixed seeds. Seed 0 of 0.98 is the same run as the cold pair of [../growth_fixed/README.md](../growth_fixed/README.md) and reproduced it to the digit.

## The tournament, pooled over the two seeds (150 games per cell)

![Win rate, survival and kills by discount](by_discount.png)

| discount | half-life (ticks) | cold PPO wins / 150 | win rate | 95% Wilson | PPO criterion (seed 0, seed 1) | cold REINFORCE wins / 150 | win rate | 95% Wilson | REINFORCE criterion (seed 0, seed 1) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.95 | 13 | 18 | 0.120 | 0.077 to 0.182 | never, 1,365 | 17 | 0.113 | 0.072 to 0.174 | 3,474, never |
| 0.9715 | 24 | 13 | 0.087 | 0.051 to 0.143 | 1,193, 1,702 | 15 | 0.100 | 0.062 to 0.158 | 3,136, never |
| 0.98 | 34 | 14 | 0.093 | 0.056 to 0.151 | 1,429, 1,973 | **25** | **0.167** | 0.116 to 0.234 | 2,680, 3,543 |
| 0.99 | 69 | 26 | 0.173 | 0.121 to 0.242 | 381, 2,704 | 10 | 0.067 | 0.037 to 0.118 | never, never |
| 0.995 | 138 | 37 | 0.247 | 0.185 to 0.321 | 1,458, 1,503 | 23 | 0.153 | 0.104 to 0.220 | never, never |
| 0.9975 | 277 | **40** | **0.267** | 0.202 to 0.343 | 909, 1,206 | 21 | 0.140 | 0.093 to 0.205 | 3,583, never |
| 0.9979 | 330 | 30 | 0.200 | 0.144 to 0.271 | 2,689, 554 | 7 | 0.047 | 0.023 to 0.093 | never, never |
| 0.999 | 693 | 23 | 0.153 | 0.104 to 0.220 | 1,319, 1,855 | 9 | 0.060 | 0.032 to 0.110 | never, never |

**Cold PPO wants a horizon of a few hundred ticks.** Its win rate climbs from 0.09 at the default to 0.25 at 0.995 and 0.27 at 0.9975, then falls back to 0.15 at 0.999. Fisher exact tests, two-sided, on the pooled 150 games: 0.9975 against 0.98, 40 against 14, p = 0.0001; 0.995 against 0.98, 37 against 14, p = 0.0006; 0.9975 against 0.999, 40 against 23, p = 0.023; 0.9975 against 0.95, 40 against 18, p = 0.002; 0.99 against 0.98, 26 against 14, p = 0.061. Both seeds agree on the shape: seed 0 peaks at 0.995 (22 of 75) and seed 1 at 0.9975 (22 of 75), and both have 6 to 9 wins at every discount of 0.98 and below.

**Cold REINFORCE wants the default, and the long horizons break it.** Its best cell is 0.98 (25 of 150); at 0.9979 and 0.999 it wins 7 and 9 (p = 0.001 and 0.006 against 0.98) and never meets the criterion on either seed at any discount of 0.99 or above, except once at 0.9975 (seed 0, at 3,583). The `failed_lessons` column fills as the horizon lengthens: beat 7 and beat 11 at 0.99 and 0.995 (beat 3 as well on seed 1 at 0.995), beat 1 and beat 3 at 0.9979 on both seeds and at 0.999 on seed 1, and on seed 0 at 0.999 the first hunting lesson itself, so the champions there were pushed through most of the opponent lessons by the patience and met the field having learned little of it. A Monte Carlo return with no baseline beyond the running mean gets noisier as the discount rises, because the return then sums hundreds of rewards, and REINFORCE's gradient drowns in it where PPO's clipped, advantage-normalised update does not.

**A longer horizon made a better survivor, not a fighter.** Cold PPO's tournament survival rises from 267 ticks at 0.98 to 305 at 0.995 and 324 at 0.999, and its kills per copy stay between 0.01 and 0.08 at every discount; the best fighting cell is 0.99 at 0.075 kills, still an eighth of the imitation teacher's 0.64. So the extra wins at 0.995 and 0.9975 come from outliving a field that kills itself, not from killing it. That answers the brief's first question for this reward: the horizon alone turns a hider into a longer-lived hider.

## PPO's advantage horizon: GAE lambda against the discount

PPO does not use the discounted return directly. Generalised advantage estimation (Schulman and others, 2016) blends one-step value-function errors over a horizon set by lambda: at lambda 0 the advantage is the critic's one-step error, low in variance and biased by the critic; at lambda 1 it is the full discounted return, unbiased and noisy. The default here is 0.95. The brief asked whether a longer discount horizon needs a longer advantage horizon to go with it, so the two long discounts were crossed with lambda 0.98 and 0.99, cold PPO only, two seeds, the same lessons, cap and settings as the main sweep.

| discount | lambda | cold PPO wins / 150 | win rate | criterion (seed 0, seed 1) | forced lessons | against lambda 0.95 (main sweep) |
| --- | --- | --- | --- | --- | --- | --- |
| 0.995 | 0.95 | 37 | 0.247 | 1,458, 1,503 | none | |
| 0.995 | 0.98 | 16 | 0.107 | never, 2,340 | beat 7, 11, 23; beat 7 | 16 against 37, p = 0.002 |
| 0.995 | 0.99 | 2 | 0.013 | never, never | beat 7, 11, 23; both hunting lessons, beat 7, 11 | 2 against 37, p = 3e-10 |
| 0.999 | 0.95 | 23 | 0.153 | 1,319, 1,855 | none; beat 23 | |
| 0.999 | 0.98 | 35 | 0.233 | 2,477, 2,981 | beat 23; beat 23 | 35 against 23, p = 0.11 |
| 0.999 | 0.99 | 9 | 0.060 | never, never | beat 11, 23; beat 7, 11, 23 | 9 against 23, p = 0.014 |

**A longer advantage horizon hurts, and lambda 0.99 breaks cold PPO the way the long discounts broke REINFORCE.** At 0.995, raising lambda from 0.95 to 0.98 cut the wins from 37 to 16 (p = 0.002) and to 0.99 from 37 to 2 (p = 3e-10); at 0.999, lambda 0.99 cut them from 23 to 9. In all four lambda-0.99 cells the learner never met the criterion and was forced through two to four lessons, once including both hunting lessons, the first time a cold PPO failed those in the experiment. The one cell that went the other way, 0.999 with lambda 0.98 at 35 against 23, does not clear the test. Survival tells the same story: 292 ticks in that cell, 170 to 218 in the lambda-0.99 cells, against 305 and 324 at the default lambda.

The reading is that PPO's hump at 0.995 to 0.9975 in the main sweep depends on the short advantage horizon: the discount decides how far a reward reaches, and the critic with lambda 0.95 keeps the estimate of that reach low in variance. Push lambda towards 1 and the advantage becomes the Monte Carlo return, which is what REINFORCE uses, and which the discount sweep already showed cannot be learned from at these horizons and budgets. Kills per copy stayed between 0.01 and 0.04 in every lambda cell, so no cell found fighting either.

**Cost.** Seven of the eight cells took 3 to 5.6 hours of training. The first, 0.995 with lambda 0.98 on seed 0, took 37.3 hours at a median of 33 seconds per iteration against 5.2 in the others, because another process held the Mac's cores for a day and a half while it ran; its numbers are valid, its cost is not representative.

## How the champions behave (30 replayed games per champion)

From [cells.csv](cells.csv): attack share among the final few, the decision of the first attack, and the share of deaths from thirst or hunger. `never` means no attack in 30 games.

| discount | PPO attack share, final few (seed 0, 1) | PPO first attack (decision) | PPO need deaths | REINFORCE attack share, final few | REINFORCE first attack | REINFORCE need deaths |
| --- | --- | --- | --- | --- | --- | --- |
| 0.95 | 0.000, 0.000 | 390, never | 0.51, 0.59 | 0.001, 0.006 | 403, 412 | 0.48, 0.48 |
| 0.9715 | 0.001, 0.000 | 349, never | 0.50, 0.58 | 0.003, 0.004 | 445, 386 | 0.61, 0.75 |
| 0.98 | 0.002, 0.001 | 412, 401 | 0.51, 0.58 | 0.000, 0.008 | never, 435 | 0.53, 0.56 |
| 0.99 | 0.015, 0.005 | 409, 350 | 0.64, 0.56 | 0.000, 0.000 | never, never | 0.60, 0.67 |
| 0.995 | 0.000, 0.000 | 428, 294 | 0.56, 0.44 | 0.000, 0.000 | never, never | 0.59, 0.67 |
| 0.9975 | 0.000, 0.006 | 354, 419 | 0.58, 0.60 | 0.000, 0.000 | never, never | 0.62, 0.73 |
| 0.9979 | 0.000, 0.001 | 497, 466 | 0.51, 0.71 | 0.000, 0.000 | never, never | 0.80, 0.79 |
| 0.999 | 0.000, 0.001 | never, 443 | 0.60, 0.56 | 0.000, 0.000 | never, never | 0.66, 0.67 |

No champion in the sweep attacks in more than 1.5 percent of its late-game decisions, and most first attack after 350 to 500 decisions, if at all. Cold REINFORCE at 0.99 and above never attacked in 30 games on either seed. Half or more of every champion's copies die of thirst or hunger, rising to four in five for REINFORCE at 0.9979: the long-horizon REINFORCE champions were pushed past the survival lessons too, and starve.

## Learning curves and lessons

Each cell's `curriculum_by_method.png`, `analysis/` charts and retention matrices are under [cells/](cells/). Two things recur:

- **PPO's time to the criterion varies more by seed than by discount.** At 0.99 it was 381 iterations on seed 0 and 2,704 on seed 1 (with beat 23 forced); at 0.9979, 2,689 and 554. Time to graduate is not a usable measure of the discount at two seeds.
- **PPO's forced promotions are all on beat 23** (five cells of sixteen), never earlier; REINFORCE's start at beat 7 and creep earlier as the horizon lengthens.

## Cost

| cell | hours (seed 0, seed 1) | REINFORCE train hours | PPO train hours |
| --- | --- | --- | --- |
| 0.95 | 10.5, 7.1 | 3.7, 4.8 | 6.6, 2.0 |
| 0.9715 | 5.2, 7.4 | 3.3, 4.7 | 1.8, 2.6 |
| 0.98 | 4.9, 7.0 | 2.7, 3.9 | 2.1, 2.9 |
| 0.99 | 5.1, 8.9 | 4.5, 4.3 | 0.5, 4.3 |
| 0.995 | 7.1, 7.0 | 4.6, 4.4 | 2.4, 2.4 |
| 0.9975 | 5.2, 6.6 | 3.7, 4.5 | 1.4, 1.9 |
| 0.9979 | 8.8, 5.3 | 4.2, 4.3 | 4.3, 0.8 |
| 0.999 | 6.5, 7.4 | 4.3, 4.1 | 2.0, 3.1 |

REINFORCE costs about four hours per cell whatever the discount, because it nearly always runs to the 4,000-iteration cap; PPO's cost is its time to the criterion.

## Gotchas

- **The reward sweeps ran at 0.9975 because of this table.** The picker takes the mean cold win rate over both learners and both seeds; 0.9975 (0.203) edged 0.995 (0.200). Under PPO alone the two are within noise of each other; under REINFORCE alone 0.98 would have won. The sweeps therefore measure their terms on a discount that suits PPO and not REINFORCE, and every cold REINFORCE row in them is a learner that did not graduate.
- **The lambda cells came from the follow-up launcher**, on the same commit, six days after the main sweep; the `config.json` of each stamps `8fbef8c`, a docs commit on top of `1819a90` with no source change.
- **Two seeds.** The PPO hump is significant against the default and against 0.999, but where its peak lies between 0.995 and 0.9975 is not resolved, and the REINFORCE cells at 0.98 and 0.995 are indistinguishable (25 against 23, p = 0.88).
- **The win bonus stayed at 5.** Experiment 3's far-sighted block also raised it to 10; that combination is rerun on the fixed lessons as the first block of experiment 5.
- **The hunt rates the hunting lessons were passed on are not in the learning rows** (queued for the next release); the retention matrices in each cell's `retention/retention.md` are the only record of greedy hunting skill.
