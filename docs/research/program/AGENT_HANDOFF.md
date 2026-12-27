# Agent handoff

How to resume the research program from the repository alone. Read in this order: this page,
[RESEARCH_CHARTER.md](RESEARCH_CHARTER.md), the 2026-12-26 entries at the top of
[RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md) (the owner's mandate and approvals),
[designs/ROADMAP_JUNE_2027.md](designs/ROADMAP_JUNE_2027.md), [RESEARCH_STATUS.md](RESEARCH_STATUS.md), then the
registries. Updated at every milestone; this revision is 2026-12-27 (the owner's decisions, RESEARCH_DECISIONS.md entry
"2026-12-27"). Sections dated earlier are history.

## Current state (2026-12-26, end of day)

**Objective and deadline.** Planned implementation, experiments, essential replications and primary analyses done by
June 14, 2027 (section 19's fourteen deliverables plus the flagship agent, item 16, P0). Planning is deadline-driven
(COMPUTE_BUDGET.md section 7): about 2,040 h conservative and 2,720 h expected machine capacity, a 20 percent reserve
applied once on the capacity side. Roadmap section 13 (2026-12-26): P0 755.3/1,114.8 h, P1 607.6/908.2 h, P2 408.0/594.1 h
(expected/conservative); the conservative P0+P1 overrun is 391.0 h. The shortfall sets order and priority; it removes no
objective.

**Standing authority and rules** (RESEARCH_CHARTER.md, RESEARCH_DECISIONS.md):
- An independently reviewed, frozen, in-scope experiment launches without asking. No paid compute; nothing pushed
  without explicit authorisation; no force-push or history rewrite on the remote.
- Every individual run is followed by a 210 s cooldown and the macOS thermal gate (experiments/orchestrate.py,
  hunger_games/research/thermal.py); thermal holds and interruptions are recorded apart from scientific stopping
  criteria and other failures. Never bypass macOS thermal protections.
- Experiments run one at a time. Engineering runs in parallel feature branches and worktrees
  (designs/PARALLEL_ENGINEERING_PLAN.md): shared contracts reviewed before parallel work, an integration branch, independent
  review gates before main. A merge never touches an active experiment's frozen code or configuration. Full suites, golden
  runs and benchmarks go in experiment gaps; benchmarks only on a quiet machine.
- Implementation status {missing, partial, implemented, validated, integrated} and evidence status {untested,
  exploratory, preliminary, confirmed within scope, independently replicated, inconclusive, unsupported, requires
  replication} are always kept separate. No research question is retired or closed to improve completion figures.
- Every write-up gets an independent review and a fact cross-check; every commit a security review; code changes keep
  defaults, add tests, docs page and changelog line, ruff and the full suite green.
- Course materials are private, local and outside the repository; cite them by short name; never write their location or
  the owner's grades into the repository.

**Main.** Head 12df17a, plus this revision's documents commit on top (see `git log`). Nothing is pushed. Merged on
2026-12-27 after independent review and security review: 81ca0cf (the owner's end-of-day decisions; belief tau measurement; roadmap section 14), d9dccb4 (6G stage 1 analysis script and section 8a), 6e85972 (checkpoint follow-up: the owner's three requirements, no silent restart), 12df17a (6G scientific cap and once-from-scratch retry). Merged on
2026-12-26 after independent review and security review: 867eb1e (the owner's decisions on the three briefings),
1fe274d (6G mechanism diagnostics; TD-086 closed), 71339ca (correctness audit; no code defect), 129a736 (simulator v2
M0; performance gate passed on a quiet machine), c337a6c (checkpoint-and-resume; TD-080 closed, TD-059 partly).
Earlier local commits since the last push: f045663, 12dd168, d691004, 77898c4, 07ac5d8, 77dc8f1, 678f4c7, 6913a56,
78e897d, cd31303, 4fdbbb9, cea28c5, cc2badc, 374a164, 9984b7e.

**Workstreams and outstanding gates (each in its own worktree under the home folder, never under /private/tmp):**

| Workstream | Branch / worktree | State | Outstanding gate |
| --- | --- | --- | --- |
| 6G diagnostics extension | merged (1fe274d) | done | none (per-arm overhead is a 6G freeze gate) |
| Checkpoint-and-resume (TD-080) | merged (c337a6c; follow-up 6e85972) | validation approved by the owner 2026-12-27 for REINFORCE and PPO | GA, NEAT and imitation recovery not covered (TD-090) |
| Correctness audit | merged (71339ca) | done | none |
| Simulator v2 M0 infrastructure | merged (129a736) | done | none; the environment id includes learner settings (open design point in SIMV2_M0_PLAN.md) |
| 6G freeze and launch | exp6g-freeze | gates 1 and 2 done; `max_interactions` and the once-from-scratch retry merged (12df17a); gates 3 and 4 in progress; scientific cap 95,000,000 learner interactions; 8 h safety stop, uniform across arms, approved on condition that the revised dry-run estimates support it | gates 3 to 6, then launch under standing authority once all pass; the longer limit overrides no thermal protection, checkpoint validation or interruption-handling rule; recalculate W13 and W14 costs after the manifest is final |
| Parallel simulator engineering (F1 to F5) | to be created per designs/PARALLEL_ENGINEERING_PLAN.md | approved strategy; three concurrent simulator lanes recommended | shared contracts (flag schema, state representation, observation layout, event log, RNG streams, config keys, checkpoint compatibility) written and independently reviewed before any family starts; M0 merged first |
| Belief study design B | exp6f-log (designs/BELIEF_STUDY_DESIGN_B.md) | owner decisions applied: B4 versus B0 secondary and unadjusted (a confirmatory family offered as an option: 14 seeds per arm for a ratio of 1.5); tau 48 and 96 both in the scripted screen, related to measured encounter intervals (200 games: median 5 ticks, 90th percentile 50); six-dimension promotion criteria (proposed thresholds) | scripted screen not run; leakage test 7 negative control and the benchmark extension to write; 2026-12-27: 8 seeds and secondary B4 versus B0 retained; separate fresh-seed confirmatory study kept as an option; no retrospective promotion |
| W49 conditional screen | exp6f-log (designs/W49_SCREEN_SPEC.md) | outcome-independent eligibility trigger defined; dependence from reusing W26 runs acknowledged; never called a replication | runs after W26 when the trigger conditions hold |
| B-25 to B-32 (simulator v2) | designs/SIMULATOR_V2_DECISIONS.md | 2026-12-27: all decided (B-25, B-26, B-28, B-30, B-31, B-32 approved, B-29 provisional, B-27 confirmed); chest abundance and density registered (RQ-129), cost drivers (RQ-130) | none; scope held until implementation catches up with the design |
| Capacity | designs/ROADMAP_JUNE_2027.md section 14 | 2026-12-27: options A and B not chosen, both kept as contingency plans; priority: flagship agent, confirmation, replication, manuscript evidence; substitutes never treated as equivalent to full experiments | monthly reassessment; decision checkpoint April 30, or earlier if the critical path is threatened |
| dev-0.13.0 | dev-0.13.0 (hg-dev13); backup ref `backup/dev-0.13.0-pre-rebase-2026-12-26` = 557eae6 | reviewed; not merged, not pushed | rebase onto main's head |
| Coursework phase 2 | coursework/ | authorised read-only on the dedicated folder in the owner's home directory | blocked: the folder does not exist yet, and the project's local deny rule on PDF reads must be narrowed by the owner (the lead never edits permission settings) |
| PyTorch backend | exp6f-log | staged approach approved in principle | stage 1 engineering plan; the comparability study needs separate approval |

**Superseded 2026-12-27** (the rows as written on 2026-12-26, replaced in the table above):

| Workstream | Branch / worktree | State | Outstanding gate |
| --- | --- | --- | --- |
| Checkpoint-and-resume (TD-080) | merged (c337a6c); follow-up on checkpoint-followup (hg-ckpt) | the owner's three later requirements being verified (identifiable explicit fresh restart, trainer code hash ignoring docs and tests, final evaluation results compared across a resume) | review and merge of the follow-up; recovery is not relied on in scientific experiments until then |
| 6G freeze and launch | exp6g-analysis (hg-6g-analysis): stage 1 analysis script and design section 8a (scientific cap and stopping events) | gate 1 done; gate 2 script reviewed; section 8a (cap of 95,000,000 learner interactions in every arm; five stopping categories; missing-outcome rules with slow and plausible-fast bounds; more than 1 of 8 pairs missing makes a contrast inconclusive) reviewed: approve with required changes, being applied | runner option `max_interactions` and orchestrator retry-from-scratch to implement and review; the owner to decide the safety stop (6 h now, 8 h proposed); then gates 3 to 6 and stage 1 under standing authority |
| B-25 to B-32 | designs/SIMULATOR_V2_DECISIONS.md | B-27 decided (death-drop flag preserved, no silent bypass); core option Q approved and committed, broader Q items kept as modular extensions | the owner: B-25, B-26, B-28 to B-32, and whether flag-off retires a carried chest |

**Known test flake:** `tests/test_worker_pool.py::test_a_stalled_batch_is_reported_retried_once_then_raised` fails
intermittently under CPU load, on main as well (TD-089); rerun it alone before treating a full-suite failure there as a
regression.

**Frozen, never edit:** designs/EXP6F_DESIGN.md, designs/EXP6F_STAGE2_FROZEN_PLAN.md, designs/EXP6F_CALIBRATION.md,
experiments/manifests/exp6f_stage1.yaml and exp6f_stage2.yaml, analyses/scripts/exp6f/ and analyses/scripts/exp6f_stage2/;
the 7D manifests under experiments/cross_manifests/.

**Awaiting the owner (2026-12-27, later):** the coursework permission (the owner handles it). Nothing is authorised to be pushed.

**Standing rule: scope (owner, 2026-12-27).** These decisions are sufficient for now, and the simulator's scope is not to be
expanded further until implementation catches up with the design. The lead applies it this way (lead's implementation,
not the owner's words): no new simulator mechanics or decision items until then; proposals go to a parking list without being designed.

**Superseded 2026-12-27, later** (B-30 and B-31 are approved; the B-25 to B-32 row first read as follows):

> **Awaiting the owner (2026-12-27):** B-31, after the explanation in designs/SIMULATOR_V2_DECISIONS.md; confirmation of the
> B-30 clarification (spec 19.7); the coursework permission (the owner handles it). Nothing is authorised to be pushed.

| Workstream | Branch / worktree | State | Outstanding gate |
| --- | --- | --- | --- |
| B-25 to B-32 (simulator v2) | designs/SIMULATOR_V2_DECISIONS.md | 2026-12-27: B-25, B-26, B-28, B-29 (provisional), B-32 approved; B-27 confirmed; B-30 approved in principle; B-31 not finalised; chest abundance and density registered (RQ-129) | the owner: B-31 after the explanation; confirmation of the B-30 clarification |

**Next actions in order (2026-12-27):** (`max_interactions`, the once-from-scratch retry and section
8a are merged, 12df17a) 6G gates 3 to 6 with the 8 h stop checked against the revised
dry-run estimates, then W13 and W14 costs from the final manifest, and launch once all gates pass; shared contracts for the
parallel simulator lanes; the belief scripted screen; rebase dev-0.13.0; PyTorch stage 1 plan; monthly capacity review
(checkpoint April 30).

**Superseded 2026-12-27 (the two paragraphs below):**

**Awaiting the owner:** B-25, B-26 and B-28 to B-32 (table in designs/SIMULATOR_V2_DECISIONS.md); B-27's flag-off
branch (carried chest retired); the 6G safety stop (8 h proposed); the coursework permission (the owner handles it). Nothing
else waits; unrelated work continues.

**Next actions in order:** finish section 8a's review changes; implement and review `max_interactions` and the
orchestrator's retry from scratch; finish and merge the checkpoint follow-up; 6G gates 3 to 6 (reference configurations,
reproducibility and per-arm overhead on a quiet machine, freeze with hashes, final pre-launch review), then stage 1; shared
contracts for the parallel simulator lanes; the belief scripted screen; rebase dev-0.13.0; PyTorch stage 1 plan; monthly
capacity review (roadmap section 14).

**Resuming a stopped experiment:** rerun `python experiments/orchestrate.py <manifest>`; it reads the ledger in
`results/<name>.ledger.json` and honours the remaining cooldown; the status file is `results/<name>.status.md`.

## Current state (2026-12-25)

- Nothing is running and nothing is authorised to launch. 6F stage 1 finished 2026-12-24: 32 of 32 cells on 0.12.3,
  64.11 h active, 64.74 h elapsed. Registered as EXP-6F (complete, stage 1) and F-083; stage 2 as EXP-6F-S2 (proposed).
- Read, in order: RESEARCH_DECISIONS.md top entry (2026-12-25, the owner's instruction), analyses/EXP6F_RESULTS.md,
  analyses/EXP6D_6F_COMPARISON.md, analyses/RETRO_CURRICULUM_OPT.md, designs/EXP6F_STAGE2_DESIGN.md,
  designs/CURRICULUM_OPT_ROADMAP.md, designs/STATISTICAL_REPORTING_STANDARD.md, designs/INSTRUMENTATION_PLAN.md.
- Frozen, do not edit: designs/EXP6F_DESIGN.md, analyses/scripts/exp6f/analysis.py (sha256 cb516d2e...c78d5). The O4
  sleep correction is a wrapper (analyses/scripts/exp6f/analysis_o4_sleep.py); the sleep-corrected output
  (`results/exp6f_analysis/an_corrected`) is primary for O4 and the frozen output (`an_frozen`) is the sensitivity
  analysis. Registered verdicts are quoted exactly in F-083; do not restate them differently.
- New registry ids this revision: F-083; EXP-6F-S2; RQ-084 to RQ-089 (RQ-079 to RQ-081 gain an `expansion` field);
  H-104 to H-115 (all proposed); TD-077 to TD-079 (time.time includes system sleep; the discarded gradient norm; the
  "stall" label clash). F-082 carries a dated note on the stopping-rule confound.
- Awaiting the owner: see RESEARCH_STATUS.md, "Awaiting the owner (2026-12-25)": stage 2 approval and its seed and
  contrast plan; which remaining-budget figure is authoritative (135.9 h elapsed or 140.0 h active); the reporting
  standard's changes to permanent documents; the instrumentation plan and its default; the curriculum roadmap's
  allocation.
- Do not: launch stage 2 or any campaign, apply the reporting standard to FINDINGS rules or the charter, change a
  default in `config.py`, or re-grade a finding, before the owner decides. Never pool 6D and 6F without an independently
  reviewed justification (descriptive counts only).
- Reviewed independently (PASS WITH FIXES, fixes applied): every 2026-12-25 page, analyses/EXP6D_6F_COMPARISON.md
  included; the final fact cross-check runs over the whole package before commit.

## Repository state (2026-12-21, earlier)

- Release 0.12.2 is merged into local `main` (merge commits `d162f3c` and `01d3695`), tag `v0.12.2` local, not
  pushed; `main` is at `5b1bcf0` before the 6D results commit. 6D ran from this checkout on 0.12.2 and finished 2026-12-14 15:29; nothing is running. Release 0.12.1 (tag
  `v0.12.1` at `78b57dd`, chore `02d787b`) is the code 6A, 6B and 6C ran. `origin/main` was last recorded at
  `56e821c`; nothing after it is authorised for push.
- Branch `release-0.12.2` (`a6afdb1`, worktree `/private/tmp/claude-501/hg-release`) and branch `merge-0.12.2`
  (worktree `/private/tmp/claude-501/hg-merge`) are the merged candidate's history; recreate with
  `git worktree add <path> <branch>` if needed.
- Branch `dev-0.13.0` (then worktree hg-dev, `557eae6`; rebased 2026-12-26 to 1080d35, see the current state above) carries P2, P8, P3 and 7D's frozen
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

**Nothing is running at this revision, so these gates may run.** While any stage cell runs, no training, benchmark,
pool-spawning test or full suite from this checkout: a single short single-process test file, niced, is the most
that may share the machine, and nothing is written under `results/` by hand.

## What is running and what is done (2026-12-12)

- **Running: experiment 6D** on 0.12.2 since 2026-12-12 21:57, launched by
  `python experiments/orchestrate.py experiments/manifests/exp6d_interaction.yaml` under its frozen manifest (sha256
  f22724c3...): arms `d_control`, `d_kl`, `d_sched`, `d_both` at seeds 23 to 30, 32 cells; the first cell
  `d_control_s23` was running at this revision. Ledger `results/exp6d_interaction.ledger.json`, status
  `results/exp6d_interaction.status.md`, log `results/exp6d_orchestrator.log`; `--status` reports.
- Completed: experiment 7D, the first-pass cross-tournament, 2026-12-12 19:48 to 21:49 on commit 557eae6 (the
  0.13.0 branch): tier 1 (173 distinct champions, 150 games, 0.85 h), the anchor block (0.35 h) and tier 2 (241
  distinct pre-0.10 champions, 75 games, admitted by rule A, 0.82 h); 2.0 h of its separate 4 h. Written up in
  [analyses/EXP7D_RESULTS.md](analyses/EXP7D_RESULTS.md) (tier 1 and anchor independently reviewed; the tier-2
  appendix not yet reviewed), F-081, EXP-7D, the H-071 and H-082 notes, the RQ-050, RQ-059 and RQ-013 evidence lines,
  OPEN_QUESTIONS.md "Raised by 7D". C2, the confirmatory test of H-071's ranking half, is inconclusive (+0.072, Welch
  95 percent interval -0.029 to +0.173, p 0.13); 35 of 173 champions are statistically above 1/24 solo and one team
  above 6/24 after Holm (game-level). Still owed: the seed bank `confirmatory_T2_60000` marked `used` in the commit
  that carries the results page.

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
- Done: the 0.12.2 verification and merge (above); 7D's pre-run check passed (`designs/EXP7D_PRERUN_CHECK.md`).
- Now (2026-12-21): 6F stage 1 frozen and launched from the freeze commit. Keep the main checkout clean while it runs
  (docs in a separate worktree); escalation line 75 h; analysis with `--require-ledger` after the 32nd cell.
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
- 7D (complete): played by `experiments/cross_tournament.py` from the `dev-0.13.0` branch against the frozen
  manifests in `experiments/cross_manifests/`, run from the main checkout's root; every block wrote its
  `complete.json`, so nothing is to be rerun. `--resume` continues an interrupted block from its last structure.
- **6D (running):** `python experiments/orchestrate.py experiments/manifests/exp6d_interaction.yaml` resumes it after
  any interruption; finished cells are skipped by the ledger, `--status` reports, and a cell that stopped mid-run
  resumes through `python experiments/run_comparison.py --resume results/<run folder>`. Do not start a second
  orchestrator while `results/exp6d_interaction.lock` names a live process.
- Orphaned worker processes after a kill: `python experiments/cleanup_workers.py`; never `pkill` by name.
- A stopped shell launcher (the pre-0.12.1 scripts) resumes by rerunning it; every cell is behind a `saved` guard.

## Budget

- Update 2026-12-25: spent against the 296 h, 156.02 h active or 160.08 h elapsed; remaining 140.0 h active or 135.9 h
  elapsed (COMPUTE_BUDGET.md section 6.7). The owner decides which clock is authoritative. The lines below are the
  2026-12-12 record.

- Experiment 6: plan A, 296 aggregate machine-hours; spent 49.91 h at 2026-12-12 19:00, 246.1 h remaining (pilot
  0.64 h under the earlier two-hour cap, 6A 22.33 h, 6B 12.43 h, 6C 14.51 h); 6D and 6E project to about 78 h on
  0.12.2 (COMPUTE_BUDGET.md 6.4); 6D is spending against the 246.1 h since 21:57. 7D: 2.0 h used of its own 4 h,
  tracked apart (tier 1 0.85, anchor 0.35, tier 2 0.82; COMPUTE_BUDGET.md 6.5). The
  owner asked that the remaining compute be preserved until 6D, 6E and 7D are evaluated. No paid compute.

## Next prioritised actions

1. Done: 6C written up (F-080); the 0.12.2 merge; 7D run and written up (F-081, EXP-7D, registries).
2. Let 6D run; watch its status file and ledger without loading the machine; then its stage analysis under the frozen
   statistics review (designs/EXP6D_STATS_REVIEW.md), an independent review, and the registries; then 6E.
3. An independent review of 7D's tier-2 appendix; the seed bank marked `used` with the results commit.
4. In parallel and without touching the running checkout's code: P1's architecture (7D's second pass, head to head,
   needs it); the retrospective reads of RQ-068 to RQ-076 over 6A to 6C; the 6A fail-rule documentation (item 10).
5. The numba feasibility study on `proto-numba`, its end-to-end benchmark only in a gap with nothing else on the
   machine (not while a stage runs; done 2026-12-12).

## Unresolved for the owner

- (2026-12-25) The seven items listed in RESEARCH_STATUS.md under "Awaiting the owner (2026-12-25)": stage 2 and its
  seed and contrast plan; the authoritative remaining-budget figure; the reporting-standard changes; the
  instrumentation plan and its default; the curriculum roadmap and allocation; the 6F errata; H-100's status.

- From 7D (analyses/EXP7D_RESULTS.md section 6 and its Review): whether H-071 is split (its ranking half is not
  supported at C2; the status field still reads `untested`); whether RQ-059 and H-082 move to a one-champion
  "supported" on `decay_slow_s22/ppo` (left `not_supported`); whether F-081b's "supported" stands; RQ-050's status
  (left `proposed`).

- The H-100 status field still reads `untested` although both halves are now screened; the 6B and 6C pages propose
  splitting it (section 6.1 of each), and the status each half takes is the owner's or the lead's call.
- The pushes of `main` after `02d787b` (reflog) should each be matched to the authorisation in RESEARCH_DECISIONS.md;
  this page does not vouch for that.
- 6D's second factor is settled by the registered rule (S\* `decay_fast`, recorded 2026-12-12); nothing is owed by
  the owner there.
