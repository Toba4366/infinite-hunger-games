# Owner decision package, December 2026

**Date:** 2026-12-26. **Author:** the knowledge-management lane. **Status:** proposals for the owner. Nothing here changes a registry, a grade, a frozen file or the simulator specification; each recommendation takes effect only when the owner accepts it and the lead records it in RESEARCH_DECISIONS.md.
**Origin:** RESEARCH_DECISIONS.md, entry "2026-12-26, later", item 7.

## Summary

This package answers item 7 in two parts. Part A takes every research question that the evidence audit (matrix/rq_evidence_audit.md) proposed to retire, close or defer: 2 retirements (RQ-021, RQ-046), 4 closures (RQ-018, RQ-019, RQ-028, RQ-054) and 20 deferrals (RQ-010, 030, 031, 033, 035, 036, 038, 039, 041, 043, 044, 049, 056, 060, 063, 064, 067, 071, 075, 088), 26 in all. Each gets its own entry with the question text, motivation, evidence, reason, supersession, coverage elsewhere, consequences of removal and a recommendation. In line with the owner's instruction, this package recommends that RQ-021 and RQ-046 stay active with a narrowed scope, and that RQ-056 stay open with named triggers and a review date instead of an open-ended deferral. It also recommends that two further deferrals (RQ-035, RQ-043) be re-examined because removal would lose a cheap measurement, and it lists which of the remaining deferrals have a real trigger. No question is recommended for retirement. The package also states how completion is counted so that no status change can raise a percentage. Part B lists 23 open simulator v2 decisions (the 20 in section 13 of SIMULATOR_V2_SPEC.md plus 3 raised inline), each with options, a recommendation, implementation considerations and scientific consequences, and treats the owner's design decisions as fixed constraints. Two open items conflict with those constraints (chest recovery, B-21, and the form of central-supply chests, B-22) and are resolved in the constraints' favour. Part B ends with the simulator infrastructure that does not depend on any open question and can proceed now.

## Decision table

| Id | Topic | Recommendation |
| --- | --- | --- |
| A-01 | RQ-021 meaning of legacy time measures | Keep active, narrowed to a zero-compute reanalysis of legacy times |
| A-02 | RQ-046 are 0.10-rule promotions learning rather than luck | Keep active, narrowed to the lucky-pass rate under current rules |
| A-03 | RQ-056 effect of the 0.12.0 speed release | Defer with named triggers and a review date (2027-03-01); not permanent |
| A-04 | RQ-010 lessons against ladder champion | Defer; trigger is the payoff matrix (O-07) |
| A-05 | RQ-018 what killed the lesson run | Close within scope |
| A-06 | RQ-019 same seed, same training | Close within scope; keep as a release gate |
| A-07 | RQ-028 0.8.0 hunting lessons | Close within scope |
| A-08 | RQ-030 Net2Wider growth | Defer; trigger is O-18 width and depth result |
| A-09 | RQ-031 per-lesson interface masks | Defer; trigger is the P15 flags |
| A-10 | RQ-033 cold REINFORCE long horizon | Defer; trigger is O-12 (REINFORCE learns at all) |
| A-11 | RQ-035 win bonus against survival tick | Keep active at low cost, folded into O-17 as a seed-level arm |
| A-12 | RQ-036 cure boring play by reward or Gamemaker | Defer; trigger is rule-based Gamemaker baselines (M9) |
| A-13 | RQ-038 injury penalty and attack-or-flee | Defer; trigger is O-17 descriptor sample |
| A-14 | RQ-039 placement bonus and stand-offs | Defer; fold into reward descriptors after O-17 |
| A-15 | RQ-041 frozen structure for the warm GA | Defer; trigger is the genetic audit (O-01) |
| A-16 | RQ-043 legality mask | Keep active as an upper-bound report; no 57 h run |
| A-17 | RQ-044 loot-and-recovery lesson | Defer; trigger is chests merged (M5) and loot redefined |
| A-18 | RQ-049 field temperament | Defer; trigger is RQ-064 opponent pool |
| A-19 | RQ-054 experimental unit | Close after status update |
| A-20 | RQ-060 heterogeneous personalities, sponsor mechanism | Defer; trigger is M1 attributes and M8 sponsors |
| A-21 | RQ-063 fratricide mechanism | Defer; trigger is a copy-count deficit in 7A |
| A-22 | RQ-064 pool training | Defer; trigger is the 7A outcome (O-26); scope a reduced pair |
| A-23 | RQ-067 exploitability | Defer; trigger is RQ-064 and the payoff matrix |
| A-24 | RQ-071 lesson-dependent target-KL | Defer; trigger is the O-03 retrospective |
| A-25 | RQ-075 schedule against target-KL | Defer; trigger is the 6D 2 x 2 result |
| A-26 | RQ-088 joint adaptation | Defer by registration; trigger is RQ-082, 085, 086 |
| B-01 | Scope before June 14 | Fixed core M0, M1, M2, M8, M12; rest post-June 14 |
| B-02 | First attribute set | Strength, intelligence, body size; endurance with climate |
| B-03 | Intelligence cost and benefit | Perception and memory only |
| B-04 | Correlation default | R(S,B) = 0.4 plus a mandatory R = 0 control |
| B-05 | Belief model priority | B0, B1, B2, B4 first; B5, B7 on evidence |
| B-06 | Drowning and heavy loads | Move-success penalty only in the first release |
| B-07 | Item death drops | Accept, behind its own sub-flag |
| B-08 | Chest numbers | Keep 6 found and calibrate; no supply-share target yet |
| B-09 | Full-chest rule scope | Owner rule fixed for unclaimed stocked chests; owned-chest extension kept as a flagged proposal |
| B-10 | Information in alliances | Both arms, as specified; `send` action in learned arm |
| B-11 | Public reputation | Not in first release |
| B-12 | Endgame with alliances | Keep single survivor; team win as a separate later config |
| B-13 | Entertainment definitions | Accept proxies with the disclaimer |
| B-14 | Human study | Not in this program |
| B-15 | Performance gate | Keep 2 percent; compiled backend allowed as prerequisite |
| B-16 | Versioning identifier | Accept `hg-env-1.0` and hash-derived `hg-env-2.<n>` |
| B-17 | Flagship tier increments | Accept +1 z, `favourite`, found chest, favourable biome as proposals to be reviewed |
| B-18 | Retrained-policy compute | Charge to the owning campaign; flagship tiers draw on the item 16 budget |
| B-19 | Sleep state | Leave out |
| B-20 | Empty carried chests | Keep empty containers; central supply gets stocked unclaimed chests (see B-22) |
| B-21 | Chest recovery and redeployment cap | Disable recovery by default; chests stay consumable |
| B-22 | Form of central-supply chests (inline) | Stocked, unclaimed, deployed chests, emptied before moving |
| B-23 | Alliance dissolution when fewer than three are alive (inline) | Keep, and report the consequence |

How completion is counted: the registry has 89 questions. Closed, deferred and retired questions stay in the denominator of every completion figure, and a deferral or closure is reported as its own category, never as progress toward "resolved". Only the owner's acceptance of a question as answered within scope counts as closed, and closed is not the same as replicated. The audit itself followed this: it marks no question resolved and has 0 questions as independently replicated.

---

# Part A. Research-question retirements, closures and deferrals

## Reading this part

Each entry lists: the exact question text from RESEARCH_QUESTIONS.yaml; the original motivation; the existing evidence (finding grades as written in FINDINGS.md, experiment ids); why the audit proposed the change; supersession; coverage elsewhere; consequences of removal; a recommendation. Objective ids (O-nn) are those of the June 14 roadmap as quoted by the audit. Dates proposed here are proposals for the owner, not commitments.

Options for each entry use the owner's four dispositions: keep active, keep with narrowed scope, defer with a named trigger and date, retire.

## A.1 The three questions the owner named

### A-01. RQ-021 (audit proposal: retire as superseded)

- **Question.** "What do the criterion-time and seconds-per-iteration numbers of extended variants mean, given swap thrash and shared cores?"
- **Motivation.** Experiments 1 and 2 ran through swapping; one lambda cell ran at 33 s per iteration under contention. Hypothesis H-031.
- **Existing evidence.** F-075, grade supported: time-based measures of extended variants are unreliable in experiments 1 and 2. Experiments EXP-1.1, EXP-2.1, EXP-4.8, EXP-5.2. Sources named in the registry: the full-methods README limitations, the lessons-methods paper sections 3.6 and 4.3, and horizon/lambda_cells.csv. The registry gap reads "no corrected iteration rate computed". OPEN_QUESTIONS.md row for RQ-021 asks for the median healthy iteration time per variant from the saved series and a contended flag in cost tables. Status: inconclusive, priority 4.
- **Why retirement was proposed.** The new active-against-elapsed budget ledger records compute honestly from now on, and F-075 already says the legacy times are unusable.
- **Superseded by another question.** Not by a registered question. The ledger is an accounting method, not a question; it answers the future half only.
- **Covered elsewhere.** Future time measures are covered by the ledger and by the wall-clock-against-samples arms of RQ-006 and RQ-048 (O-13, O-15). The meaning of the legacy numbers is covered nowhere.
- **Consequences of removal.** The legacy time columns in the first two papers and in any cost table would lose the only registered item that asks for a corrected rate. Without it nothing would require the contended flag the OPEN_QUESTIONS row asks for. Scientific cost is small but real: a reader could cite a contended 33 s iteration as a cost.
- **Recommendation: keep active with narrowed scope.** Narrow the question to the one piece of work it still names: compute the median healthy iteration time per variant from the saved series and flag contended runs. This needs no new compute (the series are saved). Closure trigger: the corrected table exists and the lessons-methods paper and the horizon CSV carry the flag. Do not retire; retirement would not improve any measurement, and it would be a status change that looks like progress.

### A-02. RQ-046 (audit proposal: retire by rule change)

- **Question.** "Are promotions under the 0.10 bars learning rather than luck?"
- **Motivation.** Fifth-paper hypothesis 2 (H-066); the analyst's note asked for attempts, confirmations and expected lucky passes per lesson.
- **Existing evidence.** F-027, grade supported: luck accounts for 8.0 of 362 confirmation batches passed in experiment 5 (2.2 per hundred), above the paper's pre-stated threshold of one per hundred; 9,502 windows, 5.7 lucky passes expected on beat 1 (from the registry notes). F-028, grade supported: the cold learner is forced most often on hunt 1 passive (32 of 44) and then beat 1 (22 of 44). Experiment EXP-5.3; analysis script experiments/analyze_promotions.py. Status: mixed; follow-up RQ-051. The audit records the evidence status as inconclusive and historical.
- **Why retirement was proposed.** The 0.10 rules are retired, so a new experiment on them has no use. H2 as stated was missed (2.2 against under 1 per hundred).
- **Superseded by another question.** Partly by RQ-047 (is a criterion pass a tournament edge), RQ-070 (promotion criteria predict final competence), RQ-079 (forced promotions and mastery), and RQ-051 (gate height against patience). None asks the luck-rate question under current rules.
- **Covered elsewhere.** The retrospective in O-03 (99 plus 64 runs) and O-20 touch promotion quality, but they predict competence; they do not report a lucky-pass rate.
- **Consequences of removal.** The one measured lucky-pass rate (2.2 per hundred) is the reference any new promotion rule must be compared with. A retired question would leave F-027 and F-028 linked to a closed id and would orphan the luck diagnostic that RQ-051, RQ-070 and RQ-079 need as a covariate.
- **Recommendation: keep active with narrowed scope.** Keep the question, mark the 0.10-rule result as final within its scope (hypothesis missed, F-027), and re-aim the open part at the current rules: report expected lucky passes per lesson and per batch from the saved windows of the 99 plus 64 runs. This is zero compute and feeds RQ-070 and RQ-079 directly. If the owner prefers a clean registry, the alternative is to close the historical question as answered within scope and register a successor question for the current rules; this package prefers narrowing because it keeps the F-027 link intact.

### A-03. RQ-056 (audit proposal: deferred post-June 14, low priority, kept open)

- **Question.** "Does the 0.12.0 speed release change any training outcome, and what caused the one unexplained stall?"
- **Motivation.** The charter's exactness gate. Hypothesis H-079.
- **Existing evidence.** F-009, grade confirmed: release 0.12.0 changes no simulation or PPO outcome and speeds a 16-game, 6-worker iteration 3.13 times. CHANGELOG 0.12.0 Measured: 117 games and 3 PPO records with 0 differing fields; 5.16 to 1.65 s. Release report sections 06 to 11: one stall in eleven invocations, 22 clean since. Goldens in tests/golden/baseline.json. Gaps: the goldens omit genetic, NEAT, imitation, self-play, five combat lessons, the fine curriculum and six-worker runs; the stall was not reproduced. No registered experiment. Status: supported; audit status: confirmed within scope, for the brains the goldens cover only.
- **Why deferral was proposed.** The question is low priority for the June 14 objectives and nothing in the roadmap depends on it.
- **Superseded by another question.** No.
- **Covered elsewhere.** The golden gate in tests/golden guards the covered brains on every release. The PyTorch backend (approved in the owner's entry) and simulator v2 milestone M0 (which needs a byte-identical all-flags-off check) both rest on the same equivalence claim for the uncovered brains.
- **Consequences of removal or open-ended deferral.** The equivalence claim would stay silently limited to the brains the goldens cover, and two approved changes (the PyTorch backend and simulator v2) are about to rely on it. An unexplained stall with no named trigger could recur in a long run with no owner for the diagnosis.
- **Recommendation: defer with named triggers and a date, not permanently.** The question should be answered before it is relied upon. Proposed triggers: (1) extend the goldens to the uncovered brains and configurations before the PyTorch backend is merged or v2 M0 is merged, whichever is first; (2) any second stall, which starts a diagnosis the same day; (3) a review date of 2027-03-01 at which the owner either accepts the golden extension as done or re-plans it. The golden extension is engineering of about a few days and uses no research compute.

## A.2 Closures proposed by the audit (4)

### A-05. RQ-018 (proposed: closed within scope)

- **Question.** "What killed the lesson run, and does the fix hold?"
- **Motivation.** The 60-hour experiment-2 run was killed by the kernel before its tournament.
- **Evidence.** F-074, grade confirmed (a showcase recording kept per iteration was a harness defect, and the fix held); F-075 grade supported. EXP-2.1, EXP-2.3, EXP-2.4. Status: supported.
- **Why closure.** Answered; the defect is fixed and later runs completed.
- **Superseded by:** none.
- **Covered elsewhere:** the harness is checked on every later long run.
- **Consequences of closure.** None identified; a recurrence would be a new defect.
- **Recommendation: close within scope.**

### A-06. RQ-019 (proposed: closed within scope)

- **Question.** "Does the same seed reproduce the same trainer, across runs and across code versions?"
- **Motivation.** Needed before any cross-run comparison.
- **Evidence.** F-066 grade confirmed (seeded training reproducible across runs and code versions); F-009 grade confirmed. EXP-1, EXP-2, EXP-4.4, EXP-5b.0. Status: supported. The audit's scope note: same machine, same worker count only; a different machine or worker count would be a new test.
- **Why closure.** Answered within a stated scope.
- **Superseded by:** none.
- **Covered elsewhere:** the reproducibility gates required before registered launches (6G entry) cover it for registered runs.
- **Consequences of closure.** If it is closed without the scope written in, a reader could assume cross-machine reproducibility, which was never tested.
- **Recommendation: close within scope, and write the scope into the closure.** Record it as a release check, not as a finished question. A cross-machine check, if ever wanted, is a new question.

### A-07. RQ-028 (proposed: closed within scope)

- **Question.** "Do the 0.8.0 hunting lessons (kills per copy against a bar of 0.5) teach hunting?"
- **Motivation.** The user's observation on day one of experiment 3 that the opponent seemed too far away.
- **Evidence.** F-023 grade confirmed (the lessons could not be passed by hunting, an arithmetic and measurement result). EXP-3.1, EXP-3.2. Status: not_supported.
- **Why closure.** The lessons were replaced; the arithmetic shows they could not teach what they were meant to.
- **Superseded by:** RQ-029 (does the corrected hunt lesson let cold starts reach the field), which is active.
- **Covered elsewhere:** folded into O-20 (the hunt 1 passive study).
- **Consequences of closure.** None identified; the live question is carried by RQ-029.
- **Recommendation: close within scope.**

### A-19. RQ-054 (proposed: closed after a status update)

- **Question.** "Is the experimental unit the training run or the game, and are the pooled tests valid given that 75 games share one champion?"
- **Motivation.** The charter's standard; every pooled frontier test treats 300 games as independent.
- **Evidence.** F-069 grade supported (a methods fact: pooled tests treated 300 games from four champions as independent); F-028 and F-078 cited. EXP-4.3, EXP-5.3, EXP-5b.1. Registry status proposed (stale).
- **Why closure.** Seed is the unit since 6A; the registry status is behind the practice.
- **Superseded by:** none; RQ-072 (seed share of between-run variation) carries the quantitative follow-up.
- **Covered elsewhere:** seed-as-unit is the standard since 6A and the O-03 variance-components work (RQ-072).
- **Consequences of closure.** None, provided the closure points to RQ-072 for variance components and to F-069 for the pre-6A pooled results that remain pooled.
- **Recommendation: close after the status update.**

## A.3 Deferrals proposed by the audit (20, with RQ-056 above)

Entries below give the same fields in a compact form. "Trigger" is the named condition proposed for reopening; "date" is a proposed review point (after the June 14, 2027 deadline unless stated).

### A-04. RQ-010

- **Question.** "Is a champion trained through the lessons stronger in the tournament than one trained through the opponent ladder?" Motivation: second-paper hypothesis 4 (H-017).
- **Evidence.** No linked finding. EXP-1.1, EXP-2.1. Status inconclusive; depends on RQ-050. Unit problem: two champions only.
- **Why deferred.** The six-copy ladder regime is retired; RQ-007's no-curriculum control answers the live form.
- **Superseded by:** Partly by RQ-007 (the live form of the question) and RQ-050.
- **Covered elsewhere:** The payoff matrix (RQ-050, RQ-066, O-07).
- **Consequences.** The lessons-against-ladder comparison would exist only as a cell of the payoff matrix, not as a registered contrast.
- **Recommendation: defer.** Trigger: the payoff matrix shows the two kinds differ. Date: review at the O-07 report.

### A-08. RQ-030

- **Question.** "Does a network that grows between lessons (Net2Wider from 16 units) learn as well as one starting at (64, 32), and does growth preserve what was learned?" Motivation: fourth-paper question 2 (progressive-neuroevolution brief). H-042, H-043.
- **Evidence.** F-057 supported (growth preserves the policy), F-058. EXP-4.2, EXP-4.1. Status awaiting_confirmation. Needs seeds.
- **Why deferred.** Growth at four seeds is not worth running until O-18 shows size matters.
- **Superseded by:** None.
- **Covered elsewhere:** RQ-004 (network size, O-18) covers whether size matters; growth itself is covered nowhere.
- **Consequences.** The preservation half (F-057) stays established; the learning-as-well half stays unreplicated.
- **Recommendation: defer.** Trigger: O-18 shows a size effect. Date: review at the O-18 report.

### A-09. RQ-031

- **Question.** "Does hiding the inputs and actions a lesson does not need (per-lesson interface masks) change what a cold learner becomes?" Motivation: fourth-paper question 3; masked lessons shipped in 0.8.0 (H-044).
- **Evidence.** F-026 preliminary (no change on one pair). EXP-4.5, EXP-4.1. Status inconclusive. Priority 4.
- **Why deferred.** No result would redirect a campaign; the arm piggy-backs on the P15 flags.
- **Superseded by:** None.
- **Covered elsewhere:** Architecture campaign F (interface structure) if it adds the flags; otherwise nowhere.
- **Consequences.** Masks stay an untested option; also relevant to simulator v2, where observation blocks are masked per lesson (null-block control, section 2.5 of the simulator spec).
- **Recommendation: defer.** Trigger: P15 flags exist, or the first v2 retrained study needs masks. Date: review when M2 merges.

### A-10. RQ-033

- **Question.** "Can cold REINFORCE use a longer discount horizon?" Motivation: the horizon sweep ran both cold learners (H-048).
- **Evidence.** F-016 preliminary (two seeds, same direction at every long discount). EXP-4.3. Status supported.
- **Why deferred.** Uninterpretable while cold REINFORCE learns nothing (F-010).
- **Superseded by:** None.
- **Covered elsewhere:** RQ-032 covers the horizon for PPO (O-14); O-12 asks whether REINFORCE can learn at all; the REINFORCE horizon is covered nowhere.
- **Consequences.** The horizon question for REINFORCE stays open.
- **Recommendation: defer.** Trigger: O-12 shows cold REINFORCE learns at all. Date: review at the O-12 report.

### A-11. RQ-035

- **Question.** "Does a bigger win bonus relative to the survival tick turn evasion into aggression (the survival-against-victory frontier)?" Motivation: the reward brief's Pareto grid (H-052).
- **Evidence.** F-045 preliminary (at one seed, the warm REINFORCE team won fewer games at the larger win bonus). EXP-4.4, EXP-5.3. Priority 3. Needs win 5 against 20 at 5 seeds.
- **Why deferred.** Direction is already consistent, and the roadmap's reduced reward arm set omits it.
- **Superseded by:** None.
- **Covered elsewhere:** The sparse arm of O-17 bears on the mechanism but does not vary the win bonus; RQ-045 covers the frontier as a whole.
- **Consequences.** The only registered reward-scale question on survival against victory would be lost; the frontier result (RQ-045) is the headline reward question.
- **Recommendation: keep active, folded into O-17 as one extra pair of arms** if the descriptor panel is already running (marginal cost is two arms at the seeds already scheduled). If O-17 is capped, defer with trigger "O-17 finished and a descriptor panel exists", date at the O-17 report.

### A-12. RQ-036

- **Question.** "Is boring play better cured by changing the tribute's reward or by a more impatient Gamemaker?" Motivation: the reward brief's spectacle question; the slow Gamemaker circle is a recorded default (H-053).
- **Evidence.** F-067 preliminary (a faster Gamemaker kills every tribute including the imitation control; one seed). EXP-4.4. Status awaiting_confirmation.
- **Why deferred.** The design needs the tournament arena held fixed, which belongs to the rule-based Gamemaker baselines of simulator expansion.
- **Superseded by:** None.
- **Covered elsewhere:** Simulator spec section 8 (rule-based Gamemaker, entertainment proxies), once built.
- **Consequences.** None until institutions exist; changing a default would also need the owner's decision (planning gate).
- **Recommendation: defer.** Trigger: M9 and M11 merged. Date: review at that merge.

### A-13. RQ-038

- **Question.** "Does the size of the injury penalty set the attack-or-flee choice when hurt?" Motivation: the reward brief's P(attack given health, weapon advantage, field size) measure (H-056).
- **Evidence.** F-044 preliminary (nothing moved between -0.5 and -3; the 0 to -0.5 step matters), F-049. EXP-4.4, EXP-5.3. Hurt decisions: 2 to 14 per champion.
- **Why deferred.** Cannot be closed as flat without an equivalence test (grading rule 6); descriptors from O-17 may supply the sample.
- **Superseded by:** None.
- **Covered elsewhere:** The O-17 behaviour descriptor panel, partly.
- **Consequences.** A null could be misread as "flat" if the question is dropped without the equivalence test.
- **Recommendation: defer.** Trigger: O-17 descriptors give enough hurt decisions per champion. Date: review at the O-17 report.

### A-14. RQ-039

- **Question.** "Does the placement bonus discourage perpetual stand-offs without changing wins?" Motivation: draws were common for hiders (H-057).
- **Evidence.** F-042 preliminary (without the placement bonus the warm REINFORCE team fell below six-voter parity; cold PPO unchanged). EXP-4.4. Status awaiting_confirmation.
- **Why deferred.** Priority 4; F-049 bears on the warm half.
- **Superseded by:** None.
- **Covered elsewhere:** Reward descriptors from O-17, later.
- **Consequences.** The placement-bonus trend stays a trend.
- **Recommendation: defer.** Trigger: O-17 report. Date: review at that report.

### A-15. RQ-041

- **Question.** "Would frozen structure (as in Cascade-NEAT) or smaller mutation steps protect a warm genetic start from forgetting?" Motivation: fourth-paper 4.1 (H-060).
- **Evidence.** F-073 preliminary (the warm GA lost the teacher's survive skill within a thousand generations; one seed). EXP-4.6. Status proposed; depends on RQ-023.
- **Why deferred.** Needs new GA code and the audit result first.
- **Superseded by:** None.
- **Covered elsewhere:** RQ-023 (warm GA retention, O-19) covers the problem; the frozen-structure remedy is covered nowhere.
- **Consequences.** The hybrid neuroevolution track stays untested; the genetic methods audit stays the gate.
- **Recommendation: defer.** Trigger: O-01 audit result and O-19 complete. Date: review at O-19.

### A-16. RQ-043

- **Question.** "Does the legality mask help a cold start?" Motivation: built in 0.9.0, off by default; fifth-paper hypothesis 6 (H-062).
- **Evidence.** F-059 preliminary (the mask took cold PPO up the whole ladder on one seed; not replicated at four seeds), F-060. EXP-5.4, EXP-5b.2. Status inconclusive. Priority 3. The audit's estimate: about 18 seeds, 57 h.
- **Why deferred.** Cost against value: 57 h is probably not worth it.
- **Superseded by:** None.
- **Covered elsewhere:** Nothing covers it; the mask stays a paired control.
- **Consequences.** A feature that is on a single positive seed would remain without an interval.
- **Recommendation: keep active as a cheap upper-bound report, not a 57 h run.** Compute, from the four existing seeds and 300 games per arm, the largest effect compatible with the data and report it. Defer the large design with trigger "an architecture or interface campaign (F) wants the mask as a default", date at that decision. This keeps the question honest without a compute spend.

### A-17. RQ-044

- **Question.** "Does the fine curriculum's loot-and-recovery lesson change what a cold learner learns?" Motivation: built in 0.9.0 and never run (fourth-paper 4.5, H-063).
- **Evidence.** None. Status proposed. Needs golden coverage, then a pilot.
- **Why deferred.** Chests and inventory are approved simulator extensions, and loot should be redefined there first.
- **Superseded by:** None.
- **Covered elsewhere:** Simulator spec section 5 (inventory, chests), once built; the v1 lesson has no other cover.
- **Consequences.** If the v1 loot lesson were run first, it would measure a mechanic about to be replaced. Note: the owner's constraints on chests (no crafting; consumable deployment resources) govern the redefinition.
- **Recommendation: defer.** Trigger: M4 and M5 merged. Date: review at the M5 merge.

### A-18. RQ-049

- **Question.** "Does the field's temperament (cowards, brawlers) change what is learned?" Motivation: fifth-paper hypothesis 7; the block brain's presets (H-070).
- **Evidence.** F-064 preliminary (one seed: cold PPO met the criterion against a coward field and never met a hunting bar against a brawler field). EXP-5.5. Depends on RQ-050.
- **Why deferred.** The training-side test needs the opponent pool (RQ-064); the evaluation side is in O-08.
- **Superseded by:** None.
- **Covered elsewhere:** The evaluation side is in O-08; the training side is covered nowhere until RQ-064 exists.
- **Consequences.** The temperament result stays a one-seed observation.
- **Recommendation: defer.** Trigger: RQ-064 pool exists. Date: review after 7A (O-26).

### A-20. RQ-060

- **Question.** "Does a heterogeneous population of learned personalities (an aggression, caution, showmanship input), or a sponsor mechanism that pays entertaining play in resources, produce more realistic or more varied tribute strategy than one shared optimised policy?" Motivation: the reward brief (sponsors as the bridge between spectacle and survival; train heterogeneous personalities). No hypothesis is registered.
- **Evidence.** None. Status proposed; depends on RQ-015 and RQ-034.
- **Why deferred.** New simulator features (heterogeneous agents, sponsors, institutions).
- **Superseded by:** None.
- **Covered elsewhere:** Simulator spec sections 3 (attributes) and 8 (sponsors), once built.
- **Consequences.** This is the registry's home for two of the owner's stated research directions; it must not lapse. Do not retire.
- **Recommendation: defer, with trigger M1 and M8 merged and a date of review at the M8 merge.** Consider splitting it into a personality question and a sponsor-rule question when it reopens, so each has its own evidence.

### A-21. RQ-063

- **Question.** "If six copies in one arena learn worse than one copy in six arenas at equal episodes, is the mechanism fratricide, resource competition, or correlated experience (a low effective sample count)?" Motivation: the brief's block B and gradient-cosine diagnostic (H-092, H-093).
- **Evidence.** None. EXP-7B designed. Depends on RQ-061.
- **Why deferred.** Conditional on 7A showing a deficit; needs kill and encounter logging.
- **Superseded by:** None.
- **Covered elsewhere:** RQ-061 and RQ-062 (7A) measure whether a deficit exists, not its mechanism; the mechanism is covered nowhere.
- **Consequences.** None if 7A finds no deficit; if 7A finds one, this question is the mechanism and must open at once.
- **Recommendation: defer.** Trigger: 7A (RQ-061, RQ-062) shows a copy-count deficit. Date: review at the 7A report.

### A-22. RQ-064

- **Question.** "Does one learner per arena trained against a field that includes frozen recent checkpoints, a historical league, or block-program archetypes reach a higher standardised solo win rate than one trained against 23 voting brains?" Motivation: the brief's block C and league proposal (H-094 to H-096).
- **Evidence.** None. EXP-7C designed. Depends on RQ-061.
- **Why deferred.** A full league costs about 120 h; a reduced recent-checkpoint and archetype pair can be scoped after O-26.
- **Superseded by:** None.
- **Covered elsewhere:** O-26 (7A) scopes it; the evaluation half of RQ-065 is in O-08; the training half is covered nowhere.
- **Consequences.** RQ-049, RQ-065 (pool-trained half) and RQ-067 all wait on it, so its deferral gates three other questions. It is the most consequential deferral in this list.
- **Recommendation: defer with a scoped successor.** Trigger: 7A report. Date: scope the reduced pair within two weeks of the 7A report, and decide at that point whether it fits before June 14.

### A-23. RQ-067

- **Question.** "How much of a champion's solo win rate does a fresh learner trained against it remove (exploitability), and does pool training reduce the loss?" Motivation: Gleave 2020; LITERATURE_REVIEW.md item 14.11 (H-099).
- **Evidence.** None. EXP-7F proposed. Depends on RQ-064.
- **Why deferred.** Trains new learners against frozen champions and depends on RQ-064 and the payoff matrix.
- **Superseded by:** None.
- **Covered elsewhere:** Not covered; the payoff matrix (O-07) measures ranking, not exploitability.
- **Consequences.** The flagship (item 16) claims robustness to unseen opponents; exploitability is the strongest test of that claim, so its absence weakens the robustness evidence for the flagship.
- **Recommendation: defer.** Trigger: RQ-064 result and payoff matrix. Date: review at the flagship freeze, and state in the flagship report that exploitability was not measured if it has not run.

### A-24. RQ-071

- **Question.** "Does a target-KL threshold that varies by lesson, or adapts to the lesson's natural four-pass KL scale, improve on the fixed threshold 6A used, which stopped a different share of the work on each rung?" Motivation: the owner's exploratory question of 2026-12-11 (no hypothesis registered).
- **Evidence.** None. EXP-6A measured the mechanism it names. Depends on RQ-057. Only F-078 concerns target-KL: grade "supported as a screening null" (target-KL stopping at two levels did not improve the 64-game cold PPO learner at five seeds, and the strong level stalled the ladder). F-079 and F-080 are learning-rate schedule results (screening nulls on the primary), not target-KL results. The word "inconclusive" below comes from the audit's reason column and the registry notes, not from a finding grade.
- **Why deferred.** Target-KL is not a lever with demonstrated value; the retrospective part runs in O-03.
- **Superseded by:** None.
- **Covered elsewhere:** The O-03 retrospective, and RQ-057 under O-21 and O-22.
- **Consequences.** This is the owner's own question. Deferral is justified only because the main effect is inconclusive; a positive 6D target-KL result would reopen it at once.
- **Recommendation: defer.** Trigger: the 6D target-KL main effect is positive or the O-03 retrospective shows the stop share varies by lesson. Date: review at the 6D report.

### A-25. RQ-075

- **Question.** "Are a learning-rate schedule and a target-KL stop complementary for cold PPO (they address different failure modes and their effects add or more than add), redundant (both cap the step and one suffices), or antagonistic?" Motivation: the owner's exploratory question of 2026-12-11 (H-101 to H-103).
- **Evidence.** None. 6A and 6B (running); 6C and 6D planned. 6D's 2 x 2 is the registered interaction test (exploratory by registration).
- **Why deferred.** Same reason as RQ-071.
- **Superseded by:** None.
- **Covered elsewhere:** The 6D 2 x 2 factorial estimates the interaction (exploratory by registration).
- **Consequences.** If the 6D 2 x 2 runs, the interaction is already estimated, so deferral costs nothing there; it only defers a new factorial.
- **Recommendation: defer.** Trigger: the 6D interaction estimate is large enough to matter, or campaign A needs it. Date: review at the 6D report.

### A-26. RQ-088

- **Question.** "After each lever is isolated, do rate, batch, target-KL and patience adapt jointly better than the best single-lever recipe, and is the interaction positive?" Motivation: the owner's long-run aim (RESEARCH_DECISIONS.md item 7 of 2026-12-25; CURRICULUM_OPT_ROADMAP.md section 6; H-114).
- **Evidence.** None. EXP-6D, EXP-6F bear indirectly. Depends on RQ-082, RQ-085, RQ-086.
- **Why deferred.** Long-term by registration: it needs the single-lever results first.
- **Superseded by:** None.
- **Covered elsewhere:** Each single lever is covered by RQ-057, RQ-078, RQ-082, RQ-085 and RQ-086; the joint question is covered nowhere.
- **Consequences.** None before its prerequisites exist.
- **Recommendation: defer, as registered.** Trigger: RQ-082, RQ-085 and RQ-086 each have a result. Date: review at the last of those.

## A.4 Summary of Part A

| Recommendation | Count | Entries |
| --- | --- | --- |
| Keep active | 2 | A-11 (RQ-035, folded into O-17), A-16 (RQ-043, as an upper-bound report) |
| Keep with narrowed scope | 2 | A-01 (RQ-021), A-02 (RQ-046) |
| Defer with named triggers and a date | 18 | A-03, A-04, A-08, A-09, A-10, A-12, A-13, A-14, A-15, A-17, A-18, A-20, A-21, A-22, A-23, A-24, A-25, A-26 |
| Close within scope | 4 | A-05, A-06, A-07, A-19 |
| Retire | 0 | none |

Totals 26. The two entries where deferral costs the most scientifically are RQ-064 (it gates three other questions) and RQ-060 (it is the home of two owner priorities); both are deferred only with explicit triggers.

---

# Part B. Simulator v2 decision package

## Reading this part

Source: SIMULATOR_V2_SPEC.md, section 13 (questions Q1 to Q20) and three questions raised inline in the specification (B-21 to B-23). Effort bands are those of section 12 of the specification: S about a day, M 2 to 4 days, L 1 to 2 weeks, XL over 2 weeks. All costs are design estimates until milestone M0's benchmark exists. Every parameter value in the specification is flagged for independent review.

## Fixed constraints (not options)

These are the owner's decisions, recorded in RESEARCH_DECISIONS.md, entry "2026-12-26, later", item 7, which reads in part: "no crafting, no swimming characteristic, consumable chests from discovery, sponsorship or natural placement, stocked central-supply chests emptied before moving, intelligence-dependent perception and persistent health beliefs, perception accuracy, belief updating and risk attitude kept distinct". The numbered wording below expands that list with the spec's reading of each term. Where an open question conflicts with one, the constraint wins and the question is rewritten.

1. No generalized crafting system, no crafting proficiency, no chest recipes. Cooking is a multiplier beside a fire, not crafting (spec 6.5).
2. No independent swimming characteristic. Water follows from strength, body size, load and, if enabled, endurance (spec 3.3).
3. Chests are limited consumable deployment resources, acquired through discovery, sponsorship or natural placement. There is no fourth source and no starting-inventory chest.
4. Unclaimed stocked chests are placed in the central supply area and must be emptied before they can be moved.
5. Perception is intelligence-dependent and opponent-health beliefs persist.
6. Perception accuracy, belief updating and risk attitude are three distinct mechanisms, each with its own flag, and a study that changes one fixes the other two.
7. Heterogeneous agents, environmental specialization, storage, alliances and institutional research are priorities (spec sections 3 to 8).

Standing rules also kept: all new mechanics default off and with every flag off v2 reproduces v1 exactly (spec section 0, 2.4); balancing values are reviewed experimental parameters, not facts.

## Conflicts found with the constraints

Two open items conflict with a fixed constraint. Both are resolved in the constraint's favour.

- **B-22 (inline).** Spec 5.4 places the central-supply chests as empty carried items, but constraint 4 refers to stocked unclaimed chests in the central supply. As written, constraint 4 would never apply at the centre. Resolved: central-supply chests are stocked, unclaimed and deployed, and the empty-carried-item option is removed as "not permitted by constraint 4".
- **B-21 (inline).** Spec 5.4 allows recovery and up to two redeployments of a chest. Constraint 3 says chests are consumable. A chest that can be picked up and redeployed twice is only partly consumable. Resolved: recovery is off by default.

Items that are not constraint conflicts, listed so they are not mistaken for one:

- **B-09 and B-20.** Spec 5.4 extends the empty-before-moving rule to owned chests. The constraint covers unclaimed stocked chests only. The extension does not contradict it, but it is not owner-specified; it stays a flagged proposal. B-20 (empty carried chests) is a question about sponsored containers and does not touch a constraint, provided B-22 is settled as above.
- **B-03.** An option that gives intelligence a learning-speed effect is rejected on scientific grounds (it would confound the perception question of constraint 5), not because a constraint forbids it.
- **B-06.** Option (c) conflicts with the specification's own drowning rule (spec 3.3), not with an owner constraint; see B-06.

## Decisions

### B-01. Scope before June 14 (spec Q1)

- **Question.** Which of M1 to M12 are inside the June 14, 2027 deliverables, and which are post-June 14?
- **Options.** (a) M0, M1, M2, M8, M12 (the earliest useful release: attributes, noisy perception, sponsors, flagship tiers T1, T2, T3a); (b) option (a) plus M4 and M5 (inventory and chests, tier T3b); (c) everything M0 to M12; (d) M0 only before June 14.
- **Recommendation.** (a), with M4 to M5 as a stretch goal that moves in only if the M0 benchmark shows headroom. M13 and M14 are post-June 14 either way.
- **Implementation.** Option (a) is about 5 M of effort, roughly two to three weeks of focused work, per the specification; the whole of M0 to M12 is 3 to 4 months. Dependencies: M0 is the only unconditional prerequisite. Determinism: M0 exit gate is the byte-identical golden check including the final state of the game's random generator. Performance: the cost of all flags on is a product, not a sum, so a tier must turn on only what it uses.
- **Scientific consequences.** (a) enables the flagship tier ladder, heterogeneous endowments, intelligence-dependent perception and sponsor institutions, which answers the owner's heterogeneous-agent and institutional priorities. It leaves storage and alliances (M4, M5, M10) for after June 14, so those two priorities produce a design but no result before the deadline. Option (c) would address all priorities but risks the golden gate and the schedule.

### B-02. First attribute set (Q2)

- **Question.** Strength, intelligence and body size only, or add endurance now?
- **Options.** (a) three attributes; (b) add endurance now; (c) add endurance when climate (M6) lands.
- **Recommendation.** (c). Endurance matters for thermal reserve and for the water formula, both of which need climate or water modifiers that arrive with M6. Until then z_E is 0 in the water formula, as the specification already provides.
- **Implementation.** Each attribute is a few multiplications (under 3 percent per tick). Adding an attribute later changes the observation block and the version id; the hash-derived id (B-16) handles that.
- **Scientific consequences.** Three attributes keep the first release interpretable (each has a stated cost; the no-dominance sweep covers three). Endurance later also keeps constraint 2 intact: it is a general attribute and does not act as a swimming trait.

### B-03. Intelligence cost and benefit (Q3)

- **Question.** Keep intelligence perception-only, or give it another benefit, such as faster learning of skills?
- **Options.** (a) perception and record memory only (the proposal); (b) add a faster-learning effect; (c) add a planning effect on actions.
- **Recommendation.** (a). Constraint 5 makes intelligence a perception and belief variable. A learning-speed effect would act on the optimiser, not on the world, and could not be separated from the agent's own training. An action-level effect would blur the separation of perception, belief and risk attitude.
- **Implementation.** (a) is already specified: noise shrinks with exp(-0.25 z_I), memory length rises with 1 + 0.3 z_I; metabolic cost 0.08 on hunger and 0.05 on thirst, whether those are enough is settled by the no-dominance test. Effort S within M1; no new dependencies.
- **Scientific consequences.** (a) isolates the value of better information and lets "does better perception pay for its upkeep" be answered cleanly. (b) and (c) would confound that and are rejected.

### B-04. Correlation default (Q4)

- **Question.** R(S,B) = 0.4 with a mandatory R = 0 control, or independent attributes only?
- **Options.** (a) 0.4 default plus R = 0 control; (b) independent only; (c) a sweep over R in {0, 0.2, 0.4, 0.6}.
- **Recommendation.** (a). Real endowments correlate, and the R = 0 control keeps the effect of correlation separable.
- **Implementation.** Copula sampler in M1 (M effort), generic in R, so (c) is a configuration choice. Determinism: draws come from a per-family generator so v1 draws are not disturbed. Cost: one-off at game start.
- **Scientific consequences.** (a) tests whether the correlation structure shapes which body types dominate (spec 3.5). (b) would make the first study easier to read but leave a design question unexamined; (c) multiplies arms and belongs after the first study.

### B-05. Belief model priority (Q5)

- **Question.** Which of B1 to B7 first?
- **Options.** (a) B0, B1, B2, B4 in M2, B5 and B7 only if an agent shows benefit; (b) all of B0 to B7 in M2 and M3; (c) B0, B4, B5 only.
- **Recommendation.** (a). B0 to B4 are cheap, B5 uses the environment's own physics, and B7 costs 5 to 40 percent per tick. Every model sits behind one interface so they compare on identical games.
- **Implementation.** Spec inconsistency to resolve: the text of section 13 and the recommendation here put B4 in M2, but the milestone table (spec section 12) puts only B0 to B2 in M2 and B3 to B7, including B4, in M3. Under B-01's recommended scope (M0, M1, M2, M8, M12 before June 14), B4 is therefore not built before June 14 unless the table is corrected to move B4 into M2 (B4 is a one-line persistence rule, so the move is cheap). M2 (M) and M3 (M); B7 compute for nearest K only. Determinism: records are updated only for perceived pairs (the no-leak rule). Versioning: each model is a flag value, hashed into the version id.
- **Scientific consequences.** (a) supports the "persistent opponent-health beliefs" priority and the comparison of fixed, time-dependent and mechanistic priors. It defers the question of whether a proper filter beats heuristics. Constraint 6: the belief model is varied with perception noise and risk attitude fixed, never together.

### B-06. Drowning and heavy loads (Q6)

- **Question.** Should heavy loads in deep water cost health or only reduce move success?
- **Options.** (a) move success only; (b) health cost proportional to load fraction in deep water; (c) health cost with an endurance term: this conflicts with the specification's drowning rule (spec 3.3: a function of load fraction only) and is offered only as a proposed change to that rule.
- **Recommendation.** (a) in the first release; revisit after the water formula is tested.
- **Implementation.** (a) needs no extra code. (b) adds a health term in water cells only (S effort) and a sign choice that the review lane should settle for body size.
- **Scientific consequences.** Constraint 2 requires any drowning rule to be a function of load only. (a) keeps water a movement cost; (c) would change the spec rule and let endurance act as a de facto swimming trait, which constraint 2 forbids in spirit, so it should be rejected unless the owner rewrites 3.3; (b) adds a lethal consequence that can dominate behaviour near water and may confound the study of specialisation by body type.

### B-07. Item death drops (Q7)

- **Question.** With inventory on, killed tributes drop goods. Accept, or make it optional?
- **Options.** (a) always on with inventory; (b) a sub-flag, off by default; (c) never.
- **Recommendation.** (b), with the first inventory study run both ways.
- **Implementation.** One flag in the `inventory` family; S effort in M4. Conservation tests must cover dropped goods.
- **Scientific consequences.** Death drops create an incentive to kill that did not exist in v1, which interacts with the existing violence and kill-reward questions (RQ-037). A sub-flag lets that confound be measured instead of assumed.

### B-08. Chest numbers (Q8)

- **Question.** Six natural chests and three at the centre are placeholders. Is there a target share of world supply stored in chests?
- **Options.** (a) keep 6 and 3, calibrated so total supply equals v1; (b) set a target share, for example 20 percent of supply in chests; (c) sweep the count.
- **Recommendation.** (a) for the first study, and a pre-registered sweep (c) later. No target share is needed before data.
- **Implementation.** Contents are a fixed budget so world supply is conserved against v1; a calibration test checks it (M5, L effort).
- **Scientific consequences.** Constraint 3 makes chests limited. A calibrated count lets the storage question be asked without changing total scarcity, which would otherwise confound it. Note that the numbers cover found chests and central-supply chests (see B-22).

### B-09. Full-chest rule scope (Q9)

- **Question.** The rule that a full unclaimed chest must be emptied before it can be moved is applied also to owned chests. Intended?
- **Options.** (a) apply to all chests (the proposal); (b) apply to unclaimed chests only, the owner's wording; (c) apply to unclaimed chests, and give owned chests a separate rule.
- **Recommendation.** (a), recorded as a flagged proposal beside the fixed owner rule. The fixed rule (constraint 4) is not in question; only its extension to owned chests is. Without the extension, claim-then-carry would move a full chest after one tick and defeat the rule.
- **Implementation.** One predicate in the move check (S). `recover` depends on it. Tests: a full chest never moves; claim-then-carry is rejected.
- **Scientific consequences.** (a) keeps the storage question about deposit, withdraw and defence rather than about an exploit. (b) leaves the exploit open.

### B-10. Information in alliances (Q10)

- **Question.** Do allies share position and health automatically, or through an action?
- **Options.** (a) both arms: enforced (automatic) and learned (explicit `send` action), run together with a none arm; (b) enforced only; (c) learned only.
- **Recommendation.** (a), as the specification already provides. The `send` action is a candidate extra action.
- **Implementation.** M10 (L). The learned arm must not receive enforced information (leak tests extended). Determinism and cost: pairwise arrays.
- **Scientific consequences.** (a) separates cooperation that must be learned from cooperation that is imposed, which is the alliance priority. (b) alone cannot show emergence; (c) alone loses the enforced baseline.

### B-11. Public reputation (Q11)

- **Question.** Does a public reputation channel exist in the first release?
- **Options.** (a) not in the first release, private trust only; (b) separate switch, off by default; (c) on.
- **Recommendation.** (a) now; (b) later as its own study.
- **Implementation.** A global score changes the information structure and the no-leak rule; defer.
- **Scientific consequences.** Keeps first alliance results about learned pairwise trust. Public reputation would confound it with information broadcast.

### B-12. Endgame with alliances (Q12)

- **Question.** Keep the single-survivor win, or add a team win?
- **Options.** (a) single survivor (v1); (b) team win as a separate config; (c) replace.
- **Recommendation.** (a), with (b) as a later registered config. The first alliance study must report that the last allied pair breaks by design.
- **Implementation.** (b) changes the win condition and the reward; each change gets its own version id.
- **Scientific consequences.** (a) keeps comparability with v1. (b) changes the incentives and would be a different game. See B-23 for the related inline proposal.

### B-13. Entertainment definitions (Q13)

- **Question.** Are the operational definitions of entertainment, fairness, uncertainty and cost acceptable as computed proxies?
- **Options.** (a) accept with the standing disclaimer; (b) revise the definitions; (c) drop entertainment and keep fairness, uncertainty and cost.
- **Recommendation.** (a). The proxies are pure functions of the event log, are stored per game, and are never summed unless an analysis chooses to; every results page must say they are not validated against human judgement.
- **Implementation.** M11 (S); hand-computed example tests.
- **Scientific consequences.** (a) enables institutional research (rule-based sponsors and Gamemakers) without claiming anything about humans. (c) would remove the spectacle side of RQ-036 and RQ-060.

### B-14. Human study (Q14)

- **Question.** Is a human preference study ever wanted, and who handles ethics review?
- **Options.** (a) not in this program; (b) a later separate project with the owner's institution's ethics review; (c) now.
- **Recommendation.** (a). The specification generates no human-preference data and the repository is public. Revisit only with ethics review in hand.
- **Implementation.** None.
- **Scientific consequences.** No claim about audience preference can be made, and learned-designer work (M14) has no human-derived objective. That is acceptable for the June 14 scope.

### B-15. Performance gate (Q15)

- **Question.** Is a 2 percent all-flags-off slowdown a fair gate, and may a compiled backend be a prerequisite for heavier extensions?
- **Options.** (a) keep 2 percent, allow a compiled backend as a prerequisite for B7 and climate; (b) 5 percent gate; (c) no gate.
- **Recommendation.** (a). The 2 percent threshold is flagged for independent review; M0 measures actual costs and the gate is confirmed or changed then.
- **Implementation.** M0 adds `benchmark_tick.py`. The existing perception-backend study found perception about 40 percent of an iteration and a compiled prototype saved about 15 percent. A compiled backend adds a dependency and a build path.
- **Scientific consequences.** An unchecked slowdown of 2 to 3 times with all flags on would change the compute plan of every campaign that uses v2. A gate keeps the all-off path a faithful, fast benchmark.

### B-16. Versioning identifier (Q16)

- **Question.** Accept `hg-env-1.0` for the frozen benchmark and hash-derived `hg-env-2.<n>` ids for bundles?
- **Options.** (a) accept; (b) hand-assigned ids; (c) semantic version only.
- **Recommendation.** (a). A derived id cannot drift from the configuration.
- **Implementation.** M0 (M): manifest fields, loader tolerance for historical configs, and the orchestrator's refusal to mix ids in one table.
- **Scientific consequences.** Historical comparisons stay valid; any balancing change changes the id and therefore cannot be mixed into an old table silently.

### B-17. Flagship tier increments (Q17)

- **Question.** Are +1 z on three attributes (T2), a `favourite` sponsor (T3a), an optional found chest near the podium (T3b) and a favourable biome (T3c) the intended advantages, and at what sizes?
- **Options.** (a) accept as proposals pending independent review of sizes; (b) different sizes; (c) drop T3b.
- **Recommendation.** (a). T3b stays optional and must be a found chest (constraint 3: never a starting-inventory chest). Advantages are never combined.
- **Implementation.** M12 (M); tiers are configurations plus registered ids.
- **Scientific consequences.** Each tier is a 2 by 2 of policy by advantage with baselines given the same advantage, so an effect is not credited to policy that belongs to endowment. A flagship claim is therefore stated per tier.

### B-18. Retrained-policy compute (Q18)

- **Question.** Which campaigns carry the compute of retrained-policy evaluation, one full training run per arm per seed?
- **Options.** (a) the owning campaign; (b) a shared v2 pool; (c) the flagship (item 16) budget for the tiers only.
- **Recommendation.** (c) for the tiers, (a) otherwise. Under the standing mandate there is no compute cap, so the constraint is wall clock and the 210 s thermal cooldown, not budget.
- **Implementation.** Costs scale with arms and seeds; null-block controls double the arms for every comparison.
- **Scientific consequences.** Retrained evaluation answers whether a mechanic changes what is learned, which fixed-policy evaluation cannot. Skipping it would leave every v2 result as a transfer result only.

### B-19. Sleep state (Q19)

- **Question.** Add a sleep mechanic or leave it out?
- **Options.** (a) leave out; (b) separate proposal later.
- **Recommendation.** (a). Theft then has no "target asleep" term.
- **Implementation.** None now; a later sleep state changes the climate and theft interactions and needs its own flag.
- **Scientific consequences.** Keeps theft analysable by attributes and perception only.

### B-20. Empty carried chests (Q20)

- **Question.** A carried chest is always empty. Is an empty container worth sponsoring, or should a carried chest be loadable?
- **Options.** (a) carried chests are empty and sponsorship delivers an empty container; (b) loadable carried chests with a `load` action; (c) sponsorship delivers a stocked chest that is deployed in place.
- **Recommendation.** (a) for sponsorship, with the choice (c) examined for the centre (see B-22). (b) is rejected for now: it needs a new action and a rule for deploying a full chest, and it makes the empty-before-moving rule matter for carried chests, widening the area of the owner's constraint beyond what has been reviewed.
- **Implementation.** (a) is specified (M5, L). (b) adds `load` (S to M) and a deployment rule.
- **Scientific consequences.** (a) makes a sponsored chest a storage opportunity rather than a supply, which keeps sponsorship about capacity and effort. (c) would make sponsorship a resource gift as well.

### B-21. Chest recovery and the redeployment cap (inline, spec 5.4)

- **Question.** May an owner recover an empty deployed chest and redeploy it, up to two times?
- **Options.** (a) no recovery (the chest is consumed at deployment); (b) recovery once; (c) recovery with the specified cap of 2.
- **Recommendation.** (a) as the default, with (b) and (c) as registered arms.
- **Implementation.** Removing `recover` simplifies M5 (fewer states, fewer tests). If kept, the cap and halved durability apply.
- **Scientific consequences.** Constraint 3 says chests are consumable deployment resources, so a chest should not be a reusable tool. Recovery changes the economics (a cheap shuttle of capacity) and would confound the study of storage.

### B-22. Form of central-supply chests (inline, spec 5.4 source 3)

- **Question.** The spec places chests at the centre as empty carried items. Should they be stocked, unclaimed, deployed chests instead, as constraint 4 implies?
- **Options.** (a) empty carried items only (as written): not permitted by constraint 4, because the owner's rule would never apply at the centre, so it is not offered; (b) stocked, unclaimed, deployed chests that must be emptied before they can be moved (the owner's wording); (c) stocked chests as in (b) plus a few empty carried containers.
- **Recommendation.** (b), or (c) if the owner wants empty containers at the centre too. Both follow constraint 4.
- **Implementation.** The centre then draws from the stocked-chest budget, so the chest count of B-08 must be recounted with the supply budget conserved (M5, no new effort beyond tests; the rule already exists for found chests). Tests: a stocked central chest is not movable until empty; the contest at the centre includes emptying.
- **Scientific consequences.** The Cornucopia contest gains a real choice: take a few items now or spend ticks to empty a chest. That is the intertemporal choice the chest section is built to produce.

### B-23. Alliance dissolution when fewer than three are alive (inline, spec 7.1)

- **Question.** Should an alliance end automatically when fewer than three tributes are alive?
- **Options.** (a) end it (the proposal); (b) allow the last allied pair to persist and break by the win condition; (c) tie it to B-12.
- **Recommendation.** (a), with the consequence reported in every analysis.
- **Implementation.** One rule in M10.
- **Scientific consequences.** Without it, the last two allies are forced to fight, which looks like betrayal but is an artefact of the win condition. Reporting it keeps betrayal rates interpretable.

## Part B summary

23 decisions: 20 from the specification and 3 inline. Recommendations that differ from the specification's default: B-02 (endurance with climate), B-07 (death drops behind a sub-flag), B-21 (no chest recovery by default), B-22 (stocked central chests). All other decisions accept the specification's proposal. No option is offered that crosses a fixed constraint: the one that did (empty carried chests at the centre, B-22 option a) is shown as not permitted and removed, and the one that touched a spec rule (B-06 option c) is labelled as a change to that rule.

## Simulator infrastructure that does not depend on any open question (can proceed now)

These items can proceed now. Each depends on no owner decision; where a value is a proposal (such as the 2 percent gate) the item is built so the value is a parameter, not a constant.

| Work | Spec section | Why it is decision-independent |
| --- | --- | --- |
| Versioning scaffold: `ExtensionConfig`, per-family flags defaulting off, manifest fields, loader tolerance for historical configs | 2.2, 2.3, M0 | Pure structure; the id hash is listed below as dependent on B-16 |
| Per-family random generators so no v1 draw is disturbed | 2.4, M0 | Required by every family whatever is decided |
| Golden gate in two modes (v1 config, v2 code with all flags off) comparing outcomes and the final random-generator state | 2.4, M0 | The exit gate of M0 |
| Observation and action prefix rules, so adding blocks never reorders existing indices | 2.2, M0 | Pure structure |
| `benchmark_tick.py` timing a game per flag | 11, M0 | Measures costs that B-15 needs |
| Fixed-policy and retrained-policy evaluation harness, matched arena, roster and attribute seeds, null-block control arm | 2.5, M12 harness part | Independent of which mechanics exist |
| Strict no-leak test harness (shuffle and perturbation tests, record-source test, negative control) | 4.5, M2 harness part | Defined before any belief model |
| Conservation and state-invariant test frameworks | 5.6, M4 and M5 test harness | Inventory and chest rules are unchanged by every open question except B-07, B-21, B-22 which only add cases |
| Entity record store as a struct of arrays | 4.4, M2 | Needed by B0 to B7, whichever order |
| Copula sampler for attributes as a generic function of a correlation matrix | 3.5, M1 | R values are parameters (B-04) |
| Event log (the raw record of narrative events) | 8.4, M11 | The log does not depend on how the proxies are defined |
| Parameter register with a "for independent review" flag per value | 10 | Registry only |
| Documentation pages, tests and changelog lines for each new module | project workflow | Required for every change |

### Work that depends on a decision (start only after it is settled, or build with the value as a parameter)

| Work | Spec section | Depends on |
| --- | --- | --- |
| The `env_version_id` hash and the `hg-env-2.<n>` scheme | 2.1, M0 | B-16 |
| Recorders for entertainment, fairness, uncertainty and cost (the definitions) | 8.4, M11 | B-13 |
| Extension of the goldens to uncovered brains (genetic, NEAT, imitation, self-play, combat lessons, fine curriculum, six workers) | 2.4 | A-03 (the owner's choice of triggers and date for RQ-056) |
| Climate fields and fires | 6, M6, M7 | B-02 (endurance) |
| Chests | 5.4, M5 | B-08, B-20, B-21, B-22 |
| Alliances | 7, M10 | B-10, B-11, B-12, B-23 |
| Flagship tier definitions | 9, M12 | B-17 |
| Death-drop code | 5.3, M4 | B-07 |
