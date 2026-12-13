# Agent handoff

How to resume the research program from the repository alone. Read in this order: this page,
[RESEARCH_STATUS.md](RESEARCH_STATUS.md), [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md),
[RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md), the 2026-12-12 and 2026-12-11 entries of
[RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md), then the registries. Updated at every milestone; this revision is
2026-12-12 (evening, after 6C).

## Repository state

- Release 0.12.1 is the tag `v0.12.1` at `78b57dd`; `02d787b` is the chore commit after the tag that recorded the
  296 h authorisation. Local `main` and `origin/main` are both at `56e821c` (the local reflog records pushes of
  `main` after `02d787b`); every commit after `02d787b` is documentation, so `hunger_games/` and `experiments/` on
  `main` are identical to `02d787b`, the code 6A, 6B and 6C ran.
- Branch `merge-0.12.2` (worktree `/private/tmp/claude-501/hg-merge`, at `040483c` at this revision) carries the
  0.12.2 verification and merge now under way; the merged tree is then bumped, tagged and reprofiled. Not pushed.
- Branch `release-0.12.2` is at `a6afdb1` in the worktree `/private/tmp/claude-501/hg-release` (recreate with
  `git worktree add /private/tmp/claude-501/hg-release release-0.12.2`). Gates green (264 passed, 1 skipped; full
  goldens byte-identical); profiler before-and-after and the 300-iteration reproduction recorded in its
  `CHANGELOG.md` 0.12.2 Measured. Being merged (above); not tagged or pushed.
- Branch `dev-0.13.0` (worktree `/private/tmp/claude-501/hg-dev`, `557eae6`) carries P2, P8, P3 and 7D's frozen
  cross-tournament manifests; branch `proto-numba` (worktree `/private/tmp/claude-501/wt-numba`) is the isolated numba
  feasibility prototype. Recreate either with `git worktree add <path> <branch>`.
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

Nothing is running at this revision, so the gates may run. While 7D or a 6D cell runs, no training, benchmark or full
suite from this checkout: a single short test file, niced, is the most that may share the machine.

## What is running and what is done (2026-12-12)

- Completed: experiment 6B (learning-rate schedules), ten schedule cells, 12.43 h, finished 2026-12-11 22:40 after the
  disk suspension of 2026-12-09 (resumed 13:09 on 2026-12-11). Analysed under the frozen script, independently
  reviewed and written up: [analyses/EXP6B_RESULTS.md](analyses/EXP6B_RESULTS.md), F-079, EXP-6B, H-100 note, RQ-057
  and RQ-048 evidence lines. Inconclusive on the primary for both schedules (linear +2.6 wins, cosine +1.0); every
  schedule run met the criterion. By the registered rule `linear` is 6B's nominee for S*, decided once after 6C.
  Operations record [analyses/EXP6B_LOG.md](analyses/EXP6B_LOG.md); ledger `results/exp6b_lr_schedule.ledger.json`.
- Completed: experiment 6C (the lesson-reset schedule), ten treatment cells, 14.51 h, 2026-12-11 23:24 to
  2026-12-12 13:55, one launch, no failure, stall or retry. Analysed under the frozen script, independently reviewed
  (two fixes, verdicts unchanged) and written up: [analyses/EXP6C_RESULTS.md](analyses/EXP6C_RESULTS.md), F-080,
  EXP-6C, H-100 note, RQ-057 and RQ-048 evidence lines, OPEN_QUESTIONS.md "Raised by 6C". Inconclusive on the primary
  for both arms (decay 0.005 +3.2 wins, Holm p 0.41; decay 0.001 +1.4, Holm p 0.56); every run met the criterion,
  decay 0.005 about 1,070 iterations sooner on the restricted mean (exploratory). Operations record
  [analyses/EXP6C_LOG.md](analyses/EXP6C_LOG.md); ledger `results/exp6c_lesson_reset.ledger.json`.
- Recorded: S\* is `decay_fast` (11.4 mean solo wins against 6B's `linear` 10.8), A\* is `k_mild`; the 6D arms
  `d_control`, `d_kl`, `d_sched`, `d_both` at seeds 23 to 30, 32 cells on 0.12.2 (RESEARCH_DECISIONS.md 2026-12-12).
  7D's design and manifests are frozen by hash the same day.
- Active: the 0.12.2 verification and merge, with nothing running (owner's instruction, 2026-12-12 evening).
- Next: 7D on the idle machine after its pre-run check (`designs/EXP7D_PRERUN_CHECK.md`: power at the final 173
  distinct tier-1 champions and 11 anchors, dependence from shared training lineages, the confirmatory reading limited
  to the registered hypothesis; if the check fails, 7D does not launch and the finding goes to the owner); then 6D on
  0.12.2 under its frozen design; then 6E.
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
- 6C (complete): `python experiments/orchestrate.py experiments/manifests/exp6c_lesson_reset.yaml`; the manifest is
  committed and frozen by hash; every cell is in the ledger, so a rerun skips all ten; `--status` reports.
- 7D (next): played by `experiments/cross_tournament.py` from the `dev-0.13.0` branch against the frozen manifests in
  `experiments/cross_manifests/`, run from the main checkout's root, as the frozen design (designs/EXP7D_DESIGN.md)
  specifies; tier 2 only under rule A.
- 6D (after 7D): its manifest is written and frozen on 0.12.2 after the merge; the orchestrator resumes it the same
  way, finished cells skipped by the ledger.
- Orphaned worker processes after a kill: `python experiments/cleanup_workers.py`; never `pkill` by name.
- A stopped shell launcher (the pre-0.12.1 scripts) resumes by rerunning it; every cell is behind a `saved` guard.

## Budget

- Experiment 6: plan A, 296 aggregate machine-hours; spent 49.91 h at 2026-12-12 19:00, 246.1 h remaining (pilot
  0.64 h under the earlier two-hour cap, 6A 22.33 h, 6B 12.43 h, 6C 14.51 h); 6D and 6E project to about 78 h on
  0.12.2 (COMPUTE_BUDGET.md 6.4). 7D: up to 4 h under its own authorisation, tracked apart (about 3.1 h planned). The
  owner asked that the remaining compute be preserved until 6D, 6E and 7D are evaluated. No paid compute.

## Next prioritised actions

1. Done: 6C's stage analysis, independent review, F-080 and the registries; the S\* decision and the 6D arms
   recorded in RESEARCH_DECISIONS.md 2026-12-12; 7D frozen.
2. With nothing running: finish the independent verification of the 0.12.2 candidate, the merge, bump, tag;
   reprofile the merged tree.
3. 7D's pre-run check, then 7D on the idle machine under its 4 h.
4. 6D on 0.12.2 under its frozen design and statistics review (designs/EXP6D_STATS_REVIEW.md), then 6E.
5. In parallel and without touching the running checkout's code: the correction package (the erratum agent), the
   statistical audit, the chance-benchmark derivation, the 0.13.0 branch (P2, P8, P3), P1's architecture, and the
   6A fail-rule documentation with its sensitivity analysis.
6. The retrospective reads of RQ-068 to RQ-076 over 6A to 6C, now that 6C is complete.
7. Register the 6B and 6C curriculum-efficiency results as motivation for a future experiment with learning
   efficiency as a primary outcome (owner, 2026-12-12 evening); the numba feasibility study on `proto-numba`, its
   end-to-end benchmark only in a gap with nothing else on the machine.

## Unresolved for the owner

- The H-100 status field still reads `untested` although both halves are now screened; the 6B and 6C pages propose
  splitting it (section 6.1 of each), and the status each half takes is the owner's or the lead's call.
- The pushes of `main` after `02d787b` (reflog) should each be matched to the authorisation in RESEARCH_DECISIONS.md;
  this page does not vouch for that.
- 6D's second factor is settled by the registered rule (S\* `decay_fast`, recorded 2026-12-12); nothing is owed by
  the owner there.
