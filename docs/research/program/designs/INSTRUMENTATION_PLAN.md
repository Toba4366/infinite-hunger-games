# Training instrumentation plan (the owner's item 8, 2026-12-25)

Status: PROPOSAL. It needs the owner's approval before any code is written, because it touches three or more files and
changes what a run folder holds (`.claude/rules/planning-gate.md`). Nothing in `hunger_games/` was changed to write it.
Everything below about the current code was read from the files named; where a number is an estimate it says so.

## 1. What the trainer records today

**Per iteration (one row of `runs/<ppo_stamp>/learning.json`).** An iteration is one PPO update: collect games, update,
validate. The row is `IterationStats.to_row()` (`hunger_games/training/common.py`) with the trainer's extras flattened
in as `extra_*` (`_record_iteration`, `hunger_games/training/reinforce.py` about line 605). A real row
(`results/f_s128_s42_*/runs/ppo_20261224_030453/learning.json`, 990 rows, 1.1 MB) holds:

- Outcomes: `mean_score`, `best_score`, `win_rate`, `kills`, `copy_kills`, `hunt_rate`, `loot_rate`, `mean_length`,
  `val_score`, `val_win_rate`.
- Curriculum: `stage`, `opponents`, `lesson`, `judged_metric`, `judged`, `judged_bar`.
- Learning: `entropy` (mean over the update's minibatches), `extra_policy_loss`, `extra_value_loss`,
  `extra_normalised_entropy`, `extra_learning_rate` (the policy rate the iteration used), `extra_kl` (null unless
  `target_kl` is set), `extra_update_epochs` (passes completed), `extra_early_stopped`, `extra_morph_kl`,
  `extra_hidden_layers`.
- Spend: `seconds`, `cumulative_seconds`, `memory_mb`, and since 0.12.3 `extra_game_ticks` (environment steps of the
  training games), `extra_learner_decisions` (learner interactions) and `extra_validation_game_ticks`.
- Event-like extras, present only on some rows: `extra_confirmation` (stage, wins, games, needed, p, alpha, passed),
  `extra_criterion_confirmation` (the final win criterion's batch), `extra_retention` (one entry per passed lesson).

**Per run.** `history.json` (older `EpochStats` rows with their own `cumulative_seconds`), `events.txt` (text: rollout
lines, "new best", confirmation results, "promoted ... (patience ran out)", "retention ..."), `verdict.json` (criterion,
`train_seconds`, `failed_lessons`, `stalled`, all confirmations, learners), `config.json`, `champion.json`,
`complete.json` (hashes). `runs.py` `save_run` writes them atomically.

**Derived after the fact, not recorded by the trainer.** `promotions/promotions.csv` is built by
`experiments/analyze_promotions.py` from the learning rows and events (entered, iterations, first_candidate, attempts,
confirmed, expected_lucky, exit = merit / patience / still there, skill_at_exit, bar, chance). So today "was this
promotion forced" is reconstructed, not logged.

**Two clock facts that matter.** `cumulative_seconds` in `learning.json` is a running sum of per-iteration `seconds`,
and that `seconds` is measured before the confirmation batch and the retention panel run. In the example run it ends at
3951 s while `history.json` (wall clock from the run's start) ends at 4009 s, and `train_seconds` is 4012 s: about 1.4
percent of the wall time is spent outside the per-iteration number. Both clocks are `time.time()`, which keeps
counting while the machine sleeps; this is why O4 needed the external sleep correction. `time.monotonic()` on this
platform is `mach_absolute_time()` (checked with `time.get_clock_info`), which I expect not to advance during sleep; that
must be verified once by a short sleep test before the recorded field is trusted (section 5).

## 2. Item by item

Cost is per iteration, against an iteration of about 2 to 4 s (the example run: 4012 s over 990 iterations, with
128 games and roughly 21,700 training rows an iteration). "Can it change training" asks whether recording touches
`self.rng`, the order of optimiser steps, or any value the update reads. Every item below reads values the trainer
already computes, or reads parameters and never writes them, so the answer is no; the proof is the test in section 5.

| # | Item | Today | Where it is computed | Cost | Changes training? |
|---|---|---|---|---|---|
| 1 | Effective learning rate | Recorded (policy rate, `extra_learning_rate`). Partly: the value rate is `value_lr * factor`, not stored; a floor is not in the code at all (`lr_min` only serves linear and cosine) | `step_epoch`, after `scheduled_learning_rate` | none | No |
| 2 | Floor activation and duration | Missing, and no floor exists yet. Whether a floor of 1e-5 .. 1e-4 would bind can be computed now from recorded rates and the lesson clock (RQ-080's "check how often they would bind") | With the floor feature: `lr_unfloored`, `lr_floor_active` beside the rate; duration is a run-length of the flag | none | No |
| 3 | Recovery interventions | Missing; no restart or damping code exists. Promotion resets are visible only as a rate jump | A `lr_event` field (null, "promotion_reset", "restart", "damp") written wherever a future schedule changes the rate | none | No |
| 4 | Time since last promotion | Partly: the curriculum keeps `iterations_in_stage` but it is not stored; derivable from `lesson` changes | `Curriculum.iterations_in_stage` read in `_record_iteration`; add the patience left | none | No |
| 5 | Time since meaningful improvement | Missing. `_since_best` exists (the plateau clock for growth, based on the champion key) but is not stored, and "meaningful" is undefined | Store `since_best` and the raw ingredients now (the judged value each iteration, already recorded, and the best-so-far judged value in the lesson). No derived `since_best_judged`: the retrospective (analyses/RETRO_CURRICULUM_OPT.md) found the best-so-far stagnation rule non-selective (58.7% of schedule updates counted as stagnant), so the derived signal is defined only after the stagnation redesign | microseconds | No |
| 6 | Environment and learner transitions | Recorded for training and validation (0.12.3). Missing: confirmation, retention and tournament games; cumulative totals (derivable) | `play_confirmation` and the retention panel already hold the episodes; sum `game_ticks` before discarding them | microseconds | No |
| 7 | KL divergence | Partly: only when `target_kl` is set, only the value after the last completed pass, not per pass. In the 6F cells it is null | `PPOTrainer._update`; per-pass KL by the existing `_batch_kl` | one forward pass over about 21,700 rows per pass; my estimate is 10 to 30 ms, so 1 to 3 percent for four passes (to be measured). A fixed first-2048-rows subsample cuts it to under 0.3 percent | No (forward pass only; no draws) |
| 8 | Entropy | Partly: the mean over the minibatches during the update, mixed old and new policy | `_update`: entropy of the old policy on the batch (the softmax is already computed for `old_log_probs`) and of the new policy after the last pass | with the KL pass, or one extra softmax | No |
| 9 | Gradient norms, before and after clipping | Missing. `_clip` already computes the norm and discards it, and is called per minibatch (`ppo.py` lines 150 and 155, policy and value), so the norms are aggregated over many calls per iteration | `ReinforceTrainer._clip`: keep pre-clip norm, post-clip norm (`min(norm, max_grad_norm)`), and whether it clipped; aggregate over minibatches as mean, max, clipped share; policy and value separately | a few float operations per minibatch | No (read-only; the returned gradients are unchanged) |
| 10 | PPO clip fraction | Missing | `_update`: share of rows with `abs(ratio - 1) > clip_ratio`, already computable from `ratio`; also the mean `old_lp - new_lp` | one comparison per minibatch | No |
| 11 | Completed optimiser epochs | Recorded (`extra_update_epochs`, `extra_early_stopped`) | Already in `update_extras` | none | No |
| 12 | Evaluation and confirmation opportunities | Partly: each iteration is one validation; confirmations are in rows with wins, games, needed, p, alpha; "first_candidate" and "attempts" are reconstructed in the CSV. Missing: the window state each iteration (full, count against needed, games) and the confirmation game cost | `Curriculum.observe` has `wins`, `needed`, `games`, `good_enough`; store them in `last_judged` style | none | No |
| 13 | Forced and successful promotions | Partly: event text "(patience ran out)", `failed_lessons` in `verdict.json`, `exit` in the CSV. No structured record on the row | `_record_iteration`, where `promoted` is known: write `promotion = {from, to, how: earned/forced, forced_after_failed_batch, iterations_in_lesson, batches_tried, ticks_in_lesson}` into the row's extras | none | No |
| 14 | Retention of previous competencies | Partly: `retention_games` panel after each promotion, 5 games per passed lesson, judged against the lesson bar, with the champion policy, not the policy that continues training | `_measure_retention` (off by default; the 6F runs show it on, 5 games). Size and policy are configuration, not new code | `retention_games` times lessons passed per promotion; about 24 promotions a run | No if the games use fixed seeds (they do: `validation_seed + 1000`); must be tested |
| 15 | Sample and compute spend | Partly: training and validation ticks and decisions; wall `seconds` for the iteration without the confirmation and retention time; no phase split; no sleep-free clock; tournament ticks and time not in the trainer's record | Phase timers in `step_epoch` and `_record_iteration`: collect, update, validation, confirmation, retention, curriculum, each as `time.time()` and `time.monotonic()`; the tournament in `research/comparison.py` | a dozen clock reads | No |

Not proposed: worker CPU seconds. The worker pool is persistent, and `resource.getrusage(RUSAGE_CHILDREN)` only counts
reaped children, so it would be wrong. Wall plus the monotonic clock is the honest pair.

One more cheap and useful addition (not on the owner's list): the size of the actual parameter step,
`norm(genome_after - genome_before)`. The trainer already copies the genome every iteration (`self.policy.genome().copy()`, `reinforce.py` about line 1025), but that
copy is taken after the update. The step needs the previous iteration's genome, so the trainer must keep one extra
copy from the last iteration (one array copy per iteration, still negligible). It measures the realised step that the rate, clipping and Adam jointly produce.

## 3. Priority

How many of the open questions each item serves, and what it costs. Questions: forced promotions and patience (RQ-079), learning-rate floors (RQ-080), lesson-specific decay (RQ-081),
promotion resets and recovery (no RQ number checked here), the batch-by-schedule interaction (RQ-082, RQ-083 and
the owner's item 4), H-083 (window-to-batch gap), and batch and target-KL joint adaptation.

| Tier | Items | Why | Cost |
|---|---|---|---|
| 1, do first | 6 (all-phase transitions), 15 (phase and sleep-free clocks), 4, 12, 13 (curriculum clocks and a structured promotion record), 9 (gradient norms), 10 (clip fraction), 11 | Serve nearly every question: sample-matched comparisons need total spend; patience and forced-promotion questions need the structured record; the floor and recovery questions need the norms and the realised step to say whether the rate is what limits learning | Effectively zero (existing values, a few clock reads) |
| 2 | 1, 2, 3 (rate, floor, intervention fields), 5 (improvement clock), 8 (entropy before and after) | Needed the moment a floor or a recovery schedule exists; the fields can be reserved now at no cost | Zero; entropy shares the KL pass |
| 3, measured first | 7 (KL every pass, with `target_kl` off) | Needed for the batch and target-KL questions and to see whether a batch of 128 moves the policy further per update. Costs one forward pass per pass | 1 to 3 percent estimated; subsample if over budget |
| 4, separate switch | 14 (larger retention panels), H-083 probes | Retention is a configuration change, not code. H-083 needs a 60-game batch replayed at un-triggered iterations (the plan in `HYPOTHESES.yaml`): at 60 greedy games per probe that is a large cost, so it is a sampled probe (for example every 20th iteration) on its own switch, off by default, with seeds from a probe-only range so it cannot touch `self.rng` or the confirmation seeds | Large; sized at design time |

Retrospective use of existing data: items 1 to 3 as "would it bind" and the time-since clocks can be computed today from
the 32 6F and 32 6D folders (rate, lesson column, judged column). Items 9, 10 and per-pass KL cannot; they exist only
from new runs.

## 4. Design

**Switch.** One field on the RL configuration (`RLConfig` in `reinforce.py`): `instrument: str = "basic"`, with three
values. `"off"` writes exactly today's rows. `"basic"` adds the tier 1 and 2 fields (cost effectively zero). `"full"` adds
the per-pass KL and entropy pass (tier 3). The H-083 probe has its own integer field (`probe_every`, default 0).

The default is the owner's decision. Recommendation: the default stays `"off"` until the owner approves. Option for the
owner: default `"basic"` on, justified only by a measured overhead under 0.5 percent of iteration time against `"off"`
(section 5), with `"full"` opt-in until under 3 percent. Either way the change adds one config key and about 35 columns
per row (`learning.json` 30 to 40 percent larger, estimate). No value in the README defaults table changes.

**Does the new key disturb frozen 6F records? (checked in the code.)** The manifest (`hunger_games/research/manifest.py`)
expands to command-line flags and hashes the manifest file's bytes (`file_sha256`); a new code default does not alter
those bytes, so the frozen manifest hash and its expansion are unchanged. A run's `runs/*/config.json` is
`asdict(trainer.settings)` plus the simulation config (`runs.py`), so a new `RLConfig` field does add a key there, and any
hash of that file taken on new code differs from 0.12.3. The 6F analysis script reads these files
(`analysis.py` lines 127 to 130): I did not verify whether it compares keys strictly, so that must be tested before use.
The calibration reproduction compared 27 learning columns, which `"off"` leaves identical and `"basic"` leaves
unchanged while adding columns; the check should be rerun, ignoring the extra columns by name.

**Timing and the 6F stage order.** Phase timers add clock reads and would alter O4 (hours to criterion) slightly. A stage 2
O4 comparison against 0.12.3 stage 1 cells would be affected. So the instrumentation must not ship between stage 1 and
stage 2 of 6F, or stage 2 must run on the stage 1 version (0.12.3).

**Format.** Keep the 0.12.3 convention: flat scalar columns prefixed `extra_`, so every existing reader
(`analyses/scripts/retro_learning/load.py`, the 6F analysis, `analyze_promotions.py`) keeps working. Names (draft):
`extra_grad_norm_policy_{mean,max,clipped_share}`, `extra_grad_norm_value_{mean,max,clipped_share}`,
`extra_clip_fraction`, `extra_approx_kl_batch`, `extra_kl_by_pass` (list), `extra_entropy_before`, `extra_entropy_after`,
`extra_param_step_norm`, `extra_value_learning_rate`, `extra_lr_unfloored`, `extra_lr_floor_active`, `extra_lr_event`,
`extra_iters_in_lesson`, `extra_patience_left`, `extra_since_best`, `extra_best_judged_in_lesson`, `extra_window_wins`,
`extra_window_needed`, `extra_window_games`, `extra_confirm_ticks`, `extra_retention_ticks`, `extra_t_collect`,
`extra_t_update`, `extra_t_validate`, `extra_t_confirm`, `extra_t_retention`, `extra_t_curriculum` (wall seconds), the
same with a `_mono` suffix for the monotonic clock, and `extra_promotion` (a nested record on promotion rows only,
like `extra_confirmation`). Cumulative totals are not stored; they are sums a reader takes.

**Schema version.** Each run's `config.json` gets `"instrumentation": {"schema": 1, "level": "basic"}`, and
`verdict.json` repeats it. A reader that finds neither treats the run as schema 0 (everything up to 0.12.3). The version
number is for the file layout; the level says which fields exist. Adding fields later bumps the schema; renaming or
removing one is not allowed within a schema (it needs a new one and a converter). `complete.json` is unchanged: its
hashes cover whatever files exist.

**Old folders.** One loader function in a shared analysis helper (the existing `retro_learning/load.py` is the natural
home) returns every new column as NaN or None when absent and adds a boolean `has_<group>` so a script can say "not
recorded" rather than "zero". A script that needs a missing field must fail with the schema message, not default to
0, which would turn "not recorded" into "no clipping". Retrospective fills (the lesson clock, the would-bind flag) are
computed by the loader from old columns and marked `derived`, so they are never mixed with recorded values in a table.

**Run folder shape.** No new required file. The optional `probe.json` appears only when `probe_every > 0`. The number
of columns in `learning.json` grows (about 35 more per row; my estimate is 30 to 40 percent more bytes, so about 1.5 MB
for a 1,000-iteration run, to be measured). Because the folder gains optional fields and a config key, this is a shape
change under the planning gate.

## 5. Tests, docs, overhead measurement

**Tests (new, `tests/test_instrumentation.py`, page `docs/tests/test_instrumentation.md`).**
1. Bit-identical training: the same seed, a 12 to 20 iteration PPO run on a small curriculum, three times with
   `instrument` equal to `"off"`, `"basic"`, `"full"`. Compare the champion genome hash, the final genome, every
   learning column that exists under `"off"`, the event text without timestamps, and the RNG state afterwards
   (`self.rng.bit_generator.state`). All must be equal. Include a run with `target_kl` set (so the existing KL path and
   the new per-pass KL meet) and one with `lr_schedule="lesson"`.
2. The existing golden hashes (`tests/test_ppo_options.py`, `HG_GOLDEN_FULL=1`) still pass unchanged.
3. Schema: every documented field is present at its level and absent below it; types are numbers or None; the
   `instrumentation` key is in `config.json` and `verdict.json`; a row written at `"off"` equals the 0.12.3 row key for
   key.
4. Old folders: the loader reads a checked-in miniature 0.12.3 `learning.json` fixture, returns NaN for every new
   column, and a script that requires a new field raises the schema error.
5. Arithmetic: clipped share against a hand-built gradient list; clip fraction against a hand ratio vector; the phase
   timers add up to within a tolerance of the iteration wall time; the monotonic clock does not advance across a
   mocked sleep.

**Files that change (so three or more).** `hunger_games/training/reinforce.py` (config field, phase timers, promotion
record, clip norms), `hunger_games/training/ppo.py` (clip fraction, per-pass KL, entropy), `hunger_games/training/common.py`
(window state in `Curriculum.observe`, confirmation ticks), `hunger_games/training/retention.py` only if retention ticks
are summed there, `hunger_games/training/runs.py` (schema key), the loader helper, the new test file.
**Docs pages:** `docs/training/reinforce.md`, `ppo.md`, `common.md`, `runs.md`, `retention.md` if touched, the loader's page,
`docs/tests/test_instrumentation.md`, and a row in `docs/README.md`. `README.md` only if the default is on and the
run-folder description lists the learning columns. **CHANGELOG** (Unreleased, Added): the fields, the level switch, the
schema number, the measured overhead and the bit-identity result; Changed: `config.json` gains the `instrumentation` key.
A version bump (0.12.4 or 0.13.0) is the owner's call; stage 2 should run on code whose identity test has passed, and
the calibration note's reproduction check (27 learning columns exact) should be repeated on the new version.

**Overhead measurement plan (for the Engineering Excellence lane; run only when no experiment shares the machine).**
1. Confirm the machine is quiet (no training process; record the load average before and after).
2. Fixed config: PPO, 128 games per update, the lesson schedule, seed 42, 30 iterations after 3 warm-up iterations
   (the calibration note's quiet profile used 30 iterations).
3. Arms `"off"`, `"basic"`, `"full"`, each run five times, order randomised in blocks so drift does not line up with an
   arm. Report per-arm mean and standard deviation of the iteration seconds and of the update phase alone, the median
   ratio to `"off"` with a bootstrap interval over the five runs, and the size of `learning.json`.
4. Pass line: `"basic"` within 0.5 percent of `"off"` (and no larger than the run-to-run spread), `"full"` within 3
   percent. If `"full"` fails, switch the KL pass to the 2048-row subsample and re-measure.
5. One extra check: a 60-second sleep test confirming that the monotonic reading does not advance while the machine
   sleeps and the wall reading does. Run it only if the owner accepts a short sleep.
6. Confirm the seconds the phase timers report sum to the iteration's wall time.
The sample is small (five runs per arm), so the interval is wide; a result inside the spread is reported as "no
overhead distinguishable from noise", not as zero.

## 6. Effort

Estimates in focused working time, one person: tier 1 and 2 fields, switch, schema and loader about 1.5 days; tests
about 1 day; docs pages and changelog about 0.5 day; the review cycle the project requires (independent review,
cross-check) about 0.5 day; per-pass KL and entropy and its overhead measurement about 0.5 day. Total about 4 days,
plus about 1 machine-hour for the overhead plan. The H-083 probe is a further 1 to 2 days and its own approval, because
its cost can double the training time of the runs that use it.

## 7. Proposal to the owner (needs approval before code)

1. Approve the field list in section 4 and the three levels; decide the default (my recommendation: `"off"` until
   approved; default-on `"basic"` is an option once its overhead is measured).
2. Approve the schema rule: new fields only, schema number in `config.json`, old folders read as "not recorded".
3. Decide the version bump (0.12.4 or 0.13.0). The instrumentation must not land between 6F stage 1 and stage 2, or
   stage 2 must run on 0.12.3 (O4 comparability). Stage 2 on 0.12.3 cannot record gradient norms, clip fraction or phase
   clocks, and that cannot be recovered later.
4. Decide on the H-083 probe: separate approval.
Nothing here launches an experiment or changes a default value.

## Proposed registry changes (for the lead to apply; not applied here)

- RESEARCH_ROADMAP.md: a maintenance item "Training instrumentation (schema 1)", dependency of the floors, recovery and
  patience experiments, cost about 4 working days and about 1 machine-hour.
- RESEARCH_DECISIONS.md: entry "instrumentation default and version", marked for the owner.
- RESEARCH_QUESTIONS.yaml: a note on RQ-079, RQ-080 and RQ-081 that their mechanism fields (gradient norm, realised step,
  clip fraction) are recorded only from the instrumented version; earlier runs answer them only through the retrospective
  lesson-clock and would-bind fields.
- COMPUTE_BUDGET.md: about 1 machine-hour for the overhead measurement.
