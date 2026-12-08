# Agent handoff

How to resume the research program from the repository alone. Read in this order: this page,
[RESEARCH_STATUS.md](RESEARCH_STATUS.md), [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md),
[RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md), then the registries. Updated at every milestone.

## Repository state

- Branch `main`, release 0.12.0 at commit `15deb68`, pushed with tags `v0.11.0`, `v0.11.1`, `exp5b-margin`,
  `v0.12.0`. Work for 0.12.1 and the program files is uncommitted until its gates pass.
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

## Completed, active, pending (2026-12-07)

- Completed: experiments 1 to 5b and their write-ups; releases 0.7.0 to 0.12.0; the charter, decisions, roadmap,
  status.
- Active: the 0.12.1 reliability build (four reviewed lanes: pool reliability, atomic artefacts and resume, golden
  expansion, orchestrator); the research audit (history, registries, critique, literature, experiment-6 design).
- Pending: integration and release of 0.12.1; the experiment-6 pilot (two machine-hours, four arms); the
  experiment-6 resource plan for the owner; experiment 6 proper; experiment 7.

## Resumption commands

- A stopped launcher resumes by rerunning it; every cell is behind a `saved` guard
  (`experiments/run_experiment5b.sh`); from 0.12.1 a manifest resumes with
  `python experiments/orchestrate.py experiments/manifests/<name>.yaml` and reports with `--status`.
- A killed comparison run resumes with `python experiments/run_comparison.py --resume results/<run folder>`
  (0.12.1).
- Orphaned worker processes after a kill: `python experiments/cleanup_workers.py` (0.12.1); never `pkill` by name.

## Budget

- Two aggregate machine-hours for new pilot experiments, no paid compute, until the owner approves the
  experiment-6 plan in [COMPUTE_BUDGET.md](COMPUTE_BUDGET.md). Spent since the mandate: 0 h.

## Next prioritised actions

1. Finish the 0.12.1 lanes, integrate (S-type lane first), run the gates, release locally, update the debt
   registry's dispositions.
2. Apply the critic's findings to the registries; commit the program folder with an index row in `docs/README.md`.
3. Run the experiment-6 pilot manifest; record its variance in the design; present the resource plan.
4. On approval, run 6A to 6E; synthesise after each stage; revise the roadmap.

## Unresolved decisions for the owner

- Approval of the experiment-6 resource plan and sample sizes.
- Whether later releases may be pushed without a report (the charter says no).
