# Research status

The current state of the program in one page, for the owner and for whoever resumes it. Rewritten at every
milestone; the history of changes is in git. For how to resume, see [AGENT_HANDOFF.md](AGENT_HANDOFF.md).

**As of 2026-12-11 night: release 0.12.1 on `origin/main` (02d787b); local `main` with docs-only commits; 6A complete
(screening null, F-078); 6B complete (screening null on the primary, inconclusive for both schedules, F-079); 6C
launching next on 0.12.1; the owner's approvals of 2026-12-11 recorded and applied to the registries.**

## Done

- Experiments 1 to 5b written up in five papers and 30 results pages (docs/results/README.md); every claim row in
  the README names its evidence; experiment 5 and 5b pages were cross-checked against their CSVs.
- The 0.10 rules (one learner per game, promotions and the criterion tested against luck and confirmed on fresh
  games), the 0.11 rules (alpha spending, rotating validation seeds, the 0.03 margin), and the 0.12.0 speed
  baseline (3.13x at 16 games and 6 workers, 2.10x at 64 games and 6 workers, 1.62x at 128 games and one worker;
  every outcome bit-identical to 0.11.1 by the golden baseline).
- The research charter, decisions log, roadmap, status and handoff pages (this folder).
- 0.12.1: stall detection and parent-death handling in the worker pool, atomic run artefacts with a `--resume` and a
  run-folder health check, the golden baseline widened to 149 games and twelve trainer records, and the
  experiment-manifest orchestrator.
- Experiment 6A (target-KL), eleven cells, 22.33 h, no failure, stall or retry; analysed, independently reviewed,
  F-078 (analyses/EXP6A_RESULTS.md).
- Experiment 6B (learning-rate schedules), ten schedule cells, 12.43 h, no failure, stall or retry; analysed under the
  frozen script, independently reviewed, F-079 (analyses/EXP6B_RESULTS.md).
- The owner's approvals of 2026-12-11 applied to the registries: RQ-068 to RQ-076 and H-101; COMPUTE_BUDGET.md 6.2;
  the 0.12.2 ledger row and performance history; the roadmap; OPEN_QUESTIONS.md; this page and the handoff.

## Learned, with confidence

- A criterion pass under the 0.10 rules certifies "beats luck by the margin", not mastery: four passes in 118
  learners, worth 6 to 12 of 75 in the tournament (supported, two experiments).
- The frontier's one-seed results mostly did not replicate at four seeds; health-potential shaping is robustly bad
  (0 of 600); the beat-1 gate is the patience, not the bar (one seed); the legality mask's one-seed gap was not
  confirmed at four seeds (same direction, 26 against 16 of 300, p 0.149: absence of evidence, not a reversal).
- The 0.12.x code reproduces the archived 0.11.1 control row for row through the full runner (the pilot's check 2),
  so the experiment-5b cells can serve as experiment 6's control seeds; the PPO levers all work end to end (F-077).
- Luck is small on the ladder: 8.0 lucky batches expected in 362 passed (2.2 per hundred, above the paper's
  pre-stated one per hundred, so H2 as stated failed); the retention panel shows learners at the level of the early
  bars rather than losing skill.
- Neither target-KL level helped cold PPO at five seeds (supported as a screening null): k_strong fails (-2.8 wins
  of 75, 95 percent interval -8.5 to +2.9, Holm p 0.58) and k_mild is inconclusive (+1.8, -2.9 to +6.5, Holm p 0.58);
  the strong level stalled the ladder, forced through hunt 1 passive and beat 1 in four of five runs where the
  controls were forced through neither in four of five (F-078, analyses/EXP6A_RESULTS.md). The fail rule used (an
  arm fails when its entire interval lies below +5 wins) is accepted by the owner and still owes its documentation
  with timing and a sensitivity analysis (RESEARCH_DECISIONS.md 2026-12-11, item 10).
- Whole-budget learning-rate decay did not separate from the constant rate on solo wins at five seeds (supported as a
  screening null; exploratory ladder secondary favours both schedules): linear +2.6 wins of 75 (95 percent interval
  -1.75 to +6.95, Holm p 0.371) and cosine +1.0 (-4.2 to +6.2, Holm p 0.669), both inconclusive; every one of the ten
  schedule runs met the win criterion against 2 of 5 controls, about 840 iterations sooner on the restricted mean
  (linear -847, cosine -835), a lead carried by the controls' censoring and not a confirmed lever. Confidence: moderate
  that the schedules do not hurt the ladder, low on the size of any competence gain (five seeds detect about 7 wins)
  (F-079, analyses/EXP6B_RESULTS.md).

## Uncertain

- Whether cold PPO at 64 games per update is the project's best cold setting: 37 of 300 at four seeds, two criterion
  passes, six-copy teams at 0.25, which is the code's chance line (the documented 0.207 is wrong; the erratum is
  approved and being applied by an independent agent); the p 0.0011 against the imitation control sits at the
  experiment-wide correction line, pools games as independent (TD-036, now a research-wide audit), and the control
  was measured under the 0.10 rules with no 16-game cell at the same seeds (TD-039); RQ-013 is inconclusive and
  RQ-048 preliminary.
- Whether any learner can beat the imitation control by a margin that survives correction (none has).
- What the 64-game champions' different behaviour (near the field, rarely attacking) means for a cross-tournament;
  7D is authorised to find out, at up to 4 h.
- One unexplained stall of a profiler cell under background load (no recurrence since); 0.12.1 added detection and
  diagnostics, and 0.12.2 adds the progress watchdog.
- Whether the 1.25x of the 0.12.2 candidate holds over a whole run: measured on one full-field 64-game iteration
  only (ENGINEERING_HEALTH.md 11); the standardised estimates in COMPUTE_BUDGET.md 6.2 carry that caveat.

## Running

- Experiment 6C (the lesson-reset schedule), ten cells, frozen manifest `exp6c_lesson_reset.yaml`, 0.12.1 code from
  this checkout, launching now. 6B is complete (2026-12-11 22:40; ten schedule cells, 12.43 h; by the registered rule
  `linear`, mean 10.8 solo wins, is 6B's nominee for S* against 6C's best; the decision is made once after 6C).
- The correction package (chance-line erratum, run-level regrades) is being applied by an independent agent to
  FINDINGS.md and the docs/results pages, for separate review.
- Branch `dev-0.13.0` (worktree /private/tmp/claude-501/hg-dev, 6bb75f8, off the 0.12.2 candidate) carries the
  experiment-7 prerequisites P2 (outcome tables), P8 (seed bank) and P3 (cross-tournament with provenance, manifest
  schema 2), each built in a reviewed lane and integrated. The heavy gates passed in the gap after 6B: suite 305
  tests, goldens exact, the pilot-control equivalence run exact, no measurable overhead. The 7D design
  (designs/EXP7D_DESIGN.md) is reviewed and freezes after 6C.
- Release 0.12.2 candidate on branch `release-0.12.2` at a6afdb1 (worktree /private/tmp/claude-501/hg-release):
  gates green, goldens byte-identical, profiler 1.31x at 16 games and 1.25x at 64 (one workload), the 300-iteration
  reproduction of batch64_s16 exact. Not merged, tagged or pushed; waits for 6C to finish.

## Release plan (approved 2026-12-11, RESEARCH_DECISIONS.md item 3)

6C runs on 0.12.1 under its frozen manifest. Then, with nothing running, the candidate is verified independently and
merged, bumped and tagged; the merged tree is reprofiled (item 11). 6D and 6E run entirely on 0.12.2 with their
fresh controls at seeds 23 to 30. Cross-version comparisons report observed wall clock, iterations, environment
steps, games, source versions, and a labelled standardised estimate; the performance registry records the 1.25x at
its workload (designs/MAINT_0122_PLAN.md 7; ENGINEERING_HEALTH.md 11). P2, P8 and P3 are built on an isolated
branch toward 0.13.0 and never enter a running stage's code (item 7).

## Push authorisation

The reviewed correction package may be pushed to origin after the usual checks (item 4). Nothing else is authorised
for push: not the docs commits on their own, not 0.12.2, not any later release. The package will sit on `main` ahead
of sixteen docs-only commits, so the lead confirms with the owner whether a push of `main` is within the
authorisation or pushes the package from a branch.

## Next

1. 6C to completion; stage analysis, independent review, FINDINGS entry (6B is done).
2. The 0.12.2 merge between 6C and 6D, after its independent verification; 7D in the same window under its 4 h, its
   design freezing after 6C; then the 6D statistics review and freeze, 6D on 0.12.2, 6E.
3. In parallel, off the running checkout's code: the correction package, the statistical audit (item 5), the
   chance-benchmark derivation with regression tests (item 6), the 0.13.0 branch (item 7), P1's architecture (item
   9), the 6A fail-rule documentation (item 10), and the retrospective reads of RQ-068 to RQ-076 once 6C is read.

## Compute

- Authorised: plan A, 296 aggregate machine-hours for experiment 6 (2026-12-07); 7D at up to 4 h apart (2026-12-11).
  Spent against the 296 h at 2026-12-11 22:40: 35.40 h (pilot 0.64 h under the earlier two-hour cap, 6A 22.33 h,
  6B 12.43 h); 260.6 h remaining. Projection for 6B to 6E was about 113 h of the 273 h that remained after 6A (6B
  about 16, now measured at 12.43; 6C about 19 on 0.12.1; 6D about 52 and 6E about 26 as standardised estimates on
  0.12.2);
  COMPUTE_BUDGET.md 6.2. Savings are not authorisation for new campaigns (items 3 and 12).
- Machine: Apple M1, 8 cores, 16 GB; 79 GB of disk free after the 2026-12-11 restart (results/ about 8.7 GB).

## Blockers and decisions for the owner

- No blocker: the disk suspension of 2026-12-09 cleared on 2026-12-11 and 6B finished.
- Open: whether a push of `main` carrying the correction package may carry the docs-only commits with it (above).
- Owed by the lead, not the owner: the 6A fail-rule documentation with timing and sensitivity analysis (item 10);
  the 6D statistics review before the freeze (item 1); concise milestone reports (item 13). Untracked drafts for
  the first two and for items 4, 6, 7 and 9 exist in the working tree (`analyses/EXP6A_FAIL_RULE.md`,
  `designs/EXP6D_STATS_REVIEW.md`, `docs/results/ERRATUM_2026-12.md`, `designs/CHANCE_BENCHMARKS.md`,
  `designs/P2_P8_P3_SPEC.md`, `designs/OPPONENT_POOL_ARCHITECTURE.md`), written by parallel agents and not yet
  reviewed or committed; they are listed here as work in progress, not as done.
