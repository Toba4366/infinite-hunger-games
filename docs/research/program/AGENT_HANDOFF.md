# Agent handoff

How to resume the research program from the repository alone. Read in this order: this page,
[RESEARCH_STATUS.md](RESEARCH_STATUS.md), [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md),
[RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md), then the registries. Updated at every milestone.

## Repository state

- Branch `main` and `origin/main` are both at `02d787b` (release 0.12.1, tag `v0.12.1`, the program folder, the
  experiment-6 manifests), pushed 2026-12-07 with the owner's authorisation. Later releases need their own
  authorisation before any push.
- The folder name contains spaces; the commit gate needs the symlink path `/private/tmp/claude-501/hg-repo`
  (`.claude/rules/git-workflow.md`). The security-review marker is set in its own command before each commit.
- `results/` (git-ignored) holds every finished run; `docs/results/` holds the published copies. Never modify,
  restart or delete a finished run; `experiments/check_runs.py --legacy results` (from 0.12.1) lists them.
- A read-only checkout of the pre-0.12.0 baseline (commit c640ef0) lives at `/private/tmp/claude-501/hg-baseline`
  for benchmark comparisons; recreate it with `git worktree add /private/tmp/claude-501/hg-baseline c640ef0`.

## Gates to run before anything else

```
ruff format --check . && ruff check .
MPLBACKEND=Agg python -m pytest tests -q                      # the suite, about two and a half minutes
HG_GOLDEN_FULL=1 MPLBACKEND=Agg python -m pytest tests/test_golden.py -q   # the exactness gate
python experiments/profile_training.py --quick --out results/profile_quick  # the machine's speed today
```

## Completed, active, pending (2026-12-08)

- Completed: experiments 1 to 5b and their write-ups; releases 0.7.0 to 0.12.0; the charter, decisions, roadmap,
  status; experiment 6A (target-KL), complete 2026-12-08 21:51 and written up (F-078, analyses/EXP6A_RESULTS.md):
  eleven cells, 22.33 h, no failure, stall or retry; k_strong fails, k_mild inconclusive.
- Active: the parallel tracks F, B, C, D, E are writing their first outputs under designs/ and analyses/ (see
  RESEARCH_STATUS.md).
- Branch `release-0.12.2` (9953a1e) holds the 0.12.2 candidate in the worktree `/private/tmp/claude-501/hg-release`
  (recreate with `git worktree add /private/tmp/claude-501/hg-release release-0.12.2`); its gates all passed (264
  passed, full goldens byte-identical). Not merged, tagged or pushed. Whether to run a stage on it, starting with
  6B, is the owner's decision (the lead presents the equivalence evidence first).
- Pending: 6B (learning-rate schedules). Resume it with
  `python experiments/orchestrate.py experiments/manifests/exp6b_lr_schedule.yaml` (the lead launches it); the
  manifest is committed and frozen by hash. Then 6C; then 6D and 6E designs on seeds 23 to 30 (6D's selection rule
  names k_mild as A* on 6A's numbers, EXP6A_RESULTS.md section 6.3, an owner decision for RESEARCH_DECISIONS.md);
  the 0.12.2 maintenance decision; experiment 7's design and prerequisites.

## Resumption commands

- A stopped launcher resumes by rerunning it; every cell is behind a `saved` guard
  (`experiments/run_experiment5b.sh`); from 0.12.1 a manifest resumes with
  `python experiments/orchestrate.py experiments/manifests/<name>.yaml` and reports with `--status`. 6B's command is
  `python experiments/orchestrate.py experiments/manifests/exp6b_lr_schedule.yaml`.
- A killed comparison run resumes with `python experiments/run_comparison.py --resume results/<run folder>`
  (0.12.1).
- Orphaned worker processes after a kill: `python experiments/cleanup_workers.py` (0.12.1); never `pkill` by name.

## Budget

- Experiment 6: plan A approved, 296 aggregate machine-hours ([COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) section 6); no paid
  compute; stage ledgers under results/ hold the running total.

## Next prioritised actions

1. 6A's stage analysis, independent review, FINDINGS.md and the registries are done (F-078). Launch 6B with
   `python experiments/orchestrate.py experiments/manifests/exp6b_lr_schedule.yaml` (the lead's call); finished
   cells are skipped by the ledger, a cell that stopped mid-run resumes through `run_comparison.py --resume`. A
   suspended cell is an operational event, not a scientific outcome.
2. After 6B: then 6C, each through its manifest; then 6D and 6E on the fresh seeds S2 with the arms named in
   RESEARCH_DECISIONS.md before any S2 run (6D's selection rule names k_mild as A* on 6A's numbers; the owner
   decides whether to apply it as written before that run). Record machine-hours per stage in COMPUTE_BUDGET.md
   section 6 against the 296 h.
3. Keep the engineering-excellence cycle: ENGINEERING_HEALTH.md's five priorities (mid-variant checkpointing, the
   rest of TD-045, the stall watch, the `noqa` lint configuration, migrating the shell launchers to manifests).

## Unresolved decisions for the owner

- Whether later releases may be pushed without a report (the charter says no).
- Whether 0.12.2, if built, may be used for the unstarted cells of 6B onward (the lead will present the
  equivalence evidence first).
