# Agent handoff

How to resume the research program from the repository alone. Read in this order: this page,
[RESEARCH_STATUS.md](RESEARCH_STATUS.md), [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md),
[RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md), the 2026-12-11 entry of [RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md),
then the registries. Updated at every milestone; this revision is 2026-12-11 (night, after 6B).

## Repository state

- `origin/main` is at `02d787b` (release 0.12.1: the tag `v0.12.1` points at `78b57dd`, and `02d787b` is the chore
  commit after the tag that recorded the 296 h authorisation), pushed 2026-12-07 with the owner's authorisation. Local `main` is at `f4d2d63`, sixteen commits ahead, all documentation under
  `docs/research/program/`; `hunger_games/` and `experiments/` are identical to `02d787b`, which is why 6B's frozen
  manifest runs from this checkout.
- Branch `release-0.12.2` is at `a6afdb1` in the worktree `/private/tmp/claude-501/hg-release` (recreate with
  `git worktree add /private/tmp/claude-501/hg-release release-0.12.2`). Gates green (264 passed, 1 skipped; full
  goldens byte-identical); profiler before-and-after and the 300-iteration reproduction recorded in its
  `CHANGELOG.md` 0.12.2 Measured. Not merged, tagged or pushed.
- The folder name contains spaces; the commit gate needs the symlink path `/private/tmp/claude-501/hg-repo`
  (`.claude/rules/git-workflow.md`). The security-review marker is set in its own command before each commit. A
  machine restart clears `/private/tmp/claude-501/`; recreate the symlink and the worktrees first.
- `results/` (git-ignored) holds every finished run; `docs/results/` holds the published copies. Never modify,
  restart or delete a finished run; `experiments/check_runs.py --legacy results` lists them.
- A read-only checkout of the pre-0.12.0 baseline (commit c640ef0) can live at `/private/tmp/claude-501/hg-baseline`
  for benchmark comparisons; recreate it with `git worktree add /private/tmp/claude-501/hg-baseline c640ef0`.

## Gates to run before anything else (not while a stage is running)

```
ruff format --check . && ruff check .
MPLBACKEND=Agg python -m pytest tests -q                      # the suite, about two and a half minutes
HG_GOLDEN_FULL=1 MPLBACKEND=Agg python -m pytest tests/test_golden.py -q   # the exactness gate
python experiments/profile_training.py --quick --out results/profile_quick  # the machine's speed today
```

While 6C runs, no training, benchmark or full suite from this checkout: a single short test file, niced, is the most
that may share the machine.

## What is running and what is done (2026-12-11)

- Completed: experiment 6B (learning-rate schedules), ten schedule cells, 12.43 h, finished 2026-12-11 22:40 after the
  disk suspension of 2026-12-09 (resumed 13:09 on 2026-12-11). Analysed under the frozen script, independently
  reviewed and written up: [analyses/EXP6B_RESULTS.md](analyses/EXP6B_RESULTS.md), F-079, EXP-6B, H-100 note, RQ-057
  and RQ-048 evidence lines. Inconclusive on the primary for both schedules (linear +2.6 wins, cosine +1.0); every
  schedule run met the criterion. By the registered rule `linear` is 6B's nominee for S*, decided once after 6C.
  Operations record [analyses/EXP6B_LOG.md](analyses/EXP6B_LOG.md); ledger `results/exp6b_lr_schedule.ledger.json`.
- Active: experiment 6C (the lesson-reset schedule), launched from
  `python experiments/orchestrate.py experiments/manifests/exp6c_lesson_reset.yaml` on 0.12.1; finished cells are
  skipped by the ledger, `--status` reports. Do not start training, a benchmark or the full suite from this
  checkout while it runs.
- Pending: the 0.13.0 branch (`dev-0.13.0`, 6bb75f8) has passed its heavy gates (suite 305 tests, goldens exact,
  pilot-control equivalence exact, no overhead); 7D's design freezes after 6C; then the 0.12.2 merge after its
  independent verification, the 6D statistics review and freeze, 6D on 0.12.2, 6E.
- The erratum agent is applying the chance-line erratum and the run-level regrades to FINDINGS.md and the
  docs/results pages; the knowledge-management agent (this revision) owns the registries and status pages. Neither
  touches the other's files. Other parallel agents have left untracked drafts, none reviewed or committed yet:
  `docs/results/ERRATUM_2026-12.md`, `analyses/EXP6A_FAIL_RULE.md`, `designs/EXP6D_STATS_REVIEW.md`,
  `designs/CHANCE_BENCHMARKS.md`, `designs/P2_P8_P3_SPEC.md`, `designs/OPPONENT_POOL_ARCHITECTURE.md`, plus edits
  to `CHANGELOG.md`, `README.md` and ten docs/results pages (`git status --short`). Each needs its independent
  review before it is committed; this page does not vouch for their content.

## The owner's approvals of 2026-12-11 (RESEARCH_DECISIONS.md, 2026-12-11)

1. 6D's pre-registered selection rule stands: k_mild (target_kl 0.0145) goes into the 2 x 2 on seeds 23 to 30
   provided the other registered conditions hold; selection for investigation is not evidence of efficacy; a
   statistics review precedes the freeze; the weak proviso is documented, not rewritten; stronger prospective
   screening rules are developed for experiment 7.
2. Nine exploratory questions registered as RQ-068 to RQ-076 (H-101 for the one directional phrase); retrospective
   investigation where practical; no frozen manifest changes.
3. Release plan: 6C on 0.12.1; then, with nothing running, an independent verification of the 0.12.2 candidate and
   the merge; 6D and 6E entirely on 0.12.2 with fresh controls; cross-version comparisons report observed wall
   clock, iterations, environment steps, games, source versions and a labelled standardised estimate; projections
   revised in [COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) 6.2 (about 113 h remain for 6B to 6E of the 273 h left after
   6A); savings are not authorisation for new campaigns.
4. The correction package (chance-line erratum, run-level regrades) is approved: applied by an independent agent,
   reviewed separately, committed, and **the reviewed package may be pushed to origin after the usual checks**. That
   is the only push authorised. Nothing else is: not the sixteen docs commits on their own account, not the 0.12.2
   release, not any later release without its own authorisation. Practical point for the lead: the package will sit
   on `main` ahead of the sixteen docs commits, so a push of `main` carries them too; confirm that reading with the
   owner, or push the package from a branch, before pushing.
5. TD-036 becomes a research-wide statistical audit by an independent methodology agent.
6. Chance benchmarks derived from configuration and propagated programmatically, with regression tests; no silent
   change to promotion rules.
7. P2, P8 and P3 built now on an isolated branch toward 0.13.0, with the owner's field lists.
8. Experiment 7D at up to four additional machine-hours, tracked separately, between 6C and 6D, once P2, P3 and P8
   are validated and the design is frozen and reviewed.
9. P1's architecture designed now; implementation after 6E.
10. **The 6A fail rule** (an arm fails when its entire interval lies below +5 wins) is accepted and **must be
    documented with its timing** (when the rule was fixed relative to the data) **and a sensitivity analysis**. This
    is owed on the 6A results page and in FINDINGS.md's F-078 row. An untracked draft exists,
    `analyses/EXP6A_FAIL_RULE.md`, written by a parallel agent and not yet reviewed or committed.
11. Engineering excellence continues: reprofile on 0.12.2, next bottlenecks, the overhead of P2 and P3.
12. No new campaigns beyond the existing authorisation. 13. Concise milestone reports.

## Resumption commands

- 6B (complete): `python3 experiments/orchestrate.py experiments/manifests/exp6b_lr_schedule.yaml`; finished cells
  are skipped by the ledger; `--status` reports. A cell that stopped mid-run resumes through
  `python experiments/run_comparison.py --resume results/<run folder>`.
- 6C (running): `python experiments/orchestrate.py experiments/manifests/exp6c_lesson_reset.yaml`; the manifest is
  committed and frozen by hash.
- Orphaned worker processes after a kill: `python experiments/cleanup_workers.py`; never `pkill` by name.
- A stopped shell launcher (the pre-0.12.1 scripts) resumes by rerunning it; every cell is behind a `saved` guard.

## Budget

- Experiment 6: plan A, 296 aggregate machine-hours; spent 35.40 h at 2026-12-11 22:40, 260.6 h remaining (pilot 0.64 h under the
  earlier two-hour cap, 6A 22.33 h, 6B 12.43 h); projections in COMPUTE_BUDGET.md 6.2. 7D: up to 4 h under
  its own authorisation, tracked apart. No paid compute.

## Next prioritised actions

1. Let 6C finish; stage analysis under its frozen plan, independent review, FINDINGS entry, registries (6B's
   cycle is done).
2. Record the S* decision (6B's nominee `linear` against 6C's best) in RESEARCH_DECISIONS.md before any S2 cell.
3. With nothing running: the independent verification of the 0.12.2 candidate, the merge, bump, tag; reprofile.
4. 7D (after P2, P3, P8 validation and a frozen, reviewed design), then 6D's statistics review and freeze, then 6D
   and 6E on 0.12.2.
5. In parallel and without touching the running checkout's code: the correction package (the erratum agent), the
   statistical audit, the chance-benchmark derivation, the 0.13.0 branch (P2, P8, P3), P1's architecture, and the
   6A fail-rule documentation with its sensitivity analysis.
6. The retrospective reads of RQ-068 to RQ-076 over 6A to 6C once 6C is complete, pre-stated before 6C is read.

## Unresolved for the owner

- Whether a push of `main` that carries the correction package may also carry the sixteen docs-only commits (see
  item 4 above).
- Which schedule 6D's second factor uses is settled by 6B and 6C's registered rules, not by the owner; the lead
  records the choice in RESEARCH_DECISIONS.md before any S2 cell.
