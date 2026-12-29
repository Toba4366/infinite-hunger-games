# Changelog

All notable changes to this project are recorded here, newest first. The
format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Each entry was written from the working session that produced it; keep it
that way: whenever code, docs or defaults change, add a line under
**Unreleased** and move the block to a version heading when it ships.

## Unreleased

### Fixed
- Crash recovery no longer skips the cooldown (TD-091, owner 2026-12-28). If the orchestrator died during a cell, the restart now takes that cell's last log write (or the current time without a log) as the end of the work, and starts nothing while the dead orchestrator's runner is still alive. Runs without a crash behave as before, apart from the no-history case below. Tested with stand-in runners and sub-2 s cooldowns (7 new test cases); not tried with a real crash or reboot. With no history at all and an unreadable thermal state, the first cell waits the whole 210 s.

### Changed
- Experiment 6G stage 1 frozen (`docs/research/program/designs/EXP6G_STAGE1_FROZEN_PLAN.md`): `STORED_RUNS_SHA256` set to the 6F stage 2 runs.csv, and the SHA-256 of the manifest (`025e75860683`, 33.16 h of 50 h), the design, the analysis script, its tests, the orchestrator, the trainer code and the git-ignored gate 4 and timing-benchmark records recorded. Launch authorised under the standing authority once the final review passes.
- 6G stage 1 budget raised from 45 h to 50 h by the owner (2026-12-28), enforced at launch, with 45 h kept as an escalation and forecasting threshold (`escalate_hours`); the most attempt time admitted becomes 58.97 h. The owner's standing requirement on continuous machine use recorded (`RESEARCH_DECISIONS.md`).
- The owner's decisions of 2026-12-28 recorded (`docs/research/program/RESEARCH_DECISIONS.md`): 6G safety stop 10 h for every arm, O4 reported as potentially distorted with five efficiency quantities kept apart, the diagnostic performance debt and the crash cooldown gap to be registered (TD-092 and TD-091), roadmap reconciliation, 6G to proceed to freeze and launch. Documentation only.
- Roadmap capacity recomputed with the measured 6G diagnostic overhead (owner, 2026-12-28), in place of the 10 percent allowance: W13 68.1/99.7 to 86.4/122.3 h, W14 43.5/62.8 to 56.5/77.7 h (expected/conservative), the conservative P0 + P1 overrun 391.0 to 456.2 h. Arithmetic only, no run; see `docs/research/program/designs/ROADMAP_JUNE_2027.md` section 14.7.
- 6G drift amendment before the freeze (lead): the registered drift ratio now includes the 21 to 25% diagnostics overhead (reruns at level mechanism, twins at level off), so O4 is expected to be secondary only under the unchanged rule; the analysis script also reports a descriptive overhead-free drift estimate that drives no rule (one new test).
- 6G design amendments before the freeze (owner, 2026-12-28; draft, not frozen, nothing launched). Safety stop 8 h to
  10 h for every cell (a ceiling, not a target; manifest sha256 `13b7c55156d0`, 33.16 h against 45 h); smallest
  projected margin of one run against its 10 h stop about 1.7 h. The 45 h stage 1 budget is a launch gate (most attempt
  time admitted 53.97 h, if the orchestrator does not crash). Expected use fits (34.3 h with cooldowns); the conservative
  case does not (46.5 h of attempt time, 44.8 h with the late-lesson U2g ratio, so at most 0.2 h spare and no retry), and
  the budget goes to the owner before the freeze. Screening is recomputed to 81.9/117.8 h (was 63.6/95.2). O4 is
  reported as potentially distorted by measurement overhead, and five time and efficiency quantities are kept apart
  (design section 5.3); the analysis script also writes `efficiency.csv` (one new test). Stage 1 overhead figures
  updated; a level-off timing benchmark designed and run (section 9): late-lesson U2g/S128g seconds per iteration 1.04
  (0.97 to 1.11, `beat 23`) and 1.01 (0.97 to 1.06, `generalise`), n=4 per arm, throughput only.
- Cooldown policy (owner, 2026-12-27): engineering benchmarks under 10 minutes may use a 30 s cooldown (provisional), scientific training runs keep 210 s, runtime benchmarks may prescribe longer ones, and when the thermal state cannot be read the orchestrator now stretches any shorter cooldown to 210 s since the previous cell ended (`CONSERVATIVE_COOLDOWN_SECONDS`, two tests in `tests/test_thermal.py`). Cooldown and hold seconds stay recorded apart from compute time. No manifest changed; 6G keeps 210 s.
- The owner approved B-30 (an alliance with one living member still dissolves) and B-31 (`r` = 1 baseline, 0.5, 2 and 4 arms) and held the simulator's scope until implementation catches up; RQ-130 registered. Documentation only.
- The owner's decisions of 2026-12-27 recorded (`docs/research/program/RESEARCH_DECISIONS.md`): B-25 to B-32 statuses (B-31 and the B-30 clarification still await the owner), 6G safety stop 8 h conditional on dry-run estimates, capacity options kept as contingencies, belief study unchanged, TD-090 (GA, NEAT, imitation recovery) and RQ-129 (chest abundance and density) registered. Documentation only; no run made.
- Checkpoint follow-up (owner requirements after TD-080): a refused resume writes nothing; a REINFORCE or PPO variant
  that started and has no checkpoint is refused; changed code refuses direct runs too unless
  `--checkpoint-allow-code-change` (recorded); a lost saved checkpoint or a completed cell with a removed folder needs
  `--allow-fresh-restart`, which never overrides a thermal resume; a from-scratch relaunch by the orchestrator needs `retry.<class>`
  (now once per cell) or `--allow-fresh-restart` and is recorded as `fresh_restart`; a new `trainer_code_hash` over the
  executed Python decides code changes, so a documentation or test commit no longer blocks a resume; final evaluation
  outputs are tested equal after a resume. Recovery is not to be relied on in scientific experiments before review.

### Added
- Orchestrator: `budget.escalate_hours`, an alert line under `max_hours` that stops nothing (6G stage 1: 45 h under a 50 h budget, owner 2026-12-28); `budget.prevent_sleep` (default on), which holds `caffeinate -i -s -w <orchestrator pid>` for every queue, checks it stays alive and restarts it, and sleep time counted apart from cooldowns and holds (the owner's standing requirement of 2026-12-28 on continuous machine use). Four new tests.
- Diagnostic performance debt registered as TD-092 with an analysis and plan (`docs/research/program/designs/DIAGNOSTICS_PERFORMANCE.md`), asked for by the owner on 2026-12-28. Profiled on one run per cell (h_ref64 and h_ref128, 20 first-lesson iterations): about three quarters of the attributed `mechanism` cost is extra full-batch policy forward passes. No source code changed.
- 6G gate 4 result (design section 9), measured on a machine that was not quiet: the mechanism diagnostics cost 21 to
  25% per early-lesson iteration (5 pairs per arm); arm differences up to 4.3 points, which the run cannot resolve
  against the 2% rule; 20 of 20 pairs identical apart from clock and diagnostic columns. Draft manifest estimates
  raised to 33.2 h; the 8 h stop's smallest projected margin is now about 0.2 h. O4 is reported as confounded by instrumentation (lead decision under the design's
  rule) and a level-off timing benchmark is added; the 8 h stop goes back to the owner.
- Draft (not frozen) stage 1 manifest for experiment 6G, `experiments/manifests/exp6g_stage1.yaml`, with the pre-launch
  gate 3 configuration comparison, the gate 4 plan and a short reproducibility smoke check in the 6G design, section 9.
- `run_comparison.py --require-blas-threads N` (off by default): refuses before training unless every loaded BLAS
  library reports N threads, and the orchestrator then stops the queue. Asked for by 6G design section 8; the draft
  6G manifest passes 8. Tested with faked numerics and a fake runner.
- `budget.enforce_max_hours` (off by default, set by the draft 6G manifest): the orchestrator refuses a new attempt,
  retry or resume that would pass `max_hours`; running cells are never killed. Asked for by the owner, 2026-12-27.
- For experiment 6G (design section 8a), so it can be frozen: `--max-interactions` / `max_interactions`, a scientific cap on learner interactions, off by default, marked `capped` in `verdict.json`; and the opt-in manifest policy `retry: {policy: once_from_scratch}` (one retry from scratch for an operational or implementation failure, then `missing`; thermal stops are free; only a thermal suspension resumes). Manifests without the key behave as before; tested with fake cells and short real runs, no experiment launched. Before the freeze the 6G analysis script now accepts a thermally resumed retry (its own folder only), has `CHECKPOINT_RESUME_VALIDATED = True` (validation merged in 6e85972) and refuses a `capped` mark that disagrees with the counted interactions; section 8a of the design gained a dated implementation note. After review, the ledger counts an attempt before its process starts (a death during the start is never a silent restart), a lost suspension checkpoint needs `--allow-fresh-restart`, and an unset cap leaves the checkpoint settings hash unchanged.
- The owner's end-of-day decisions of 2026-12-26 applied (`RESEARCH_DECISIONS.md`). Belief study: B4 versus B0 kept as secondary, unadjusted evidence (a confirmatory family offered as an option); tau 48 and 96 both in the scripted screen, related to encounter intervals measured over 200 games (median 5 ticks, 90th percentile 50, n=6,631; `analyses/scripts/belief_tau/`); six-dimension promotion criteria. W49: an outcome-independent trigger, the dependence of reused W26 runs acknowledged, never called a replication. Simulator: core option Q committed, the broader Q items kept as modular extensions, B-27 decided (death-drop flag preserved). Roadmap section 14: the 391.0 h conservative overrun, critical-path dates, cheap retrospective or scripted alternatives, conditional expansions and ranked deferrals, with two gap-closing options (not decisions). Fact cross-check: pass with fixes, applied.
- Registry and handoff after the 2026-12-26 merges: TD-080 (checkpoint-and-resume, c337a6c) and TD-086 (optimiser-step counters, 1fe274d; opt-in at instrument = "mechanism", not always-on as proposed) resolved; TD-059 partly resolved (REINFORCE and PPO resume mid-run from a checkpoint, off by default, periodic or on suspend; GA, NEAT and imitation do not). The 6G design records an open freeze item: a run killed at the 6 h wall-clock cap keeps no learning rows, so the proposed resolution is to censor on an iteration cap, as 6F did, with the wall clock only as a safety stop.
- The experiment 6G stage 1 analysis script (`docs/research/program/analyses/scripts/exp6g/analysis.py`, tests `tests/test_exp6g_analysis.py`), written before any 6G run as the second pre-launch gate: determinism gate on the twelve reference reruns, the two-contrast Holm family, reading rule, U2g-stale and KL triggers, O4 drift and heavy-work sensitivity, and descriptive diagnostic tables. 24 synthetic tests pass, covering every stopping category and differential interruption; it has not been run on 6G data, and its run-folder names are assumed until the manifest exists.
- The 6G design, section 8a (independent statistical review: approve with required changes, all applied; a verification pass then found a user's interrupt counted twice, fixed and tested; the safety stop stays 6 h, 8 h proposed pending the owner): the owner approved a scientific cap in place of wall-clock censoring. Proposed: 95,000,000 learner interactions in every arm (twice tau_3; above all 24 6F control runs), five stopping categories, one retry from scratch, and a contrast read as inconclusive when more than 1 of 8 pairs is missing. It needs a `max_interactions` runner option, not yet implemented.
- The owner's decisions on the three briefings applied (`RESEARCH_DECISIONS.md`, entry "decisions on the three briefings"). Belief study design B with amendments: RQ-120 and H-145 amended, with their registered versions preserved verbatim, a traceability table of every original and current belief-model identifier, and prospective criteria for promoting scripted screens to trained comparisons (`designs/BELIEF_STUDY_DESIGN_B.md`). RQ-121 to RQ-128 registered so that no objective is lost: the omitted belief mechanisms, never-encountered priors, the W49 grid's questions and chest-belief CB2. W49's 24-run grid replaced by a conditional 8-run exploratory screen (`designs/W49_SCREEN_SPEC.md`; MDE ratio 2.34 to 2.64 at 4 seeds per cell; 8.5/12.5 h flat, or 16.5/24.2 h at W26 rates). Parallel branch-based engineering adopted (`designs/PARALLEL_ENGINEERING_PLAN.md`): three concurrent simulator lanes, a dependency graph, contracts reviewed before parallel work, and experiments kept sequential. Option P fits by June 14 and Q fits with moderate confidence; R stays a stretch target. All lane-day and calendar figures are estimates. Decision table B-25 to B-32, reconciled with the owner's earlier instructions, at the top of `designs/SIMULATOR_V2_DECISIONS.md`. Roadmap section 13: P0 755.3/1,114.8 h, P1 607.6/908.2 h, conservative overrun 391.0 h. 6G design: an explicit thread pin (OPENBLAS_NUM_THREADS=8, measured), a reference-rerun failure procedure, overhead measured per arm, and the owner's six ordered pre-launch gates. Fact cross-check: pass with fixes, all applied.
- The owner's late-night revisions and approvals of 2026-12-26 applied (`RESEARCH_DECISIONS.md`): chests as finite, transferable resources (B-09, B-21, B-22 revised), access separated into ownership, permissions, location and mechanism knowledge, memory and physical reach, four access-control configurations, victory rules as a Gamemaker institution in six configurations (B-12, B-23 revised), fire and smoke. `designs/SIMULATOR_V2_SPEC.md` Part II (chest state machine with invariants, the access and knowledge model, milestones M5a to M5d, M9b, M7a/M7b; every mechanic behind a flag off by default); `designs/SIMULATOR_V2_DECISIONS.md` (minimum viable chest, B-24 risk attitude with a risk-neutral baseline and the usability audit marked approved; open decisions B-25 to B-32; two belief-study designs for the owner). RQ-101 to RQ-120 and H-116 to H-147 registered (each question requires fixed-policy and retrained-policy evaluations); `designs/CURRICULUM_BRANCHES_V2.md` (twenty lessons in eight branches). Three owner briefings: B0 to B4 beliefs (design B recommended, 32 runs, detectable ratio about 1.77), option P (26 to 37 lane-days, 57 runs) and the W49 grid (its interaction underpowered at 4 seeds). Roadmap: the approved chest study W71 in P0, theft and sharing routed to W72; P0 721.4/1,064.9 h; P0 + P1 354.3 h over conservative capacity. Cross-checks found an inverted risk sign, two true-health leakage paths, gaps in the chest state machine and a double count; all fixed.
- The June 14, 2027 roadmap reconciled with the owner's decisions (`designs/ROADMAP_JUNE_2027.md` section 12): every package under one of the owner's twelve research tracks, milestones tagged by kind, the reduced opponent-pool study W63 in P0 (40 runs, 42.4/62.4 h; screening scale, minimum detectable ratio 1.58 at 8 seeds), RQ-094 to RQ-100 packages, deferral route-backs by review date, PyTorch stages A, B and D scheduled and the comparability study shown only as a proposal, simulator option P shown as a proposal outside the totals. Tiers: P0 694.9/1,025.9 h (fits, 606.1 h spare conservative); P0 + P1 1,330.4/1,975.3 h, 343.3 h over conservative capacity (305.9 h if the W49 grid is dropped) and 845.6 h spare expected. Fact cross-checked, fixes applied.
- The owner's decisions on the December 2026 decision package applied (`RESEARCH_DECISIONS.md`, entries "2026-12-26, evening" and "night"): no research question retired; RQ-018, RQ-019, RQ-028 and RQ-054 closed within their demonstrated scopes (RQ-054 status analyzed, not supported); RQ-021 and RQ-046 narrowed with their original objectives kept; every deferral given a prerequisite, review point, investigation, cost and route back (`designs/OWNER_DECISION_PACKAGE_2026-12.md` section A.8); new RQ-094 to RQ-100 in `RESEARCH_QUESTIONS.yaml`, which still parses with all history kept; RQ-071 and RQ-075 reconciled with the completed 6D results. `designs/SIMULATOR_V2_DECISIONS.md` (new) records B-01 to B-23 as decided and the constraint of no starting-inventory chests, and carries, as proposals awaiting the owner, the minimum viable chest, B0 to B4 health beliefs with five layers and leakage tests, a B-24 risk-attitude decision, scope options P, Q and R and a usability audit. The coursework assessment and phase 1 audit under `coursework/` (144 concepts, course materials cited by short name only; phase 2 waits for read access). `designs/PYTORCH_BACKEND_PLAN.md` sample sizes recomputed by a 200,000-draw simulation after a cross-check (joint design 60 pairs per arm, 240 runs, 254 h expected and 374 h conservative; the d = 0.039 cases were oversized). TD-085 to TD-089 (TD-089: a timing-dependent worker-pool test that also fails on main), a 7D provenance note for the dev-0.13.0 rebase, and the agent handoff updated. Two fact cross-checks; all their fixes applied.
- A fourth diagnostic level, `RLConfig.instrument = "mechanism"` (superset of `"full"`), for experiment 6G: PPO importance-ratio summaries (mean, sd, min, max, 1/5/50/95/99 percent quantiles), Kish effective sample size share (pooled over passes, and again over the whole batch at the final weights), successive-update gradient cosine, the round-1 to round-2 step cosine under `updates_per_iteration` > 1, and cumulative Adam step and minibatch counters (TD-086). The older levels write exactly what they wrote; a test shows `mechanism` ends with the same networks, optimiser memory, random stream and rows as `full` apart from the added columns, and each quantity equals a plain-numpy hand computation (`tests/test_mechanism_diagnostics.py`). Plan: `docs/research/program/designs/DIAGNOSTICS_EXTENSION_PLAN.md`.
- Two owner-approved experiment 6G options, both default-off: `RLConfig.updates_per_iteration` (1: the old loop; N: N collect-and-update rounds, each with its own seeds, before one validation, record and curriculum look, with the rows' training statistics, `update_extras` and `diag_*` columns merged over the rounds) and `ComparisonConfig.lesson_window` with `--lesson-window` (default 5, what every curriculum already builds). Defaults unchanged: three short seeded runs (PPO with lesson schedule, PPO with diagnostics and target KL, REINFORCE) hash identically to the code before the change, and a mutation that kept only the last round's statistics fails `tests/test_updates_per_iteration.py` (25 tests). Docs: `docs/training/reinforce.md`, `docs/research/comparison.md`, `docs/experiments/run_comparison.md`, `docs/tests/test_updates_per_iteration.md`.
- Simulator v2 milestone M0 infrastructure (plan: `docs/research/program/designs/SIMV2_M0_PLAN.md`), nothing behavioural: golden baseline extended (RQ-056) with `rng_final`, the shared generator's final state, for every game, five new brain and mode fields (random, NEAT, block survivor and brawler, voting with endgame) and a plain REINFORCE record, every earlier field unchanged; `hunger_games/extensions.py` (all-off v2 flags, per-family generators that never draw from `Game.rng`), `hunger_games/environment.py` (environment version id, recorded under a new `environment` key of `config.json`), and `experiments/benchmark_tick.py` (paired, interleaved tick-cost benchmark of two checkouts for the 2 percent all-flags-off gate; the gate is not yet measured). After independent review: code hash and git state captured at run start, `extensions.*` overrides work, flags parse only true or false, and configs pickled before M0 load as all off.
- The owner's approvals of 2026-12-26 recorded in `RESEARCH_DECISIONS.md` (6G, optional PyTorch backend, the
  `dev-0.13.0` rebase, section 22.4 completed, flagship agent kept P0, roadmap accounting). With them, three reviewed
  planning documents: `designs/PYTORCH_BACKEND_PLAN.md` (twelve stages, NumPy stays the reference; engineering 25
  lane-days and about 11 machine-hours; a properly powered cross-backend equivalence study is about 263 h expected,
  an owner choice), `designs/OWNER_DECISION_PACKAGE_2026-12.md` (26 research-question retirements, closures and
  deferrals presented one by one, none recommended for retirement; 23 simulator v2 decisions within the owner's
  constraints), and the revised `designs/EXP6G_MECHANISM_DESIGN.md` (the owner's nine factors per arm, U2g stated as
  changing update frequency and policy freshness together, a conditional U2g-stale arm, full diagnostics,
  confirmatory and exploratory analyses separated, thermal and concurrency rules; statistical review applied).
- `tests/test_optimizer_reference.py` (27 tests, page `docs/tests/test_optimizer_reference.md`) and the audit `docs/research/program/analyses/CORRECTNESS_AUDIT_2026-12.md`, asked for as scientific-validity checks: Adam, global-norm gradient clipping and the four learning-rate schedules are compared with hand-worked arithmetic and, when PyTorch is installed, with `torch.optim.Adam`, `clip_grad_norm_` and torch's schedulers (all agree, no code deviation found); the audit also measures the imitation trainer's unmasked softmax (TD-083) and tabulates the initialiser used by 1,485 recorded run configs (no run used `orthogonal`).
- Checkpoint, suspend and resume for PPO and REINFORCE variants (TD-080, owner requirement 22.4), default off:
  `hunger_games/training/checkpoint.py` (versioned, hashed, atomically written; design in
  `docs/research/program/designs/CHECKPOINT_RESUME_DESIGN.md`), runner flags `--checkpoint-every`, `--suspend-file`,
  `--checkpoint-allow-code-change`, and manifest keys `budget.thermal_critical_action` (`flag` default | `suspend`)
  and `thermal_suspend_grace_seconds`. A critical thermal state under `suspend` makes the cell checkpoint at its next
  iteration and exit, recorded as `thermal_suspended` or `thermal_terminated`, separate from every other stop reason,
  and resumed only after the nominal gate. Tests: resumed runs are byte-identical to uninterrupted ones at five
  interruption points across two promotions, and with `updates_per_iteration` 2 (`tests/test_checkpoint_resume.py`).
  A rerun resumes any cell that left a checkpoint, a refused resume is recorded and never starts a fresh folder,
  and `suspend` without the gate or sampling is rejected.\n  Each run folder is locked (`.run.lock`, `flock`) while written; a second runner exits 77 and writes nothing, and a
  rerun beside a live orphan records `busy`. The previous checkpoint is kept and used only with
  `--resume-from previous`; a registered run refuses a changed manifest or numerical environment.\n  A variant with earlier progress and no usable checkpoint is refused, never restarted (this also changes plain\n  `--resume` for a REINFORCE or PPO variant killed during its extension, which used to retrain). Checkpoint deletions\n  are recorded; atomic writes also fsync the folder.\n- Numerical settings in run provenance: numpy, BLAS and the five thread variables (unset included) in the run's\n  `config.json`, the ledger and the checkpoint header, and an optional manifest `budget.thread_env` that pins them for\n  every cell (default absent: no change). Reason: with `OMP_NUM_THREADS=1` and `VECLIB_MAXIMUM_THREADS=1` golden PPO\n  genomes differ, also on main before this change (diagnostics review).
- Research documents under `docs/research/program/`: analyses `HUNT1_PASSIVE.md` and `STAGNATION_METRIC.md` (with `analyses/scripts/hunt1_stagnation/`), the two templates (`TEMPLATE_RESULTS.md`, `TEMPLATE_DESIGN.md`), the `manuscripts/` folder, and the design documents; `PROGRAM_ROADMAP_2027.md` and `ENGINEERING_PLAN_2027.md` are marked superseded by `ROADMAP_JUNE_2027.md`. Independently reviewed, fixes applied, including the hunt 1 passive wording (all 25 forced lessons had a kill) and the stage 2 and budget updates in the manuscript and the 7D designs.
- The June 14, 2027 roadmap (`docs/research/program/designs/ROADMAP_JUNE_2027.md`): 61 work packages over the 243
  completion-matrix concepts (9 already done, 212 covered, 22 post-June 14 extensions; none removed), a dependency graph
  and critical path, monthly milestones mapped to the owner's fourteen section 19 deliverables (now quoted in
  `RESEARCH_DECISIONS.md`), and one de-duplicated budget: P0 647 h expected and 955 h conservative, P1 622 and 930,
  P2 407 and 593, against 1,632 h conservative and 2,176 h expected plannable capacity after a 20 percent reserve. P0
  fits on either basis; P0 and P1 together are about 253 h over on the conservative basis; engineering and review
  effort, not machine hours, is the binding constraint on P1. Independently cross-checked, fixes applied.
- Planning documents for the owner's mandate of 2026-12-26, each independently reviewed (required changes applied)
  and fact cross-checked, nothing launched: the completion matrix in three parts under
  `docs/research/program/designs/matrix/` (campaigns A to E, 123 rows: implementation missing 54, partial 25,
  implemented 2, validated 17, integrated 25, nothing independently replicated; campaigns F to I and the simulator,
  120 rows; the audit of 89 research questions and 86 findings), the batch-size mechanism design
  `designs/EXP6G_MECHANISM_DESIGN.md` (screening 63.6 h expected and 95.2 h conservative in training hours plus
  cooldown, about 68.1 and 99.7 h wall clock; code options awaiting the owner), and the versioned simulator
  specification `designs/SIMULATOR_V2_SPEC.md` (attributes without swimming, intelligence-limited perception and
  health beliefs with no hidden-state leakage, chests as found, sponsor-sent or supply-placed consumables with no
  crafting, biomes, alliances, rule-based sponsors and game makers; open questions for the owner).
  `RESEARCH_CHARTER.md` and `COMPUTE_BUDGET.md` replace the 296 h cap with deadline-driven planning to June 14, 2027
  (170 days, about 2,040 h at 12 h a day), keep the 118.95 h remainder as history, and record the 210 s cooldown.
- Training diagnostics, off by default (`RLConfig.instrument`: `"off"`, `"basic"`, `"full"`), the first release of
  `docs/research/program/designs/INSTRUMENTATION_PLAN.md`, asked for so the batch-size mechanism can be measured.
  They add `extra_diag_*` columns to `learning.json`: gradient length before clipping (global and per layer, share
  clipped), realised step and its ratio to the weights per layer, Adam's second-moment scale, the learning rates
  applied, and for PPO the clip fraction, approximate KL and critic explained variance; `"full"` adds entropy before
  and after and the KL after each pass. Reading only: `tests/test_instrumentation.py` shows the networks, optimiser
  memory, random stream and learning rows are byte-identical at every level, `"off"` reproduces the pre-change
  genome hashes, and saved policy files are byte-identical. Overhead over
  7 interleaved repetitions: off 0.675 s median (0.652 to 0.788), basic 0.688 s (ratio 1.019), full 0.672 s (0.994),
  on a small one-day arena PPO iteration, within run-to-run spread (about 20 percent). `diag_approx_kl` is a running average over minibatches (the first minibatch of pass 1 scores 0), so it is smaller than the end-of-update KL and must not be compared with `extra_kl`. Not done: phase timers, curriculum clocks, promotion record, schema key, loader,
  gradient-noise scale. `config.json` gains an `instrument` key.
- Thermal management in the experiment orchestrator (owner's decision 22 of 2026-12-26). After every cell ends the
  queue sleeps `budget.cooldown_seconds` (default 210), then reads the macOS thermal state through the new
  `hunger_games/research/thermal.py` (pyobjc, else `pmset -g therm`, else "unavailable") and holds new launches
  while it is fair, serious or critical, until two nominal readings 30 s apart; a hold past 1800 s pauses the queue
  (exit code 4, a banner in the status file). A cell running in heat is sampled every 60 s and never killed (no
  validated mid-variant resume exists; recorded as a limitation). The ledger gains per-attempt `thermal` records
  (cooldown and hold seconds, sample counts, worst state) and run totals; existing ledger fields are unchanged and
  frozen manifests keep their text and sha256 but take the new defaults. 15 new test functions in
  `tests/test_thermal.py` (26 cases with the parametrised ones); `tests/test_orchestrator.py` manifests set
  `cooldown_seconds: 0` and `thermal_gate: false`. Pages: `docs/research/thermal.md`, `docs/tests/test_thermal.md`.
- Experiment 6F stage 2's results (`docs/research/program/analyses/EXP6F_STAGE2_RESULTS.md`), from the frozen analysis
  run once with the registered command. Twelve runs, 16.97 elapsed machine-hours of a 33-hour ceiling, none failed;
  all four S128 reference reruns reproduced stage 1 exactly. Primary: 128 games with decay 0.010 against 128 with
  0.005, interactions to the criterion ratio 1.04 (unadjusted 0.72 to 1.52, Holm p 1.00, inconclusive). Secondary:
  against 64 games, 1.71 times the interactions (1.38 to 2.12, Holm p 0.002) and 1.54 times the hours. The decay
  clock alone does not explain the batch-size gap. Independent statistical review (approved after nine required
  changes) and a fact cross-check; findings F-084a and F-084b proposed, not applied. Budget section 6.8: 118.95
  elapsed machine-hours remain.
- Experiment 6F stage 2, frozen (launch authorised): `experiments/manifests/exp6f_stage2.yaml` (eight runs of 128 games
  per update with the lesson schedule at decay 0.010, seeds 39 to 46, plus four reference reruns of stage 1's S128 for
  timing and drift, never counted as replications), the analysis script and stage 2 sleep tool under
  `docs/research/program/analyses/scripts/exp6f_stage2/`, their tests `tests/test_exp6f_stage2_analysis.py`, and the
  plan `designs/EXP6F_STAGE2_FROZEN_PLAN.md` with every hash. Approved by the owner on 2026-12-25 within a 33 elapsed
  machine-hour ceiling; the statistical family (two Holm families of four, O3 the named primary outcome) was approved by an
  independent statistical reviewer before the freeze. No simulator or trainer code changed.
- Experiment 6F stage 1's run log (`docs/research/program/analyses/EXP6F_LOG.md`) and deviation 1: the machine
  slept for 2,230.5 s during f_s64_s45 (15 sleeps, one a thermal emergency). The owner ruled on 2026-12-22 that
  outcome O4 uses sleep-adjusted training time, with the recorded time kept as a sensitivity analysis.
  `analyses/scripts/exp6f/sleep_adjust.py` measures each run's suspended time from the orchestrator ledger;
  `analyses/scripts/exp6f/analysis_o4_sleep.py` runs the frozen `analysis.py` unchanged with only O4 replaced for
  verified cells. The budget page now reports active compute and elapsed wall clock separately.
- Experiment 6F stage 1 complete (32 of 32 runs) with its results page (`analyses/EXP6F_RESULTS.md`), the 6D-6F
  comparison, a retrospective curriculum and optimisation analysis over 99 earlier runs, the stage 2 design review,
  a statistical reporting standard, a curriculum-aware optimisation roadmap and an instrumentation plan (all under
  `docs/research/program/`), asked for by the owner's review of 2026-12-25; each reviewed independently and
  cross-checked. `tests/test_lr_decay_clock.py` pins the schedule arithmetic behind stage 2's decay value: d = 0.010
  at 128 games per update gives the same decay per training game as d = 0.005 at 64 (the code decays once per
  update). Full suite 283 passed, 1 skipped.

### Fixed
- `orthogonal` initialiser (`hunger_games/brain/initializers.py`): for a layer wider than it is tall it zero-padded
  the QR result, so with 50 inputs and 64 hidden units 14 units started with all-zero input weights. It now factors
  the transpose, giving orthonormal rows and no zero column; square and tall layers draw exactly the same numbers as
  before. Found by the completion-matrix audit of 2026-12-26 (row C09). No recorded run used `orthogonal` (the
  default is `xavier_uniform`), so no result changes. New test
  `test_orthogonal_handles_wide_and_tall_layers`, which fails on the old code.

## 0.12.3 - 2026-12-21 (environment-step and learner-interaction counts; the S128g decay corrected)

### Added
- Three counts per iteration in the trainer's record, so experiment 6F can draw learning curves against environment
  steps and learner interactions as the owner asked on 2026-12-21: `extra_game_ticks`, the training games' ticks
  summed (a game runs to its end after the learner dies, so this is what the machine simulated);
  `extra_learner_decisions`, the learner decisions summed (one per training row); and `extra_validation_game_ticks`.
  They are recorded only: no random draws. The stored genome hashes in `tests/test_ppo_options.py` and the full golden
  file (`HG_GOLDEN_FULL=1`, 6 passed) are unchanged. Tests in `tests/test_step_counts.py` (new page
  `docs/tests/test_step_counts.md`); `docs/training/reinforce.md` updated.
- `docs/research/program/designs/LR_DECAY_PER_GAME.md` and `analyses/scripts/lr_decay/lr_decay.py`. The lesson
  schedule's equation was checked against all 858 recorded rates of 6D's `d_sched_s28` (no difference). Its decay per
  update, per game, per interaction and per gradient step is tabulated, with the trajectories plotted. The owner's
  check is confirmed: matching 6D's decay per training game at 128 games needs `lr_lesson_decay` 0.010, not the 0.0025
  the factorial proposal gave. 0.0025 decays a quarter as fast per game, and it is withdrawn. Two tests in
  `tests/test_ppo_options.py`: the per-game arithmetic, and a trainer-level test that the clock counts iterations, not
  games. Independently reviewed.
- Experiment 6F, stage 1, designed (`docs/research/program/designs/EXP6F_DESIGN.md`, draft to be frozen) on the
  owner's approval of 2026-12-21: 32 runs, games per update 64 and 128 crossed with the constant rate and the lesson
  schedule, on the fresh seeds 39 to 46 in randomised complete blocks; expected about 58 h, manifest cap 95 h,
  escalation line 75 h; stage 2 (S128g) criteria registered. It supersedes the standalone 6E (EXP-6E marked
  superseded; EXP-6F, RQ-082 and RQ-083 registered). The factorial proposal carries a dated correction note; the
  6D page's resampling paragraph now says why the unblocked bootstrap is too wide here and that the direction is not
  general. No 6D verdict changed.
- Experiment 6F, stage 1, frozen: `experiments/manifests/exp6f_stage1.yaml` (32 cells in randomised complete blocks),
  `docs/research/program/analyses/scripts/exp6f/analysis.py` (the registered analysis, with protocol and ledger checks)
  and the calibration record `analyses/EXP6F_CALIBRATION.md`: 6D's `d_sched_s28` rerun on 0.12.3 reproduced all 27
  learning columns and the tournament exactly; its wall clock was 11.9 percent longer under recorded competing load,
  and a quiet 30-iteration profiled run was within about 3 percent. Two independent reviews and a cross-check before
  the freeze; hashes in RESEARCH_DECISIONS.md.
- Experiment 6D's results (`docs/research/program/analyses/EXP6D_RESULTS.md`, its log `EXP6D_LOG.md`, and the
  stage-analysis script `analyses/scripts/exp6d/analysis.py`, frozen before the last cell finished). The 2 x 2 of
  target-KL and the lesson learning-rate schedule at eight fresh seeds, 32 runs on 0.12.2, 41.46 machine-hours: the
  schedule reached the win criterion 1,455 iterations sooner (interval 1,188 to 1,723) and added 4.81 solo wins of 75
  (3.19 to 6.43, inconclusive against the 5-win margin); target-KL 0.0145 alone did not help. Finding F-082, registry
  entry EXP-6D, budget section 6.6. Asked for by the approved experiment-6 plan; reviewed by an independent
  statistician and a fact cross-check before commit.
- The amended 6E design (`docs/research/program/designs/EXP6E_AMENDMENT.md`), its manifest
  `experiments/manifests/exp6e_batch128.yaml` and analysis script `analyses/scripts/exp6e/analysis.py`, drafts not
  frozen and not launched: 128 against 64 games per update on the lesson schedule, judged on final wins,
  iterations, training interactions and machine-hours to the criterion, as the owner asked on 2026-12-21. Beside it,
  a proposal for a batch-by-schedule factorial (`designs/EXP6F_FACTORIAL_PROPOSAL.md`) with power, projected hours
  (about 39 to 95 expected machine-hours by option) and reuse against fresh seeds, for the owner's decision. Registered
  hypotheses H-102 and H-103 and questions RQ-078 to RQ-081.

### Changed
- Research registries reconciled with the evidence audit of 2026-12-26 (`docs/research/program/`), no code or default
  touched: EXPERIMENT_REGISTRY.yaml (the parent EXP-6F now shows stage 2 complete with F-084a and F-084b; new entries
  EXP-6F-S2-REP, a deferred fresh-seed replication of S128g against S128 at about 21 h for 8 fresh seeds of both arms (not designed), and EXP-6G, designed and
  awaiting approval of its code options), RESEARCH_QUESTIONS.yaml (F-084a and F-084b linked to RQ-078 and RQ-082, F-077
  to the questions its page names, missing hypothesis links, dated notes marking the audit's stale-status proposals as
  "owner to confirm" without changing any status), OPEN_QUESTIONS.md (now covers RQ-001 to RQ-089; preliminary count
  corrected from 18 to 20), FINDINGS.md (a note that the audit tally covers 78 of 84 findings), TECHNICAL_DEBT.yaml and
  .md (TD-080 to TD-084: thermal checkpoint and resume, lesson-schedule floor, Adam moments at promotion, imitation
  softmax mask, and the orthogonal initialiser fix of commit 07ac5d8 as resolved) and RESEARCH_STATUS.md (a
  2026-12-27 section). Asked for so the registries agree before the 2027 plan is built on them.
- `EXP6D_RESULTS.md`: the H-083 window-to-batch analysis and an independent resampling review added (no verdict
  changed); the population wording corrected (only target-KL alone is statistically below the 0.25 line after
  adjusting over four arms); the provenance of the dirty-flagged launches explained and checked by a 40-iteration
  reproduction, exact on 27 learning columns. Asked for by the owner on 2026-12-21.

## 0.12.2 - 2026-12-12 (the progress watchdog, exact speedups, maintenance)

### Added
- A progress watchdog in `experiments/orchestrate.py` (TD-067): the manifest budget gains `progress_timeout`
  (seconds of log silence, default 900, a positive number or null, validated in `manifest.py`), the orchestrator
  compares each running cell's log modification time with the clock once a minute, and a cell silent that long
  that has run at least that long gets SIGUSR1 to its process group (the runner's and workers' stack dumps),
  five seconds, then the existing SIGTERM path, and is classed `stalled` with the error `no log output for N s`;
  `max_hours_per_cell` stays as the outer bound. Asked for because a true stall under the 18-hour limit of the
  experiment-6 manifests would cost the limit plus a rerun; the default applies to every manifest, the frozen
  ones included (their text, and so their sha256, is unchanged), and the run log prints the value in use. The
  report and `--status` end with a warning line when `hours_used` exceeds `budget.max_hours`. Measured with the
  fake runner in `tests/test_orchestrator.py`: a silent cell is killed after a one-second timeout and a cell
  writing every 0.2 s for three seconds is not; the fifteen tests run in 14 s.

- The experiment-6 stage manifests `exp6a_target_kl.yaml`, `exp6b_lr_schedule.yaml` and `exp6c_lesson_reset.yaml`
  under `experiments/manifests/`, written from the reviewed design after the pilot set 6A's levels (0.011 and
  0.0145 from the KL monitor's percentiles); eleven cells each at seeds 16, 19, 20, 21 and 22 with a shared
  control; plan A was approved on 2026-12-07 and 6A launched the same evening
  (docs/research/program/COMPUTE_BUDGET.md).
- `tests/test_voting_exact.py` (page `docs/tests/test_voting_exact.md`): the exactness pins for the three speedups
  under Changed. The 0.12.1 formulations are kept inside the test as references: a million random ballots (1 to 16
  candidates, chaos in (0, 1]) drawn through `rng.choice` and through the inlined arithmetic on lockstep generators,
  with zero mismatches in the drawn index and in the generator's state after every draw; 50,000 more through
  `Ballot.winner` itself; the interned actions equal and hash like fresh ones; `field_knowledge` from the per-tick
  summary against the per-tribute pass on 500 random fields with ties and dead tributes.

- `result_row` in `hunger_games/research/comparison.py`: the one builder of a `results.csv` row, used by
  `MethodComparison.table` and by `experiments/tournament_from_champions.py`, so a rebuilt folder has exactly the
  columns a live run writes (experiment 7's cross-tournament join needs that; TD-045 item 4).
  `tests/test_tournament_rebuild.py` compares the rebuilt columns with a live `table()`'s, in order.
  The rebuild fills `failed_lessons` and `stopped_on_final_lesson` from the variant's `verdict.json` (on disk since
  0.12.1) and leaves them empty for older runs; the test writes a verdict for one variant and checks both cases.
- `tests/test_solo.py::test_to_row_writes_a_nan_extra_as_null`: a NaN extra is `null` in JSON.

### Changed
- `Ballot.winner` (`hunger_games/brain/voting.py`) draws the chaos-path index with the arithmetic numpy 1.26.4's
  `Generator.choice` performs after validating `p`: `cdf = probabilities.cumsum(); cdf /= cdf[-1]; u = rng.random();
  idx = cdf.searchsorted(u, side="right")` (the `replace` branch of `choice` in `numpy/random/_generator.pyx`). The
  validation it skips (a Kahan sum, finiteness and sign checks, an array conversion) never changed `p`, and
  `rng.random()` consumes the same single double, so the index and the generator's state are bit-identical; the
  probability vector itself is built by the same operations in the same order as before. The favourite is found once
  with the `max(range(n), key=...)` the chaos-0 path already used (the first of equal totals, as `np.argmax` picks).
  Asked for by the 0.12.2 maintenance plan (`docs/research/program/designs/MAINT_0122_PLAN.md`, rank 1 and the
  argmax fold of rank 8): `choice`'s validation was 83 ms of a 500 ms profiled full-field game, about 16 percent.
- `Ballot.votes` is keyed by the action's fields as a tuple, `(kind, dx, dy, target_id)`, instead of the `Action`
  dataclass, whose generated `__hash__` ran about 79,000 times a game at 8 to 10 percent of the profile; the
  winning `Action` is rebuilt once from its key. Insertion order, and so the candidate order the draw indexes, is
  unchanged (plan rank 2).
- `Action.move` and `Action.flee` (`hunger_games/actions.py`) hand out pre-built instances from the new
  `MOVE_ACTIONS` and `FLEE_ACTIONS` tables (one per one-cell step, built at import) instead of constructing a
  dataclass
  per call; a step outside the table is still built the old way. Frozen dataclasses compare and hash by value, so
  every caller sees the same equality (plan rank 2).
- `Game.step` (`hunger_games/game.py`) summarises the living field's training scores once per tick with the new
  `Game.field_summary` (total and sorted scores) and passes it to `field_knowledge`, whose signature gains an
  optional `summary`; without it the method reads the field directly as before. The summarised form is bit-identical
  because the scores are Python ints, so `total - mine` is exactly the old `sum(others)` and every division sees the
  same integers; the maximum of the others is the field's second largest when the tribute alone holds the top; the
  strict rank count over the field equals the count over the others. `field_summary` returns `None`, and the direct
  form is used, if any score is not an `int` (a hand-edited scenario file is the only route for a float) (plan rank
  3).
- Measured, one in-process default game (seed 16, 24 tributes, 421 ticks), fresh interpreter per run, before and
  after alternated, on a machine carrying a running experiment (load average about 50), so this is a single-game
  figure and not the benchmark: CPU time (`process_time`) min of 10 runs 0.278 s before (0.278 to 0.323) and 0.203 s
  after (0.203 to 0.250), about 27 percent less; wall clock min of 15 runs 0.270 s before (0.270 to 0.539) and
  0.220 s after (0.220 to 0.809). `tests/golden/baseline.json` is untouched and the smoke subset replays bit for
  bit; the profiler before-and-after is the integrator's.
- `experiments/run_comparison.py` opens every progress line with the local wall-clock time (`14:02:11 ppo: iteration
  7: ...`), so a cell log read after a stall says when the slowdown began and not only which iteration was last
  (MAINT_0122_PLAN 2.3). The log only; nothing parses those lines (checked: the orchestrator reads the log's size and
  mtime, the tests collect the callback's text directly). No result changes.
- `experiments/tournament_from_champions.py` no longer adds a `champion_from` column to `results.csv`; the
  provenance (`runs`, `runs_first_budget`, `none`) moves to `summary.json` and is listed in `REBUILT.md`. It reads
  champions through the package's `load_champion_spec`, and `experiments/render_champions.py`'s `load_spec` is now a
  one-line alias of the same function instead of an identical copy (TD-055).
- `IterationStats.to_row` in `hunger_games/training/common.py` writes a NaN extra as `None`, so `learning.json`,
  `history.json` and `summary.json` carry the standard `null` instead of Python's non-standard `NaN` token for
  PPO's `extra_kl` before its first update (TD-045 item 3). Checked first: `tests/golden/baseline.json` holds no
  `extra_kl` token and the capture reads the records' fields, not their JSON, so no golden fingerprint moves; the
  smoke subset passes against the unchanged file. pandas reads `null` as missing; no reader of `extra_kl` exists.
  The same applies to REINFORCE's `extra_morph_kl`, NaN on every iteration without a growth event: the one reader,
  `tests/test_grow.py::test_growth_on_plateau_records_a_small_kl`, now skips `None` rows instead of calling
  `np.isfinite` on the row (found by the independent review; the test had been left out of the first run).
- `pyproject.toml` ignores E402 for `tests/*`, since a test of an `experiments/` script must put that folder on
  `sys.path` before importing it; the thirty `# noqa: E402` markers in eleven test files are removed (TD-058).
  `experiments/*` already had the same entry. `ruff check .` is clean.

### Fixed
- The orchestrator classifies an attempt from the log text written after that attempt began (TD-065): the
  log's size is recorded at launch and `log_tail` reads from that offset, so a rerun's short failure below an
  earlier attempt's disk refusal is `failed`, not `refused`. A stale lock (a dead or unreadable pid) is renamed
  to `<manifest>.lock.stale.<timestamp>` with `os.rename` and the rename printed, never deleted. Both covered
  by `tests/test_orchestrator.py`.
- `experiments/orchestrate.py` classifies a cell whose folder carries the completion marker as `completed` before
  it looks at a kill or the exit code, so a watchdog kill that lands during the final report (the one silent minute
  of a run) cannot turn a whole run into a `stalled` one (integration review). The runner's progress lines are
  printed with `flush=True`, so a runner started without `python -u` still moves the log's modification time every
  iteration and the progress watchdog cannot mistake a block-buffered healthy cell for a stalled one (integration
  review; the default runner already used `-u`).
- The orchestrator's watchdog skips a cell whose log was moved or deleted mid-run instead of crashing the queue
  on `FileNotFoundError`; `manifest.py` refuses a boolean `progress_timeout` (YAML `yes` would have loaded as a
  one-second limit) and any `retry` value that is not a real true or false (the string "no" is truthy). All three
  from the release's security and quality review, with tests in `tests/test_orchestrator.py`.
- The population tournament's chance line on the results pages. The pages of experiments 5 and 5b, the README's
  claims table and F-063 stated it as 6 in 29 (0.207), "six copies among 23 voters" (F-062 already read 0.25); the
  tournament seats the six copies in the ordinary 24-tribute field (`_play_tournament`, `learner_ids(config.num_players, 6)`;
  `num_players` 24 in every run), so they play 18 voters and the line is 6 in 24 (0.25). 0.207 is the line of the
  six-copy beat-23 lesson of experiments 1 to 4 (23 opponents plus 6 copies), carried onto the tournament by hand.
  Consequences, from the committed `cells_*.csv`: 185 of 188 teams are under the corrected line (the three at
  0.28 each have p 0.31); the batch64 teams' pooled 75 of 300 is exactly the line rather than "the first at or
  above it, p 0.04"; experiment 5 has one non-significant team above the line, not two. No population rate, solo
  result, promotion, criterion or retention number changes. Found in the experiment-7 design review
  (RESEARCH_DECISIONS.md 2026-12-07 late; TD-071); approved 2026-12-11; the dated erratum note sits at the top of each
  corrected page and the full record is `docs/results/ERRATUM_2026-12.md`. In the same change F-018, F-047 and F-060
  take the run-level regrades of `docs/research/program/analyses/RETRO_RUN_LEVEL_TESTS.md` (TD-036): the pooled
  game-level p-values stay beside their run-level figures, "after Bonferroni" and "mask-on p 0.0004 against chance"
  are qualified, and no grade moves to contradicted.

### Measured
- Integration gates on the `release-0.12.2` worktree, niced beside the running experiment 6A: `ruff format --check .`
  and `ruff check .` clean; `MPLBACKEND=Agg python3 -m pytest tests -q`, 264 passed, 1 skipped (the full golden
  subset), 439 s; `HG_GOLDEN_FULL=1 python3 -m pytest tests/test_golden.py -q`, 6 passed, 176 s, with
  `tests/golden/baseline.json` byte-identical to 0.12.1 (not recaptured) and the three frozen experiment-6 manifests
  unchanged. The speed lane's in-process single-game timing is under Changed.
- Profiler before-and-after (`experiments/profile_training.py --games 16 64 --workers 6 --reps 3 --iterations 3`,
  2026-12-08 22:10, the machine idle between 6A and 6B, 0.12.1 main tree then this branch back to back): warm
  iteration medians 16 games 1.59 s (1.38 to 2.06) to 1.21 s (1.15 to 1.36), 1.31x; 64 games 4.41 s (4.03 to 4.54)
  to 3.53 s (3.41 to 3.96), 1.25x; rollout 3.64 to 2.88 s and validation 0.448 to 0.356 s at 64 games; update
  unchanged within its spread; peak RSS 225 to 230 MB; no stall in six reps. Against the plan's estimate of 1.2 to
  1.3x per full-field iteration (MAINT_0122_PLAN.md 4.3). The pilot-style 300-iteration reproduction of
  `batch64_s16` through this tree (the pilot control's command, 150 + 150 iterations at 64 games, seed 16, run at
  22:20 on the idle machine) reproduced the archived learning rows exactly: 300 rows, 25 keys, zero mismatches,
  NaN-aware. With the byte-identical goldens this discharges the version-mixing rule of MAINT_0122_PLAN.md section 6;
  whether a stage runs on this tree is the owner's decision.

## 0.12.1 - 2026-12-07 (reliability: stall detection, parent-death handling, atomic artefacts and resume, wider goldens, the experiment orchestrator)

A reliability release: four lanes, each reviewed independently and two of them through a second and third round
before passing. Nothing here changes a seeded outcome; the golden baseline below, now wider, is the proof.

### Added
- `experiments/cleanup_workers.py`: terminates worker processes a dead launcher left behind, by the pids `run_jobs`
  recorded in `results/.workers/<parent pid>.json` (parent pid dead, worker pid alive, its command line still says
  `multiprocessing`) and nothing else; killing by name (`pkill`, `killall`) is forbidden and documented. Also
  removes the empty `results/diagnostics/worker_<pid>.txt` a worker that exited through the parent-death watcher
  leaves behind, for the pids in the stale entry it deletes (a file holding a stall traceback is kept).
- `run_jobs(..., stall_seconds=STALL_SECONDS)` in `hunger_games/training/common.py`: a batch where no job finishes
  for `stall_seconds` (600 s by default) writes `results/diagnostics/stall_<timestamp>.txt` naming the stuck job
  indices, the worker pids and every worker's Python traceback, terminates the workers and retries the whole batch
  once on a fresh pool; a second stall raises `StalledBatchError` (aliased `StalledBatch`) naming the report;
  `None` disables the check. Asked for because of one unexplained stall in the 0.12.0 benchmark.
- Worker diagnostics: every pool worker registers `faulthandler` on `SIGUSR1`, writing to
  `results/diagnostics/worker_<pid>.txt` (a traceback even from inside C code); the launcher registers `SIGUSR1` to
  stderr. `kill -USR1 <pid>` shows where a stuck process is.
- Parent-death handling: every pool worker runs a daemon thread that checks its parent every half second and exits
  when the parent is gone, so a launcher killed by SIGTERM or SIGKILL leaves no orphaned workers. The parent's pid
  is passed in explicitly, because a worker still importing when the launcher dies has already been reparented.
- Worker registry: `results/.workers/<parent pid>.json` lists every pool's live worker pids, rewritten when the set
  changes and removed on a clean shutdown.
- `hunger_games/research/artifacts.py`: `atomic_write_text`, `atomic_write_bytes` and `atomic_to_csv` write to a
  temporary file in the same folder and rename it over the target, so a kill mid-write leaves the old file or
  none, never a truncated one; `write_complete_marker` writes `complete.json` last, with the commit, the finish
  time and the size and SHA-256 of every record file; `read_complete_marker`, `is_complete` and `sha256_of` read it
  back. Asked for because a comparison killed mid-write once left files that parsed as nothing and nothing in the
  folder said the run had not finished.
- `experiments/check_runs.py`: classifies every run folder under `results/` as complete (marker and sizes agree),
  incomplete (no marker: which record files exist, how many `runs/` variant folders are complete) or corrupt (a
  size differs from the marker, or a JSON file does not parse). `--legacy` judges pre-0.12.1 folders by
  `results.csv`, `summary.json` and a `learning.json` per variant; `--strict` exits 1 on any problem. On the
  project's own `results/` (171 folders): 0 complete and 171 incomplete by the marker (every folder predates it),
  161 complete and 10 incomplete with `--legacy`, 0 corrupt either way; all 75 experiment-5 and 5b cells are
  complete by the legacy rule.
- `experiments/run_comparison.py --resume <run folder>`: rebuilds the run from the same flags (refused, naming the
  differing dotted keys, when any setting differs from the folder's `config.json`); every variant whose `runs/`
  folder is complete loads from `champion.json`, `learning.json` and a new `verdict.json` instead of retraining;
  the missing variants train; the tournaments and the report cover every variant; a complete folder is left alone.
- Experiment manifests and an orchestrator. `hunger_games/research/manifest.py` reads a YAML manifest (shared
  `base` flags, control and treatment groups that inherit and override them, groups x seeds or explicit cells,
  `depends_on`, a budget with `max_hours`, `max_concurrent`, `max_hours_per_cell` and `min_free_gb`, a retry
  policy, analysis hooks, registration metadata), validates it (unknown keys, missing seeds, cycles, duplicate
  names, a cell name that is another's plus `_...`, a setting the methods lack) and expands it into the exact
  `run_comparison.py` command per cell. `experiments/orchestrate.py <manifest>` dry-runs with cost estimates and
  refuses above the budget; otherwise it runs the queue: each cell a subprocess in its own process group with its
  log in `results/<cell>.log`, a watchdog terminating only that group past `max_hours_per_cell`, every exit
  classified (completed, failed, refused, stalled, interrupted, blocked), a failed or stalled cell retried once
  when allowed, the queue stopped on a disk refusal, and Ctrl-C or SIGTERM terminating the running cells and
  writing the ledger before exit; a rerun resumes from the ledger and the folders. The ledger
  `results/<manifest>.ledger.json` records per cell the command, the merged configuration, the seed, the commit
  and dirty flag, the hardware, the times, the exit code, the classification, the attempts (with per-attempt
  pids), the output folder and its checksums and the log path. `--status` prints a markdown progress report, also
  written to `results/<manifest>.status.md`. A confirmatory manifest is frozen: a changed sha256 since its ledger
  is refused. A pidfile lock (an atomic create; a dead or garbled pid treated as stale) keeps two orchestrators off
  one manifest. Asked for because the research program's launchers record no provenance, cannot stop a hung cell
  and report progress only as `ls results/`.
- `experiments/manifests/experiment5b.yaml` (experiment 5b's nineteen cells, proven equal to the launcher's
  commands modulo flag order) and `experiments/manifests/exp6_pilot.yaml` (the experiment-6 pilot; its final shape
  is under Integration notes below).
- `tests/test_orchestrator.py` (ten tests, under ten seconds): loader expansion and refusals, the 5b equivalence,
  the pilot's dry run and budget refusal, a fake-runner queue exercising completed, failed-then-retried,
  stalled-and-terminated, resume, a results path with a space in it (this repository's own), the lock and the
  frozen confirmatory manifest.
- `tests/test_artifacts.py` (5 tests): a failing rename leaves the old file intact with no temporary behind; the
  marker lists every file with the right hash; `is_complete` flips when a file is truncated; a killed two-variant
  comparison resumes with both variants present, the untouched variant's files byte-identical, and the folder
  complete; a champion saved by `save_run` and read back plays a seeded game action for action as the trainer's
  own spec.
- The golden baseline covers the rest of the curriculum: `tests/golden/baseline.json` gains the lessons
  `survive the rules`, `hunt 1 aggressive`, `beat 3`, `beat 11` and `generalise`, and the fine curriculum's
  `hydrate`, `feed` and `recover`, each with the field alone and the unmasked champion at seeds 16 and 42 (32
  games; 149 in all). Asked for because the 0.12.0 validation report listed those lessons as uncovered.
- Trainer records in the baseline beyond PPO: the genetic trainer (population 8, two generations) against the
  voting brain and in its self-play mode, on one and two workers; NEAT (population 8, two generations) likewise,
  plus the champion's node and connection counts; imitation (two teacher games, one epoch); PPO one epoch on six
  workers and three epochs on a four-worker pool (pool reuse across epochs with the policy changing between
  batches); and a checkpoint round trip (a PPO run saved with `save_run`, its `champion.json` read back through
  the loader `tournament_from_champions.py` uses, and a seeded game replayed by the live and the restored
  champion, whose action sequences must match). Every trainer is watched through the `run_jobs` name its module
  imports, so no trainer loop is copied.
- `HG_GOLDEN_NETWORK_TOLERANT=1`: the network section's clear floats compare within a relative 1e-9 while the
  simulation section and every hash stay exact, for a future machine with a different BLAS. The default is strict.

### Changed
- `run_jobs`'s parallel path submits one future per job and waits with `concurrent.futures.wait(FIRST_COMPLETED)`
  instead of `pool.map`; results stay in job order and progress counts jobs as they finish (cost unchanged in
  practice, 0.5 to 0.7 ms before a call, 0.6 to 0.9 ms after, for six trivial jobs on six workers). An ordinary
  exception in a job now cancels the batch's queued futures before propagating, so the jobs behind it do not run
  on. Pool creation and discard hold a module lock, so two threads asking for the same worker count share one
  pool. `shutdown_pools(wait_seconds=10)` cancels queued jobs, waits at most `wait_seconds` for running ones, then
  terminates the rest; it is registered through `threading._register_atexit` rather than `atexit.register`,
  because CPython runs the threading hooks first and `concurrent.futures`' own exit hook otherwise joins a hung
  job before `shutdown_pools` gets a turn (measured: a launcher with two 30 s jobs exited in 32 s under
  `atexit.register`, 11 s under `threading._register_atexit`). A private API, explained in a comment; the public
  fallback is `atexit.register` plus an explicit `shutdown_pools()` call in every launcher's `finally`.
- `save_run` writes every record atomically, accepts `extra` text files (the comparison's `verdict.json`) and ends
  each run folder with `complete.json`; `MethodComparison.write` does the same for the run folder after
  `report.md`. A run ended by `stop()` writes its files but no marker. `run_experiment5.sh` and
  `run_experiment5b.sh`'s `saved` guard takes a cell as finished when its folder has `complete.json` or, for a
  pre-0.12.1 folder, `results.csv`.
- `tests/golden/baseline.json` is split into a `simulation` section (games nobody learns in: exact on every
  platform) and a `network` section (the learner rows and every trainer record: exact on the capture machine),
  with the header recording the platform, Python and numpy versions and listing every stored record. Recaptured
  on `15deb68` in 78.5 s; all 120 entries of the 0.12.0 file (117 games, three PPO records) are byte-identical in
  the new one, checked entry by entry. `tests/test_golden.py`'s subset now replays 40 games, PPO on one and two
  workers, a genetic run, an imitation epoch and the checkpoint round trip (39 s); the full gate
  (`HG_GOLDEN_FULL=1`) replays everything and checks the four- and six-worker PPO records and the two-worker
  genetic records against their one-worker references (109 s).

### Fixed
Defects a reviewer found and the lane corrected before this release shipped; none reached a tagged version.
- `run_jobs` raised an uncaught `BrokenProcessPool` with no retry when a worker died while idle between batches,
  because the pool lookup and the submit calls sat outside the retry's `try`; they now sit inside it, so the
  broken pool is discarded and the batch retried on a fresh one, as every other worker death already was.
- `_record_workers` iterated the pool table and wrote the module's recorded-pid set without the module lock, racing
  another thread's `_discard`; it now runs under the lock. `_discard` popped the pool table by worker count, not
  by identity, so one thread's retry could be shut down by another thread's cleanup of a pool that thread had
  already replaced; `_discard` now takes the pool it is discarding and removes the table entry only while that
  pool is still the one there.
- The parent's `faulthandler` registration at import could fail where stderr has no file descriptor; `_stall_report`
  could raise `ProcessLookupError` on a worker that died between its liveness check and the `SIGUSR1` signal. Both
  are now guarded.
- `experiments/orchestrate.py`'s `find_folder` matched any folder whose name merely started with `<cell>_`, so a
  cell named `a` could claim a folder belonging to a cell named `a_b`; the stamp suffix is now anchored to the
  whole remainder, and the loader refuses a manifest where one cell's name is another's plus `_...`.
  `record()`/`launch()` left a rerun's ledger entry with its original `config` and `args` even after the manifest
  changed; both now refresh on every launch. A negative or zero `--max-concurrent` is now refused instead of
  hanging or silently falling back to the manifest's value. The lock moved from a stale-then-overwrite scheme to
  an atomic `O_CREAT | O_EXCL` create. Hook command templates are now shell-quoted before substitution, because
  this repository's own path contains a space and an unquoted `{run}` split into two words, silently failing every
  `after_cell` hook on this machine. `after_manifest` hooks now run only once, in the first invocation where every
  cell is complete, instead of on every later invocation of an already-finished manifest.

### Measured
The golden baseline after the recapture: 528 KB (was 293 KB), 149 games (44 simulation rows, 105 network game
rows) and 12 trainer records (5 PPO, 4 genetic, 1 NEAT, 1 imitation, 1 checkpoint), captured in 78.5 s on the
capture machine. A diff against the 0.12.0 baseline found 0 missing entries, 0 differing fields and 0 entries not
byte-identical across all 120 of the old file's. The smoke test passed in 39.4 s (budget 90 s) and the full gate
in 108.6 s (budget 4 minutes). What the goldens still do not cover: REINFORCE's own update (only PPO's is
exercised); any trainer with a `Curriculum` attached (promotions, confirmation batches, the retention panel, the
growing interface, NEAT's cascade); the `generalise` lesson's per-game variants chosen inside a trainer; more than
one learner per game; scenarios, the cornucopia and ring layouts; block-brain presets other than coward; champions
with input masks beyond the masked survive lesson; the research tooling that reads a run folder (comparison,
sweeps, the tournament beyond its champion loader); and any platform other than the capture machine (tolerant
mode relaxes clear floats only, not the hashes that cover arrays and genomes).

The stall investigation (one unexplained 0.12.0 benchmark stall) ran 27 invocations across two sessions and did
not reproduce it: 12 invocations of the profiler's 16-games-by-6-workers cell against the 0.12.0 tree under a
`faulthandler` watchdog with no added load (13 to 15 s each, clean); 15 more from this release's tree with
`stall_seconds` forced to 120 s under two busy-loop processes competing for CPU (22 to 76 s each, slower only
because of the added load; zero stall reports, zero leftover registry files). Stall detection and its diagnostics
file stand in for a reproduction: `kill -USR1 <launcher pid>` gives the parent's own Python traceback if a
parent-side stall (the kind this one showed, stuck inside `numpy.random.Generator.choice`) recurs. The cost of the
new wait loop: 20 `run_jobs` calls of 6 trivial jobs on a warm six-worker pool rose from an 8 ms median to 11 to 13
ms, about 0.25 ms more per batch, against the roughly 1.9 s pool start that the persistent pool already avoids
paying twice a call.

Independent validation of the merged tree, 2026-12-07: `ruff format --check .` and `ruff check .` clean (118
files); `MPLBACKEND=Agg python -m pytest tests -q`, 252 passed, 1 skipped (the full golden gate,
`HG_GOLDEN_FULL=1` not set), 9 warnings, 202.1 s; the docs-parity script (every source file under `hunger_games/`,
`tests/` and `experiments/` has a page; every `docs/README.md` index link resolves) reports nothing missing and no
broken links.

### Accepted findings
Reviewers accepted these without a further code change, with the reason recorded here. Golden baseline: the smoke
list (`SMOKE_RECORDS`) is not itself asserted against the stored header, only checked as a subset of the network
records (a drift would be caught only by the subset test using the list directly); the eight new `# noqa: E402`
lines in `capture_golden.py` follow the file's existing post-`sys.path`-insert import pattern; job results are
dispatched by tuple shape rather than by name, which raises on anything unrecognised and was checked against every
shape the file stores; the smoke and full-gate timings had less headroom on a loaded review machine (61 s and 178
s against 90 s and 4 min budgets) without failing either. Atomic artefacts and resume: the command-line glue for
`--resume` (argparse, the refusal message, the "nothing to do" early return) is exercised by hand but not by a
test, which drives `MethodComparison.run(resume_from=...)` directly instead; `atomic_write_bytes` leaves every
record file owner-only readable (`0o600` from `tempfile.mkstemp`) rather than the umask's usual `0o644`, harmless
on a one-user machine; a resumed run's per-variant dictionaries come out in the restored-then-retrained order
rather than the manifest's, so `summary.json` and plot legends are not byte-comparable to a fresh run though their
content is identical; `check_runs.py`'s incomplete detail gives a count of complete variants rather than their
names; a mistyped `--resume` path or a hand-edited `complete.json` missing a size key raises a raw traceback
instead of a clear message; `render_champions.py` and `tournament_from_champions.py` keep their own copy of the
champion loader rather than importing the package's new one. Orchestrator: a hook template that already quotes
its own placeholder (`echo "{run}"`) would now receive a doubly-quoted, non-existent path, undetectable at load
time since neither shipped manifest does this; the cell log's classification reads the whole file's tail, so a
rerun after a disk refusal can misclassify a short second attempt by the first attempt's leftover text; the lock's
stale-pid takeover has the usual pidfile race (two simultaneous starts on one machine, a theoretical window); the
`# noqa: E402` pair in `tests/test_orchestrator.py` follows twelve existing test files' identical pattern for
importing a script after a `sys.path` insert. Worker pool: a stall or death in one thread can cancel another
thread's queued futures on a shared pool (`CancelledError`, no retry), left as agreed across three review rounds
since the identity fix on `_discard` narrows the window; `shutdown_pools`'s bound is per pool, so a process
holding two pool sizes (the dashboard) can take up to twice `wait_seconds` to exit; `threading._register_atexit`
is undocumented and could be removed by a future CPython, a trade-off explained in a comment; a worker that exits
through the parent-death watcher skips `atexit` and leaves an empty trace file that only the cleanup script
removes; `docs/training/common.md`'s dependency line was missing `io`.

### Integration notes
`experiments/manifests/exp6_pilot.yaml` was rewritten to the reviewed design
(`docs/research/program/designs/EXP6_DESIGN.md`, section 5): four arms, control, `klmonitor` (`target_kl=10.0`),
`cosine` (`lr_min=1e-4`, `lr_horizon=300`) and `lesson` (`lr_lesson_decay=0.005`), 150 iterations then up to 150
more, a 30-game solo tournament with the population tournament off, 0.40 machine-hours estimated per arm (1.6 h in
all, inside the two-hour pilot authorisation). `tests/test_orchestrator.py`'s pilot dry-run test and
`docs/tests/test_orchestrator.md` were updated to the same arms and cost arithmetic.

## 0.12.0 - 2026-12-06 (faster training: one worker pool, an exact faster arena, PPO levers off by default, the golden baseline and the profiler)

A speed release. Every seeded game and every PPO update produces the same
bytes as 0.11.1; the golden baseline below is the proof, and it is why runs
made from 0.12.0 on can be laid beside the archived experiment 5 and 5b
runs game for game. Four pieces of work landed together, each reviewed on
its own and then validated once more on the merged tree.

### Added
- The golden baseline: `experiments/capture_golden.py` and
  `tests/golden/baseline.json`. 117 seeded games across eleven
  configurations (the default field, the combat curriculum's survive, hunt 1
  passive, beat 1, beat 7 and beat 23 lessons, the masked survive lesson, a
  60 by 60 arena, the round arena, chaos 0, a block-brain coward field),
  each with the field alone, a seeded random policy and two champions copied
  from experiment 5's `batch64_s21` and `legal_on_s19` runs, fingerprinted by
  SHA-256: the terrain, the water and grass distance and direction fields,
  every tribute's perception every tick, the learner's states, actions,
  rewards and action masks, and in clear the eliminations, winner, ticks and
  placings. Three PPO runs are fingerprinted too (one epoch on one worker,
  the same on four workers, two epochs): every collected episode, the
  epoch's numbers and the policy after the update. `--check` recaptures and
  prints every differing field. The file is 293 KB (cap 2 MB); two
  independent captures of the same code agree on every field. Recapture
  note: the lane worktrees had branched from 15a25df and the first capture
  recorded that commit; the shipped file was captured on c640ef0, the 0.11.1
  tree 0.12.0 is built on, at integration, and its header says so.
- `tests/test_golden.py`: replays a 24-game subset and one PPO epoch on one
  and two workers on every test run (about 40 s) and asserts every
  fingerprint equal, naming the field, the game's configuration, learner and
  seed and both values on a mismatch. `HG_GOLDEN_FULL=1` runs the full
  matrix and the four-worker and two-epoch PPO records (62 to 145 s
  depending on load), the release gate every optimisation must pass. The
  research guide gains an "Experiment compatibility" section
  (`docs/research/README.md`) saying what the goldens do and do not
  guarantee.
- `tests/test_arena_equivalence.py` and `tests/golden_arena/reference.json`
  (98 KB, captured from the untouched code): the original `_distance_field`,
  `terrain_at`, `downhill_direction`, `_scan_resources` and `urgency` kept as
  reference implementations; the new distance fields compared with them on
  40 stored grids (sizes 20 to 160, void 0 to 0.6, no-target and all-void
  cases) and 200 fresh random grids, direction ties included; every lookup
  checked on every cell and off-grid; a painted cell through `set_terrain`
  seen by every lookup; and for seeds 16, 19 and 42 the per-tick hash of
  every tribute's perception for 200 ticks, every action, every elimination
  and the winner compared with the stored values. Running the file as a
  script regenerates the JSON, only for an intended change to the simulation.
- `tests/test_worker_pool.py` (8 tests, about 10 s): results keep job order
  when later jobs finish first, with progress 1..n in both paths; a real
  `play_rl_episode` batch is bit-identical for 1, 2 and 4 workers; one pool
  object is reused across calls and a second worker count gets its own; 200
  batches keep one pool and the same two worker processes; a job that calls
  `os._exit(1)` runs exactly twice and then raises `BrokenProcessPool` with
  no partial results; a `ValueError` in a job propagates on the first call;
  a policy change between batches changes the second batch's actions;
  `shutdown_pools()` twice is harmless and a later call recreates a pool.
- PPO target-KL early stopping: `PPOConfig.target_kl` (default `None`, off).
  After each update pass the drift from the policy that collected the batch
  is estimated over the whole batch with the k3 estimator of Schulman's
  "Approximating KL Divergence" (mean of ratio - 1 - log ratio) and the
  remaining passes are skipped once it exceeds the target. Every PPO epoch
  logs `extra_kl`, `extra_update_epochs` and `extra_early_stopped` in
  `learning.json`. A learning-efficiency lever for experiment 6, not a
  speed-up: the profiler charges the update 0.3 percent of a sixteen-game
  iteration.
- Learning-rate schedules on `RLConfig` (PPO inherits): `lr_schedule`
  (`constant` | `linear` | `cosine` | `lesson`, validated at construction),
  `lr_min`, `lr_horizon` (None means `epochs`) and `lr_lesson_decay` (the
  lesson schedule restarts at every curriculum promotion).
  `scheduled_learning_rate` is a pure function of (epoch, promotion epoch,
  config), so there is no scheduler state to checkpoint; the rate used is
  logged as `extra_learning_rate`, and the value optimiser scales by the
  same factor. All off by default.
- `tests/test_ppo_options.py` (7 tests): a 0.5 step size on a 1e-6 target
  stops after one pass and logs the three fields; a target of 10 runs all
  four passes; the three schedule formulas at several epochs, the horizon
  default and clamp, a promotion resetting the lesson clock, both optimisers
  halved at the midpoint of a linear run, a misspelt name raising
  `ValueError`; and three SHA-256 genome fingerprints taken on the untouched
  code (PPO `_update` on a fixed batch, one REINFORCE epoch, one PPO epoch)
  that must reproduce, which pins the defaults to 0.11.1 behaviour.
- `experiments/profile_training.py`, the benchmark instrument: per cell of
  games x workers, per rep and iteration, the rollout, validation, update and
  total seconds, games and environment steps per second (counted exactly as
  ticks x alive tributes through a `Game.step` wrapper that reaches the
  worker processes), the parent's peak RSS, CPU utilisation, pool start-up
  time and the machine; `profile.csv` and `profile.md` with medians and
  min-max, cold and warm apart; `--breakdown` for an in-process cProfile
  split; `--quick` for a smoke run. It runs on the pre-release code too,
  which is how the table below was made. `tests/test_profile_training.py`
  runs `--quick` as a subprocess and checks both files, the 21 columns and
  the 60 s bound.
- Experiment 5b written up: `docs/results/bar_ablation` and
  `docs/results/batch64`, a four-seed section on `docs/results/legal_mask`, a
  fifth-seed section on `docs/results/frontier`, section 6 of the fifth paper,
  index and tag rows, three README claim rows. Findings: the beat-1 bar above
  0.60 never opened (three byte-identical runs) and below it leaked luck;
  cold PPO at 64 games per update won 37 of 300 at four seeds with two
  criterion passes and six-copy teams at 0.25, the project's best cold
  result; the legality mask's 11-against-2 became 26 against 16 of 300
  (p 0.149); warm PPO without the placement bonus held at a fifth seed and
  cold PPO without the injury penalty dropped out.

### Changed
- Every batch of games (the trainers' rollouts, validation and confirmation
  games, the runner, the retention panel, the comparison's tournament and
  the two replay scripts, 14 call sites) is played through one persistent
  worker pool per process, `run_jobs` in `hunger_games/training/common.py`,
  instead of a fresh `ProcessPoolExecutor` per call. Before, a fresh
  six-worker pool cost 0.7 to 1.4 s on macOS because every worker re-imports
  the package, and a training iteration paid it twice (rollout and
  validation); a call on the persistent pool costs about 4 ms. One pool per
  worker count, created on first use, kept until exit (`atexit`) or
  `shutdown_pools()`, which a long script can call to release the workers
  early. Results stay in job order and progress callbacks fire per result as
  before; the sequential path for one worker, or one job, is unchanged. A
  worker's memory does not grow: over 800 batches a worker's RSS went from
  113 MB to 109 MB and the parent settled at 53 MB.
- Failure rules of `run_jobs`: a dead worker (`BrokenProcessPool`) discards
  the pool and retries the whole batch exactly once on a fresh pool, so
  nothing is duplicated or dropped; a second death raises
  `BrokenProcessPool` naming the batch size; an ordinary exception inside a
  job propagates unchanged with no retry. No timeouts, no retry loops. The
  genetic trainer's `absorb` stays out of the progress callback so a retry
  can never double-count fitness.
- `hunger_games/runner.py` gets a top-level `_run_game_job` so the runner's
  games go through the same pool; it imports `run_jobs` inside `run()`
  because a top-level import closes the package's import cycle.
- `Arena` builds boolean `walkable`, `water` and `land` grids and plain-list
  copies once in the new `set_terrain`, the single place terrain may change
  after construction; `is_walkable`, `is_water`, `is_land`, `terrain_at`,
  `height_at`, `hunt_difficulty_at`, `move_success_at` and
  `downhill_direction` read them instead of constructing a `TerrainType` per
  call. A cProfile of 12 games had put a fifth of a game in
  `Arena.__init__`, almost all of it 2.0 million enum-building `is_walkable`
  calls from the two distance-field searches. The public API is unchanged:
  `terrain_at` still returns the enum member, off-grid is still `VOID`.
  `set_terrain` does not recompute heights (it never did).
- `Arena._distance_field` is a numpy layered breadth-first search over a
  padded flat array that carries each candidate's parent-position-and-step
  key, so direction ties resolve exactly as the original deque search did.
  At the default size 120 the field takes 1.6 ms instead of 31.7 ms (medians
  of 7; 1.85 to 0.23 ms at size 30, 60.7 to 2.66 ms at size 160); the table
  is in `docs/arena.md`.
- `Player._scan_resources` compares the handful of visible supplies in plain
  Python (first strict minimum, as `np.argmin` returned); `perceive` computes
  the centre direction once. `VotingBrain.gene` reads a dictionary rebuilt by
  `__init__` and `set_genome` (`set_genome` is the supported way to change
  genes; writing `brain.genes[i]` directly is not seen); `urgency` clamps
  with `min`/`max` instead of `np.clip`; `Ballot.winner` builds no array on
  the chaos-0 path. The chaos path's `rng.choice` call and its inputs are
  untouched. No simulation value changed anywhere; `tests/test_golden.py`
  and `tests/test_arena_equivalence.py` check that.
- `ReinforceTrainer` keeps `_promotion_epoch` and `update_extras`;
  `step_epoch` merges the latter into the iteration record, so every PPO and
  REINFORCE `learning.json` row carries `extra_learning_rate`, and PPO rows
  `extra_kl` (NaN when `target_kl` is off, as `morph_kl` already does),
  `extra_update_epochs` and `extra_early_stopped`. With the defaults no
  optimiser is reassigned and no extra arithmetic runs.
- Version 0.12.0 in `pyproject.toml`.

### Fixed
- Integration: a `# noqa: N801` added by the PPO lane to
  `tests/test_ppo_options.py` was removed by renaming the nested fake class
  to `FakeStage` (the project's rule: fix the code, do not silence the rule);
  the comment on the profiler's pool start-up timer, written before
  `run_jobs` existed, now describes the call it makes.
- `docs/training/ppo.md`, `docs/training/reinforce.md` and
  `docs/experiments/profile_training.md` stated the update's share of an
  iteration as "about 3 percent" or "0.1 percent" from a one-rep run; they
  now quote the release benchmark's breakdown (0.3 percent) and say where it
  was measured.

### Measured
The two trees, 0.11.1 (c640ef0) and this release, were profiled with
`experiments/profile_training.py` one after the other, never together, on
the author's Apple M1 laptop (8 cores, 16 GB, macOS 14, Python 3.11.4,
numpy 1.26.4), `MPLBACKEND=Agg`. One cell is games per epoch x worker
processes, PPO with seed 16 on the default arena and 6 greedy validation
games per iteration; each cell ran 3 fresh trainers x 3 iterations, the
first iteration cold and the other two warm, so a table entry is the median
over 6 warm iterations with its min-max in brackets. Two complete passes
were made; pass 2 is tabulated because its two trees saw the same
background load (a macOS photo-analysis daemon at half a core to one core),
and pass 1 agrees with it within 5 percent in 30 of 32 cells per tree.
Seconds per training iteration, warm:

| Games | Workers | 0.11.1 | 0.12.0 | Speedup |
| --- | --- | --- | --- | --- |
| 16 | 1 | 7.77 [7.63-8.17] | 5.00 [4.72-5.62] | 1.55x |
| 16 | 6 | 5.16 [4.89-5.73] | 1.65 [1.45-2.01] | 3.13x |
| 64 | 1 | 25.9 [25.2-26.3] | 15.9 [15.3-16.5] | 1.63x |
| 64 | 6 | 9.26 [9.05-9.88] | 4.41 [4.34-4.68] | 2.10x |
| 128 | 1 | 48.2 [47.3-49.8] | 29.8 [29.5-30.4] | 1.62x |
| 128 | 6 | 15.2 [14.6-21.3] | 8.05 [7.80-8.25] | 1.89x |

Across the full 16-cell grid the speedup is 1.55 to 1.63x at one worker and
1.89 to 3.13x at six. Fitting total = a + b x games to the warm medians
(R^2 at least 0.997 everywhere) separates the two effects: the fixed cost
per iteration, where the two pool spawns lived, fell from 2.19 to 1.51 s at
one worker, 2.87 to 0.81 s at two, 3.05 to 0.63 s at four and 3.65 to 0.66
s at six (the pool work); the cost per game fell from 0.361 to 0.222 s at
one worker (39 percent less) and from 0.0897 to 0.0577 s at six (36 percent
less; the arena, perception and voting work). The cProfile breakdown of one
16-game one-worker iteration: arena construction 22.8 percent of the
profiled time before and 2.2 percent after (16.7x less time), perception
29.1 to 34.4 percent (1.37x faster in seconds), opponent decisions 29.5 to
43.3 percent (1.10x), the rest of the simulation 11.5 to 16.9 percent
(1.10x), learner inference and the update under 1 percent in both;
profiled total 19.8 to 12.3 s. The parent's peak RSS is 180 to 265 MB
against 185 to 247 MB before (ratio 0.95 to 1.21, higher with more workers
because the pools stay open). Not explained: in one of eleven invocations
of the 0.12.0 tree, the first 16 games x 6 workers cell did not finish in
11.8 minutes, with the workers idle after 8 minutes and the parent busy
inside `numpy.random.Generator.choice`; the same cell and the same grid
prefix then ran clean, and none of the ten later invocations stalled. The
benchmark's own advice is to run long profiles under a stall watchdog until
it is understood. Not measured: training quality (the goldens cover the
games and the PPO update) and anything but PPO on the default arena.

Independent validation of the merged tree, 2026-12-06: the full golden gate
(4 passed, 61.7 s) and `capture_golden.py --check` (0 differing fields in
117 games and 3 PPO records); 16 batches of 8 `play_rl_episode` jobs across
1, 2, 4 and 6 workers, pool reuse, `shutdown_pools()` and a second genome,
0 differences from the one-worker reference; the new distance fields
against the reference on 315 grids (1x1 to 45x45, strips, sealed islands),
0 differences; every config class's fields and defaults dumped on both
trees, the only diff the five new fields; experiment 5's analysis scripts
re-run on a copy of a finished run folder with identical output shapes; the
163 `results.csv` files untouched. Full suite 225 passed, 1 skipped (the
full golden gate), 143 s.

### Accepted findings
Reviewers accepted these without a code change, with the reason recorded
here. Worker pool: the pool table has no lock, so the dashboard's training
and sweep threads starting at the same instant before any pool exists could
create two pools and leak one (a wasted process, never a wrong result; a
four-line lock is the follow-up); the `atexit` shutdown waits for a job in
flight, so after a Ctrl-C the process exits when the current game ends, 9
to 11 s in the reviewer's scripts, as the old `with` blocks already did; the
genetic trainer's progress counter can read N of N a few microseconds
before the fitness totals are final (no consumer reads trainer state in the
callback). Arena and brains: `brain.genes[i] = v` is not seen by the
instincts (no writer exists; documented); `set_terrain` leaves heights
alone (pre-existing semantics); off-grid `terrain_code_at` returns the
literal 0, which is `TerrainType.VOID`; the `min`/`max` clamp and the
chaos-0 argmax differ from numpy only on NaN input, unreachable with finite
bars; the test's reference BFS inlines `is_walkable`, and the reviewer's own
capture on the untouched tree matched the stored JSON. Goldens: `--check`
on its own does not report a game or PPO record missing from one side (the
pytest gate asserts the exact row set first); the header's smoke list and
the two-epoch change are not asserted; the masked survive stage is the
coarse curriculum's because the fine curriculum has no survive stage.
Profiler and PPO options: `write_report` raises `IndexError` on `--reps 0`;
`games_per_s` counts validation games; `pool_init_s` is outside `total_s`;
`cpu_util` reads only the parent once the pool persists (so it is not
comparable between the two trees, and the benchmark does not use it).
Validation added, all low: `experiments/tournament_from_champions.py`
writes a `results.csv` whose columns differ from a live comparison's
(pre-existing since 0.10.x, not a 0.12.0 change); the goldens do not cover
genetic, NEAT, imitation or self-play training, five combat lessons, the
fine curriculum or six workers (the worker-pool tests and the validator's
own 6-worker batches cover the pool; the trainers rest on the jobs being
pure functions of their tuples and on the suite); after an ordinary
exception in a job on the parallel path the remaining submitted jobs keep
running and the next batch queues behind them (latency only); `extra_kl`
is written as the non-standard JSON token `NaN`, which the project's own
readers accept, as `morph_kl` already relies on.

## 0.11.1 - 2026-11-05 (the default margin is 0.03; experiment 5b's launcher)

### Changed
- The default effect-size margin is 0.03 (`CurriculumConfig.margin`,
  `ComparisonConfig.margin`, `--margin`; 0 restores the 0.10.3 rule). The
  user's decision of 2026-11-05 after the power table: the null rate for one
  learner among 23 becomes 0.072, so the criterion needs 7 of 30 window games
  then 10 of 60 fresh ones, a learner whose true rate is 0.20 passes a
  60-game batch with power 0.79, and a learner that merely drifted from 4.2
  to 6 percent does not graduate on luck; 0.05 would have needed about 100
  games for the same power and 0.08 only recognises a 0.30 learner. A
  curriculum gate certifies "learned something"; the final tournament
  certifies "clearly strong". `tests/test_criterion.py` checks the default
  and the tests that state the 0.10.3 numbers now set the margin to 0.

### Added
- `experiments/run_experiment5b.sh`, experiment 5b on the 0.11 rules: the
  beat-1 bar ablation (0.55 to 0.80, cold PPO, seed 16), cold PPO at 64 games
  per update at four seeds, the legality pair at four seeds, and a fifth seed
  (22) for the no-placement and no-damage frontier cells; nineteen cells
  behind the `saved` guard, about three days. The follow-ups the fifth paper
  named before experiment 6.

## 0.11.0 - 2026-11-05 (the criterion that luck cannot pass, in code: a margin, alpha spending, rotating validation seeds, the teacher's genes; experiment 5 written up; the dashboard's design pass)

### Changed
- The 0.11.0 rules of the win criterion, from the fifth paper's next steps
  (`docs/results/frontier/paper.md`, section 5). Alpha spending
  (`CurriculumConfig.spend_alpha`, `ComparisonConfig.spend_alpha`, on;
  `--no-spend-alpha` restores 0.10.3): the k-th confirmation attempt since a
  lesson was entered, or since the run started for the criterion, is judged at
  alpha / (k (k + 1)), so any number of retries together stays under alpha;
  one learner among 23 needs 8 of 60 on its first batch and 9 on its second.
  Every confirmation record (`last_confirmation`, `criterion_confirmation`,
  the learning rows) carries the level under "alpha" and the event line names
  it. Two assertions in `tests/test_significance.py` that hard-coded a second
  attempt's count moved from 40 to 42 and from 8 to 9.
- Rotating validation seeds (`rotate_validation`, on, on `RLConfig` and so
  `PPOConfig`, `ImitationConfig`, `TrainingConfig`, `NeatTrainerConfig`):
  every iteration's validation games play a fresh block of seeds through
  `validation_seeds` in `training/common.py` (`validation_seed + 10,000,000 +
  iteration x games + i`, a range clear of the retention panel's and the
  confirmation batches'), because experiment 5's baseline learner passed 53
  windows on the six fixed seeds while its fresh-seed batches kept failing.
  `False` restores the fixed seeds. Validation curves are noisier iteration to
  iteration under this rule, which the window averaging absorbs; a 0.11 curve
  is not comparable with a 0.10 curve point for point.
- `experiments/run_comparison.py` builds its parser and its `ComparisonConfig`
  in `build_parser` and `comparison_config`, so tests run flags through the
  path `main` uses; `config.json` gains a `criteria` block (the null rate, the
  margin and the counts per variant) beside the unchanged `win_bars` rates.
- README "Claims and evidence" says which rows were measured under the rules
  before 0.10 (six learner copies, point bars, no confirmation batch,
  experiments 1 to 4) and which under the 0.10 rules (experiment 5 on), so
  counts across the two groups are not compared.
- The dashboard's design pass: `ui/theme.py` holds every colour, spacing and
  rounding as design tokens (the dense dark dashboard system the UI/UX design
  database recommends for a data tool, with the project's crimson and gold
  accents kept; every text colour reads at 4.5 to 1 or better on every
  background, checked by `tests/test_theme.py`), the dashboard, the block
  editor and the research charts read them from there (matplotlib's series
  cycle is the colour-blind-safe Okabe and Ito set), the plots sit on the
  same slate as the panels, and the Train tab is four folding sections. The
  tutorial's ten pictures are regenerated (the Train tab's last, on 2026-11-03,
  once experiment 5 had freed the machine, through the screenshot tool's new
  subset argument).

### Fixed
- `experiments/run_experiment5.sh` refused its last nine cells (five of seed
  21, `legal_on`/`legal_off`, the two archetype cells) on 2026-10-21 when the
  disk fell to 28.7 GB free against the runner's 30 GB margin, then printed
  `EXPERIMENT5 DONE`. Every cell now sits behind a `saved` guard that skips it
  when its `results.csv` exists, so rerunning the launcher resumes at the
  cells left, and `MIN_FREE_GB` sets the margin for every cell (a frontier
  run saves 44 MB; the default 30 GB was sized for the GIF-heavy runs of
  experiment 4).
- `experiments/run_experiment5.sh`'s batch-size block passed the cold settings
  as `--set`, which sweeps each named setting as its own variant, so every
  cell ran six variants instead of two (the first cell, `batch_e4` of
  2026-10-04, holds the extras). The block now sweeps `episodes_per_epoch`
  alone, and the launcher takes `SKIP_BLOCKS` and `BATCH_SIZES` so a stopped
  run resumes at the next cell.

### Added
- `CurriculumConfig.margin`, `ComparisonConfig.margin` and `--margin`: the
  win criterion, and the top win lesson the curriculum judges itself, test
  their wins against chance plus a margin, so a pass means beating luck by a
  stated amount; the fifth paper found "beats luck" worth one win in nine. The
  margin is recorded in `config.json` and named in the report. Default 0,
  which reproduces every 0.10.3 number.
- `games_for_power(null_rate, target_rate, alpha, power=0.8)` in
  `training/common.py`, `ComparisonConfig.target_rate` and `--target-rate`:
  the smallest confirmation batch at which a learner at the target rate passes
  with power 0.8; the report states it and a run warns at start-up when
  `--confirmation-games` is below it. The search stops at 1,000 games (the
  exact binomial overflows past that), so a target within about 0.02 of the
  null rate raises a `ValueError` instead.
- `CurriculumConfig.bars`, `ComparisonConfig.lesson_bars` and the repeatable
  `--lesson-bar NAME=RATE`: one lesson judged on a plain rate (ceil(rate x
  games) in the window and the batch, no significance test) for the beat-1
  ablation the fifth paper asks for; an unknown lesson name stops the run with
  the known names listed. The runner's own criterion is never overridden.
- `ImitationConfig.teacher_genes` (`None`, the hand-tuned voter): the teacher's
  genes for the demonstration games, in place of the config's `voting_genes`,
  which belong to the opponents; closes the note of 2026-10-02 in
  `training/imitation.py`.
- The retention analysis of experiment 5, which the fifth paper had listed as
  a limitation: `experiments/analyze_retention.py` over all 56 runs, each
  learner's table, heatmap and CSVs under `docs/results/<page>/cells/<cell>/
  retention/`, a Retention section on the frontier page and section 3.12 of
  the paper (343 of the 88 frontier PPO learners' 498 promotions had a passed
  lesson below its bar, the survival lessons and the first hunting lesson
  slipping most; 498 of the 898 slips were one game short on the five-game
  panel; 345 of the 629 slips with a later checkpoint recovered), and one
  sentence each on the baseline, rewards2 and archetypes pages.
- `tests/test_criterion.py` and `tests/test_validation_seeds.py`, with their
  docs pages: the 0.10.3 numbers at margin 0; a margin raising beat 23 and the
  criterion only; the spending levels summing under alpha; the recorded level;
  the override and its unknown-name error; `games_for_power` reaching its
  power; the flags reaching `ComparisonConfig`; a real one-iteration run
  writing `criteria` and warning; the rotated seed ranges never meeting the
  retention or confirmation ranges; every trainer rotating or not; the
  teacher genes reaching `create_brain`.
- Experiment 5 written up: the fifth paper, `docs/results/frontier/paper.md`,
  and six run pages (`frontier`, `baseline_lessons`, `rewards2`, `batch_size`,
  `legal_mask`, `archetypes`) with every cell's results, statistics, promotion
  ledger and, where taken, behaviour vector; the pooled frontier tests, the
  ladder's forced-exit chart, four champion GIFs and the two archetypes' rule
  diagrams; the results index and tag rows; seven README claim rows. Findings:
  four of 118 curriculum learners met the 0.10 criterion and won 6 to 12 of
  75; three of 22 pooled frontier pairs beat chance after correction and none
  beats the control; 8.0 lucky batches expected in 362 passed; the batch size
  is monotone at equal wall clock (64 games per update met the criterion in
  812 updates); the legality mask and the coward field each produced a
  learner that climbed the whole ladder on one seed; every six-copy team is
  at or under the population chance line (two are above it, neither
  significantly).
- `experiments/analyze_promotions.py`, the promotion ledger of a run: per
  lesson and variant, when the first window passed, how many windows passed,
  how many confirmation batches passed, how the lesson ended (merit,
  patience, still there), the expected number of confirmations luck alone
  would have passed over those attempts (repeated testing stated as a
  limitation), and the skill at exit against the bar. Written for
  experiment 5's baseline, where cold PPO had 95 windows pass and 3 batches
  pass. Tests in `tests/test_analyze_promotions.py`.

## 0.10.3 - 2026-10-02 (every non-win bar is the voting brain's own level, and the survival lessons owe the confirmation batch too)

The user's decision of 2026-10-02: the teacher is the baseline, so a lesson
is passed when the learner does what the voting brain does on it.

### Changed
- Every non-win lesson's bar is the voting brain's measured level on that
  lesson (`VOTING_BASELINE` in `training/common.py`, one learner per game,
  100 seeded games each, seeds 16 to 115): survival 0.93 alone and 0.95
  under the arena's rules (were 0.85), loot in every game (was 0.5; the
  voter picks up every parachute), a kill in 0.44 of games against the
  passive voter and 0.25 against the aggressive one (one bar of 0.5 served
  both before, more than the teacher manages: `hunt_threshold` and the new
  `hunt_aggressive_threshold`).
- The survival lessons owe the confirmation batch too: a window whose mean
  reaches the bar sets `pending_confirmation`, and the batch's mean over 60
  fresh games must reach it before the promotion stands
  (`Curriculum.confirm(value, games)`, `count_confirmations` scoring a mean
  survival share, `play_confirmation` returning a float), so no lesson of
  any kind is passed on one window.
- The 0.10.0 changelog entry about the genetic algorithm's opponents is
  corrected: only its self-play validation game and the imitation teacher
  ignored `voting_genes`; the voting-mode path every experiment ran passed
  them, so experiments 3 and 4 were not affected and their write-ups need
  no caveat.

## 0.10.2 - 2026-10-02 (the survival bars raised, the hunting and loot lessons judged against luck, a tribute alone plays the whole game)

Asked for on 2026-10-02: the non-win lessons should be as hard to pass by
luck as the win lessons, and a tribute that is not being hunted should live
a long time.

### Changed
- The survival bars are 0.85 for both survival lessons (were 0.6 and 0.3),
  measured with one learner per game: the voting brain alone survives 0.92
  of a game with no circle and no gifts and 0.94 with them (40 seeded games
  each, seeds 16 to 55, every death dehydration), a random brain 0.21 and
  0.29; the old bars were measured on six copies that fought each other.
- The hunting and loot lessons are judged against luck like the win lessons,
  with their bar as a floor: `Stage.chance` carries the share of games a
  random brain reaches (`hunt_chance` 0.03, the most it could be at 95
  percent confidence after 0 kills in 100 games; `loot_chance` =
  `LOOT_CHANCE` 0.42, 42 of 100 games alone with sponsors), and the
  confirmation batch is counted on the lesson's metric (`play_confirmation`
  takes a `metric`, `count_confirmations`, `CONFIRMATION_FLAGS`).
- The loot lesson counts successes: a take from a stocked cell or a medkit
  used (`Player.pickups`, `heals`, the episode's `loots` outcome), where it
  counted pressed pick-up and heal actions before, which a random brain
  presses often enough to "loot" in every game.
- `experiments/run_experiment5.sh` runs on seeds 16, 19, 20 and 21 (the
  user's), 16 for the single-seed blocks; its budgets are unchanged, with a
  note on sizing them with a pilot cell.
- A note at the imitation teacher's `create_brain` call records that the
  teacher takes the config's `voting_genes`, and the planned
  `ImitationConfig.teacher_genes` fix.

### Fixed
- A tribute alone in the arena ended its game at tick 0 (`Game.is_over`
  read one player left as the end), so since one learner per game the
  survive lessons could only be passed on patience; a field of one now plays
  to its death or the time limit.

## 0.10.1 - 2026-10-02 (promotions and the win criterion must beat luck, then be confirmed)

Asked for on 2026-10-02 after the 0.10.0 bars were shown to be passable by
luck: a learner at chance would have met the criterion by luck 13 percent of
the windows it was checked on, and the window is checked every iteration.

### Changed
- Every win-rate lesson and the win criterion are judged by a significance
  test instead of a point bar: the window's wins must be a count luck alone
  reaches with probability at most `alpha` (0.01; `significant_wins`,
  `binomial_tail`, `luck_chance` in `training/common.py`), and a passed
  window then owes a confirmation batch of `confirmation_games` (60) fresh
  games on new seeds that must pass the same test before the promotion or
  the criterion stands (`Curriculum.pending_confirmation`, `confirm`,
  `last_confirmation`, `run_confirmation`; every trainer's
  `play_confirmation`; `ComparisonConfig.alpha` and `confirmation_games`,
  `--alpha`, `--confirmation-games`, `_criterion_for`, `_window_passes`,
  `_confirmed`, the confirmation results in the learning rows and the
  report). One learner among 23 opponents must win 5 of 30 window games and
  8 of 60 fresh ones; against seven, 9 of 30; against one, 22 of 30. The
  0.10.0 cap at twice chance (`win_bar`, `chance_multiple`,
  `--chance-multiple`) is gone; `alpha=None` keeps the bars as written. The
  tournament rebuild reads the passed batch from the rows. Tests in
  `tests/test_significance.py` (a coin-flip learner judged for 300
  iterations is never promoted), replacing `tests/test_chance_bars.py`.

## 0.10.0 - 2026-10-02 (one learner per game, the block brain, chance-based win bars, run hygiene, and experiment 5 ready to launch)

Requested after experiment 4: the measurements the write-ups lacked, and the
design change the copy-count brief argued for, before experiment 5 runs.

### Changed
- Every win bar is capped at twice the chance of winning by luck (`win_bar` in
  `training/common.py`, `CurriculumConfig.learners` and `chance_multiple`,
  `ComparisonConfig.chance_multiple`, `--chance-multiple`, the `win_bar`
  column and a sentence in the report). With one learner per game the old
  bar of half the games was six times chance against the full field (the
  imitation champion measured solo won 1 of 75); now beat 1 and beat 3 keep
  0.5, beat 7 asks 0.25, beat 11 0.167, beat 23 and the criterion 2 / 24,
  and six copies are held to 0.414. Decided 2026-10-01 over the alternative
  placement criterion so that one rule covers the lessons and the criterion.
  `config.json` records every variant's bar under `win_bars`, and the
  tournament rebuild judges a run against it. Tests in
  `tests/test_chance_bars.py`.
- **One learner per game is the default** for every trainer and for the
  tournament (`learners_per_game` 1, `tournament_learners` 1). Six copies in
  one arena fought each other, made every win rate a population capture rate
  (a game counted as won when any copy won) and let the hunting lessons be
  passed by copies killing copies. `episodes_per_epoch` defaults to 24 so an
  update still sees 24 trajectories, and `validation_games` to 6 so a win rate
  is not a coin flip. A second, population tournament with six copies keeps
  the old measure beside the solo one (`population_tournament_learners`,
  `--population-learners`), reported as the `population_*` columns and
  `plots/population_win_rate.png`, in the comparison and in the rebuild script.
- The event log keeps every event by default (`EventLog(capacity=None)`); the
  cap of 500 lost the early growth events of every long run in experiment 4.
- Retention replays sample actions, as the training games a promotion is
  judged on do (`retention_panel(greedy=False)`); the evolutionary trainers
  pass `greedy=True` because their genomes are judged greedily.
- The evolutionary trainers draw their round seeds once per generation and
  play every genome on the same games (`common_seeds`, on by default), so
  selection compares genomes on the same maps and opponents.

- `experiments/run_experiment5.sh`, experiment 5 in one launcher: the
  default cell once, experiment 3's RL blocks rerun on the fixed lessons, the
  batch-size tradeoff at equal wall clock, the frontier reward cells over
  three seeds with cold and warm PPO, the legality mask on and off, and cold
  PPO against brawler and coward block-program opponents; lint-checked by
  `tests/test_runner_flags.py`, whose variable substitution now stops after
  twenty rounds with a message (a `NAME=$NAME ... command` line, which bash
  reads as an environment prefix, read to it as a value naming itself and
  hung the suite; launchers write such lines with `env`).

### Fixed
- The genetic algorithm's self-play-mode validation game
  (`play_validation_game`) and the imitation teacher ignored the config's
  `voting_genes`; both take them now. The voting-mode path every experiment
  ran (`_run_episode_job`) always passed them, so no experiment was affected
  (checked on 2026-10-02; an earlier draft of this entry said experiments 3
  and 4 were). Every trainer also passes `block_program` through, so a run
  against `blocks` opponents plays the program it was given.
- NEAT's speciation collapsed to one species in every run of experiment 4:
  the compatibility threshold stepped down by 0.3 to a floor of 0.5, above
  every distance an 816-connection population has. It now moves by a factor
  (0.9 down, 1.1 up, floor 0.001), and each species keeps the member closest
  to its old representative as the new one; on a population of four families
  it settles at the target of eight species (`tests/test_evolution_fixes.py`).

### Added
- Every learning row and progress line names the lesson and what it was
  judged on: `IterationStats.lesson`, `kills`, `copy_kills`, `hunt_rate`,
  `loot_rate`, `judged_metric`, `judged`, `judged_bar` and `memory_mb`,
  filled by every trainer from `Curriculum.last_judged`; `progress_line`
  prints them (`iteration 7: hunt 1 passive (1 opponents, judged hunt_rate
  0.40 / 0.50), ... kills 0.25 (0.00 on copies), ... 512 MB`).
- Kills of voting opponents separated from kills of other copies in the
  tournament tables (`tournament_opponent_kills`, `population_opponent_kills`)
  through the shared `summarise_tournament`, which the rebuild script uses too.
- `memory_mb()`, the process's peak resident memory, on every row and line.
- Tests in `tests/test_solo.py`.
- The block brain (`brain/blocks.py`, `BlockBrain`, registry name `blocks`): a
  brain built from logic blocks the way the "7 devs simulate survival" video's
  developers build theirs. Sense blocks read one of the 50 perception inputs,
  compare, math, logic and select blocks combine them, action blocks propose
  one of the 16 menu actions with a score and the highest score wins; a
  `move_toward` block steps toward two direction inputs. Programs are plain
  data (JSON), every typed number is a gene, loops and bad ports are refused
  at construction, and three presets (survivor, coward, brawler) give the
  experiments archetype opponents whose behaviour is known by construction.
  `SimulationConfig.block_program` names the program every `blocks` tribute
  runs; a roster entry carries its own as its genome; `build_learner` and
  `create_brain` know the kind. The dashboard's Blocks tab and block editor
  window (`ui/block_editor.py`, Dear PyGui's node editor): presets, wiring,
  typed thresholds, give to one tribute or everyone or the opponents, save
  and load, a live trace of the rules with the score each reached; tutorial step 10 and its
  picture; the editor zooms from 50 to 150 percent (the window's font with
  it when a system font was found) and the tab exports the whole program as
  a rules or a wiring PNG, thinking on the selected tribute during a game.
  `plots.block_diagram` and `experiments/draw_blocks.py` draw a
  program for the papers (`docs/results/block_presets/`): `rule_diagram`, one
  row per rule with its conditions, score and action, and `block_diagram`,
  every block and wire banded rule by rule; both can show the program
  thinking on a perception (`--situation`), and `BlockProgram.rules` reads a
  program back as sentences from its wires. The presets are the voting brain's
  instincts as blocks (hazard escape, downhill water search, grass search,
  urgency-scaled scores, a critical tier); measured over 40 seeded games each,
  one coward among 23 voting tributes survives 9.4 days and places 11.9 of 24
  against the voting brain's own 9.6 and 11.8, the survivor 8.6 and 12.6, the
  brawler 8.2 and 12.7 with 0.2 kills; a brawler field has 10.3 kills a game
  and always a victor, a survivor field 11.7 days survived and a victor in 11
  games of 40. Tests in `tests/test_blocks.py` (the editor is tested headless).
- Run hygiene from experiment 4's failures: `run_comparison.py` refuses to
  start with under 30 GB free on the results disk (`--min-free-gb`), enables
  `faulthandler` so a fatal signal leaves a traceback, and stops a variant that
  sits on the final lesson for two patience windows without the win criterion
  (`ComparisonConfig.stall_windows`, `--stall-windows`, the
  `stopped_on_final_lesson` column; a stalled variant is not extended). Charts thin to 2,000 points
  (`plots.thin`) and the curve animation is capped at 200 frames, so a
  16,000-row run saves in seconds. The six reward-sweep scripts skip their
  default cell unless `RUN_BASELINE=1`, and `experiments/run_baseline.sh` runs
  it once. Tests in `tests/test_hygiene.py`.
- Experiment 4's first two blocks written up: `docs/results/growth_fixed` (the
  fixed-size learners on the fixed combat lessons: every learner reached the
  field, cold PPO earned every lesson, cold REINFORCE met the criterion with two
  patience-forced promotions and won 17 of 75, warm PPO dissolved on beat 23)
  and `docs/results/growth_grow` (Net2Wider growth from 16 units: 24 widenings
  with a policy KL below 1e-6, survival replays rising across them, grown PPO 12 of 75
  against fixed 8, grown REINFORCE 7 against 17). README claims rows and the
  results index.
- The discount sweep written up: `docs/results/horizon` (eight discounts by
  two seeds on the cold learners; cold PPO's win rate 0.093 at 0.98 to 0.267
  at 0.9975, p = 0.0001 over 150 games, by surviving longer, kills under 0.08
  per copy; cold REINFORCE best at the default and graduating in one of ten
  cells at 0.99 and above), with the per-cell artefacts, the pooled table and a
  by-discount chart. README claims rows and the results index.
- The fourth paper, `docs/results/growth_fixed/paper.md`, covering every block
  of experiment 4: abstract, background and the two briefs, seven research
  questions, methods, results per block, discussion against the hypotheses,
  limitations, and the next two experiments.
- The evolution blocks written up: `docs/results/growth_neat` (NEAT plain,
  growing interface and cascade: one earned promotion in 24,450 generations,
  0 of 75 each, the growth rules working as built, speciation collapsed to one
  species in every run) and `docs/results/growth_evolution` (the genetic
  algorithm cold and warm, tournament rebuilt after the run crashed on a full
  disk: nothing learned, the warm start's skill lost within a thousand
  generations on the hunting lesson). README claims row and the results index.
- The eight lambda crossings added to `docs/results/horizon`: a longer GAE
  lambda hurts cold PPO at both long discounts and lambda 0.99 never met the
  criterion, so the discount hump depends on the short advantage horizon.
- The masked run written up: `docs/results/growth_masked` (cold PPO on the
  interface curriculum: criterion at 938 against 1,429 unmasked, the same 8 of
  75, more kills and fewer need deaths, one seed; the legality mask was off).
- The six reward sweeps written up, one page per family at discount 0.9975,
  a 1,000-iteration budget and one seed: `docs/results/rewards_ablations`
  (the placement bonus keeps warm REINFORCE winning, 5 of 75 without it;
  the survival tick and need-gain term are what cold PPO learns from first),
  `rewards_pareto` (a bigger win bonus helps cold PPO and hurts warm
  REINFORCE), `rewards_schedules` (the endgame kill bonus is the one change
  that made a cold learner fight: cold PPO 0.36 kills per copy and 29 of 75;
  a faster Gamemaker made the lessons harder, not the learners fiercer),
  `rewards_kill` (violence does not emerge at kill 0; kill 2 and 3 buy
  hunting without wins), `rewards_damage` (nothing moves between -0.5 and
  -3; the step is from 0 to -0.5) and `rewards_placement` (the bonus lowers
  cold PPO's draw rate from 19 to 13 percent). Each with its cells' artefacts,
  a table and a chart. Cold REINFORCE won no game in any of the 43 runs at
  that budget and is reported as such. README claims rows and the results
  index.
- `experiments/run_growth_followup.sh`: the twelve runs `run_growth.sh` never
  started, with per-block settings. The launcher's shared `--cold-set`
  settings name a REINFORCE learning rate and two batch settings, and
  `run_comparison.py` refuses a run whose per-side settings name a method it
  is not running, so the masked run, the three evolution blocks and the eight
  lambda crossings were skipped in one second each (fixed below once the
  experiment executing the launcher had finished).

### Fixed
- `run_growth.sh` builds its settings per block (`BASE`, `GRADIENT`,
  `REINFORCE_LR`, and the combinations `COMMON`, `PPO_ONLY`, `EVOLUTION`), so
  no run receives a setting its methods do not have; and
  `tests/test_runner_flags.py` now replays the runner's `check_known` on every
  invocation of every `experiments/*.sh`, one test per script, so a launcher
  the runner would refuse fails the suite instead of the experiment (replayed
  against the launcher as it stood before this fix, it reported the same five
  refusals).

## 0.9.0 - 2026-09-09 (the lessons fixed, the reward and growing-network programmes, and experiment 3 written up)

Requested: after experiment 3 showed the hunting lessons could not be passed by hunting, fix the lessons
(a hunt rate, a patience per lesson, fewer hunting copies), add the legality mask, and build experiment 4
substantially on the two research briefs: reward schedules and potential shaping, retention tests, Net2Wider
growth with growth on plateau and the KL across each morph, growing-interface and Cascade-NEAT, the finer
lessons with a loot-and-recovery lesson, topology charts, a fuller behaviour vector, the reward sweep scripts
and one launcher for the whole of experiment 4. Measured in `docs/results/rewards_*` (the third paper).

### Added
- `experiments/analyze_behaviour.py`: the behavioural evaluation vector the
  reward-engineering brief asks for, replayed from every champion of a run on
  the tournament seeds: attack share with most of the field alive and in the
  final few, attack against flee when hurt and when healthy, distance kept from
  the nearest tribute, draw rate, kills and deaths by cause, each with the count
  of decisions behind it and unmeasured states reported as such. Tests in
  `tests/test_behaviour.py`.
- Experiment 3 written up: `docs/results/rewards_farsighted/paper.md` (the
  third paper) and the run pages `docs/results/rewards_farsighted`,
  `rewards_shaped` and `rewards_evolution`, each with the generated report,
  the numbers, the statistics, the behaviour report, the charts and one GIF
  per champion. Findings: the dense approach term teaches survival and no
  fighting (warm PPO 15 of 75 with it, 2 without); the far-sighted reward's
  effect on fighting is not visible in the one learner that reached the field
  under it; the combat lessons' kills bar cannot be met by hunting (0.17 at
  most with six copies against one opponent) and held six of eight learners
  for their whole extension, which the next release fixes; evolution did not
  respond to a survival fitness. README claims rows and results index added.
- Hunting lessons judged on a hunt rate: the share of games in which a learner
  copy killed anyone (`Stage.metric` "hunt_rate", `play_rl_episode`'s
  `learner_hunted` and `opponent_kills`, `_outcome_means` and `observe` carry
  it), on a 60 by 60 arena (`lessons(combat=True, hunt_threshold, hunt_arena)`);
  asked for after experiment 3 showed the kills bar could not be met by hunting.
- Lesson patience: `--lesson-patience N` (`ComparisonConfig.lesson_patience`,
  the curriculum's `max_iterations_per_stage`) promotes after N iterations in a
  lesson and records it in `Curriculum.failed`; the promotion event says
  "(patience ran out)"; the results table gains a `failed_lessons` column.
  Replaces spending a whole extension budget on one lesson.
- A per-stage learner count: `Stage.learners`, `stage_learners`,
  `lessons(..., hunt_learners)` and `--hunt-learners`, so the hunting lessons
  can play fewer copies (the default stays six).
- The legality mask: `NeuralConfig.legal_mask` forbids menu items the world
  cannot carry out this tick, combined with the lesson's mask by logical AND in
  both brain types (`legal_mask`, `KIND_INDEX`, `set_masks(..., legal)`); the
  mask of every step is stored with the transition (`allowed`) and used in the
  REINFORCE and PPO updates. Off by default. Tests in `tests/test_legal.py`.
- Reward schedules and potential-based shaping (`RewardConfig.survive_decay`,
  `kill_endgame`, `potential_thirst/hunger/health/weapon`, and the contextual
  `potential_hazard`, `potential_water_when_thirsty`,
  `potential_grass_when_hungry`; `potential`, `context_potential`), all 0 by
  default; the scripts `run_horizon.sh`, `run_ablations.sh`, `run_pareto.sh`,
  `run_schedules.sh`, `run_kill_sweep.sh`, `run_damage_sweep.sh` and
  `run_placement_sweep.sh`. Tests in `tests/test_rewards.py`.
- Retention tests: `training/retention.py` (`retention_panel`), `retention_games`
  on every trainer's settings, the panel kept in the record's extras after
  every promotion, and `experiments/analyze_retention.py` (the retention
  matrix). Tests in `tests/test_retention.py`.
- Net2WiderNet growth for the policy-gradient learners: `brain/grow.py`
  (`widen`, `widen_adam`, `deepen`, `deepen_adam`), `RLConfig.grow_on_promotion`
  and `grow_patience` (growth at promotion and on a validation plateau), the
  KL divergence across every morph in the growth event and the `morph_kl` extra,
  `hidden_layers` in every record, `best_neural` so a champion keeps its shape.
  Tests in `tests/test_grow.py`.
- Growing-interface NEAT and Cascade-NEAT: `ConnectionGene.trainable`,
  `InnovationTracker.reserve_interface`, `NeatGenome.minimal` on the active
  interface, `unlock`, `add_cascade_node`, `trainable_count`;
  `NeatTrainerConfig.growing_interface` and `cascade`. Tests in
  `tests/test_neat_growth.py`.
- Finer lessons: masks by feature and action name (`inputs_named`,
  `actions_named`), `lessons(fine=True)` with hydrate, feed and a
  loot-and-recovery lesson `recover` judged on the loot rate (`loot_rate`,
  `learner_looted`), `--curriculum lessons_fine`, and `normalised_entropy` in
  the policy-gradient record. Tests in `tests/test_fine_lessons.py`.
- Topology charts: `plots.topology_over_training` (NEAT nodes and connections
  per generation, or a grown MLP's layer widths) and `plots.draw_genome` (a
  NEAT champion as a layered graph), written by `save_run`. Tests in
  `tests/test_topology_plots.py`.
- The behaviour vector gains time of first attack (`BehaviorTelemetry.first_attack`,
  `first_attack_decisions`, `attacked_share`), `mean_placement`,
  `mean_thirst_at_drink` and `need_death_share`.
- `experiments/run_growth.sh`, the experiment 4 launcher: growth against size
  for the gradient methods (fixed against grown from 16 units, masks on for
  PPO), the genetic algorithm cold and warm and NEAT plain, growing-interface
  and cascade, the discount sweep 0.95, 0.9715, 0.98, 0.99, 0.995, 0.9975,
  0.9979 and 0.999 over two seeds with PPO's lambda crossed at 0.995 and 0.999,
  then the reward sweeps at the discount `experiments/pick_discount.py`
  favoured. Tests in `tests/test_pick_discount.py`.

### Changed
- `Curriculum.observe` takes kills, hunts and loots; `_outcome_means` returns
  six values; the promotion event names a forced promotion.
- The genetic trainer records the hunt and loot flags of every game in its job
  callback (it had no hunt count before).
- `last_distances` in the episode player carries the danger-zone flag for the
  contextual potentials.

### Fixed
- The combat lessons' bar of 0.5 kills per copy, unreachable by hunting one
  opponent with six copies (0.17 at most) and met only by copies killing each
  other, which held six of experiment 3's eight learners for their whole
  extension: replaced by the hunt rate on the small arena.
- The growth hook no longer assumes a curriculum's base config exists.
- The genetic algorithm in its default `voting` mode never recorded kills,
  hunts or loots (its results loop cleared the three lists and never filled
  them), so a GA could pass a hunting or recover lesson only on patience; and
  in `self` mode the first generation could fail with `AttributeError` because
  nothing created those lists. Both modes now fill them every generation
  (`tests/test_combat.py`).
- `retention_panel` raised `KeyError` for a lesson judged on `hunt_rate` or
  `loot_rate`; both rates are now computed from the replays, judged on, and
  written into every row (`tests/test_retention.py`).
- `tournament_from_champions.py` did not know the `lessons_full` and
  `lessons_fine` curricula, so rebuilding such a run's tournament would have
  judged the win criterion at the wrong final lesson; every lessons name the
  comparison accepts is now listed (`tests/test_tournament_rebuild.py`).

## 0.8.0 - 2026-09-07 (lessons, masks, combat, and a second experiment completed)

Requested: teach a cold start one thing at a time (the lesson curriculum), fix what
the second experiment's failure exposed (a comparison kept every showcase recording),
and lay the rails for the reward and growing-network programmes (masks, combat lessons,
per-side simulation overrides). Measured in `docs/results/lessons_methods`, `lessons_ppo`
and `lessons_sizes`: cold REINFORCE graduated seven lessons and cold PPO all eight.

### Added
- Combat lessons. `SimulationConfig.voting_genes` sets the eight genes of
  every voting opponent (`create_brain`, `Game._make_brain` and
  `play_rl_episode` pass it through); `Stage.metric` gains `"kills"` and
  `Curriculum.observe` takes kills per copy from every trainer;
  `CurriculumConfig.lessons(combat=True)` (`--curriculum lessons_combat`,
  `lessons_full` with the masks) adds "hunt 1 passive" and "hunt 1
  aggressive" before "beat 1", passed on kills. The reason: the reward pays
  surviving to the cutoff as much as winning and the 0.98 discount hides the
  end of the game from early decisions, so learners hid rather than fought.
  `run_rewards.sh` also tests discount 0.995 and a win bonus of 10. Tests in
  `tests/test_combat.py`.
- Per-lesson input and action masks, a feature curriculum. `NeuralConfig.input_mask`
  and `action_mask`; `Brain.set_masks` honoured by `NeuralBrain` and
  `NeatBrain` (masked inputs take their neutral value, forbidden menu items never chosen);
  `play_rl_episode` applies the episode config's masks to every learner,
  records the masked vectors and returns `action_allowed`, and the REINFORCE
  and PPO updates mask the same logits. `CurriculumConfig.lessons(masked=True)`
  (`--curriculum lessons_masked`): survive sees needs, terrain, water and
  grass and may only rest, drink, eat, hunt and move; the circle arrives with
  survive the rules; weapons, loot, threats and the cannon with beat 1;
  generalise removes the masks. Tests in `tests/test_masks.py`.
- `run_comparison.py --config`, `--cold-config` and `--warm-config DOTTED=VALUE`:
  simulation overrides for every variant or for one side (reward shapes, network
  shape, rules), each value one Python literal on a checked dotted path; the
  scripts `experiments/run_rewards.sh` (experiment 3) and `run_interface.sh`
  (experiment 4) use them. Tests in `tests/test_runner_flags.py`.
- `docs/results/lessons_sizes/`: the completion run's size block (imitation and warm REINFORCE
  at 16, 64x32 and 128x64 on the lessons; every variant met the criterion; 64x32 won most),
  with the paper's section 3.11, a README claims row and the results index updated.
- `docs/results/lessons_ppo/`: the completion run's PPO pair (cold PPO graduated the
  curriculum and met the criterion at 1,761 iterations; 12 of 75 in the tournament), with
  the paper's section 3.10, a README claims row and the results index updated.
- `docs/results/lessons_methods/`: the second experiment's run page and paper (the lesson
  curriculum, every method trained to graduation, the rebuilt tournament, the
  memory failure), with its analysis, charts and GIFs; README claims rows and the
  results index updated.
- `experiments/tournament_from_champions.py`: rebuilds `results.csv` and
  `summary.json` for a run that died before its tournament, replaying the same
  seeded games for every saved champion and judging the win criterion from the
  learning rows exactly as the comparison does; `experiments/run_lessons_completion.sh`
  trains the pieces the killed run never reached (the PPO pair, the sizes block).
  Tests in `tests/test_tournament_rebuild.py`.
- Every comparison run's `config.json` records the git commit and nearest
  tag of the code that produced it (`code_version` in
  `research/comparison.py`).
- Git tags for reproducibility: release tags (`v0.7.0`) and experiment tags
  (`exp1-methods`, `exp1-sweep`, `exp2-lessons`) on the commits the
  experiments ran on; every results page names its tag and
  `docs/results/README.md` explains the scheme.

- `run_comparison.py --cold-set` and `--warm-set [METHOD.]NAME=VALUE`: give the
  cold and the warm side of a comparison their own trainer settings, because
  the sensitivity sweep showed they want opposite ones; a prefix naming a
  method that is not being run, or a field no method has, is an error.
  `run_lessons.sh` uses them, with an extension of up to 16,000 iterations
  or 14 hours per variant so slow methods can graduate. Tests in
  `tests/test_runner_flags.py`.

### Changed
- Comparison progress lines print the survival share next to the validation
  win rate, because on the survive lessons the win rate is always 1.0 (the
  last living copy is the sole survivor) and says nothing about progress.
- The lesson curriculum's survival bars are measured rather than guessed:
  0.6 for "survive" and 0.3 for "survive the rules", the shares six copies
  of the imitation champion reach (65 to 78 percent without the circle, 30
  to 40 with it, because the circle ends the game by driving the copies
  together). The first bar of 0.9 was unreachable even for the teacher and
  would have held every variant on lesson 0 for its whole budget.

### Fixed
- Comparisons no longer record a showcase game per iteration unless they save
  replays. Every trainer kept one (about 8 MB) in its history, so the lesson
  run's process grew by 7 MB per iteration, pushed the machine into swap for
  two days (the "stalls" in the log), and was killed by the kernel at iteration
  7,296 of cold REINFORCE's extension, 60 hours in, before the PPO extensions
  and the tournament. `MethodComparison._build` now sets `record_showcase` from
  `save_replays_every`; test in `tests/test_comparison.py`.

- `pyproject.toml` declared version 0.3.0 while the changelog had shipped
  0.4.0 through 0.7.0; the package metadata now reads 0.7.0, so an install
  reports the same version the changelog does.
- The `docs/README.md` index called the perception vector 45 values. It has
  been 50 since the field-knowledge senses were added, which is what
  `perception.VECTOR_SIZE`, `docs/perception.md` and the README's dashboard
  table already say.

## 0.7.0 - 2026-09-03 (train until it wins)

Requested: promote the curriculum only when the learner actually wins,
train every brain until it consistently wins a majority of its games, prove
the README's claims, and test whether warm starts really end better.

### Added
- Game-level win rates everywhere: a game is won when a learner copy is the
  victor (with six copies only one can win, so per-copy rates were capped at
  one sixth). `IterationStats.val_win_rate`; every trainer's validation
  returns wins as well as scores.
- `CurriculumConfig.promote_on` ("win_rate" by default), `win_threshold`
  0.5, and `max_iterations_per_stage` 0 meaning no timeout.
- `ComparisonConfig.until_win_rate` / `win_window`: each variant trains until
  it wins a majority of validation games over the window at the final
  curriculum stage; `iterations_to_criterion` and `seconds_to_criterion` are
  recorded, and the report gains a criterion table and a warm-versus-cold
  table. `run_comparison.py --pairs --until-win --window`.
- NEAT genomes compile to an evaluation plan (about 30 microseconds per
  forward pass, from several milliseconds), making long NEAT runs feasible.
- `experiments/run_full.sh`: the full experiment script (methods cold and warm,
  sizes, initialisers), and `experiments/run_sensitivity.sh`: the cold-start
  sweep over learning rate, entropy bonus and episodes per epoch. Both live
  in `experiments/` because `results/` is ignored by git. The ignore pattern
  is now anchored (`/results/`) so that `docs/results/` is tracked.
- `docs/results/full_methods/paper.md`: the experiment written up as a
  research paper (abstract, background and prior work, methods, results
  with Wilson intervals, Fisher tests and trend slopes, discussion against
  the hypotheses and the source videos, limitations, next steps,
  references), with the champions' tournament games as GIFs.
- `docs/results/`: the report, numbers and charts of the full methods run
  (2026-09-03), and a "Claims and evidence" section in the README that
  points every claim at a measured number. Warm REINFORCE met the criterion
  in 62 iterations and won the tournament; no cold start met it in 1,150.
  The sizes run (16, 64x32, 128x64): imitation needs width to copy the
  teacher, PPO fine-tuning did best on the 16-node network (0.24). The
  initialisers run: zeros never learn (symmetry), Xavier beat He uniform
  after fine-tuning (0.17 against 0.05). The sensitivity sweep: cold starts
  want 16 episodes per epoch and a smaller entropy bonus; a learning rate of
  1e-2 sharpens into a poor policy.
- Watching experiments: the Train tab's "Load champion into the learner
  slots and watch" button plays a saved champion against voting opponents,
  and `run_comparison.py --save-replays-every N` keeps replays of training
  games for the Play tab.

### Fixed
- The genetic trainer now passes its validation win rate to the curriculum,
  so it can be promoted like the other methods (it previously stayed on the
  first stage forever under the win-based rule).

- The lesson curriculum. `Stage` (opponents, rules as config overrides,
  per-episode variants, a promotion metric and threshold),
  `CurriculumConfig.stages`, `CurriculumConfig.lessons()` (survive with no
  opponents and no circle, survive the rules, beat 1, 3, 7, 11 and 23,
  generalise across layouts, shapes and rules), `stage_config`,
  `episode_config` and `apply_overrides` in `training/common.py`;
  `Curriculum.observe` takes the survival share and judges each lesson on
  its own metric; every trainer rebuilds its config per lesson and per
  training episode. `run_comparison.py --curriculum lessons`,
  `Variant(curriculum="lessons")`. Tests in `tests/test_lessons.py`. The
  research guide records how the curriculum evolved from score-based
  promotion to wins to lessons. `experiments/run_lessons.sh` runs the next
  experiment on it: every method to graduation, then sizes for the best.
- `experiments/analyze_comparison.py`: Wilson intervals for tournament win
  rates, two-sided Fisher exact tests for warm-against-cold pairs and against
  imitation, regression slopes of survival, score, entropy and validation
  wins per variant, smoothed curves and an error-bar tournament chart, all
  written to `<run>/analysis/` with a `stats.md`. Tests in
  `tests/test_analysis_scripts.py`.
- `experiments/render_champions.py`: rebuilds every champion of a finished
  comparison and writes one tournament-game GIF per champion to
  `<run>/gifs/` with an index of who won and how long the copies survived.
- `run_comparison.py --set NAME=V1,V2,...` (repeatable): sweep one trainer
  setting, one variant per value for every method whose settings have that
  field, for the cold-start sensitivity question (learning rate, entropy
  bonus, episodes per epoch).
- An extension phase in the comparison: `ComparisonConfig.extended_iterations`
  and `extended_time_budget` (`run_comparison.py --extend-iterations`,
  `--extend-hours`). After every variant has had its first budget, those
  still short of the win criterion keep training with the same population or
  weights, so a slow cold start is measured for how long it really needs
  rather than cut off, and its final network still enters the tournament.
  The first-budget snapshot is kept under `runs_first_budget/`; the table
  gains `extended_iterations`; the report's criterion and warm-versus-cold
  tables show iterations trained, extended iterations and seconds. The full
  experiment script extends up to 1000 iterations or 2 hours per variant.

### Fixed
- Champions are chosen by curriculum stage first. REINFORCE and PPO kept
  the policy with the best validation return over the whole run, and the GA
  and NEAT the genome with the best training fitness, so a variant that
  climbed the ladder could send an easy-rung policy to the tournament.
  `champion_key(stage, val_win_rate, val_score)` in `training/common.py` now
  ranks candidates for all four; `GenerationStats` records `val_win_rate`
  and `stage`. Tests in `tests/test_champion.py`.
- The report's criterion table printed `70.0` and `nan` once any variant
  missed the criterion (pandas float column); it prints integers and dashes.
- A trainer's own clock kept running while it waited for the extension
  phase, stretching the time charts; the comparison now moves the trainer's
  start forward by the wait.
- The two win-rate charts plot a rolling mean over the criterion window
  instead of raw 0, 0.5 and 1 values.
- The win criterion counted the window that earned the final curriculum
  promotion as wins at the final stage, so a warm variant was declared
  "reached" the moment it was promoted to 23 opponents without playing a
  single iteration there. The window must now consist of iterations played
  at the final stage.

### Changed
- `MethodComparison.train_all` passes each iteration's `IterationStats` to the
  progress callback and `run` prints stage, opponents, validation win rate,
  mean score and seconds per iteration, plus a line when a variant reaches
  the win criterion, so a running experiment's log shows curriculum progress.

## 0.6.0 - 2026-09-02 (one learner, five methods, a research comparison)

Requested, after reading the transcripts of the zombie (PPO), Monopoly
(NEAT) and Battleship videos: train one network against the voting
strategy with a star on it; a dashboard like the zombie video's (score bars,
event monitor, average score, entropy and game-length graphs, learning
statistics with a rollout bar, pause, reset and watch buttons, CPU and
memory); a curriculum that grows the opposition; PPO and NEAT; imitation
from winning games; and research that compares training methods,
initialisations and network sizes, ending in a tournament.

### Added
- `training/common.py`: the shared `IterationStats` every method fills
  (scores, mean, best, entropy, mean game length, win rate, validation
  score, time, curriculum stage), an `EventLog`, a `Curriculum` (opponents
  1, 3, 7, 11, 23 with promotion on a score threshold or a timeout), a
  `SystemMonitor` (psutil), and `LearnerSpec` so worker processes can
  rebuild any learner brain.
- `training/ppo.py`: PPO with a clipped surrogate, several passes per
  batch and GAE, on top of the REINFORCE machinery.
- `brain/neat.py` and `training/neat.py`: NEAT genomes (node and
  connection genes, innovation numbers, feed-forward by depth), mutation,
  crossover, compatibility distance, species with fitness sharing,
  stagnation and an adaptive threshold; a `NeatBrain`; a champion file
  with `brain_name: neat`.
- Every trainer takes `curriculum=` and `initial_genome=`, exposes
  `learning_history`, `events`, `settings`, `step()`, `learner_spec()` and
  `champion_spec()`; the genetic trainer's default opponents are now the
  voting brain (`opponents="voting"`, scored by episode return) with
  `"self"` keeping the old tournament; imitation can learn from winners
  only (`winners_top`).
- `research/comparison.py` and `experiments/run_comparison.py`: train
  variants (methods, sizes, initializers, warm starts, curriculum) under one
  budget, run a 75-game tournament of the champions, and write results.csv,
  a LaTeX table, overlay learning curves, tournament charts, lines-of-code
  and training-time charts, and a generated report.md.
- Dashboard: the Train tab is now the training dashboard (method combo with
  help text, curriculum toggle, Start, Pause, Stop, Reset, Watch agent,
  score bars, event monitor, average score, entropy and game-length graphs,
  learning statistics with the rollout bar, CPU and memory); learners wear a
  gold star on the arena; the Network tab draws NEAT genomes as graphs.
- Run folders gain `learning.json` (the shared curves), `events.txt` and
  shared learning-curve PNGs.

### Changed
- `save_run` uses every trainer's `settings` and `save_champion`.
- The dashboard's default method is imitation; the tutorial's train step
  runs a short imitation with the live feed.

### Fixed
- `run_comparison.py --warm` with `--sizes` or `--initializers` now
  warm-starts each variant from the imitation variant with the same suffix
  (imitation variants are ordered first automatically); before, the lookup
  missed and every variant started cold.
- NEAT's stagnation rule now really protects the champion's species (the
  old check compared against a copy and never matched).
- PPO champion files are labelled `"method": "ppo"`.
- `create_brain("neat", ...)` builds a minimal random NEAT genome, so a
  roster tribute set to NEAT without a genome plays instead of crashing.

## 0.5.0 - 2026-09-02 (instincts by imitation)

Requested: neural tributes kept dying of thirst during training; instincts
should come from pretraining a network and using it as the initialisation,
not from dense rewards.

### Added
- `training/imitation.py`: behaviour cloning of the voting brain. Records
  (perception, action) pairs from teacher games (teacher at chaos 0 for clean
  labels), trains the network with cross-entropy and Adam, logs train and
  validation loss and accuracy, plays a greedy validation game per epoch
  (survival, win rate, telemetry, showcase), and saves a champion file.
- Warm starts: `GeneticTrainer` and `ReinforceTrainer` accept
  `initial_genome`; the GA seeds its population with the genome and close
  relatives (a quarter of the mutation scale). The dashboard's Train tab has
  an imitation method, a "start from the current champion" checkbox, and
  accuracy and loss plots for imitation.
- `NeuralBrain.action_to_menu_index`, the inverse of `menu_to_action`.
- `RewardConfig.approach`, a dense reward for closing in on water or grass
  when needed, present as a research toggle but off by default.
- `tests/test_imitation.py`.

### Changed
- `NeuralConfig.hidden_layers` default (16,) to (64, 32): measured 64%
  versus 80% agreement with the teacher after imitation.
- Every trainer exposes `settings` and `save_champion`, so run folders and
  the dashboard treat them alike.

### Fixed
- Run-folder names typed in the dashboard are reduced to a single folder
  component before use.

### Measured
- Untrained network, 8 generations or epochs: dehydration 10 of 12 learner
  deaths, flat fitness. After 30 imitation epochs: validation accuracy 80%,
  validation survival 162 versus 85 ticks, dehydration 2 of 12.

## 0.4.0 - 2026-09-02 (tutorial and training feed)

Requested: a way to watch the training games and see the networks evolve,
an initial tutorial with images in the repo and in the dashboard, clearer
controls for the number of hidden layers and nodes, and a public GitHub
repository.

### Added
- Training feed: both trainers record one real game per step
  (`record_showcase`, on by default; `GenerationStats.showcase` and
  `EpochStats.showcase`). The dashboard's feed replays that game after every
  step, or gives the newest champion a live game so the Network tab shows
  real activations. `Session.load_recording`, `start_champion_game`,
  `genome_history` and `network_evolution` support it.
- Network tab: plots of the champion genome's change per step and a heat
  map of the genome by step, alongside the live node graph.
- Tutorial: a Tutorial tab (first in the dashboard) whose "Show me" buttons
  perform each step, and `docs/tutorial/README.md` with screenshots taken
  from the real dashboard by `hunger_games/ui/screenshots.py` (window-only
  capture on macOS).
- Brains tab: an explicit "number of hidden layers" control that reveals one
  "nodes in hidden layer N" field per layer, replacing the comma text box.
- `tests/test_feed.py`, `.gitignore` (the video transcript, run folders and
  big media stay out of the repository).

### Changed
- `load_replay` now goes through `load_recording`, so replays from any
  source rebuild the roster and config the same way.

### Fixed
- The training feed counter is reset when a new training run starts, so a
  second run's feed shows its steps at once.
- The tutorial's train step no longer edits the Train tab's settings behind
  the widgets; it starts a fixed short evolution and shows the genetic group.
- The brush ring can be placed by the screenshot tool even when the mouse is
  elsewhere, so the paint picture shows the brush.
- `pyobjc-framework-Quartz` is listed as a macOS requirement (window-only
  screenshots need it).

## 0.3.0 - 2026-09-02 (research release)

Requested: a dashboard that supports research, not just play; graphs that
prove a network is learning the right behaviours; the ability to answer a
reviewer's questions and toggle the answers; well-formatted code; one PNG
per chart; a changelog; tributes that know who is left.

### Added
- `hunger_games/research/`: `telemetry.py` (actions against thirst, hunger,
  health, danger, field size and position; consumption timing; deaths by
  cause; survival after injury), `plots.py` (one PNG per chart: the chapter 3
  charts, death and position heatmaps, armed-versus-unarmed heatmaps, instinct
  curves, fight-or-flight by health, proximity against tributes remaining,
  action distribution over training, resource levels at death, training
  curves, timing, and a growing-curve GIF), `experiments.py` (parameter sweeps
  over any config field, dotted for nested ones, writing
  `results/<name>_<timestamp>/` with `config.json`, `results.csv`,
  `summary.json` and `plots/`).
- `hunger_games/training/reinforce.py`: REINFORCE with a learned value
  baseline in plain numpy, with a configurable `RewardConfig`, held-out
  validation seeds, and per-epoch policy loss, value loss, entropy, training
  and validation reward, survival, win and kill rates, timing and behaviour
  telemetry. `training/runs.py` writes any trainer's run folder.
- `hunger_games/brain/mlp.py`: a multi-layer perceptron with forward caching,
  backpropagation for every activation, an Adam optimiser, and the flat
  genome interface. `NeuralBrain` now wraps it and records its last chosen
  action and probabilities.
- `Game.decision_hooks` and `Game.tick_hooks` for research instrumentation.
- Field knowledge from the cannon and the nightly sky: tributes know how many
  remain, the field's mean and strongest training score, and their own rank
  (`cannon_and_sky`, on by default). The perception vector grew to 50 values
  and every slot is named in `VECTOR_NAMES`.
- `experiments/run_ga.py`, `run_rl.py`, `run_sweep.py`: command-line research
  scripts in the style of a course project repository.
- Dashboard: responsive three-panel layout with a dark theme and tooltips on
  every control; a working transport bar (Play starts a game if none exists);
  a brush ring on the arena while painting; podium presets (edge ring, around
  cornucopia, random, two sides); tributes moved off the void when the shape
  or map changes; settings that regenerate the arena as soon as they change;
  a Network tab drawing the neural network as a node graph with live
  activations for the selected tribute and the inputs and outputs listed; a
  Train tab with a genetic/reinforce toggle, the reward function, live
  performance, stability and timing plots, and the champion's genes with the
  ones that changed since the previous step highlighted; a Charts tab with
  live behaviour charts; a Research tab for sweeps and chart exports.
- `pyproject.toml` with a strict ruff configuration; the whole codebase is
  formatted and lint-clean (`ruff format` and `ruff check`).
- `CHANGELOG.md` (this file) and `tests/test_research.py` (finite-difference
  gradient checks for every activation, telemetry, RL, sweeps, plots).
- `runner.py` can collect telemetry (`telemetry.json`) and `analyze` writes
  individual PNGs under `output/plots/` as well as the combined `report.png`.

### Changed
- `max_days` default 18 to 24 (a strict cutoff, as requested).
- The endgame instinct became a toggle (`endgame_instinct`, off by default).
  Measured over 20 seeded games: with neither the instinct nor the circle, no
  game ends with a victor even in 24 days; the slow circle alone gives 19/20
  victors with 4% game maker deaths; the instinct alone gives 18/20 with none.
- The game maker circle is on by default but much slower (`intervention_days`
  6, up from 3), and tributes perceive it closing before it reaches them.
- `SimulationConfig.to_dict_raw` tolerates configs pickled by older versions.
- `analyze` now also writes one PNG per chart and a death heatmap.

### Fixed
- A dashboard launched before a config field was added crashed its worker
  processes; the config copy now fills missing fields with defaults.
- The training progress bar showed 0/0 until the first generation finished.
- `--gamemaker` and `--sponsors` are now on/off flag pairs
  (`--no-gamemaker`, `--no-sponsors`) whose defaults come from the config,
  so the command line no longer silently overrides a config default.
- Behaviour telemetry recorded placement 0 for survivors because its hook
  fires before the game assigns final placings; it now computes the shared
  survivor placing itself.
- The README's calibration table is measured with the shipped defaults; the
  200-game dataset in `output/` was regenerated with them (196/200 victors,
  74% player-versus-player, 23% natural, 3% game maker).

## 0.2.0 - 2026-09-02 (dashboard release)

Requested: a game makers' dashboard so casual users can paint maps, edit
tributes, place loot, drag podiums, watch games slowly, train and watch
models, and export GIFs; rarer medkits with sponsor-style healing; no
reliance on the game maker circle; podiums in water; district colours and
male/female markers; every classic neural initializer.

### Added
- `hunger_games/ui/`: Dear PyGui dashboard (`app.py`), GUI-free state
  (`session.py`), paintable map with presets including the 75th games'
  island (`painter.py`), arena drawing and mouse mapping (`canvas.py`).
- `scenario.py`: painted map, hand-placed loot and an editable roster saved as
  JSON; `Game` accepts a `Scenario`.
- `recorder.py`: tick-by-tick recordings, replay files, GIF export from
  recordings; `renderer.py` restructured around `ArenaFigure`.
- `sponsors.py`: parachutes for tributes in need, weighted by training score,
  career district (1, 2, 4) and kills, plus a game maker favour bonus.
- `training/genetic.py`: a genetic algorithm with elites, tournament
  selection, uniform crossover, Gaussian mutation and parallel evaluation.
- `brain/initializers.py`: zeros, ones, constant, uniform, normal, Xavier,
  He, LeCun (uniform and normal), orthogonal, identity, sparse; five
  activations. `NeuralConfig` sets hidden layers, activation and initializer.
- `districts.py`: industries, the requested district colours, female circles
  and male squares; tributes have a sex and default names like "D4 Female".
- `gifts.csv` in batch output; `sex`, `favor`, `gifts_received` in
  `players.csv`.

### Changed
- Medkits are rare in both layouts (5% of the Cornucopia pile, 3% of ring
  stacks); wounds below half health bleed and cannot be rested off.
- The game maker circle defaulted to off; when on, tributes see it closing.
- Podiums may stand in water (`allow_water_podiums`).
- Starting bars use `start_*_min` settings instead of the chaos dial.
- `max_days` 14 to 18; the command line reads every default from the config
  class; `--no-gamemaker` became opt-in `--gamemaker`; `--no-sponsors` added.
- The thirst instinct gained a critical-need bonus (chapter 4's "insist on
  drinking") after tributes were found dying a median 4 cells from water.

## 0.1.1 - 2026-09-02 (documentation release)

Requested: a README that lists every command and where every default came
from, and an in-depth Markdown page for every Python file including tests.

### Added
- `docs/` with one page per source file, a docs index, and `docs/output.md`.
- README command reference and tables of every default with its source.

### Fixed
- The game bookkeeping test only exercised its fallback branch on a draw.

## 0.1.0 - 2026-09-02 (initial build)

Requested: a Hunger Games simulator from chapter 4 of the "Infinite Hunger
Games" video, in beginner-friendly multi-file object-oriented Python with a
comment on every line, real Perlin noise, a brain layer deep enough to swap
in learning agents later, and a grid large enough to render.

### Added
- `config`, `noise` (Perlin with octaves and rank equalisation), `terrain`,
  `resources` (Cornucopia and ring layouts), `arena` (round or open field,
  breadth-first distance maps), `actions`, `perception`, `brain/` (interface,
  voting brain, random brain, neural brain), `player`, `gamemaker`,
  `records`, `game`, `runner` (parallel batches to CSV), `renderer`,
  `analysis` (the chapter 3 charts), a command line, and a test suite.
- Calibration against chapter 3 of the video: the Cornucopia layout
  reproduces the day-one bloodbath and the video's method split; the ring
  layout produces the flatter curve chapter 2 argues for.
