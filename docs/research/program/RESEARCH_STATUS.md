# Research status

The current state of the program in one page, for the owner and for whoever resumes it. Rewritten at every
milestone; the history of changes is in git. For how to resume, see [AGENT_HANDOFF.md](AGENT_HANDOFF.md).

**As of 2026-12-07 night: release 0.12.1 (commit 78b57dd, tag v0.12.1, local and unpushed); the experiment-6 pilot complete; experiment 6 awaits the owner's budget approval.**

## Done

- Experiments 1 to 5b written up in five papers and 30 results pages (docs/results/README.md); every claim row in
  the README names its evidence; experiment 5 and 5b pages were cross-checked against their CSVs.
- The 0.10 rules (one learner per game, promotions and the criterion tested against luck and confirmed on fresh
  games), the 0.11 rules (alpha spending, rotating validation seeds, the 0.03 margin), and the 0.12.0 speed
  baseline (3.1× at 16 games and 6 workers, 2.1× at 64 games; every outcome bit-identical to 0.11.1 by the golden
  baseline).
- The research charter, decisions log, roadmap, status and handoff pages (this folder).
- 0.12.1: stall detection and parent-death handling in the worker pool, atomic run artefacts with a
  `--resume` and a run-folder health check, the golden baseline widened to 149 games and twelve trainer
  records, and the experiment-manifest orchestrator.

## Learned, with confidence

- A criterion pass under the 0.10 rules certifies "beats luck by the margin", not mastery: four passes in 118
  learners, worth 6 to 12 of 75 in the tournament (supported, two experiments).
- The frontier's one-seed results mostly did not replicate at four seeds; health-potential shaping is robustly bad
  (0 of 600); the beat-1 gate is the patience, not the bar (one seed); the legality mask's one-seed gap was not
  confirmed at four seeds (same direction, 26 against 16 of 300, p 0.149: absence of evidence, not a reversal).
- The 0.12.x code reproduces the archived 0.11.1 control row for row through the full runner (the pilot's check 2), so the
  experiment-5b cells can serve as experiment 6's control seeds; the PPO levers all work end to end (F-077).
- Luck is small on the ladder: 8.0 lucky batches expected in 362 passed (2.2 per hundred, above the paper's
  pre-stated one per hundred, so H2 as stated failed); the retention panel shows learners at the level of the early
  bars rather than losing skill.

## Uncertain

- Whether cold PPO at 64 games per update is the project's best cold setting: 37 of 300 at four seeds, two criterion
  passes, six-copy teams at 0.25 against the 0.207 line; but the p 0.0011 against the imitation control sits at the
  experiment-wide correction line, pools games as independent (TD-036), and the control was measured under the
  0.10 rules with no 16-game cell at the same seeds (TD-039); RQ-013 is inconclusive and RQ-048 preliminary.
- Whether any learner can beat the imitation control by a margin that survives correction (none has).
- What the 64-game champions' different behaviour (near the field, rarely attacking) means for a cross-tournament.
- One unexplained stall of a profiler cell under background load (22 clean repetitions since); 0.12.1 adds
  detection and diagnostics.

## Running

- Nothing. The experiment-6 pilot finished at 21:46 (four of four cells, 0.64 machine-hours, all five checks passed; F-077).

## Next

1. Integrate and release 0.12.1 (engineering-excellence checkpoint included), then the two-machine-hour
   experiment-6 pilot.
2. Present the experiment-6 resource plan for approval; on approval, run 6A to 6E through the orchestrator at the
   designed sample size.
3. Experiment 7 (copy counts, self-play, opponent pools, cross-tournament) on the 0.13/0.14 infrastructure.

## Compute

- Authorised: plan A, 296 aggregate machine-hours for experiment 6 (2026-12-07); the pilot's 0.64 h sat under the earlier two-hour pilot cap. Spent against the 296 h: see COMPUTE_BUDGET.md section 6 and the stage ledgers.
- Machine: Apple M1, 8 cores, 16 GB; about 13 GB of disk free (results/ holds 163 run folders).

## Blockers and decisions for the owner

- The experiment-6 resource plan, once written and reviewed, needs approval before the matrix launches.
- None else.
