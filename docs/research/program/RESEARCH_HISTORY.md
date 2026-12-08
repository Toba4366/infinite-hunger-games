# Research history

The reconstructed scientific history of the Infinite Hunger Games program from the first experiment (2026-09-03)
to release 0.12.0 (2026-12-07), by experiment and release: what each asked, found, changed and left open. Every
date and number is traceable to a file in the repository; the path follows the claim. Where the five auditors who
rebuilt this history disagree, or where their reports did not reach the synthesis, the paragraph says so. The
graded claims are in [FINDINGS.md](FINDINGS.md), the questions in [RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml),
the runs in [EXPERIMENT_REGISTRY.yaml](EXPERIMENT_REGISTRY.yaml).

Paths are relative to the repository root. "Audit 1" covers experiments 1 and 2, "audit 2" experiments 3 and 4,
"audit 3" experiments 5 and 5b and releases 0.10 to 0.12, "audit 4" code and infrastructure. The fifth auditor's
report and the second half of the fourth did not reach the synthesizer (the task text was cut mid-report), so the
briefs in the repository root and the dashboard history are covered here only where another auditor or a file I
read speaks to them.

## Two rule regimes

Every number in this history belongs to one of two regimes, and counts are not comparable across them
(`README.md` line 183, the preamble of "Claims and evidence").

- Experiments 1 to 4 (releases 0.7.0 to 0.9.0): six learner copies per game, a promotion or criterion pass is a
  point bar (validation win rate 0.5, later lesson bars 0.6 and 0.3, then 0.85) on a five-iteration window of two
  greedy games checked every iteration, no confirmation batch, a 75-game tournament of six copies among 24
  (`docs/results/full_methods/paper.md` section 2.4; `docs/results/lessons_methods/paper.md` section 2.5).
- Experiments 5 and 5b (0.10.3 and 0.11.1): one learner per game, every window must beat luck at alpha 0.01 and
  then be confirmed on 60 fresh games, non-win bars at the voting brain's measured level, the solo tournament's
  chance line 1 in 24 (`CHANGELOG.md` lines 426-530). 0.11 added alpha spending across attempts, rotating
  validation seeds and a 0.03 margin (`CHANGELOG.md` lines 280-425), so experiment 5b ladders are not experiment 5
  ladders either (`docs/results/frontier/paper.md` section 6).

The fifth paper's own reinterpretation: under the earlier rules 219 variants produced 100 criterion passes with
tournament rates up to 0.39; under the 0.10 rules 118 learners produced four, with rates up to 0.16
(`docs/results/frontier/paper.md` section 4.1, line 139). The 219 is paper 4 section 3.2 (`growth_fixed/paper.md` line 84:
219 variants, 119 to their cap without the criterion); no script reproduces the count (TD-049).

## Before the first experiment (2026-09-02)

Releases 0.1.0 to 0.6.0 shipped in one day: the simulator, the dashboard, the research toolkit, imitation
pretraining, the five methods (imitation, REINFORCE, PPO, a genetic algorithm, NEAT), the opponent curriculum
(1, 3, 7, 11, 23 opponents) and the 75-game tournament (`CHANGELOG.md` lines 1018-1282; commits 474bfa8 to
169e83d, 2026-09-02). Two simulator sweeps of the `chaos` parameter from that day survive as
`results/chaos_20260902_051613` and `results/chaos_20260902_234909`; no page under `docs/results/` describes them
and audit 1 found no preserved `run_sweep.py` result, so the project has never published a claim about the
simulator's own sensitivity.

## Experiment 1: which method, and is a warm start worth it (2026-09-03, release 0.7.0)

**Asked.** Which training method reaches a winning policy and how fast; whether a warm start from the imitation
champion beats a cold start; which method is simplest by lines of code; and, in two supplementary blocks, how wide
the network must be and whether the initialiser matters (`docs/results/full_methods/paper.md` section 1.3).

**Ran.** `experiments/run_full.sh`: `results/full_methods_20260903_025758` (five methods, cold and warm, 150
iterations then up to 1,000 more or two hours, seed 0, about 11 hours), `results/sizes_20260903_135744` (16, 64x32,
128x64; 80 iterations), `results/initializers_20260903_143756` (Xavier uniform, He uniform, zeros; 80 iterations),
and the cold-start sensitivity sweep `results/sensitivity_20260903_153031` via `experiments/run_sensitivity.sh`
(14 variants over learning rate, entropy bonus and episodes per epoch; 150 iterations). Tags `exp1-methods`
(b28469f) and `exp1-sweep` (281dda6); the tag objects were created on 2026-09-05 (commit 2301656 "Tag the
experiments") and point at commits from 2026-09-03 (`docs/results/README.md` lines 52-53; `git for-each-ref`).

**Found.** Only imitation (epoch 70) and warm REINFORCE (iteration 62) met the criterion; no cold start did in
1,150 iterations; GA and NEAT never left one opponent (`docs/results/full_methods/results.csv`: reached_criterion
True only for imitation and reinforce_warm; win rates 0.16 and 0.173). Warm REINFORCE beat cold REINFORCE 13
against 0 of 75 (Fisher p = 0.0001) but not imitation (13 against 12, p = 1.00)
(`docs/results/full_methods/analysis/stats.md`, cited by audit 1). Warm PPO's entropy rose from 0.45 to 1.82
during fine-tuning and cold PPO ended ahead of it (5 against 2, p = 0.44). Lines of code: imitation 525, REINFORCE
753, GA 759, PPO 894, NEAT 981 (`results.csv` lines_of_code column). Sizes: imitation at 16 nodes reached 0.72
accuracy and 0 of 75 in 80 epochs; warm PPO at 16 nodes won 18 of 75, the most of any experiment-1 champion.
Initialisers: zeros never learn (accuracy 0.11, the symmetry problem); He uniform's imitation met the criterion at
epoch 28 and then won 1 of 75. Sensitivity: 16 episodes per epoch took cold PPO to seven opponents by iteration 72
against 322 at the default and gave the sweep's only tournament wins (4 of 75); entropy 0.001 and learning rate
3e-3 helped on training measures; no sweep variant met the criterion (`docs/results/sensitivity/README.md`).

**Changed.** Release 0.7.0 on 2026-09-03 (`CHANGELOG.md` lines 904-1017, tag v0.7.0): game-level win rates,
promotion on wins without a timeout, the win criterion and extension phase, `analyze_comparison.py`,
`render_champions.py`, the first paper, the README's "Claims and evidence" table, and the lesson curriculum
(`CurriculumConfig.lessons`) that experiment 2 would use. The cold settings 16 episodes, entropy 0.001, learning
rate 3e-3 were adopted wholesale for experiment 2's cold variants without a cell that tested the combination
(`docs/results/sensitivity/README.md` Limitations; `experiments/run_lessons.sh`).

**Left open.** Every cell is one training run at seed 0; champions were chosen by validation score regardless of
curriculum stage (`docs/results/full_methods/paper.md` section 4.5); the criterion is a window of two games checked
every iteration, which both papers call passable by luck; the warm-PPO remedy ("a gentler learning rate") was
stated and never tested; the README row "fine-tuning then beats the teacher" rests on 13 against 12, p = 1.00
(`README.md` claims table, row 1). Audit 1's provenance finding: commit b28469f changed
`hunger_games/research/comparison.py` three minutes after the `full_methods` run started, and no experiment-1 or -2
`config.json` carries a `code_version` stamp (the field arrived in 0.8.0), so the pages' tag attributions rest on
timestamps.

## Experiment 2: lessons before opponents (2026-09-03 to 09-07, release 0.8.0)

**Asked.** Whether a curriculum of lessons (survive, survive the rules, beat 1, 3, 7, 11, 23, generalise) lets a
cold start learn the game; whether the warm start's advantage survives it; whether it helps evolution; and whether a
lessons-trained champion is stronger than a ladder-trained one (`docs/results/lessons_methods/paper.md` section 1.3).

**Ran.** `experiments/run_lessons.sh` launched `results/lessons_methods_20260903_201917` at 20:19 on 2026-09-03
(150 iterations then up to 16,000 more or 14 hours per variant); tag `exp2-lessons` (ba0a958, committed at 20:23,
four minutes after launch, changing the survival bars in `training/common.py`; audit 1). On 2026-09-06 at 08:42
the process was killed by the kernel after about 60 hours, at iteration 7,296 of cold REINFORCE's extension, before
the PPO extensions and the tournament; the cause was an 8 MB showcase recording kept per iteration
(`results/lessons_log.txt` line 18360; `docs/results/lessons_methods/paper.md` section 2.8; `CHANGELOG.md` 0.8.0
Fixed). The launcher continued to an aborted size block, `results/lessons_sizes_20260906_084404`, which has no page.
Commit 5599ee1 (tag `exp2-lessons-completion`) fixed the recording and added
`experiments/tournament_from_champions.py`; `run_lessons_completion.sh` then ran `results/lessons_ppo_20260906_100937`
(17.3 hours) and `results/lessons_sizes_20260907_033126` (1.8 hours). The killed run's tournament was rebuilt from
its saved champions (`docs/results/lessons_methods/REBUILT.md`). Audit 1 notes `docs/results/README.md` line 56 says
the completion started 09:48 while the folder stamp and page say 10:09.

**Found.** Cold REINFORCE graduated seven of eight lessons from random weights (promotions at 121, 183, 858, 1,148,
3,461, 3,628, 3,798) and won 7 of 75; cold PPO in the completion run graduated all eight, met the criterion at
1,761 and won 12 of 75, level with imitation's 12 (`docs/results/lessons_ppo/results.csv` win rate 0.16; README
claims rows "A cold start can graduate a lesson curriculum", "A cold PPO start can graduate the curriculum"). Warm
REINFORCE graduated in 45 iterations and won 22 of 75 (0.293, Wilson 0.202 to 0.404), against cold's 7 (p = 0.003)
and imitation's 12 (p = 0.078) (`docs/results/lessons_methods/results.csv`). Warm PPO ran to its 16,150 cap without
the criterion and won 2 (cold PPO 12 against warm 2, p = 0.009). GA and NEAT never left the survive lesson
(survival share 0.39 and 0.20 against a bar of 0.6 in 3,990 and 4,375 generations). Every size met the criterion in
`lessons_sizes`; 64x32 warm REINFORCE won 22, 16 nodes 18, 128x64 11 (`docs/results/lessons_sizes/results.csv`).
The imitation champion's tournament row is identical in six runs on three code versions (0.16 in every
`results.csv` read), so seeded training is reproducible.

**Changed.** Release 0.8.0 on 2026-09-07 (`CHANGELOG.md` lines 809-903, commit 8ec28c5, tags v0.8.0 and
exp3-rewards): masked and combat lessons, per-side overrides (`--cold-set`, `--warm-set`, `--cold-config`), the
memory fix, git tags for reproducibility, `code_version` stamped into `config.json`, the second paper and three
pages.

**Left open.** One seed per cell again; the warm and cold sides ran on different trainer settings by design, so the
PPO reversal is confounded; the generalise lesson was the bottleneck (cold REINFORCE spent 3,497 iterations there)
and no per-variant breakdown of its five rule sets was computed; the cold graduates were hiders (0.03 to 0.06 kills
per copy against imitation's 0.64), which raised the reward question experiment 3 took up
(`docs/results/lessons_methods/paper.md` sections 2.4, 4.2, 5). Audit 1 adds that paper 2's section 3.6 says lines
of code are unchanged while its own `results.csv` records 774, 915, 783 and 1,003 (verified above), and that its
sections jump from 3.7 to 3.10.

## Experiment 3: the reward brief's first two levers (2026-09-07 to 09-09, release 0.9.0)

**Asked.** Whether a longer discount horizon with a larger win bonus (0.995, win 10) turns the hiding learner into a
fighter; whether dense shaping toward water and grass (approach 0.5) helps or hurts; whether evolution can learn the
survive lesson given a survival fitness, a 16-node network and three rounds per generation; and whether the 0.8.0
hunting lessons teach hunting (`docs/results/rewards_farsighted/paper.md` section 1.4). The levers came from the
root brief "Reward Engineering for the Infinite Hunger Games" (2026-09-06, git-ignored; `paper.md` section 1.2).

**Ran.** `experiments/run_rewards.sh` on 8ec28c5: `results/rewards_farsighted_20260907_055546` (15.7 h),
`results/rewards_shaped_20260907_213943` (lost 5.6 h to 46 Mac sleeps because the caffeinate guard was bound to the
first block's process), `results/rewards_evolution_20260908_164246`; REWARDS DONE 2026-09-09 06:33 (48.6 h)
(`docs/results/README.md` line 58; the run pages' Machine lines, cited by audit 2). Blocks 2 and 3 ran one commit
later (54a9856, which added only `analyze_behaviour.py`).

**Found.** The hunting lesson's bar of 0.5 kills per copy against one opponent is at most 0.17 by hunting with six
copies; six of eight reinforcement learners sat on hunt 1 passive for their whole extension and the two warm starts
passed by copies killing each other (`paper.md` section 3.2). Under the approach term every learner's survival on the
hunting lesson rose 18 to 41 points and warm PPO won 15 of 75 against 2 without it (p = 0.001) while attacking in
none of 40,680 replayed decisions (`docs/results/rewards_shaped/README.md`). Warm REINFORCE on the far-sighted
reward won 12 of 75 with 0.28 kills per copy against 22 on the default reward in experiment 2 (p = 0.08). Cold PPO on the
far-sighted reward never left hunt 1 passive (3,104 iterations there) and still won 10 of 75 (0.133, 0.074 to 0.228), not
distinguishable from paper 2's graduated cold PPO at 12 (p = 0.82; `paper.md` sections 3.4 and 3.5; F-076). The GA
reached survival share 0.22 and NEAT 0.17 in 3,150 generations (`docs/results/rewards_evolution/README.md`).

**Changed.** Release 0.9.0 on 2026-09-09 (`CHANGELOG.md` lines 693-808, commit 1819a90, tags v0.9.0 and
exp4-growth): hunting lessons judged on a hunt rate on a 60x60 arena, lesson patience 1,000, the legality mask (off),
reward schedules and potential shaping, Net2Wider growth, retention panels, growing-interface and cascade NEAT, the
fine curriculum with a loot lesson, `pick_discount.py`, `run_growth.sh`, the third paper.

**Left open.** The cold starts never reached the field, so the far-sighted reward was untestable on them; the
shaping result was confounded with the unpassable lesson; one seed throughout. Experiment 5 later reran both blocks
on the corrected lessons at seed 16 and the warm-PPO shaping result did not repeat (0 of 75;
`docs/results/rewards2/README.md` lines 14-23, verified).

## Experiment 4: the corrected lessons, growth, the horizon and the reward terms (2026-09-09 to 09-28)

**Asked.** Seven questions (`docs/results/growth_fixed/paper.md` section 1.4): does the corrected hunting lesson let
cold starts reach the field and does the patience bound the cost; does a network grown by Net2Wider from 16 units
learn as well as a fixed (64, 32) and preserve what it learned; do per-lesson interface masks change what a cold
learner becomes; do a growing interface or cascade nodes let NEAT learn; does a longer discount alone make a
fighter and must GAE lambda lengthen with it; which reward terms teach which skills; does a warm start help the GA.

**Ran.** `experiments/run_growth.sh` on 1819a90 from 2026-09-09 16:10: `growth_fixed_20260909_161006` (13.1 h),
`growth_grow_20260910_051600` (7.6 h), the 16-cell discount sweep (eight discounts by two seeds, to 09-15 02:45,
110 h), `pick_discount.py` choosing 0.9975 (mean cold win rate 0.203 against 0.200 for 0.995), then six reward
sweeps of 43 cells at 0.9975 and a 1,000-iteration budget to 09-21 18:15. The launcher's shared settings named a
method not in the run and the runner refused twelve runs in one second each; `run_growth_followup.sh` (commit
cc39c3d added per-block settings and `tests/test_runner_flags.py`) ran `growth_masked_20260921_181812`, the
evolution block (crashed on a full disk at NEAT generation 3,459 on 09-23; tournament rebuilt,
`docs/results/growth_evolution/REBUILT.md`), three NEAT variants of 8,150 generations and eight lambda cells,
finishing 09-28 (`docs/results/README.md` line 59; `paper.md` section 2.6). The fourth paper was committed 09-28
(3a6dec2).

**Found.** Cold PPO earned all nine promotions and met the criterion at 1,429; cold REINFORCE at 2,680 with two
forced; the patience fired 91 times across 219 variants (`growth_fixed/paper.md` section 3.2). Seven identical
default cells reproduced 21, 18 and 12 wins to the game (`paper.md` section 3.1, verified). Net2Wider: 24 widenings
with policy KL below 1e-6; grown PPO 12 against fixed 8 (p = 0.47), grown REINFORCE 7 against 17 (p = 0.043).
Masks: criterion at 938 against 1,429, same 8 of 75. NEAT: one earned promotion in 24,450 generations, speciation
collapsed to one species in every run (`docs/results/growth_neat/README.md`). Horizon: cold PPO 14 of 150 at 0.98,
37 at 0.995, 40 at 0.9975, 23 at 0.999 (`docs/results/horizon/pooled.csv`, verified; note the file rounds 0.9975
and 0.9979 both to 0.998); lambda 0.98 and 0.99 at 0.995 cut wins to 16 and 2; cold REINFORCE best at the default
0.98 (25 of 150). Rewards: the endgame kill bonus raised cold PPO's kills from 0.04 to 0.36 and wins to 29 of 75 at
decay 2 on one seed (`docs/results/rewards_schedules/README.md`); placement keeps warm REINFORCE winning (5 against
21, p = 0.001); kill 2 and 3 buy hunting without wins; the injury penalty moves nothing between -0.5 and -3; the
warm GA lost its survive skill (retention 0.78 to 0.17 in a thousand generations).

**Changed.** Releases 0.10.0 to 0.10.3 on 2026-10-01 and 10-02 answered the paper's debts (`CHANGELOG.md` lines
426-690): one learner per game and the solo tournament (0deaf5e), lesson name and judged value on every row, the
uncapped event log, opponent kills separated from copy kills, retention sampled like promotion, NEAT speciation
fixed (ac5e394), run hygiene from the crashes (e793cf1: a 30 GB disk check, the stall rule, `run_baseline.sh`), the
block brain and three measured presets (0a7e3ff; the figures under `docs/results/block_presets/` have no README),
then chance-capped bars (0.10.0), significance-tested windows and a 60-game confirmation batch after a chance
learner was shown to meet the 0.10.0 criterion on 13 percent of its windows (0.10.1, `CHANGELOG.md` line 491),
survival bars 0.85 and the hunting and loot lessons judged against luck (0.10.2), and every non-win bar at the
voting brain's own level (0.10.3).

**Left open.** Every win rate in experiments 3 and 4 is a six-copy capture rate and every kill count includes copies
killing copies (`growth_fixed/paper.md` section 4.5); the win criterion was still a point bar that a 0.35-chance
policy meets by luck (section 4.3); no multiple-comparison correction is stated for the Fisher tests across eight
discounts or 43 cells; the three NEAT runs share the speciation defect and were not repeated after the fix; the
retention panel's measure (five greedy games) did not match the promotion measure. Audit 2 found a stale comment in
`run_growth.sh` (growing interface "100 starting connections", actual 264) and a second, divergent horizon launcher
`experiments/run_horizon.sh` that the paper did not run.

## Experiment 5: honest bars (2026-10-02 to 10-28, releases 0.10.3 to 0.11.0)

**Asked.** Seven hypotheses (`docs/results/frontier/paper.md` section 1.3): does the fourth paper's reward frontier
replicate at four seeds under bars luck cannot pass, and does any setting beat the imitation control; are promotions
learning rather than luck; is a criterion pass a tournament edge; what does the batch size buy per hour; do the third
paper's reward findings survive the corrected lessons; does the legality mask help a cold start; does the field's
temperament change what is learned.

**Ran.** `experiments/run_experiment5.sh` on b7f8b1c (0.10.3, tag `exp5-honest-bars`) from 2026-10-02 21:12:
`baseline_s16_20261002_211230` (15.4 h), `rewards2_farsighted` and `rewards2_shaped` (to 10-04), the batch block
(the first cell `batch_e4` ran six variants for 18.1 h because the launcher passed the cold settings as a sweep
flag; fixed by d416034, tag `exp5-honest-bars-resume`, 10-05), 44 frontier cells (eleven settings by seeds 16, 19,
20, 21; 10-06 to 10-21), then a refusal of the last nine cells by the 30 GB disk margin with 28.7 GB free while the
launcher printed EXPERIMENT5 DONE (`results/experiment5_log.txt` lines 456091-456100), the rerun with MIN_FREE_GB=5
on 10-26 to 10-28 (`legal_on`, `legal_off`, `archetype_brawler`, `archetype_coward`). Written up 10-29 (c860e18, tag
`exp5-honest-bars-finish`, which the pages do not name) and cross-checked with eighteen corrections 11-03 (7653a53).

**Found.** Three of 22 setting-and-learner pairs beat chance after Bonferroni correction (warm PPO without
placement 28 of 300, p 7e-5; warm PPO on the endgame bonus at 0.995, 27, p 1.7e-4; cold PPO without the injury
penalty, 25, p 9.1e-4) and none beats the imitation control (p 0.036, 0.051, 0.097)
(`docs/results/frontier/pooled_tests.csv` rows 1-3, verified). The fourth paper's standout (cold PPO, endgame bonus,
0.9975) won 0, 4, 1 and 0 of 75; cold PPO's hump sits at 0.995, not 0.9975 (21 against 5 of 300, p 0.002).
Health-potential shaping scored 0 of 600. Promotions were earned: 9,502 passed windows, 362 passed batches, 8.0 lucky
batches expected (`docs/results/frontier/README.md` line 112, verified). Four of 118 learners met the criterion and
won 6, 8, 10 and 12 of 75. At equal wall clock cold PPO's ladder is monotone in the batch size and 64 games per
update met the criterion in 812 updates (`docs/results/batch_size/README.md` lines 14-23, verified); cold REINFORCE
learned nothing at any size. The shaping result of experiment 3 did not repeat (`docs/results/rewards2/README.md`).
The legality mask took cold PPO up the whole ladder on one seed (11 against 2 of 75, p 0.017). Against cowards cold
PPO met the criterion and won 12 of 75; against brawlers it never met the hunt-rate bar. Retention: 343 of 498
promotion checkpoints had a passed lesson below its bar, half of them one game short (`paper.md` section 3.12;
audit 3 recomputed the 343 of 498 from the 88 `*_forgotten.csv` files and matched).

**Changed.** Release 0.11.0 on 2026-11-05 (`CHANGELOG.md` lines 303-425, commit 78bd2ab): a margin option, alpha
spending alpha/(k(k+1)) across confirmation attempts, rotating validation seeds (justified by "the baseline learner
passed 53 windows on the six fixed seeds", `CHANGELOG.md` lines 322-323; audit 3 could not trace the 53 to the
baseline page, which reports 95, 84, 15 and 14 windows), `--lesson-bar`, `games_for_power`, `teacher_genes`, the
retention analysis and the promotion ledger. Release 0.11.1 the same day (ea579f6): default margin 0.03 (null
0.072; 7 of 30 then 10 of 60; power 0.79 at a true rate of 0.20, `README.md` line 415) and `run_experiment5b.sh`.

**Left open.** The pooled tests treat 300 games from four champions as independent trials, which the charter's
standard (the run is the unit) does not allow; settings were chosen on seed 0 and the ones that were nothing at seed
0 were never rerun; the control sits at chance (14 of 300 in every setting) so no corrected margin can beat it on
300 games (`paper.md` section 4.3); the behaviour vector was taken for 8 of 44 frontier cells chosen after the
tournaments; the baseline cell's retention panel was off despite the stated command
(`docs/results/baseline_lessons/README.md` Gotchas).

## Experiment 5b: the follow-ups on the 0.11 rules (2026-11-05 to 11-10, written up 11-23)

**Asked.** Whether the height of the beat-1 gate changes what the champion becomes; whether 64 games per update
holds at four seeds; whether the legality mask's gap survives four seeds; whether the frontier's survivors hold at a
fifth seed (`docs/results/frontier/paper.md` section 6).

**Ran.** `experiments/run_experiment5b.sh` on ea579f6 (tag `exp5b-margin`), nineteen cells, 106 hours: five
`bar_beat1_*` cells (24.7 h; the 0.67, 0.73 and 0.80 cells are byte-identical runs, 3 of 75 each,
`docs/results/bar_ablation/cells_bar_ablation.csv`, verified), four `batch64_s*` cells (27.8 h), eight legality cells
at four seeds (25.8 h), and `frontier_no_placement_s22`, `frontier_no_damage_s22`. EXPERIMENT5B DONE 2026-11-10
00:21. Written up 11-23 (c640ef0).

**Found.** Cold PPO at 64 games per update won 11, 9, 5 and 12 of 75 (37 of 300, 0.123, interval 0.091 to 0.165; p
0.0011 by Fisher against the control's 14 of 300, at the experiment-wide correction line rather than under it) with
criterion passes at seeds 20 (1,808) and 21 (2,836) (`docs/results/batch64/cells_batch64.csv`, verified); its
six-copy teams won 75 of 300 population games (0.25 against the 0.207 line, p 0.04). The legality mask: 26 against
16 of 300, Fisher p 0.149, the direction reversed at seed 20 (`docs/results/legal_mask/cells_legal_mask_seeds.csv`,
verified: on 10, 12, 2, 2; off 0, 5, 9, 2). At beat 1 bars above 0.60 never opened and the patience decided at
iteration 2,560; 0.55 and 0.60 opened by luck (1.8 and 1.6 lucky passes expected) and the 0.55 champion won 7 of
75. Warm PPO without placement held at a fifth seed (33 of 375, p 6e-5); cold PPO without the injury penalty did not
(26 of 375, p 0.009). Alpha spending blocked certification by retrying: 16 of 37 beat-23 batches at seeds 16 and 19
would have passed a fixed 8 of 60 and none passed the rising bar (`docs/results/batch64/README.md`).

**Left open.** No 16-game default-reward cold PPO cell exists at seeds 19 to 21 under the 0.11 rules, so the 64
against 16 comparison crosses rule sets; the 64-game champions play differently (near the field, rarely attacking)
and no cross-tournament has been run; the beat-1 patience, not the bar, is the lever to test next
(`paper.md` section 6).

## Release 0.12.0: faster training, nothing else changed (2026-12-06, pushed 2026-12-07)

Four reviewed lanes on worktrees: one worker pool, an exact faster arena, PPO levers (target-KL early stopping,
learning-rate schedules) off by default, the golden baseline (`tests/golden/baseline.json`, 117 games and 3 PPO
records captured on c640ef0 and replayed bit for bit) and the profiler (`CHANGELOG.md` lines 11-279). A 16-game,
6-worker iteration went from 5.16 to 1.65 s (3.13x, `CHANGELOG.md` line 201); one of eleven invocations of that cell
stalled in `numpy` `Generator.choice` for 11.8 minutes and was not reproduced in 22 further invocations (ten in
`CHANGELOG.md` lines 222-226, twelve more in the 0.12.0 release report in the session scratchpad). Commit
15deb68, tag v0.12.0 (created 2026-12-07). The goldens omit genetic, NEAT, imitation and self-play training, five
combat lessons, the fine curriculum and six-worker pools. Audit 3 notes the release report in the session
scratchpad still says "not pushed" while `git status` shows main level with origin.

## Where the auditors disagree or diverge

- The legality mask's one-seed claim: audit 3 grades it "contradicted" on a non-significant four-seed difference
  (p 0.149) and says itself that "qualified" has a case. FINDINGS.md first recorded it as contradicted; the critic's
  review of 2026-12-07 settled it as preliminary, not replicated (F-059), since the direction held.
- Audit 1 grades the warm-against-cold REINFORCE result "supported" on two cells at seed 0; audit 2 would grade a
  one-seed result "preliminary" however small the p-value. FINDINGS.md first kept audit 1's grade; the critic's review
  tightened the rubric to different training seeds and regraded F-001, F-003, F-004, F-024, F-061 and F-067 preliminary.
- Audit 2 attributes the H2 result (promotions earned) a missed threshold (2.2 lucky per hundred against the
  paper's "under one per hundred") that the paper reports as supported; audit 3 says the same. Recorded as
  supported with the miss stated.
- The completion run's start time: `docs/results/README.md` line 56 says 09:48; the folder stamp and
  `docs/results/lessons_ppo/README.md` say 10:09.
- Paper 4's abstract says the warm GA earned three lessons; the README claims row says two; the run page shows
  three (audit 2).
- Audit 1 and audit 2 both say the briefs are "not in the repository"; audit 2 corrects this to "in the repository
  root but git-ignored", which `ls` confirms (three .md/.docx briefs and four PDFs in the root).
