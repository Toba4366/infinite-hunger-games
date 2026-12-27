# Research status

The current state of the program in one page, for the owner and for whoever resumes it. Rewritten at every
milestone; the history of changes is in git. For how to resume, see [AGENT_HANDOFF.md](AGENT_HANDOFF.md).

**As of 2026-12-25: 6F stage 1 is complete (32 of 32 runs, 2026-12-21 to 2026-12-24, 64.11 h active and 64.74 h
elapsed, no failure) and is recorded as F-083 (analyses/EXP6F_RESULTS.md). 128 games per update used about 33 percent
more learner interactions to the win criterion than 64 (restricted geometric-mean ratio 1.327, 1.157 to 1.523, Holm p
0.0027): harm is established, harm beyond the 25 percent threshold is not. Solo wins (+2.625 of 75, Holm p 0.080),
iterations and hours are inconclusive. The batch-by-schedule interaction on interactions is non-zero (Holm p 0.031),
size unresolved and partly mechanical. 64 games stays the default and S64 the preferred configuration. Across 6D and
6F, 32 of 32 schedule runs met the criterion against 10 of 32 without (descriptive, not pooled). Stage 2 (S128g) is
designed and awaits approval; nothing is running or authorised. The owner's instruction of 2026-12-25
(RESEARCH_DECISIONS.md) opened a curriculum-aware optimisation programme, drafted in designs/CURRICULUM_OPT_ROADMAP.md
(RQ-079 to RQ-081 expanded, RQ-084 to RQ-089 and H-104 to H-115 registered as proposals).**

Earlier headline, kept for the record:

**As of 2026-12-21: 6D complete on 0.12.2 (32 of 32 cells, 41.46 h; F-082): the lesson schedule reached the
criterion 1,455 iterations sooner (category 1) and added 4.81 solo wins (category 4b, inconclusive on size);
target-KL alone did not help. No arm is confirmed by rule 3.4; on 2026-12-21 the owner approved experiment 6F, stage 1 (games per update 64 and 128 crossed with the constant rate and the lesson schedule, 32 runs on the fresh seeds S4 = 39 to 46), which supersedes the standalone 6E; it was frozen on 2026-12-21 (designs/EXP6F_DESIGN.md; RESEARCH_DECISIONS.md, the freeze) and launches from the commit that carries the freeze. 6A to 6C and 7D
complete (F-078 to F-081). 0.12.2 merged into `main` (tag `v0.12.2` local, not pushed).**

## As of 2026-12-27

This section is newer than the 2026-12-25 paragraph above and the sections below; where they disagree, this one is
current. History is kept below it.

**Merged in main.**
- Instrumentation (commit d691004): optional per-update training diagnostics behind `RLConfig.instrument`, off by
  default (designs/INSTRUMENTATION_PLAN.md). Behaviour-neutral by test; the default run folder is unchanged.
- Thermal gate (commit 77898c4): the orchestrator waits a 210 s cooldown between cells and reads the macOS thermal
  state before each launch. A critical reading during a cell is only flagged, not acted on, because no validated
  mid-run checkpoint exists (TD-080).
- Orthogonal initialiser fix (commit 07ac5d8): wide layers no longer start with zero-weight hidden units. No recorded
  run or manifest used that initialiser, so no result changes (TD-084, resolved).
- Planning documents (commit 77dc8f1): the deadline-driven charter, the completion matrix, the 6G mechanism design
  (designs/EXP6G_MECHANISM_DESIGN.md) and the simulator v2 specification. None of it launched anything.

**Experiments.** 6F stage 2 is complete: 12 of 12 runs, 16.97 machine-hours, results accepted by the owner on
2026-12-26 (F-084a, F-084b; analyses/EXP6F_STAGE2_RESULTS.md). The 2026-12-25 text that calls stage 2 designed and not
authorised is out of date. Doubling the lesson decay at 128 games changed nothing detectable against S128 and did not
close the gap to 64 games. A fresh-seed confirmation of S128g against S128 is deferred by the owner and registered as
EXP-6F-S2-REP (about 21 h for 8 fresh seeds of both arms, not designed; a possible replication). ~~EXP-6G is registered as designed, awaiting the owner's
approval of two default-off code options. Nothing is running.~~ (Superseded 2026-12-27.) EXP-6G: the code options were
approved and their code is merged (12df17a); gates 3 to 6 are under way; stage 1 has not launched.

**Registries.** Reconciled on 2026-12-27 against the audit of 2026-12-26 (designs/matrix/rq_evidence_audit.md): the
parent EXP-6F entry now shows stage 2 complete; F-084a and F-084b are linked to RQ-078 and RQ-082 and F-077 to the
questions its page names; missing hypothesis links were added; OPEN_QUESTIONS.md now covers RQ-001 to RQ-089; five
technical-debt items were registered (TD-080 to TD-084). The audit's proposed status changes and dispositions were
not applied: each is recorded as a dated note, "proposed, owner to confirm".

**Next.**
1. The owner's decisions on the 6G code options (P1 and P2), the screening size and the reuse of the S4 controls
   (designs/EXP6G_MECHANISM_DESIGN.md section 12), and on whether EXP-6F-S2-REP runs.
   Superseded 2026-12-27 for the code options only: they were approved and merged (12df17a), and 6G gates 3 to 6 are under way.
2. The owner's decisions on the registry proposals (status changes for RQ-001, RQ-005, RQ-032, RQ-050, RQ-054,
   RQ-077, RQ-024; H-100; the split of H-071) listed as notes in RESEARCH_QUESTIONS.yaml.
3. Off any running code and with no compute: the retrospective items owed from analyses/RETRO_CURRICULUM_OPT.md, and
   the reconciliation between REPLICATION_PORTFOLIO.md and EXP7D_CHAMPION_CONFIRMATION.md on the confirmation size.
4. Before any experiment launches: the planning gate for each code option, and the thermal and cooldown rules.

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
- Experiment 6C (the lesson-reset schedule), ten treatment cells, 14.51 h, 2026-12-11 23:24 to 2026-12-12 13:55, one
  launch, no failure, stall or retry; analysed under the frozen script, independently reviewed (two fixes, verdicts
  unchanged), F-080 (analyses/EXP6C_RESULTS.md; operations log analyses/EXP6C_LOG.md).
- The S\* decision and the 6D arms recorded before any seed-23-to-30 run (RESEARCH_DECISIONS.md 2026-12-12):
  `d_control`, `d_kl` (target_kl 0.0145), `d_sched` (lr_schedule lesson, lr_lesson_decay 0.005), `d_both`, seeds 23
  to 30, 32 cells on 0.12.2. Experiment 7D's design and manifests frozen by hash the same day.
- Experiment 7D, the first-pass cross-tournament, 2026-12-12 19:48 to 21:49 on commit 557eae6 (the 0.13.0 branch):
  tier 1 (173 distinct one-learner champions, solo and six-copy team, 150 games each on the fresh bank
  `confirmatory_T2_60000`, 51,900 games, 0.85 h), the archetype-field anchor block (3,300 games, 0.35 h) and tier 2
  (241 distinct pre-0.10 champions, 75 games each, admitted by rule A, 36,150 games, 0.82 h); 2.0 h of the 4 h.
  Analysed in `analyses/EXP7D_RESULTS.md`; tier 1 and the anchor independently reviewed (four corrections, verdicts
  unchanged); the tier-2 appendix not yet reviewed. F-081, EXP-7D, the H-071 and H-082 notes, and the RQ-050, RQ-059
  and RQ-013 evidence lines.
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
- A learning rate that restarts at 1e-3 at every promotion and decays within the lesson did not separate from the
  constant rate on solo wins at five seeds (supported as a screening null; exploratory efficiency secondaries favour
  the faster decay): decay 0.005 +3.2 wins of 75 (95 percent interval -2.16 to +8.56, Holm p 0.412) and decay 0.001
  +1.4 (-3.86 to +6.66, Holm p 0.556), both inconclusive. Every one of the ten runs met the win criterion against 2 of
  5 controls; decay 0.005 about 1,070 iterations sooner on the restricted mean (bootstrap -1,444 to -540, log-rank p
  0.013) and the first ladder-climb difference of the three stages to pass Holm (-744 iterations, p 0.028); decay
  0.001 about 300 sooner, interval covering zero. No 6C run was forced through a beat lesson (controls: 6 forcings);
  five were forced through hunt 1 passive (controls: 0). Across 6B and 6C, 20 of 20 schedule runs met the criterion,
  but all four arms share the same five controls (contrasts correlated about 0.50) and a near-constant arm
  (decay 0.001) shared the pattern, so the speedup is a candidate for 6D's fresh control, not a confirmed lever
  (F-080, analyses/EXP6C_RESULTS.md).

- The 64-game kind's teams were not shown to capture more than the frontier kind's on 150 fresh seeds: C2, the single
  pre-registered confirmatory test of H-071's ranking half, landed in category 4a, inconclusive (+0.072, Welch 95
  percent interval -0.029 to +0.173, p 0.13, 6 against 34 champions; F-081a, graded unsupported). That is not evidence
  that the kinds rank alike; the interval admits more than three times the 0.05 margin. On the same bank, 35 of 173
  distinct one-learner champions are statistically above 1/24 solo after Holm over 346 tests (23 of them experiment-6
  cold PPO at five training seeds) and one team, `decay_slow_s22/ppo`, is above 6/24 (63 of 150; F-081b, game-level,
  about those policies, not about any setting).

## Uncertain

- Whether cold PPO at 64 games per update is the project's best cold setting: 37 of 300 at four seeds, two criterion
  passes, six-copy teams at 0.25, which is the code's chance line (the documented 0.207 is wrong; the erratum is
  approved and being applied by an independent agent); the p 0.0011 against the imitation control sits at the
  experiment-wide correction line, pools games as independent (TD-036, now a research-wide audit), and the control
  was measured under the 0.10 rules with no 16-game cell at the same seeds (TD-039); RQ-013 is inconclusive and
  RQ-048 preliminary.
- Whether any learner can beat the imitation control by a margin that survives correction (none has).
- Whether the 64-game kind ranks differently head to head: 7D's games are one champion against a uniform field, so
  head-to-head strength, non-transitivity and exploitability need P1's heterogeneous-slots slice and 7F. Whether
  `decay_slow_s22/ppo`'s team rate (0.42, the largest of 173, likely an overestimate) holds on a further fresh bank.
- One unexplained stall of a profiler cell under background load (no recurrence since); 0.12.1 added detection and
  diagnostics, and 0.12.2 adds the progress watchdog.
- Whether the 1.25x of the 0.12.2 candidate holds over a whole run: measured on one full-field 64-game iteration
  only (ENGINEERING_HEALTH.md 11); the standardised estimates in COMPUTE_BUDGET.md 6.2 carry that caveat.

## Running

- **2026-12-25: nothing is running.** 6F stage 1 finished 2026-12-24 (32 of 32 cells; analyses/EXP6F_LOG.md, analyses/EXP6F_RESULTS.md, both analyses run). The next stage needs the owner. Older entry follows, from 2026-12-21.
- (2026-12-21) Nothing is running. 6D finished 2026-12-14 15:29 (analyses/EXP6D_RESULTS.md, reviewed); 6E is not launched;
  it is superseded by 6F. **6F stage 1 runs from the freeze commit** (32 cells, one at a time, ledger
  `results/exp6f_stage1.ledger.json`). While it runs, the working tree stays clean: documentation work happens in a
  separate git worktree on a branch and is merged after the stage. Nothing else of the lead's runs beside a cell.
- 7D finished 21:49:41; its results page is written and its tier-2 appendix awaits an independent review.
- Branch `dev-0.13.0` (worktree /private/tmp/claude-501/hg-dev, 557eae6) carries P2, P8, P3 and 7D's frozen
  cross-tournament manifests; not merged.
- A numba feasibility prototype on its own branch `proto-numba` (worktree /private/tmp/claude-501/wt-numba), approved
  for investigation only (RESEARCH_DECISIONS.md 2026-12-12); its end-to-end benchmark runs only with nothing else on
  the machine (done 2026-12-12 between stages; NUMBA_FEASIBILITY.md).

## Release plan (approved 2026-12-11, RESEARCH_DECISIONS.md item 3)

6C ran on 0.12.1 under its frozen manifest (complete 2026-12-12 13:55). The candidate was then
verified independently and merged (01d3695, tag `v0.12.2`, local); whether the merged tree's reprofile (item 11) was
done is not recorded on this page. 6D ran on 0.12.2 (2026-12-12 21:57 to 2026-12-14 15:29), and 6E follows on it, with their fresh controls at
seeds 23 to 30. Cross-version comparisons report observed wall clock, iterations, environment
steps, games, source versions, and a labelled standardised estimate; the performance registry records the 1.25x at
its workload (designs/MAINT_0122_PLAN.md 7; ENGINEERING_HEALTH.md 11). P2, P8 and P3 are built on an isolated
branch toward 0.13.0 and never enter a running stage's code (item 7).

## Push authorisation

The reviewed correction package was authorised for push to origin after the usual checks (item 4). The local reflog
records pushes of `main` to origin through 56e821c (docs-only commits after 02d787b); the decisions log should carry
the authorisation each of those pushes relied on, and the lead confirms it there. Nothing else is authorised for push:
not 0.12.2, not any later release.

## Next

0. (2026-12-25) The owner's decisions above. In parallel, off the running code and with no compute: the retrospective
   items still owed from analyses/RETRO_CURRICULUM_OPT.md (per-run floor shares, definitions 3.1a to 3.1d, a mastery
   check on forced exits); the 6D-against-6F comparison is reviewed (analyses/EXP6D_6F_COMPARISON.md, PASS WITH FIXES,
   fixes applied); H-105 on data already on disk; H-106 needs a small champion replay. The items below are the earlier list, kept for the record.
1. 6F, stage 1, in the owner's order (RESEARCH_DECISIONS.md 2026-12-21): the S128g decay resolved (done:
   d = 0.010, designs/LR_DECAY_PER_GAME.md; not in stage 1); the seeds S4 registered (done); 0.12.3 committed; the
   calibration rerun of `d_sched_s28`; the design, manifest and analysis script finalised; independent scientific and
   engineering review; the budget verified (expected about 58 h, cap 95 h, escalation line 75 h); freeze; launch.
2. The independent review of 7D's tier-2 appendix; the seed bank `confirmatory_T2_60000` marked `used` (used_by
   EXP-7D) in the commit that carries the results page.
3. The owner's choices raised by 7D (below).
4. In parallel, off any running code: P1's architecture (the second pass of 7D, head to head, needs it); the
   retrospective reads of RQ-068 to RQ-076 over 6A to 6C; the 6A fail-rule documentation (item 10); replication
   debt and performance opportunities.

## Compute

- Authorised: plan A, 296 aggregate machine-hours for experiment 6 (2026-12-07); 7D at up to 4 h apart (2026-12-11).
  7D used 2.0 h of its 4 h (tier 1 0.85, anchor 0.35, tier 2 0.82; COMPUTE_BUDGET.md 6.5), none of it against the
  296 h. Spent against the 296 h after 6D: 91.37 h (pilot 0.64 h under the earlier two-hour cap, 6A 22.33 h,
  6B 12.43 h, 6C 14.51 h, 6D 41.46 h); 204.6 h remaining (COMPUTE_BUDGET.md 6.6). 6C used 32 percent of its printed 45.0 h estimate and 36 percent of plan
  A's 40 h cap, because every run stopped on the criterion. 6D (32 cells) and 6E (8 cells at 128 games) on 0.12.2
  project to about 78 h (COMPUTE_BUDGET.md 6.4). Savings are not authorisation for new campaigns (items 3 and 12); the
  owner asked on 2026-12-12 that the remaining compute be preserved until 6D, 6E and 7D are evaluated.
- Update 2026-12-25 (COMPUTE_BUDGET.md section 6.7, ledger verification): spent against the 296 h, 156.02 h active or
  160.08 h elapsed (6F stage 1 64.11 h active, 64.74 h elapsed; calibration 0.54 h); remaining 140.0 h on active time
  or 135.9 h on elapsed time. Which figure is authoritative is the owner's decision (above). 6F stage 2 would take
  about 17 h expected and 33 h conservative.
- Machine: Apple M1, 8 cores, 16 GB; 79 GB of disk free after the 2026-12-11 restart (results/ about 8.7 GB).

## Blockers and decisions for the owner

### Awaiting the owner (2026-12-25)

1. **6F stage 2 (S128g).** Approval of the design (designs/EXP6F_STAGE2_DESIGN.md; decay 0.010 per update verified from
   the code, matched per training game, not per interaction), of the seed plan (seeds 39 to 46 again, or new seeds), of
   the contrast plan (which contrasts are confirmatory) and of the decision on contemporaneous reference reruns
   (about 17 h expected, 33 h conservative). Not authorised; nothing is launched.
2. **Which remaining-budget figure is authoritative.** The ledger sum (COMPUTE_BUDGET.md section 6.7) gives 156.02 h
   active and 160.08 h elapsed of the 296 h, so 140.0 h (139.98) remain on active time or 135.9 h (135.92) on elapsed
   time. The earlier 139.35 h mixed the two clocks. The lead proposed elapsed time; the curriculum roadmap's pools use
   135.9 h.
3. **The reporting-standard changes to permanent documents** (designs/STATISTICAL_REPORTING_STANDARD.md section 8):
   a bullet in RESEARCH_CHARTER.md Standards and one escalation sentence, rules 13 to 16 in FINDINGS.md (five evidence
   terms, interval labels, multiplicity families, restricted values) with a sentence under "unsupported", and a
   "Statistical summary" block in the results-page template; plus the decision recorded in RESEARCH_DECISIONS.md, the
   default for the adjusted category interval and the follow-up audit of "supported" findings that rest on non-zero
   evidence alone. None is applied; the standard applies to designs written after approval.
4. **The instrumentation plan** (designs/INSTRUMENTATION_PLAN.md): approval of the field list and the three levels,
   the default (recommended `"off"` until approved; `"basic"` on only if its measured overhead is under 0.5 percent),
   whether a monotonic-clock column is added (TD-077), and the version number (0.12.4 or 0.13.0). It touches three
   or more files, so it needs approval before any code is written.
5. **The curriculum-aware optimisation roadmap** (designs/CURRICULUM_OPT_ROADMAP.md): approval of the stages, gates and
   allocation between follow-ups and replication, and of the shared S64 reference and new seeds (47 and up). Also
   whether the cadence follow-up (34 to 60 h) displaces stages 5 to 7.
6. **Errata proposed on the 6F results page** (analyses/EXP6F_RESULTS.md section 10.3): the timing-column erratum
   line and the wording of the "stall" label (TD-079); the frozen script is not edited.
7. **H-100's status** (still `untested`; the 6F evidence is added to its note) and whether F-082b carries the
   stopping-rule caveat as a grade change (not proposed: the grade is unchanged; H-104 is the test).


- **Decided 2026-12-21: 6E's base** is the lesson schedule, a prospective amendment; rule 3.4 and the 6D verdicts
  stand (RESEARCH_DECISIONS.md 2026-12-21).
- **Decided 2026-12-21: 6F, option F, stage 1, and the calibration rerun approved**; the standalone 6E and options R
  and E not launched; stage 2 (S128g) decided after stage 1 by the criteria in designs/EXP6F_DESIGN.md section 8.
- Open, from 7D (analyses/EXP7D_RESULTS.md section 6 and its Review): whether H-071 is split into a kind half and a
  ranking half (the ranking half is not supported at C2; the status field still reads `untested`); whether RQ-059
  and H-082 move to a one-champion "supported" on `decay_slow_s22/ppo` (left as `not_supported`); whether F-081b's
  "supported" for a per-policy statement stands; whether RQ-050's status moves from `proposed` (left as registered).
- Open: the H-100 status field still reads `untested` although both halves are now screened; whether to split it
  (6B and 6C pages, section 6.1) and what status each half takes is the owner's or the lead's call.
- Owed by the lead, not the owner: the 6A fail-rule documentation with timing and sensitivity analysis (item 10);
  the 6D statistics review before the freeze (item 1); concise milestone reports (item 13). Untracked drafts for
  the first two and for items 4, 6, 7 and 9 exist in the working tree (`analyses/EXP6A_FAIL_RULE.md`,
  `designs/EXP6D_STATS_REVIEW.md`, `docs/results/ERRATUM_2026-12.md`, `designs/CHANCE_BENCHMARKS.md`,
  `designs/P2_P8_P3_SPEC.md`, `designs/OPPONENT_POOL_ARCHITECTURE.md`), written by parallel agents and not yet
  reviewed or committed; they are listed here as work in progress, not as done.
