# Research roadmap

The order of work, revised whenever evidence changes it. The question registry
([RESEARCH_QUESTIONS.yaml](RESEARCH_QUESTIONS.yaml)) is the source of truth for what is asked; this page says what
is next and why. Provisional version numbers are milestones, not promises; a release happens when an engineering
milestone justifies it, not when an experiment ends.

## Where the program stands (2026-12-12)

Five experiments and five papers (2026-09-03 to 2026-11-23) established the simulator, the lesson curriculum, the
reward programme, the growing-network programme, the honest promotion rules of 0.10 and the speed baseline of
0.12.0. The reconstructed history and the graded findings are in [RESEARCH_HISTORY.md](RESEARCH_HISTORY.md) and
[FINDINGS.md](FINDINGS.md). The best cold result so far is PPO at 64 games per update (37 of 300 at four seeds);
no learner beats the imitation control after correction at the run level; before 7D no six-copy team was statistically
above the population chance line the code plays, 0.25 (7D found one, `decay_slow_s22/ppo`, 63 of 150 on fresh seeds,
F-081b, a single policy); on the legacy bank three of 188 teams were observed above it at 21 of 75, and the batch64
teams pooled sit on it, 75 of 300 (162 of 600 = 0.270 on fresh seeds, run-level p 0.38; the 0.207 the pages documented was wrong by the code; the erratum is approved and is
being applied by an independent agent, [docs/results/ERRATUM_2026-12.md](../../results/ERRATUM_2026-12.md)
section 7, [RESEARCH_DECISIONS.md](RESEARCH_DECISIONS.md) 2026-12-11 item 4); the
ladder's walls are beat 1 for cold learners and beat 3 for warm ones; luck accounts for 8.0 of 362 confirmation
batches (2.2 per hundred, above the paper's pre-stated one per hundred).

Experiment 6: 6A screening null; 6B inconclusive on the primary, both schedules met the criterion at every seed (F-079);
6C inconclusive on the primary for both lesson schedules, every run met the criterion, decay 0.005 the earliest
(F-080); by the registered rule `decay_fast` is S\* and the 6D arms are recorded (RESEARCH_DECISIONS.md 2026-12-12);
6D is complete on 0.12.2 (2026-12-14 15:29; F-082, analyses/EXP6D_RESULTS.md): the lesson schedule reached the criterion 1,455 iterations sooner and added 4.81 solo wins (inconclusive against the 5-win margin); no arm is confirmed by rule 3.4; 6F stage 1 (the batch-by-schedule factorial on fresh seeds) was approved on 2026-12-21 and supersedes the standalone 6E. Experiment 7D, the first-pass cross-tournament, is complete (2.0 h of
its own 4 h): C2, the confirmatory test of H-071's ranking half, is inconclusive (+0.072, interval -0.029 to +0.173);
on a fresh bank 35 of 173 one-learner champions are statistically above 1/24 solo and one team above 6/24 (F-081). 6A (target-KL) is a screening null at five seeds (F-078): k_strong fails, k_mild is inconclusive. On 2026-12-11 the owner approved the four decisions of 2026-12-08 with added requirements, registered
nine exploratory questions (RQ-068 to RQ-076), fixed the release plan around 0.12.2, authorised the 7D
cross-tournament at up to four machine-hours, and opened the 0.13.0 branch for P2, P8 and P3
(RESEARCH_DECISIONS.md, 2026-12-11). No new campaign is authorised beyond these.

## Near term

| Step | What | Gate | Status |
| --- | --- | --- | --- |
| v0.12.1, audit, exp 6 design, pilot, 6A | Reliability release; the registries and critique; the experiment-6 design and its two-hour pilot (F-077); 6A, eleven cells, 22.33 h, screening null (F-078) | done | done |
| Exp 6B | Learning-rate schedules (linear, cosine) against the shared control at seeds 16, 19, 20, 21, 22; frozen manifest `exp6b_lr_schedule.yaml`; 0.12.1 | stage analysis, independent review, FINDINGS entry | done 2026-12-11 22:40 (ten schedule cells, 12.43 h): 6B inconclusive on the primary for both schedules, both met the criterion at every seed (F-079, [analyses/EXP6B_RESULTS.md](analyses/EXP6B_RESULTS.md)) |
| Exp 6C | The lesson-reset schedule (lesson decay 0.005 and 0.001), ten cells on 0.12.1 under its frozen manifest | same | done 2026-12-12 13:55 (ten treatment cells, 14.51 h): inconclusive on the primary for both arms (+3.2 and +1.4 wins, Holm p 0.41 and 0.56), every run met the criterion, decay 0.005 about 1,070 iterations sooner on the restricted mean (exploratory); S\* `decay_fast` (F-080, [analyses/EXP6C_RESULTS.md](analyses/EXP6C_RESULTS.md)) |
| v0.12.2 merge | With nothing running: an independent verification of the candidate (branch `release-0.12.2`, a6afdb1), then the merge, version bump and tag; reprofile on the merged tree | the gates of designs/MAINT_0122_PLAN.md 5.2; the version-mixing rule of its section 6 (discharged on the candidate: goldens byte-identical, the 300-iteration reproduction exact) | done 2026-12-12: merged into `main` (01d3695), tag `v0.12.2` local, not pushed |
| Exp 7D | Cross-tournament of the existing champions, up to 4 machine-hours under its own authorisation, tracked apart from the 296 h | P2, P3 and P8 independently validated; the design frozen and reviewed; the pre-run check of the power analysis (173 distinct tier-1 champions, 11 anchors) and lineage dependence | done 2026-12-12 19:48 to 21:49 (2.0 h of 4: tier 1 0.85, anchor 0.35, tier 2 0.82 under rule A): C2 inconclusive (category 4a); 35 champions above 1/24 solo and one team above 6/24 after Holm (F-081, [analyses/EXP7D_RESULTS.md](analyses/EXP7D_RESULTS.md)); the tier-2 appendix awaits review; the second pass (head to head) waits for P1 |
| Exp 6D | The 2 x 2 factorial, k_mild target-KL (target_kl 0.0145) by the lesson schedule at decay 0.005 (S\* `decay_fast`, selected 2026-12-12 over 6B's `linear` by 11.4 against 10.8 mean wins): arms `d_control`, `d_kl`, `d_sched`, `d_both`, on seeds 23 to 30, 32 cells, entirely on 0.12.2 with fresh controls; selection for investigation is not evidence of efficacy; the restricted-mean criterion time tests the 6B and 6C efficiency lead on fresh seeds | a statistics review before the freeze (main effects, interaction, seed blocking, interaction power, minimum meaningful effects, interval precision, corrections, outcomes, superiority against no-benefit) | approved 2026-12-11 (item 1); manifest frozen 2026-12-12 (sha256 f22724c3...); complete 2026-12-14 15:29 (41.46 h); 6D and 6E together about 78 h ([COMPUTE_BUDGET.md](COMPUTE_BUDGET.md) 6.4) |
| Exp 6E | 128-game rollout batches on seeds 23 to 30, eight cells, on 0.12.2 | the 6D freeze; the same statistics review | superseded 2026-12-21 by Exp 6F (the owner's decision); not launched |
| Exp 6F stage 1 | Games per update (64, 128) crossed with the rate (constant, lesson 0.005), 32 cells on the fresh seeds S4 = 39 to 46, randomised complete blocks, on 0.12.3; carries 6E's objectives | the calibration rerun, independent scientific and engineering review, the freeze ([designs/EXP6F_DESIGN.md](designs/EXP6F_DESIGN.md)) | complete 2026-12-24 (32 of 32 cells, 64.11 h active, 64.74 h elapsed; F-083, [analyses/EXP6F_RESULTS.md](analyses/EXP6F_RESULTS.md)): 128 games per update used about 33 percent more interactions to the criterion (harm established, not shown beyond 25 percent); solo wins, iterations and hours inconclusive |
| Exp 6F stage 2 (S128g) | The lesson schedule at 128 games with the decay matched per training game (0.010 per update), against S128 and S64, seeds 39 to 46 | the owner's approval of the design and of the seed and contrast plan ([designs/EXP6F_STAGE2_DESIGN.md](designs/EXP6F_STAGE2_DESIGN.md)) | designed, **awaiting approval, not authorised**; about 17 h expected, 33 h conservative (elapsed) |
| Cadence and patience follow-up (RQ-082) | Evaluation cadence and lesson patience matched by training games, independent of decay, one factor at a time (arms V, W and A) | stage 2 read; a code change and a new version | proposed only; about 34 to 60 h plus code; the batch half of curriculum stage 8, counted once |
| Curriculum-aware optimisation programme | Ten staged questions on floors, promotion resets, initial rate and decay, forced promotion and adaptive patience, stagnation detection, recovery schedules, remediation and joint adaptation (see the section below) | the owner's approval of the roadmap, its allocation and each stage's gate | draft ([designs/CURRICULUM_OPT_ROADMAP.md](designs/CURRICULUM_OPT_ROADMAP.md)); stage 1 (retrospective) done; nothing launched |
| Learning-efficiency experiment (RQ-077) | A future experiment with learning efficiency as a primary outcome (time to criterion, environment interactions, version-labelled wall clock, graduation probability, learning curves, final competence), motivated by 6B and 6C's consistent screening-grade speedups against shared controls; design motivation in [designs/EFFICIENCY_EXPERIMENT_NOTE.md](designs/EFFICIENCY_EXPERIMENT_NOTE.md) | 6D's fresh-control restricted mean read first; environment-step counting; an independently reviewed design; compute by the owner after 6D, 6E and 7D are evaluated | proposed 2026-12-12 (the owner's instruction) |
| v0.13.0 branch | P2 per-game and per-copy outcome data, P8 held-out seed bank, P3 cross-tournament with provenance, built now on an isolated branch with the owner's field lists; never merged into a running stage's code | independent validation of each | approved 2026-12-11 (item 7); building |
| Statistical audit | TD-036 widened to a research-wide audit by an independent methodology agent: every finding classified unchanged, strengthened, weakened, regraded, retracted, needs data or needs replication | the auditor did not write what it audits | done 2026-12-11: `analyses/STATS_AUDIT.md` (five auditors, a synthesiser, an adversarial critic in its section 8); applied to FINDINGS.md the same day, every original kept; see the paragraph under "How the roadmap changes" |
| Chance benchmarks and the erratum | Chance lines derived from configuration and propagated programmatically, with regression tests for other field sizes and copy counts; the chance-line erratum and run-level regrades applied by an independent agent with the full transparent history; no silent change to promotion rules | separate review; the reviewed correction package is the one push to origin authorised | approved 2026-12-11 (items 4 and 6); in progress |
| P1 architecture | A frozen champion as an opponent-pool member: architecture designed now, implementation after 6E; also the heterogeneous-slots games 7D's second pass needs for head-to-head ranking (RQ-050, RQ-066) | design review | approved 2026-12-11 (item 9) |
| 6A fail-rule note | The fail rule (an arm fails when its entire interval lies below +5 wins) documented with its timing and a sensitivity analysis | review | required 2026-12-11 (item 10); owed |
| Exp 7 design | Copy counts, self-play compositions, opponent pools, the cross-tournament | independent design review; stronger prospective screening rules than 6D's point-estimate rule | drafted, reviewed; waits on P2, P3, P8 and P1 |

## Curriculum-aware optimisation programme (draft, 2026-12-25)

Set by the owner's instruction of 2026-12-25 (RESEARCH_DECISIONS.md item 7). The question: given a curriculum with a
promotion rule, how should the learning rate, the patience, the batch and the target-KL behave, lesson by lesson, so
the learner reaches the win criterion with less experience and without carrying unmastered skills forward? The
draft is [designs/CURRICULUM_OPT_ROADMAP.md](designs/CURRICULUM_OPT_ROADMAP.md); nothing in it is adopted, frozen,
authorised or launched. Questions: RQ-079 to RQ-081 (expanded) and RQ-084 to RQ-089 (new); hypotheses H-107 to H-115.
Retrospective evidence: [analyses/RETRO_CURRICULUM_OPT.md](analyses/RETRO_CURRICULUM_OPT.md), association over
finished runs, exploratory.

| Stage | What | Cells and cost (elapsed) | Gate and status |
| --- | --- | --- | --- |
| 1 retrospective | Floors, stagnation, forced promotion and per-lesson savings on 99 existing runs | 0 h | done; still owed: per-run floor shares, the retrospective on definitions 3.1a to 3.1d, a mastery check on forced exits |
| 2 floors | Learning-rate floor (none, 1e-4) | 0 h as a stage | deferred; low value after the retrospective (3e-5 and 1e-5 floors bind only in 12 forced lessons and are dropped; a 1e-4 arm touches about 2 of 8 runs); the 1e-4 arm is folded into stage 7 |
| 3 ablation | Schedule and promotion-reset ablation including a global decay without resets, with the one shared S64 reference (8 new seeds, 47 to 54) | 24 cells, 20.6 h expected, 28.6 h conservative | proceed, if the owner approves |
| 4 sensitivity | Initial rate and half-life neighbours | 16 cells, 13.8 to 19.0 h | conditional on stage 3 |
| 5 patience and remediation | Forced promotion, adaptive patience within an absolute cap, remediation; redirected to hunt 1 passive by the retrospective | 24 cells, 20.6 to 28.6 h | conditional on its first step (kills per game from existing logs) and on a passing stagnation detector |
| 6 lesson-specific | Decay by lesson group | 0 h | deferred; low value until a response to decay is shown (stage 4); hunt 1 passive is a candidate lesson |
| 7 recovery screening | Damped cyclical, warm restarts, event-triggered restarts, partial resets, the 1e-4 floor | 24 cells, 20.6 to 28.6 h | conditional on a passing detector |
| 8 batch, target-KL, cadence | Adaptive batch and target-KL; the cadence follow-up above | 34 to 60 h as designed | deferred; low value for target-KL with the schedule on (the stop is inactive after about 100 updates into a lesson in d_both); counted once with the cadence follow-up |
| 9 integrated adaptive PPO | The owner's factorial: patience (fixed, adaptive) by schedule (standard, recovery), S64 base | 24 cells, 20.6 to 28.6 h; proposed cap 40 h, 4 h a cell | only if stages 5 and 7 each show a lever; serves as the integrated test |
| 10 independent confirmation | The adopted recipe against S64, 12 seeds each, fresh seeds, ideally on a second host | 24 cells, 20.6 to 28.6 h; reserved | only after stage 9; never spent on a lever that was only exploratory |

Decision gates: a stagnation detector must pass the three selectivity conditions (H-109) before stage 5 or 7 runs
adaptive arms; stage 9 runs only if stages 5 and 7 each help alone; stage 10 only after stage 9; every stage stops at
its conservative cost. Allocation against the shared pool: the expected total of 116.8 h fits the expected pool
(118.9 h after stage 2) with about 2 h to spare, and the conservative total (162.0 h) does not fit the conservative
pool (102.9 h), so the proposal is to hold back the stage 10 reserve, run the others in order, drop stage 4 first and
cut stage 7 to four arms if needed. Which remaining-budget figure is authoritative (135.9 h elapsed or 140.0 h
active) is the owner's decision and changes these pools (RESEARCH_STATUS.md, Awaiting the owner).

**Follow-up experiment, sample-matched cadence.** The owner asked for an experiment on evaluation cadence and
patience matched by training games or interactions, independent of decay, one factor at a time (RQ-082). It is the
batch half of stage 8 and needs a code change; it cannot be afforded alongside stages 5 to 7 and displaces them
together, which is the owner's decision.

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

**Statistical audit (2026-12-11).** The research-wide audit of F-001 to F-078 ([analyses/STATS_AUDIT.md](analyses/STATS_AUDIT.md),
decision item 5) is applied to [FINDINGS.md](FINDINGS.md): every finding carries an Audit line, and the 44 entries
whose text changed keep the registered text below as a quoted "Original" block. Tally: unchanged 30, strengthened 5,
weakened 15, regraded 8, requires replication 16, insufficient data 4, retracted 0. The grades that fell from
supported or confirmed to preliminary are F-021, F-050, F-051, F-071 and F-072 (the last two at the owner's call, with
F-016 and F-038 left supported unless the owner requires a run-level test at two seeds). The systematic problems
(audit section 3): 42 findings rest on one trained policy per cell, so no between-run inference exists for them; 13
carry a headline p-value that pools 150 to 600 games from two to eight champions as independent trials, and the
dispersion check fires in eight; 3 used the wrong chance line (0.207 for a tournament the code plays at 0.25) and 21
more quoted six-copy counts with no line at all, most of them under 0.25; 16 ran multiple comparisons uncorrected or
corrected at the game level; five rest on learning-curve slope p-values over autocorrelated series; nine read absence
of evidence as evidence of absence. What this changes for the planned work (audit section 5): 6B to 6D inherit
F-018 weakened to "best cold setting at the run level" and F-017 as requires replication, with F-012's direction
standing and F-078 unchanged (the strong arm's deficit carried by seed 21, the sensitivity decision item 10 asked
for); 6E inherits F-017 and F-012 as its dose-response premise and is the experiment that supplies the missing
run-level test; 7D inherits F-064 (no control among archetypes, so it should seat the imitation control and a
voting-brain tribute in every field), F-052 and F-070 (behaviour kinds from a sample weighted to winners) and the
regraded F-062 and F-063; experiment 7 inherits F-065 with the 0.25 line stated, F-029 (selected passers) and F-076
(the ladder's contribution to tournament strength unshown at power 0.27 to 0.42) and should pre-register a team line
per copy count from the configuration; the v0.15 curriculum inherits F-021 regraded and F-028 weakened (the cold wall
is hunt 1 passive by count); the v0.16 reward programme inherits the weakest block (F-036 to F-045 one run per cell,
F-039 and F-050 regraded, F-046 strengthened for PPO with need_gain 0, every experiment-4 sweep sharing one seed-0
control); v0.17 and v0.18 inherit six one-seed architecture findings, three requiring replication; v0.22 inherits
F-071 and F-072 at the owner's call. The 6D statistics review takes audit section 3 as its checklist. The audit's
costed replication items (section 4, at the measured 2.03 h a 64-game cell on 0.12.1) are candidates, not
commitments, and fit under the existing authorisation only: cold PPO discount 0.98/0.995/0.9975 at 64 games, four new
seeds, 12 cells, about 24 h (F-050, F-038); warm PPO without placement against the control at three new seeds, 6
cells, about 12 h (F-049); entropy 0.001 and the learning rate at 64 games against the S1 controls, 10 cells, about
20 h (F-012, F-013); cold REINFORCE at 64 games at the S1 seeds, 5 cells, about 10 h, REINFORCE cost unmeasured
(F-006, F-010); cold REINFORCE discount 0.98 against 0.999 at four new seeds, 8 cells, unmeasured (F-016); the
legality mask to 18 seeds an arm, 28 cells, about 57 h, recorded as probably not worth it (F-059, F-060); network
size, 12 short imitation and fine-tune cells, unmeasured (F-033, F-054, F-055); one GA and one NEAT cell at seed 1,
unmeasured (F-051, F-071, F-072); F-064 within 7D's four hours. Two items cost no training: re-tournamenting the
retained champions through the P2 path for a paired-by-game test, and re-ranking the saved checkpoint histories by
stage for F-015. Replication seeds must be 31 and above or come from the P8 bank (S1 is spent, S2 is reserved for 6D
and 6E). No new campaign is authorised by this paragraph (decision item 12); the sixteen findings that need
replication are carried as TD-076 in [TECHNICAL_DEBT.yaml](TECHNICAL_DEBT.yaml).
