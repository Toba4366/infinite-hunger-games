# Research-question and finding evidence audit (2026-12-26)

Lane output for the owner's mandate of 2026-12-26, items 3, 5 and 15 (RESEARCH_DECISIONS.md, top entry). Status: audit and proposal. Nothing here changes a registry, a grade or a frozen file; every grade quoted is the one currently written in FINDINGS.md, and every disposition is a proposal for the lead and the owner.

Sources read in full or parsed: [RESEARCH_QUESTIONS.yaml](../../RESEARCH_QUESTIONS.yaml) (89 questions), [HYPOTHESES.yaml](../../HYPOTHESES.yaml) (115), [FINDINGS.md](../../FINDINGS.md) (84 finding ids, grading rules 1 to 17), [EXPERIMENT_REGISTRY.yaml](../../EXPERIMENT_REGISTRY.yaml) (16 experiments), [OPEN_QUESTIONS.md](../../OPEN_QUESTIONS.md), [REPLICATION_PORTFOLIO.md](../REPLICATION_PORTFOLIO.md), [PROGRAM_ROADMAP_2027.md](../PROGRAM_ROADMAP_2027.md), [CURRICULUM_OPT_ROADMAP.md](../CURRICULUM_OPT_ROADMAP.md) (summary, stages and registry sections) and [EXP7D_CHAMPION_CONFIRMATION.md](../EXP7D_CHAMPION_CONFIRMATION.md) (sections 0 to 4).

## 0. How to read this page

- **Evidence status** uses the owner's eight terms only. Mapping from FINDINGS.md grades, applied by me and open to the lead's correction: grade *confirmed* or *supported* from an adequate single registered experiment becomes *confirmed within scope*; *independently replicated* is used only when a separate experiment on fresh seeds agrees at run level with a caveat-free design, and I found no question that clears that bar (the closest is the lesson schedule's efficiency gain, replicated only descriptively in 6F stage 1, so graded *confirmed within scope*); *preliminary* stays *preliminary* when several seeds show a direction, and becomes *requires replication* when a comparison rests on one trained policy per arm (rule 1); *unsupported* is kept and is never read as no effect; a registered screening null is *inconclusive* unless an equivalence test exists (rule 6). A question whose parts differ carries both statuses, and the counts use the first.
- **Reason not resolved** uses: *seed* (inadequate seed replication), *conf* (confounded), *unit* (wrong experimental unit), *imp* (imprecise), *narrow* (narrow configuration), *env* (environment or rules changed since), *never* (never tested).
- **Campaign** letters follow the mandate's item 4: A optimizers and update geometry; B explicit and stochastic regularization; C initialization, activation, normalization and scaling; D learning algorithms and objectives; E curriculum-aware optimization; F spatial, relational and temporal architectures; G representation learning and interpretability; H adaptation and efficiency; I generative and latent-variable modelling. S is simulator and population work; X is other (statistics, infrastructure, reproducibility). I assigned the letters from the campaign names alone, so the lead should correct them. They are unrelated to the lettered domains A to K of the registry (section 4, item 11).
- **Disposition** is a proposal. "Resolve before June 14" means an objective in section 3.1 (O-01 to O-27) is expected to move the question to a defensible status, not that it will be answered; an underpowered study does not resolve its question (item 5). No question is marked resolved. "Closed" is used only where the question is answered within its scope, retired by a rule change, or a methods fact.

## 1. Registry of research questions

Linked findings are the ids written in RESEARCH_QUESTIONS.yaml. Registry status is the `status` field as written, including where it looks stale (section 4).

| Id | Question (short) | Registry status | Linked findings | Evidence status | Why not resolved | Needed to resolve | Camp. | Disposition | Objective or reason |
|---|---|---|---|---|---|---|---|---|---|
| RQ-001 | Which method reaches a winning policy; gradient against evolution | supported | F-003, F-006, F-071 | requires replication | seed, conf (settings differ by method), env (two rule regimes) | Five seeds per method at a fixed sample budget on current rules; REINFORCE at the same batch as PPO; evolution only after the audit | D | Resolve before June 14 | O-11 |
| RQ-002 | Warm start against cold start, per method | awaiting_confirmation | F-001, F-004, F-007 | requires replication | seed, conf (settings differ by side), never (warm-PPO remedy) | Paired warm and cold cells on identical settings, 5 seeds, PPO and REINFORCE | D | Resolve before June 14 | O-11, O-10 |
| RQ-003 | Simplest method by lines of code | supported | F-005 | confirmed within scope | env (code has grown; paper 2 CSV disagrees with its text) | Zero-compute recount on current code, then close | X | Resolve before June 14 | O-05 |
| RQ-004 | Network size for the copy and the fine-tune | awaiting_confirmation | F-054, F-055, F-033 | requires replication | seed, conf (method, curriculum, imitation budget), imp | 3 or more sizes by 4 seeds, imitation budget fixed; width by depth under PPO at S64 | C | Resolve before June 14 | O-18 |
| RQ-005 | Weight initialiser (zeros, Xavier, He) | supported | F-056 | requires replication (zeros half: confirmed within scope) | seed, conf (He's early criterion stop) | Xavier against He, 5 seeds, imitation budget fixed rather than stopped at the criterion | C | Resolve before June 14 | O-18 |
| RQ-006 | Trainer settings a cold start needs (lr, entropy, batch) | supported | F-012, F-013, F-017, F-018, F-003 | preliminary | narrow (only batch replicated), seed, conf (wall clock against samples), env | Entropy by learning rate factorial at S64 on the lesson schedule, 4 to 5 seeds, samples and wall clock reported | A | Resolve before June 14 | O-15, O-13 |
| RQ-007 | Does a lesson curriculum let a cold start learn | inconclusive | F-020, F-034, F-068, F-076, F-078 | inconclusive | never (no no-curriculum control), conf | Lessons against straight-to-field at S64, equal sample budget, 5 or more seeds | E | Resolve before June 14 | O-16 |
| RQ-008 | Does the warm advantage survive the curriculum | awaiting_confirmation | F-021 | requires replication | seed, conf (settings by side) | As RQ-002 on the lesson curriculum | E | Resolve before June 14 | O-11 |
| RQ-009 | Does the curriculum help evolution (GA, NEAT) | not_supported | F-071, F-061 | unsupported | conf (known configuration defects), seed, env | After the audit: rerun with fitness and speciation fixed, 4 or more seeds | D | Resolve before June 14 | O-19 (gated on O-01) |
| RQ-010 | Lessons-trained against ladder-trained champion | inconclusive | none | inconclusive | unit (two champions), imp, env (six-copy rules retired) | Cross-play of the two kinds in the payoff matrix | S | Deferred post-June 14 | Retired six-copy regime; RQ-007's control answers the live form of the question. Revisit if the payoff matrix (O-07) shows the kinds differ |
| RQ-011 | Why warm PPO un-sharpens; does a gentler step fix it | proposed | F-011, F-014, F-015, F-004 | untested for the remedy (the phenomenon is confirmed within scope, F-011) | never | Arms from one warm start: lr 1e-4, two epochs, entropy 0, target-KL; 2 new seeds; F-015 re-rank first | A | Resolve before June 14 | O-10 |
| RQ-012 | Does fine-tuning beat the imitation teacher | not_supported | F-008, F-002 | unsupported | conf (control sits below the teacher), seed | Stronger control (RQ-058), then warm PPO and REINFORCE at 4 or more seeds | D | Resolve before June 14 | O-09, O-10 |
| RQ-013 | Is any learner at least as strong as the voting brain or the imitation control | inconclusive | F-047, F-062, F-018, F-002, F-081 | inconclusive | unit, imp, conf (control at chance) | Stronger control, effect-size criterion, seed-level statistics | S | Resolve before June 14 | O-09 |
| RQ-014 | How coarse is the criterion; judge imitation on accuracy too | supported | F-022, F-034, F-076 | confirmed within scope (luck half); accuracy gate untested | env (rules changed since), never (accuracy gate) | Accuracy gate in the stronger imitation work; luck half needs nothing | E | Resolve before June 14 | O-09 |
| RQ-015 | Six copies: correlation, and individual against team skill | deferred | F-065, F-063 | exploratory | never, conf | Same champion solo and as six copies on common seeds (7D columns exist) | S | Resolve before June 14 | O-07 |
| RQ-016 | Why cold learners hide; is hiding the reward's optimum | analyzed | F-051, F-052, F-025 | preliminary | conf, seed, never (no counterfactual at the same seed) | Reward ablation on the same seeds with a behaviour descriptor panel | D | Resolve before June 14 | O-17 |
| RQ-017 | Which generalise variant defeats a learner | inconclusive | F-021 | inconclusive | env (0.7-era six-copy data), never analysed | Per-variant reanalysis of saved data; held-out families in the generalisation grid | S | Resolve before June 14 | O-08 |
| RQ-018 | What killed the lesson run; does the fix hold | supported | F-074, F-075 | confirmed within scope | none | None (harness defect, fixed) | X | Closed | Closed within scope |
| RQ-019 | Does the same seed reproduce the same training | supported | F-066, F-009 | confirmed within scope | narrow (same machine and same worker count only; not tested across machines or worker counts) | Re-check at each release and on the frozen benchmark; a different machine or worker count would be a new test | X | Closed | Closed within scope: same machine, same worker count; becomes a release gate |
| RQ-020 | How to rank cold variants that never reach the field | proposed | F-076 | untested | never (infrastructure) | Restricted-mean and time-to-rung method, as the 6D and 6F analyses already use | X | Resolve before June 14 | O-03 |
| RQ-021 | Meaning of time measures of extended variants | inconclusive | F-075 | inconclusive | env (0.12 speed, new active against elapsed accounting) | None worth running; legacy times stay unusable (F-075) | X | Retired (superseded) | Superseded by the active-against-elapsed budget ledger; legacy times stay unusable (F-075); owner to confirm |
| RQ-022 | Simulator parameter sweeps (chaos, water threshold, Gamemaker) | deferred | none | untested | never | Open the two chaos folders; chaos and circle-speed axes of the generalisation grid | S | Resolve before June 14 | O-08, O-05 |
| RQ-023 | Does the warm GA keep the teacher's instincts | supported | F-073 | requires replication | seed (n = 1), narrow | 2 or more seeds with retention on, after the audit | D | Resolve before June 14 | O-19 |
| RQ-024 | NEAT complexification, growth rules, speciation defect | blocked | F-061 | untested after the fix (registry says blocked) | env (fix landed after the runs), never | Plain NEAT with working speciation, 2 seeds, 2,000 generations | D | Resolve before June 14 | O-19 |
| RQ-025 | Longer horizon with a bigger win bonus | inconclusive | F-037, F-053 | inconclusive | seed, conf (lesson change) | Fold into the RQ-032 design at S64 | D | Resolve before June 14 | O-14 |
| RQ-026 | Dense approach shaping | inconclusive | F-036, F-053 | requires replication | seed (one per regime) | Approach 0 against 0.5, 4 to 5 seeds, S64 | D | Resolve before June 14 | O-17 |
| RQ-027 | Can evolution learn survive with a lesson-metric fitness | not_supported | F-072, F-071 | unsupported | conf (the fitness lever was never read in voting mode, F-072), seed | Corrected fitness (unit test D1 first), 4 or more seeds | D | Resolve before June 14 | O-19 |
| RQ-028 | Do the 0.8.0 hunting lessons teach hunting | not_supported | F-023 | confirmed within scope | env (lessons since replaced) | None | E | Closed | Closed within scope |
| RQ-029 | Does the corrected hunt lesson let cold starts reach the field | inconclusive | F-024, F-025 | preliminary | seed, narrow (six copies, seed 0) | Folded into the hunt 1 passive study | E | Resolve before June 14 | O-20 |
| RQ-030 | Net2Wider growth against fixed size | awaiting_confirmation | F-057, F-058 | requires replication | seed | Grown against fixed, 4 seeds | H | Deferred post-June 14 | Gated on the width and depth result (O-18): growth at seeds is not worth running until size is shown to matter |
| RQ-031 | Per-lesson interface masks | inconclusive | F-026 | inconclusive | seed, imp (one pair) | Masked against unmasked, 4 or more seeds | F | Deferred post-June 14 | Priority 4; the arm piggy-backs on P15 flags once those exist; no result would redirect a campaign |
| RQ-032 | Horizon and GAE lambda for cold PPO | supported | F-038, F-039, F-050 | requires replication | seed (two), env (batch 16, old rules), unit (pooled counts) | Reproduce-original at S64 (TD-076), 4 new seeds; factorial after its gate | D | Resolve before June 14 | O-14 |
| RQ-033 | Can cold REINFORCE use a long horizon | supported | F-016 | preliminary | seed (two), narrow | Horizon test on REINFORCE once it learns at all | D | Deferred post-June 14 | Uninterpretable while cold REINFORCE learns nothing (F-010); follows O-12 |
| RQ-034 | Which reward terms teach which skills | inconclusive | F-040, F-042, F-043, F-047, F-048, F-049 | preliminary | seed, unit (pooled cells), conf | Reduced arm set (default, sparse, potential approach) at 4 seeds | D | Resolve before June 14 | O-17 |
| RQ-035 | Win bonus against survival tick | awaiting_confirmation | F-045 | preliminary | seed, unit (pooled) | Win 5 against 20, 5 seeds | D | Deferred post-June 14 | Direction already consistent (F-045); the sparse arm of O-17 bears on the mechanism; the roadmap's reduced arm set omits it |
| RQ-036 | Cure boring play by reward or by Gamemaker | awaiting_confirmation | F-067 | preliminary | seed, conf (tournament rules change) | Design that holds the tournament arena fixed | S | Deferred post-June 14 | Belongs with the rule-based Gamemaker baselines of the simulator expansion (mandate item 13) |
| RQ-037 | Does violence emerge; what does a kill reward buy | awaiting_confirmation | F-041 | preliminary | seed, unit (copy-on-copy kills), env | Kill 0 against 2, 3 seeds, one-learner rules, opponent-only kills | D | Resolve before June 14 | O-17 |
| RQ-038 | Injury penalty and attack-or-flee | awaiting_confirmation | F-044, F-049 | preliminary | seed, imp (2 to 14 hurt decisions) | More hurt decisions per champion; equivalence test if 'flat' is to be claimed | D | Deferred post-June 14 | Priority 4; cannot be closed as flat without an equivalence test (rule 6); descriptors from O-17 may supply the sample |
| RQ-039 | Placement bonus and stand-offs | awaiting_confirmation | F-042 | preliminary | seed (a trend) | Seeds, or leave as a trend | D | Deferred post-June 14 | Priority 4; F-049's run-level result bears on the warm half; fold into the reward descriptors later |
| RQ-040 | Forgetting and the retention panel's resolution | inconclusive | F-031, F-032 | inconclusive | imp (steps of 0.2), never (no per-lesson statistic) | Larger panel (P13) and a per-lesson retention statistic from the 88 saved matrices | E | Resolve before June 14 | O-25 |
| RQ-041 | Frozen structure or smaller mutation for the warm GA | proposed | F-073 | untested | never | A frozen-weight mask for the GA | D | Deferred post-June 14 | Needs new GA code and the audit result first (O-01); hybrid neuroevolution track |
| RQ-042 | Potential-based shaping instead of need-gain | not_supported | F-046 | preliminary | conf (need_gain), seed | Potential approach arm with need_gain kept | D | Resolve before June 14 | O-17 |
| RQ-043 | Does the legality mask help a cold start | inconclusive | F-059, F-060 | inconclusive | imp (four seeds, 300 games an arm) | About 18 seeds (about 57 h) | F | Deferred post-June 14 | Cost against value: the roadmap records 57 h as probably not worth it; report an upper bound instead and keep as a paired control |
| RQ-044 | Loot-and-recovery lesson | proposed | none | untested | never | Golden coverage, then a pilot | E | Deferred post-June 14 | Chests and inventory are approved simulator extensions (mandate item 10); loot should be redefined there first |
| RQ-045 | Does the frontier replicate at four seeds | not_supported | F-047, F-048, F-049, F-046, F-050 | inconclusive (not replicated at four seeds, F-048; not evidence of no effect) | seed, narrow, env (rules since changed) | New run-level reward evidence at fresh seeds, where the frontier standouts are retested | D | Resolve before June 14 | O-17 |
| RQ-046 | Are 0.10-rule promotions learning rather than luck | mixed | F-027, F-028 | inconclusive (historical; the 0.10 rules are retired) | env (rules superseded) | None | E | Retired (rule change) | Retired by rule change; H2 as stated (under 1 lucky pass per hundred) missed at 2.2 (F-027); no new test planned |
| RQ-047 | Is a criterion pass a tournament edge | not_supported | F-029, F-076 | requires replication | env (every schedule run now passes), seed (four passes) | Retrospective on 99 plus 64 runs; H-084 predictors | E | Resolve before June 14 | O-03 |
| RQ-048 | What does batch size buy per hour; can REINFORCE use it | supported | F-017, F-018, F-010, F-012, F-078 | preliminary | seed, narrow (64 against 128 only), conf (wall clock against samples) | 16, 32, 64 at the same seeds on current code; REINFORCE at 64 and 128 | A | Resolve before June 14 | O-13, O-12 |
| RQ-049 | Field temperament (cowards, brawlers) | awaiting_confirmation | F-064 | requires replication | seed, narrow | Archetype fields as training opponents with the champion also tested among voters | S | Deferred post-June 14 | Training-side test needs the opponent pool (RQ-064); evaluation-side is in O-08 |
| RQ-050 | Cross-tournament of champions; a distinct 64-game kind | proposed | F-070, F-081 | inconclusive (ranking half, F-081a); head-to-head untested | imp, never (head-to-head) | Payoff matrix with heterogeneous slots; more independently trained members of each kind | S | Resolve before June 14 | O-07 |
| RQ-051 | Beat-1 gate height against patience | awaiting_confirmation | F-030 | requires replication | seed, conf | Patience 250, 500, 1,000 at beat 1, 3 or more seeds | E | Resolve before June 14 | O-20 |
| RQ-052 | Do alpha spending and the 0.03 margin work | supported | F-019 | confirmed within scope | none (power with spending not tabulated) | Tabulate power with spending (zero compute) | E | Resolve before June 14 | O-05 |
| RQ-053 | Does rotating validation seeds remove window overfitting | proposed | F-035 | untested | never (no on against off pair) | Replay to test H-083 first; a paired on against off arm if the replay is ambiguous | X | Resolve before June 14 | O-04 |
| RQ-054 | Experimental unit: run or game | proposed | F-069, F-028, F-078 | confirmed within scope (a methods fact, F-069) | none (registry status stale) | Adopt and record; variance components in RQ-072 | X | Closed | Closed after a status update; seed-as-unit is the standard since 6A |
| RQ-055 | Why the cold learner fails hunt 1 passive and beat 1 | proposed | F-028, F-052 | exploratory | never (no descriptor), seed | Kills per game in hunt 1 passive from existing logs; exploration-limited against rate-limited arms | E | Resolve before June 14 | O-20 |
| RQ-056 | Does the 0.12.0 speed release change outcomes | supported | F-009 | confirmed within scope (brains covered by the goldens only) | narrow (goldens omit genetic, NEAT, others; one stall unexplained) | Equivalence check on any later behaviour-adjacent release | X | Deferred post-June 14 | Low priority, kept open: one stall unexplained and the goldens omit genetic, NEAT and other brains; equivalence holds only for the brains covered (F-009) |
| RQ-057 | Target-KL and learning-rate schedules for cold PPO | analyzed | F-078, F-079, F-080 | confirmed within scope (schedule efficiency, F-082a); inconclusive (competence; target-KL) | imp, narrow (S64, one curriculum) | Stage 3 reset ablation; fresh-seed confirmation | A | Resolve before June 14 | O-21, O-22 |
| RQ-058 | A stronger control than the imitation champion | proposed | none | untested | never | More teacher data, epochs, wider net, optionally DAgger; 5 variants by 5 seeds | D | Resolve before June 14 | O-09 |
| RQ-059 | Do six copies of a solo champion beat the voting brain | not_supported | F-063, F-081 | requires replication | seed (one champion), selection (winner's curse) | Fresh-bank replay (1,500 games), then the recipe at 8 fresh seeds | S | Resolve before June 14 | O-06, O-27 |
| RQ-060 | Heterogeneous personalities; sponsor mechanism | proposed | none | untested | never | Needs personality input and sponsor score | S | Deferred post-June 14 | New simulator features (mandate items 8, 12, 13); follows the attribute and alliance work |
| RQ-061 | Copy count at equal episodes | designed | none | untested | never | 7A pilot: 1 against 3 copies, 4 seeds | S | Resolve before June 14 | O-26 |
| RQ-062 | Copy count at equal wall clock | designed | none | untested | never | Wall-clock arm of 7A | S | Resolve before June 14 | O-26 |
| RQ-063 | Mechanism of a copy-count deficit (fratricide) | designed | none | untested | never | 7B: switch off learner-on-learner attacks | S | Deferred post-June 14 | Conditional on 7A showing a deficit; needs kill and encounter logging (instrumentation S5) |
| RQ-064 | Pool training (recent, league, archetype) | designed | none | untested | never | 7C | S | Deferred post-June 14 | Full league is about 120 h; a reduced recent-checkpoint and archetype pair can be scoped after O-26 |
| RQ-065 | Do pool-trained champions generalise to unseen fields | designed | none | untested | never | Evaluate existing champions on held-out fields; pool-trained comparison needs RQ-064 | S | Resolve before June 14 | O-08 (evaluation half only; the pool-trained half waits on RQ-064) |
| RQ-066 | Is the empirical game among champions transitive | designed | none | untested | never | Pairwise matrix | S | Resolve before June 14 | O-07 |
| RQ-067 | Exploitability of a champion | proposed | none | untested | never | Train best responses (7F) | S | Deferred post-June 14 | Trains new learners against frozen champions; depends on RQ-064 and the payoff matrix |
| RQ-068 | Progression against final competence | proposed | none | exploratory | unit (arm contrast restated), seed | Seed-blocked run-level model over 99 plus 64 runs | E | Resolve before June 14 | O-03 |
| RQ-069 | Speed against update stability | proposed | none | exploratory | never | Entropy and KL aligned at lesson boundaries, retrospective | A | Resolve before June 14 | O-03 |
| RQ-070 | Promotion criteria predict final competence | proposed | none | exploratory | imp, seed | Pre-stated pooled read; 6D and 6F as out-of-sample | E | Resolve before June 14 | O-03 |
| RQ-071 | Lesson-dependent target-KL | proposed | none | untested | never | Cells with a per-lesson target | A | Deferred post-June 14 | Target-KL main effect inconclusive and not a lever with demonstrated value; retrospective part runs in O-03 |
| RQ-072 | Seed share of between-run variation | proposed | none | untested | never | Variance components, seed as random effect | X | Resolve before June 14 | O-03 |
| RQ-073 | Update stability against retention | proposed | none | untested | never | Per-lesson retention statistic against the stability record | E | Resolve before June 14 | O-25 |
| RQ-074 | Optimiser settings at lesson boundaries | proposed | none | exploratory | narrow (6C the only instance) | Stage 3 and 4 arms | E | Resolve before June 14 | O-21 |
| RQ-075 | Schedule against target-KL: complementary, redundant or antagonistic | proposed | none | exploratory | imp, narrow (one 2 x 2, interaction exploratory by registration) | New 2 x 2 on fresh seeds | A | Deferred post-June 14 | Same reason as RQ-071; revisit if campaign A (update geometry) needs it |
| RQ-076 | Intermediate predictors of the final solo rate | proposed | none | exploratory | seed, never (no out-of-sample check) | Pre-stated list, Holm; 6D and 6F out of sample | X | Resolve before June 14 | O-03 |
| RQ-077 | Does the schedule make cold PPO more efficient | proposed | F-079, F-080 | confirmed within scope (S64; replicated descriptively in 6B, 6C, 6F stage 1) | narrow (one batch, one curriculum) | Fresh-seed confirmation with prospective criteria | A | Resolve before June 14 | O-22 |
| RQ-078 | Batch effect depends on the learning-rate schedule | proposed | F-082, F-083 | confirmed within scope (interactions harm, F-083a); inconclusive (competence, update, time) | conf (total effect, not isolated), imp | Isolate update frequency, minibatch, epochs, cadence one at a time | A | Resolve before June 14 | O-23 |
| RQ-079 | Forced promotions and mastery | proposed | F-082 | exploratory | never | Fresh-seed mastery at exit, forced against earned; patience manipulation | E | Resolve before June 14 | O-02, O-20 |
| RQ-080 | Learning-rate floor | proposed | F-082 | exploratory | never | Floor-bound update share; floor 1e-4 against none | A | Resolve before June 14 | O-02, O-21 |
| RQ-081 | Initial rate, decay and lesson-specific decay | proposed | F-082 | untested | never | Stage 4 sensitivity (global); lesson-specific only after a shared-schedule shortfall | A | Resolve before June 14 | O-15 (global part) |
| RQ-082 | Evaluation cadence and patience matched by samples | proposed | F-083 | untested | conf (F-083's total effect), never | Cadence arms V, W, A, one factor at a time | E | Resolve before June 14 | O-23 |
| RQ-083 | Why the validation window reads above the confirmation batch | proposed | F-082 | untested | never | Replay a 60-game batch on saved windows | X | Resolve before June 14 | O-04 |
| RQ-084 | Can stagnation be detected online | proposed | none | untested | never | Redesigned metric validated on 99 plus 64 runs | E | Resolve before June 14 | O-02 |
| RQ-085 | Adaptive patience within an absolute cap | proposed | none | untested | never | Stage 5 arms; conditional on O-02 passing | H | Resolve before June 14 | O-20 (conditional on O-02) |
| RQ-086 | Recovery schedules after stagnation | proposed | none | untested | never | Stage 7 arms; conditional on O-02 | H | Resolve before June 14 | O-24 (conditional) |
| RQ-087 | Remediation after a forced promotion | proposed | none | untested | never | Return to earlier lesson (P12); conditional on O-02 and O-25 | E | Resolve before June 14 | O-24 (conditional) |
| RQ-088 | Joint adaptation of rate, batch, target-KL, patience | proposed | none | untested | never | Stage 9 after each lever is isolated | H | Deferred post-June 14 | Long-term by registration: needs RQ-082, RQ-085, RQ-086 first |
| RQ-089 | Optimiser-state reset at promotion | proposed | none | untested | never | Adam moment reset with the rate reset held fixed | A | Resolve before June 14 | O-21 |

### 1.1 Counts

Evidence status of the 89 questions (the first status where a question carries two):

| Evidence status | Count |
|---|---|
| untested | 28 |
| exploratory | 10 |
| preliminary | 12 |
| confirmed within scope | 11 |
| independently replicated | 0 |
| inconclusive | 12 |
| unsupported | 3 |
| requires replication | 13 |
| total | 89 |

Disposition, and evidence status by disposition. Retired means superseded or retired by a rule change, owner to confirm; Closed means answered within scope or a methods fact:

| Evidence status | Resolve before June 14 | Deferred | Retired | Closed | Total |
|---|---|---|---|---|---|
| untested | 20 | 8 | 0 | 0 | 28 |
| exploratory | 9 | 1 | 0 | 0 | 10 |
| preliminary | 7 | 5 | 0 | 0 | 12 |
| confirmed within scope | 6 | 1 | 0 | 4 | 11 |
| independently replicated | 0 | 0 | 0 | 0 | 0 |
| inconclusive | 7 | 3 | 2 | 0 | 12 |
| unsupported | 3 | 0 | 0 | 0 | 3 |
| requires replication | 11 | 2 | 0 | 0 | 13 |
| total | 63 | 20 | 2 | 4 | 89 |

Campaign (my assignment): A 12, C 2, D 21, E 20, F 2, H 4, S 17, X 11. Campaigns B, C (beyond initialiser and width), F (beyond masks), G, H (beyond adaptive patience and growth) and I hold almost no registered question; section 3.3 lists the extensions that would populate them.

Closed (4): RQ-018, RQ-019, RQ-028, RQ-054. Retired (2): RQ-021, RQ-046, both owner to confirm. RQ-019 is closed for the same machine and the same worker count only; RQ-056 is kept open at low priority. None is closed by absence of evidence.

## 2. Findings and the mandate's item 5 criteria

Item 5 asks that weak, confounded, mis-unit, imprecise or narrow results be revisited. Criteria codes: **W** weak (one seed or one policy per arm, or no control); **C** confounded; **U** wrong unit (games or decisions pooled as independent, or a selected sample); **I** imprecise (an interval or null that cannot separate effect from none, or no equivalence test); **N** narrow (one configuration, one regime, two seeds, or a result outside its scope); **E** environment changed since (rules, code or defaults). Grades are quoted from FINDINGS.md as written. The file has 84 finding ids, F-001 to F-084; this table has 86 rows because F-039 and F-056 are shown as their halves, and the other split findings (F-024, F-028, F-034, F-081 to F-084) are one row each with the split in the grade column. FINDINGS.md's preamble tally still says 78 findings.

| Id | Current grade | Revisit | Criterion | Replication priority | One-line reason |
|---|---|---|---|---|---|
| F-001 | preliminary | yes | W C | medium | Warm against cold REINFORCE: two cells, one seed; RQ-002 pairs cover it |
| F-002 | preliminary | yes | W C | high | Warm REINFORCE not shown to beat its teacher; the control is weak (0.16 against 0.25) |
| F-003 | preliminary | yes | W E | medium | No cold start met the ladder criterion in 1,150 iterations; one seed, superseded rules; S64 changes the picture |
| F-004 | preliminary | yes | W C | high | Cold PPO above warm PPO: seed 0, settings confounded; the teacher-anchored arm tests the cause |
| F-005 | supported | yes | E | low | Lines of code on old versions; recount is free |
| F-006 | supported | yes | N E | high | PPO faster than REINFORCE at two seeds; REINFORCE never had PPO's batch (RQ-001 confound) |
| F-007 | unsupported | yes | W | medium | GA warm against cold, 2 against 0; wait for the audit |
| F-008 | unsupported | yes | W C | high | Fine-tuning beating the teacher: weak control; the project's founding question |
| F-009 | confirmed | no | - | low | Release equivalence; re-check at each release |
| F-010 | preliminary | yes | W N | high | Cold REINFORCE at 0 of 75 for batch up to 16, one seed; never given 64 games |
| F-011 | confirmed | yes | U | low | 56 warm PPO runs, six seeds; check rule 8 (shared seeds counted as units) at no cost; the remedy is a new test (RQ-011) |
| F-012 | supported | yes | C N | medium | Batch as strongest lever: direction replicated, 'strongest' rests on single-seed lr and entropy |
| F-013 | preliminary | yes | W | medium | Entropy 0.001 and lr 3e-3: one run per setting |
| F-014 | unsupported | no | - | low | Claim abandoned (no dispersion statistic) |
| F-015 | preliminary | yes | W C | high | Longer warm PPO may be worse: one trajectory; re-rank saved histories (zero compute) |
| F-016 | preliminary | yes | N E | medium | Cold REINFORCE and long horizon, two seeds; uninterpretable until REINFORCE learns |
| F-017 | preliminary | yes | W C | medium | Batch ladder at equal wall clock, seed 16; wall clock and pool efficiency entangled |
| F-018 | supported | yes | N | medium | 64 games best cold setting at four seeds; no 16-game control at the same seeds on 0.11 |
| F-019 | supported | no | - | low | Design behaviour of alpha spending |
| F-078 | supported (screening null) | yes | I | low | Target-KL did not help: a bound, not equivalence (rule 6) |
| F-079 | supported (screening null) | yes | I | low | Whole-budget decay: same |
| F-080 | supported (screening null) | yes | I N | low | Per-lesson reset on the primary: same; paired differences point both ways |
| F-020 | preliminary | yes | W C | high | Curriculum lets a cold learner graduate: no no-curriculum control exists |
| F-021 | preliminary | yes | W E | medium | Curriculum does not shorten the warm path: seed 0, old rules |
| F-022 | confirmed | no | - | low | Luck passability of the old criterion; arithmetic plus measurement |
| F-023 | confirmed | no | - | low | 0.8.0 hunting lessons; lessons since replaced |
| F-024 | split (supported within six-copy regime) | yes | N E | medium | 16 of 16 cells share two seeds (rule 8); one regime |
| F-025 | preliminary | yes | W | low | Cold REINFORCE 17 of 75 without attacking; one seed |
| F-026 | preliminary | yes | W I | low | Interface masks: one pair; no equivalence test |
| F-027 | supported | no | - | low | Luck rate under 0.10 rules; rules superseded |
| F-028 | supported / preliminary (split) | yes | E N | medium | Forced-promotion counts on 0.10 rules; the schedule era differs; central to RQ-055 |
| F-029 | supported | yes | E | medium | A pass is worth about one win in eight over luck; four passes, rules since changed |
| F-030 | preliminary | yes | W | medium | Patience is the gate at beat 1: one seed |
| F-031 | supported | yes | N | low | Slips one game short |
| F-032 | supported | yes | I | medium | Retention panel measures trends; panel too coarse (P13) |
| F-033 | preliminary | yes | W | low | 64x32 graduated fastest: one seed |
| F-034 | split (supported 0.10 side) | yes | E | low | Pre-0.10 counts not reproducible (TD-049) |
| F-035 | unsupported | yes | W | medium | Seed rotation credited without an ablation (RQ-053) |
| F-076 | preliminary | yes | W I | medium | A hunt-1-stuck learner not distinguishable in the tournament; links to RQ-013 |
| F-036 | preliminary | yes | W | medium | Dense approach term: one seed per regime |
| F-037 | unsupported (as reward effect) | yes | W C | medium | Horizon with win 10: confounded with the lesson change |
| F-038 | preliminary | yes | N E I | high | Discount hump, two seeds, batch 16; owner's item 15 horizon |
| F-039a | preliminary | yes | N E | high | Lambda 0.99 lowers wins; two seeds, interval -24.7 to +0.2 |
| F-039b | unsupported | yes | I | medium | Lambda 0.98: insufficient evidence; one run under contention |
| F-040 | contradicted | no | - | low | Endgame bonus: maximum over 61 single-seed cells; retained as a negative |
| F-041 | preliminary | yes | W U | medium | Kill reward buys hunting: one seed, copy-on-copy kills counted |
| F-042 | preliminary | yes | W | medium | Placement bonus: one seed; F-049 bears on it |
| F-043 | preliminary | yes | W | medium | Survival tick and need-gain first: one seed |
| F-044 | preliminary | yes | W I | low | Injury penalty 'flat': no equivalence test |
| F-045 | preliminary | yes | W | low | Win bonus grid: one seed |
| F-046 | confirmed (PPO) | yes | C | medium | Health-potential bad: need_gain confound; eight policies in one experiment |
| F-047 | supported | yes | N | medium | Frontier standouts: direction at run level; none beats the control |
| F-048 | supported | no | - | low | Fourth paper's standout does not replicate at four seeds |
| F-049 | supported | yes | N | medium | Warm PPO without placement above chance at five seeds, uncorrected for 22 pairs |
| F-050 | preliminary | yes | U I | high | Hump is a pooled-count result; four seeds, one carries the gap; item 15 horizon |
| F-051 | preliminary | yes | W C | high | Cold graduates are hiders: six-copy cells share seed 0; reward-induced behaviour |
| F-052 | preliminary | yes | U | medium | Eight sampled winners attack when hurt; selected sample, decisions clustered in games |
| F-053 | preliminary | yes | W | low | Far-sighted reward winner did not repeat |
| F-054 | contradicted | yes | C | medium | Width needed for imitation: a later 16-node run met the criterion; bears on the stronger baseline |
| F-055 | preliminary | yes | W | medium | Fine-tune wins against width: one seed; item 15 architecture |
| F-056a | supported (design fact) | no | - | low | Zeros never learn, by construction |
| F-056b | requires replication | yes | W | high | Xavier against He: one policy per arm; item 15 initialisation (cheap) |
| F-057 | supported | no | - | low | Net2Wider preserves the policy (KL below 1e-6) |
| F-058 | preliminary | yes | W | medium | Growth did not beat fixed 64x32: one seed; constructive finding |
| F-059 | preliminary | yes | W | low | Mask on one seed; superseded by F-060 |
| F-060 | supported | yes | I | low | Four-seed mask gap not significant; read as a bound, not no effect |
| F-061 | preliminary | yes | W C E | high | Evolution cannot learn combat lessons: speciation collapsed (defect); item 15 evolution |
| F-062 | supported | yes | E C | medium | No champion stronger than six voters: six-copy regime and weak control |
| F-063 | supported | yes | N | high | Six copies of no solo champion beat voters until batch64; item 15 individual against population |
| F-064 | preliminary | yes | W | low | Temperament fields: one seed |
| F-065 | supported (design fact) | no | - | low | A six-copy rate is a capture rate |
| F-066 | confirmed | no | - | low | Seeded reproducibility; re-check per release |
| F-067 | preliminary | yes | W | low | Faster Gamemaker kills everyone: one seed |
| F-068 | preliminary | yes | W E | low | 0.10 default cell: one seed |
| F-069 | supported | no | - | low | Methods fact about pooled tests |
| F-070 | preliminary | yes | W U | medium | 64-game champions play differently: three champions, 30 replays |
| F-071 | preliminary (scoped) | yes | C N | high | Evolution as configured: eleven seed-0 runs, known unread weights; audit first |
| F-072 | preliminary (corrected) | yes | C W | high | Survival fitness lever never applied in voting mode; one block, seed 0 |
| F-073 | preliminary | yes | W | high | Warm GA lost survive skill: one run, panels in steps of 0.2 |
| F-074 | confirmed | no | - | low | Harness defect, fixed |
| F-075 | supported | no | - | low | Legacy time measures unreliable |
| F-077 | supported (instrument check) | no | - | low | Pilot; not an outcome comparison |
| F-081 | split: a unsupported, b supported | yes | I U | high | 7D: ranking half inconclusive; the one team above 6/24 is a maximum of 173 (winner's curse); item 15 7D champion |
| F-082 | split: a supported, b supported in direction | yes | I N | high | Schedule efficiency on eight seeds; competence +4.81 not beyond the margin; 'confirmed' needs another experiment |
| F-083 | split: a supported, b unsupported, c exploratory | yes | I C | medium | 128 games cost 33 percent more interactions; a total effect, not an isolated batch effect |
| F-084 | split: a unsupported, b preliminary | yes | I C | medium | Decay per game did not close the gap; inconclusive is not equivalence; fresh-seed S128g against S128 registered |

Flagged for revisit: **70 of 86** rows (16 not flagged: F-009, F-014, F-019, F-022, F-023, F-027, F-040, F-048, F-056a, F-057, F-065, F-066, F-069, F-074, F-075, F-077). Priority across all rows: high 19, medium 33, low 34; among the flagged rows: high 19, medium 33, low 18. Flagging means the finding should be re-read against the criterion, not that it is wrong. No grade changes here; re-grading is the lead's and the owner's act.

### 2.1 The owner's item 15 list

| Item 15 topic | Findings | Assessment | Resolution path |
|---|---|---|---|
| Teacher-anchored and gentler PPO fine-tuning | F-004, F-008, F-011, F-015, F-002 | F-011 (entropy rises in 56 of 56 warm PPO runs) is the one confirmed result; the remedy is untested (RQ-011, H-019). F-015 may be a champion-selection artefact. The imitation control sits below its teacher, so any 'beats imitation' claim needs the stronger baseline first. An anchor penalty is new trainer code and needs a numbered plan. | O-09 then O-10: re-rank saved histories (0 h), four configuration arms from one warm start (about 4 h), anchor arm after code |
| Reward horizons and GAE interactions | F-016, F-038, F-039a, F-039b, F-050 | All measured at batch 16 or smaller, under older rules, at two to four seeds; F-050 shows the hump is a pooled-count result at run level. The working configuration (S64 with schedule) was never crossed with them. The audit steps (config check, outcome includes criterion hours) cost nothing. | O-14: reproduce-original at S64, 4 new seeds, discounts 0.98, 0.995, 0.9975 (TD-076 half, 6 to 9.5 h); the discount, batch and lambda factorial only after that |
| REINFORCE batch-size sensitivity | F-010, F-016, F-006, F-001 | 'PPO beats REINFORCE' is confounded with batch: PPO went to 64 games, REINFORCE stopped at 16 (0 of 75 at every size, one seed). The null is deep but not at the batch where PPO's gain began. | O-12: cold REINFORCE at 64 and 128 games, two learning rates, survive lessons, 2 seeds, PPO at 64 as in-experiment control (4 to 5 h); outcome is survival share and lesson reached |
| Reward-induced behaviour changes | F-036 to F-053 (F-040 contradicted, F-046 confounded), F-070 | The reward block is the weakest in the record: about 20 findings rest on one run per cell or on pooled games. Hiders (F-051) and attackers-when-hurt (F-052) disagree on a surface reading and need one descriptor panel on one-learner rules. | O-17: default, sparse, potential approach arms at 4 seeds (about 13 to 19 h) plus kill 0 against 2 (about 6 to 9 h), descriptors defined before launch |
| Initialization comparisons (F-056 and others) | F-056a, F-056b, F-054, F-055 | F-056a is a design fact. F-056b is one policy per arm, p 0.037 game-level, with He stopped early by the criterion. Width results (F-054 contradicted by a later 16-node run, F-055 one seed) are one seed and different methods. | O-18: Xavier against He at 5 seeds, imitation budget fixed; width by depth under PPO at S64; cheap and unblocks growth (RQ-030) |
| Constructive architecture findings | F-057, F-058, F-061 | F-057 is a design fact. F-058 (growth did not beat 64x32) is one seed; deepening untested. F-061 mixes constructive NEAT with a speciation defect. | RQ-030 deferred behind O-18; NEAT rerun in O-19 after the audit |
| Evolutionary results, F-072 corrected | F-007, F-061, F-071, F-072, F-073 | The correction is in the entry: the survival fitness was never read in voting mode, so F-072 tests a configuration other than the one named. F-071 inherits unread weights, three pairs of runs with identical first 1,000 generations, 4 elites instead of 5, and the pre-fix speciation. Do not replicate before the audit. | O-01 (D1 to D5, 0.7 h; D1 is expected to fail on today's code) gates O-19 (A0 plus A1-short, about 5 h, labelled as replicating a defective configuration; the corrected-fitness arm is separate) |
| Individual against population performance | F-062, F-063, F-065, F-081, F-070 | 7D has solo and six-copy columns for the same champions on common seeds, so a within-champion contrast exists at no cost; head-to-head strength does not, because no game seats two policies. A six-copy rate is a capture rate and six-copy kills include copies killing copies. | O-07 (payoff matrix and S6), O-26 (copy-count pilot) |
| The 7D six-copy champion (EXP7D_CHAMPION_CONFIRMATION.md) | F-081a, F-081b, F-063 | `decay_slow_s22/ppo` won 63 of 150 team games (0.420), the highest of 173; the simulated maximum with every champion at 0.25 is 52.3 wins; the model-based posterior is about 0.36; its own legacy figure is 20 of 75 (0.267). The design plays one fixed file on a new bank of 1,500 games against one pre-registered claim (above 0.30), costs under 0.25 h, and says nothing about the recipe. The portfolio's 600 to 1,000 games should yield to it. Recipe replication at eight seeds is separate. | O-06 then O-27; bank `confirmatory_T4` declared and checked disjoint before any game |
| Stronger imitation baselines | F-002, F-005, F-008, F-047, F-054, F-081 (E5) | Every 'learner beats the teacher' claim is measured against a control at 0.16 where the teacher is 0.25; five controls at chance are a weak reference. Cheapest item in the portfolio (about 1.5 h). | O-09: more teacher data, epochs, width, optionally DAgger (new trainer code, needs a plan) |

### 2.2 Top ten replication priorities

Ranked by what would change a decision or a claim, then by cost, using the portfolio's R, U and G marks where they exist and my own reading otherwise. Hours are the sources' unmeasured estimates.

| Rank | Replication | Objective | Cost and reason |
|---|---|---|---|
| 1 | Evolution implementation audit D1 to D5 (F-071, F-072, F-073, F-061; RQ-027, RQ-009, RQ-023, RQ-024) | O-01 | 0.7 h, no training; decides whether evolution results can be read at all |
| 2 | Fresh-bank replay of the 63-of-150 champion plus ten others (F-081b; RQ-059) | O-06 | under 0.4 h; tests the winner's curse with the champion fixed |
| 3 | Stronger imitation baselines (F-002, F-008, F-054; RQ-058, RQ-012, RQ-013) | O-09 | about 1.5 h; sets the bar every other comparison uses |
| 4 | Gentler and teacher-anchored PPO fine-tuning with the F-015 re-rank (F-011, F-015, F-004; RQ-011) | O-10 | about 4 h for configuration arms; anchor arm after new code |
| 5 | Horizon and GAE at the working configuration (F-038, F-039a, F-050, F-016; RQ-032) | O-14 | 6 to 9.5 h for the two-seed half, 13 to 19 h full, on the shared rule |
| 6 | Curriculum against no curriculum at equal samples (F-020, F-021; RQ-007) | O-16 | 10 to 15 h (control cost unmeasured); the central curriculum claim has no control |
| 7 | Recipe replication at eight fresh seeds with team tournaments (F-081b, F-063; RQ-059) | O-27 | 8.6 to 12.6 h; runs only if the replay interval excludes 0.25 |
| 8 | Fresh-seed confirmation of the lesson schedule and of S128g against S128 (F-082, F-084; RQ-057, RQ-077) | O-22 | 11 to 17 h for S128g against S128, plus 24 to 35 h for the schedule against constant; prospective criteria registered before the stage 2 results were read |
| 9 | Cold REINFORCE at 64 and 128 games per update (F-010, F-006, F-016; RQ-048, RQ-001) | O-12 | 4 to 5 h; removes the batch confound from the algorithm comparison |
| 10 | Xavier against He, then width by depth, at seeds (F-056b, F-055, F-054; RQ-004, RQ-005) | O-18 | 13 to 19 h plus P15 engineering; no run-level architecture result exists |

Near misses: the reward block (O-17, 19 to 28 h) has the thinnest evidence of any domain, but its arm set and behaviour definitions are not fixed; the payoff matrix (O-07, 2 to 4 h) is cheap and four domains read it, so it should run early whatever its replication rank.

## 3. The finite catalogue

### 3.1 Existing objectives to resolve before June 14, 2027

**27 objectives** cover **63 registered questions** (every question marked 'Resolve before June 14' in section 1; a question may be served by two objectives). Hours follow one shared rule: cold PPO, lesson schedule, 64 games per update, 1.0 h expected and 1.5 h conservative per run (6F orchestrator-ledger medians: S64 0.85 h, n=8; S128 1.35 h; C64 1.87 h; C128 3.57 h) plus 210 s (0.06 h) cooldown per run. Where an objective used another figure (older warm-cell, REINFORCE and imitation runs, games-only work) the basis note says so; O-23's hours are those of EXP6G_MECHANISM_DESIGN.md. The low ends sum to about 274 h and the high ends to about 435 h, before the optional 43.5 h per promoted 6G arm and the 24 to 35 h of O-22(b). The historical 118.95 h is no longer a cap (mandate item 2) and about 170 days remain, but I have not tested these against machine concurrency or the review each experiment needs; that is the lead's feasibility work. O-23, O-20, O-21 and O-24 are the four most expensive; O-20 and O-24 depend on S1 (O-02).

| Obj. | Objective | Questions | Hours | Source or gate |
|---|---|---|---|---|
| O-01 | Evolution implementation audit D1 to D5; F-072 correction text | RQ-009, 023, 024, 027, 041 (gate) | 0.7 | EVOLUTION_INVESTIGATION.md; portfolio 2.5 |
| O-02 | S1 stagnation metric redesign; mastery of forced exits; floor-bound update shares (retrospective) | RQ-079, 080, 084 | 0 | CURRICULUM_OPT_ROADMAP stage 1; gates O-20, O-24 |
| O-03 | Retrospective package: progression, stability, promotion criteria, variance components, predictors, restricted-mean ranking, criterion pass against competence | RQ-020, 047, 068, 069, 070, 072, 076 | 0 | owner's 2026-12-11 questions; seed-blocked models |
| O-04 | Window-against-batch replay (H-083), then a rotate-on against rotate-off pair only if needed | RQ-053, 083 | 0 to 12.5 | pair cost is my estimate; basis: replay 0; optional pair is 8 runs at 1.06 to 1.56 h |
| O-05 | Legacy zero-compute tasks: line-of-code recount, alpha-spending power tabulation, chaos folders opened | RQ-003, 022, 052 | 0 | small scripts |
| O-06 | Fresh-bank replay of the 63-of-150 champion and ten more | RQ-059 | 0.4 | EXP7D_CHAMPION_CONFIRMATION |
| O-07 | Payoff matrix (heterogeneous slots), individual against population (S2, S6) | RQ-015, 050, 066 | 2 to 4 | roadmap rank 3; needs P1 |
| O-08 | Generalisation grid on existing champions: held-out arena, resource, participant, hazard and opponent families; the five generalise variants | RQ-017, 022, 065 (evaluation half) | 2 to 6 | roadmap rank 4; needs P17, S4 |
| O-09 | Stronger imitation baselines and control, with an accuracy gate | RQ-012, 013, 014, 058 | 1.5 | portfolio 2.6 |
| O-10 | Gentler and teacher-anchored PPO fine-tuning | RQ-002, 011, 012 | 4.5 to 8 | portfolio 2.1; basis: warm cells about 0.5 h (older figure, no S64 measure), 8 cells plus cooldown |
| O-11 | Method by start matrix at 5 seeds (warm and cold; PPO, REINFORCE, imitation) on current rules | RQ-001, 002, 008 | 11 to 16 | my estimate; basis: 5 seeds of cold PPO S64 at 1.06 to 1.56 h, plus warm PPO, survive-lesson REINFORCE and imitation at older figures |
| O-12 | Cold REINFORCE at 64 and 128 games per update | RQ-048 (REINFORCE half) | 4 to 5 | portfolio 2.3; basis: 8 REINFORCE cells at about 0.4 h plus 2 PPO controls, with cooldown |
| O-13 | Batch ladder 16, 32, 64 at the same seeds on current code | RQ-006, 048 | 8 to 10 | my estimate; basis: 64-game cells 1.06 h each; 16- and 32-game cells unmeasured on current code |
| O-14 | Horizon, GAE and discount at S64 (TD-076 half first) | RQ-025, 032 | 6 to 19 | portfolio 2.2; basis: 6 runs (2-seed half) 6.4 to 9.4 h; 12 runs (full) 12.7 to 18.7 h |
| O-15 | Entropy by learning rate; initial rate and decay sensitivity (stage 4) | RQ-006, 081 | 17 to 25 | CURRICULUM_OPT_ROADMAP stage 4; basis: stage 4, 16 runs at 1.06 to 1.56 h |
| O-16 | Lessons against straight-to-field control at equal samples | RQ-007 | 10 to 15 | my estimate; basis: 5 schedule runs 5.3 to 7.8 h plus 5 control runs; control cost unmeasured, C64 (1.87 h) used as proxy |
| O-17 | Reward block: default, sparse, potential approach; kill 0 against 2; descriptors | RQ-016, 026, 034, 037, 042 | 19 to 28 | roadmap domain D; portfolio 2.4; basis: 12 runs for sparse, potential and default arms plus 6 kill runs, at 1.06 to 1.56 h |
| O-18 | Initialisation (Xavier, He) and width by depth under PPO | RQ-004, 005 | 13 to 19 | roadmap domain E; basis: 12 width-by-depth runs at 1.06 to 1.56 h; Xavier against He is minutes per imitation run plus fine-tune; P15 engineering extra |
| O-19 | Evolution rerun after the audit: GA and NEAT cold and warm, corrected fitness, working speciation | RQ-009, 023, 024, 027 | 5 to 9 | portfolio 2.5; gated on O-01 |
| O-20 | Hunt 1 passive: exploration, patience, adaptive patience (stage 5) | RQ-029, 051, 055, 079, 085 | 25 to 38 | CURRICULUM_OPT_ROADMAP stage 5; conditional on O-02; basis: stage 5, 24 runs at 1.06 to 1.56 h (roadmap said 11.8 to 28.6) |
| O-21 | Schedule against reset ablation, floor, Adam-state reset (stage 3) | RQ-057, 074, 080, 089 | 25 to 38 | CURRICULUM_OPT_ROADMAP stage 3; basis: stage 3, 24 runs at 1.06 to 1.56 h (roadmap said 11.8 to 28.6) |
| O-22 | Fresh-seed confirmation, two parts: (a) S128g against S128 (the registered possible replication; whether the decay clock matters); (b) schedule against constant at S64 for the efficiency claim. Covers no batch mechanism other than the decay clock | RQ-057, 077 | 11 to 17 | portfolio 2.7; basis: part (a) S128g against S128 at 8 fresh seeds, 1.35 h plus cooldown, conservative at 1.5 times; part (b) schedule against constant adds 24 to 35 h (S64 1.06 h, C64 1.93 h each) unless shared with the 6G stage 3 or roadmap stage 10 S64 references |
| O-23 | Batch mechanisms per designs/EXP6G_MECHANISM_DESIGN.md, one factor at a time: stage 1 update frequency (U2g, with S64, S128, S128g references and the behaviour gate); stage 2 epochs (E2, E8), cadence (EV), patience in samples (P, one run), KL conditional; stage 3 fresh-seed confirmation of at most two promoted factors and their stack. Gradient variance by diagnostics only. Not covered: minibatch size (M512), the 32-game dose arm, lesson-specific batch, and interactions before stage 3. Screening is exploratory by registration | RQ-078, 082 | 64 to 95 | CURRICULUM_OPT_ROADMAP stage 8; basis: screening per EXP6G_MECHANISM_DESIGN.md: stage 1 U2g about 25 h, stage 2 E2, E8, EV, P about 38 h, 63.6 h expected and 95.2 h conservative in training hours plus cooldown (about 68.1 h and 99.7 h wall clock with about 0.1 h setup and tournament overhead per run); stage 3 confirmation adds 43.5 h for one promoted arm |
| O-24 | Recovery schedules and remediation (stage 7) | RQ-086, 087 | 25 to 38 | CURRICULUM_OPT_ROADMAP stage 7; conditional on O-02, O-25; basis: stage 7, 24 runs at 1.06 to 1.56 h (roadmap said 11.8 to 28.6) |
| O-25 | Larger retention panel and per-lesson retention statistic | RQ-040, 073 | 1 to 2 | roadmap domain C (P13); hours are my estimate |
| O-26 | Copy-count pilot (7A, reduced) | RQ-061, 062 | 10 to 15 | roadmap rank 11 |
| O-27 | Recipe replication at eight fresh seeds, team tournaments | RQ-059 | 8.6 to 12.6 | portfolio 2.8 step (ii); basis: 8 runs at 1.06 to 1.56 h plus 8 x 150 team games |

Narrowed scope inside this list (nothing dropped): RQ-065's pool-trained comparison waits on RQ-064 (deferred); RQ-081's lesson-specific decay is held until a shared-schedule shortfall is shown (mandate 2026-12-25 item 7); RQ-085, RQ-086 and RQ-087 run only if the redesigned stagnation metric passes its selectivity conditions, and if it fails that is itself the answer to RQ-084, not a reason to drop them silently.

### 3.2 Deferred after June 14, with reason

20 registered questions.

| Id | Question | Evidence status | Reason for deferral |
|---|---|---|---|
| RQ-010 | Lessons-trained against ladder-trained champion | inconclusive | Retired six-copy regime; RQ-007's control answers the live form of the question. Revisit if the payoff matrix (O-07) shows the kinds differ |
| RQ-030 | Net2Wider growth against fixed size | requires replication | Gated on the width and depth result (O-18): growth at seeds is not worth running until size is shown to matter |
| RQ-031 | Per-lesson interface masks | inconclusive | Priority 4; the arm piggy-backs on P15 flags once those exist; no result would redirect a campaign |
| RQ-033 | Can cold REINFORCE use a long horizon | preliminary | Uninterpretable while cold REINFORCE learns nothing (F-010); follows O-12 |
| RQ-035 | Win bonus against survival tick | preliminary | Direction already consistent (F-045); the sparse arm of O-17 bears on the mechanism; the roadmap's reduced arm set omits it |
| RQ-036 | Cure boring play by reward or by Gamemaker | preliminary | Belongs with the rule-based Gamemaker baselines of the simulator expansion (mandate item 13) |
| RQ-038 | Injury penalty and attack-or-flee | preliminary | Priority 4; cannot be closed as flat without an equivalence test (rule 6); descriptors from O-17 may supply the sample |
| RQ-039 | Placement bonus and stand-offs | preliminary | Priority 4; F-049's run-level result bears on the warm half; fold into the reward descriptors later |
| RQ-041 | Frozen structure or smaller mutation for the warm GA | untested | Needs new GA code and the audit result first (O-01); hybrid neuroevolution track |
| RQ-043 | Does the legality mask help a cold start | inconclusive | Cost against value: the roadmap records 57 h as probably not worth it; report an upper bound instead and keep as a paired control |
| RQ-044 | Loot-and-recovery lesson | untested | Chests and inventory are approved simulator extensions (mandate item 10); loot should be redefined there first |
| RQ-049 | Field temperament (cowards, brawlers) | requires replication | Training-side test needs the opponent pool (RQ-064); evaluation-side is in O-08 |
| RQ-056 | Does the 0.12.0 speed release change outcomes | confirmed within scope (brains covered by the goldens only) | Low priority, kept open: one stall unexplained and the goldens omit genetic, NEAT and other brains; equivalence holds only for the brains covered (F-009) |
| RQ-060 | Heterogeneous personalities; sponsor mechanism | untested | New simulator features (mandate items 8, 12, 13); follows the attribute and alliance work |
| RQ-063 | Mechanism of a copy-count deficit (fratricide) | untested | Conditional on 7A showing a deficit; needs kill and encounter logging (instrumentation S5) |
| RQ-064 | Pool training (recent, league, archetype) | untested | Full league is about 120 h; a reduced recent-checkpoint and archetype pair can be scoped after O-26 |
| RQ-067 | Exploitability of a champion | untested | Trains new learners against frozen champions; depends on RQ-064 and the payoff matrix |
| RQ-071 | Lesson-dependent target-KL | untested | Target-KL main effect inconclusive and not a lever with demonstrated value; retrospective part runs in O-03 |
| RQ-075 | Schedule against target-KL: complementary, redundant or antagonistic | exploratory | Same reason as RQ-071; revisit if campaign A (update geometry) needs it |
| RQ-088 | Joint adaptation of rate, batch, target-KL, patience | untested | Long-term by registration: needs RQ-082, RQ-085, RQ-086 first |

### 3.3 Newly emerging extensions, post-June 14

These are not registered questions. They are the unregistered placeholders of PROGRAM_ROADMAP_2027.md section 7 (RQ-NEW-A to RQ-NEW-L), the gaps in campaigns B, C, F, G, H and I, and the mandate's simulator expansion. None is scheduled or authorised; all are marked post-June 14 unless the lead decides otherwise. RQ-NEW-A to RQ-NEW-D overlap O-07 and O-08 and would be the same work if registered; whether to register them is the lead's decision.

| Extension | Source | Campaign | Note |
|---|---|---|---|
| RQ-NEW-A held-out arena families | PROGRAM_ROADMAP 7 | S | absorbed by O-08 if registered |
| RQ-NEW-B observation noise, dropout, delay | PROGRAM_ROADMAP 7 | S, G | needs the S4 wrapper; partly O-08 |
| RQ-NEW-C participant count and chance line | PROGRAM_ROADMAP 7 | S | partly O-08 |
| RQ-NEW-D individual competence predicts population competence | PROGRAM_ROADMAP 7 | S | absorbed by O-07 (S6) |
| RQ-NEW-E behaviour descriptors and reproducible clusters | PROGRAM_ROADMAP 7 | G | needs P10, P18 |
| RQ-NEW-F predictability of the next outcome from perception (memory, temporal reasoning) | PROGRAM_ROADMAP 7 | F | P19; recurrent brain only if the gap is large |
| RQ-NEW-G interactions among optimiser, architecture, curriculum, opponent population | PROGRAM_ROADMAP 7 | H | after O-17, O-18 results |
| RQ-NEW-H pruning of trained champions | PROGRAM_ROADMAP 7 | H, G | P16 |
| RQ-NEW-I evolution failure is method or defect | PROGRAM_ROADMAP 7 | D | same as O-01; register once |
| RQ-NEW-J league transitivity over checkpoints | PROGRAM_ROADMAP 7 | S | needs O-07, P6 |
| RQ-NEW-K resource scarcity and circle speed against attack share | PROGRAM_ROADMAP 7 | S | narrows RQ-022 |
| RQ-NEW-L empirical game structure by kind | PROGRAM_ROADMAP 7 | S, G | from O-07, no new games |
| Explicit and stochastic regularisation (dropout, weight decay, noise) | mandate item 4, campaign B | B | no registered question; the roadmap says no regularisation result exists |
| Activation, normalisation and scaling studies | mandate item 4, campaign C | C | no registered question beyond RQ-004, RQ-005 |
| Generative and latent-variable modelling | mandate item 4, campaign I | I | no registered question |
| Quality-diversity and hybrid neuroevolution | PROGRAM_ROADMAP J | D, S | waits on O-01 |
| Attributes, perception beliefs, storage and chests, biomes, alliances, sponsors and Gamemakers | mandate items 8 to 13 | S | versioned simulator extensions; fixed-policy and retrained-policy evaluations; current environment kept as the frozen benchmark |
| Flagship agent and benchmark tiers | mandate item 16 | S | outside the question registry |

Totals: 27 objectives (covering 63 questions) before June 14; 20 questions deferred; 2 retired; 4 closed; 63 + 20 + 2 + 4 = 89 of 89. Separately, 18 extension lines after June 14.

## 4. Inconsistencies found in the registries (for the lead)

1. **Statuses that contradict the grades they cite.** RQ-001 (supported) cites F-003 and F-071 (preliminary). RQ-005 (supported) rests on F-056b, which requires replication. RQ-006 (supported) cites F-013 (preliminary). RQ-048 (supported) has audit category preliminary. RQ-016 (analyzed, audit category answered) rests on F-051 (preliminary), and OPEN_QUESTIONS.md lists it under 'new opportunity'. RQ-032 (supported, answered) cites F-038, F-039a and F-050 (preliminary) and F-039b (unsupported). RQ-033 (supported) cites F-016 (preliminary). RQ-009 and RQ-027 (not_supported, answered) rest on F-071 and F-072 (preliminary; F-072's lever was never applied, so 'not supported' there describes an inactive lever).
2. **'not_supported' on hypotheses reads as evidence of no effect.** H-080 (target-KL improves efficiency) is not_supported, but F-078 is a screening null with a bound and no equivalence test (rule 6). H-100 (a learning-rate schedule improves efficiency) is still `untested` although F-079, F-080 and F-082a answer it. H-004 and H-005 are not_supported on F-007 (unsupported) and F-004 (preliminary, confounded).
3. **Stale question statuses.** RQ-050 is `proposed` although 7D ran and F-081 exists. RQ-054 is `proposed` at priority 1 although seed-as-unit has been the standard since 6A and F-069 is a supported methods fact. RQ-077 is `proposed` although 6D (F-082a) ran its confirmatory form. RQ-078 and RQ-082 carry an update note of 2026-12-25 and do not mention stage 2 (F-084a and F-084b now exist in FINDINGS.md). RQ-024 is `blocked` on a rerun the portfolio now schedules. RQ-061 to RQ-067 are `designed` for experiment 7, which has no experiment-registry entry beyond 7D.
4. **RQ-059 and H-082 stay `not_supported` although F-081b says one named team is above 6/24** (63 of 150, Holm p 0.0013). The owner left this unchanged on 2026-12-12; it is a choice, not an error, but it should be named when the confirmation (O-06) reports.
5. **Findings with no question.** F-077 and F-084 (a and b, now in FINDINGS.md) still appear in no RQ `findings` list; re-checked 2026-12-26. They bear on RQ-078, RQ-082 and RQ-057.
6. **Parent ids cited after splits.** RQ-005 cites F-056 and RQ-032 cites F-039; H-009, H-010 and H-046 still cite F-039 or F-056 (FINDINGS.md's own consistency review, item (h)). RQ-078 and RQ-082 cite F-083 and F-082 parents rather than their a, b and c halves.
7. **RQ to hypothesis links disagree in both directions.** HYPOTHESES.yaml keys H-088 to RQ-004, H-087 to RQ-037, H-084 to RQ-047, H-085 and H-086 to RQ-050, H-083 to RQ-053, and H-104, H-105, H-113 to RQ-057; none appear in those questions' `hypotheses` lists. RQ-066 lists H-071 (keyed to RQ-050), RQ-074 lists H-100 (keyed to RQ-057), RQ-083 lists H-083 (keyed to RQ-053). RQ-070 and RQ-076 hold strings such as 'H-084 (keyed to RQ-047)' that are not ids. H-102 and H-103, about target-KL main effects, sit under RQ-075, a question about interaction.
8. **Dangling experiment ids.** RESEARCH_QUESTIONS.yaml cites 33 sub-row ids (EXP-1.1 to EXP-5b.3) and EXP-7A, 7B, 7C, 7E, 7F; EXPERIMENT_REGISTRY.yaml has 16 entries at the level of EXP-1 and so on, and none for experiment 7 beyond 7D. The portfolio's nine proposed registry entries were never applied. Registry entries carry no list of the questions they serve (the field `serves` appears in some entries only).
9. **EXPERIMENT_REGISTRY.yaml still contradicts itself on 6F (re-checked).** EXP-6F-S2 is correct (complete, results accepted 2026-12-26, F-084a and F-084b listed), but the parent EXP-6F still reads 'complete (stage 1); stage 2 designed, not authorised', lists only F-083, and EXP-6E is `superseded` with no findings.
10. **OPEN_QUESTIONS.md is out of date.** Its text says 'Forty questions ... plus nine (RQ-068 to RQ-076)'; its tables hold 18 preliminary questions where the registry has 20; RQ-061 to RQ-067 and RQ-078 to RQ-089 are absent from the tables and RQ-077 to RQ-089 appear only in prose.
11. **Two lettering schemes.** The registry's domains A to K (B 24, C 17, G 10, D 10, F 9, E 5, A 4, J 4, K 3, H 3, I none) differ from the mandate's campaigns A to I, which mean different things. The roadmap's domain I (memory and temporal reasoning) has no registered question.
12. **Placeholder ids.** PROGRAM_ROADMAP_2027.md uses RQ-NEW-A to RQ-NEW-L (unregistered) beside RQ-NEW-1 to RQ-NEW-6, which became RQ-084 to RQ-089; CURRICULUM_OPT_ROADMAP.md uses H-NEW-n for what became H-104 to H-115. A reader meets two sets of 'NEW' ids.
13. **FINDINGS.md preamble is stale.** The tally 'over the 78 findings' predates F-079 to F-084 (84 ids now). Sixteen entries the audit classed 'requires replication' still read 'preliminary' (consistency review item (a), still open). F-060 is graded 'supported' for a same-direction non-significant result, which a reader may take as no effect. F-054 is 'contradicted' on a within-run criterion although the rules reserve the word for a run-level reversal.
14. **Portfolio and confirmation design disagree on sample size.** REPLICATION_PORTFOLIO.md 2.8 plans 600 to 1,000 replay games and says it must be reconciled with EXP7D_CHAMPION_CONFIRMATION.md, which plans 1,500 on a new bank and one pre-registered claim. The reconciliation was not written, and the portfolio still says the confirmation file 'was not present'.
15. **Thin hypothesis coverage.** HYPOTHESES.yaml holds 115 entries but none keyed to RQ-020, RQ-021, RQ-084 onward beyond H-109 to H-115; RQ-068 to RQ-076 carry only the hypotheses added later (H-083 to H-087, H-101 to H-106).

## 5. What this audit did not do

- It did not re-read run folders or recompute any statistic. Every status and grade is read from the registries and designs, so a registry error is carried here unless a cross-check above caught it.
- It did not read RESEARCH_STATUS.md, COMPUTE_BUDGET.md, TECHNICAL_DEBT.yaml, EVOLUTION_INVESTIGATION.md, EXP7D_RESULTS.md or the stage 2 design in full; the evolution facts are quoted from the replication portfolio, which quotes them.
- Hours follow the shared rule in section 3.1; O-10, O-11, O-12, O-13, O-16 and O-25 mix in older or unmeasured figures as their basis notes say, and the portfolio itself puts its figures at plus or minus 50 percent.
- The mapping of grades to the owner's eight evidence terms, the campaign letters and the dispositions are proposals. No question is marked resolved and no finding is re-graded.
- Feasibility against June 14 (concurrency, cooldown, reviews, writing) is not assessed here.
