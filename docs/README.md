# Documentation

One page per Python file. Each page follows the same layout: purpose,
the concepts a beginner needs, a walkthrough of every class and method,
how to use or extend it, and gotchas. Start with the dashboard guide if
you want to click before you read.

- [tutorial/README.md](tutorial/README.md): the illustrated walkthrough, from first launch to a trained brain.
- [ui/README.md](ui/README.md): using the game makers' dashboard.
- [research/README.md](research/README.md): the research toolkit and which chart answers which question.
- [research/program/RESEARCH_CHARTER.md](research/program/RESEARCH_CHARTER.md): the research program's standing state since 2026-12-07: the charter, [status](research/program/RESEARCH_STATUS.md), [roadmap](research/program/RESEARCH_ROADMAP.md), [handoff](research/program/AGENT_HANDOFF.md), [history](research/program/RESEARCH_HISTORY.md), [findings](research/program/FINDINGS.md), [open questions](research/program/OPEN_QUESTIONS.md), [decisions](research/program/RESEARCH_DECISIONS.md), [literature](research/program/LITERATURE_REVIEW.md) and its [addendum](research/program/LITERATURE_REVIEW_ADDENDUM.md), [theory notes](research/program/THEORY_NOTES.md), [technical debt](research/program/TECHNICAL_DEBT.md), [compute budget](research/program/COMPUTE_BUDGET.md), the question, hypothesis and experiment registries (YAML), the [experiment-6 design](research/program/designs/EXP6_DESIGN.md) and, in [designs/](research/program/designs/), its [control-reuse validation](research/program/designs/EXP6_CONTROL_REUSE.md), the [0.12.2 maintenance plan](research/program/designs/MAINT_0122_PLAN.md), the [experiment-7 design](research/program/designs/EXP7_DESIGN.md) and the [prerequisite graph](research/program/designs/PREREQUISITE_GRAPH.md), the [diagnostics performance plan](research/program/designs/DIAGNOSTICS_PERFORMANCE.md), the [6G stage 1 frozen plan](research/program/designs/EXP6G_STAGE1_FROZEN_PLAN.md), and in [analyses/](research/program/analyses/) the two retrospectives, [learning dynamics](research/program/analyses/RETRO_LEARNING_DYNAMICS.md) and [behaviour](research/program/analyses/RETRO_BEHAVIOUR.md).
- [output.md](output.md): the result files.
- [results/README.md](results/README.md): the runs behind the README's claims, with their reports, numbers and charts.
- [../CHANGELOG.md](../CHANGELOG.md): what changed and why, release by release.

## Package: `hunger_games/`

| Page | Source file | One line |
| --- | --- | --- |
| [config.md](config.md) | `config.py` | Every setting, with defaults |
| [noise.md](noise.md) | `noise.py` | Perlin noise height maps |
| [terrain.md](terrain.md) | `terrain.py` | Heights to terrain types, hunt and move tables |
| [districts.md](districts.md) | `districts.py` | District names, colours, sexes |
| [resources.md](resources.md) | `resources.py` | Supplies, layouts, weapons |
| [arena.md](arena.md) | `arena.py` | The world and its navigation maps |
| [actions.md](actions.md) | `actions.py` | The action vocabulary |
| [perception.md](perception.md) | `perception.py` | What a tribute senses, and the 50-value vector |
| [brain/init.md](brain/init.md) | `brain/__init__.py` | The brain registry |
| [brain/base.md](brain/base.md) | `brain/base.py` | The Brain interface and learning hooks |
| [brain/initializers.md](brain/initializers.md) | `brain/initializers.py` | Weight initializers, activations and their derivatives |
| [brain/mlp.md](brain/mlp.md) | `brain/mlp.py` | The multi-layer perceptron with backpropagation and Adam |
| [brain/voting.md](brain/voting.md) | `brain/voting.py` | The chapter 4 voting brain |
| [brain/random_brain.md](brain/random_brain.md) | `brain/random_brain.py` | The dice-rolling baseline |
| [brain/neural.md](brain/neural.md) | `brain/neural.py` | The multi-layer numpy network |
| [brain/neat.md](brain/neat.md) | `brain/neat.py` | NEAT genomes: networks whose shape evolves |
| [brain/blocks.md](brain/blocks.md) | `brain/blocks.py` | A brain built from logic blocks, as the video's bots: programs, presets, genes |
| [brain/grow.md](brain/grow.md) | `brain/grow.py` | Net2WiderNet and Net2DeeperNet: a trained network made wider or deeper without changing what it computes |
| [player.md](player.md) | `player.py` | The body |
| [sponsors.md](sponsors.md) | `sponsors.py` | Parachutes for favoured tributes |
| [gamemaker.md](gamemaker.md) | `gamemaker.py` | The shrinking safe circle |
| [scenario.md](scenario.md) | `scenario.py` | Painted map, loot and roster as JSON |
| [records.md](records.md) | `records.py` | The spreadsheet rows |
| [game.md](game.md) | `game.py` | The referee for one game |
| [recorder.md](recorder.md) | `recorder.py` | Tick-by-tick recordings |
| [runner.md](runner.md) | `runner.py` | Batches of games and CSV output |
| [renderer.md](renderer.md) | `renderer.py` | Drawing games and exporting GIFs |
| [analysis.md](analysis.md) | `analysis.py` | The chapter 3 charts |
| [training/init.md](training/init.md) | `training/__init__.py` | The training package |
| [training/common.md](training/common.md) | `training/common.py` | Shared iteration stats, events, curriculum, system monitor |
| [training/checkpoint.md](training/checkpoint.md) | `training/checkpoint.py` | Save a PPO or REINFORCE trainer at an iteration boundary and load it back for a byte-identical resume (suspend under a critical thermal state) |
| [training/retention.md](training/retention.md) | `training/retention.py` | The retention panel: how a champion still does on every lesson it passed, after each promotion |
| [training/ppo.md](training/ppo.md) | `training/ppo.py` | Proximal Policy Optimisation |
| [training/neat.md](training/neat.md) | `training/neat.py` | The NEAT trainer with species |
| [training/imitation.md](training/imitation.md) | `training/imitation.py` | Imitation pretraining: copying the voting brain's instincts |
| [training/genetic.md](training/genetic.md) | `training/genetic.py` | The genetic algorithm trainer |
| [training/reinforce.md](training/reinforce.md) | `training/reinforce.py` | REINFORCE with a value baseline |
| [training/runs.md](training/runs.md) | `training/runs.py` | Writing a training run folder |
| [research/init.md](research/init.md) | `research/__init__.py` | The research package |
| [research/telemetry.md](research/telemetry.md) | `research/telemetry.py` | Behaviour measurements during games |
| [research/plots.md](research/plots.md) | `research/plots.py` | One PNG per chart |
| [research/experiments.md](research/experiments.md) | `research/experiments.py` | Parameter sweeps and run folders |
| [research/comparison.md](research/comparison.md) | `research/comparison.py` | Training methods compared, with a tournament |
| [research/artifacts.md](research/artifacts.md) | `research/artifacts.py` | Atomic file writes and the `complete.json` marker that says a run folder finished |
| [extensions.md](extensions.md) | `extensions.py` | The simulator v2 feature flags (all off) and one random generator per family, never `Game.rng` |
| [environment.md](environment.md) | `environment.py` | The environment version id: a hash of configuration, simulation code, observation and action schemas and dependency versions |
| [research/thermal.md](research/thermal.md) | `research/thermal.py` | The macOS thermal state (nominal, fair, serious, critical), read through pyobjc or `pmset`, for the orchestrator's cooldown gate |
| [research/manifest.md](research/manifest.md) | `research/manifest.py` | Experiment manifests: shared flags, control and treatment groups, seeds, dependencies, budget and metadata expanded into runner commands |
| [ui/init.md](ui/init.md) | `ui/__init__.py` | The dashboard package |
| [ui/painter.md](ui/painter.md) | `ui/painter.py` | The paintable terrain grid |
| [ui/session.md](ui/session.md) | `ui/session.py` | The dashboard's state |
| [ui/canvas.md](ui/canvas.md) | `ui/canvas.py` | Drawing the arena |
| [ui/block_editor.md](ui/block_editor.md) | `ui/block_editor.py` | The node editor for block brains and the live trace |
| [ui/theme.md](ui/theme.md) | `ui/theme.py` | The design tokens: one palette, spacing scale and chart series palette |
| [ui/visualizer.md](ui/visualizer.md) | `ui/visualizer.py` | The neural network as a node graph |
| [ui/screenshots.md](ui/screenshots.md) | `ui/screenshots.py` | Taking the tutorial's pictures from the real dashboard |
| [ui/app.md](ui/app.md) | `ui/app.py` | The window, tabs and buttons |
| [ui/main.md](ui/main.md) | `ui/__main__.py` | `python -m hunger_games.ui` |
| [main.md](main.md) | `__main__.py` | The command line |
| [init.md](init.md) | `__init__.py` | The package front door |

## Scripts: `experiments/`

| Page | Source file | One line |
| --- | --- | --- |
| [experiments/run_ga.md](experiments/run_ga.md) | `experiments/run_ga.py` | A genetic-algorithm training run from the command line |
| [experiments/run_rl.md](experiments/run_rl.md) | `experiments/run_rl.py` | A policy-gradient training run from the command line |
| [experiments/run_sweep.md](experiments/run_sweep.md) | `experiments/run_sweep.py` | A parameter sweep from the command line |
| [experiments/run_comparison.md](experiments/run_comparison.md) | `experiments/run_comparison.py` | Compare methods, sizes or initializers and run the tournament |
| [experiments/scripts.md](experiments/scripts.md) | `experiments/run_full.sh`, `experiments/run_sensitivity.sh`, `experiments/run_lessons.sh` | The full experiment, the cold-start sensitivity sweep and the lesson-curriculum experiment as one command each |
| [experiments/analyze_comparison.md](experiments/analyze_comparison.md) | `experiments/analyze_comparison.py` | Confidence intervals, Fisher tests, learning trends and smoothed charts for a finished comparison |
| [experiments/draw_blocks.md](experiments/draw_blocks.md) | `experiments/draw_blocks.py` | Block programs as diagrams for the papers |
| [experiments/render_champions.md](experiments/render_champions.md) | `experiments/render_champions.py` | One tournament-game GIF per champion of a finished comparison |
| [experiments/tournament_from_champions.md](experiments/tournament_from_champions.md) | `experiments/tournament_from_champions.py` | Rebuilds the tournament and results table of a comparison whose process died before writing them |
| [experiments/analyze_behaviour.md](experiments/analyze_behaviour.md) | `experiments/analyze_behaviour.py` | The behavioural evaluation vector of every champion: attack share early and late, fight or flight by health, distance kept, draws, deaths by cause, first-attack timing, placement and resource competence |
| [experiments/analyze_promotions.md](experiments/analyze_promotions.md) | `experiments/analyze_promotions.py` | The promotion ledger: windows, confirmations, lucky passes and the skill at exit per lesson |
| [experiments/analyze_retention.md](experiments/analyze_retention.md) | `experiments/analyze_retention.py` | The retention matrix of a finished run: one row per promotion, one column per lesson, forgotten cells outlined |
| [experiments/pick_discount.md](experiments/pick_discount.md) | `experiments/pick_discount.py` | Which discount the horizon sweep favoured, so `run_growth.sh` can run the reward sweeps on it unattended |
| [experiments/capture_golden.md](experiments/capture_golden.md) | `experiments/capture_golden.py` | The golden baseline: fingerprints of 169 seeded games and tiny trainings that every later change must reproduce bit for bit |
| [experiments/benchmark_tick.md](experiments/benchmark_tick.md) | `experiments/benchmark_tick.py` | The paired, interleaved two-checkout tick-cost benchmark behind the 2 percent all-flags-off gate |
| [experiments/profile_training.md](experiments/profile_training.md) | `experiments/profile_training.py` | The benchmark instrument: seconds per PPO iteration by phase, games and environment steps per second, memory and CPU per cell of games x workers, cold and warm, with a cProfile breakdown |
| [experiments/cleanup_workers.md](experiments/cleanup_workers.md) | `experiments/cleanup_workers.py` | Terminates the worker processes a dead launcher left behind, by the pids `run_jobs` recorded and nothing else |
| [experiments/check_runs.md](experiments/check_runs.md) | `experiments/check_runs.py` | Every run folder classified as complete, incomplete or corrupt by its marker; `--legacy` for pre-0.12.1 folders |
| [experiments/orchestrate.md](experiments/orchestrate.md) | `experiments/orchestrate.py`, `experiments/manifests/*.yaml` | Runs a manifest as a queue of comparison cells: dry run with cost estimates, concurrency limit, per-cell watchdog, retries, failure classes, a provenance ledger and a status report |

## Tests: `tests/`

| Page | Source file | Guards |
| --- | --- | --- |
| [tests/test_noise.md](tests/test_noise.md) | `test_noise.py` | Noise range, repeatability, smoothness |
| [tests/test_arena.md](tests/test_arena.md) | `test_arena.py` | Thresholds, shapes, podiums, distance maps, layouts |
| [tests/test_arena_equivalence.md](tests/test_arena_equivalence.md) | `test_arena_equivalence.py` | The 0.12.0 speedups return the 0.11 values: distance fields, lookups, supply scan, urgency, three stored seeded games |
| [tests/test_brains.md](tests/test_brains.md) | `test_brains.py` | Perception vector, brain interface, genomes |
| [tests/test_initializers.md](tests/test_initializers.md) | `test_initializers.py` | Initializers, activations, multi-layer network |
| [tests/test_game.md](tests/test_game.md) | `test_game.py` | Full games, seeding, podium spreading |
| [tests/test_scenario.md](tests/test_scenario.md) | `test_scenario.py` | Scenarios, starting bars, sponsors, wounds |
| [tests/test_recorder_training.md](tests/test_recorder_training.md) | `test_recorder_training.py` | Recordings and the trainer |
| [tests/test_ui_session.md](tests/test_ui_session.md) | `test_ui_session.py` | The painter and the session |
| [tests/test_research.md](tests/test_research.md) | `test_research.py` | Gradient checks, telemetry, RL, sweeps, plots |
| [tests/test_feed.md](tests/test_feed.md) | `test_feed.py` | Showcase recordings and the training feed |
| [tests/test_imitation.md](tests/test_imitation.md) | `test_imitation.py` | Imitation pretraining and warm starts |
| [tests/test_methods.md](tests/test_methods.md) | `test_methods.py` | Shared stats, NEAT, PPO, the curriculum |
| [tests/test_comparison.md](tests/test_comparison.md) | `test_comparison.py` | The method comparison and tournament |
| [tests/test_champion.md](tests/test_champion.md) | `test_champion.py` | Stage-aware champion selection |
| [tests/test_analysis_scripts.md](tests/test_analysis_scripts.md) | `test_analysis_scripts.py` | The post-run statistics |
| [tests/test_tournament_rebuild.md](tests/test_tournament_rebuild.md) | `test_tournament_rebuild.py` | The rebuilt tournament: the criterion judge and the files the analysis reads |
| [tests/test_behaviour.md](tests/test_behaviour.md) | `test_behaviour.py` | The behaviour report: ranges, unmeasured states and the files it writes |
| [tests/test_legal.md](tests/test_legal.md) | `test_legal.py` | The legality mask: impossible items never chosen, one mask per step in the update |
| [tests/test_rewards.md](tests/test_rewards.md) | `test_rewards.py` | Reward schedules, potential shaping and the contextual potentials |
| [tests/test_grow.md](tests/test_grow.md) | `test_grow.py` | Net2WiderNet, Net2DeeperNet, growth on promotion and on a plateau with its KL |
| [tests/test_retention.md](tests/test_retention.md) | `test_retention.py` | The retention panel and matrix |
| [tests/test_neat_growth.md](tests/test_neat_growth.md) | `test_neat_growth.py` | Growing-interface NEAT and Cascade-NEAT |
| [tests/test_fine_lessons.md](tests/test_fine_lessons.md) | `test_fine_lessons.py` | Masks by name, the hydrate, feed and recover lessons, normalised entropy |
| [tests/test_topology_plots.md](tests/test_topology_plots.md) | `test_topology_plots.py` | The topology charts |
| [tests/test_significance.md](tests/test_significance.md) | `test_significance.py` | The significance test behind every win bar, the confirmation batch, the trainers, the comparison and the rebuild |
| [tests/test_criterion.md](tests/test_criterion.md) | `test_criterion.py` | The 0.11.0 criterion rules: the margin, alpha spending, per-lesson bar overrides, the power calculation and the runner flags |
| [tests/test_blocks.md](tests/test_blocks.md) | `test_blocks.py` | The block brain, its presets, its diagram and the editor's round trip |
| [tests/test_theme.md](tests/test_theme.md) | `test_theme.py` | The contrast floor on every background, the series palette, the theme built headless |
| [tests/test_hygiene.md](tests/test_hygiene.md) | `test_hygiene.py` | Thinned charts, the capped animation, the stall rule, the disk check |
| [tests/test_evolution_fixes.md](tests/test_evolution_fixes.md) | `test_evolution_fixes.py` | Speciation that finds its scale, common seeds per generation |
| [tests/test_solo.md](tests/test_solo.md) | `test_solo.py` | One learner per game, the lesson on every row, the solo and population tournaments |
| [tests/test_pick_discount.md](tests/test_pick_discount.md) | `test_pick_discount.py` | The horizon table and the discount choice |
| [tests/test_lessons.md](tests/test_lessons.md) | `test_lessons.py` | The lesson curriculum |
| [tests/test_runner_flags.md](tests/test_runner_flags.md) | `test_runner_flags.py` | The runner's setting flags |
| [tests/test_masks.md](tests/test_masks.md) | `test_masks.py` | Per-lesson input and action masks |
| [tests/test_combat.md](tests/test_combat.md) | `test_combat.py` | Combat lessons: opponent genes and the kills metric |
| [tests/test_validation_seeds.md](tests/test_validation_seeds.md) | `test_validation_seeds.py` | Rotating validation seeds in every trainer and the imitation teacher's genes |
| [tests/test_analyze_promotions.md](tests/test_analyze_promotions.md) | `test_analyze_promotions.py` | The promotion ledger: candidate windows, confirmations, expected lucky passes, every column exact |
| [tests/test_extensions.md](tests/test_extensions.md) | `test_extensions.py` | The v2 flags default off, round-trip and validate; family generators are reproducible and never touch `Game.rng` |
| [tests/test_environment.md](tests/test_environment.md) | `test_environment.py` | The environment version id is stable and moves with each component |
| [tests/test_benchmark_tick.md](tests/test_benchmark_tick.md) | `test_benchmark_tick.py` | A tiny A/A benchmark run, the paired statistic and the cooldown |
| [tests/test_golden.md](tests/test_golden.md) | `test_golden.py` | The golden baseline replayed: a subset every run, the full matrix with `HG_GOLDEN_FULL=1` |
| [tests/test_voting_exact.md](tests/test_voting_exact.md) | `test_voting_exact.py` | The 0.12.2 speedups return the 0.12.1 bits: the inlined chaos draw against numpy's `choice` over a million ballots, interned actions, `field_knowledge` from the per-tick summary |
| [tests/test_worker_pool.md](tests/test_worker_pool.md) | `test_worker_pool.py` | The persistent worker pool: order, identical results per worker count, one retry, no stale policy, stall report and retry, cancellation, one pool across threads, a thread discards only its own pool, no orphans after a dead launcher, bounded shutdown on a call and at exit, the cleanup script |
| [tests/test_ppo_options.md](tests/test_ppo_options.md) | `test_ppo_options.py` | PPO target-KL early stopping and the learning-rate schedules; stored genome hashes prove the defaults unchanged |
| [tests/test_updates_per_iteration.md](tests/test_updates_per_iteration.md) | `test_updates_per_iteration.py` | The 6G options: `RLConfig.updates_per_iteration` (default bit-identical to the old code, merged rows with 2) and `--lesson-window` |
| [tests/test_instrumentation.md](tests/test_instrumentation.md) | `test_instrumentation.py` | The training diagnostics (`RLConfig.instrument`): off by default, bit-identical training at every level, the columns by level, checkpoints unchanged, and an opt-in overhead report |
| [tests/test_mechanism_diagnostics.md](tests/test_mechanism_diagnostics.md) | `test_mechanism_diagnostics.py` | The `mechanism` diagnostic level: observes without perturbing (equal to `full` apart from new columns), and ratio, effective sample size, cosines and step counters against hand computations |
| [tests/test_lr_decay_clock.md](tests/test_lr_decay_clock.md) | `test_lr_decay_clock.py` | The lesson learning-rate schedule's arithmetic: rate at promotion, decay per update and per game, half-lives, and S128g's d = 0.010 matching S64 per training game |
| [tests/test_optimizer_reference.md](tests/test_optimizer_reference.md) | `test_optimizer_reference.py` | Adam, global-norm gradient clipping and the learning-rate schedules against hand arithmetic and (when installed) PyTorch; optimiser state across genome round trips, warm starts, deep copies and growth |
| [tests/test_exp6f_stage2_analysis.md](tests/test_exp6f_stage2_analysis.md) | `test_exp6f_stage2_analysis.py` | The experiment 6F stage 2 analysis script on synthetic runs: two Holm families, sign convention, fixed horizons, censoring, refusals, determinism check, O4 sleep correction |
| [tests/test_exp6g_analysis.md](tests/test_exp6g_analysis.md) | `test_exp6g_analysis.py` | The experiment 6G stage 1 analysis script on synthetic runs: determinism gate, cell and sleep-table refusals, the two-test Holm family, reading rule, heavy-work sensitivity |
| [tests/test_step_counts.md](tests/test_step_counts.md) | `test_step_counts.py` | The environment-step and learner-interaction counts recorded per iteration (0.12.3) |
| [tests/test_profile_training.md](tests/test_profile_training.md) | `test_profile_training.py` | The benchmark instrument's `--quick` run: its files, columns and time |
| [tests/test_artifacts.md](tests/test_artifacts.md) | `test_artifacts.py` | Atomic writes, the completion marker, `check_runs.py`, and a killed comparison resumed from its finished variant |
| [tests/test_checkpoint_resume.md](tests/test_checkpoint_resume.md) | `test_checkpoint_resume.py` | Byte-identical checkpoint resume across promotions, safe writes, version refusal, and the orchestrator's thermal suspend and nominal-only resume |
| [tests/test_thermal.md](tests/test_thermal.md) | `test_thermal.py` | The thermal reader's parsing and fallback; the orchestrator's cooldown, hold, unavailable fallback, pause, ledger fields and frozen-manifest defaults, with an injected fake reader |
| [tests/test_orchestrator.md](tests/test_orchestrator.md) | `test_orchestrator.py` | Manifests expanded, inherited and refused; experiment 5b's nineteen commands reproduced; the queue with a fake runner: completed, retried, stalled, blocked, resumed, and a frozen confirmatory manifest refused when edited |

## Results: `output/`

| Page | Folder | Describes |
| --- | --- | --- |
| [output.md](output.md) | `output/` | The four CSV files column by column, the report charts, the GIF and snapshots |

See the top-level [README.md](../README.md) for the command reference and
the table of default settings.
