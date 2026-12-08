# Agent handoff

How to resume the research program from the repository alone. Read in this order: this page,
[RESEARCH_STATUS.md](RESEARCH_STATUS.md), [RESEARCH_CHARTER.md](RESEARCH_CHARTER.md),
[RESEARCH_ROADMAP.md](RESEARCH_ROADMAP.md), then the registries. Updated at every milestone.

## Repository state

- Branch `main`: release 0.12.1 at commit `78b57dd` (tag `v0.12.1`) and the program folder at `1eb2701`, both local;
  origin is at 0.12.0 (`15deb68`). The owner reviews before any push.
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
- Active: nothing running. The experiment-6 pilot is complete and synthesised (F-077, design section 5.1).
- Pending: the pilot's synthesis; the owner's approval of COMPUTE_BUDGET.md (plan A 75 runs, about 312 h; plan B 60
  runs, about 242 h); experiment 6 proper through confirmatory manifests; experiment 7.

## Resumption commands

- A stopped launcher resumes by rerunning it; every cell is behind a `saved` guard
  (`experiments/run_experiment5b.sh`); from 0.12.1 a manifest resumes with
  `python experiments/orchestrate.py experiments/manifests/<name>.yaml` and reports with `--status`.
- A killed comparison run resumes with `python experiments/run_comparison.py --resume results/<run folder>`
  (0.12.1).
- Orphaned worker processes after a kill: `python experiments/cleanup_workers.py` (0.12.1); never `pkill` by name.

## Budget

- Two aggregate machine-hours for new pilot experiments, no paid compute, until the owner approves the
  experiment-6 plan in [COMPUTE_BUDGET.md](COMPUTE_BUDGET.md). Spent: 0.64 h; remaining 1.36 h.

## Next prioritised actions

1. Present COMPUTE_BUDGET.md (plan A against plan B) to the owner with the pilot's outcome; do not launch 6A to 6E
   before approval.
2. On approval, write the 6A, 6B and 6C manifests (status confirmatory for the primary outcome, seeds S1), run them
   through the orchestrator one at a time, synthesise after each, then 6D and 6E on the fresh seeds S2 with the
   arms named in RESEARCH_DECISIONS.md before any S2 run.
3. Keep the engineering-excellence cycle: ENGINEERING_HEALTH.md's five priorities (mid-variant checkpointing, the
   rest of TD-045, the stall watch, the `noqa` lint configuration, migrating the shell launchers to manifests).

## Unresolved decisions for the owner

- Approval of the experiment-6 resource plan and sample sizes.
- Whether later releases may be pushed without a report (the charter says no).
