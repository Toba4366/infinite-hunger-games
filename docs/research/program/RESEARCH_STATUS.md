# Research status

The current state of the program in one page, for the owner and for whoever resumes it. Rewritten at every
milestone; the history of changes is in git. For how to resume, see [AGENT_HANDOFF.md](AGENT_HANDOFF.md).

**As of 2026-12-08 night: release 0.12.1 (commit 78b57dd, tag v0.12.1, local and unpushed); the experiment-6 pilot and 6A both complete; plan A approved (296 h) and experiment 6B next.**

## Done

- Experiments 1 to 5b written up in five papers and 30 results pages (docs/results/README.md); every claim row in
  the README names its evidence; experiment 5 and 5b pages were cross-checked against their CSVs.
- The 0.10 rules (one learner per game, promotions and the criterion tested against luck and confirmed on fresh
  games), the 0.11 rules (alpha spending, rotating validation seeds, the 0.03 margin), and the 0.12.0 speed
  baseline (3.13x at 16 games and 6 workers, 2.10x at 64 games and 6 workers, 1.62x at 128 games and one worker; every outcome bit-identical to 0.11.1 by the golden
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
- Neither target-KL level helped cold PPO at five seeds (supported as a screening null): k_strong fails (-2.8 wins
  of 75, 95 percent interval -8.5 to +2.9, Holm p 0.58) and k_mild is inconclusive (+1.8, -2.9 to +6.5, Holm p 0.58);
  the strong level stalled the ladder, forced through hunt 1 passive and beat 1 in four of five runs where the
  controls were forced through neither in four of five (F-078, analyses/EXP6A_RESULTS.md).

## Uncertain

- Whether cold PPO at 64 games per update is the project's best cold setting: 37 of 300 at four seeds, two criterion
  passes, six-copy teams at 0.25 against the documented 0.207 line (designs/EXP7_DESIGN.md 2.1 finds the roster
  held at 24, so 0.25 is chance; erratum pending); but the p 0.0011 against the imitation control sits at the
  experiment-wide correction line, pools games as independent (TD-036), and the control was measured under the
  0.10 rules with no 16-game cell at the same seeds (TD-039); RQ-013 is inconclusive and RQ-048 preliminary.
- Whether any learner can beat the imitation control by a margin that survives correction (none has).
- What the 64-game champions' different behaviour (near the field, rarely attacking) means for a cross-tournament.
- One unexplained stall of a profiler cell under background load (22 clean repetitions since); 0.12.1 adds
  detection and diagnostics.

## Running

- Experiment 6A (target-KL) complete 2026-12-08 21:51: 11 of 11 cells, 22.33 h against the 49.5 h estimate, no
  failure, stall or retry (EXP6A_LOG.md). The control-reuse conditions (designs/EXP6_CONTROL_REUSE.md) are
  discharged, including the tournament replay (condition 2, four of four exact). Verdict: k_strong fails, k_mild
  inconclusive (F-078, analyses/EXP6A_RESULTS.md). Experiment 6B (learning-rate schedules) is next, under its frozen
  manifest.
- Release 0.12.2 candidate committed on branch `release-0.12.2` (9953a1e, worktree /private/tmp/claude-501/hg-release,
  2026-12-08 03:50) after three reviewed lanes, an integration review, a verifier pass and a security and quality
  review; gates green (264 passed, full goldens byte-identical). Not merged, tagged or pushed: main stays at 5989356
  while 6A runs from it. Owed before release: the profiler before-and-after at a quiet moment, the 300-iteration
  reproduction of batch64_s16 on the new tree, the version bump and tag, the owner's decision on 6B's version.
- Parallel tracks, launched 23:35 (done 01:00, reviewed, committed 5989356): F control-reuse validation; B engineering-excellence plan for 0.12.2
  (designs/MAINT_0122_PLAN.md); C experiment-7 design (designs/EXP7_DESIGN.md, designs/PREREQUISITE_GRAPH.md);
  D retrospective analyses (analyses/RETRO_LEARNING_DYNAMICS.md, analyses/RETRO_BEHAVIOUR.md); E literature
  addendum and theory notes. Each output gets an independent review before it is committed.

## Next

1. 6A's stage analysis, independent review and FINDINGS update are done (F-078). Next: 6B, then 6C, each under its
   frozen manifest; then 6D and 6E on seeds 23 to 30 with the arms named in RESEARCH_DECISIONS.md before any run.
   6D's selection rule (designs/EXP6_DE_PLAN.md section 1) names k_mild as A* on the registered point-estimate rule
   (10.0 against the control's 8.2), even though its verdict is inconclusive; whether to apply the rule as written
   or treat 6A as null is the owner's decision, to be recorded in RESEARCH_DECISIONS.md by the lead before any S2
   cell (EXP6A_RESULTS.md section 6.3).
2. Review and commit the parallel tracks' outputs; decide 0.12.2 from the engineering plan (new code only for
   unstarted cells, after golden and reproduction evidence).
3. Experiment 7 (copy counts, self-play, opponent pools, cross-tournament) on the 0.13/0.14 infrastructure.

## Compute

- Authorised: plan A, 296 aggregate machine-hours for experiment 6 (2026-12-07); the pilot's 0.64 h sat under the
  earlier two-hour pilot cap. Spent against the 296 h at 2026-12-08 21:51: 22.97 h (pilot 0.64 h plus 6A's 22.33 h,
  45 percent of 6A's own 49.5 h estimate); 273.0 h remain. See COMPUTE_BUDGET.md section 6.1 and the stage ledgers.
- Machine: Apple M1, 8 cores, 16 GB; about 11 GB of disk free (results/ holds 163 run folders).

## Blockers and decisions for the owner

- **Blocker (2026-12-09 04:48).** 6B is suspended with four cosine cells pending: the results disk has 3 GB free
  (a staged macOS update holds 12.7 GB, the browser cache 6.3 GB, and Docker Desktop's VM disk, 9.4 GB and growing under another project's session, is the live consumer; this project's data did not grow) and the frozen
  manifest's 5 GB guard refuses the next cell. Free space (install the update or clear the cache), then the lead
  reruns `python3 experiments/orchestrate.py experiments/manifests/exp6b_lr_schedule.yaml`; a disk monitor resumes
  it when 6 GB are free.
- Decisions pending: the 6D selection rule (k_mild is A* by the registered rule); whether 6C onward runs on 0.12.2;
  the population-tournament chance-line erratum and the run-level regrades; experiment 7's first prerequisites.
