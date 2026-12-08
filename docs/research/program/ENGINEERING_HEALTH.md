# Engineering health checkpoint — release 0.12.1

Written 2026-12-07 against the integrated, uncommitted 0.12.1 working tree: four lanes (the worker pool's
lifecycle, atomic run artifacts and `--resume`, the experiment manifest and orchestrator, and the golden-baseline
expansion), each reviewed to a passing verdict across one to three rounds. This checkpoint reads
[TECHNICAL_DEBT.yaml](TECHNICAL_DEBT.yaml) and the four lane reports, and verifies every claimed fix against the
code rather than trusting the reports alone.

## 1. New debt reviewed

Sixteen items (TD-051 to TD-066) were added from the lanes' own accepted lower-severity findings and open
questions: a sibling thread's `CancelledError` on a shared pool (TD-051), the private
`threading._register_atexit` API (TD-052), the orchestrator lock's pidfile race (TD-053), synchronous
`after_cell` hooks (TD-054), the duplicated champion loader (TD-055), `0o600` permissions on atomic writes
(TD-056), the golden tolerant mode's hash-exactness limit (TD-057), twelve tests' `# noqa: E402` imports
(TD-058), mid-variant checkpointing left out of scope (TD-059), `--resume` replaying a restored variant's
tournament (TD-060), leftover empty worker trace files (TD-061), `shutdown_pools`' per-pool wait bound (TD-062),
the stall's still-unknown cause (TD-063), the defensive pid check in `cleanup_workers.py` (TD-064), the
orchestrator's whole-log-tail misclassification (TD-065), and `manifest.py`'s duplicated `check_known` (TD-066).
Every one of these was a finding a reviewer raised and a lane or the release accepted as low severity rather than
blocking; none was invented for this checkpoint. Thirteen of the sixteen are low severity and bounded (a doc
sentence, a one-line fix, or a narrow race that needs a human to lose a timing coincidence); two are low-effort
and already have a stated fix (TD-052, TD-056); three are medium (TD-059, TD-063, and TD-045's remainder) and
belong on the next cycle's list below.

## 2. Unresolved debt from previous releases

Forty of the fifty pre-0.12.1 items are untouched by this release because they are about past experiments'
science and documentation (the papers, the launchers that produced them, the statistics), not about the pool,
artifacts, manifest or golden lanes this release touched. The seven high-severity items (TD-001, TD-002, TD-003,
TD-014, TD-025, TD-026, TD-036) are all in that category and all still open; none was in scope for an engineering
release. Three items this checkpoint checked specifically for 0.12.1 relevance and found unchanged:
TD-019 (`run_horizon.sh` is still a live, divergent second launcher — the 0.12.1 manifests reproduce experiment
5b and a new pilot, not the discount sweep), TD-029 (the orchestrator does not wrap cells in a sleep guard; the
README instead tells the user to wrap `nohup ... orchestrate.py` in `caffeinate` by hand), and the six
reward-sweep scripts TD-022 names (`run_ablations.sh` and five siblings — confirmed present and unedited in
`git status --short`).

## 3. Architectural implications for experiment 6 and 7

`hunger_games/research/manifest.py` and `experiments/orchestrate.py` give experiment 6 (and whatever comes after
it) provenance a hand-written launcher never had: a ledger with commit, dirty flag, hardware and checksums per
cell, a per-cell watchdog, and a resume that will not silently redo finished work. `experiments/manifests/
exp6_pilot.yaml`, the four-arm cold-PPO pilot, is the first real user of this path. Two implications follow. First,
a manifest's budget check only protects a single invocation's instructions, not the machine while it runs: nothing
in the orchestrator stops a second manifest, or a hand-run script, from sharing the same workers and CPU, so
experiment 6 and 7's planning should assume one manifest at a time on this machine, matching TD-053's finding that
the lock is a convenience, not a scheduler. Second, the six reward-sweep scripts (TD-022) and `run_horizon.sh`
(TD-019) are exactly the kind of launcher the manifest format replaces, and migrating them before experiment 7
reuses their pattern would retire six-plus copies of one skip-logic block rather than adding a seventh.

## 4. Performance regression status

The pool's wait loop (the `concurrent.futures.wait(FIRST_COMPLETED)` replacement for `pool.map`, needed for the
mid-batch cancellation and the worker registry) costs about 0.25 ms more per batch, per the pool lane's own
measurement (0.12.0 tree 8 ms min / 8 ms median against the 0.12.1 worktree's 11 ms min / 13 ms median, twenty
`run_jobs` calls of six trivial jobs). Against a batch of real games that takes seconds, this is noise, and the
golden baseline's 149 games plus twelve trainer records are byte-identical to the 0.12.0 capture, so no training
arithmetic moved. This checkpoint did not re-run the profiler; the release manager runs `experiments/
profile_training.py --quick` before tagging, and that run is the gate this number should be checked against, not
a rerun here.

## 5. Reliability assessment

Three real reliability gaps closed this release: orphaned workers after a `SIGTERM` (TD-017, resolved — a
parent-death watcher plus a bounded, correctly-ordered `shutdown_pools`), a pool-creation race between two
threads (part of TD-045), and a worker that dies idle between batches leaving a broken pool in the table for
every later call (found and fixed inside this same release's review, not a pre-existing registry item). What
remains open and medium: a sibling thread's `CancelledError` when one thread's stall closes a shared pool
(TD-051, accepted across three review rounds as an exceptional-path interaction); the orchestrator's lock has a
theoretical pidfile race (TD-053, needs two near-simultaneous starts on one machine); and the stall that started
this lane's work has not recurred in 27 tries and still has no explanation (TD-063) — the mitigation (a bounded
retry, a diagnostics file, `SIGUSR1` tracebacks) means a recurrence is now visible and survivable, not that it
cannot happen again.

## 6. Testing and reproducibility gaps

The golden baseline grew from 117 games and 3 PPO records to 149 games and 12 trainer records, verified
byte-identical to the 0.12.0 file entry by entry (0 missing, 0 differing, 0 not byte-identical). Still uncovered,
per docs/research/README.md's own list: REINFORCE's own update, any trainer with a `Curriculum` attached
(promotions, confirmation, retention, the growing interface), `generalise`'s per-game variants, more than one
learner per game, scenarios and the cornucopia/ring layouts, block-brain presets other than coward, masked
champions beyond the one masked survive lesson, the research tooling that reads a run folder, and any platform
other than the capture machine (TD-057: tolerant mode relaxes clear floats only; a hash mismatch from a different
BLAS would still fail). Reproducibility gained a real primitive this release: every record file is now written
atomically and a `complete.json` marker makes a run's finished state checkable without reading its content
(`experiments/check_runs.py` classified all 171 of this repository's own `results/` folders with zero corrupt).
What it still lacks: mid-variant checkpointing (TD-059) and a resume that avoids replaying a restored variant's
tournament (TD-060).

## 7. Prioritised maintenance proposal for the next cycle

Top five, in the order to take them:

1. **TD-059 — mid-variant checkpointing for `--resume`.** The biggest gap left by this release's own headline
   feature: a variant killed deep into training still retrains from scratch. High effort, but it is the one item
   here that erodes the value of everything else the artifacts lane built.
2. **TD-045's remainder — `extra_kl` as non-standard JSON and `tournament_from_champions.py`'s column
   mismatch.** Both are small, both were named in the 0.12.0 report and carried forward untouched, and both are
   now the only unresolved pieces of a punch list that is otherwise closed.
3. **TD-063 — the stall.** Not a code fix; a standing instruction to keep the detector armed on long profiling
   runs and to capture a `SIGUSR1` dump the next time it happens, so the 28th invocation either explains it or
   rules out the leading suspect.
4. **TD-058 — one `pyproject.toml` `per-file-ignores` entry for `tests/*`.** Retires twelve repeated `# noqa:
   E402` markers at once; the lowest-effort, highest-count cleanup on the list.
5. **TD-022 and TD-019 — migrate the six reward-sweep scripts and `run_horizon.sh` to manifests.** The mechanism
   this release built for exactly this purpose is sitting unused by the scripts named in the registry as needing
   it.

## 8. What was implemented this cycle

A module lock around pool creation and discard; a parent-death watcher thread so a killed launcher leaves no
workers; a worker registry (`results/.workers/`) that `experiments/cleanup_workers.py` reads to terminate only
recorded, verified pids; stall detection (`stall_seconds`, a diagnostics report, one retry, `StalledBatchError`)
and `SIGUSR1` traceback dumps; a `shutdown_pools` bound that holds at interpreter exit via
`threading._register_atexit`; atomic writes and a `complete.json` marker for every run and variant folder
(`hunger_games/research/artifacts.py`); `experiments/check_runs.py` and `experiments/run_comparison.py --resume`;
a declarative experiment-manifest format and `experiments/orchestrate.py`, with `experiments/manifests/
experiment5b.yaml` and `exp6_pilot.yaml` as its first two manifests; and a golden baseline that now fingerprints
twelve trainer records and five more lessons across a platform-exact simulation section and a tolerant-capable
network section.

## 9. Validation status

Each lane passed ruff format/check clean and its own test file within budget; the pool lane's full suite ran
green (232 passed, 1 skipped) after its final round, and the golden lane's full gate
(`HG_GOLDEN_FULL=1`) passed at 108.6 s against a 4-minute budget. This checkpoint did not re-run the suite,
the golden gate, or the profiler — it read the lane reports' own measurements and verified the code they
describe, per its scope (the two debt files and this one). The full-suite and golden-gate rerun that gates the
actual release remains the release manager's step, as every lane report says.

## 10. Overall health statement

0.12.1 closed one real reliability debt outright (TD-017) and meaningfully narrowed two more (TD-028, TD-046)
without introducing a high-severity defect: every review round that found a high or medium problem (the `find_
folder` prefix bug, the idle-worker `BrokenProcessPool` leak, the `atexit` ordering bug, the space-in-path hook
bug) got it fixed in a later round before this checkpoint, not left as debt. What is left is a longer, mostly-low
registry (56 open of 66) because the lanes' own reviewers were thorough enough to surface sixteen more small
things worth tracking rather than letting them go unrecorded. The recurring pattern across both this release and
the last is process lifecycle — pools, workers, locks, launchers — generating debt in proportion to how much
concurrency and automation the project adds; the manifest and orchestrator are a bet that paying down the
launcher half of that pattern now (migrating the remaining scripts, item 5 above) is worth more than the next
feature.
