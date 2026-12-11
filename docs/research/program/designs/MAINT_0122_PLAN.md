# Maintenance release 0.12.2: plan and performance ledger

**Role:** engineering excellence lead (track B), 2026-12-07 night. **Tree read:** main at `02d787b` (release 0.12.1
plus the three stage manifests). **State of the machine while this was written:** experiment 6A's first cell
(`control_s22`, pid 67129, started 23:31:52) is running under `experiments/orchestrate.py`; nothing here touched
`results/`, no benchmark or test suite was run. The one measurement taken was a cProfile of a single in-process
default game (half a second), which the task allowed.

Every claim below names the file it was read from. Where a figure is an estimate rather than a measurement it says
so. No code was changed; this is the decision document for the lead. Evidence grade: design (one in-process profile;
every other figure is an estimate or a reading of existing artefacts).

## 1. The state of debt after 0.12.1

Source: [../TECHNICAL_DEBT.yaml](../TECHNICAL_DEBT.yaml) (66 items, TD-001 to TD-066), its summary
[../TECHNICAL_DEBT.md](../TECHNICAL_DEBT.md), and the checkpoint [../ENGINEERING_HEALTH.md](../ENGINEERING_HEALTH.md).

| Class | Items |
| --- | --- |
| Resolved outright | TD-013 (0.10.0, chart thinning), TD-017 (0.12.1, orphaned workers) |
| Resolved forward (fixed for new runs, old runs not backfilled) | TD-023, TD-024, TD-027 (all 0.10.0) |
| Partially resolved in 0.12.1 | TD-022 (manifests exist, the six sweep scripts untouched), TD-028 (completion markers; `run_experiment5.sh` still echoes DONE), TD-034 (fine-curriculum golden closed; loot lesson has no page), TD-045 (pool lock and SIGTERM orphans fixed; `extra_kl` NaN and the `tournament_from_champions.py` column set still open), TD-046 (goldens widened; curriculum-attached trainers, REINFORCE's update, multiple learners, other platforms uncovered) |
| Open, pre-0.12 science and documentation | the seven high-severity items TD-001, TD-002, TD-003, TD-014, TD-025, TD-026, TD-036 and most of the medium ones; none is an engineering-release item |
| Introduced by the research infrastructure | TD-045 and TD-046 (0.12.0, dated 2026-12-06); TD-063 (the stall, 2026-12-06); TD-051 to TD-066 except TD-063 (0.12.1's own reviewers, 2026-12-07); TD-001 and TD-048 (the program folder itself) |

Fifty-six of 66 are open. The infrastructure's own debt is 20 items, 15 of them low (one high, TD-001; four medium, TD-045,
TD-046, TD-059, TD-063). The three that matter for a
296-hour campaign are TD-059 (no mid-variant checkpoint), TD-063 (the stall has a detector but no cause) and
TD-053/TD-065 (orchestrator lock race, log-tail misclassification).

One dangling reference: `experiments/manifests/exp6a_target_kl.yaml` (the `budget` comment) says a progress-based
watchdog "is maintenance item TD-0122-watchdog (ENGINEERING_HEALTH.md)". No such id exists in the YAML at `02d787b` (ids
stop at TD-066) and ENGINEERING_HEALTH.md does not name it. The working tree's uncommitted TECHNICAL_DEBT.yaml (69
items) already registers the watchdog as TD-067 (medium, target 0.12.2, owner engineering excellence: poll the cell
log's mtime every minute, kill after a manifest-set `progress_timeout`, default 900 s; the frozen 6A to 6C manifests
keep the time-based limit, 6D and 6E adopt the field), as [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)
records. Sections 2.2 and 5.1 adopt that entry rather than proposing a new one.

## 2. Orchestrator and `run_jobs` for a 296-hour campaign

Read: [../../../../experiments/orchestrate.py](../../../../experiments/orchestrate.py),
[../../../training/common.md](../../../training/common.md)'s source `hunger_games/training/common.py` lines 1040 to
1346, the manifest `experiments/manifests/exp6a_target_kl.yaml`, the live `results/exp6a_target_kl.status.md`,
`results/exp6a_orchestrator.log` and the cell logs.

### 2.1 The time-based watchdog against legitimate slow cells

`poll()` kills a cell's process group when `time.monotonic() - started > max_hours_per_cell * 3600` and classifies it
`stalled`; the retry policy (`stalled: true`) reruns it once. The 6A manifest sets 18 hours per cell against an
estimate of 4.5 hours, so a legitimately slow cell is safe: the slowest archived 64-game cell took 12.8 hours on a
shared machine ([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md), section 1). The cost of the design is the other way
round: a cell that truly stalls at hour 1 is noticed at hour 18, then rerun for up to 4.5 more, so one stall costs
up to 22.5 machine-hours, 7.6 percent of the campaign. Eleven stalls would be impossible to afford; the record is one
unexplained stall in 28 benchmark invocations (TD-063).

The budget check is an estimate gate, not a running cap: `main()` refuses when the dry-run total exceeds
`budget.max_hours` (60 h for 6A, estimate 49.5 h), but `run()` never compares `hours_used()` with the budget while the
queue runs. A watchdog kill plus a rerun can push a manifest past its `max_hours` without the orchestrator saying
so; the ledger records the hours, and the running total against the owner's 296 hours is summed by hand across
manifests ([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md), section 6: "The orchestrator's ledgers are the source of
the running total"). Fine for one operator; worth a one-line warning in `report()` when `hours_used` exceeds the
budget.

### 2.2 The heartbeat the owner asked for: a progress-based watchdog

What the cell writes while it runs, from `hunger_games/research/comparison.py` and `experiments/run_comparison.py`:

- `learning.json` is written once per variant, by `save_run` at `_finish_variant`
  (`hunger_games/training/runs.py` lines 54 to 57). Every 6A cell is one variant, so the learning rows are not a
  heartbeat: they appear when the cell is already finished.
- The cell's log is. `run_comparison.py` line 568 prints one line per iteration through `on_progress`
  (`progress_line` in `comparison.py`), under `python3 -u`, appended by the orchestrator to `results/<cell>.log`.
  The live `control_s22.log` gains a line every 1.6 to 6 seconds. The longest legitimate silences are a 60-game
  confirmation batch (about 5 to 10 s at six workers), a 75-game tournament per champion (the pilot's four cells
  spent 1 to 2 minutes on tournament plus report, [EXP6_DESIGN.md](EXP6_DESIGN.md) section 5), and `write()`'s plots.

The heartbeat is therefore the log file's modification time. Proposed, orchestrator-only, as TD-067 registers it: a
manifest-set `budget.progress_timeout` (default 900 s, about seven times the longest legitimate silence; the first
draft of this plan said 30 minutes, and the registered 15 is still a wide margin) read in `poll()` from
`os.stat(log).st_mtime` once a minute; a cell silent that long is classified `stalled` with the error text "no log output for N minutes", distinct from the
existing "terminated after 18 h", and the retry policy applies. The time-based limit stays as the outer bound; the frozen 6A to
6C manifests keep only that limit and 6D and 6E adopt the new field. This costs nothing at runtime and changes no result; `tests/test_orchestrator.py`'s fake runner gets one case that goes
silent. Recording the log's byte offset at launch and reading the tail from it closes TD-065 in the same change.

Not recommended: a runner-side `heartbeat.json`. It would do the same job as the mtime at the price of a change in
the result-producing process, which then needs the section 6 reproduction before 6B.

### 2.3 Stall diagnostics

`run_jobs` detects a stall only in the workers: `_collect` raises `_StallError` when no future completes for
`stall_seconds` (600 s), writes `results/diagnostics/stall_<timestamp>.txt` with every worker's `SIGUSR1`
traceback, and retries once on a fresh pool (common.py lines 1262 to 1340). The one recorded stall was in the
parent, inside `Generator.choice` (CHANGELOG 0.12.0, Measured; TD-063's "alternatives" asks for a parent-side
watchdog). The orchestrator's mtime watchdog of 2.2 is that parent-side watchdog, because a hung parent stops
printing. To make a kill informative, `terminate_group` should send `SIGUSR1` to the group first and wait two
seconds before `SIGTERM`: the runner registers `faulthandler` on `SIGUSR1` to stderr, which is the cell log, and the
workers to their own files (common.py lines 1104 to 1131), so a stalled cell would leave its tracebacks behind
instead of only a classification.

The runner's progress lines carry no wall-clock timestamp (see `control_s22.log`): a post-mortem can say which
iteration was last but not when the slowdown began. The orchestrator cannot prefix lines it does not pipe; the
cheap fix is a timestamp in `run_comparison.py`'s print lambda. That is a runner change in the log only; it goes in
0.12.2 under the section 6 rule.

### 2.4 Disk

`df` on 2026-12-07 23:30: 11 GB free of 460, 98 percent used; `results/` is 8.4 GB in 188 folders. The pilot's
four 300-iteration runs took 8.7 to 8.9 MB each ([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md), pilot actuals); the
budget page allows 16 to 50 MB per full run and the task's planning figure is 45 MB. Eleven 6A cells are about
0.5 GB, the remaining 60 runs of 6B to 6E about 2.7 GB, plus as much again if every cell is mirrored under
`docs/results/` as 5b's were. Both guards (`budget.min_free_gb: 5` checked before each launch in `launch_ready()`;
the runner's own `--min-free-gb 5`) hold through 6A and 6B. The risk is the operating system at 98 percent, not the
guards: free space should be made before 6D (the budget page's own advice), and deleting anything under `results/`
is the owner's decision (charter: destructive operations are escalated).

### 2.5 The lock

`take_lock()` creates `results/<manifest>.lock` with `O_CREAT | O_EXCL`, treats a dead or garbled pid as stale,
unlinks it and tries once more. The unlink-then-create window is TD-053; it needs two orchestrators started within
milliseconds on one machine against a stale lock. The proposed `os.rename` of the stale file is a two-line fix and
can ride along with 2.2. The lock is released in `run()`'s `finally`, so a Ctrl-C leaves none behind.

### 2.6 Log and ledger growth

Pilot cell logs: 56 KB for 300 iterations, about 185 bytes an iteration, so about 0.6 MB per 3,150-iteration cell
and under 50 MB for the whole campaign. The ledger (3.4 KB now) and `status.md` are rewritten on events only, not
per poll; `POLL_SECONDS` is 0.2 and the loop does a `glob` per cell per `state()` call inside `report()`, which only
runs on events. No growth concern. The `after_cell` hooks (`analyze_promotions.py`, `analyze_retention.py`) run
synchronously inside `poll()` (TD-054), harmless at `max_concurrent: 1`.

### 2.7 Wall clock under load, a note for the analysis

The live control cell is slower than the pilot's control at the same iterations: 2.41 s mean over iterations 0 to
105 against the pilot's 2.14 s (`results/control_s22.log` against `results/control_s16.log`; different seeds, so
different games, but the same lesson with one tribute). Seconds 100 to 105 in the live log read 2.4, 3.6, 6.0, 5.8
while the pilot's read 2.0 to 2.7. The review agents of this session, including this profile, were using the machine.
The design already treats wall clock as a secondary outcome and asks for the launch-day profiler figure
([EXP6_DESIGN.md](EXP6_DESIGN.md) 1.7 item 3); the operations role should note in the 6A synthesis that its early
hours were shared.

## 3. Unresolved issues that touch experiments 6 and 7

| Issue | Where | Effect on 6 and 7 | Recommendation |
| --- | --- | --- | --- |
| Mid-variant checkpointing (TD-059) | `comparison.py` `_restore_variants` restores only a complete `runs/` folder; a trainer's optimizer moments, RNG and curriculum state are never saved | Every experiment-6 cell is one variant, so `--resume` gives a killed cell nothing: a watchdog kill at hour 17 restarts from iteration 0. 6D's 32 cells are 128 h exposed to this | Accept for experiment 6 (the stall rate is 1 in 28); design the checkpoint for 0.13 together with experiment 7's frozen-checkpoint self-play, which needs the same object |
| The population tournament's cost (and TD-060) | `run_tournament`: 75 six-copy games per champion through `run_jobs` on the same pool | At six workers 75 full-field games are about 7 to 15 s; under 1 percent of a run. The cost that matters is TD-060: a `--resume` replays both tournaments for every restored variant, moot for one-variant cells | No action for 6; save per-champion tournament results beside `learning.json` before experiment 7's multi-variant comparisons |
| The retention panel's bar | `hunger_games/training/retention.py` line 83 stores `threshold = float(stage.threshold)`, the lesson's stored point bar, in each panel row, and `experiments/analyze_retention.py` line 51 flags `judged < threshold` as forgotten, while promotions since 0.10.1 are judged by a significance test against luck plus the 0.03 margin | The "forgotten" flag and `analyze_retention.py`'s matrix use a bar the promotion never used; a five-game panel has a resolution of 0.2 (H-059 not supported, F-031, F-032, RQ-040). Experiment 6 lists retention only as a diagnostic (design 1.3), so no primary outcome depends on it | Report retention descriptively in 6; do not read the slipped flag. The fix (judge the panel by the promotion's own test, or a larger panel) changes a recorded value and belongs to 0.13, not a maintenance release. I did not open the stage table to confirm each lesson's numeric threshold |
| `tournament_from_champions.py` column mismatch (TD-045 item 4) | Its rows (lines 167 to 196) lack `failed_lessons` and `stopped_on_final_lesson`, add `champion_from`, and order columns differently from `MethodComparison.table()` (comparison.py lines 839 to 879) | Experiment 7's cross-tournament will be built from champions; any script that concatenates `results.csv` files across runs and rebuilt tournaments will misalign | Fix in 0.12.2: emit `table()`'s column list, filling the two missing columns from `verdict.json` (present since 0.12.1) or empty; one small test comparing column sets |
| `extra_kl` as the JSON token `NaN` (TD-045 item 3) | `ppo.py` line 71 sets `float("nan")`; `runs.py` lines 54 to 57 dump with `default=str` and the default `allow_nan=True` | Every 6A control row and every 6B/6C row carries `NaN`; Python and pandas read it, `jq`, R's `jsonlite` and strict parsers do not. `check_runs.py` parses with Python so it reports no corruption | Before changing the writer, check whether `tests/test_golden.py` fingerprints the serialised PPO record text; if it does, a `null` would move a hash and the change waits for a 0.13 recapture. Otherwise write `null` in `to_row` and keep the reader tolerant. The pilot's reproduction check already compares "NaN with NaN" (F-077), so analysis code is unaffected either way |

## 4. Performance optimisations for the experiment-6 workload, ranked

### 4.1 Where the time goes in this workload

The profiler's published split (16 games, one worker, 24 tributes: 43 percent opponent decisions, 34 percent
perception, 17 percent other simulation, 2 percent arena; [../../../experiments/profile_training.md](../../../experiments/profile_training.md))
describes a full-field game. Experiment 6 does not play full-field games most of the time. From the four batch64
ledgers ([EXP6_DESIGN.md](EXP6_DESIGN.md) 1.5): survive 125 iterations, hunt 1 passive 407, beat 1 472, beat 3 449,
beat 7 552, beat 23 608, so about 1,450 iterations with 1 to 4 tributes, 550 with 8, 600 with 24, plus about 107
confirmation batches of 60 games mostly at the top lesson, the retention panels and 150 tournament games. With the
pilot's measured 1.8 s per early-ladder iteration and the benchmark's 4.41 s at 24 tributes (beat 7 estimated at
2.3 s, not measured), a capped control run is roughly 2,600 s early ladder, 1,270 s beat 7, 2,680 s beat 23, 600 s
confirmation batches and 150 s of panels, tournaments and report: about 2.0 h, consistent with the 5b cells' 3.0 to
6.1 h on 0.11.1 divided by the 2.10x speedup. Shares of a run: full field (beat 23, confirmations, tournaments) about
47 percent, beat 7 about 17 percent, the early ladder about 36 percent.

The in-process profile of one default game taken for this plan (seed 16 unprofiled: 0.500 s, 421 ticks, 24 tributes,
5,237 decisions; seed 17 under cProfile, 1.09 to 1.24 s over two runs):

| Function | Profiled cumulative share | Note |
| --- | --- | --- |
| `VotingBrain.decide` | 48 percent | `Ballot.winner` 23 percent, of which `Generator.choice` 9 percent of the profiled total (83 ms of C time, which cProfile barely inflates, so about 16 percent of the unprofiled 0.5 s) |
| `Player.perceive` | 36 percent | `_scan_resources` 12 percent, `downhill_direction` 3 percent, the `Perception` constructor under 1 percent (timed directly: 6.2 ms per 5,237 constructions) |
| `Action.__hash__` (frozen dataclass, 78,715 calls) | 8 to 10 percent | the `Ballot.votes` dictionary keyed by `Action`; `enum.__hash__` underneath |
| `Game.field_knowledge` | 4 to 5 percent | recomputed per player per tick: O(n^2) in tributes |
| `Game.__init__` | 5 to 10 percent | `RingLayout.apply` 44 to 49 ms (a Python loop over 14,400 cells with one `rng.random()` per land cell), arena 24 ms, players and brains the rest |
| `NeuralBrain` inference | under 1 percent | the design's 0.3 to 0.6 percent confirmed |

Default `chaos` is 0.5 (`config.py` line 174), so every one of the 5,237 decisions took the `rng.choice` path.

On an early-lesson game (one tribute, up to 576 ticks, the pilot's 0.16 s per game at six workers) `Game.__init__`
is most of the game: the arena, the layout scatter and the roster cost about 120 ms whatever the field. The published
"2 percent arena" is true at 24 tributes and misleading for 36 percent of this campaign's iterations.

### 4.2 The candidates

Gains are stated as a share of a 64-game control run's wall clock (the Amdahl figure), from the per-game share times
the workload shares above. "Exactness" is the golden gate: `tests/golden/baseline.json` must stay byte-identical,
no recapture. Costs are agent or human hours including the test and the review.

| Rank | Candidate | Bottleneck and evidence | Gain per full-field game | Gain per run | Exactness risk | Cost | Maintainability | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `Ballot.winner`, chaos path: replace `rng.choice(len(actions), p=probabilities)` with the arithmetic numpy 1.26.4 performs inside it (`cdf = p.cumsum(); cdf /= cdf[-1]; u = rng.random(); idx = cdf.searchsorted(u, side="right")`), and fold `certain`/`zeros_like` into `probabilities = chaos * proportional; probabilities[best] += 1.0 - chaos` | `Generator.choice` is 83 ms of a 500 ms game, almost all of it argument validation (the Kahan sum of `p`, the finiteness and sign checks, array conversions); its random consumption is one `next_double`, the same as `rng.random()`. `zeros_like` and the blend are another 25 ms profiled | about 11 percent | about 8 percent (full field 11, beat 7 10, early ladder 3) | The task puts this path off limits unless a bit-identical reformulation is proven. The proof is the source reading: numpy 1.26.4's `Generator.choice` with `p` given, `size` None and `replace` True runs `cdf = p.cumsum(); cdf /= cdf[-1]; uniform = self.random(shape); idx = cdf.searchsorted(uniform, side="right")` after validation that does not alter `p`. The pin is an equivalence test drawing 10^6 ballots of 1 to 20 candidates with cloned `PCG64` states through both forms, zero mismatches on the index and on the generator state after the draw; then the full golden gate. The equivalence is with numpy 1.26.4's implementation: `pyproject.toml` and `requirements.txt` require only `numpy>=1.24`, so on another numpy version the goldens alone guarantee the behaviour. Keep `counts / counts.sum()` in numpy: `np.sum` uses pairwise summation from eight elements, so a pure-Python sum would not be bit-identical for large ballots | 4 h | Moves a dependency on numpy's `choice` internals into eight commented lines plus a test; the goldens then pin the behaviour instead of numpy's implementation, which is a small gain | Do it, gated on the proof. It is the only item above 5 percent |
| 2 | Intern the sixteen move and flee `Action`s as module constants (`Action.move(dx, dy)` becomes a dictionary read) and key `Ballot.votes` by `(kind, dx, dy, target_id)` while keeping insertion order, building the winning `Action` once | 78,715 `Action.__hash__` calls at 8 to 10 percent profiled; timed directly, 27,357 `Action`-keyed dictionary updates cost 14.7 ms against 1.8 ms keyed by a tuple, and 17,762 `Action.move` constructions 15.9 ms | about 5 to 6 percent | about 3 percent | None if done carefully: `Action` is `frozen=True` with field equality, so interned instances are equal and hash-equal to fresh ones, and `winner` reads `list(self.votes.keys())` in insertion order in both forms | 2 h | `Ballot` is a teaching class in `brain/voting.py`; the tuple key needs a two-line comment saying why | Do it with rank 1, same test file |
| 3 | `Game.field_knowledge` once per tick: sum, max and sorted scores of the living field computed once in `step()`, each player's values derived by subtracting its own score | 4 to 5 percent profiled at 24 tributes, O(n^2) | about 5 percent | about 2.5 percent (nothing on the early ladder) | None: training scores are integers, `sum(others)` is exact, so `(total - mine) / (n - 1) / 12.0` is the same float; the maximum needs the second maximum when the player holds the only maximum; the rank count over the living field equals the count over others because no score is below itself | 1.5 h | Keep the public `field_knowledge(player, alive)` signature; the cache lives in `step()` | Do it |
| 4 | `_scan_resources`: a cached per-tick supply index | 12 percent profiled, but 90 ms of its 149 ms is the Python loop over the handful of visible supplies and the `nonzero` call is 13 ms; the grid changes on every pick-up (`resources.take`) and every parachute, and each tribute's window differs, so a per-tick index cannot replace the window | at most 3 percent | about 1.5 percent | Low, but the 0.12.0 rewrite already took the cheap part (CHANGELOG 0.12.0, Changed) | 3 h | Another special case in a function the arena-equivalence test pins | Not now; re-profile after ranks 1 to 3 |
| 5 | `RingLayout.apply`: hoist the land mask and the normalised distance into two array reads before the loop, keep the per-cell draw order | 44 to 49 ms per game of pure construction, 30 percent of an early-lesson game | 5 percent of a full game, 15 to 20 percent of an early-ladder game | about 6 percent if bit-identical | Medium: `density = 0.015 + 0.09 * distance` is compared with a draw, so the distance must come from the identical scalar expression (`min(1.0, sqrt(...) / radius)`); a vectorised `np.sqrt` or `np.hypot` can differ in the last bit and flip a rare comparison. The goldens' terrain and resource hashes over 149 games are the gate, but 149 games is not a proof of a last-bit property | 4 h | A second code path for a layout the dashboard also uses | Defer: only if the per-cell expression can be kept verbatim with the arrays used solely to skip the enum and method calls; otherwise 0.13 |
| 6 | `Perception` construction without the dataclass | 6.2 ms per 5,237 constructions, 1.2 percent of a game | 1 percent | under 1 percent | None | 2 h | Loses the readable field list the project is built around | Skip |
| 7 | Vote functions taking precomputed scalars | The six instinct functions' own arithmetic is about 8 percent profiled but spread thin; `gene()` is already one dictionary read since 0.12.0 | under 2 percent | about 1 percent | Low | 3 h | Spreads the perception across more parameters | Skip |
| 8 | Fewer numpy calls on scalars beyond rank 1 | After rank 1 the remaining numpy scalar work is `np.array(totals)`, `argmax`, `.sum()` on 1 to 15 elements | 1 to 2 percent | about 1 percent | Replacing `.sum()` is not bit-identical from eight elements (pairwise summation); `argmax` on the chaos path can become the same `max(range, key)` the chaos-0 path already uses | 1 h | Fine | Fold `argmax` into rank 1; leave the sum |
| 9 | Batched learner forward across validation games | Inference is 0.3 to 0.6 percent; the six validation games run in six processes | under 1 percent | 0 | Would change the sampling path | high | high | Skip |
| 10 | Reduced pickling of job tuples | Measured: a job tuple pickles to 48,812 bytes, 47,414 of them the `LearnerSpec` genome; 70 jobs an iteration is 3.4 MB, 2 to 5 ms against 1.8 to 4.4 s | 0 | under 0.3 percent | None | 3 h (a worker-side spec cache keyed by hash) | A cache in the worker | Skip; the number is on record for the next time it comes up |
| 11 | The tournament's games in the same pool | Already the case: `_play_tournament` calls `run_jobs` (comparison.py line 735); the solo and population batches could be one 150-job batch and save one tail of one game | 0 | under 0.1 percent | None | 1 h | Fine | Skip |
| 12 | Log and ledger write frequency | 185 bytes an iteration unbuffered; ledger and status on events only (section 2.6) | 0 | 0 | None | 0 | | Nothing to do |

Not on the task's list but found: `downhill_direction` (3 percent profiled) could be memoised per arena cell, but an
arena lives for one game and most cells are visited once, so a lazy per-cell cache saves perhaps half of 15 ms per
game; not worth a code path.

### 4.3 What ranks 1 to 3 add up to

About 8 + 3 + 2.5 = 13 to 14 percent of a 64-game run's wall clock, heavier on the full-field lessons where the
runs spend their long hours. The learner's forward and the update are untouched, so training arithmetic cannot
move; the goldens check that anyway. The number to measure, not assume, is the integrator's before-and-after
profiler run (section 5).

## 5. Release 0.12.2: content, order, gates, saving

### 5.1 Content, by expected return per hour of work

| Order | Item | Return | Hours | Debt ids |
| --- | --- | --- | --- | --- |
| 1 | Orchestrator progress watchdog on the cell log's mtime (`budget.progress_timeout`, default 900 s), `SIGUSR1` to the group before `SIGTERM`, per-attempt log offset for classification, `os.rename` for a stale lock, a `report()` warning when `hours_used` passes `max_hours`, an optional `caffeinate -w <own pid>` on macOS | Caps the cost of a stall at about 0.25 h plus a rerun instead of 18 h plus a rerun; no runtime cost; no result-producing code touched | 4 | TD-067 (registered in the working tree's TECHNICAL_DEBT.yaml, not yet committed), TD-065, TD-053, TD-029 |
| 2 | `Ballot.winner` reformulation under the equivalence proof (rank 1 and the `argmax` fold of rank 8) | about 8 percent of every run | 4 | TD-063 note: the parent's known stall site was this call; the reformulation removes numpy's validation path from it, which is not an explanation but a smaller surface |
| 3 | Interned actions and tuple-keyed `Ballot` (rank 2); `field_knowledge` once per tick (rank 3) | about 5.5 percent of every run | 3.5 | |
| 4 | Timestamps on the runner's progress lines | Stall forensics for 6B onward | 0.5 | |
| 5 | `tournament_from_champions.py` emits `table()`'s columns | Experiment 7's cross-tournament needs it | 1.5 | TD-045 (4), TD-055 if the loader is imported at the same time |
| 6 | `extra_kl` as `null`, only if the golden fingerprints do not cover the token (section 3) | Strict readers | 1 | TD-045 (3) |
| 7 | `pyproject.toml` `per-file-ignores` for `tests/*` E402 | Twelve `# noqa` lines retired | 0.5 | TD-058 |
| | Docs pages, CHANGELOG, independent review of each lane, integration | | 4 | |
| | **Total** | | **19** | |

Out of scope for a maintenance release: TD-059 checkpointing (a trainer-level design), the retention bar (a semantic
change), the six sweep-script migrations TD-022 and TD-019 (no experiment-6 return), `RingLayout.apply` unless the
verbatim-expression form is proven (rank 5).

### 5.2 Acceptance gates

1. `ruff format --check . && ruff check .` clean.
2. The full suite green, including `tests/test_golden.py`'s smoke subset; then `HG_GOLDEN_FULL=1` green.
   `tests/golden/baseline.json` is not recaptured: `git diff --stat` on it is empty.
3. The new equivalence test for `Ballot.winner`: zero mismatches in index and generator state over 10^6 ballots; it
   stays in the suite as the pin. The proof is the numpy 1.26.4 source reading cited in 4.2, not the sample.
4. `tests/test_orchestrator.py` gains the silent-runner case and the log-offset case.
5. The profiler before and after, by the integrator only, and only after 6A's current cell has finished or on the
   baseline worktree at a quiet moment: `experiments/profile_training.py --games 16 64 --workers 6 --reps 3
   --iterations 3` on both trees, run one after the other, never beside a cell. Medians with min-max go in the
   CHANGELOG's Measured block and in the section 7 ledger. The gate is not a number: it is that the figure is
   reported with its spread.
6. The section 6 reproduction before 6B launches on the new tag.
7. Independent review of each lane by an agent that did not write it (charter, Standards).

### 5.3 Machine-hours saved if landed before 6B

Remaining after 6A under plan A: 6B 10 runs, 6C 10, 6D 32, 6E 8 at 128 games
([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) 3.1). At the plan's cap figures (40 + 40 + 128 + 58 = 266 h) a 13
percent saving is about 35 h; at the pace this plan estimates (2.5 h per 64-game run, 5 h at 128: about 170 h) it
is about 22 h. Add the watchdog's expected value: the recorded stall rate is 1 in 28 invocations of a short
benchmark; at even one stall in 60 remaining cells the mtime watchdog saves about 17 h once. Against 19 hours of
engineering the return is 1.2 to 1.8 machine-hours per hour of work on speed alone (22/19 and 35/19), before the
watchdog.

Landing it between 6A and 6B costs nothing in comparability if section 6 is followed; landing it mid-stage splits
a stage across versions and is not proposed.

## 6. Mixing results across versions

**The rule.** Results from two code versions may be pooled in one analysis when both of these hold, and the registry
records that they held:

1. The golden baseline is byte-identical between the versions: the smoke subset and the full gate pass on the new
   tree against the unchanged `tests/golden/baseline.json`, and the file's header still names the capture commit.
   This covers games nobody learns in, the covered trainer records and PPO's update, and nothing the goldens list as
   uncovered (CHANGELOG 0.12.1, Measured).
2. The pilot-style reproduction passes: one archived control is rerun through the new runner and its learning rows
   equal the archive's column by column except timing (the pilot's check 2, [EXP6_DESIGN.md](EXP6_DESIGN.md) 5.1,
   F-077). The cheapest form is the pilot's own control arm, 300 iterations at 64 games, 0.15 h, compared with
   `results/batch64_s16_20261106_143422`'s first 300 rows, since that run exercises the curriculum, the confirmation
   batches, the rotating validation seeds and the pool, none of which the goldens cover. If the new runner changes a
   serialised token (`null` for `NaN`), the comparison is on parsed values and the registry says so.

Wall clock is never pooled across versions: it is a secondary outcome in the design and the version boundary is
marked on every time chart.

**What the experiment registry must record per stage** ([../EXPERIMENT_REGISTRY.yaml](../EXPERIMENT_REGISTRY.yaml)):
the commit and tag each cell ran on (the ledger has it per cell: `provenance()` writes commit and dirty flag); the
golden baseline's sha256 and header at that commit; the reproduction check's result, the archived folder compared
and the number of rows that agreed; the launch-day profiler figure with its cell and spread; the ledger path; and,
where a stage spans versions despite the advice above, which cells ran on which. If either check fails, 6B onward
stays on 0.12.1 and the change moves to 0.13 with a recapture, which is a new baseline, not a continuation.

## 7. The return-on-performance-engineering ledger

To be filled per release by the release manager, one row per release, from the CHANGELOG's Measured block and the
orchestrator ledgers. "Campaign hours saved" is the remaining planned runs at the time of the release times the
measured per-run change; "incident hours avoided" counts stalls caught by a watchdog that would otherwise have run to
the time limit.

| Release | Engineering hours (design, code, review, docs) | Measured speedup (cell, before to after, median and min-max) | Campaign machine-hours saved | Incident hours avoided | Net return (machine-hours per engineering hour) | Source |
| --- | --- | --- | --- | --- | --- | --- |
| 0.12.0 | not recorded | 64 games x 6 workers: 9.26 [9.05 to 9.88] s to 4.41 [4.34 to 4.68] s, 2.10x; 16 x 6: 3.13x; one-worker cells 1.55 to 1.63x | experiment 6's plan A at 0.11.1 speed would have been about 2.1 x 296 h; about 320 h not spent | 0 (no detector) | not computable without the hours | CHANGELOG 0.12.0 Measured; COMPUTE_BUDGET.md 1 |
| 0.12.1 | not recorded (four lanes, one to three review rounds each) | pool wait loop 8 ms to 11 to 13 ms median per batch of six trivial jobs, about 0.25 ms a batch: noise against seconds per batch | 0 | none yet: `stall_seconds` has not fired in 27 invocations; a watchdog kill at 18 h has not happened | reliability release; return is in incidents avoided, to be filled when one is | CHANGELOG 0.12.1 Measured; ENGINEERING_HEALTH.md 4 |
| 0.12.2 (candidate on branch `release-0.12.2` at a6afdb1; merge approved for after 6C, with nothing running, after an independent verification; RESEARCH_DECISIONS.md 2026-12-11 item 3) | 19 planned; actual not recorded | measured 2026-12-08 22:10 by `experiments/profile_training.py --games 16 64 --workers 6 --reps 3 --iterations 3`, warm iteration medians, six workers, three repetitions, the idle machine between 6A and 6B, 0.12.1 main then the branch back to back: 16 games 1.59 [1.38 to 2.06] s to 1.21 [1.15 to 1.36] s, 1.31x; 64 games 4.41 [4.03 to 4.54] s to 3.53 [3.41 to 3.96] s, 1.25x; rollout 3.64 to 2.88 s and validation 0.448 to 0.356 s at 64 games; the update unchanged within its spread. Workload caveat: the 64-game figure is a full-field iteration; early-ladder iterations (smaller fields, section 4.1) and the tournament were not measured, so the workload-weighted per-run figure of section 4.3 (1.13 to 1.15x) remains an estimate | about 20 h, standardised estimate, over 6D and 6E only (6D 65 to 52 h and 6E 32 to 26 h at the 1.25x; COMPUTE_BUDGET.md 6.2); 0 over 6B and 6C, which the owner kept on 0.12.1 | 0 so far: the progress watchdog has not fired (6B's suspension was the disk guard, not a stall) | about 1.0 before incidents (20 / 19), on the estimate; to be replaced when 6D's ledger gives measured hours | release branch CHANGELOG.md 0.12.2 Measured; COMPUTE_BUDGET.md 6.2; ENGINEERING_HEALTH.md 11 |

Rows are added at every release that claims a speed or reliability change; a release that claims neither writes
"none claimed" so the ledger stays complete.

---

Skipped or not checked: I did not open the curriculum's stage table to confirm each lesson's numeric retention
threshold, did not read `hunger_games/arena.py`'s construction beyond the lookups, and estimated the beat-7
iteration cost (2.3 s) rather than measuring it; no benchmark, test or golden run was made because 6A is running.
Risk the lead must know: rank 1 is the whole of the speed return above 5 percent and it sits on the one path the
task declared off limits; if the equivalence proof shows any mismatch, 0.12.2 is a reliability release with a 5
percent speed change, and the section 5.3 saving falls to about 10 h.

## Review

**Date:** 2026-12-07. **Verdict:** accepted with corrections; the recommendations stand, six figures and citations
were wrong.

Fixes applied:

1. Return on speed alone is 1.2 to 1.8 machine-hours per engineering hour (22/19, 35/19), not 2.8; sections 5.3 and 7.
2. The section 7 expectation separates the full-field iteration (about 1.2 to 1.3x, which the profiler gate measures)
   from the workload-weighted per-run figure (1.13 to 1.15x).
3. The infrastructure debt class is 20 items, 15 low, four medium, one high; it was written as 19 and 16.
4. TD-067 already exists in the uncommitted TECHNICAL_DEBT.yaml and RESEARCH_DECISIONS.md; sections 1, 2.2 and 5.1
   adopt its field name `progress_timeout`, its 900 s default and its once-a-minute check in place of
   `budget.stall_minutes` at 30 minutes, and the stall cost in 5.1 follows (0.25 h).
5. The retention bar citation now points at retention.py line 83 (the stored bar) and analyze_retention.py line 51
   (the comparison).
6. The 10^6-ballot test is called the pin and the numpy 1.26.4 source reading the proof, with the caveat that the
   dependency pin is `numpy>=1.24`, so on another numpy version only the goldens guarantee behaviour (4.2, 5.2 gate 3).

Findings declined: none.
