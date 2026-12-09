# Research roadmap

The order of work, revised whenever evidence changes it. The question registry
([RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml)) is the source of truth for what is asked; this page says what
is next and why. Provisional version numbers are milestones, not promises; a release happens when an engineering
milestone justifies it, not when an experiment ends.

## Where the program stands (2026-12-07)

Five experiments and five papers (2026-09-03 to 2026-11-23) established the simulator, the lesson curriculum, the
reward programme, the growing-network programme, the honest promotion rules of 0.10 and the speed baseline of
0.12.0. The reconstructed history and the graded findings are in [RESEARCH_HISTORY.md](RESEARCH_HISTORY.md) and
[FINDINGS.md](FINDINGS.md). The best cold result so far is PPO at 64 games per update (37 of 300 at four seeds);
no learner beats the imitation control after correction; every six-copy team sits at or under the population
chance line; the ladder's walls are beat 1 for cold learners and beat 3 for warm ones; luck accounts for 8.0 of 362
confirmation batches (2.2 per hundred, above the paper's pre-stated one per hundred).

## Near term

| Step | What | Gate | Status |
| --- | --- | --- | --- |
| v0.12.1 | Reliability: pool thread safety, stall detection and diagnostics, parent-death handling, graceful shutdown, targeted cleanup, atomic artefacts and completion markers, variant-level resume, incomplete-run detection, golden coverage for GA, NEAT, imitation, self-play, the missing lessons and pool reuse, a manifest-driven orchestrator | independent reviews, golden gate unchanged, full suite | released and pushed |
| Audit | Reconstructed history, question and hypothesis registries, findings, debt, open questions; independent critique; literature review | critic's findings resolved | done |
| Exp 6 design | Statistical design with sample sizes from measured variance, held-out policy, resource plan, two-machine-hour pilot | independent design review | reviewed |
| Exp 6 pilot | Four arms of cold PPO at 64 games, 150 + 300 iterations, seed 16: control, target-KL, cosine, lesson | within the two-hour cap | done, F-077 |
| Exp 6 | 6A target-KL; 6B schedules; 6C promotion reset; 6D interactions; 6E larger rollout batches; one lever per stage, samples and wall clock both reported | owner approves the resource plan | 6A complete (screening null), 6B running next |
| v0.12.2, maintenance | Orchestrator progress watchdog, `Ballot.winner` and `field_knowledge` speedups under the equivalence proof, `tournament_from_champions.py` column fix | gates in designs/MAINT_0122_PLAN.md section 5.2 | planned, decision before 6B |
| Exp 7 design | Copy counts, self-play compositions, opponent pools, the cross-tournament | independent design review | drafted, reviewed; prerequisites P2, P3, P1 first |
| v0.13.x | Whatever experiment 6 needs that the pilot shows missing (anytime-valid confirmation, rotating held-out panels, per-lesson patience) | reviews | planned |

## Then

| Step | What |
| --- | --- |
| Exp 7, v0.14.x | Learner copy counts; self-play compositions (frozen recent checkpoints, best-so-far copies, a historical league); opponent pools including the archetype fields; cross-tournament of every champion; generalisation to alternative opponent populations; individual, team and population performance kept apart |
| v0.15.x, curriculum | The curriculum as a subject: lesson order and granularity, adaptive promotion, stage-specific margins, remediation, retention and transfer, whether early lessons bias later behaviour |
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
