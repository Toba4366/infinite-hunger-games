# The next performance release: reprofile on 0.12.2, the remaining bottlenecks, the P2 and P3 overhead

Engineering excellence lane, 2026-12-11, for the owner's item 11 of [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)
(2026-12-11): reprofile on 0.12.2, name the next dominant bottlenecks, estimate the research-wide return, keep the debt
and performance trends. Evidence grade: design. Every number names the file it comes from. Nothing here was run as a
benchmark or a test suite; the one new measurement is a single in-process cProfile of one default game on the 0.12.2
candidate (section 2.1), taken because the owner allowed one per tree. The lead's alternating profiler runs, in
progress while this was written, are the measurement of record for the P2 question (section 4).

Trees read: the release candidate `release-0.12.2` at a6afdb1 (`/private/tmp/claude-501/hg-release`), the 0.13.0
branch at 86d0f97 (`/private/tmp/claude-501/hg-dev`, P2, P3 and P8), main at e192be9. Previous plan:
[MAINT_0122_PLAN.md](MAINT_0122_PLAN.md).

## 1. The state after 0.12.2

### 1.1 What moved

The candidate carried three exact speedups (release branch `CHANGELOG.md`, 0.12.2 Changed): `Ballot.winner` draws
the chaos-path index with the four lines of arithmetic numpy 1.26.4's `Generator.choice` performs after its
validation, pinned by `tests/test_voting_exact.py` over a million ballots; `Ballot.votes` is keyed by the action's
field tuple and the sixteen move and flee actions are interned in `actions.py`; `Game.field_knowledge` reads a
per-tick `field_summary` instead of a pass over the field per tribute. The goldens (`tests/golden/baseline.json`)
stayed byte-identical and the 300-iteration reproduction of `batch64_s16` matched the archive in 300 rows and 25
keys.

### 1.2 The measured row

`experiments/profile_training.py --games 16 64 --workers 6 --reps 3 --iterations 3`, 2026-12-08 22:10, idle
machine, 0.12.1 then the candidate back to back (release `CHANGELOG.md` 0.12.2 Measured;
[../ENGINEERING_HEALTH.md](../ENGINEERING_HEALTH.md) section 11): warm medians 16 games 1.59 s [1.38 to 2.06] to
1.21 s [1.15 to 1.36], **1.31x**; 64 games 4.41 s [4.03 to 4.54] to 3.53 s [3.41 to 3.96], **1.25x**. Rollout 3.64 to
2.88 s and validation 0.448 to 0.356 s at 64 games; the update unchanged within its spread; peak RSS 225 to 230 MB.
Against the plan's 1.2 to 1.3x estimate for a full-field iteration (MAINT_0122_PLAN 4.3).

The fresh breakdown taken for this plan (profile_0122_breakdown/profile.md, in-process cProfile, one worker): at 64
games perception 40.9 percent, opponent decisions 34.2, other simulation 17.0, arena construction 2.6, learner
inference 0.9, update 0.6; at 16 games 40.9, 34.2, 16.9, 2.7, 0.7, 0.3. The warm six-worker medians in the same run
were 1.3 s [1.26 to 1.41] at 16 games and 3.35 s [3.29 to 4.0] at 64, peak RSS 285 and 333 MB; these were taken
after a dev-tree profile on the same evening and are not a before-and-after pair (section 4.1).

**Workload caveat, unchanged.** Both figures are full-field iterations. A control run spends about 36 percent of its
wall clock on early-ladder iterations with 1 to 4 tributes, 17 percent at beat 7 and 47 percent at full field
(MAINT_0122_PLAN 4.1, from the four batch64 ledgers); neither the early ladder nor the tournament was measured, so the
per-run speedup is an estimate between the plan's 1.13 to 1.15x and the 1.25x
([../COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) 6.2 uses 1.25x and says a 1.14x would add about a tenth to 6D and 6E).
The next profiler run should include a small-field cell so this caveat can be retired (section 5.2, gate 6).

### 1.3 The profiler's categories miss about 4 percent

The six categories of the breakdown sum to 95.7 percent at 16 games and 96.2 at 64. `CATEGORIES` in
`experiments/profile_training.py` (line 232) charges arena construction to `arena.py __init__` only; the supply
scatter `RingLayout.apply` (`resources.py`), the players and the brains are built in `Game.__init__` outside `step`,
so they land in no category. In the single-game profile below they are 0.026 of 0.398 s. Section 7 registers this as
a measurement defect; the fix is one more key in `CATEGORIES` (`("game.py", "__init__")`) and a sentence in the
docs page.

## 2. The next bottlenecks, ranked

### 2.1 Function-level read: one default game on the candidate

`/private/tmp/claude-501/s/244638631281/scratchpad/maint_next/prof_one_game.py`, run once on the release tree,
seed 16, 24 tributes, 421 ticks, 4,373 decisions, idle machine (the lead's profiles had finished for the moment):
unprofiled `process_time` 0.148 s; under cProfile 0.398 s of which `Game.run` 0.367 s and `Game.__init__` 0.037 s;
`tracemalloc` peak 3.35 MB for the whole game. The 0.148 s is not comparable with the CHANGELOG's 0.203 s (that was
measured on a machine at load average 50) nor with the plan's 0.500 s (0.12.1, same loaded machine); it is the
idle-machine figure for the candidate. Shares below are of the profiled `Game.run`, and cProfile inflates
Python-level loops more than C calls, so Python-heavy items are overstated relative to numpy-heavy ones.

| Where | Profiled s | Share of run | What is inside |
| --- | --- | --- | --- |
| `Player.perceive` (cumulative) | 0.168 | 45.8 percent | own body 0.056 (the loop over all 24 `players` per perceiver, 105,000 iterations a game: 220,150 `abs` and 137,592 `max` calls sit mostly here; the `Perception` constructor 0.006; the `nearby` sort); `_scan_resources` 0.056 (own 0.034, `np.nonzero` 0.009, the loop over the hits); `downhill_direction` 0.012; `normalized_distance_from_center` 0.011 (shared with construction); `peek` 0.007 |
| `VotingBrain.decide` (cumulative) | 0.142 | 38.7 percent | `Ballot.winner` 0.051 (own 0.025; `zeros_like` 0.007; `counts.sum()` 0.007; `cumsum` 0.002); `Ballot.cast` 0.027 over 24,415 calls, of which **`enum.__hash__` 0.010 over 48,833 calls**; `_vote_idle` 0.025 (`random_step` 0.008, `rng.integers` 0.006); `_vote_greed` 0.019; `_vote_thirst` 0.013; `_vote_danger` 0.009; `_vote_hunger` 0.006; `_vote_survival` 0.005; `urgency` 0.005; `gene` 0.003 over 27,160 calls |
| other simulation (`step` less the two above) | 0.057 | 15.5 percent | `step` own 0.010 (the alive list, the order copy, `rng.shuffle`, `field_summary` 0.004); `_environment_tick` 0.013; `_resolve_action` 0.012 (`Player.move` 0.007); `Player.decide` wrapper 0.004; `field_knowledge` 0.004; `Gamemaker.is_lethal` 0.006 over 8,742 calls; `distance_from_center` 28,288 calls 0.010 in total, three of them per decision for the same cell |
| `Game.__init__` (outside `run`) | 0.037 | 9 percent of the profiled game | `RingLayout.apply` 0.025 (a Python loop over 14,400 cells, 14,400 `is_land` calls, one `normalized_distance_from_center` and one or more draws per land cell); `Arena.__init__` 0.011 |

Two things the 0.12.2 work left on the table are visible here. First, the tuple key `(kind, dx, dy, target_id)`
still hashes the `ActionType` member, and `ActionType` is a plain `Enum` with string values (`actions.py` line 15),
so every `cast` runs `Enum.__hash__` in Python twice (the `get` and the store): 48,833 calls, 2.7 percent of the
run. The 0.12.2 CHANGELOG says the dataclass hash "went through Python and the enum's `__hash__`"; the dataclass half
went, the enum half stayed. Second, the `certain`/`zeros_like` fold that MAINT_0122_PLAN rank 1 proposed was not
applied: `winner` still builds `certain = np.zeros_like(proportional)` and blends two arrays (the CHANGELOG says the
probability vector "is built by the same operations in the same order as before", which is true and is why the
fold is still available).

### 2.2 The candidates

Gain per full-field game is a share of the profiled `Game.run` above. Gain per run applies MAINT_0122_PLAN 4.1's
shares (full field 47 percent, beat 7 17, early ladder 36) and notes which field sizes an item reaches: an item in
the voting brain does nothing on the survive lessons, where there are no voters, and little on hunt 1 and beat 1
with one voter. Exactness means the goldens stay byte-identical with no recapture, as in 0.12.2. Costs are agent or
human hours including the test, the docs page line and the review.

| Rank | Candidate | Bottleneck and evidence | Gain per full-field game | Gain per run | Exactness risk | Cost | Maintainability | Recommendation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `Game.step` passes `alive` (already computed for the tick) to `perceive` instead of `self.players` | The nearby loop visits all 24 players per perceiver; mean alive per tick is 4,373 / 421 = 10.4, so about 55 percent of its 105,000 iterations a game are over the dead. The loop is most of `perceive`'s own 0.056 s | 4 to 6 percent | about 3 percent (full field and beat 7; nothing on the early ladder) | None: `alive` is `players` filtered in the same order, so `nearby` is built in the same order before its stable sort; a tribute killed earlier in the tick is in `alive` with `alive=False` and the existing check still skips it; values are read live as before | 0.5 h | A one-argument change; the docstring says why | Do it first |
| 2 | Key `Ballot.votes` by `(kind.value, dx, dy, target_id)` and rebuild with `ActionType(value)` once; or give `Action` a cached key | `Enum.__hash__` 48,833 calls, 0.010 s, 2.7 percent (above). String hashes are cached and run in C | about 2.7 percent | about 2 percent (every decision of every voter) | None: enum values are unique, so key identity and insertion order are unchanged; the rebuilt `Action` is equal by value | 0.5 h | A two-line comment in a teaching class, already present for the tuple | Do it |
| 3 | Fold `certain`: `probabilities = chaos * proportional; probabilities[best] += 1.0 - chaos` | `zeros_like` 0.007 plus one array multiply and add per decision, about 0.010 s | about 2.7 percent | about 2 percent | None, by IEEE arithmetic: for every index but `best` the old form is `(1 - chaos) * 0.0 + chaos * p`, and `+0.0 + y` is exactly `y` (p is never negative, so `chaos * p` is never `-0.0`); for `best` it is `(1 - chaos) * 1.0 + chaos * p`, and multiplication by 1.0 is exact and addition is commutative. Pin: extend `tests/test_voting_exact.py` with the same million-ballot lockstep check on the probability vector | 1 h | Removes three lines, adds two | Do it, gated on the extended pin |
| 4 | A downhill map at arena construction: stack the eight neighbour heights in `NEIGHBOUR_STEPS` order with non-walkable and off-grid cells at `+inf`, `argmin` along the stack (first minimum, as the loop's strict `<` keeps the first), `(0, 0)` where the minimum is not below the cell's own height; `downhill_direction` becomes two array reads | 0.012 s, 3.3 percent; heights never change after construction (`set_terrain` runs before play; the gamemaker alters no height) | about 2.8 percent after the construction cost (14,400 cells, about 1 to 2 ms vectorised) | about 1.7 percent (full field and beat 7; break-even on a 576-tick single-tribute game) | None by construction: no arithmetic, only comparisons of the stored doubles in the same order. Pin: compare the map with the loop on 500 random arenas, as the arena-equivalence test already does for other lookups | 2 h | Replaces an eight-step loop with a precomputed table; the docs page gains a paragraph | Do it |
| 5 | Compute the centre distance once per decision and pass it to `is_lethal`, `hazard_distance` and `normalized_distance_from_center` (optional argument, default computed as now) | `distance_from_center` is called three times per decision for the same cell (28,288 calls a game, 0.010 s, plus the three wrappers) | about 2 percent | about 1.5 percent (reaches the learner too, so a little on the early ladder) | None if the same `float` is passed; `math.hypot` on the same integers gives the same bits | 1.5 h | Three optional parameters; the gamemaker's docs page changes | Do it |
| 6 | `RingLayout.apply` iterates only land cells in the same column-major order, with the per-cell scalar expression (`math.hypot`, `min`, the draws) kept verbatim and the attribute lookups hoisted out of the loop | 0.025 s profiled per game, in no profiler category (1.3); on a one-tribute early-ladder game construction is most of the game (MAINT_0122_PLAN 4.1) | about 1.3 percent | about 2.3 percent (about 4 percent of an early-ladder game, where construction dominates) | Low, with one rule: the distance must stay `math.hypot`, not `np.hypot`. Python's `math.hypot` (3.8 and later) uses its own scaled algorithm and numpy's calls the C library's; they can differ in the last bit, and `density = 0.015 + 0.09 * distance` is compared with a draw, so a last-bit change can flip a cell. Draws happen only on land cells, so skipping non-land cells by a precomputed mask consumes the generator identically. Gate: the goldens' terrain and resource hashes over 149 games | 2 h | A second loop shape in a layout the dashboard also uses; the scalar expression is unchanged | Do it, after the rule above is written into the code comment |
| 7 | Memoise `_scan_resources` by `(x, y, grid_version)`, where `ResourceGrid.take` and `place` bump a counter (the incremental update on pick-up) | `_scan_resources` 0.056 s, 15 percent, the largest single function; a tribute that rests, drinks, eats or hunts repeats an identical scan while nobody anywhere picks up or receives supplies. 3,418 of 4,373 decisions were moves, so about 22 percent of decisions stand still; the hit rate over ticks is unmeasured | 0 to 4.5 percent, hit rate dependent | 0 to 2.5 percent | None: the memo returns the exact tuple it stored; the version counter makes staleness impossible | 1 h to measure the hit rate (a counter in a scratch copy, one game), then 2 h | A cache and a version counter in `resources.py` | Measure first; do it if the hit rate is above 25 percent |
| 8 | Bind the eight genes to attributes in `set_genome` and read `self._aggression` instead of `self.gene("aggression")` | 27,160 `gene` calls, 0.003 s own, and repeated `0.5 + self.gene(...)` arithmetic | about 1 percent | under 1 percent | None | 1 h | Eight attributes beside the dictionary; two sources of the same value | Only if rank 2 has the file open; otherwise skip |
| 9 | A per-tick spatial index of tributes (numpy position arrays updated on every successful move and death, vectorised Chebyshev distance per perceiver) | After rank 1 the loop is about 45,000 iterations a game; numpy on a 24-element array costs 5 to 8 µs a call, so 4,373 calls are 20 to 35 ms, about what the loop costs unprofiled, and worse at 1 to 8 tributes (36 percent of the campaign's iterations). Positions change within a tick as earlier tributes move, so a snapshot is not exact; the index must be updated inside `Player.move` | about 0 at 24 tributes, negative at small fields | negative | Medium: the candidate order must reproduce `players` order before the sort | 4 h | A parallel representation of positions to keep in step | Skip; record |
| 10 | Vectorise the six instincts over candidates; precomputed scalars | The instincts are branchy scalar code casting 0 to 2 votes each; their own time is about 0.031 s spread over eight functions (above). There is no candidate vector to vectorise over | under 3 percent in total, in eight places | about 2 percent | Low per item | 4 h | The branch structure is the chapter 4 teaching content | Skip beyond rank 8 |
| 11 | `Perception` as a flat array instead of a dataclass | One dataclass constructor at 4,373 calls, 0.006 s, 1.6 percent | 1.6 percent | about 1 percent | None | 3 h | Every brain and the dashboard's visualiser read named fields | Skip, as before, now with the number |
| 12 | Batched learner inference | 0.9 percent at 64 games (breakdown) | under 1 percent | under 0.5 percent | Would change the sampling path | high | high | Skip |
| 13 | Smaller job tuples | 48,812 bytes a job, 47,414 of them the genome (MAINT_0122_PLAN rank 10); P2 changed nothing here: `hunger_games/training/common.py` has no diff between the candidate and the 0.13.0 branch, so what a worker receives and returns per game is unchanged | 0 | under 0.3 percent | None | 3 h | A worker-side cache | Skip; recorded |
| 14 | A compiled perception kernel (numba `@njit` over the nearby loop, the resource scan and the downhill step) | Perception is 41 percent of an iteration; a compiled kernel would make it a few percent | 25 to 35 percent | 20 to 30 percent | Integer Chebyshev arithmetic compiles exactly; the one float expression in `perceive`, `threat_level = 0.4 * s + 0.4 * w + 0.2 * h`, is at risk of fused multiply-add contraction under LLVM unless the kernel keeps the default no-fastmath setting and the result is checked. The goldens would pin it bit for bit (a last-bit change in a threat alters votes, actions and so the hashed outcomes), so the check exists; what does not exist is a proof that it passes on another CPU or numba version | 16 h | High: numba is not a dependency (`pyproject.toml` lists numpy, matplotlib, pandas, pillow, dearpygui, pyobjc-framework-Quartz, psutil, pyyaml); it pins the numpy major version, adds about 100 MB, compiles once per worker process per function (1 to 3 s each unless `cache=True` has a writable cache directory, paid again by every test run), and it is a second, opaque implementation of the code the project exists to make readable; the pure-Python path would have to stay for readers and the two kept in agreement | Defer. The return is real only against experiment 7's 220 h (about 50 to 65 h saved for 16 h of work plus the permanent dependency). An owner decision, not an engineering one; revisit when experiment 7 is authorised |
| 15 | Worker memory over a 3,000-iteration run | `memory_mb` in the learning rows is `getrusage(RUSAGE_SELF).ru_maxrss` (`common.py` line 152): the parent's peak, monotone by definition, and nothing records a worker. Parent peaks over the long runs: `control_s22` 142.5 to 629.5 MB over 3,150 rows, `batch64_s16` 121.4 to 624.8 over 3,150, `cosine_s19` 168.5 to 819.0 over 2,123 (flat from row 530). The profiler's `peak_rss_mb` is `RUSAGE_SELF` too. `RUSAGE_CHILDREN` reads only finished children, so it is 0 for a live pool | 0 | 0 | None | 1 h to record: the runner's progress line gains the largest live worker RSS by `psutil.Process(pid).memory_info().rss` over the pids `run_jobs` already writes to `results/.workers/<pid>.json` (psutil is a dependency, used at `common.py` line 968). Log line only; nothing parses it, and the learning rows keep their 25 keys so the reproduction check is untouched | A diagnostic line | Do the measurement in this release. `ProcessPoolExecutor(max_tasks_per_child=...)` (Python 3.11) is the lever if a worker grows, and it is exact because `run_jobs`'s contract says results never depend on which worker ran a job |
| 16 | The parent's own growth (about 500 MB over a run, above) | Unexplained; candidates are the per-iteration plots, histories kept in memory, matplotlib figures not closed | 0 | 0 | None | 2 h: a `tracemalloc` snapshot diff at iterations 100 and 1,100 of a 16-game run on the idle machine | A diagnosis, then maybe a fix | Measure when the machine is idle; no fix proposed until then |

### 2.3 What the recommended items add up to

Ranks 1 to 6: about 4.5 + 2.7 + 2.7 + 2.8 + 2 + 1.3 = 16 percent of a profiled full-field game, about 1.19x per
full-field iteration; about 12.5 percent of a run, about 1.14x. With rank 7 at a 30 percent hit rate, about 20
percent per game (1.25x) and 15 percent per run (1.18x). The learner's forward and the update are untouched, so the
training arithmetic cannot move. One calibration point exists for this method: MAINT_0122_PLAN estimated 1.2 to 1.3x
per full-field iteration and the profiler measured 1.25x. The profiled shares overstate Python-level loops, so the
figures above are nearer the top of their range than the bottom; the measurement is the integrator's.

## 3. Memory allocation, data representation and the rest of the owner's list

Covered in the table; the summary per heading the owner named:

- **Voting-brain decisions**: ranks 2, 3, 8; rank 10 skipped with the reason.
- **Perception**: ranks 1, 4, 5, 7; rank 9 (a tribute index) skipped with the arithmetic.
- **Spatial indexing**: rank 7 is the supply-side form that pays (incremental on pick-up); rank 9 is the tribute-side
  form that does not at this field size.
- **Incremental calculations**: rank 7 (the version counter) and rank 4 (a precomputed map).
- **Memory allocation**: `tracemalloc` peaks at 3.35 MB for a whole game and 1.69 MB stays after it; the churn is
  about seven small numpy arrays per decision in `winner` (about 30,000 a game), which rank 3 cuts to five, plus one
  `Perception` and a few `NearbyPlayer` objects per decision. No garbage-collector time appears in the profile. Object
  reuse (one `Perception` per player rewritten in place) would break `last_perception`, which the dashboard and the
  decision hooks read after the fact. No work proposed.
- **Simulation bookkeeping**: "other simulation" is 15.5 percent spread over a dozen small functions; rank 5 is the
  one hoistable repeat. `alive_players` is recomputed twice a tick and in every `_eliminate`, about 1,000 small list
  comprehensions a game: not worth a code path.
- **Data representation**: rank 11, skipped with the number.
- **Inference batching**: rank 12, skipped.
- **Serialisation**: rank 13, skipped and recorded; unchanged by P2.
- **JIT or compiled kernels**: rank 14, deferred to an owner decision with the costs.
- **Long-running process management**: ranks 15 and 16, measurement first.

## 4. The P2 and P3 overhead

### 4.1 P2, per-game and per-copy outcome tables

Where it runs: `MethodComparison._record_tournament` (`hunger_games/research/comparison.py` lines 885 to 923 on the
0.13.0 branch), called after the solo tournament (line 936) and after the population tournament (line 945), in the
parent, after `run_jobs` has returned. It builds the rows with `tournament_rows` (`research/outcomes.py` line 261,
a Python loop over the finished results reading `result["game"]`), stacks every champion's frames so far with
`pd.concat`, and `write_outcomes` (line 393) writes two CSVs atomically, hashes both with sha256 and rewrites the
JSON sidecar. Training iterations do not call it: `common.py` has no diff against the candidate, and
`comparison.py`'s 170 added lines are the tournament path and its settings (`record_outcomes`, line 197). So a
training iteration on the 0.13.0 tree should cost what it costs on the candidate; the lead's alternating profiles
will say whether it does.

The one pair of profiles already taken does not settle it. profile_dev/profile.md (0.13.0, recording on) against
profile_0122_breakdown/profile.md (the candidate), same evening, dev first: 16 games 1.28 s [1.23 to 1.36] against
1.3 s [1.26 to 1.41], the same within spread; 64 games 3.91 s [3.64 to 4.2] against 3.35 s [3.29 to 4.0], 17 percent
apart. The 64-game gap sits beside an update step that also differs (0.298 s against 0.161 s) and the update is code
P2 does not touch, and the 16-game cells agree; the reading is machine state across two runs twenty minutes apart,
not code, and only an alternated measurement can confirm that.

Cost per tournament, estimated from the write path and the measured output: the equivalence run's `outcomes/`
folder (a 30-game solo tournament, `gap_gates_out/results/equiv_on_20261211_225435/outcomes/`) holds
`solo_games.csv` 8,662 bytes and `solo_copies.csv` 7,911 bytes for 30 rows each (about 275 and 250 bytes a row)
and `outcomes.json` 11,119 bytes: 27.7 KB, the 28 KB figure. A 75-game solo tournament writes about 21 + 19 KB plus
the sidecar; the population tournament (six copies, 450 copy rows) about 21 + 113 KB. One run writes under 200 KB.
In time: building two frames of 75 to 450 rows, two `to_csv` calls, two sha256 digests of under 120 KB and one
`json.dumps` is tens of milliseconds in pandas, against a 75-game full-field tournament of about 75 x 0.15 s / 6
workers, 2 to 3 s plus the pool's tail. Under 5 percent of a tournament, and a run plays two tournaments in about two
hours: under 0.01 percent of a run. Confirmation batches are not recorded (the two call sites above are the only
ones). This is an estimate from the code; the number to record is the alternated profile's.

### 4.2 P3, the cross-tournament

`experiments/cross_tournament.py` plays each structure through `run_jobs(_run_episode_job, jobs, workers)` (line
815), "the runner's own job tuple" (line 10), and records each structure through `write_outcomes` (line 98 import;
one write per structure). So a P3 game costs what a runner tournament game costs, about 0.15 s of CPU at 24 tributes
on the idle machine (section 2.1), and every speedup in section 2 that reaches a full-field voting game reaches P3
in full: the recommended set's 16 percent per full-field game is also P3's. Hash deduplication plays byte-identical
champions once ("about 13,800 games saved", line 24). 7D's budget is up to 4 h, tracked apart from the 296 h
(COMPUTE_BUDGET.md 6.2).

## 5. The next optimisation release

### 5.1 Content, ordered by return per hour

| Order | Item | Return | Hours | Debt |
| --- | --- | --- | --- | --- |
| 1 | Rank 1, `alive` into `perceive` | about 3 percent of a run | 0.5 | |
| 2 | Rank 2, the enum hash out of the ballot key | about 2 percent | 0.5 | the leftover registered as section 7's first new item |
| 3 | Rank 3, the `certain` fold, with the extended pin | about 2 percent | 1 | |
| 4 | Rank 5, one centre distance per decision | about 1.5 percent | 1.5 | |
| 5 | Rank 4, the downhill map | about 1.7 percent | 2 | |
| 6 | Rank 6, land-only `RingLayout.apply` with the `math.hypot` rule | about 2.3 percent | 2 | |
| 7 | Rank 7, the scan memo, after its hit-rate measurement | 0 to 2.5 percent | 3 | |
| 8 | Rank 15, worker RSS on the progress line | a measurement the campaign lacks | 1 | section 7's third new item |
| 9 | The profiler's missing category (1.3) | the breakdown sums to 100 | 0.5 | section 7's second new item |
| 10 | TD-075, the orchestrator's folder collision (`complete.json` names its manifest) | 6D launches 32 cells with fresh controls named like the pilot's; one skipped cell costs a rerun | 2 | TD-075 |
| | Docs pages, CHANGELOG, independent review of each lane, integration gates | | 4 | |
| | **Total** | **about 12.5 percent of a run, 1.14x (1.18x with item 7)** | **18** | |

### 5.2 Gates

1. `ruff format --check . && ruff check .` clean.
2. The full suite green; `HG_GOLDEN_FULL=1` green; `tests/golden/baseline.json` not recaptured (`git diff --stat`
   empty on it).
3. `tests/test_voting_exact.py` extended: the folded probability vector equals the two-array blend bit for bit over
   the same million ballots; the `.value`-keyed ballot picks the same index and leaves the generator in the same
   state.
4. The downhill map equals the loop on 500 random arenas (in the arena-equivalence test); `RingLayout.apply`'s
   terrain and resource hashes unchanged in the goldens.
5. The pilot-style reproduction (300 iterations of the pilot control, 0.15 h) against `batch64_s16`'s first 300 rows:
   zero mismatches, 25 keys (MAINT_0122_PLAN section 6).
6. The profiler before and after, alternated, on the idle machine, and this time with a small-field cell beside 16
   and 64 games (a one-tribute or four-tribute arena through `--config` overrides, or a short survive-lesson run),
   so the per-run figure is measured rather than weighted by hand. Medians with min-max into the CHANGELOG's
   Measured block and section 6.
7. Independent review of each lane by an agent that did not write it.

### 5.3 Where it lands: 0.12.3 or 0.13.0

The owner approved the candidate at a6afdb1 for merge after 6C with an independent verification, and 6D and 6E run
entirely on 0.12.2 with fresh controls (RESEARCH_DECISIONS.md 2026-12-11 item 3; COMPUTE_BUDGET.md 6.2). Reopening
the candidate for a 0.12.3 would spend that verification again and put a second version in front of 6D.

The saving decides it. Over 6D and 6E, about 78 h planned on 0.12.2 (52 + 26, COMPUTE_BUDGET.md 6.2), 12.5 percent is
**about 10 h** (6 to 13 with the estimate's range), inside the projection's own 0.75x to 1.5x band. Over experiment
7, about 220 h without 7F ([EXP7_DESIGN.md](EXP7_DESIGN.md) line 567, range 185 to 295), the same set saves **about 28
h**, and more where experiment 7 plays full-field tournaments (16 percent per game): 25 to 35 h. Against 18
engineering hours the return is 0.6 machine-hours per hour if only 6D and 6E benefit and about 2 if experiment 7
runs.

Recommendation: **fold the content into 0.13.0**, the branch experiment 7 will run on, and leave 0.12.2 as approved.
Offer the owner the alternative: a 0.12.3 candidate verified in the same idle window as 0.12.2 (the gates add about
an hour: suite 4 min, goldens 1.5 min, the reproduction 9 min, two profiler runs), for the 10 h over 6D and 6E, with
the registry recording the version per stage as section 6 of MAINT_0122_PLAN requires. Either way the code can be
written now, during 6B's and 6C's remaining 28 h on 0.12.1, because none of its gates needs the machine until the
profiler and the reproduction.

## 6. The performance-engineering ledger

Continued from MAINT_0122_PLAN section 7, one row per release that claims a speed or reliability change.

| Release | Engineering hours | Measured speedup (cell, before to after, median and min-max) | Campaign machine-hours saved | Incident hours avoided | Net return | Source |
| --- | --- | --- | --- | --- | --- | --- |
| 0.12.0 | not recorded | 64 x 6: 9.26 [9.05 to 9.88] s to 4.41 [4.34 to 4.68] s, 2.10x; 16 x 6: 3.13x | about 320 h not spent on experiment 6 | 0 (no detector) | not computable | CHANGELOG 0.12.0 Measured; COMPUTE_BUDGET.md 1 |
| 0.12.1 | not recorded | none claimed; pool wait loop about 0.25 ms a batch | 0 | none yet | reliability release | CHANGELOG 0.12.1; ENGINEERING_HEALTH.md 4 |
| 0.12.2 (candidate a6afdb1, merge approved for after 6C) | 19 planned; actual not recorded | 2026-12-08 22:10, idle machine, 0.12.1 then the branch: 16 x 6 1.59 [1.38 to 2.06] s to 1.21 [1.15 to 1.36] s, 1.31x; 64 x 6 4.41 [4.03 to 4.54] s to 3.53 [3.41 to 3.96] s, 1.25x; rollout 3.64 to 2.88 s, validation 0.448 to 0.356 s, update unchanged. Full-field iterations only; per-run 1.13 to 1.25x estimated. In-process single game on the candidate, idle machine, 2026-12-11: 0.148 s CPU, 0.398 s under cProfile (this plan, 2.1) | about 20 h over 6D and 6E (65 to 52 and 32 to 26 at 1.25x; COMPUTE_BUDGET.md 6.2); 0 over 6B and 6C, kept on 0.12.1 | 0 so far: the progress watchdog has not fired | about 1.0 before incidents (20 / 19), estimate; to be replaced from 6D's ledger | release CHANGELOG.md 0.12.2 Measured; COMPUTE_BUDGET.md 6.2; ENGINEERING_HEALTH.md 11 |
| proposed (0.12.3 or folded into 0.13.0; this plan) | 18 planned | estimate: 1.19x per full-field iteration, 1.14x per run (1.25x and 1.18x with the scan memo); to be measured alternated with a small-field cell (5.2 gate 6) | about 10 h over 6D and 6E if landed before 6D, else 0; 25 to 35 h over experiment 7's 220 h | 0 claimed | 0.6 (6D and 6E only) to about 2 (with experiment 7), estimate | this plan, sections 2.3 and 5.3 |

## 7. Debt: what the campaign introduced and what the next release should retire

States are the registry's (`../TECHNICAL_DEBT.yaml` on main at e192be9), which has not yet been updated for the
candidate because the candidate is not merged; the merge should move the first group.

**Retired by the 0.12.2 candidate, registry still open** (release CHANGELOG.md names each): TD-067 (the progress
watchdog), TD-065 (classification by log offset; stale lock renamed), TD-058 (E402 `per-file-ignores`), TD-055
(`load_champion_spec` shared), TD-045 items 3 and 4 (`null` for NaN; `result_row` for the rebuild; the registry says
"partially resolved (0.12.1)" and should say resolved). Not retired despite being listed under MAINT_0122_PLAN 5.1
item 1: TD-053 and TD-029 (no CHANGELOG line names them; both still open).

**Open items the next release should carry**: TD-075 (orchestrator folder collision; target "0.12.2 or 0.12.3", not
in the candidate; section 5.1 item 10, before 6D's 32 cells); TD-069 and TD-074 belong to the 6D and 6E manifests,
not to code; TD-068 (replay of the archived tournaments; its target "before the 6A analysis" has passed and the item
is still open: the validation lane should say whether it was done or is withdrawn); TD-059 (checkpointing) stays a
trainer-level design; TD-063 (the stall site) stays until a stall is seen or 6D passes without one.

**Open items that are not engineering**: TD-070 and TD-071 await owner decisions (commit 08be68c wrote the
population-chance erratum, so TD-071 is at least partly discharged and the registry should say which pages carry the
note); TD-072 (the analysis scripts' comment standard); TD-076 (replication debt). TD-073 was never issued
(`../TECHNICAL_DEBT.md` line 22).

**New debt this plan found, to register at the next release** (ids are proposals; the registry assigns them):

1. The ballot key still hashes an `Enum` member in Python, 48,833 calls a game, 2.7 percent of a full-field game: a
   performance leftover of 0.12.2's tuple-key change (section 2.1; rank 2 retires it). Category performance,
   severity low, likelihood high.
2. `experiments/profile_training.py`'s breakdown leaves about 4 percent of an iteration in no category (`Game.__init__`
   outside `Arena.__init__`: the supply scatter, the players, the brains), so the published shares sum to 95.7 and
   96.2 percent and the early-ladder cost of construction is invisible in the table (section 1.3). Category
   measurement, severity low. Section 5.1 item 9 retires it.
3. `memory_mb` in the learning rows and `peak_rss_mb` in the profiler are the parent's peak RSS; no worker's memory
   is recorded anywhere, and the parent's own peak grows about 500 MB over a 3,000-iteration run for reasons not
   diagnosed (section 2.2 ranks 15 and 16). Category observability, severity low, likelihood high. Section 5.1 item 8
   adds the measurement; the diagnosis waits for an idle machine.
4. `tests/test_voting_exact.py` pins `Ballot.winner` to numpy 1.26.4's `choice` arithmetic while `pyproject.toml`
   requires only `numpy>=1.24` (release CHANGELOG, 0.12.2 Changed, says so); on another numpy the goldens are the
   only guarantee. Already stated in the CHANGELOG; register it so the `requirements.txt` pin question is a decision
   rather than a surprise. Category reproducibility, severity low, likelihood low.

---

Skipped or not checked: no benchmark, test suite or `profile_training.py` run was made (the lead's alternating
profiles were running; the owner's instruction); the one in-process profile is of one game and one seed on the
candidate, so its shares carry a single game's variance and cProfile's bias toward Python-level code; the scan memo's
hit rate (rank 7) and the parent's memory growth (rank 16) are measurements this plan proposes, not numbers it has;
the per-run shares (47, 17, 36) are the previous plan's from 0.12.1 ledgers and were not recomputed for 0.12.2,
where the full-field share shrinks a little; TD-053's and TD-029's content was not reread, only their absence from the
release CHANGELOG checked; whether `_run_episode_job` returned `result["game"]` before P2 was inferred from
`common.py` having no diff, not from reading the job function. The risk the lead must know: the recommended set is
six small exact items whose sum is about 1.14x per run; nothing above 5 percent per run remains in pure Python, so
the next step change is rank 14's compiled kernel, which is an owner decision about dependencies and readability, not
an optimisation.
