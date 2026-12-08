# Technical debt

The prioritised summary of [TECHNICAL_DEBT.yaml](TECHNICAL_DEBT.yaml), merged from the auditors' reports on
2026-12-07. Fifty items: 7 high, 17 medium, 26 low severity; 46 open, 1 resolved (TD-013), 3 resolved forward (the fix shipped for new
runs but the old runs cannot be backfilled). Categories: scientific validity 17, documentation 15, reliability 4,
reproducibility 4, correctness 4, architectural 2, testing 2, performance 1, operational 1. Every item has its files,
consequences and a proposed resolution in the YAML; owner and target are unassigned throughout.

## High severity, in the order to take them

| Id | Debt | Category | Resolution |
| --- | --- | --- | --- |
| TD-036 | Pooled tests treat 300 games from four champions as independent trials; the charter's unit is the run | scientific validity | reanalyse experiments 5 and 5b with the seed as unit (RQ-054) |
| TD-014 | Every pre-0.10 criterion pass was judged by a luck-passable point bar and is reported as graduation | scientific validity | per-pass luck probabilities from the saved rows; a marker on every pre-0.10 criterion row |
| TD-025 | Experiment 3 and 4 kill counts include copy-on-copy kills; win rates are six-copy capture rates; nothing recomputed | scientific validity | recompute opponent-only kills from the episode records |
| TD-026 | All NEAT runs evolved as one species (threshold floor above every distance); fixed in 0.10.0, never rerun | scientific validity | a bounded pilot with working speciation before any further NEAT claim (RQ-024) |
| TD-002 | One training run per cell in experiments 1 to 4 | scientific validity | label as exploratory; replicate only what the roadmap depends on |
| TD-003 | Experiment-tag commits postdate their launches; no code_version in experiment 1 and 2 configs | reproducibility | state the uncertainty on the pages and the tag table |
| TD-001 | The program folder lacked its registries until today; it is still untracked and not in the docs index | documentation | index the folder, apply the critic's findings, commit |

## Medium severity

| Id | Debt | Category |
| --- | --- | --- |
| TD-045 | 0.12.0 engineering items: pool-creation lock, SIGTERM orphans, NaN JSON, column-set mismatch, one unexplained stall | reliability |
| TD-046 | Goldens omit GA, NEAT, imitation, self-play, five combat lessons, the fine curriculum, six workers | testing |
| TD-028 | Full-disk crash of the evolution block; the 30 GB check later refused nine cells while the launcher printed DONE | reliability |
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
| TD-019 | run_horizon.sh is a divergent second launcher for the discount sweep | architectural |
| TD-004 | README claims rows 1 and 3 and the sizes row overstate the evidence | documentation |
| TD-027 | Experiment-4 retention panel measured greedy against a sampled promotion measure (resolved forward in 0.10.0) | scientific validity |

## Low severity

TD-005, TD-006, TD-007, TD-015, TD-016, TD-020, TD-032, TD-040, TD-047, TD-048, TD-049, TD-050 (documentation);
TD-009 (documentation, the aborted lessons_sizes folder); TD-012, TD-043, TD-044 (scientific validity, confounded
cells); TD-024 (scientific validity, resolved forward in 0.10.0); TD-013 (performance, resolved in 0.10.0); TD-017, TD-029 (reliability); TD-021 (reproducibility); TD-022 (architectural);
TD-031, TD-033 (correctness); TD-034 (testing); TD-042 (operational).

## What the registry does not contain

The fifth auditor's report and the second half of the fourth (code and infrastructure) did not reach the
synthesizer; debt in the dashboard, the brain modules and the simulator internals is therefore recorded only where
the CHANGELOG or a results page names it (TD-045, TD-046). The 0.12.1 lanes listed in RESEARCH_ROADMAP.md address
TD-017, TD-028, TD-045 and TD-046.
