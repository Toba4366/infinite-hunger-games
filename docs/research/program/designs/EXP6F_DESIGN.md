# Experiment 6F, stage 1: games per update crossed with the learning-rate schedule, on fresh seeds

Status: **frozen 2026-12-21 before launch; the hashes are in RESEARCH_DECISIONS.md (2026-12-21, the freeze).** Independently reviewed twice: "freeze after fixes", then five small fixes requested and all applied. Freezing means recording, in RESEARCH_DECISIONS.md and
before any stage-1 cell starts, the sha256 of four files: this page, `experiments/manifests/exp6f_stage1.yaml`, the
analysis script `analyses/scripts/exp6f/analysis.py` and the calibration record. It also records the git commit the
stage launches from: version 0.12.3 with a clean tree, so every cell's ledger entry should show `dirty` false. The
untracked files that made 6D's ledger flags dirty are kept out of the tree for the whole stage. Approved by the owner on
2026-12-21: option F, stage 1, with the calibration rerun. It follows designs/EXP6F_FACTORIAL_PROPOSAL.md, kept as
written apart from a dated correction note.

## 0. What this stage replaces and what it keeps

- **It replaces the standalone amended 6E**, which will not run. The 6E objectives are carried here:
  - 128 against 64 games per update on the lesson schedule is this design's S128 against S64;
  - its four outcomes are O1 to O4 below.
  The 6E draft (designs/EXP6E_AMENDMENT.md) and its manifest stay in the repository as records. The registry entry
  EXP-6E is marked superseded by EXP-6F.
- **6D's registered conclusions are unchanged** (F-082). The schedule's competence effect stays category 4b. No 6D
  cell enters this analysis, and no 6D verdict is recomputed or restated.
- **Not in stage 1:** the decay-matched cell S128g. Its value is corrected to d = 0.010 (designs/LR_DECAY_PER_GAME.md).
  Whether it runs as stage 2 is decided after stage 1 by the criteria in section 8.

## 1. Cells, seeds, order

| Cell | Games per update (`episodes_per_epoch`) | Learning rate |
| --- | --- | --- |
| C64 | 64 | constant 1e-3 |
| C128 | 128 | constant 1e-3 |
| S64 | 64 | lesson schedule, `lr_lesson_decay` 0.005 |
| S128 | 128 | lesson schedule, `lr_lesson_decay` 0.005 |

**Base**, identical in every cell:
- training: cold PPO, the combat lessons, 150 + 3,000 iterations, six workers, minibatch 256, four passes, no
  target-KL;
- curriculum: lesson patience 1,000 iterations, the stall rule at its default `stall_windows` 2 (a run stops after
  2,000 iterations on the final lesson without the criterion), `--until-win 0.5 --window 5`;
- evaluation: 75 tournament games;
- other settings: entropy bonus 0.001, retention games 5, discount 0.995.

This is 6D's base without the target-KL factor.

**Seeds: a new set, S4 = {39, 40, 41, 42, 43, 44, 45, 46}**, registered here before any run.
- They are the next eight integers after S3. S3 (31 to 38) stays reserved for experiment 7.
- No run folder records any of them; the highest training seed used to date is 30, checked 2026-12-21 over every
  `config.json` under `results/` and every manifest. The only larger value, 1000, is the simulation seed of two early
  chaos runs, not a training seed.
- No seed is selected, dropped or replaced on the basis of any outcome.
- A seed sets the initial weights and the training-game stream, so the four cells at a seed share their start.

**Order: randomised complete blocks.**
- The 32 cells run one at a time (`max_concurrent` 1).
- They run in eight blocks of four. Each block is one seed's four cells in a random order, and the blocks themselves
  are in a random order.
- The permutation is drawn once with `numpy.random.default_rng(20261221)`: first `rng.permutation` of the seeds
  39 to 46 in ascending order gives the block order (45, 43, 44, 39, 46, 41, 40, 42); then one `rng.permutation` of
  (C64, C128, S64, S128) per block, in block order. It is written into the manifest as an explicit cell list. The orchestrator runs cells in file order and needs no code change for this.
- Machine drift is therefore spread evenly across the conditions, and drift between blocks falls into the seed term
  the analysis removes.

## 2. Software version and the environment-step record

All 32 cells run on one version. That version is 0.12.2 plus one behaviour-neutral recording change, released as
0.12.3 before the freeze. It records, per iteration:
- the training games' total game ticks (environment steps);
- the learner's decision count (learner interactions);
- the validation games' total ticks.

A training game runs to its end after the learner dies, so environment steps and learner interactions differ, and
wall clock depends on both; until now only the learner's mean survival was recorded. The change adds keys to the
record and draws no random numbers. The calibration rerun (section 7) checks that every pre-existing learning column
is unchanged. No 6D or older run is mixed with these runs.

## 3. Outcomes

| | Outcome | Definition | Scale and sign | Margin |
| --- | --- | --- | --- | --- |
| O1 | Final competence | solo wins of 75 of the final champion in the 75-game tournament | wins; positive favours the first-named level | 5 wins |
| O2 | Optimizer-update efficiency | iterations to the win criterion | iterations; positive = fewer | 250 iterations |
| O3 | Sample efficiency | training learner interactions to the criterion (the recorded decision count summed over iterations) | log ratio; positive = fewer | log 1.25 |
| O4 | Computational efficiency | machine-hours to the criterion (`seconds_to_criterion`, the trainer's measured wall clock on the six-worker machine) | log ratio; positive = fewer | log 1.25 |

**Secondary, with no verdicts:**
- training games to the criterion;
- environment steps to the criterion;
- evaluation games (validation, and lesson confirmations from `promotions.csv`) and their share of all games;
- forced promotions per cell and lesson;
- the realised learning rate per game and per interaction;
- seconds per iteration and per environment step;
- the population rate (one-sample references).

**Learning curves** of validation win rate and lesson reached are drawn against five indices:
1. updates;
2. training games;
3. environment steps;
4. learner interactions;
5. measured wall clock.

**What each outcome measures.** O1 is competence at the end of training. Training stops at the criterion or at the
cap, so runs are judged after different amounts of training; this is the same protocol as 6D. Only the final
champion plays the tournament, and no intermediate checkpoint is tournamented. Competence at equal games is
therefore read from the validation record, as a descriptive secondary.

**The curriculum is part of the treatment.** Patience, the stall rule, the five-iteration window, the six validation
games per iteration and the confirmation trigger are all counted in iterations. At 128 games each of them spans twice
the games. **This stage therefore estimates the total effect of the games per update under the existing curriculum
rules, not the isolated effect of the rollout batch size.** A follow-up that matches cadence and patience by games or
interactions is registered (RQ-082).

O3 and O4 are "time to pass the stopping rule". At 128 games the rule gets half as many looks per training game, so
the looks per million interactions and the confirmation failures per cell are reported beside them.

## 4. Censoring and common horizons

Training stops at the criterion, at the 3,150-iteration cap, or on the stall rule (2,000 iterations on the final
lesson without the criterion). A run that stops at the cap or on the stall rule is administratively censored at its
stop. Nothing is extrapolated beyond a run's own training. (In 6D every censored run ran to the cap; the stall rule
never fired.)

- **O2:** tau_2 = min(3,150, the smallest iteration total among censored runs). Every run enters as min(iterations
  to criterion, tau_2): the restricted mean.
- **O3:** tau_3 is the smallest cumulative training-interaction count at the stop among all censored runs in the
  stage (at the cap or on the stall rule). Every run enters as min(its interactions to criterion, tau_3). A run that met the criterion only after tau_3
  is censored at tau_3, read from its own cumulative record. Every run is observed up to tau_3, because tau_3 is no
  larger than any censored run's observed total and an uncensored run is observed until its criterion, so the
  comparison uses only observed data.
- **O4:** the same rule in measured seconds, giving tau_4.
- **No censored run:** the raw values are used.
- **Reported beside the horizons:**
  - each cell's share of runs reaching the criterion by tau;
  - the horizons themselves;
  - Kaplan-Meier curves and log-rank tests;
  - the iteration-horizon restricted means of O3 and O4, labelled "equal updates" and mechanical. At equal
    iterations a 128-game run has used twice the games.

On the constant-rate side, where most runs may be censored, the O3 and O4 tests come close to comparing the share of
runs that pass the criterion within the horizon. The write-up says so.

**Notes on the horizons.**
- The taus are set by a prospective rule but take their values from the data. One censored run with few
  interactions, or one that ran on a fast machine, sets the horizon for all 32 runs. So the script also reports tau_3,
  tau_4 and the O3 and O4 contrasts recomputed without the single smallest censored run, as a sensitivity analysis,
  together with the number of runs at tau per cell.
- On the log scale, O3 and O4 contrasts are differences in log restricted values, that is, ratios of geometric means
  of restricted time. They are not ratios of means.
- The registered standard error pools the residual over all four cells. When a cell has every run at tau, its
  residuals are zero and the pooled error is optimistic. The exact permutation and sign-flip p values are then the
  safer read. A contrast whose runs are all at tau is reported as "not estimable" (no event or no variation), never as negligible (category 5).
- The log-rank tests are unstratified within each schedule level and descriptive only.
- O4 uses `seconds_to_criterion`; the wall-clock curves use the record's `cumulative_seconds`, which is a few percent
  lower. The script reports the median ratio.

## 5. The registered analysis

**Model.** The primary analysis is a two-way analysis of variance on the 2 x 2 cells with seed as a block: 32 runs, 21
residual degrees of freedom. It is fitted per outcome on the scale in section 3.

**The confirmatory family**, Holm over eight:
- the main effect of games per update (the 128-game cells' mean minus the 64-game cells') on each of O1 to O4;
- the games-per-update by schedule interaction, (S128 - C128) - (S64 - C64), on each of O1 to O4.

**Categories.** Each contrast gets a category from designs/EXP6D_STATS_REVIEW.md section 7, with that outcome's
margin.
- The category interval is the unadjusted 95 percent interval from the blocked model. Holm adjusts the p values only.
- Detecting a non-zero effect (the interval excludes zero) and establishing an effect at least as large as the margin
  are different statements; the write-up never uses one for the other.
- The family has eight members, where 6D's had three, so the Holm thresholds differ from 6D's.

**The interaction is read in three distinct ways and never confused:**
1. **A meaningful interaction established:** category 1 (synergy: the 128-game benefit is larger with the schedule)
   or 3 (interference).
2. **A negligible interaction established:** category 5, with the whole interval inside plus or minus the margin.
3. **Not resolved:** any other category, reported with its interval half-width against the margin as a statement of
   what eight seeds could resolve.

Category 2 is reported as "established small, below the margin". Every family contrast carries a second tag, "non-zero
detected at Holm" or "zero not excluded", so detecting an effect and establishing its size stay separate.

An unresolved interaction is never read as the two factors acting independently.

**Secondary, outside the family:**
- the schedule main effect;
- the four simple effects: C128 - C64, S128 - S64, S64 - C64 and S128 - C128;
- S64 - C64 as the like-for-like counterpart of 6D's target-KL-off simple effect (+3.38 wins, about 1,560
  iterations sooner). It is reported beside 6D's figure; whether it changes any grade is for the grading review.

**Resampling checks** sit beside the registered tests and never replace them:
- for each main effect, an exact within-pair permutation: the tested label is swapped within each seed-and-other-
  factor pair, 2^16 arrangements;
- for each interaction, an exact sign-flip of the eight per-seed interaction contrasts, 2^8 arrangements;
- a seed-cluster bootstrap, resampling whole seed blocks, with studentised intervals (B = 5,000, generator seed
  20261221).

No resampling is over runs or games.

**Why blocking.** Ignoring the seed block is not automatically conservative. When seeds share variance (6D: seed
block F 5.75 on wins), an analysis without the block overstates the error and its intervals are too wide. When the
within-seed covariance is small or negative, it can understate the error. The blocked model is used because it
matches the design, not because of either direction.

**Grading.** Grades follow the revised rubric in FINDINGS.md (2026-12-12): replication across independently trained
runs, effect size, uncertainty, design and validity.

**Power**, from designs/EXP6F_FACTORIAL_PROPOSAL.md section 4, accepted by the owner:
- Main effect on wins: detectable at about 2.3 to 3.7 wins. Reaching category 1 needs an estimate of about 6.6 to
  7.6.
- Interaction on wins: detectable at about 4.6 to 7.4 wins, or 6.1 to 9.9 at the Holm first step.
- Log outcomes: category 1 needs about 0.40 for a main effect and about twice that for the interaction.
- Moderate interactions will mostly be unresolved.

**Missing data.** A run lost to an operational failure that cannot be recovered after its retry (section 9) is
reported as missing. Its seed block is then analysed with the remaining cells by least squares, and the loss is
stated. The resampling checks then run on the complete seeds, labelled with their number. As a sensitivity analysis
only, shown beside the registered one, a lost run enters O3, O4 and the curves censored at its last logged row:
losing slow runs would otherwise bias the efficiency outcomes. That sensitivity is computed by hand after the stage from the failed attempt's `learning.json`, outside the frozen script, and labelled as such.

**Provenance checks in the script.** The confirmatory run uses `--require-ledger`: the script refuses if the ledger is missing, a cell is absent from it, the chosen folder differs from the ledger's, or a cell's ledger entry is dirty. It also refuses a run whose recorded configuration differs from its cell (games per update, schedule and decay, no target-KL, seed, patience 1,000, stall windows 2).

## 6. Decision rules (frozen with this page)

- **Adopting 128 games per update for future work** requires all of the following:
  - the main effect of games per update in category 1, in favour of 128, on O3 or O4;
  - O1 not in category 3 or 4c;
  - O4 not in category 3 or 4c.
  Otherwise 64 games stays the default. An exploratory simple effect never adopts on its own. O2 alone never adopts:
  fewer updates at twice the games per update is not a saving unless O3 or O4 agrees.
- **If the interaction is in category 1 or 3** on the outcome that would adopt, the decision is per schedule
  configuration. The simple effects are reported, the main effect is not used for adoption, and adopting 128 on the
  preferred schedule configuration needs a follow-up on that configuration.
- **Nothing in this stage revisits a 6D conclusion.**

## 7. Calibration rerun and machine drift

**Before stage 1.** `d_sched_s28`'s exact 6D command is rerun on the 0.12.3 tree as `cal_d_sched_s28`. It is cell
`d_sched_s28` with `--name` changed; in 6D it took 0.45 h. The record (analyses/EXP6F_CALIBRATION.md) holds:
- the source commit and the command, as in the 6D ledger, with only `--name` changed;
- the hardware (model, cores, memory) and software (Python, numpy, numba installed but imported by nothing, OS);
- the six workers;
- the load average before and after, and the other processes using noticeable CPU;
- trajectory equivalence: every learning column common to both records, at every iteration;
- the tournament columns;
- wall-clock differences overall and per lesson;
- memory;
- a profile of a short run of 30 iterations of the same command under `cProfile`, saved with the record.

One rerun shows comparability for one workload at one time. It is not evidence that the machine is stable across
every workload, and it is reported that way.

**During stage 1:**
- The randomised blocks spread drift evenly.
- The first 150 iterations of every cell run the same lessons, so seconds per iteration on the survive lesson, per
  cell, is a light benchmark repeated 32 times across the campaign, compared within condition over time.
- The load average is recorded at every cell start and finish in the stage log.

**Measured against estimated.** O4 is measured wall clock. Any standardised or estimated runtime is labelled as
such, and never replaces a measurement.

## 8. Stage 2 (S128g): its questions and the criteria for running it, registered now

**Questions.**
- Does the effect of games per update on the schedule side depend on which clock the decay counts? That is, S128g
  (decay matched per training game, d = 0.010) against S128 (matched per update, d = 0.005).
- Does S128g reproduce S64 per game? If so, an effect of games per update on the schedule side would be the effect of
  data per update, not of a slower decay per game.

**Criteria.** Stage 2 is recommended to the owner after stage 1 if any of the following holds. The decision is not
based on the significance of the stage-1 interaction alone.

1. On the schedule side, the S128 - S64 simple effect on O1, O3 or O4 has an interval that includes effects at least
   as large as the margin in some direction. Stage 2 would then have something to explain. The interval is the
   unadjusted paired-t 95 percent interval over the eight seeds (7 degrees of freedom), which does not pool variance
   across cells. O2 is reported but is not a criterion.
2. The estimated interaction on O1, O3 or O4 is at least half its margin, whatever its p value.
3. The realised rate per game shows S128 leaving lessons at markedly higher rates than S64: the median rate at
   promotion is at least 1.25 times S64's. In that case per-update and per-game clocks give different exposures.
4. Curriculum progression or forced promotions differ between S128 and S64 by an amount S128g could explain: lessons
   reached or forced, or lesson durations in iterations, differing by a quarter or more. A count that is 0 in S64 and
   above 0 in S128 counts as met. Durations in training games are about twice as long at 128 games by construction, so
   they are tested against a null ratio of 2 (outside 1.5 to 2.5) and are not a criterion on their own.

Stage 2 is not recommended if:
- the S128 - S64 simple effect is negligible (category 5, on the paired-t interval) on each of O1, O3 and O4; or
- the realised rates at promotion are within 1.25 times of each other; or
- S128g could not distinguish the remaining competing explanations. This is a judgement, stated with its reasons,
  not a computed rule.

The rate at promotion pools lessons, and it depends on how many iterations each lesson took, so S128 and S64 can differ
on it mechanically when their lesson lengths in iterations differ. The script reports the rate per interaction as the
summed learning rate over the summed learner decisions.

**Its plan.** Eight cells at seeds S4, run after stage 1. Contemporaneous reference reruns are needed against drift.
Recommended: rerun four stage-1 S128 cells, two from early blocks and two from late blocks, interleaved at random with
the S128g cells. Calibrating against those is preferable to comparing with S128 cells run weeks earlier.

**Cost.** About 12 to 32 h for S128g plus about 6 to 10 h for the reference reruns. The exact plan and cap are put to
the owner after stage 1.

## 9. Operations, reliability and budget

**Operations.**
- `max_concurrent` 1; the laptop on power with the lid open; no tests, benchmarks or pool-spawning work beside a
  running cell.
- The progress watchdog: 900 s of log silence.
- `max_hours_per_cell` 12. That is above the 9.3 h worst case of a 128-game run sitting on beat 23 to the cap, and
  about 5 times 6D's longest cell (2.3 h).

**Failures are operational, not scientific.** A run stopped by the watchdog, by the per-cell limit, by a crash or by
the runner's disk refusal is a failure, never a censoring.
- The frozen retry rule is one automatic retry for `failed` and `stalled` (the orchestrator's limit of two attempts
  per invocation).
- A second failure stops for diagnosis; it is not rerun again without the lead's diagnosis and a RESEARCH_DECISIONS
  entry. The orchestrator counts attempts per invocation, so after a restart the lead passes `--skip` for any cell with
  two attempts in the ledger.
- A cell killed at `max_hours_per_cell` is classed stalled and retried once, which can cost up to another 12 h. That
  is part of the escalation-line accounting.
- Every attempt's log, folder and ledger entry are kept.
- Each failure is classified as one of:
  - a genuine stall (log silence with stack dumps);
  - legitimate slow training (progress lines still arriving);
  - an infrastructure failure (disk, memory, the operating system);
  - algorithmic instability (NaN, divergence, a traceback in the trainer).
- Natural failure to reach the criterion is censoring, not failure.
- No run is rerun because its outcome was unfavourable.

**Budget.** Experiment 6's authorisation is 296 h, of which 91.37 h are spent and 204.6 h remain.

| Item | Expected | Upper planning figure |
| --- | --- | --- |
| Calibration (done: 0.50 h measured) | 0.45 h | 1 h |
| C64 (6D `d_control`: 1.68 h mean, 2.30 h max) | 13.4 h | 8 x 2.5 = 20 h |
| C128 (about 1.9 times C64) | 25.5 h | 8 x 5.0 = 40 h |
| S64 (6D `d_sched`: 0.83 h mean, 1.21 h max) | 6.6 h | 8 x 1.3 = 10.4 h |
| S128 | 12.6 h | 8 x 2.6 = 20.8 h |
| **Stage 1 (calibration not included)** | **about 58 h** | **91.2 h** |

- The upper planning figures are plan figures, not bounds; for example, C128's 5.0 h is close to the expected time
  of a run that reaches the cap (6D's capped controls took about 2.3 h; 1.9 times that is 4.4 h). The real control is
  the escalation line below.
- The manifest's `max_hours`, which the orchestrator checks against the cell estimates before launch, is set to
  **95 h**. That is the upper planning figure with a small margin, and 46 percent of what remains.
- The orchestrator only warns when the hours used pass `max_hours`, so the lead enforces an **escalation line of
  75 h** (1.3 times the expectation): if the hours used reach 75 h before the stage ends, no new cell is started and
  the owner is asked.
- The 9.3 h worst case for every C128 cell would reach 74 h for those eight alone, and with any other cell would
  breach the line; that is the intended behaviour.
- Remaining after the stage: about 113 h after the 91.2 h upper figure (about 109 h if the full 95 h cap and the
  calibration were spent), for stage 2, failures and the rest of experiment 6.
- Expenditure is tracked in COMPUTE_BUDGET.md at each block.
