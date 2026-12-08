# Experiment 6, stages 6D and 6E: naming the arms before the fresh seeds are touched

**Status: proposal, evidence grade design.** Pending the lead's and the owner's approval. Written 2026-12-08 by the
design role while stage 6A was running (main at `5989356`, release 0.12.1); nothing in this document has run, no
file under `experiments/manifests/` has been created, and no seed of S2 has been used by anything. The two YAML
blocks below are drafts to be copied into manifest files only after the decision point of section 4 is written to
[../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md).

The parent design is [EXP6_DESIGN.md](EXP6_DESIGN.md) (sections 1.4, 1.6, 1.7, 2.4, 2.5, 3 and 4); the compute
plan is [../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) (plan A, section 3.1; the measured costs, section 6.1); the
manifest format is [../../manifest.md](../../manifest.md). This document adds what those leave open: the exact
rule that turns S1 results into S2 arms, the arm names, the hours on the measured costs, the manifests, and the
fallbacks. It changes no hypothesis, outcome, seed set or success criterion of the parent design.

## 0. The S1 data the rule will be applied to

The control arm of 6A to 6C is five runs: the four archived 5b `batch64` cells (seeds 16, 19, 20, 21; approved for
reuse with conditions in [EXP6_CONTROL_REUSE.md](EXP6_CONTROL_REUSE.md)) and `control_s22`, finished 2026-12-08
01:55 (`results/exp6a_target_kl.ledger.json`).

| Seed | Solo wins of 75 | Criterion | Entered beat 23 at | Source |
| --- | --- | --- | --- | --- |
| 16 | 11 | no (cap) | 2,362 | `docs/results/batch64/cells_batch64.csv`; the ledger under `docs/results/batch64/cells/batch64_s16/promotions/` |
| 19 | 9 | no (cap) | 2,566 | same, `_s19` |
| 20 | 5 | 1,808 | 1,710 | same, `_s20` |
| 21 | 12 | 2,836 | 1,745 | same, `_s21` |
| 22 | 4 | no (cap) | 2,566 | `results/control_s22_20261207_233152/summary.json` and `promotions/promotions.csv` |

Control mean solo wins over S1: **8.2** (41 of 375). Sample sd over the five runs: **3.56** (95 percent chi-square
interval 2.1 to 10.2). Criterion events: 2 of 5.

**Rule 4 of the design (section 3) is checked here and does not fire.** The design planned 6D at eight seeds a cell
on an sd of 3.1 from four runs and said to escalate to twelve seeds a cell if the sd re-estimated from all control
runs exceeded 4.0. At 3.56 the eight-seed design stands. By the same exact noncentral-t method as
`EXP6_STATS_REVIEW.md` section 1.2 (not the sd ratio of 1.15, which only approximates it): a 6D main effect of
about **3.6 wins** at alpha 0.05 and **4.3** at the Holm level 0.0167 (the design's 3.2 and 3.6), an interaction
of about **8.6 wins** (the design's 7.1 to 7.5), and a 6E difference of about **5.4
wins** at alpha 0.05 (the design's 4.7). The practical threshold stays 5 wins of 75. The interaction of 6D
therefore remains detectable only when it is larger than the main effects the stage is built to find; the design
already says a small interaction will be reported as inconclusive, and that limitation is now a little wider.

## 1. The decision rule: from 6A, 6B and 6C to 6D's factor levels

This is the rule of the design's section 2.4 made exact, fixed before any S1 treatment result is known (at the time
of writing one treatment cell, `k_strong_s16`, is running and none has finished). The rule is applied once, at the
decision point after 6C's last cell and after the two preconditions of section 4.1, by the lead, and its inputs and
output are written to the decisions file before any S2 cell starts.

**Ranking statistic** (design 1.7): a level's mean solo tournament wins over its five S1 runs; ties broken by the
lower restricted mean iterations to the criterion at 3,150 (Kaplan-Meier, censored at the cap). The control's
statistic is 8.2. **New in this proposal, not in the design:** a tie on both statistics would be broken by the fewer
forced promotions summed over the five ledgers. Design 1.7 names only the two statistics above; this third
tie-breaker is an addition made after one treatment cell started and needs the lead's approval before the decision
point, or is dropped (a two-way tie at five seeds is unlikely).

**A\*, the 6A factor.** Of `k_strong` (target_kl 0.011) and `k_mild` (0.0145), the level with the higher ranking
statistic, provided that statistic is strictly greater than 8.2. If neither exceeds 8.2, 6A is **null** and 6D has
no target-KL factor.

**S\*, the schedule factor.** The best of 6B (`linear`, `cosine`; both lr_min 1e-4, lr_horizon 3150) and the best
of 6C (`decay_fast` 0.005, `decay_slow` 0.001), compared with each other by the same statistic, provided the
winner's statistic is strictly greater than 8.2. If no schedule level exceeds 8.2, the schedules are **null** and 6D
has no schedule factor. 6B and 6C are one factor because a run has one `lr_schedule`; the two cannot be combined.

**The 2 x 2 and its collapses.**

| 6A | Schedules | 6D arms | Cells at 8 seeds | Plan A hours (cap figure) |
| --- | --- | --- | --- | --- |
| A\* found | S\* found | control, A\*, S\*, A\* + S\* | 32 | 128 |
| null | S\* found | control, S\* | 16 | 64 |
| A\* found | null | control, A\* | 16 | 64 |
| null | null | 6D is not run; section 4.3 | 0 | 0 (plus 6E's own control, 32) |

The hours are COMPUTE_BUDGET.md 3.1's 4.0 h a 64-game run at the cap (the "Branches" paragraph gives the 64 h and
216 h totals). On the measured 2.40 h of `control_s22` (section 6.1) the same cells cost 77, 38 and 38 h.

**What the rule does not do, on purpose.** It picks on the point estimate of competence, as the design wrote it,
not on a significance test: a screening stage at five seeds detects only 6.3 wins (design 1.6), so requiring
significance would make 6D almost impossible to reach. It does not pick on the efficiency primary, because 6D's
analysis measures the restricted mean criterion time of every arm anyway and the owner asked for the two primaries
to be reported apart. A level that ranks above the control on wins and below it on the criterion time is still
chosen; the decision entry says so when it happens, and the 6D write-up reports both.

**Not changed after seeing data.** Any change to this rule, to the levels, to S2 or to the success criteria after an
S1 treatment result is known is escalated to the owner, per the charter and design 1.7.

## 2. Stage 6D on S2

### 2.1 Arms, seeds, cells

- Seeds S2 = 23, 24, 25, 26, 27, 28, 29, 30 (design 1.2; no folder under `results/` carries one of them, re-checked
  2026-12-08 over the 179 run folders: the seeds in the folder names are 0, 1, 16, 19, 20, 21 and 22).
- Group names: `d_control`, `d_kl`, `d_sched`, `d_both`; cell names `<group>_s<seed>`, so `d_control_s23` to
  `d_both_s30`. The `d_` prefix keeps the S2 control apart from `control_s22` in `results/` and lets 6E find a 6D
  cell by name (section 3.4).
- Every cell is new, on one code version for the whole stage. The design's rule of one setting per `--cold-set`
  holds: `d_kl` adds `target_kl`; `d_sched` adds the two or three keys of S\*; `d_both` adds both sets.
- Launch in seed blocks: `python3 experiments/orchestrate.py <manifest> --only d_control_s23 d_kl_s23 d_sched_s23
  d_both_s23`, then seed 24, and so on. The loader expands groups group-major, so a plain run would finish all eight
  controls before the first treatment cell; if the stage were cut short by the budget, a seed-major order leaves a
  balanced factorial at fewer seeds instead of two complete arms and two empty ones.

### 2.2 Hours

| Basis | Per 64-game cell | 32 cells | 16 cells | Source |
| --- | --- | --- | --- | --- |
| Plan A, cap figure (the manifest's `estimated_hours`) | 4.0 h | 128 h | 64 h | COMPUTE_BUDGET.md 2 and 3.1 |
| Measured, a cell that reaches the cap | 2.40 h | 77 h | 38 h | COMPUTE_BUDGET.md 6.1, `control_s22` |
| Uncertainty band on the cap figure | 0.75x to 1.5x | 96 to 192 h | 48 to 96 h | COMPUTE_BUDGET.md 3.3 |

The manifest keeps plan A's 4.0 h so its `budget.max_hours` equals the approved stage figure; the measured
projection is the expectation. A cell that stops on the criterion before beat 23 costs under 2 h (section 6.1), so
a lever that works shortens the stage. Watchdog: 12 h a cell, the design's figure for 64 games (three times the
4.0 h cap figure, five times the measured run); the 6A to 6C manifests' 18 h was set from the archived cells'
0.11.1 hours, which no longer apply.

### 2.3 Analysis, as fixed by the design

Two-way ANOVA on per-run solo wins (two main effects and the interaction, Holm over three tests), the same on the
restricted mean criterion time at 3,150, pooled Fisher tests against `d_control` (descriptive, per design 1.5), the
Kaplan-Meier curves and the ladder climb (design 1.7). The population tournament's chance line is 0.25, the code's
line (6 copies in a 24-tribute field; RESEARCH_DECISIONS.md 2026-12-07 late, erratum pending the owner), and the 6D
page must not repeat 0.207. The runner does not write behaviour vectors: `control_s22`'s folder has no
`behaviour/`, and the only writer is `experiments/analyze_behaviour.py` (its docstring: "writes <run>/behaviour/").
The archived `batch64` cells have one because that script was run on them afterwards; RETRO_BEHAVIOUR.md's
engineering note says the frontier has vectors for 8 of 44 cells and that experiment 6's orchestrator should include
it. So H-085's 64-game kind question needs the hook: both draft manifests below add
`python3 experiments/analyze_behaviour.py {run} --workers 6` to `analysis.after_cell`. The frozen 6A to 6C manifests
do not have it (their `after_cell` is `analyze_promotions.py` and `analyze_retention.py` only), so their vectors
must be taken by hand after each cell, with the same command.

### 2.4 Draft manifest, 6D full factorial (placeholders in capitals)

The 0.12.1 loader's budget vocabulary is `max_hours`, `max_concurrent`, `max_hours_per_cell`, `min_free_gb` and
nothing else ([../../manifest.md](../../manifest.md), "Every key above is the whole vocabulary"), so the block as
written loads on 0.12.1. The 0.12.2 variant is the one marked line.

```yaml
# Experiment 6D: the 2 x 2 factorial of the 6A winner and the schedule winner on the fresh seeds S2.
name: exp6d_interaction
description: >
  Cold PPO at 64 games per update on the combat lessons, 150 + 3,000 iterations, the 0.11.1 rules, seeds 23 to 30
  (S2, never used before this stage). Arms: a fresh control; A_STAR, the 6A level chosen by the rule in
  EXP6_DE_PLAN.md section 1; S_STAR, the schedule level chosen by the same rule; and both together. Primary
  outcomes and analysis: EXP6_DESIGN.md 1.3, 1.7 and 2.4 (two-way ANOVA, Holm over three tests). Cost: 32 cells at
  plan A's 4.0 h cap figure, 128 h; the measured whole-run cost on 0.12.1 is 2.40 h a cell (COMPUTE_BUDGET.md 6.1),
  so about 77 h are expected. Levels and the manifest's sha256 are recorded in RESEARCH_DECISIONS.md before the
  first cell runs.

base:
  methods: ppo
  curriculum: lessons_combat
  iterations: 150
  extend_iterations: 3000
  games: 75
  workers: 6
  lesson_patience: 1000
  cold_set: {episodes_per_epoch: 64, entropy_bonus: 0.001, retention_games: 5}
  config: {reward.discount: 0.995}
  flags: --until-win 0.5 --window 5 --min-free-gb 5

# S2, the confirmatory seeds (EXP6_DESIGN.md 1.2 and 4).
seeds: [23, 24, 25, 26, 27, 28, 29, 30]

groups:
  d_control:
    role: control
    estimated_hours: 4.0
  d_kl:
    role: treatment
    cold_set: {target_kl: A_STAR}            # 0.011 (k_strong) or 0.0145 (k_mild), from the decision entry
    estimated_hours: 4.0
  d_sched:
    role: treatment
    # One of the two shapes below, copied from the winning 6B or 6C manifest; delete the other.
    cold_set: {lr_schedule: S_STAR_SHAPE, lr_min: 1e-4, lr_horizon: 3150}   # 6B winner: linear or cosine
    # cold_set: {lr_schedule: lesson, lr_lesson_decay: S_STAR_DECAY}        # 6C winner: 0.005 or 0.001
    estimated_hours: 4.0
  d_both:
    role: treatment
    cold_set: {target_kl: A_STAR, lr_schedule: S_STAR_SHAPE, lr_min: 1e-4, lr_horizon: 3150}
    # cold_set: {target_kl: A_STAR, lr_schedule: lesson, lr_lesson_decay: S_STAR_DECAY}
    estimated_hours: 4.0

budget:
  max_hours: 128
  max_concurrent: 1
  # Three times plan A's 4.0 h cap figure and five times the measured 2.40 h of control_s22: a time-based limit; a
  # kill marks the cell stalled and the retry policy reruns it once at the same seed. Progress-based detection is
  # TD-067. It never changes a result.
  max_hours_per_cell: 12
  min_free_gb: 5
  # progress_timeout: 900   # 0.12.2 VARIANT ONLY (MAINT_0122_PLAN.md 2.2): the 0.12.1 loader refuses this key.

retry:
  failed: true
  stalled: true

analysis:
  after_cell:
    - python3 experiments/analyze_promotions.py {run}
    - python3 experiments/analyze_retention.py {run}
    # The runner writes no behaviour vectors (RETRO_BEHAVIOUR.md, engineering note); this is H-085's hook.
    - python3 experiments/analyze_behaviour.py {run} --workers 6
  after_manifest:
    # --legacy so the four archived 0.11.1 controls under results/ are not listed as incomplete (TD-069).
    - python3 experiments/check_runs.py --legacy {results}

metadata:
  experiment: EXP6D-INTERACTION
  # RQ-057 is the registry's question for target-KL and the schedules; RQ-048 the batch question the campaign serves.
  questions: [RQ-048, RQ-057]
  registered: DATE_OF_THE_DECISION_ENTRY
  status: confirmatory
```

A collapsed 6D (one factor null) deletes the two groups that carry the null factor and sets `max_hours: 64`; the
description says which stage was null and gives its ranking statistics.

**Question ids, a debt item.** The frozen `exp6a_target_kl.yaml`, `exp6b_lr_schedule.yaml` and
`exp6c_lesson_reset.yaml` cite RQ-007, RQ-026 and RQ-032 beside RQ-048. In RESEARCH_QUESTIONS.yaml those are the
curriculum question, dense shaping toward water and grass, and the discount horizon; the registry's question for the
levers under test is RQ-057 ("Do target-KL early stopping and learning-rate schedules improve sample efficiency or
stability for cold PPO?"). The frozen manifests cannot be edited without changing their hash, so the mismatch is
recorded here as a debt item for the 6A to 6C write-ups, and the 6D and 6E drafts cite RQ-048 and RQ-057 (6E adds
RQ-006, the cold-start trainer settings question that names episodes per epoch).

## 3. Stage 6E on S2

### 3.1 The four budget bases, what each asks, what each confounds

The owner asked that equal updates, equal games, equal environment steps and equal wall clock be kept apart. The
design (1.4, 2.5) and THEORY_NOTES.md 3.1 and 3.2 already separate them; this section says for each what question it
answers and what it cannot settle. The arms are **b64**, 64 games per update (the 64-game cell of 6D's confirmed
configuration, reused; section 3.4), and **b128**, the same configuration with `episodes_per_epoch` 128, eight new
runs. Minibatch size stays 256, so 128 games mean about twice the minibatches, hence about twice the gradient steps,
per pass; that is part of what "a larger batch" means here (design 2.5) and is stated, not varied.

**Equal updates: b128 at 3,150 iterations against b64 at 3,150.** Question: does a larger batch per update produce
a stronger champion and a faster climb per update (H1)? This is the only reading with a tournament, because the
runner tournaments the final champion. Confounds: b128 has consumed about twice the training games (403,200
against 201,600 at the cap, COMPUTE_BUDGET.md 2) and 1.8 to 2 times the wall clock, so a win here could be bought
by samples or by compute, not by the batch as such; and the criterion is tested per iteration, so both arms have the
same number of confirmation opportunities while b128 arrives at each with twice the games behind it (the third
account of THEORY_NOTES.md 1.2).

**Equal games: b128 read at iteration 1,575 against b64 at 3,150 (1,575 x 128 = 3,150 x 64).** Question: is the
batch a sample-efficiency lever, or is the critical batch size already passed at 64 (H2)? Confounds: at 1,575 b128
has had half the updates and half the confirmation opportunities, which biases the criterion time against it; the
patience is 1,000 iterations, so b128's patience is worth 128,000 games against b64's 64,000; equal games is not
equal environment steps, because games on different lessons have different lengths (THEORY_NOTES.md 3.1); if S\* is
a horizon schedule (6B), b128 at 1,575 is halfway down its schedule while b64 at 3,150 has reached the floor, so the
reading compares two learning rates as well as two batch sizes (a 6C lesson schedule does not have this problem);
and there is no tournament at 1,575, so the reading is ladder and criterion only. The optional short arm of
section 3.3 removes the last confound at a cost.

**Equal environment steps.** Not measurable until the runner records steps (the design's 0.13 item). Report games
converted at 4,700 +/- 200 steps a full-field game and the per-lesson game lengths from the ledgers, as
THEORY_NOTES.md 3.2 recommends, and label the figure a conversion.

**Equal wall clock: b128 read at the iteration where its cumulative training seconds equal b64's total.** The design
fixed 1,725 iterations from the benchmark ratio 4.41 / 8.05; with per-lesson costs the matched iteration depends on
where each arm is on the ladder, and under the doubling assumption below it is close to the equal-games iteration
(1,575). Propose: report both the fixed 1,725 reading and a reading matched on the `cumulative_seconds` column the
runner writes in every learning row. Confound: wall clock on this machine carries whatever shared the CPU that week
(COMPUTE_BUDGET.md 6.1 records the perturbation to 6A); the launch-day `profile_training.py --quick` figure goes on
record as design 1.7 asks, and no wall-clock figure is compared with the archived cells (EXP6_CONTROL_REUSE.md,
condition 1).

### 3.2 Hours

**Assumption.** At six workers a 128-game iteration costs twice a 64-game iteration on the same lesson. The
benchmark's full-field ratio is 8.05 / 4.41 = 1.83 (fixed cost 0.66 s plus 0.058 s a game; COMPUTE_BUDGET.md 1); on
the small early fields the fixed share is larger and the ratio lower. The 60-game confirmation batches and the
six validation games do not grow with the batch, so doubling the measured per-lesson cost overstates them. The
factor 2 is therefore an upper figure and 1.83 a central one.

Measured per-iteration cost of `control_s22` by lesson at 64 games (COMPUTE_BUDGET.md 6.1): survive 2.42 s, survive
the rules 3.12, hunt 1 passive 1.46, hunt 1 aggressive 0.66, beat 1 1.54, beat 3 1.88, beat 7 2.66, beat 11 3.32,
beat 23 5.33. Weighted by that run's lesson durations (112, 5, 484, 5, 735, 201, 1,000, 24, 584 iterations;
`promotions.csv`) the training time is 8,359 s = 2.32 h, which matches the ledger's 2.32 training hours; the
run's other 0.08 h is tournaments and the report.

| Reading | Iterations | Per b128 cell | 8 cells | Note |
| --- | --- | --- | --- | --- |
| Equal updates, control's lesson path, factor 2 | 3,150 | 2 x 2.32 + 0.08 = **4.7 h** | **38 h** | the expectation |
| Same, factor 1.83 | 3,150 | 4.3 h | 35 h | |
| Upper bound: every iteration at beat-23 cost | 3,150 | 3,150 x 10.66 s = 9.3 h | 75 h | a run that climbs fast and sits on beat 23 |
| Plan A figure (full-field benchmark, the manifest's estimate) | 3,150 | 7.3 h | 58 h | COMPUTE_BUDGET.md 2 and 3.1 |
| Equal-games reading | 1,575 | no extra cost: a row of the same run | 0 | |
| Optional short arm, section 3.3, factor 2 | 1,575 | 2 x 0.72 + 0.08 = 1.5 h (upper 4.7 h) | 12 to 37 h | not in plan A |

The 0.72 h is `control_s22`'s training time through iteration 1,575 (its first six lessons, 1,542 iterations, plus
33 of beat 7: 2,594 s). The manifest keeps plan A's 7.3 h so the stage's `max_hours` is the approved figure; the
expectation is 38 h. Watchdog 21 h a cell (design 1.7's figure for 128 games), which is above the 9.3 h upper bound.

### 3.3 Optional: a tournament at equal games

The design says the tournament comparison is at equal updates only. An eighth-seed arm `e_b128_short` with
`iterations: 150, extend_iterations: 1425` (1,575 in all) would tournament a champion trained on exactly the
control's games and answer H2 on competence as well as on the ladder. It costs 12 to 37 h not in plan A, and it
is a different run, not a checkpoint of `e_b128` (the extension restarts nothing, but a shorter cap changes where
the schedule's horizon falls and when the patience fires). Proposal: offer it to the owner as a use of the hours
6A to 6C are projected to leave unspent (COMPUTE_BUDGET.md 6.1: 75 to 90 h against 120 h planned), decide before 6E
launches, and if taken add it to the 6E manifest before the hash is recorded. It is not in the draft below.

### 3.4 The 64-game arm and 6E's base configuration: the rule

Design 2.5: 6E's base is 6D's confirmed configuration, else the plain control, and the 64 arm is 6D's corresponding
cell at S2, reused. The rule, fixed now:

1. A 6D arm is **confirmed** when it beats `d_control` by the design's success criterion (run-level win difference
   at least 5, Holm-adjusted p below 0.05 over 6D's three tests, restricted mean criterion time not worse). The
   three Holm tests of design 2.4 are the two main effects and the interaction, none of which is a pairwise
   contrast of one arm against `d_control`, so the mapping is fixed here: `d_kl` is confirmed by the target-KL main
   effect, `d_sched` by the schedule main effect, and `d_both` only when both main effects pass and the interaction
   is not significantly negative. The win-difference threshold of 5 and the criterion-time condition apply to the
   main-effect contrast, 16 runs with the level against 16 without; for `d_both` both contrasts must pass. No
   pairwise test is added, so the Holm family stays at three.
2. If one arm is confirmed, 6E's base is that arm's `cold_set`; if more than one, the one with the highest mean
   solo wins over S2; if none, the plain control.
3. The 64 arm is the 6D group that carries that configuration (`d_both`, `d_kl`, `d_sched` or `d_control`). The 6E
   manifest declares a group with **the same name and the same fields**, so the orchestrator finds its eight cells
   complete by name (`docs/experiments/orchestrate.md`, "Complete") and runs nothing for it.
4. If 6D was not run (section 4.3), 6E carries its own `d_control` group at S2: eight new 64-game cells, 32 h at the
   plan figure, 19 h measured.

Because this rule reads 6D's S2 results, 6E's manifest is written and hashed after 6D's analysis, as a second
decision entry. The arms are nonetheless named now: b64 is one of four named 6D groups, chosen by rule 1 and 2;
b128 is that group's fields plus `episodes_per_epoch: 128`. Nothing else is open.

### 3.5 Draft manifest, 6E

```yaml
# Experiment 6E: 128 games per update against 64 on the fresh seeds S2, on 6D's confirmed configuration.
name: exp6e_batch128
description: >
  Cold PPO on the combat lessons, 150 + 3,000 iterations, the 0.11.1 rules, seeds 23 to 30. The 64-game arm is
  6D's cell BASE_GROUP (the configuration confirmed by the rule in EXP6_DE_PLAN.md 3.4, or the plain control),
  found complete by name and not rerun; the 128-game arm is the same configuration at episodes_per_epoch 128,
  eight new cells. Readings: equal updates at 3,150 (tournament), equal games at iteration 1,575, equal wall clock
  at 1,725 and at matched cumulative_seconds (EXP6_DESIGN.md 1.4 and 2.5; EXP6_DE_PLAN.md 3.1). Cost: eight cells
  at plan A's 7.3 h full-field figure, 58 h; the expectation from control_s22's per-lesson costs doubled is 4.7 h a
  cell, 38 h (EXP6_DE_PLAN.md 3.2).

base:
  methods: ppo
  curriculum: lessons_combat
  iterations: 150
  extend_iterations: 3000
  games: 75
  workers: 6
  lesson_patience: 1000
  # BASE_COLD_SET: the 6D group's cold_set, copied field for field (the plain control's is shown).
  cold_set: {episodes_per_epoch: 64, entropy_bonus: 0.001, retention_games: 5}
  config: {reward.discount: 0.995}
  flags: --until-win 0.5 --window 5 --min-free-gb 5

seeds: [23, 24, 25, 26, 27, 28, 29, 30]

groups:
  # The 64-game arm. Its name and fields must equal the 6D group it reuses (d_control, d_kl, d_sched or d_both),
  # so the orchestrator skips its eight complete cells. Rename to the chosen group; if 6D was not run, keep
  # d_control and these cells are new (eight 64-game runs, 4.0 h each at the plan figure).
  d_control:
    role: control
    estimated_hours: 4.0
  e_b128:
    role: treatment
    cold_set: {episodes_per_epoch: 128}      # merged over base's cold_set: the base configuration plus the batch
    estimated_hours: 7.3

budget:
  # 8 x 7.3 = 58.4 h for the new arm (plan A's 58 h). A complete cell counts zero in the dry run (orchestrate.py,
  # "A complete cell costs nothing more"; docs/experiments/orchestrate.md, Budget), so with 6D's cells reused the
  # estimate is 58.4 h. Only the fallback of EXP6_DE_PLAN.md 3.4 rule 4, a new d_control, adds 8 x 4.0 = 32 h for
  # 90.4 h. 91 is the ceiling that covers the fallback; the decision entry may set it to 59 when 6D ran.
  max_hours: 91
  max_concurrent: 1
  # Three times plan A's 7.3 h for a 128-game cell and above the 9.3 h upper bound of EXP6_DE_PLAN.md 3.2.
  max_hours_per_cell: 21
  min_free_gb: 5
  # progress_timeout: 900   # 0.12.2 VARIANT ONLY: the 0.12.1 loader refuses this key.

retry:
  failed: true
  stalled: true

analysis:
  after_cell:
    - python3 experiments/analyze_promotions.py {run}
    - python3 experiments/analyze_retention.py {run}
    # The runner writes no behaviour vectors (RETRO_BEHAVIOUR.md, engineering note); this is H-085's hook.
    - python3 experiments/analyze_behaviour.py {run} --workers 6
  after_manifest:
    - python3 experiments/check_runs.py --legacy {results}

metadata:
  experiment: EXP6E-BATCH128
  questions: [RQ-048, RQ-057, RQ-006]
  registered: DATE_OF_THE_SECOND_DECISION_ENTRY
  status: confirmatory
```

Two cautions on the reuse. The orchestrator's completeness check is by cell name under `--results`, so 6E must be
pointed at the same `results/` as 6D. And the loader's prefix rule refuses a cell name that is another's plus
`_...`; `e_b128` and `d_*` do not collide, and neither collides with `control_s22`, `k_strong`, `k_mild`,
`linear`, `cosine`, `decay_fast` or `decay_slow`.

## 4. The decision point: what is written before launch, and when to escalate

### 4.1 Preconditions of the decision

1. 6A, 6B and 6C complete: every treatment cell `completed` in its ledger, no cell `stalled` without a completed
   rerun, no seed dropped.
2. The archived tournaments replayed through the 0.12.1 path on scratch copies and equal to the archived counts
   (EXP6_CONTROL_REUSE.md, condition 2; TD-068). The ranking statistic reads four archived tournaments per stage;
   a mismatch withdraws the reuse and the decision waits for the owner.
3. The owner's decision on the code version for S2 (RESEARCH_DECISIONS.md 2026-12-07 late and 2026-12-08: 0.12.2
   only after the goldens pass unchanged and a 300-iteration reproduction of `batch64_s16` through the new runner).
   6D runs on one version throughout; the version and its commit go in the entry.

### 4.2 The entry in RESEARCH_DECISIONS.md, before the first S2 cell

Marked **Lead** unless the owner takes it, dated, and containing:

- The inputs: for each of the six treatment levels and the control, the mean solo wins over S1 with the five
  per-run counts, the restricted mean criterion time at 3,150, the forced promotions summed over S1 (only if the
  third tie-breaker of section 1 is approved); the control's 8.2 and 3.56.
- The output: A\* (level name and value, or "6A null"), S\* (schedule shape and its settings, or "schedules null"),
  the resulting 6D shape (32, 16 or not run) and the fallback taken if not run (section 4.3).
- The arms: group names, the eight seeds, the cell count, `estimated_hours` and `max_hours`, the watchdog, the
  code version and commit, whether `progress_timeout` is present (0.12.2) or absent (0.12.1).
- The manifest file name and its sha256 (`sha256sum experiments/manifests/exp6d_interaction.yaml`), which the
  ledger will record on the first run and refuse to see change (`docs/research/manifest.md`, Status).
- The rule-4 check (section 0) and its outcome.
- The statement that S2 has not been used before this entry, with the folder listing it rests on.
- For 6E, a second entry after 6D's analysis: the confirmed arm by the rule of 3.4 (or "none: plain control"), the
  reused group's name, whether the optional short arm (3.3) was approved, the manifest's name and sha256, the
  version and commit.

### 4.3 Escalation conditions and the pre-registered fallback

- **All three screening stages null** (no level's S1 mean above 8.2). 6D has no factors and is not run. The
  pre-registered fallback is the design's: the campaign reports three negative screening results as "not detected
  at five seeds" (design 6), 6E runs on the plain control with its own `d_control` arm at S2 (16 cells; 32 + 58 h
  at the plan figure, 19 + 38 h measured), and the 128 h freed from 6D are **banked, not spent** (the 2026-12-08
  decision), with one proposal for the owner alongside: TD-039's missing 16-game cell at the 5b seeds under the
  0.11 rules at equal samples (12,600 iterations at 16 games; THEORY_NOTES.md 1.2 costs it at about 5.8 h a cell,
  about 23 h at four seeds), which with 6E's readings decides whether the project's one confirmed lever is sample
  efficiency or wall-clock amortisation (THEORY_NOTES.md 4, prediction 2). Confirming at eight seeds a lever whose
  point estimate fell below the control at five is not proposed.
- **A chosen level ranks above the control on wins and below it on criterion time**, or a level's five runs
  include two or more watchdog reruns: the rule still applies, the entry records it, and the owner is told before
  launch.
- **The sd re-estimate exceeds 4.0** at any later re-check (the design's rule 4; it does not at 3.56): twelve seeds
  a cell, 48 cells, 192 h at the plan figure, escalated before 6D launches.
- **Budget.** 6D plus 6E at the plan figures are 186 h of the 296 h authorised (COMPUTE_BUDGET.md 6); with 6A to
  6C's projected 75 to 90 h the campaign is 261 to 276 h at the plan figures and about 115 h for 6D and 6E on the
  measured costs. Any watchdog rerun or a 1.5x week that takes the running total past 296 h is escalated with the
  cells left and a recommended addition, as section 6 requires; the 0.75x to 1.5x band is uncertainty, not
  permission.
- **The tournament replay of 4.1 fails**, or the 0.12.2 goldens or the 300-iteration reproduction fail: no S2 cell
  starts; the owner decides.
- **Disk.** 48 new cells at 9 to 50 MB (COMPUTE_BUDGET.md 1; the pilot's 8.7 MB, the launcher's 50 MB allowance)
  are 0.4 to 2.4 GB against about 13 GB free and a 5 GB floor; archiving old `results/` folders before 6D is prudent
  (COMPUTE_BUDGET.md 3.4) and is an owner's call, since `results/` is read-only to the program's agents.

## 5. Sources

Every number above is from: [EXP6_DESIGN.md](EXP6_DESIGN.md) 1.2 to 1.7, 2.4, 2.5, 3, 4;
[EXP6_CONTROL_REUSE.md](EXP6_CONTROL_REUSE.md) 4, 6; [../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) 1, 2, 3.1, 3.3,
3.4, 6, 6.1; [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) 2026-12-07 late and 2026-12-08;
[../THEORY_NOTES.md](../THEORY_NOTES.md) 1.2, 3.1, 3.2, 4; [../analyses/RETRO_BEHAVIOUR.md](../analyses/RETRO_BEHAVIOUR.md)
(H-085 and the engineering note on behaviour vectors); [../analyses/RETRO_LEARNING_DYNAMICS.md](../analyses/RETRO_LEARNING_DYNAMICS.md)
section 5 (per-lesson costs at 64 games on 0.11.1, the cross-check for 6.1's figures); [../FINDINGS.md](../FINDINGS.md)
F-012, F-017, F-018, F-077 (terminology and grades); [MAINT_0122_PLAN.md](MAINT_0122_PLAN.md) 2.2
(`progress_timeout`); `docs/research/manifest.md`; `docs/experiments/orchestrate.md`; `experiments/check_runs.py`
(`--legacy`); the manifests `exp6a_target_kl.yaml`, `exp6b_lr_schedule.yaml`, `exp6c_lesson_reset.yaml`;
`docs/results/batch64/cells_batch64.csv`; `results/control_s22_20261207_233152/{summary.json,promotions/promotions.csv}`
and `results/exp6a_target_kl.ledger.json` (read only). The sd, its interval, the scaled detectable effects and the
hour arithmetic were computed in the session from those figures; the chi-square quantiles for four degrees of
freedom are 0.484 and 11.14.

## 6. Review

**Date:** 2026-12-08. **Verdict:** accepted with corrections; the proposal's hypotheses, seeds, outcomes and success
criteria are unchanged. Five findings of an independent review were applied; none was declined.

Fixes applied:

1. Section 2.3: the claim that the runner writes `behaviour/` was wrong (`control_s22`'s folder has none; the only
   writer is `experiments/analyze_behaviour.py`). Replaced with the facts, and `analyze_behaviour.py {run} --workers 6`
   added to `analysis.after_cell` in both draft manifests; the frozen 6A to 6C manifests lack it, so their vectors
   are taken by hand.
2. Section 3.5: the budget comment said the dry run counts every cell's estimate. `experiments/orchestrate.py` counts
   a complete cell as zero, so the estimate is 58.4 h when 6D's cells are reused and 90.4 h only when `d_control` is
   new. Comment corrected; 91 kept as the ceiling that covers the fallback.
3. Sections 2.4 and 3.5: `metadata.questions` cited RQ-007, RQ-026 and RQ-032, copied from the frozen manifests;
   those are the curriculum, approach-shaping and discount questions. Now RQ-048 and RQ-057 (6D) and RQ-048,
   RQ-057, RQ-006 (6E); the frozen manifests' mismatch is recorded as a debt item after the 6D manifest.
4. Section 3.4 rule 1: the rule did not say which of the three Holm tests confirms which arm. The mapping is now
   stated (main effect per single-lever arm; both main effects and a non-negative interaction for `d_both`), with
   the win-difference threshold on the 16-against-16 main-effect contrast and no fourth test.
5. Section 1: the forced-promotion tie-breaker is not in design 1.7. It is now labelled a new element of this
   proposal needing the lead's approval, and section 4.2 lists it as an input only if approved.

Findings declined: none.
