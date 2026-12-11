# Research roadmap

The order of work, revised whenever evidence changes it. The question registry
([RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml)) is the source of truth for what is asked; this page says what
is next and why. Provisional version numbers are milestones, not promises; a release happens when an engineering
milestone justifies it, not when an experiment ends.

## Where the program stands (2026-12-11)

Five experiments and five papers (2026-09-03 to 2026-11-23) established the simulator, the lesson curriculum, the
reward programme, the growing-network programme, the honest promotion rules of 0.10 and the speed baseline of
0.12.0. The reconstructed history and the graded findings are in [RESEARCH_HISTORY.md](RESEARCH_HISTORY.md) and
[FINDINGS.md](FINDINGS.md). The best cold result so far is PPO at 64 games per update (37 of 300 at four seeds);
no learner beats the imitation control after correction; no six-copy team is statistically above the population
chance line the code plays, 0.25 (three of 188 teams are observed above it at 21 of 75, and the batch64 teams
pooled sit on it, 75 of 300; the 0.207 the pages documented was wrong by the code; the erratum is approved and is
being applied by an independent agent, [docs/results/ERRATUM_2026-12.md](../../results/ERRATUM_2026-12.md)
section 7, [RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md) 2026-12-11 item 4); the
ladder's walls are beat 1 for cold learners and beat 3 for warm ones; luck accounts for 8.0 of 362 confirmation
batches (2.2 per hundred, above the paper's pre-stated one per hundred).

Experiment 6A (target-KL) is complete and a screening null at five seeds (F-078): k_strong fails, k_mild is
inconclusive. On 2026-12-11 the owner approved the four decisions of 2026-12-08 with added requirements, registered
nine exploratory questions (RQ-068 to RQ-076), fixed the release plan around 0.12.2, authorised the 7D
cross-tournament at up to four machine-hours, and opened the 0.13.0 branch for P2, P8 and P3
(RESEARCH_DECISIONS.md, 2026-12-11). No new campaign is authorised beyond these.

## Near term

| Step | What | Gate | Status |
| --- | --- | --- | --- |
| v0.12.1, audit, exp 6 design, pilot, 6A | Reliability release; the registries and critique; the experiment-6 design and its two-hour pilot (F-077); 6A, eleven cells, 22.33 h, screening null (F-078) | done | done |
| Exp 6B | Learning-rate schedules (linear, cosine) against the shared control at seeds 16, 19, 20, 21, 22; frozen manifest `exp6b_lr_schedule.yaml`; 0.12.1 | stage analysis, independent review, FINDINGS entry | running: five of ten cells complete (the five linear cells, 6.32 h); suspended by the disk guard 2026-12-09 04:48, resumed 2026-12-11 13:09; cosine_s16 running, cosine_s19 to cosine_s22 to follow, about 10 h |
| Exp 6C | The lesson-reset schedule, ten cells on 0.12.1 under its frozen manifest | same | next after 6B; about 19 h ([COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) 6.2) |
| v0.12.2 merge | With nothing running: an independent verification of the candidate (branch `release-0.12.2`, a6afdb1), then the merge, version bump and tag; reprofile on the merged tree | the gates of designs/MAINT_0122_PLAN.md 5.2; the version-mixing rule of its section 6 (discharged on the candidate: goldens byte-identical, the 300-iteration reproduction exact) | approved 2026-12-11 (item 3); between 6C and 6D |
| Exp 7D | Cross-tournament of the existing champions, up to 4 machine-hours under its own authorisation, tracked apart from the 296 h | P2, P3 and P8 independently validated; the design frozen and reviewed | approved 2026-12-11 (item 8); between 6C and 6D |
| Exp 6D | The 2 x 2 factorial, k_mild target-KL by the schedule 6B and 6C select, on seeds 23 to 30, 32 cells, entirely on 0.12.2 with fresh controls; the pre-registered selection rule stands provided the other registered conditions hold; selection for investigation is not evidence of efficacy | a statistics review before the freeze (main effects, interaction, seed blocking, interaction power, minimum meaningful effects, interval precision, corrections, outcomes, superiority against no-benefit) | approved 2026-12-11 (item 1); about 52 h, standardised estimate |
| Exp 6E | 128-game rollout batches on seeds 23 to 30, eight cells, on 0.12.2 | the 6D freeze; the same statistics review | approved; about 26 h, standardised estimate |
| v0.13.0 branch | P2 per-game and per-copy outcome data, P8 held-out seed bank, P3 cross-tournament with provenance, built now on an isolated branch with the owner's field lists; never merged into a running stage's code | independent validation of each | approved 2026-12-11 (item 7); building |
| Statistical audit | TD-036 widened to a research-wide audit by an independent methodology agent: every finding classified unchanged, strengthened, weakened, regraded, retracted, needs data or needs replication | the auditor did not write what it audits | approved 2026-12-11 (item 5) |
| Chance benchmarks and the erratum | Chance lines derived from configuration and propagated programmatically, with regression tests for other field sizes and copy counts; the chance-line erratum and run-level regrades applied by an independent agent with the full transparent history; no silent change to promotion rules | separate review; the reviewed correction package is the one push to origin authorised | approved 2026-12-11 (items 4 and 6); in progress |
| P1 architecture | A frozen champion as an opponent-pool member: architecture designed now, implementation after 6E | design review | approved 2026-12-11 (item 9) |
| 6A fail-rule note | The fail rule (an arm fails when its entire interval lies below +5 wins) documented with its timing and a sensitivity analysis | review | required 2026-12-11 (item 10); owed |
| Exp 7 design | Copy counts, self-play compositions, opponent pools, the cross-tournament | independent design review; stronger prospective screening rules than 6D's point-estimate rule | drafted, reviewed; waits on P2, P3, P8 and P1 |

## Then

| Step | What |
| --- | --- |
| Exp 7, v0.14.x | Learner copy counts; self-play compositions (frozen recent checkpoints, best-so-far copies, a historical league); opponent pools including the archetype fields; cross-tournament of every champion; generalisation to alternative opponent populations; individual, team and population performance kept apart |
| v0.15.x, curriculum | The curriculum as a subject: lesson order and granularity, adaptive promotion, stage-specific margins, remediation, retention and transfer, whether early lessons bias later behaviour; the home of RQ-071 and RQ-074 if their retrospective reads motivate cells |
| v0.16.x, reward | Sparse against dense on the fixed lessons at seeds, term interactions, potential-based shaping done right, reward hacking checks, objective against competence |
| v0.17.x, architecture | Depth, width, shape, activations, regularisation, dropout under a stochastic policy, shared against separate value networks, performance per parameter |
| v0.18.x, constructive learning | Growth against fixed size at seeds, complexification, pruning, weight inheritance, hybrid neuroevolution with gradient steps |
| v0.19.x, generalisation | Held-out seeds, terrains, sizes, shapes, resources, chaos, rules, perturbations; in-distribution against out-of-distribution |
| v0.20.x, emergent behaviour | Quantitative descriptors, clustering, trajectory and state-visitation analysis, information measures, behaviour against performance across training |
| v0.21.x, memory and planning | Only after the observation space's information limits are measured |
| v0.22.x and on | Population evolution, coevolution, novelty and quality-diversity, open-ended learning with measurable definitions first |

## How the roadmap changes

After every experiment or block the synthesis (question, observation, evidence strength, hypotheses, alternatives,
limitations, replication, contradictions, roadmap change, new questions, next experiment, infrastructure) is
recorded in [FINDINGS.md](FINDINGS.md) and [RESEARCH_STATUS.md](RESEARCH_STATUS.md), the question registry's
statuses move, and this page's tables are rewritten. Priority follows scientific importance, expected information
gain, dependency on unresolved questions, compute and engineering cost, and the power to separate competing
explanations. Exploratory and confirmatory tracks stay separate; a confirmatory arm is fixed before its data exists.
