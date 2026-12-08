# `run_full.sh` and `run_sensitivity.sh`

**Source:** [experiments/run_full.sh](../../experiments/run_full.sh), [experiments/run_sensitivity.sh](../../experiments/run_sensitivity.sh)
**Runs:** [run_comparison.md](run_comparison.md) (`experiments/run_comparison.py`)

## Purpose

The two shell scripts are the exact commands behind the pages in [../results/README.md](../results/README.md). They exist so that "the full experiment" is one thing that can be re-run, not a paragraph of flags to retype. Each writes its log to `results/<name>_log.txt` when started as shown below, and prints a final line (`ALL EXPERIMENTS DONE`, `SENSITIVITY DONE`) so a `tail -f` or a polling loop can tell when it has finished.

## `run_full.sh`

Three comparison runs in a row, each ending in a 75-game tournament:

1. **`full_methods`.** Every method (`imitation,genetic,neat,reinforce,ppo`), cold and warm pairs (`--pairs`), the curriculum, up to 150 iterations to the win criterion, then the extension phase (`--extend-iterations 1000 --extend-hours 2`) for anything still short of it. About 11 hours on an 8-core machine with 6 workers. Results: [../results/full_methods/README.md](../results/full_methods/README.md).
2. **`sizes`.** Imitation and warm PPO on three hidden-layer shapes (`--sizes 16,64x32,128x64`), 80 iterations, no extension. About 40 minutes. Results: [../results/sizes/README.md](../results/sizes/README.md).
3. **`initializers`.** Imitation and warm PPO with `--initializers xavier_uniform,he_uniform,zeros`, 80 iterations. About 30 minutes. Results: [../results/initializers/README.md](../results/initializers/README.md).

```bash
nohup bash experiments/run_full.sh > results/full_log.txt 2>&1 &
tail -f results/full_log.txt
```

## `run_sensitivity.sh`

The cold-start question raised by the full run: are REINFORCE and PPO slow to start because of the problem, or because of the learning rate, the entropy bonus and the batch size? One run, cold only, on the curriculum, to the criterion within 150 iterations (no extension, because the question is the speed of the first 150):

```bash
python experiments/run_comparison.py --methods reinforce,ppo --curriculum \
  --set learning_rate=1e-3,3e-3,1e-2 --set entropy_bonus=0.01,0.001 --set episodes_per_epoch=4,16 \
  --iterations 150 --until-win 0.5 --window 5 --games 75 --workers 6 --seed 0 --name sensitivity
```

Seven variants per method, each changing one field from the defaults (the defaults themselves appear as `learning_rate_0.001`, `entropy_bonus_0.01` and `episodes_per_epoch_4`). About two hours.

```bash
nohup bash experiments/run_sensitivity.sh > results/sensitivity_log.txt 2>&1 &
```

## `run_lessons.sh`

The second full experiment, on the lesson curriculum, trained to graduation. Every method, cold and warm pairs, `--curriculum lessons`, 150 iterations first and then up to 16,000 more iterations or 14 hours for anything short of the criterion at the last lesson (8 hours in the sizes block); champions are stage-aware. The cold variants use the settings the sensitivity sweep found for cold starts (`--cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3`) and the warm variants keep the defaults, so the cold-against-warm comparison is not confounded by settings tuned for one side. Then imitation and warm REINFORCE (the first experiment's winner) at three network sizes on the same curriculum.

```bash
nohup bash experiments/run_lessons.sh > results/lessons_log.txt 2>&1 &
```

Expect it to run for days rather than hours: a variant that never graduates uses its full 14 hours, and there can be six of them, then the sizes block.

What happened when it ran (2026-09-03 to 2026-09-06): imitation, REINFORCE cold and warm, the GA cold and warm and NEAT trained to the end and saved their champions; the kernel then killed the process for memory (every trainer kept an 8 MB showcase recording per iteration; the comparison no longer asks for them) before the PPO extensions and the tournament. `tournament_from_champions.py` rebuilt the tournament from the saved champions, and the script below trains what was lost.

## `run_lessons_completion.sh`

The pieces of the second experiment the killed process never reached, on the fixed code: block 1, imitation (the same seed, so the same teacher) with PPO cold and warm on the lessons, the same budgets and per-side settings as `run_lessons.sh`; block 2, the sizes block, which had started when the first process died and was stopped so it would not die the same way.

```bash
nohup bash experiments/run_lessons_completion.sh > results/completion_log.txt 2>&1 &
caffeinate -i -w "$(pgrep -of run_comparison)" &
```

The second line keeps the Mac awake while the run's process is alive; the first run lost 24 minutes to overnight sleeps and its wall-clock caps kept counting through them.

## `run_rewards.sh`

The third experiment: rewards and search for the methods the lesson curriculum showed struggling. Block 1a, a far-sighted sparse reward (`--config reward.discount=0.995 --config reward.win=10`: the end of the game reaches early decisions, and winning always beats surviving to the cutoff) on the combat lessons (`--curriculum lessons_combat`: a passive, then an aggressive single opponent, passed on kills, before beat 1). Block 1b, the same plus the dense approach shaping term (`--config reward.approach=0.5`), so shaped against sparse is a clean comparison. Block 2, the GA and NEAT with a survival-weighted fitness (`--cold-set genetic.kills_weight=0 --cold-set genetic.days_weight=3`), three rounds per generation and a 16-node network (`--config "neural.hidden_layers=(16,)"`). Extensions are capped by iterations only (3,000), because the lesson run lost hours of its wall-clock caps to the harness's own memory growth.

```bash
nohup bash experiments/run_rewards.sh > results/rewards_log.txt 2>&1 &
caffeinate -i -w "$(pgrep -of run_comparison)" &
```

## `run_interface.sh`

The interface ablation: the same variants twice, once on the plain lessons and once on the masked lessons (`--curriculum lessons_masked`, each lesson hiding the inputs it does not teach and forbidding the actions it does not need). Block A, imitation with cold and warm REINFORCE and PPO; block B, the GA and NEAT, which the lesson run showed struggling most with the full 50-by-16 interface. Four runs, each with a 3,000-iteration extension cap and a 75-game tournament.

```bash
nohup bash experiments/run_interface.sh > results/interface_log.txt 2>&1 &
```

## `run_growth.sh`

Experiment 4, with the reward sweeps it feeds chained on afterward, so the whole sequence can run unattended for many hours. Blocks 4a and 4b ask the growth question the lesson and reward runs raised: does a network that starts small and grows during training reach the same skill as one built at full size from the first iteration, for the same budget? Block 5 sweeps the discount factor; blocks 6 onward run the reward experiments at whichever discount block 5 favoured, so the whole chain needs no one watching it partway through to type in a number.

**4a, growth against size, the gradient methods**, all on the combat lessons: `growth_fixed` (imitation with cold and warm REINFORCE and PPO at the fixed hidden shape `(64, 32)`, to the full `CAP`); `growth_grow` (REINFORCE and PPO starting at `(16,)`, growing by 8 units per hidden layer at every promotion and again after 300 iterations without improvement, via `grow_on_promotion` and `grow_patience`); `growth_masked` (cold PPO on the interface curriculum `lessons_full`, masks on).

**4b, growth against size, evolution**: `growth_evolution_plain` (imitation supplying the warm start for the genetic algorithm, cold and warm, plus plain NEAT, on the combat lessons); `growth_neat_interface` (NEAT on the masked lessons with `growing_interface=True`, starting from 100 connections instead of the full 816); `growth_neat_cascade` (the same, plus `cascade=True`, adding one cascade node with the older structure frozen at every promotion).

**5, the discount sweep**, over `SEEDS_HORIZON` seeds: the same eight discounts as `run_horizon.sh`, 0.95, 0.9715, 0.98, 0.99, 0.995, 0.9975, 0.9979 and 0.999, on REINFORCE and PPO, the default 0.98 included (its `growth_fixed` cold pair trains to `CAP`, not `SCREEN`, and `pick_discount.py` reads only `horizon_*` folders, so every discount gets the same seeds at the same budget); then PPO's GAE lambda crossed at 0.98 and 0.99 against the two long horizons, 0.995 and 0.999. Afterward, `GAMMA=$(python3 experiments/pick_discount.py results --fallback 0.995)` (see [pick_discount.md](pick_discount.md)) reads back whichever discount won, and blocks 6 through 11 run at that value: `run_ablations.sh`, `run_pareto.sh`, `run_schedules.sh`, `run_kill_sweep.sh`, `run_damage_sweep.sh`, `run_placement_sweep.sh`, each handed `GAMMA`, `WORKERS`, `PATIENCE` and a `BUDGET` set from `SWEEP_BUDGET`.

Variables, all overridable from the environment: `SEED` (`0`), the growth blocks' training seed; `SEEDS_HORIZON` (`"0 1"`), the seeds the discount sweep repeats over; `WORKERS` (`6`); `CAP` (`8000`), the extension-iteration cap for blocks 4a and 4b; `SCREEN` (`4000`), the cap for the discount sweep; `SWEEP_BUDGET` (`1000`), passed on to every reward sweep as its `BUDGET`; `PATIENCE` (`1000`), the lesson patience shared by every block.

**`run_growth_followup.sh`**, the blocks `run_growth.sh` never ran. `run_comparison.py` refuses a run whose `--cold-set` or `--warm-set` names a method that is not among its `--methods` (or a setting none of them has), and the launcher's shared settings name `reinforce.learning_rate`, `episodes_per_epoch` and `entropy_bonus`, so `growth_masked` (PPO only), `growth_evolution_plain`, `growth_neat_interface`, `growth_neat_cascade` (no policy-gradient method) and the eight PPO-only lambda crossings of block 5 each stopped after one line. This script runs exactly those twelve, with a `GRADIENT` setting string for the PPO runs (no `reinforce.` prefix) and an `EVOLUTION` one (retention only) for the evolution runs, at the same `CAP`, `SCREEN`, `SEED`, `SEEDS_HORIZON` and `PATIENCE`. Log `results/growth_followup_log.txt`, ends with `FOLLOWUP DONE`. Start it the same way, with the sleep guard bound to it; in experiment 4 a waiter started it the moment the main launcher exited. `run_growth.sh` was corrected once the experiment executing it had finished (a running bash script cannot be edited safely): its one shared string is now `BASE` (criterion, patience, tournament, workers) plus `GRADIENT` (the batch settings and retention on both sides), `REINFORCE_LR`, and the combinations `COMMON` (runs with REINFORCE), `PPO_ONLY` and `EVOLUTION`, each block taking the one its methods accept. `tests/test_runner_flags.py` now replays the runner's check on every invocation of every launcher script, so a launcher that would be refused fails the test suite instead of the experiment. The two scripts together are experiment 4 as it ran.

```bash
nohup bash experiments/run_growth.sh > results/growth_log.txt 2>&1 &  caffeinate -s -i -w $! &
```

The sleep guard (`caffeinate -w $!`) is bound to the job just backgrounded, not found afterward by matching a process name, so it cannot attach itself to some other, unrelated process that happens to share a name. The log ends with `GROWTH DONE`.

## `run_horizon.sh`

The reward brief's G1: does a longer credit horizon alone, with no change to the reward weights, turn a hider into a strategic survivor? The same eight discounts as `run_growth.sh` block 5 (half-lives from 13 ticks at 0.95 to 693 ticks at 0.999), each on imitation with cold and warm REINFORCE and PPO on the combat lessons, over every seed in `SEEDS`; then PPO's GAE lambda crossed at 0.98 and 0.99 against the two long horizons, 0.995 and 0.999, set on both the cold and warm variant here (`run_growth.sh` sets it only on the cold one, because there it already has a trained 0.98 warm pair to reuse from `growth_fixed`; standalone, this script has no such pair to reuse).

Variables: `SEEDS` (`"0"`); `WORKERS` (`6`); `PATIENCE` (`1000`); `BUDGET` (`1000`), the extension-iteration cap (a screening budget; the brief says to rerun the frontier this sweep points to at 3000).

```bash
nohup bash experiments/run_horizon.sh > results/horizon_log.txt 2>&1 &
```

The log ends with `HORIZON DONE`.

## `run_ablations.sh`

G2: with the discount `GAMMA` fixed at whatever G1 favoured, remove one reward term at a time (`survive_tick`, `kill`, `placement`, `damage_taken`, `death`, `need_gain`, each set to 0 against a `baseline` variant that changes nothing) to ask whether the learner still learns the skill that term was meant to teach without it. A seventh variant, `ablation_potential`, replaces the `need_gain` heuristic with potential-based shaping applied straight to the thirst, hunger and health bars (`potential_thirst=0.5`, `potential_hunger=0.5`, `potential_health=1.0`): dense feedback that, unlike a hand-tuned heuristic term, cannot change which policy is optimal.

Variables: `GAMMA` (`0.995`, the fallback `pick_discount.py` prints when nothing has run, overridden by `run_growth.sh` with whatever G1 actually chose); `SEEDS`, `WORKERS`, `PATIENCE`, `BUDGET`, the same defaults as `run_horizon.sh`.

```bash
nohup bash experiments/run_ablations.sh > results/ablations_log.txt 2>&1 &
```

The log ends with `ABLATIONS DONE`.

## `run_pareto.sh`

G3: the survival-against-victory frontier, at `GAMMA`. The survival-tick reward (0, 0.001, 0.003, 0.01) crossed with the win bonus (5, 10, 20), twelve variants named `pareto_s<survive_tick>_w<win>`. Every resulting policy is meant to be plotted by tournament win rate, survival and kills, to find where evasion turns into selective aggression and where selective aggression turns reckless.

```bash
nohup bash experiments/run_pareto.sh > results/pareto_log.txt 2>&1 &
```

The log ends with `PARETO DONE`.

## `run_schedules.sh`

G4: game-phase schedules against arena pressure, at `GAMMA`, in two blocks. Block 1 crosses a survival reward that decays with the alive fraction (`survive_decay` 0, 1, 2) against an endgame kill bonus (`kill_endgame` 0, 2), six variants named `schedule_decay<d>_kill<k>`. Block 2 leaves the tribute's reward alone and instead makes the gamemaker more impatient (`quiet_days_before_intervention` 1.0 or 0.5, `intervention_days` 6.0 or 3.0: a shorter quiet period and a faster-closing circle), four variants named `gamemaker_q<q>_d<days>`, asking whether boring play is better cured by changing what the tribute wants or by changing the world it wants it in.

```bash
nohup bash experiments/run_schedules.sh > results/schedules_log.txt 2>&1 &
```

The log ends with `SCHEDULES DONE`.

## `run_experiment5.sh`

Experiment 5 on 0.10.1 (one learner per game, win bars that must beat luck and be confirmed, the solo and the population tournament in every run), log `results/experiment5_log.txt`, ends with `EXPERIMENT5 DONE`. Blocks, in order: `run_baseline.sh` once (block 0); experiment 3's two RL blocks rerun on the fixed lessons as `rewards2_farsighted` and `rewards2_shaped` (the same methods, pairs, cold settings, seed and 150 + 3,000 budget, plus the lesson patience and the retention panel); the batch-size tradeoff `batch_e4` to `batch_e64` (cold REINFORCE and PPO at 4, 8, 16, 32 and 64 games per update through one `--set episodes_per_epoch`, the methods' defaults otherwise, ten iterations then `--extend-hours BATCH_HOURS` each, so the record shows time and games to each lesson per hour; the first launch also passed the cold settings as `--set`, which sweeps each named setting as its own variant, so `batch_e4` of 2026-10-04 holds six variants, the two batch ones and four identical extras); the frontier cells from experiment 4's sweeps rerun over `FRONTIER_SEEDS` (16, 19, 20 and 21) at a 3,000 budget with imitation, cold PPO and warm PPO only (`frontier_decay2_kill2_g<discount>_s<seed>` at discounts 0.98, 0.995 and 0.9975, `frontier_decay1_kill2`, `frontier_kill_k2` and `k3`, `frontier_no_placement`, `frontier_no_damage`, `frontier_potential`, `frontier_pareto_s0_w10` and `w20`); the legality mask on the full lessons (`legal_on` against `legal_off`, cold PPO); and cold PPO against a field of block-program opponents (`archetype_brawler`, `archetype_coward`, through `--config brain_name=blocks --config block_program=<preset>`). Variables: `SEED` (16), `FRONTIER_SEEDS` (`16 19 20 21`, the user's seeds), `WORKERS` (6), `CAP` (3000), `PATIENCE` (1000), `BATCH_HOURS` (3), `BATCH_SIZES` (`4 8 16 32 64`), `GAMMA` (0.995), `MIN_FREE_GB` (30, the runner's `--min-free-gb`, passed to every cell) and `SKIP_BLOCKS` (empty), block numbers to leave out by hand. A stopped or refused run resumes by running the launcher again, appending to the log: every cell whose folder under `results/` is finished is skipped by the `saved` guard in front of it, so only the cells left run. Since 0.12.1 the guard takes a cell as finished when its folder has a `complete.json` (the marker every finished comparison writes last) or, for a folder written before the marker existed, a `results.csv`; a cell killed mid-run has neither and runs again from the start (the launchers do not pass `--resume`; to reuse a killed cell's finished variants, run its command by hand with `--resume <folder>`). The first run's last nine cells (five of seed 21, the legality pair and the archetype pair) were refused on 2026-10-21 by the disk check with 28.7 GB free, although a frontier run saves 44 MB; `MIN_FREE_GB=5` is the margin that finished them. The budgets are experiment 3's and 4's, kept for comparability although the 0.10.1 bars are stricter and every confirmation batch costs 60 games; a pilot cell at `CAP=500` is the way to size them before paying for compute. Start it as the header says, with `caffeinate` bound to it. The launcher lint test (`tests/test_runner_flags.py`) replays every `--set`, `--cold-set` and `--warm-set` of every command against its `--methods`, which is how the experiment 4 launcher's defect would have been caught.

## `run_experiment5b.sh`

Experiment 5b on the 0.11 rules (alpha spending, rotating validation seeds, the 0.03 margin: one learner among 23 needs 7 of 30 window games then 10 of 60 fresh ones), log `results/experiment5b_log.txt`, ends with `EXPERIMENT5B DONE`. The four follow-ups the fifth paper named before experiment 6, nineteen cells: block 0, the beat-1 bar ablation (`bar_beat1_<rate>`, cold PPO at `SEED` on the combat lessons with `--lesson-bar "beat 1=<rate>"` at `BAR_RATES` 0.55, 0.60, 0.67, 0.73 and 0.80; 0.73 is the significance count 22 of 30, so that cell is the control); block 1, cold PPO at 64 games per update at `FRONTIER_SEEDS` (`batch64_s<seed>`, the other cold settings as in experiment 5); block 2, the legality pair on the full lessons at `FRONTIER_SEEDS` (`legal_on_s<seed>`, `legal_off_s<seed>`); block 3, the two frontier settings that beat chance pooled over four seeds at `FIFTH_SEED` (`frontier_no_placement_s22`, `frontier_no_damage_s22`, with the imitation control and warm PPO as in the frontier). Variables: `SEED` (16), `FRONTIER_SEEDS` (`16 19 20 21`), `FIFTH_SEED` (22, the user's choice), `WORKERS` (6), `CAP` (3000), `PATIENCE` (1000), `GAMMA` (0.995), `BAR_RATES`, `SKIP_BLOCKS` (empty) and `MIN_FREE_GB` (5). Every cell sits behind the `saved` guard (`complete.json`, or `results.csv` for a pre-0.12.1 folder), so a rerun resumes at the cells left. Single-PPO cells take about 3.3 hours and the two three-learner cells about 9, roughly three days in all.

## Manifests, from 0.12.1

New experiments are written as manifests rather than launchers: a YAML file under `experiments/manifests/` with the shared flags once, one group per arm (the control marked as such), the seeds, the dependencies, a time budget and the registration metadata, run by `python3 experiments/orchestrate.py <manifest>`, which adds what a launcher lacks: a dry run with cost estimates, a watchdog per cell, retries, a provenance ledger, clean interruption and resumption, and a progress report. The format is [../research/manifest.md](../research/manifest.md) and the runner [orchestrate.md](orchestrate.md). `experiments/manifests/experiment5b.yaml` reproduces this launcher's nineteen cells exactly (`tests/test_orchestrator.py` checks the commands flag for flag) and is the example to copy; `exp6_pilot.yaml` is the first manifest written as one, a two-hour pilot of the PPO levers. The launchers above stay as the record of what ran.

## `run_baseline.sh`

The default reward cell at the chosen discount, once, named `baseline_s<seed>`: the cell every reward sweep compares against. Experiment 4 ran it seven times, once inside each sweep script (`ablation_baseline`, `pareto_s0.01_w5`, `schedule_decay0_kill0`, `gamemaker_q1.0_d6.0`, `kill_k1`, `damage_d-2`, `placement_p2`, all reproducing the same numbers), about a day of compute. Since 0.10.0 the six sweep scripts skip their default cell unless `RUN_BASELINE=1` is set, and a launcher runs this script once before them. Same `BASE` flags and the same `GAMMA`, `BUDGET`, `PATIENCE`, `WORKERS` and `SEEDS` variables as the sweeps; ends with `BASELINE DONE`.

## `run_kill_sweep.sh`

The kill reward from 0 to 3 at `GAMMA` (`kill_k<k>` for k in 0, 0.25, 0.5, 1, 2, 3). `k=0` asks whether violence emerges instrumentally from the win objective alone, with nothing rewarding a kill directly; `k=3` approximates a Career-tribute phenotype from the source material, which the brief says to label as such and not as some corrected objective. Judged by held-out tournament win rate and the behaviour vector from [analyze_behaviour.md](analyze_behaviour.md), never by training return.

```bash
nohup bash experiments/run_kill_sweep.sh > results/kill_sweep_log.txt 2>&1 &
```

The log ends with `KILL SWEEP DONE`.

## `run_damage_sweep.sh`

The injury penalty from -0.5 to -3 at `GAMMA` (`damage_d<d>`). Near 0, taking damage costs almost nothing, so a champion can trade health for kills; toward -3 it should hide instead. The brief's measure is the interaction `P(attack | health, weapon advantage, field size)` from the behaviour report, not a raw count of attacks.

```bash
nohup bash experiments/run_damage_sweep.sh > results/damage_sweep_log.txt 2>&1 &
```

The log ends with `DAMAGE SWEEP DONE`.

## `run_placement_sweep.sh`

The placement bonus at 0.5, 1 and 2, at `GAMMA` (`placement_p<p>`). Second place should score better than twentieth, without making a two-person standoff that never resolves look like a win to either side; the brief says to watch the draw rate in the behaviour report alongside the bonus itself.

```bash
nohup bash experiments/run_placement_sweep.sh > results/placement_sweep_log.txt 2>&1 &
```

The log ends with `PLACEMENT SWEEP DONE`.

## Gotchas

- **Every script `cd`s to the repository root** (`"$(dirname "$0")/.."`), so they can be started from anywhere, and they use `python3 -u` so the log is unbuffered.
- **The `results/` folder is ignored by git.** Copy the report, `results.csv`, `summary.json`, `config.json` and the charts you cite into `docs/results/<name>/` and write the page, as the existing pages do.
- **The machine matters.** The timings above were measured with the machine otherwise idle; swapping or a busy browser stretched single iterations from seconds to minutes during the recorded runs.
- **`run_horizon.sh` and the five reward sweeps after it all read `SEEDS`, `WORKERS`, `PATIENCE` and `BUDGET` from the environment, each with its own fallback; `run_ablations.sh` through `run_placement_sweep.sh` also read `GAMMA` the same way** (`run_horizon.sh` does not, since it is the one that sweeps the discount, not one that consumes a chosen value). Run one of the five on its own without exporting `GAMMA` first and it trains at the fallback discount (`0.995`), not whatever the horizon sweep actually favoured; `run_growth.sh` exports `GAMMA` alongside the rest before calling them, which is why running it as a whole gives a different discount than running, say, `run_kill_sweep.sh` by itself right after.
