# numba feasibility study: a compiled perception backend

**Date:** 2026-12-12. **Author:** the performance lane. **Evidence grade:** measurement plus design.
**Mandate:** the owner's decision of 2026-12-12, item 6 ([RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)):
investigate and prototype in an isolated worktree with an independent reviewer; integrate only if exact equivalence
meets the release standard; otherwise at most an optional backend with the validated implementation as the default;
backends are not mixed in confirmatory experiments without independent justification.
**Prototype:** worktree `the proto-numba worktree`, branch `proto-numba`, uncommitted. Files:
`hunger_games/perception_numba.py`, the `HG_PERCEPTION_BACKEND` switch in `hunger_games/player.py`,
`tests/test_perception_backend.py`, and their docs pages (`docs/perception_numba.md`,
`docs/tests/test_perception_backend.md`, a gotcha in `docs/player.md`), plus a CHANGELOG line under Unreleased.
**Origin:** rank 14 of [MAINT_NEXT_PLAN.md](MAINT_NEXT_PLAN.md), which estimated perception at about 40 percent of an
iteration and deferred the work until experiment 7's 220 h made the return worth an owner decision.

## 1. Summary

The prototype is exact on this machine. Every reachable game position gives the same perception, the same actions
and the same random draws on both backends. End to end, on an idle machine, it makes a 64-game PPO training
iteration about 1.17 times faster (a saving of about 15 percent of iteration time) and a 16-game iteration about
1.10 times faster (about 9 percent). The recommendation is to let it enter the normal independent review and
integration process as an optional backend, off by default. It must not be switched on during 6D or 6E. A later
release could offer it for experiment 7 once the golden tests pass with it enabled, and a confirmatory comparison
must never mix the two backends.

## 2. What was compiled, and what was not

numba is a just-in-time compiler: the first time a decorated Python function is called, it infers the type of every
variable and hands the function to LLVM (the compiler library behind clang), which writes machine code. Later calls
run that machine code.

Two of the three compiled kernels are wired into `Player.perceive` on the numba backend:

| Kernel | Replaces | Arithmetic | Wired |
| --- | --- | --- | --- |
| `scan_resources` | `Player._scan_resources` (the nearest supply in the vision window) | integer only | yes |
| `downhill_direction` | `Arena.downhill_direction` (the first strictly lower neighbour) | comparisons of heights, no float arithmetic | yes |
| `nearby_players` with `threat_level` | the loop over other tributes and the stable sort in `perceive` | one float expression, `0.4 s + 0.4 w + 0.2 h` | no |

Why the two wired kernels are safe: integer arithmetic and float comparisons give the same answer on any correct
compiler, because nothing is rounded. A float sum, by contrast, can change in its last bit if a compiler reorders it
or fuses a multiply and an add into one instruction (a fused multiply-add, which rounds once instead of twice).

Why the float kernels were not wired:

- `nearby_players` is slower than the Python it replaces. The tribute state lives in `Player` objects, so the kernel's
  input arrays must be rebuilt on every call: 17.3 microseconds with the kernel against 5.8 for the Python loop, one
  tribute of a 24-tribute game, 20,000 calls, single process (source: `docs/perception_numba.md` in the worktree).
- `threat_level` is the one float expression on the perception path. With `fastmath=False` (written out in the
  decorator) it compiles to three multiplies and two adds in Python's order, with no fused multiply-add, and a test
  inspects the compiled code for that. It was kept as evidence and as the place the fused multiply-add risk is
  tested, not as a speedup. Wiring it would add a float risk for no measured gain.

Compile options for every kernel: `cache=True, fastmath=False, error_model="python"`. No `parallel`, no `prange`, no
`float32`, no random generator in the module (the reviewer's reading).

## 3. Exactness evidence

The project's release standard is bit for bit: a seeded game must be the same game, every perception vector, every
action and every random draw.

1. **The goldens (the engineer's runs, single process).** All 149 golden game rows of `tests/golden/baseline.json`
   (44 simulation and 105 learner games, with per-tick perception hashes and trajectories) and its 7 single-process
   trainer records replay with zero differing fields on the numba backend. The 4- and 6-worker PPO records and the
   2-worker genetic records were not run, to keep worker pools off a shared machine. The reviewer read these results
   but did not rerun them. Source: the CHANGELOG line in the worktree; scripts
   `the session scratchpad` and `golden_trainers.py`.
2. **The backend comparison tests.** `tests/test_perception_backend.py`, 24 tests, all passing (8.58 s, rerun
   single process and niced after the review edits on 2026-12-12). They cover every cell of two busy 120-by-120
   arenas at radii 0, 1, 8 and 30 (115,200 scans); all 255 tie layouts of eight equidistant supplies; every cell
   for the downhill search, including a flat map where every neighbour ties; 20,000 threat triples compared as bit
   patterns; every perception of four short seeded games; tributes on every corner and edge; and twelve whole games
   compared action by action, with the same winner, tick count and final random-generator state.
3. **The reviewer's adversarial runs** (`the session scratchpad`,
   single process). Downhill search, 168,000 cases with 0.0, -0.0, ties, infinities, NaN and subnormals: 0
   disagreements. Supply scan, 3,000 cases with positions from -3 to past the far edge: 29 disagreements, every one at
   a tribute position off the grid. **0 disagreements at any reachable position.** The game never puts a tribute off
   the grid (positions are set only after an `is_walkable` check or at placement). Off the grid, Python's slice end
   goes negative and counts back from the far edge, so the quirk is in the Python reference, not in the kernel. The
   worktree's docs now say so.

**Scope of the claim.** Equivalence is demonstrated on this machine (Apple arm64) with numba 0.62.1 and numpy 1.26.4
under Python 3.11. Another CPU, operating system, numba or LLVM version is covered only by rerunning the goldens and
`tests/test_perception_backend.py` there with the backend enabled. Nothing about the wired kernels is expected to
differ, since they do no float arithmetic, but expectation is not evidence.

## 4. Measurements

### 4.1 Single process

From `docs/perception_numba.md` in the worktree, measured on a loaded machine (load average about 28):

| What | Python | numba |
| --- | --- | --- |
| supply scan, one call | 5.6 us | 0.5 us |
| downhill search, one call | 2.1 us | 0.8 us |
| `perceive`, one call, mid-game tribute, 50,000 calls | 23.2 us | 14.7 us |
| a default game, minimum of 5 plays, seeds 1 to 5 | 1.00 | 0.78 (range 0.72 to 0.86) |

Source for the game ratio: `the session scratchpad` (mean ratio
0.781, min 0.721, max 0.859, 5 seeds). The per-call figures predict a saving of about 13 to 15 percent per game
(perceive is about 40 percent of a game and saves about a third). The 22 percent saving the game ratio implies is
likely an overestimate from the noisy machine.

### 4.2 End to end, idle machine

Command: `experiments/profile_training.py --games 16 64 --workers 6 --reps 2 --iterations 3`, PPO on the default
arena, the same tree with the backend set by `HG_PERCEPTION_BACKEND`, run in the order python, numba, python, numba so
drift shows in both arms. Script: `the session scratchpad`. Results:
`the session scratchpad{python,numba}_{1,2}/profile.md`. Figures are warm
medians (every iteration but the first of each rep, n = 4 per round) with the min-max range, in seconds per
iteration.

| Games | Phase | python round 1 | python round 2 | numba round 1 | numba round 2 | python mean / numba mean |
| --- | --- | --- | --- | --- | --- | --- |
| 64 | total | 3.66 [3.65-3.66] | 3.39 [3.24-4.28] | 3.06 [2.77-5.18] | 2.94 [2.81-3.70] | 3.53 / 3.00 = 1.17 |
| 64 | rollout | 2.94 | 2.80 | 2.37 | 2.37 | 2.87 / 2.37 = 1.21 |
| 64 | validation | 0.375 | 0.373 | 0.347 | 0.331 | 0.374 / 0.339 = 1.10 |
| 64 | update | 0.326 | 0.202 | 0.330 | 0.231 | 0.264 / 0.281 (no change expected; noise) |
| 16 | total | 1.22 [1.16-1.26] | 1.12 [1.11-1.13] | 1.09 [1.06-2.12] | 1.04 [1.02-1.08] | 1.17 / 1.07 = 1.10 |
| 16 | rollout | 0.764 | 0.714 | 0.659 | 0.625 | 0.739 / 0.642 = 1.15 |
| 16 | validation | 0.389 | 0.373 | 0.361 | 0.354 | 0.381 / 0.358 = 1.07 |

Reading:

- At 64 games the iteration takes about 15 percent less time (1 - 3.00 / 3.53). The saving sits in the rollout and
  validation phases, which play games; the update phase, which plays none, does not move beyond its noise. This
  agrees with the 13 to 15 percent the per-call timings predicted, and confirms that the single-process 0.78 was an
  overestimate.
- At 16 games the saving is about 9 percent, because the fixed costs (the update, six validation games and pool
  overhead) are a larger share of a short iteration.
- Two rounds per arm, four warm iterations each, on one machine: the spread between rounds of the same backend
  (3.66 against 3.39 for Python) is about half the gap between backends, so the 1.17 is a point estimate with an
  uncertainty of several percent, not a precise figure. Both numba rounds beat both Python rounds at both sizes.
- Peak resident memory of the parent and finished children was 268 and 325 MB (Python) against 294 and 307 MB
  (numba) at 64 games: no difference visible at this resolution. Per-worker memory was not measured separately.

## 5. Compile cost and caching

- Importing numba costs about 0.55 s per process. On an empty cache the first calls compile both kernels in 0.7 to
  0.9 s; with a warm disk cache the first calls cost 0.25 to 0.4 s, mostly numba's one-time dispatcher setup
  (worktree docs, single process).
- Each worker process pays the import and first-call cost once, about 1 s warm and 1.5 s cold. Training pools are
  reused across iterations, so this is paid once per pool, not per iteration. In the end-to-end runs the pool
  start-up at 16 games was 0.56 and 0.48 s on Python against 0.57 and 0.56 s on numba, so the numba import and
  warm-cache setup add at most about a tenth of a second to a pool's start, inside the noise of two rounds.
- `cache=True` writes the machine code to `hunger_games/__pycache__/numba_cache/`, which `.gitignore` already
  excludes; a user's `NUMBA_CACHE_DIR` takes precedence. Workers share that folder, so only the first process to
  call a kernel compiles. The cache is tied to the CPU it was built on; a mismatch makes numba recompile.
- Setting the cache folder changes numba's process-wide setting, which would affect any other numba code in the same
  process. There is none today (reviewer's nit 6).

## 6. Costs other than time

- **Dependency.** numba is not a declared dependency: `pyproject.toml` and `requirements.txt` are unchanged. It is
  present only because the shared anaconda environment already holds numba 0.62.1. Declaring it, even as an optional
  extra, would make numba's supported numpy window the project's numpy floor and ceiling, and numba releases lag
  numpy's. numba and llvmlite add tens of megabytes.
- **Portability.** Exactness is shown on one platform (section 3). Each new platform or numba version needs the
  goldens rerun with the backend on.
- **Provenance.** Nothing records the backend in a run folder today. Before any recorded run uses it, the active
  backend and the numba version must go into the run's environment record (reviewer's nit 5).
- **Workers.** Only the `HG_PERCEPTION_BACKEND` environment variable reaches workers: on macOS the pool starts each
  worker fresh and re-imports the modules, so a `set_perception_backend` call in the parent reaches none of them.
- **Maintainability.** The kernels are a second implementation of two short loops in a project whose purpose is
  readable code. The Python path stays the reference, and the lockstep tests must be kept green whenever either side
  changes. An in-place edit of `arena.heights` without `set_terrain` would make the paths disagree; nothing does
  that today.

## 7. Research-wide estimate (estimates, not measurements)

The measured saving applies to training iterations at the full field. Taking about 15 percent of iteration time at 64
games, and about 9 percent at 16 games, as the planning figure:

| Stage | Planned or projected hours | Saving if numba were used | Can it be used? |
| --- | --- | --- | --- |
| 6D (32 cells, running) | about 52 h projected for the stage on 0.12.2 ([COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) section 6.2); the remaining hours are that less what has run | up to about 8 h for the whole stage, less for its remainder | No. 6D runs on the frozen 0.12.2 Python path |
| 6E (8 cells at 128 games) | about 26 h projected | about 4 h (128-game iterations are game-dominated, so likely at least 15 percent) | No, same reason |
| Experiment 7 ([EXP7_DESIGN.md](EXP7_DESIGN.md), total without 7F) | 220 h (band 185 to 295) | equal-episode training stages 7A (33 h), 7B (15 h) and 7C (120 h), 168 h in all: about 25 h. 7A's wall-clock arm (45 h) is budgeted in wall clock, so numba would buy iterations, not hours, which changes the arm. 7D and 7E are tournament games only (7 h); the per-game saving of 13 to 22 percent would apply | Only after a release that ships it and passes the goldens with it on, and only for whole experiments |

So the realistic prize is about 25 h of experiment 7's 220 h (about 11 percent of the total), plus a few hours of
tournament games. 6D and 6E cannot take any of it. This is smaller than MAINT_NEXT_PLAN rank 14's estimate of 25 to
30 percent (55 to 65 h), because only two of the three loops were worth wiring and perception is not the whole
iteration. 7C's neural opponents may change perception's share of an iteration; that has not been measured.

## 8. Recommendation against the owner's rules

1. **Exactness.** Met on this machine for every reachable state (section 3). The prototype may therefore enter the
   normal independent review and integration process, as an optional backend, **default off**, with the Python path
   as the reference and the default.
2. **Not mid-stage.** It must not be switched on during 6D or 6E. Both run on the frozen 0.12.2 Python path, and
   changing the backend inside a stage would mix backends within one comparison.
3. **Experiment 7.** A later release could make the backend available for experiment 7 after the full suite and
   `tests/test_golden.py` pass on the default backend and the goldens (all records, including the worker-pool ones)
   pass with the backend enabled, on the machine that will run the experiment. The backend and numba version would
   then be recorded in every run's provenance.
4. **No mixing.** Within any confirmatory comparison every arm, control included, runs on the same backend. A control
   reused from an earlier Python-path stage cannot be compared against numba arms on wall-clock outcomes; on
   game outcomes the backends are identical by construction, but the rule stands unless an independent justification
   is recorded first.
5. **Still to do before integration.** Run the full suite and `tests/test_golden.py` on the default backend once the
   machine is free (the reviewer's last required item, not done because 6D is running); rerun the 4- and 6-worker
   PPO records and the 2-worker genetic records with the backend on; decide with the owner whether numba becomes an
   optional declared extra.

The decision whether to integrate, and whether the roughly 25 h for experiment 7 is worth a permanent optional
dependency, is the owner's.

## 9. Review edits applied (2026-12-12)

The independent review approved the prototype as an optional backend, off by default, and required four doc and test
edits, now applied in the worktree:

1. A gotcha in `docs/perception_numba.md` stating that equivalence holds for tributes on the grid and naming the
   negative-slice difference off it.
2. `tests/test_perception_backend.py` now asserts the dead-tribute-in-sight counter for every configuration. The
   map-edge counter is recorded but not asserted, because two of the four seeded games (22 and 24) put no living
   tribute on the edge (an attempted assertion failed on those two); the edges are covered by the dedicated
   corner-and-edge test. `docs/tests/test_perception_backend.md` says exactly this.
3. "An upper bound" replaced in `docs/perception_numba.md` and the CHANGELOG by: the saving, 22 percent, is likely an
   overestimate; about 13 to 15 percent is expected.
4. The worker wording in `docs/perception_numba.md` and `docs/player.md`: only `HG_PERCEPTION_BACKEND` reaches workers.

After the edits: `tests/test_perception_backend.py` 24 passed in 8.58 s (single process, niced); `ruff format` left
129 files unchanged; `ruff check` passed. Nothing was committed.
