# Technical debt

The prioritised summary of [TECHNICAL_DEBT.yaml](TECHNICAL_DEBT.yaml), merged from the auditors' reports on
2026-12-07 and updated for the 0.12.1 engineering-excellence checkpoint on the same date. Sixty-six items: 7 high,
19 medium, 40 low severity; 56 open, 1 resolved (TD-013, 0.10.0), 3 resolved forward (the fix shipped for new runs
but the old runs cannot be backfilled), 1 fully resolved in 0.12.1 (TD-017), 5 partially resolved in 0.12.1
(TD-022, TD-028, TD-034, TD-045, TD-046). Categories: scientific validity 17, documentation 16, reliability 10,
correctness 5, architectural 5, reproducibility 4, testing 4, performance 2, operational 2, dependency 1. Every
item has its files, consequences and a proposed resolution in the YAML; owner and target are unassigned
throughout.

## What the statistical audit changed in this registry (2026-12-11)

- **Resolved**: TD-036 (pooled tests treat 300 games from four champions as independent trials). The owner widened it
  on 2026-12-11 (RESEARCH_DECISIONS.md item 5) into a research-wide audit by an independent methodology agent;
  `analyses/STATS_AUDIT.md` classified all 78 findings (unchanged 30, strengthened 5, weakened 15, regraded 8,
  requires replication 16, insufficient data 4) and its proposals were applied to FINDINGS.md the same day with every
  replaced text kept verbatim. No grade moved from supported to contradicted by reanalysis alone; F-021, F-050, F-051,
  F-071 and F-072 fell to preliminary (the last two at the owner's call).
- **Extended 2026-12-12**: TD-076 gains F-016, F-038, F-039a, F-056b and the evolution replication proposal's tiers
  (the owner's grading decisions, RESEARCH_DECISIONS.md 2026-12-12).
- **Added**: TD-076, replication debt. The sixteen findings that need replication, with the audit's costed cells and
  hours where given and "unmeasured" otherwise; severity medium, owner lead, target after experiment 6, within the
  existing authorisation or by owner decision. The YAML now holds 76 entries (TD-001 to TD-076; TD-073 was issued on the 0.12.2 release branch and joined main at the 0.12.2 merge).

## What 0.12.1 changed in this registry

The pool, artifacts, manifest/orchestrator and golden-expansion lanes of release 0.12.1 were checked against this
registry item by item, verifying each claimed fix in the code rather than from the lane reports alone.

- **Resolved**: TD-017 (leaked semaphores at shutdown). The parent-death watcher thread, the bounded
  `shutdown_pools`, and `experiments/cleanup_workers.py` together mean no process is left to leak a resource after
  a kill.
- **Partially resolved**: TD-045 (the 0.12.0 engineering punch list) — the pool-creation lock and SIGTERM orphans
  are fixed; `extra_kl` is still written as the non-standard JSON token `NaN` (verified:
  `hunger_games/training/ppo.py:71` and `hunger_games/training/runs.py`'s unguarded `json.dumps`); and
  `experiments/tournament_from_champions.py`'s column set still diverges from a live comparison's (the file is
  untouched in the diff). TD-046 (golden coverage) — twelve trainer records and five more lessons are now
  fingerprinted, but REINFORCE's own update, any curriculum-attached trainer, `generalise`'s variants, multiple
  learners per game, scenarios, other presets, masks beyond the survive lesson, the research tooling and other
  platforms are still uncovered (docs/research/README.md names the remaining gaps). TD-034 — the fine curriculum's
  golden gap is closed, but the loot lesson still has no run page. TD-028 — completion markers and
  `experiments/check_runs.py` give every new run a checkable finish state, and the orchestrator never prints a
  false completion, but `experiments/run_experiment5.sh` still unconditionally echoes `EXPERIMENT5 DONE` regardless
  of a mid-run disk refusal. TD-022 — the orchestrator and manifest format now exist, but the six reward-sweep
  scripts they were meant to replace are untouched.
- **Sixteen new items** (TD-051 to TD-066) were registered from the four lanes' accepted lower-severity findings
  and open questions that were not already in the registry: a sibling thread's `CancelledError` on a shared pool,
  the private `threading._register_atexit` API, the orchestrator lock's pidfile race, synchronous `after_cell`
  hooks, the duplicated champion loader, `0o600` permissions on atomic writes, the golden tolerant mode's
  hash-exactness limit, twelve tests' `# noqa: E402` imports, mid-variant checkpointing left out of scope, the
  resume path replaying a restored variant's tournament, leftover empty worker trace files, `shutdown_pools`' per-
  pool (not per-call) wait bound, the stall's still-unknown root cause now that detection exists, the defensive
  pid check in `cleanup_workers.py`, the orchestrator's whole-log-tail misclassification after a disk refusal, and
  `manifest.py`'s duplicated copy of `check_known`.

## Introduced-versus-resolved rate

| Release | Introduced (by `introduced` date) | Resolved this release | Partially resolved this release |
| --- | --- | --- | --- |
| 0.12.0 (audited 2026-12-06) | 2 (TD-045, TD-046) | 0 | 0 (both carried into 0.12.1 as open) |
| 0.12.1 (this checkpoint, 2026-12-07) | 16 (TD-051 to TD-066) | 1 (TD-017, age 92 days at close) | 5 (TD-022, TD-028, TD-034, TD-045, TD-046) |

0.12.1 closed one old item outright and narrowed five more, against sixteen new ones logged from its own
reviewers' findings — a release that pays down debt faster than its own audit discipline finds new debt would
show more resolved than introduced; this one shows the opposite, because thorough review of four lanes surfaces
more small findings than four lanes' worth of fixes close.

**Recurring category.** Process lifecycle — worker pools, launchers, locks, shutdown ordering — is the one
category that keeps generating debt release over release rather than being fixed once: TD-045 (0.12.0's own
punch list: pool lock, SIGTERM orphans, a stall) directly spawned TD-051 through TD-066's pool- and
orchestrator-related half (TD-051 to TD-056, TD-059, TD-061 to TD-066 — eleven of the sixteen new items), plus
the still-open TD-028 and TD-029 from earlier releases. Two smaller recurring patterns: documentation drifting
from the code or data it describes (16 of 66 items, the single largest category, spanning stale headers, wrong
counts and uncorrected claims from 2026-09 through 2026-12) and `# noqa: E402` imports accreting in test and
script files one at a time instead of a single lint-configuration fix (TD-058 notes twelve instances; the fix
has been "a release-manager decision" in at least three consecutive lane reports without being made).

See [ENGINEERING_HEALTH.md](ENGINEERING_HEALTH.md) for the checkpoint's full assessment.

## High severity, in the order to take them

| Id | Debt | Category | Resolution |
| --- | --- | --- | --- |
| TD-036 | Pooled tests treat 300 games from four champions as independent trials; the charter's unit is the run | scientific validity | resolved 2026-12-11: the research-wide audit `analyses/STATS_AUDIT.md` applied to FINDINGS.md (every finding classified, run-level reanalyses beside the pooled figures, originals kept); the replication it found necessary is TD-076 |
| TD-014 | Every pre-0.10 criterion pass was judged by a luck-passable point bar and is reported as graduation | scientific validity | per-pass luck probabilities from the saved rows; a marker on every pre-0.10 criterion row |
| TD-025 | Experiment 3 and 4 kill counts include copy-on-copy kills; win rates are six-copy capture rates; nothing recomputed | scientific validity | recompute opponent-only kills from the episode records |
| TD-026 | All NEAT runs evolved as one species (threshold floor above every distance); fixed in 0.10.0, never rerun | scientific validity | a bounded pilot with working speciation before any further NEAT claim (RQ-024) |
| TD-002 | One training run per cell in experiments 1 to 4 | scientific validity | label as exploratory; replicate only what the roadmap depends on |
| TD-003 | Experiment-tag commits postdate their launches; no code_version in experiment 1 and 2 configs | reproducibility | state the uncertainty on the pages and the tag table |
| TD-001 | The program folder lacked its registries until today; it is still untracked and not in the docs index | documentation | index the folder, apply the critic's findings, commit |

## Medium severity

| Id | Debt | Category |
| --- | --- | --- |
| TD-076 | Replication debt from the statistical audit: sixteen findings rest on one trained policy per cell (F-001, F-004, F-013, F-015, F-017, F-026, F-030, F-033, F-041, F-042, F-043, F-044, F-045, F-055, F-058, F-064); costed where the audit could (F-013 with F-012 10 cells about 20 h; F-033 and F-055 12 short cells unmeasured; F-064 within 7D; F-015 no training) and 'unmeasured' otherwise; owner lead; target after experiment 6, within the authorisation or by owner decision; added 2026-12-12 by the owner's grading decisions: F-016, F-038 (with F-050, about 24 h), F-039a, F-056b (joins a multi-seed initialisation study when prioritised) and the evolution replication proposal of designs/EVOLUTION_INVESTIGATION.md 3.1 (A0 0.07 h, A1-short 19.5 h, A3 26.4 h, A1 71 h; A2 and A4 deferred; packages about 46 h or 98 h), none authorised | scientific validity |
| TD-045 | 0.12.0 engineering items: pool lock and SIGTERM orphans fixed in 0.12.1; NaN JSON (now null) and the column-set mismatch fixed in 0.12.2; the stall tracked separately as TD-063 | reliability (resolved 0.12.1 and 0.12.2) |
| TD-046 | Goldens gained twelve trainer records and five lessons in 0.12.1; REINFORCE's own update, curriculum promotions, generalise, multiple learners, scenarios, other presets and other platforms remain uncovered | testing (partially resolved 0.12.1) |
| TD-059 | --resume cannot restart a variant killed mid-training (weights only, no optimizer/RNG/curriculum state); retrains from scratch | reliability (partly resolved 2026-12-26, c337a6c) |
| TD-063 | The one 0.12.0 stall has not recurred in 27 invocations across two releases; root cause still unknown, detection is the mitigation | reliability |
| TD-067 | Resolved in 0.12.2 (`budget.progress_timeout`, 900 s of log silence, SIGUSR1 then SIGTERM); the 6A to 6C manifests, frozen, cite it as TD-0122-watchdog and pick up the default | reliability (resolved 0.12.2) |
| TD-075 | The orchestrator takes any results/<cell>_<stamp> folder with a completion marker as the cell's run, whatever manifest made it (6B's cosine_s16 skipped at launch for the pilot's); pilot folders moved to results/exp6_pilot/, fix in complete.json and find_folder | correctness |
| TD-068 | No 0.12.x replay of the archived controls' later lessons, criterion or tournaments; their wall clock is incomparable with 0.12.x cells (EXP6_CONTROL_REUSE.md conditions 1 and 2) | validation |
| TD-070 | The frontier's promotion ledger tables pool duplicated trajectories: six of eleven reward settings share one byte-identical trajectory per seed through the survival lessons, so ledger counts and timing statistics on those lessons count one event up to six times | scientific validity |
| TD-071 | The population tournament's chance line is 6/24 = 0.25 by the code (`_play_tournament`, `learner_ids`), while every published page documents 6/29 = 0.207 ("six copies among 23 voters"); an erratum is pending the owner | scientific validity |
| TD-028 | Completion markers close the "launcher prints DONE" risk for new work; run_experiment5.sh's unconditional DONE line is unchanged | reliability (partially resolved 0.12.1) |
| TD-039 | The 64-against-16 games comparison crosses the 0.10/0.11 rule change and a 0.10 control | scientific validity |
| TD-037 | Rotating validation seeds credited on an untraceable '53 windows' with no ablation | scientific validity |
| TD-030 | pick_discount.py chose 0.9975 on a 0.203 against 0.200 tie that suited PPO only | scientific validity |
| TD-035 | No multiple-comparison correction in experiments 1 to 4 | scientific validity |
| TD-023 | Hunt rate not written to learning rows in 0.9.0; experiment-4 hunting promotions unauditable (resolved forward in 0.10.0) | scientific validity |
| TD-010 | Time-based measures unreliable in experiments 1 and 2 | scientific validity |
| TD-011 | Experiment-1 champions chosen regardless of stage; never re-ranked | scientific validity |
| TD-038 | Baseline cell's retention panel was off despite the stated command | correctness |
| TD-018 | horizon/pooled.csv merges 0.9975 and 0.9979 by rounding | correctness |
| TD-041 | Tag exp5-honest-bars-finish unnamed; nine cells ran on an uncommitted launcher fix | reproducibility |
| TD-008 | lessons_methods config does not record lesson definitions or bars | reproducibility |
| TD-019 | run_horizon.sh is a divergent second launcher for the discount sweep; the 0.12.1 manifests did not replace it | architectural |
| TD-004 | README claims rows 1 and 3 and the sizes row overstate the evidence | documentation |
| TD-027 | Experiment-4 retention panel measured greedy against a sampled promotion measure (resolved forward in 0.10.0) | scientific validity |

## Added 2026-12-25 (after 6F stage 1)

Three items from the 6F results and the instrumentation plan, all open, owner lead, none urgent. The YAML now holds 79
entries (TD-001 to TD-079). Five more entries, TD-080 to TD-084, were added on 2026-12-27 (next section).

| Id | Debt | Category | Severity |
| --- | --- | --- | --- |
| TD-077 | The trainers' timers use `time.time()`, which counts system sleep; O4 needed an external correction; a monotonic-clock column is proposed in designs/INSTRUMENTATION_PLAN.md | reproducibility | medium |
| TD-078 | `ReinforceTrainer._clip` computes the gradient norm and discards it, so no run records gradient norms or the clipped share | scientific validity | low |
| TD-079 | The 6F analysis label "stall" for two runs stopped by the registered final-lesson patience rule clashes with the orchestrator's operational "stalled" | documentation | low |

## Added 2026-12-27 (registry reconciliation)

Registered after the thermal-gate, initialiser and planning-document work of 2026-12-26. TD-081 to TD-083 were
checked against the code before they were written (file and line in the YAML). The YAML now holds 84 entries
(TD-001 to TD-084).

| Id | Debt | Category | Severity |
| --- | --- | --- | --- |
| TD-080 | A critical thermal state cannot safely stop a run: the orchestrator only flags it, because no validated mid-run checkpoint and resume exists (depends on TD-059) | reliability | medium (resolved 2026-12-26, c337a6c; 2026-12-27: validation approved for REINFORCE and PPO, 6e85972; GA, NEAT and imitation are TD-090) |
| TD-081 | The lesson learning-rate schedule has no floor (`lr_min` is read only by the linear and cosine schedules); the 1e-4 floor of RQ-080 cannot be tested | scientific validity | low |
| TD-082 | Adam's moments are not reset at a lesson promotion (RQ-089), so the schedule's rate restart is confounded with stale optimizer state | scientific validity | low |
| TD-083 | The imitation trainer's softmax and loss run over the whole menu, not the legal actions; the effect on recorded imitation results is not measured | scientific validity | low |
| TD-084 | Resolved: the orthogonal initialiser zero-padded wide layers; fixed in commit 07ac5d8, no recorded run used it | correctness | low |

## Added 2026-12-26 (coursework audit)

Four items from the coursework audit (coursework/COURSEWORK_AUDIT.md), each checked against the code. The YAML now holds
89 entries (TD-001 to TD-089).

| Id | Debt | Category | Severity |
| --- | --- | --- | --- |
| TD-085 | The imitation validation split leaks decisions across games (`hunger_games/training/imitation.py` lines 329 to 340), and the best-validation-loss genome is chosen on it | scientific validity | medium |
| TD-086 | Optimiser steps per update are not recorded for the actor or the critic (files: `hunger_games/training/ppo.py`, `hunger_games/training/reinforce.py`), so exposure-matched comparisons rest on a formula | scientific validity | medium (resolved 2026-12-26, 1fe274d; opt-in at instrument = "mechanism", not always-on as proposed) |
| TD-087 | No figure standard; the 6F learning curves carry stopped runs forward without marking them (files: `analyses/scripts/exp6f/analysis.py`, frozen, and `hunger_games/research/plots.py`) | documentation | low |
| TD-088 | The critic's initialiser is hard-coded to Xavier uniform (`hunger_games/training/reinforce.py` line 567 only), so initialiser sweeps change the actor only | scientific validity | low |
| TD-089 | The worker-pool stall test is timing-dependent and fails intermittently, on main as well (`tests/test_worker_pool.py`, pool in `hunger_games/training/common.py`) | test reliability | low |

## Added 2026-12-27 (owner's decisions)

One item, registered separately at the owner's request. The YAML now holds 90 entries (TD-001 to TD-090).

| Id | Debt | Category | Severity |
| --- | --- | --- | --- |
| TD-090 | GA, NEAT and imitation variants have no mid-run checkpoint: they still retrain in place on resume | reliability | medium |

## Added 2026-12-28 (owner's decisions)

The YAML now holds 91 entries (TD-001 to TD-091).

| Id | Debt | Category | Severity |
| --- | --- | --- | --- |
| TD-091 | An orchestrator crash during a cell let the restart skip the cooldown (`experiments/orchestrate.py`) | reliability | medium (resolved 2026-12-28; what remains: a runner silent before the death shortens the wait, and a hung orphan needs a person) |

## Added 2026-12-28 (owner's decisions: diagnostic performance)

One item. The YAML now holds 92 entries (TD-001 to TD-092).

| Id | Debt | Category | Severity |
| --- | --- | --- | --- |
| TD-092 | Level `mechanism` diagnostics cost 21 to 25% per early-lesson iteration (5 pairs per arm); plan in designs/DIAGNOSTICS_PERFORMANCE.md | performance | medium |

## Low severity

TD-005, TD-006, TD-007, TD-015, TD-016, TD-020, TD-032, TD-040, TD-047, TD-048, TD-049, TD-050, TD-062
(documentation); TD-009 (documentation, the aborted lessons_sizes folder); TD-012, TD-043, TD-044 (scientific
validity, confounded cells); TD-024 (scientific validity, resolved forward in 0.10.0); TD-013 (performance,
resolved in 0.10.0); TD-017 (reliability, resolved 0.12.1); TD-029, TD-051, TD-056, TD-061, TD-064 (reliability); TD-069 (operations, the check_runs hook without --legacy in the frozen 6A to 6C manifests); TD-055, TD-058, TD-065 (resolved 0.12.2); TD-073 (maintainability, redundant E402 markers under experiments/); TD-074 (documentation, the frozen 6A to 6C manifests' metadata.questions ids); TD-072 (maintainability, the retrospective analysis scripts kept under analyses/scripts without the package's comment standard); TD-021 (reproducibility); TD-022
(architectural, partially resolved 0.12.1); TD-031, TD-033 (correctness); TD-034 (testing, partially
resolved 0.12.1); TD-042 (operational); TD-052, TD-053, TD-054, TD-066 (architectural/dependency,
0.12.1); TD-057 (testing, 0.12.1); TD-060 (performance, 0.12.1).

## What the registry does not contain

The fifth auditor's report and the second half of the fourth (code and infrastructure) did not reach the
synthesizer; debt in the dashboard, the brain modules and the simulator internals is therefore recorded only where
the CHANGELOG or a results page names it (TD-045, TD-046). The 0.12.1 lanes listed in RESEARCH_ROADMAP.md
addressed TD-017, TD-028, TD-034, TD-045 and TD-046 (fully or partially, as detailed above) and introduced
TD-051 through TD-066 from their own accepted findings.
