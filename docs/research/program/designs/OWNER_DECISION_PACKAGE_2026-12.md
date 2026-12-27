# Owner decision package, December 2026

**Date:** 2026-12-26. **Author:** the knowledge-management lane. **Status:** decided. The owner decided Part A and items B-01 to B-23 on 2026-12-26 (RESEARCH_DECISIONS.md, entry "2026-12-26, night"); section A.8 records the decisions and supersedes the proposals below where they differ (notably RQ-019 and RQ-054 are closed within their demonstrated scopes, not kept open, and no question is retired). The text below is kept as the proposals the owner reviewed. Originally: Nothing here changes a registry, a grade, a frozen file or the simulator specification; each recommendation takes effect only when the owner accepts it and the lead records it in RESEARCH_DECISIONS.md.
**Origin:** RESEARCH_DECISIONS.md, entry "2026-12-26, later", item 7.

## Summary

This package answers item 7 in two parts. Part A takes every research question that the evidence audit (matrix/rq_evidence_audit.md) proposed to retire, close or defer: 2 retirements (RQ-021, RQ-046), 4 closures (RQ-018, RQ-019, RQ-028, RQ-054) and 20 deferrals (RQ-010, 030, 031, 033, 035, 036, 038, 039, 041, 043, 044, 049, 056, 060, 063, 064, 067, 071, 075, 088), 26 in all. Part A opens with one table of all 26 (full question text, objective, evidence, disposition, justification, uncertainty, proposed work, trigger, compute and engineering cost), then checks the four closures against STATISTICAL_REPORTING_STANDARD.md (result: two stay closed, RQ-019 and RQ-054 are kept open with narrowed scope), classifies the 18 deferrals by category (3 engineering prerequisite, 10 awaiting another experiment, 2 stronger statistics, 0 capacity, 3 simulator v2), and proposes six new research questions for excluded objectives. Each question also has a supporting entry with the question text, motivation, evidence, reason, supersession, coverage elsewhere, consequences of removal and a recommendation. In line with the owner's instruction, this package recommends that RQ-021 and RQ-046 stay active with a narrowed scope, and that RQ-056 stay open with named triggers and a review date instead of an open-ended deferral. It also recommends that two further deferrals (RQ-035, RQ-043) be re-examined because removal would lose a cheap measurement, and it lists which of the remaining deferrals have a real trigger. No question is recommended for retirement. The package also states how completion is counted so that no status change can raise a percentage. Part B lists 23 open simulator v2 decisions (the 20 in section 13 of SIMULATOR_V2_SPEC.md plus 3 raised inline), each with options, a recommendation, implementation considerations and scientific consequences, and treats the owner's design decisions as fixed constraints. Two open items conflict with those constraints (chest recovery, B-21, and the form of central-supply chests, B-22) and are resolved in the constraints' favour. Part B ends with the simulator infrastructure that does not depend on any open question and can proceed now.

## Decision table

| Id | Topic | Recommendation |
| --- | --- | --- |
| A-01 | RQ-021 meaning of legacy time measures | Keep active, narrowed to a zero-compute reanalysis of legacy times |
| A-02 | RQ-046 are 0.10-rule promotions learning rather than luck | Keep active, narrowed to the lucky-pass rate under current rules |
| A-03 | RQ-056 effect of the 0.12.0 speed release | Defer with named triggers and a review date (2027-03-01); not permanent |
| A-04 | RQ-010 lessons against ladder champion | Defer; trigger is the payoff matrix (O-07) |
| A-05 | RQ-018 what killed the lesson run | Close within scope |
| A-06 | RQ-019 same seed, same training | Owner: closed within demonstrated scope; cross-worker confirmation registered as RQ-097 |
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
| A-19 | RQ-054 experimental unit | Owner: closed within demonstrated scope; variance components registered as RQ-098 |
| A-20 | RQ-060 heterogeneous personalities, sponsor mechanism | Defer; trigger is M1 attributes and M8 sponsors |
| A-21 | RQ-063 fratricide mechanism | Defer; trigger is a copy-count deficit in 7A |
| A-22 | RQ-064 pool training | Defer; trigger is the 7A outcome (O-26); scope a reduced pair |
| A-23 | RQ-067 exploitability | Defer; trigger is RQ-064 and the payoff matrix |
| A-24 | RQ-071 lesson-dependent target-KL | Defer as sequencing; reconciled with the completed 6D; adaptive target-KL stays prospective |
| A-25 | RQ-075 schedule against target-KL | Defer as sequencing; 6D interaction inconclusive, prospective fresh-seed test remains |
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

How completion is counted: the registry has 89 questions. Closed, deferred and retired questions stay in the denominator of every completion figure, and a deferral or closure is reported as its own category, never as progress toward "resolved", and a deferred question keeps its evidence status unchanged (one recorded exception: RQ-075 moves from proposed to inconclusive because the completed 6D experiment had already given a registered inconclusive verdict; see section A.8). Only the owner's acceptance of a question as answered within scope counts as closed, and closed is not the same as replicated. The audit itself followed this: it marks no question resolved and has 0 questions as independently replicated.

---

# Part A. Research-question retirements, closures and deferrals

## A.0 Owner's objective and the rules this part follows

The aim is to investigate as many of these questions as rigorously as possible before June 14, 2027. Where capacity allows, investigating is preferred to deferring. No question is retired. A deferred question stays in the program's accounting with its evidence status unchanged: a deferral is never an answer, and a deferred question is never "answered" or "experimentally completed". Closed, deferred and narrowed questions all stay in the denominator of every completion figure.

Dispositions use the owner's four terms (keep active, keep with narrowed scope, defer with a named trigger, close within scope). Deferral categories used below: (a) awaiting an engineering prerequisite; (b) awaiting another experiment's results; (c) requiring stronger statistical evidence; (d) lower priority because of capacity; (e) better investigated under simulator v2. Compute is in hours for 1.06 expected and 1.56 conservative per S64 run including the 210 s cooldown (the roadmap basis, ROADMAP_JUNE_2027.md section 4.1), or the roadmap work package's own figure where one exists (W-numbers). Engineering cost is in lane-days, my estimate, not a measured figure.

## A.1 The table of all 26 questions

Question text is copied from RESEARCH_QUESTIONS.yaml. Evidence status is the audit's, unchanged by anything in this package. Where the table disposition differs from the per-question section's original wording, this table governs (RQ-019 and RQ-054 changed; see A.2).

| RQ id and full question | Original scientific objective | Current evidence | Recommended disposition | Justification | Remaining uncertainty | Proposed experiment or analysis | Reopening trigger | Compute h (expected / conservative) | Engineering lane-days |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **RQ-021** (A-01): "What do the criterion-time and seconds-per-iteration numbers of extended variants mean, given swap thrash and shared cores?" | Interpret the legacy time and iteration-rate numbers of experiments 1 and 2 (swap thrash, shared cores). | Status inconclusive. F-075 (supported). EXP-1.1, 2.1, 4.8, 5.2. Hypothesis H-031. | Keep active, narrowed | Audit proposed retirement as superseded; the ledger covers future runs only, so legacy numbers would stay uncorrected and citable. | True uncontended iteration rate of the legacy variants (the paper estimates a factor of two to three, unmeasured). | Median healthy iteration time per variant from the saved series, with a contended flag (roadmap W01, legacy recounts). | Not applicable (active). Closes when the corrected table is in the papers and the horizon CSV. | inside W01 (3.0 / 5.0 h, already budgeted) | 1 |
| **RQ-046** (A-02): "Are promotions under the 0.10 bars learning rather than luck?" | Decide whether 0.10-rule promotions reflect learning or luck. | Status mixed; audit: inconclusive (historical). F-027 (supported: 8.0 lucky of 362 batches, 2.2 per hundred, threshold missed), F-028 (supported). EXP-5.3. | Keep active, narrowed | Audit proposed retirement by rule change; that would orphan the only measured lucky-pass rate that RQ-051, RQ-070 and RQ-079 need. | Lucky-pass rate under the current promotion rules is unmeasured. | Expected lucky passes per lesson and batch from the saved windows of the 99 plus 64 runs (W01; extends experiments/analyze_promotions.py). | Not applicable (active). | inside W01 (3.0 / 5.0 h, already budgeted) | 1 |
| **RQ-056** (A-03): "Does the 0.12.0 speed release change any training outcome, and what caused the one unexplained stall?" | Exactness gate for the 0.12.0 speed release and diagnosis of one unexplained stall. | Status supported; audit: confirmed within scope (covered brains only). F-009 (confirmed; 117 games, 3 PPO records, 0 differing fields; one stall in eleven invocations, 22 clean since). Hypothesis H-079. | Defer with triggers (a) | Low priority for the June 14 objectives, but two approved changes rely on the equivalence claim. | Equivalence for genetic, NEAT, imitation, self-play, five combat lessons, fine curriculum, six-worker pools; stall cause. | Extend goldens to the uncovered brains and rerun the byte-identical check (W30, goldens). | PyTorch backend or v2 M0 merge, whichever first; any second stall; review 2027-03-01. | 1.0 / 1.6 | 3 |
| **RQ-010** (A-04): "Is a champion trained through the lessons stronger in the tournament than one trained through the opponent ladder?" | Compare lessons-trained and ladder-trained champions in the tournament. | Status inconclusive. No finding. EXP-1.1, 2.1 (two champions). | Defer (b) | Six-copy ladder regime retired; RQ-007 control answers the live form. | Whether the two kinds differ at all (unit: two champions). | Cross-play cells of the payoff matrix (W03, O-07). | The payoff matrix shows the kinds differ. Review at the O-07 report. | 0 marginal (inside W03: 6.4 / 9.6) | 0.5 |
| **RQ-018** (A-05): "What killed the lesson run, and does the fix hold?" | Find what killed the 60-hour lesson run and test the fix. | Status supported. F-074 (confirmed), F-075 (supported). EXP-2.1, 2.3, 2.4. | Close within scope | Deterministic infrastructure defect, fixed and checked by a regression test and a 17.3 h run. | None identified. | None; keep tests/test_comparison.py. | A recurrence is a new defect, not a reopening. | 0 / 0 | 0 |
| **RQ-019** (A-06): "Does the same seed reproduce the same trainer, across runs and across code versions?" | Establish that the same seed reproduces the same training. | Status supported. F-066 (confirmed), F-009 (confirmed). EXP-1, 2, 4.4, 5b.0. Same machine and worker count only. | Keep open, narrowed (changed from close): requires a confirmatory test | The existing evidence is a retrospective set of deterministic equality checks; the cross-worker-count and cross-machine parts were never tested and the checks were not preregistered. | Reproducibility across worker counts and machines. | One seed, 1, 3 and 6 workers, 30 iterations each, byte-compare outcomes and the final generator state; register it as a release gate. | Not applicable (active). | 1.1 / 1.6 | 1 |
| **RQ-028** (A-07): "Do the 0.8.0 hunting lessons (kills per copy against a bar of 0.5) teach hunting?" | Test whether the 0.8.0 hunting lessons teach hunting. | Status not_supported. F-023 (confirmed). EXP-3.1, 3.2. | Close within scope | The pass criterion was arithmetically unreachable by hunting (1/6 = 0.167 kills per copy against a bar of 0.5); lessons since replaced; the live question is RQ-029. | Whether learners learned hunting some other way is not tested here. | None; RQ-029 covers the corrected lesson. | Not applicable. | 0 / 0 | 0 |
| **RQ-054** (A-19): "Is the experimental unit the training run or the game, and are the pooled tests valid given that 75 games share one champion?" | Decide whether the unit is the run or the game and whether pooled tests are valid. | Registry status proposed (stale). F-069 (supported), F-028, F-078. EXP-4.3, 5.3, 5b.1. | Keep open, narrowed (changed from close): requires a seed-level confirmatory analysis | The unit decision is made (seed, since 6A), but the size of the pooled-test distortion rests on 3-df dispersion ratios without intervals. | Magnitude of pseudo-replication in the pooled frontier tests, with intervals. | Seed-blocked variance components over the pooled frontier data and 99 plus 64 runs (RQ-072; W01). | Not applicable (active). | inside W01 (3.0 / 5.0 h, already budgeted) | 1 |
| **RQ-030** (A-08): "Does a network that grows between lessons (Net2Wider from 16 units) learn as well as one starting at (64, 32), and does growth preserve what was learned?" | Test whether a grown network learns as well as a (64, 32) network and keeps what it learned. | Status awaiting_confirmation. F-057 (supported), F-058 (preliminary). EXP-4.2, 4.1. | Defer (b); also (c) | Growth at seeds is not worth running until size is shown to matter. | Learning against fixed size at 4 or more seeds. | Grown against fixed, 16 runs (W51, P1). | The width and depth result (W22, O-18) shows a size effect. | 17.0 / 25.0 | 0.5 |
| **RQ-031** (A-09): "Does hiding the inputs and actions a lesson does not need (per-lesson interface masks) change what a cold learner becomes?" | Test whether per-lesson interface masks change what a cold learner becomes. | Status inconclusive. F-026 (preliminary, one pair). EXP-4.5, 4.1. | Defer (a); also (c) | No result would redirect a campaign; arm piggy-backs on the P15 flags. | Effect of masks at 4 or more seeds. | Masked against unmasked, 8 runs. | P15 architecture flags exist, or a v2 retrained study needs masks. | 8.5 / 12.5 | 3 |
| **RQ-033** (A-10): "Can cold REINFORCE use a longer discount horizon?" | Test whether cold REINFORCE can use a longer discount horizon. | Status supported. F-016 (preliminary, two seeds). EXP-4.3. | Defer (b) | Uninterpretable while cold REINFORCE learns nothing (F-010, preliminary). | Whether any horizon helps REINFORCE. | Horizon test on REINFORCE, 8 runs, after it learns. | W17 (O-12) shows cold REINFORCE learns at all. | 8.5 / 12.5 | 0.5 |
| **RQ-035** (A-11): "Does a bigger win bonus relative to the survival tick turn evasion into aggression (the survival-against-victory frontier)?" | Test whether a bigger win bonus turns evasion into aggression. | Status awaiting_confirmation. F-045 (preliminary). EXP-4.4, 5.3. | Keep active, folded into W20 | Direction already consistent; cheap to add beside the reward block. | Effect at 5 seeds with an interval. | Win 5 against 20, 5 seeds, sharing W20 default arm. | Not applicable (active); if W20 is capped, review at its report. | 5.3 / 7.8 | 0.5 |
| **RQ-036** (A-12): "Is boring play better cured by changing the tribute's reward or by a more impatient Gamemaker?" | Test whether boring play is cured by reward or by a more impatient Gamemaker. | Status awaiting_confirmation. F-067 (preliminary, one seed). EXP-4.4. | Defer (e) | Needs the tournament arena held fixed; belongs to rule-based Gamemaker baselines. | Both arms at 4 or more seeds. | Reward arm against Gamemaker arm, 8 runs, v2. | Simulator v2 M9 and M11 merged. | 8.5 / 12.5 | 3 |
| **RQ-038** (A-13): "Does the size of the injury penalty set the attack-or-flee choice when hurt?" | Test whether the injury penalty sets the attack-or-flee choice when hurt. | Status awaiting_confirmation. F-044 (preliminary), F-049 (supported, direction of warm PPO without placement). EXP-4.4, 5.3. | Defer (c); also (b) | Cannot be called flat without an equivalence test; hurt decisions number 2 to 14 per champion. | Equivalence or effect at enough hurt decisions per champion. | More games per champion and an equivalence test with a registered margin; descriptors from W20. | W20 (O-17) descriptors supply enough hurt decisions. | 0.5 / 1.0 | 1 |
| **RQ-039** (A-14): "Does the placement bonus discourage perpetual stand-offs without changing wins?" | Test whether the placement bonus discourages stand-offs without changing wins. | Status awaiting_confirmation. F-042 (preliminary). EXP-4.4. | Defer (c); also (b) | Priority 4; a trend at one seed. | Effect at 4 or more seeds. | Placement off against on, 4 seeds, reusing the W20 default arm. | W20 report. | 4.2 / 6.2 | 0.5 |
| **RQ-041** (A-15): "Would frozen structure (as in Cascade-NEAT) or smaller mutation steps protect a warm genetic start from forgetting?" | Test whether frozen structure or smaller mutation steps protect a warm genetic start from forgetting. | Status proposed. F-073 (preliminary, one seed). EXP-4.6. | Defer (a); also (b) | Needs new GA code and the audit first. | Whether either remedy protects the warm start. | Frozen-weight mask and a smaller-mutation arm, 8 runs. | W02 audit result and W25 complete. | 8.5 / 12.5 | 4 |
| **RQ-043** (A-16): "Does the legality mask help a cold start?" | Test whether the legality mask helps a cold start. | Status inconclusive. F-059 (preliminary), F-060 (supported). EXP-5.4, 5b.2. | Keep active, as an upper-bound report | A 57 h powered test is poor value now, but the bound costs no compute. | Effect size; the bound only limits it. | Largest effect compatible with four seeds and 300 games an arm; powered design deferred (RQ-NEW-4). | Not applicable (active). Powered design: an architecture campaign wants the mask as default. | 0 / 0 | 1 |
| **RQ-044** (A-17): "Does the fine curriculum's loot-and-recovery lesson change what a cold learner learns?" | Test whether the loot-and-recovery lesson changes what a cold learner learns. | Status proposed. No finding; never run. | Defer (e) | Loot should be redefined on the approved chest and inventory mechanics first. | All of it. | Golden coverage, then a 4-run pilot. | Simulator v2 M4 and M5 merged (W48). | 4.2 / 6.2 | 4 |
| **RQ-049** (A-18): "Does the field's temperament (cowards, brawlers) change what is learned?" | Test whether the field temperament (cowards, brawlers) changes what is learned. | Status awaiting_confirmation. F-064 (preliminary, one seed). EXP-5.5. | Defer (b); also (a) | Training-side test needs the opponent pool (RQ-064). | Effect at 4 or more seeds, champion also among voters. | Archetype fields as training opponents, 8 runs. | RQ-064 opponent pool exists (W49). | 8.5 / 12.5 | 1 |
| **RQ-060** (A-20): "Does a heterogeneous population of learned personalities (an aggression, caution, showmanship input), or a sponsor mechanism that pays entertaining play in resources, produce more realistic or more varied tribute strategy than one shared optimised policy?" | Test whether heterogeneous learned personalities or a sponsor mechanism give more varied strategy. | Status proposed. No finding. | Defer (e) | New simulator features. | All of it. | Attribute and sponsor retraining, 12 runs (W27 and W47). | Simulator v2 M1 and M8 merged. | 12.7 / 18.7 | 5 |
| **RQ-063** (A-21): "If six copies in one arena learn worse than one copy in six arenas at equal episodes, is the mechanism fratricide, resource competition, or correlated experience (a low effective sample count)?" | Find the mechanism of a copy-count deficit (fratricide, competition, correlated experience). | Status designed. No finding. EXP-7B. | Defer (b); also (a) | Conditional on 7A showing a deficit; needs kill and encounter logging (S5). | Mechanism. | Switch off learner-on-learner attacks, 8 runs. | W29 (7A) shows a copy-count deficit. | 8.5 / 12.5 | 2 |
| **RQ-064** (A-22): "Does one learner per arena trained against a field that includes frozen recent checkpoints, a historical league, or block-program archetypes reach a higher standardised solo win rate than one trained against 23 voting brains?" | Test whether pool training beats training against 23 voting brains. | Status designed. No finding. EXP-7C. | Defer (b); also (a), (d) | Full league about 120 h; a reduced pair is scoped after 7A. | All of it. | Recent-checkpoint and archetype pair (W49, P1). | W29 (7A) report; opponent pool built. | 42.0 / 62.0 | 5 |
| **RQ-067** (A-23): "How much of a champion's solo win rate does a fresh learner trained against it remove (exploitability), and does pool training reduce the loss?" | Measure the exploitability of a champion. | Status proposed. No finding. EXP-7F. | Defer (b); also (d) | Depends on RQ-064 and the payoff matrix; roadmap places it at P2. | All of it. | Best-response learners against frozen champions (W61). | RQ-064 result and payoff matrix. | 34.0 / 50.0 | 3 |
| **RQ-071** (A-24): "Does a target-KL threshold that varies by lesson, or adapts to the lesson's natural four-pass KL scale, improve on the fixed threshold 6A used, which stopped a different share of the work on each rung?" | Test whether the stop share that varies by lesson makes a fixed target-KL the wrong level rather than the wrong lever. | Status proposed. F-078 (supported as a screening null for fixed target-KL; verdicts k_strong "fails", k_mild "inconclusive"). F-082c (unsupported as a lever: target-KL 0.0145 averaged over schedule levels -1.44 wins, -3.06 to +0.18, category 5 for that average only; alone -2.88, -5.17 to -0.58, exploratory). EXP-6A, EXP-6D. | Defer (b); also (c). Owner decision 2026-12-26: kept; adaptive target-KL stays a prospective question | 6A and 6D tested fixed levels only; neither tested a per-lesson or adaptive target. | Whether a per-lesson or adaptive target helps; the 6D robustness conflict on the KL by schedule interaction is unresolved. | Retrospective stop share by lesson (W01), then cells with a per-lesson target. | Mechanism-first reading of the 6D and 6A update records (W01), then a candidate per-lesson table and cells, routed with W33 and W53. | W01 retrospective report decides whether cells are proposed. | 1.5 |
| **RQ-075** (A-25): "Are a learning-rate schedule and a target-KL stop complementary for cold PPO (they address different failure modes and their effects add or more than add), redundant (both cap the step and one suffices), or antagonistic?" | Decide whether the schedule and the target-KL stop are complementary, redundant or antagonistic. | Status proposed. 6D registered 2 x 2 (eight fresh seeds, F-082): interaction +2.88 wins (-0.36 to +6.11, Holm p 0.158, category 4a inconclusive, exploratory by registration); the paired per-seed check gives p 0.015 (+0.76 to +4.99), reported beside it; exploratory: KL alone lowered wins (-2.88) while with the schedule it changed nothing (12.0 against 12.0). H-101 status stays untested. EXP-6A, 6B, 6C, 6D. | Defer (c): fresh-seed prospective test. Owner decision 2026-12-26: kept; reconciled with 6D | 6D estimated the interaction and could not settle it; a prospective test is the remaining route (H-102, H-103). | Interaction sign and size; the two 6D tests disagree; mechanism (premature termination of PPO updates, H-103). | Fresh-seed test with the simple effect of target-KL at a constant rate as a registered outcome (EXP6F_FACTORIAL_PROPOSAL section 8), 5 seeds a cell. | Review at the W13 report; candidate arm in W33. | 21.2 / 31.2 | 1 |
| **RQ-088** (A-26): "After each lever is isolated, do rate, batch, target-KL and patience adapt jointly better than the best single-lever recipe, and is the interaction positive?" | Test whether joint adaptation beats the best single lever. | Status proposed. No finding. EXP-6D, 6F. | Defer (b); also (d) | Long-term by registration. | All of it. | Owner factorial (W32, P1). | RQ-082, RQ-085 and RQ-086 each have a result. | 25.4 / 37.4 | 3 |

## A.2 The four closures against the statistical reporting standard

Standard applied: STATISTICAL_REPORTING_STANDARD.md (proposed), section 3.1: run-level unit, effect estimate with an interval, multiplicity handled, preregistered or labelled exploratory, plus the five-way vocabulary of section 4.

| Question | What is established | Finding, grade | Sample and design | Statistic | Meets the standard? | Disposition |
| --- | --- | --- | --- | --- | --- | --- |
| RQ-018 | The failure of the 60-hour lesson run was a harness defect (a showcase recording kept per iteration), and after the fix the run stayed within memory. | F-074, confirmed (F-075, supported). | One failed run and one completion run. Recordings of 7.8 MB, growth of 7 MB per iteration over 18,000 iterations; after the fix a 17.3 h run stayed between 0.15 and 1.6 GB. A regression test (tests/test_comparison.py). | Deterministic size accounting; no sampled quantity. | Fields on effect size, interval, multiplicity and run-level inference are not applicable (infrastructure fact, deterministic, no sampling); not preregistered but labelled as a defect diagnosis. Adequate for what it claims. | Close within scope. |
| RQ-019 | Seeded training reproduced to the digit across runs and code versions on one machine at one worker count. | F-066, confirmed; F-009, confirmed. | Seven default cells (21, 18 and 12 wins reproduced exactly), three byte-identical bar_ablation rows, a 300-row pilot control equal across versions 0.11.1 and 0.12.1; goldens of 117 games and 3 PPO records. | Exact equality; no interval is meaningful. | Partly. The equality checks are deterministic and adequate for same-machine claims, but they were collected retrospectively, not registered, and the question's scope (code versions) was only tested on one machine and one worker count. Not tested: other worker counts, other machines. | Changed from close to keep open, narrowed: requires a confirmatory test (1, 3 and 6 workers, same seed, byte-compare; about 1.1 / 1.6 h, 1 lane-day; registered as a release gate). The same-machine result stays recorded as established within scope. |
| RQ-028 | The 0.8.0 hunting lessons could not be passed by hunting: six copies sharing one victim score at most 1/6 = 0.167 kills per copy against a bar of 0.5. | F-023, confirmed. | Arithmetic (exact). Measurement from experiment 3: six of eight reinforcement learners spent 18,000 of 24,000 extension iterations on hunt 1 passive; two warm starts passed in 5 and 25 iterations by copies killing each other. | Exact arithmetic for the bar; the run counts are descriptive. | The arithmetic is a design fact and needs no inference. The measurements are descriptive, one seed per learner, not preregistered, and should carry an exploratory label; they do not support a claim beyond the lessons as built. | Close within scope, scoped to the retired 0.8.0 lessons, with the measurement half labelled exploratory. RQ-029 carries the corrected lesson. |
| RQ-054 | Pooled frontier tests treated 300 games from four champions as independent trials; the project's unit is the training run (seed). | F-069, supported (a methods fact). | 21 or 22 distinct (setting, variant) groups of four seeds (F-069 reports 21 groups plus one imitation control group; the source is ambiguous on whether the control group is counted); dispersion ratio phi median 1.00, maximum 3.51; 44 cold PPO runs phi 2.52 on 43 df. | Dispersion ratios per group, each on 3 df, without intervals. | No for the size of the distortion: no run-level model with intervals, no variance components, descriptive only. The unit decision (adopted since 6A) is a methods choice and stands. | Changed from close to keep open, narrowed: requires a seed-level confirmatory analysis (variance components, seed as random effect, RQ-072; zero compute, 1 lane-day, W01). The unit decision is recorded as made. |

Net effect on the audit's proposal: 4 closures become 2 closures (RQ-018, RQ-028) and 2 questions kept open with narrowed scope (RQ-019, RQ-054).

## A.3 Classification of the 18 deferrals

Each deferral has exactly one primary category; secondary categories follow where they apply. Roadmap package ids are those of ROADMAP_JUNE_2027.md.

| Question | Primary | Prerequisite or reason (with package id) | Secondary |
| --- | --- | --- | --- |
| RQ-056 | (a) | Golden extension to uncovered brains (W30, goldens) | none |
| RQ-031 | (a) | P15 architecture flags (P15, 2 to 3 days) | (c) 8 runs |
| RQ-041 | (a) | Frozen-weight mask in the GA, after the evolution audit (W02) | (b) W25 |
| RQ-010 | (b) | Payoff matrix (W03, O-07) | (c) only two champions |
| RQ-030 | (b) | Width and depth result (W22, O-18); growth arm is W51 | (c) 4 seeds |
| RQ-033 | (b) | Cold REINFORCE learns at all (W17, O-12) | none |
| RQ-049 | (b) | Opponent pool, RQ-064 (W49) | (a) opponent pool architecture |
| RQ-063 | (b) | 7A copy-count result (W29, O-26) | (a) kill and encounter logging (S5) |
| RQ-064 | (b) | 7A result (W29), reduced pair is W49 | (a) opponent pool; (d) full league of about 120 h does not fit |
| RQ-067 | (b) | RQ-064 result and payoff matrix (W03, W49); scheduled as W61 at P2 | (d) P2 capacity |
| RQ-071 | (b) | W01 retrospective of the update records (6D is complete) | (c) fresh seeds |
| RQ-075 | (c) | A fresh-seed prospective test; 6D estimated the interaction and it is inconclusive | (b) W13 report |
| RQ-088 | (b) | RQ-082, 085, 086 results (W11, W12, W13, W14) | (d) W32 is P1 |
| RQ-038 | (c) | More hurt decisions per champion and an equivalence test with a registered margin | (b) W20 descriptors |
| RQ-039 | (c) | 4 or more seeds, placement off against on | (b) W20 |
| RQ-036 | (e) | Simulator v2 M9 and M11 | (c) 4 or more seeds |
| RQ-044 | (e) | Simulator v2 M4 and M5 (W48) | (a) golden coverage |
| RQ-060 | (e) | Simulator v2 M1 and M8 (W27, W47) | none |

Counts by primary category: (a) 3, (b) 10, (c) 2, (d) 0, (e) 3, total 18. No deferral rests on capacity alone; (d) appears only as a secondary reason for RQ-064, RQ-067 and RQ-088. The deferral with the largest downstream effect is RQ-064, which gates RQ-049, RQ-065 (pool half) and RQ-067.

## A.4 Status wording check

A deferred question keeps the evidence status the audit gave it (untested, preliminary, inconclusive, requires replication, exploratory); none is called answered, resolved or completed. In this file the words "closed" and "close within scope" apply only to RQ-018 and RQ-028 and mean answered within a stated scope; "keep open" and "narrowed" apply to the others. Where earlier text in the per-question sections used "answered" it referred to a defect diagnosis or to the closures; the RQ-056 sentence was reworded to "examined".

## A.5 Narrowed questions: original scope, exclusions and proposed new questions

RESEARCH_QUESTIONS.yaml is not edited. The original question text stays as registered; the narrowing applies to the work plan only. Proposed new questions use placeholders ("RQ-NEW-n"); the next free ids are assigned by the registry owner. The yaml already contains an RQ-NEW-6 of the roadmap page, so these placeholders are numbered separately within this package and are not claims on those ids.

| Question | Original scope, verbatim | Work in the narrowed scope | Excluded objectives |
| --- | --- | --- | --- |
| RQ-021 | "What do the criterion-time and seconds-per-iteration numbers of extended variants mean, given swap thrash and shared cores?" | Corrected legacy table from saved series with a contended flag | (1) The true uncontended iteration rate of each extended variant on current code. (2) Wall-clock cost comparison of variants under the active-against-elapsed ledger. |
| RQ-046 | "Are promotions under the 0.10 bars learning rather than luck?" | The 0.10-rule result recorded as final within scope (hypothesis missed, 2.2 against 1 per hundred, F-027); the lucky-pass rate under current rules | (1) A new experiment under the retired 0.10 rules (impossible). (2) Whether lucky promotions weaken the final champion (covered by RQ-070 and RQ-079). (3) Effect of bar height on the lucky-pass rate (RQ-051). |
| RQ-019 | "Does the same seed reproduce the same trainer, across runs and across code versions?" | Same machine, same worker count: established. Worker counts and machines: the confirmatory test | Cross-machine reproducibility on different hardware (needs a second machine; not planned). |
| RQ-054 | "Is the experimental unit the training run or the game, and are the pooled tests valid given that 75 games share one champion?" | The unit is the run (decided); the open work is the size of the distortion | Re-running the pooled tests as seed-level tests where only four champions exist (not possible without new runs). |
| RQ-043 | "Does the legality mask help a cold start?" | Upper-bound report from existing data | The powered 18-seed test (about 57 h by the audit). |
| RQ-060 (when it reopens) | "Does a heterogeneous population of learned personalities (an aggression, caution, showmanship input), or a sponsor mechanism that pays entertaining play in resources, produce more realistic or more varied tribute strategy than one shared optimised policy?" | Unchanged | Splitting into two questions is proposed below. |

Proposed new research questions (drafts; not registered):

- **RQ-NEW-1.** "What is the uncontended seconds per iteration of each extended variant on the current code, and by what factor did contention inflate the legacy numbers of experiments 1 and 2?" Excluded from RQ-021; method: time one healthy iteration per variant on current hardware (about 1 S64-run equivalent, 1.06 / 1.56 h; 1 lane-day). Overlaps W30 benchmark baselines.
- **RQ-NEW-2.** "Under the current promotion rules, how many confirmation passes per lesson and per batch are expected from a learner whose true solo rate is below the bar, and does that count predict the final solo win rate?" Excluded from RQ-046; zero compute from saved windows (W01); overlaps RQ-070 and RQ-079, so the owner may prefer to fold it into RQ-070.
- **RQ-NEW-3.** "Does the same seed reproduce the same training on a different machine?" Excluded from RQ-019; needs a second machine; low priority; listed so the exclusion is visible.
- **RQ-NEW-4.** "What is the effect of the legality mask on a cold start's solo win rate at a seed count that can resolve a 0.10 difference?" Excluded from RQ-043; about 18 seeds, 57 h by the audit; trigger: an architecture or interface campaign wants the mask as a default.
- **RQ-NEW-5 and RQ-NEW-6.** "Does a heterogeneous population of learned personalities produce more varied tribute strategy than one shared policy?" and "Does a sponsor mechanism that pays entertaining play in resources change tribute strategy?" Proposed as the split of RQ-060 when it reopens (simulator v2 M1 and M8), so each has its own evidence.

## A.6 Deferrals that could be pulled forward cheaply (under 10 h each)

Where capacity allows, investigating is preferred to deferring. These can move forward at or under 10 h of compute, on the 1.06 / 1.56 h basis; each still needs the trigger noted.

| Question | Compute h (expected / conservative) | What pulls it forward | Condition |
| --- | --- | --- | --- |
| RQ-010 | 0 marginal | Cross-play cells added to the payoff matrix (W03) | Both champion kinds are in the bank |
| RQ-056 | 1.0 / 1.6 | Golden extension (W30) | 3 lane-days of engineering |
| RQ-071 (retrospective part) | 0 | W01 stop share by lesson | Zero compute |
| RQ-038 | 0.5 / 1.0 | Extra games for hurt decisions beside W20 | W20 champions exist |
| RQ-039 | 4.2 / 6.2 | Off arm against the W20 default arm | W20 default arm reused |
| RQ-033 | 8.5 / 12.5 (conservative over 10) | Horizon cells with W17 | Only if cold REINFORCE learns; expected figure under 10 |
| RQ-063 | 8.5 / 12.5 (conservative over 10) | 7B beside 7A (W29) | Only if 7A shows a deficit |
| RQ-031 | 8.5 / 12.5 (conservative over 10) | Mask arm beside P15 flags | P15 exists |

The first five rows together cost about 5.7 h expected and 8.8 h conservative, plus the lane-days of engineering in the table. The last three are conditional and each costs 8.5 / 12.5 h. The remaining deferrals either exceed 10 h (RQ-030, RQ-064, RQ-067, RQ-075, RQ-088, RQ-041 at the conservative figure) or wait on simulator v2 (RQ-036, RQ-044, RQ-060).


## A.8 Owner decisions of 2026-12-26 and the routes back

Recorded in RESEARCH_DECISIONS.md, entry "2026-12-26, night", item 1. In summary: no question is retired; RQ-035 and RQ-043 stay active; RQ-021 and RQ-046 are narrowed with their historical objectives preserved; RQ-018, RQ-019, RQ-028 and RQ-054 are closed within their explicitly demonstrated scopes; all questions stay in the completion denominator; independent replication stays a distinct evidence milestone. Every supporting entry in A.7 carries an "Owner decision 2026-12-26" line, and the A.1 table dispositions are superseded by it where they differ (RQ-019 and RQ-054 are closed within scope, not kept open; their undemonstrated parts are the new questions RQ-097 and RQ-098).

Deferrals are sequencing decisions, never an exclusion after June 14. Each has a prerequisite, a review date or decision point, a proposed investigation, a cost and a route back into the active roadmap.

| Question | Named prerequisite | Review date or decision point | Proposed investigation | Estimated cost | Route back into the roadmap |
| --- | --- | --- | --- | --- | --- |
| RQ-056 (A-03) | Golden coverage of genetic, NEAT, imitation, self-play, combat lessons, fine curriculum, six-worker pools (before any change that relies on it) | Review 2027-03-01; any second stall | Extend goldens and rerun the byte-identical check; stall diagnosis on recurrence | 1.1 / 1.6 h; 3 lane-days | W30 (P0) and the release gate |
| RQ-010 (A-04) | Payoff matrix with both champion kinds (W03) | O-07 report | Cross-play of lessons-trained and ladder-trained champions | 0 marginal inside W03 (6.4 / 9.6 h); 0.5 lane-day | W03 (P0) |
| RQ-030 (A-08) | Growth support in the width and depth package; not gated on a fixed-size effect | W22 report (decision point, not a gate) | Small fixed, large fixed and growing networks, 4 seeds each; efficiency and retention as outcomes, not only competence | 12.7 / 18.7 h (12 runs); W51 is priced at 17.0 / 25.0 h; 0.5 lane-day | W51 (P1), run beside W22 |
| RQ-031 (A-09) | P15 architecture flags; v2 observation prefix rules (M0) | P15 merge | Masked against unmasked inside the architecture and curriculum campaigns | 8.5 / 12.5 h; 3 lane-days (P15) | W26 architecture core (P0) and curriculum stages |
| RQ-033 (A-10) | Cold REINFORCE learns at all (W17) | W17 report | Horizon test on REINFORCE | 8.5 / 12.5 h; 0.5 lane-day | W17 then W18 (P0) |
| RQ-036 (A-12) | Simulator v2 M9 and M11 | M9 merge | Reward arm against Gamemaker arm with the arena held fixed | 8.5 / 12.5 h; 3 lane-days | W47 (P1) |
| RQ-038 (A-13) | W20 descriptors and a registered equivalence margin | W20 report | More games per champion for hurt decisions; equivalence test | 0.5 / 1.0 h; 1 lane-day | W20 (P0) |
| RQ-039 (A-14) | W20 default arm | W20 report | Placement off against on, 4 seeds | 4.2 / 6.2 h; 0.5 lane-day | W20 (P0) |
| RQ-041 (A-15) | Genetic correctness audit (W02) | W02 report | Frozen-weight mask and smaller-mutation arm, in the hybrid-learning and neuroevolution program | 8.5 / 12.5 h (8 runs); 4 lane-days | W25 then W57 (P2) |
| RQ-044 (A-17) | Simulator v2 M4 and M5; golden coverage | M5 merge | Loot-and-recovery lesson coordinated with inventory and chests | 4.2 / 6.2 h; 4 lane-days | W48 (P1) |
| RQ-049 (A-18) | Opponent pool (RQ-064, RQ-100) | Pool build | Archetype fields as training opponents; champion also among voters | 8.5 / 12.5 h; 1 lane-day | W49 (P1) |
| RQ-060 (A-20) | Simulator v2 M1 and M8; design of RQ-094 to RQ-096 begins now | M8 merge | Personalities (RQ-094), sponsorship institutions (RQ-095), interaction (RQ-096) | 12.7 / 18.7 h; 5 lane-days | W27 and W47 (P0 and P1) |
| RQ-063 (A-21) | 7A result (W29); behaviour, resource and experience-correlation instrumentation (S5) built beforehand | W29 report (an inconclusive 7A does not close it) | Switch off learner-on-learner attacks; separate mechanisms | 8.5 / 12.5 h; 2 lane-days | W29 (P0) follow-on |
| RQ-064 (A-22) | Opponent pool architecture; 7A result | Reduced study fitted before June 14 | Reduced opponent-pool study (RQ-100); adaptive opponents, checkpoint populations, self-play | 42.0 / 62.0 h; 5 lane-days | W49 (P1), major objective |
| RQ-067 (A-23) | RQ-064 result; payoff matrix | Flagship freeze | Exploitability by best-response learners, distinct from held-out opponent evaluation | 34.0 / 50.0 h; 3 lane-days | W28 flagship robustness and W61 |
| RQ-071 (A-24) | Per-lesson target_kl option; W01 retrospective | W01 report | Per-lesson or adaptive target-KL, prospective | 0 retrospective; 8.5 / 12.5 h cells; 1.5 lane-days | W01 then W33 and W53 |
| RQ-075 (A-25) | W13 result and W33 decision | W13 report | Fresh-seed 2 x 2 with the KL simple effect at constant rate | 21.2 / 31.2 h; 1 lane-day | W33 (P1) |
| RQ-088 (A-26) | Single-lever results (RQ-082, 085, 086) | W12 and W14 reports | Joint adaptation after the individual mechanisms | 25.4 / 37.4 h; 3 lane-days | W32 (P1) then W31 |

New research questions registered in RESEARCH_QUESTIONS.yaml (ids after RQ-093):

| Id | Origin | Question in short |
| --- | --- | --- |
| RQ-094 | RQ-060 split | Heterogeneous learned personalities |
| RQ-095 | RQ-060 split | Sponsorship institutions as resource mechanisms |
| RQ-096 | RQ-060 interaction | Personalities by sponsorship institutions |
| RQ-097 | RQ-019 (also covers the proposed RQ-NEW-3) | Cross-worker-count and cross-machine reproducibility |
| RQ-098 | RQ-054 | Seed-level variance components of the pooled tests |
| RQ-099 | RQ-021 (proposed RQ-NEW-1) | Uncontended iteration rate of the extended variants |
| RQ-100 | RQ-064 | Reduced opponent-pool study before June 14 |

The proposed RQ-NEW-2 (lucky passes under current promotion rules) is absorbed by RQ-046, whose scope the owner extended to future promotion mechanisms. The proposed RQ-NEW-4 (powered legality-mask test) stays inside RQ-043, which the owner kept active with a larger study not excluded. The names RQ-NEW-1 to RQ-NEW-6 used in A.5 are the earlier placeholders.

## A.7 Supporting detail per question

### Reading the supporting detail

Each entry lists: the exact question text from RESEARCH_QUESTIONS.yaml; the original motivation; the existing evidence (finding grades as written in FINDINGS.md, experiment ids); why the audit proposed the change; supersession; coverage elsewhere; consequences of removal; a recommendation. Objective ids (O-nn) are those of the June 14 roadmap as quoted by the audit. Dates proposed here are proposals for the owner, not commitments.

Options for each entry use the owner's four dispositions: keep active, keep with narrowed scope, defer with a named trigger and date, retire.

## A.7.1 The three questions the owner named

### A-01. RQ-021 (audit proposal: retire as superseded)

- **Question.** "What do the criterion-time and seconds-per-iteration numbers of extended variants mean, given swap thrash and shared cores?"
- **Motivation.** Experiments 1 and 2 ran through swapping; one lambda cell ran at 33 s per iteration under contention. Hypothesis H-031.
- **Existing evidence.** F-075, grade supported: time-based measures of extended variants are unreliable in experiments 1 and 2. Experiments EXP-1.1, EXP-2.1, EXP-4.8, EXP-5.2. Sources named in the registry: the full-methods README limitations, the lessons-methods paper sections 3.6 and 4.3, and horizon/lambda_cells.csv. The registry gap reads "no corrected iteration rate computed". OPEN_QUESTIONS.md row for RQ-021 asks for the median healthy iteration time per variant from the saved series and a contended flag in cost tables. Status: inconclusive, priority 4.
- **Why retirement was proposed.** The new active-against-elapsed budget ledger records compute honestly from now on, and F-075 already says the legacy times are unusable.
- **Superseded by another question.** Not by a registered question. The ledger is an accounting method, not a question; it answers the future half only.
- **Covered elsewhere.** Future time measures are covered by the ledger and by the wall-clock-against-samples arms of RQ-006 and RQ-048 (O-13, O-15). The meaning of the legacy numbers is covered nowhere.
- **Consequences of removal.** The legacy time columns in the first two papers and in any cost table would lose the only registered item that asks for a corrected rate. Without it nothing would require the contended flag the OPEN_QUESTIONS row asks for. Scientific cost is small but real: a reader could cite a contended 33 s iteration as a cost.
- **Owner decision 2026-12-26.** RQ-021 is narrowed; the original historical objective and conclusions are preserved. The excluded objective (uncontended iteration rate) is registered as RQ-099. Not retired.
- **Recommendation: keep active with narrowed scope.** Narrow the question to the one piece of work it still names: compute the median healthy iteration time per variant from the saved series and flag contended runs. This needs no new compute (the series are saved). Closure trigger: the corrected table exists and the lessons-methods paper and the horizon CSV carry the flag. Do not retire; retirement would not improve any measurement, and it would be a status change that looks like progress.

### A-02. RQ-046 (audit proposal: retire by rule change)

- **Question.** "Are promotions under the 0.10 bars learning rather than luck?"
- **Motivation.** Fifth-paper hypothesis 2 (H-066); the analyst's note asked for attempts, confirmations and expected lucky passes per lesson.
- **Existing evidence.** F-027, grade supported: luck accounts for 8.0 of 362 confirmation batches passed in experiment 5 (2.2 per hundred), above the paper's pre-stated threshold of one per hundred; 9,502 windows, 5.7 lucky passes expected on beat 1 (from the registry notes). F-028, grade supported: the cold learner is forced most often on hunt 1 passive (32 of 44) and then beat 1 (22 of 44). Experiment EXP-5.3; analysis script experiments/analyze_promotions.py. Status: mixed; follow-up RQ-051. The audit records the evidence status as inconclusive and historical.
- **Why retirement was proposed.** The 0.10 rules are retired, so a new experiment on them has no use. H2 as stated was missed (2.2 against under 1 per hundred).
- **Superseded by another question.** Partly by RQ-047 (is a criterion pass a tournament edge), RQ-070 (promotion criteria predict final competence), RQ-079 (forced promotions and mastery), and RQ-051 (gate height against patience). None asks the luck-rate question under current rules.
- **Covered elsewhere.** The retrospective in O-03 (99 plus 64 runs) and O-20 touch promotion quality, but they predict competence; they do not report a lucky-pass rate.
- **Consequences of removal.** The one measured lucky-pass rate (2.2 per hundred) is the reference any new promotion rule must be compared with. A retired question would leave F-027 and F-028 linked to a closed id and would orphan the luck diagnostic that RQ-051, RQ-070 and RQ-079 need as a covariate.
- **Owner decision 2026-12-26.** RQ-046 is narrowed with its original historical objective and conclusions preserved, and extended to future promotion mechanisms (stagnation-dependent patience, prolonged floor exposure, reheating, oscillatory schedules, remediation); genuine mastery is distinguished from forced progression. Not retired.
- **Recommendation: keep active with narrowed scope.** Keep the question, mark the 0.10-rule result as final within its scope (hypothesis missed, F-027), and re-aim the open part at the current rules: report expected lucky passes per lesson and per batch from the saved windows of the 99 plus 64 runs. This is zero compute and feeds RQ-070 and RQ-079 directly. If the owner prefers a clean registry, the alternative is to close the historical question as answered within scope and register a successor question for the current rules; this package prefers narrowing because it keeps the F-027 link intact.

### A-03. RQ-056 (audit proposal: deferred post-June 14, low priority, kept open)

- **Question.** "Does the 0.12.0 speed release change any training outcome, and what caused the one unexplained stall?"
- **Motivation.** The charter's exactness gate. Hypothesis H-079.
- **Existing evidence.** F-009, grade confirmed: release 0.12.0 changes no simulation or PPO outcome and speeds a 16-game, 6-worker iteration 3.13 times. CHANGELOG 0.12.0 Measured: 117 games and 3 PPO records with 0 differing fields; 5.16 to 1.65 s. Release report sections 06 to 11: one stall in eleven invocations, 22 clean since. Goldens in tests/golden/baseline.json. Gaps: the goldens omit genetic, NEAT, imitation, self-play, five combat lessons, the fine curriculum and six-worker runs; the stall was not reproduced. No registered experiment. Status: supported; audit status: confirmed within scope, for the brains the goldens cover only.
- **Why deferral was proposed.** The question is low priority for the June 14 objectives and nothing in the roadmap depends on it.
- **Superseded by another question.** No.
- **Covered elsewhere.** The golden gate in tests/golden guards the covered brains on every release. The PyTorch backend (approved in the owner's entry) and simulator v2 milestone M0 (which needs a byte-identical all-flags-off check) both rest on the same equivalence claim for the uncovered brains.
- **Consequences of removal or open-ended deferral.** The equivalence claim would stay silently limited to the brains the goldens cover, and two approved changes (the PyTorch backend and simulator v2) are about to rely on it. An unexplained stall with no named trigger could recur in a long run with no owner for the diagnosis.
- **Owner decision 2026-12-26.** Deferred as sequencing. Review date 2027-03-01 and a recurrence-triggered stall investigation approved; the golden-coverage extension is an engineering prerequisite completed before merging any change that relies on it; performance and reliability work continues every release.
- **Recommendation: defer with named triggers and a date, not permanently.** The question should be examined before it is relied upon. Proposed triggers: (1) extend the goldens to the uncovered brains and configurations before the PyTorch backend is merged or v2 M0 is merged, whichever is first; (2) any second stall, which starts a diagnosis the same day; (3) a review date of 2027-03-01 at which the owner either accepts the golden extension as done or re-plans it. The golden extension is engineering of about a few days and uses no research compute.

## A.7.2 Closures proposed by the audit (4)

### A-05. RQ-018 (proposed: closed within scope)

- **Question.** "What killed the lesson run, and does the fix hold?"
- **Motivation.** The 60-hour experiment-2 run was killed by the kernel before its tournament.
- **Evidence.** F-074, grade confirmed (a showcase recording kept per iteration was a harness defect, and the fix held); F-075 grade supported. EXP-2.1, EXP-2.3, EXP-2.4. Status: supported.
- **Why closure.** Established within scope; the defect is fixed and later runs completed.
- **Superseded by:** none.
- **Covered elsewhere:** the harness is checked on every later long run.
- **Consequences of closure.** None identified; a recurrence would be a new defect.
- **Owner decision 2026-12-26.** Closed within its explicitly demonstrated scope.
- **Recommendation: close within scope.**

### A-06. RQ-019 (proposed: closed within scope)

- **Question.** "Does the same seed reproduce the same trainer, across runs and across code versions?"
- **Motivation.** Needed before any cross-run comparison.
- **Evidence.** F-066 grade confirmed (seeded training reproducible across runs and code versions); F-009 grade confirmed. EXP-1, EXP-2, EXP-4.4, EXP-5b.0. Status: supported. The audit's scope note: same machine, same worker count only; a different machine or worker count would be a new test.
- **Why closure.** Answered within a stated scope.
- **Superseded by:** none.
- **Covered elsewhere:** the reproducibility gates required before registered launches (6G entry) cover it for registered runs.
- **Consequences of closure.** If it is closed without the scope written in, a reader could assume cross-machine reproducibility, which was never tested.
- **Owner decision 2026-12-26.** Closed within its explicitly demonstrated scope (same machine, same worker count). The undemonstrated parts (cross-worker-count and cross-machine confirmation) are registered separately as RQ-097.
- **Recommendation (changed after the standard check, A.2): keep open, narrowed; requires a confirmatory test.** The same-machine, same-worker-count result is recorded as established within scope. The open work is a registered 1, 3 and 6 worker byte-compare (about 1.1 / 1.6 h, 1 lane-day), kept as a release gate. Cross-machine reproducibility is proposed as RQ-NEW-3.

### A-07. RQ-028 (proposed: closed within scope)

- **Question.** "Do the 0.8.0 hunting lessons (kills per copy against a bar of 0.5) teach hunting?"
- **Motivation.** The user's observation on day one of experiment 3 that the opponent seemed too far away.
- **Evidence.** F-023 grade confirmed (the lessons could not be passed by hunting, an arithmetic and measurement result). EXP-3.1, EXP-3.2. Status: not_supported.
- **Why closure.** The lessons were replaced; the arithmetic shows they could not teach what they were meant to.
- **Superseded by:** RQ-029 (does the corrected hunt lesson let cold starts reach the field), which is active.
- **Covered elsewhere:** folded into O-20 (the hunt 1 passive study).
- **Consequences of closure.** None identified; the live question is carried by RQ-029.
- **Owner decision 2026-12-26.** Closed within its explicitly demonstrated scope (the retired 0.8.0 lessons).
- **Recommendation: close within scope.**

### A-19. RQ-054 (proposed: closed after a status update)

- **Question.** "Is the experimental unit the training run or the game, and are the pooled tests valid given that 75 games share one champion?"
- **Motivation.** The charter's standard; every pooled frontier test treats 300 games as independent.
- **Evidence.** F-069 grade supported (a methods fact: pooled tests treated 300 games from four champions as independent); F-028 and F-078 cited. EXP-4.3, EXP-5.3, EXP-5b.1. Registry status proposed (stale).
- **Why closure.** Seed is the unit since 6A; the registry status is behind the practice.
- **Superseded by:** none; RQ-072 (seed share of between-run variation) carries the quantitative follow-up.
- **Covered elsewhere:** seed-as-unit is the standard since 6A and the O-03 variance-components work (RQ-072).
- **Consequences of closure.** None, provided the closure points to RQ-072 for variance components and to F-069 for the pre-6A pooled results that remain pooled.
- **Owner decision 2026-12-26.** Closed within its explicitly demonstrated scope (the unit decision: the run, seed as unit). The undemonstrated part (a seed-level variance-components analysis of the pooled tests, with intervals) is registered separately as RQ-098.
- **Recommendation (changed after the standard check, A.2): keep open, narrowed; requires a seed-level confirmatory analysis.** The unit decision (seed) is recorded as made. The size of the pooled-test distortion is carried by RQ-072 (variance components, zero compute, 1 lane-day, W01).

## A.7.3 Deferrals proposed by the audit (20, with RQ-056 above)

Entries below give the same fields in a compact form. "Trigger" is the named condition proposed for reopening; "date" is a proposed review point (after the June 14, 2027 deadline unless stated).

### A-04. RQ-010

- **Question.** "Is a champion trained through the lessons stronger in the tournament than one trained through the opponent ladder?" Motivation: second-paper hypothesis 4 (H-017).
- **Evidence.** No linked finding. EXP-1.1, EXP-2.1. Status inconclusive; depends on RQ-050. Unit problem: two champions only.
- **Why deferred.** The six-copy ladder regime is retired; RQ-007's no-curriculum control answers the live form.
- **Superseded by:** Partly by RQ-007 (the live form of the question) and RQ-050.
- **Covered elsewhere:** The payoff matrix (RQ-050, RQ-066, O-07).
- **Consequences.** The lessons-against-ladder comparison would exist only as a cell of the payoff matrix, not as a registered contrast.
- **Owner decision 2026-12-26.** Deferral approved with explicit review triggers.
- **Recommendation: defer.** Trigger: the payoff matrix shows the two kinds differ. Date: review at the O-07 report.

### A-08. RQ-030

- **Question.** "Does a network that grows between lessons (Net2Wider from 16 units) learn as well as one starting at (64, 32), and does growth preserve what was learned?" Motivation: fourth-paper question 2 (progressive-neuroevolution brief). H-042, H-043.
- **Evidence.** F-057 supported (growth preserves the policy), F-058. EXP-4.2, EXP-4.1. Status awaiting_confirmation. Needs seeds.
- **Why deferred.** Growth at four seeds is not worth running until O-18 shows size matters.
- **Superseded by:** None.
- **Covered elsewhere:** RQ-004 (network size, O-18) covers whether size matters; growth itself is covered nowhere.
- **Consequences.** The preservation half (F-057) stays established; the learning-as-well half stays unreplicated.
- **Owner decision 2026-12-26.** Deferral approved. A fixed-network size effect is not a prerequisite; growth may help sample or compute efficiency or retention without improving final competence; compare small fixed, large fixed and growing networks.
- **Recommendation: defer.** Trigger: O-18 shows a size effect. Date: review at the O-18 report.

### A-09. RQ-031

- **Question.** "Does hiding the inputs and actions a lesson does not need (per-lesson interface masks) change what a cold learner becomes?" Motivation: fourth-paper question 3; masked lessons shipped in 0.8.0 (H-044).
- **Evidence.** F-026 preliminary (no change on one pair). EXP-4.5, EXP-4.1. Status inconclusive. Priority 4.
- **Why deferred.** No result would redirect a campaign; the arm piggy-backs on the P15 flags.
- **Superseded by:** None.
- **Covered elsewhere:** Architecture campaign F (interface structure) if it adds the flags; otherwise nowhere.
- **Consequences.** Masks stay an untested option; also relevant to simulator v2, where observation blocks are masked per lesson (null-block control, section 2.5 of the simulator spec).
- **Owner decision 2026-12-26.** Deferral approved. Integrated with the architecture and curriculum campaigns and with v2 observation-block and action-space changes.
- **Recommendation: defer.** Trigger: P15 flags exist, or the first v2 retrained study needs masks. Date: review when M2 merges.

### A-10. RQ-033

- **Question.** "Can cold REINFORCE use a longer discount horizon?" Motivation: the horizon sweep ran both cold learners (H-048).
- **Evidence.** F-016 preliminary (two seeds, same direction at every long discount). EXP-4.3. Status supported.
- **Why deferred.** Uninterpretable while cold REINFORCE learns nothing (F-010).
- **Superseded by:** None.
- **Covered elsewhere:** RQ-032 covers the horizon for PPO (O-14); O-12 asks whether REINFORCE can learn at all; the REINFORCE horizon is covered nowhere.
- **Consequences.** The horizon question for REINFORCE stays open.
- **Owner decision 2026-12-26.** Deferral approved with explicit review triggers.
- **Recommendation: defer.** Trigger: O-12 shows cold REINFORCE learns at all. Date: review at the O-12 report.

### A-11. RQ-035

- **Question.** "Does a bigger win bonus relative to the survival tick turn evasion into aggression (the survival-against-victory frontier)?" Motivation: the reward brief's Pareto grid (H-052).
- **Evidence.** F-045 preliminary (at one seed, the warm REINFORCE team won fewer games at the larger win bonus). EXP-4.4, EXP-5.3. Priority 3. Needs win 5 against 20 at 5 seeds.
- **Why deferred.** Direction is already consistent, and the roadmap's reduced reward arm set omits it.
- **Superseded by:** None.
- **Covered elsewhere:** The sparse arm of O-17 bears on the mechanism but does not vary the win bonus; RQ-045 covers the frontier as a whole.
- **Consequences.** The only registered reward-scale question on survival against victory would be lost; the frontier result (RQ-045) is the headline reward question.
- **Owner decision 2026-12-26.** RQ-035 stays active.
- **Recommendation: keep active, folded into O-17 as one extra pair of arms** if the descriptor panel is already running (marginal cost is two arms at the seeds already scheduled). If O-17 is capped, defer with trigger "O-17 finished and a descriptor panel exists", date at the O-17 report.

### A-12. RQ-036

- **Question.** "Is boring play better cured by changing the tribute's reward or by a more impatient Gamemaker?" Motivation: the reward brief's spectacle question; the slow Gamemaker circle is a recorded default (H-053).
- **Evidence.** F-067 preliminary (a faster Gamemaker kills every tribute including the imitation control; one seed). EXP-4.4. Status awaiting_confirmation.
- **Why deferred.** The design needs the tournament arena held fixed, which belongs to the rule-based Gamemaker baselines of simulator expansion.
- **Superseded by:** None.
- **Covered elsewhere:** Simulator spec section 8 (rule-based Gamemaker, entertainment proxies), once built.
- **Consequences.** None until institutions exist; changing a default would also need the owner's decision (planning gate).
- **Owner decision 2026-12-26.** Deferral approved with explicit review triggers.
- **Recommendation: defer.** Trigger: M9 and M11 merged. Date: review at that merge.

### A-13. RQ-038

- **Question.** "Does the size of the injury penalty set the attack-or-flee choice when hurt?" Motivation: the reward brief's P(attack given health, weapon advantage, field size) measure (H-056).
- **Evidence.** F-044 preliminary (nothing moved between -0.5 and -3; the 0 to -0.5 step matters), F-049. EXP-4.4, EXP-5.3. Hurt decisions: 2 to 14 per champion.
- **Why deferred.** Cannot be closed as flat without an equivalence test (grading rule 6); descriptors from O-17 may supply the sample.
- **Superseded by:** None.
- **Covered elsewhere:** The O-17 behaviour descriptor panel, partly.
- **Consequences.** A null could be misread as "flat" if the question is dropped without the equivalence test.
- **Owner decision 2026-12-26.** Deferral approved with explicit review triggers.
- **Recommendation: defer.** Trigger: O-17 descriptors give enough hurt decisions per champion. Date: review at the O-17 report.

### A-14. RQ-039

- **Question.** "Does the placement bonus discourage perpetual stand-offs without changing wins?" Motivation: draws were common for hiders (H-057).
- **Evidence.** F-042 preliminary (without the placement bonus the warm REINFORCE team fell below six-voter parity; cold PPO unchanged). EXP-4.4. Status awaiting_confirmation.
- **Why deferred.** Priority 4; F-049 bears on the warm half.
- **Superseded by:** None.
- **Covered elsewhere:** Reward descriptors from O-17, later.
- **Consequences.** The placement-bonus trend stays a trend.
- **Owner decision 2026-12-26.** Deferral approved with explicit review triggers.
- **Recommendation: defer.** Trigger: O-17 report. Date: review at that report.

### A-15. RQ-041

- **Question.** "Would frozen structure (as in Cascade-NEAT) or smaller mutation steps protect a warm genetic start from forgetting?" Motivation: fourth-paper 4.1 (H-060).
- **Evidence.** F-073 preliminary (the warm GA lost the teacher's survive skill within a thousand generations; one seed). EXP-4.6. Status proposed; depends on RQ-023.
- **Why deferred.** Needs new GA code and the audit result first.
- **Superseded by:** None.
- **Covered elsewhere:** RQ-023 (warm GA retention, O-19) covers the problem; the frozen-structure remedy is covered nowhere.
- **Consequences.** The hybrid neuroevolution track stays untested; the genetic methods audit stays the gate.
- **Owner decision 2026-12-26.** Deferral approved. Kept in the hybrid-learning and neuroevolution program after the genetic correctness audit.
- **Recommendation: defer.** Trigger: O-01 audit result and O-19 complete. Date: review at O-19.

### A-16. RQ-043

- **Question.** "Does the legality mask help a cold start?" Motivation: built in 0.9.0, off by default; fifth-paper hypothesis 6 (H-062).
- **Evidence.** F-059 preliminary (the mask took cold PPO up the whole ladder on one seed; not replicated at four seeds), F-060 supported. EXP-5.4, EXP-5b.2. Status inconclusive. Priority 3. The audit's estimate: about 18 seeds, 57 h.
- **Why deferred.** Cost against value: 57 h is probably not worth it.
- **Superseded by:** None.
- **Covered elsewhere:** Nothing covers it; the mask stays a paired control.
- **Consequences.** A feature that is on a single positive seed would remain without an interval.
- **Owner decision 2026-12-26.** RQ-043 stays active. The inexpensive reanalysis runs now; a larger study is not excluded if v2, new architectures or larger action spaces justify it (RQ-NEW-4 is therefore not registered separately).
- **Recommendation: keep active as a cheap upper-bound report, not a 57 h run.** Compute, from the four existing seeds and 300 games per arm, the largest effect compatible with the data and report it. Defer the large design with trigger "an architecture or interface campaign (F) wants the mask as a default", date at that decision. This keeps the question honest without a compute spend.

### A-17. RQ-044

- **Question.** "Does the fine curriculum's loot-and-recovery lesson change what a cold learner learns?" Motivation: built in 0.9.0 and never run (fourth-paper 4.5, H-063).
- **Evidence.** None. Status proposed. Needs golden coverage, then a pilot.
- **Why deferred.** Chests and inventory are approved simulator extensions, and loot should be redefined there first.
- **Superseded by:** None.
- **Covered elsewhere:** Simulator spec section 5 (inventory, chests), once built; the v1 lesson has no other cover.
- **Consequences.** If the v1 loot lesson were run first, it would measure a mechanic about to be replaced. Note: the owner's constraints on chests (no crafting; consumable deployment resources) govern the redefinition.
- **Owner decision 2026-12-26.** Deferral approved. Coordinated with inventory and chests; the broader curriculum question stays.
- **Recommendation: defer.** Trigger: M4 and M5 merged. Date: review at the M5 merge.

### A-18. RQ-049

- **Question.** "Does the field's temperament (cowards, brawlers) change what is learned?" Motivation: fifth-paper hypothesis 7; the block brain's presets (H-070).
- **Evidence.** F-064 preliminary (one seed: cold PPO met the criterion against a coward field and never met a hunting bar against a brawler field). EXP-5.5. Depends on RQ-050.
- **Why deferred.** The training-side test needs the opponent pool (RQ-064); the evaluation side is in O-08.
- **Superseded by:** None.
- **Covered elsewhere:** The evaluation side is in O-08; the training side is covered nowhere until RQ-064 exists.
- **Consequences.** The temperament result stays a one-seed observation.
- **Owner decision 2026-12-26.** Deferral approved. Part of the heterogeneous-opponent and opponent-pool campaigns.
- **Recommendation: defer.** Trigger: RQ-064 pool exists. Date: review after 7A (O-26).

### A-20. RQ-060

- **Question.** "Does a heterogeneous population of learned personalities (an aggression, caution, showmanship input), or a sponsor mechanism that pays entertaining play in resources, produce more realistic or more varied tribute strategy than one shared optimised policy?" Motivation: the reward brief (sponsors as the bridge between spectacle and survival; train heterogeneous personalities). No hypothesis is registered.
- **Evidence.** None. Status proposed; depends on RQ-015 and RQ-034.
- **Why deferred.** New simulator features (heterogeneous agents, sponsors, institutions).
- **Superseded by:** None.
- **Covered elsewhere:** Simulator spec sections 3 (attributes) and 8 (sponsors), once built.
- **Consequences.** This is the registry's home for two of the owner's stated research directions; it must not lapse. Do not retire.
- **Owner decision 2026-12-26.** Deferral approved; priority raised. Personalities and sponsorship institutions are separated into distinguishable questions (RQ-094, RQ-095), with their interaction kept as a further objective (RQ-096).
- **Recommendation: defer, with trigger M1 and M8 merged and a date of review at the M8 merge.** Consider splitting it into a personality question and a sponsor-rule question when it reopens, so each has its own evidence.

### A-21. RQ-063

- **Question.** "If six copies in one arena learn worse than one copy in six arenas at equal episodes, is the mechanism fratricide, resource competition, or correlated experience (a low effective sample count)?" Motivation: the brief's block B and gradient-cosine diagnostic (H-092, H-093).
- **Evidence.** None. EXP-7B designed. Depends on RQ-061.
- **Why deferred.** Conditional on 7A showing a deficit; needs kill and encounter logging.
- **Superseded by:** None.
- **Covered elsewhere:** RQ-061 and RQ-062 (7A) measure whether a deficit exists, not its mechanism; the mechanism is covered nowhere.
- **Consequences.** None if 7A finds no deficit; if 7A finds one, this question is the mechanism and must open at once.
- **Owner decision 2026-12-26.** Deferral approved. Sequenced after 7A, with behaviour, resource and experience-correlation instrumentation built beforehand where feasible; an inconclusive 7A does not rule the mechanisms out.
- **Recommendation: defer.** Trigger: 7A (RQ-061, RQ-062) shows a copy-count deficit. Date: review at the 7A report.

### A-22. RQ-064

- **Question.** "Does one learner per arena trained against a field that includes frozen recent checkpoints, a historical league, or block-program archetypes reach a higher standardised solo win rate than one trained against 23 voting brains?" Motivation: the brief's block C and league proposal (H-094 to H-096).
- **Evidence.** None. EXP-7C designed. Depends on RQ-061.
- **Why deferred.** A full league costs about 120 h; a reduced recent-checkpoint and archetype pair can be scoped after O-26.
- **Superseded by:** None.
- **Covered elsewhere:** O-26 (7A) scopes it; the evaluation half of RQ-065 is in O-08; the training half is covered nowhere.
- **Consequences.** RQ-049, RQ-065 (pool-trained half) and RQ-067 all wait on it, so its deferral gates three other questions. It is the most consequential deferral in this list.
- **Owner decision 2026-12-26.** Elevated to a major objective. A reduced opponent-pool study is fitted before June 14 (registered as RQ-100); adaptive opponents, historical checkpoint populations and self-play are central, not incidental.
- **Recommendation: defer with a scoped successor.** Trigger: 7A report. Date: scope the reduced pair within two weeks of the 7A report, and decide at that point whether it fits before June 14.

### A-23. RQ-067

- **Question.** "How much of a champion's solo win rate does a fresh learner trained against it remove (exploitability), and does pool training reduce the loss?" Motivation: Gleave 2020; LITERATURE_REVIEW.md item 14.11 (H-099).
- **Evidence.** None. EXP-7F proposed. Depends on RQ-064.
- **Why deferred.** Trains new learners against frozen champions and depends on RQ-064 and the payoff matrix.
- **Superseded by:** None.
- **Covered elsewhere:** Not covered; the payoff matrix (O-07) measures ranking, not exploitability.
- **Consequences.** The flagship (item 16) claims robustness to unseen opponents; exploitability is the strongest test of that claim, so its absence weakens the robustness evidence for the flagship.
- **Owner decision 2026-12-26.** Deferral approved. Part of the flagship robustness and multi-agent evaluation; exploitability testing is distinct from held-out opponent evaluation.
- **Recommendation: defer.** Trigger: RQ-064 result and payoff matrix. Date: review at the flagship freeze, and state in the flagship report that exploitability was not measured if it has not run.

### A-24. RQ-071

Reconciled 2026-12-26 with the completed 6D (analyses/EXP6D_RESULTS.md, F-082). The earlier text of this entry described 6D as pending; that statement is removed.

- **Question.** "Does a target-KL threshold that varies by lesson, or adapts to the lesson's natural four-pass KL scale, improve on the fixed threshold 6A used, which stopped a different share of the work on each rung?" Motivation: the owner's exploratory question of 2026-12-11 (no hypothesis registered).
- **Evidence (verdicts as registered, unchanged).** F-078, grade "supported as a screening null" (EXP-6A, five seeds per arm): k_strong (target 0.011) difference -2.8, 95 percent interval -8.5 to +2.9, Holm p 0.58, verdict "fails"; k_mild (0.0145) +1.8, -2.9 to +6.5, Holm p 0.58, verdict "inconclusive"; the ladder-stall half is exploratory. F-082c, grade "unsupported" as a lever (EXP-6D, eight fresh seeds, completed): target-KL 0.0145 had no average effect on wins (-1.44, -3.06 to +0.18, category 5 for the average over the schedule levels only; 90 percent TOST -2.78 to -0.10), "not an equivalence claim for KL without the schedule, where the simple effect is -2.88 (-5.17 to -0.58, exploratory)". Exploratory: KL alone stopped 45 percent of updates early and 5 of 8 d_kl runs never reached beat 23; under the schedule the monitor fired on 10 percent. F-079 and F-080 are learning-rate schedule results, not target-KL results.
- **Conflicting evidence kept.** In 6D the target-KL effect depends on the schedule (harm alone, nothing with it), while the registered average over both levels is equivalent within the margin. The two statements do not contradict as registered, but they must not be merged into one claim.
- **Why deferred.** No per-lesson or adaptive target has been tested. The fixed levels of 6A and 6D are the only evidence, and they measured the mechanism the question names: a fixed target stops a different share of updates on each lesson (0.20 to 0.68 on the lessons every run reached in 6A).
- **Superseded by:** none.
- **Covered elsewhere:** the retrospective by-lesson stop share (W01); RQ-057 for the fixed lever.
- **Owner decision 2026-12-26.** Reconciled with 6D; every registered verdict and the conflicting robustness evidence are preserved; adaptive target-KL remains a prospective question, sequenced not excluded.
- **Route back.** Prerequisite: a documented per-lesson target_kl option in RLConfig (not built). Decision point: the W01 retrospective report. Proposed investigation: the natural per-lesson KL scale from unstopped updates, then cells. Cost: retrospective 0 h; cells 8 runs, 8.5 / 12.5 h, 1.5 lane-days. Route: W01, then W33 (6G conditional target-KL arm) and W53 (adaptive KL, stage 8).

### A-25. RQ-075

Reconciled 2026-12-26 with the completed 6D. The earlier text described 6A and 6B as running and 6C and 6D as planned; that is removed.

- **Question.** "Are a learning-rate schedule and a target-KL stop complementary for cold PPO (they address different failure modes and their effects add or more than add), redundant (both cap the step and one suffices), or antagonistic?" Motivation: the owner's exploratory question of 2026-12-11 (H-101 to H-103).
- **Evidence (verdicts as registered, unchanged).** EXP-6D, a blocked 2 x 2 on eight fresh seeds (S2 = 23 to 30), one code version, 32 runs; the interaction is exploratory by registration. Interaction +2.88 wins as a difference of differences (-0.36 to +6.11, Holm p 0.158), category 4a, inconclusive as registered. The paired per-seed check disagrees: p 0.015 (+0.76 to +4.99); an exact sign-flip of the eight per-seed interaction contrasts gives 0.031; the permutation check (0.300) is conservative when the schedule effect is large; the KL and interaction rows are scaled copies of each other in this data set because d_sched and d_both both average exactly 12.00. On time to the criterion the interaction is -217 iterations (-753 to +318, p 0.409, 4a). F-082 states: "Not a finding." H-101 (a positive interaction) status stays untested. Exploratory reading in the results page: redundancy under the schedule and harm without it. Robustness evidence from 6F stage 1 (EXP6D_6F_COMPARISON.md section 3.5): 6F's S64 minus C64 simple effect (+0.75, blocked) does not reproduce 6D's +3.38, and about 1.43 of 6D's headline +4.81 comes arithmetically from the target-KL arm; the competence comparison is not at equal training.
- **Why deferred.** 6D could not settle the interaction at eight seeds; a prospective fresh-seed test, with the simple effect of target-KL at a constant rate as a registered outcome, is the remaining route (H-102, H-103; designs/EXP6F_FACTORIAL_PROPOSAL.md section 8).
- **Superseded by:** none.
- **Covered elsewhere:** the 6D 2 x 2 (complete); the 6G conditional target-KL arm (W33) if it is run.
- **Owner decision 2026-12-26.** Reconciled with 6D; verdicts and conflicting robustness evidence preserved; sequenced, not excluded.
- **Route back.** Prerequisite: the W13 (6G stages 1 and 2) result and the W33 decision. Decision point: the W13 report. Proposed investigation: fresh-seed 2 x 2, 5 seeds a cell. Cost: 20 runs, 21.2 / 31.2 h, 1 lane-day (W33 is priced at 17.5 / 25.8 h for its own arm). Route: W33 (P1).

### A-26. RQ-088

- **Question.** "After each lever is isolated, do rate, batch, target-KL and patience adapt jointly better than the best single-lever recipe, and is the interaction positive?" Motivation: the owner's long-run aim (RESEARCH_DECISIONS.md item 7 of 2026-12-25; CURRICULUM_OPT_ROADMAP.md section 6; H-114).
- **Evidence.** None. EXP-6D, EXP-6F bear indirectly. Depends on RQ-082, RQ-085, RQ-086.
- **Why deferred.** Long-term by registration: it needs the single-lever results first.
- **Superseded by:** None.
- **Covered elsewhere:** Each single lever is covered by RQ-057, RQ-078, RQ-082, RQ-085 and RQ-086; the joint question is covered nowhere.
- **Consequences.** None before its prerequisites exist.
- **Owner decision 2026-12-26.** Deferral approved. A culminating optimisation investigation after the individual mechanisms, connected to learning-rate floors, reheating, adaptive patience, evaluation cadence, batch size, optimiser state and update frequency.
- **Recommendation: defer, as registered.** Trigger: RQ-082, RQ-085 and RQ-086 each have a result. Date: review at the last of those.

## A.7.4 Summary of Part A

| Recommendation | Count | Entries |
| --- | --- | --- |
| Keep active | 2 | A-11 (RQ-035, folded into W20), A-16 (RQ-043, as an upper-bound report) |
| Keep with narrowed scope | 4 | A-01 (RQ-021), A-02 (RQ-046), A-06 (RQ-019), A-19 (RQ-054) |
| Defer with named triggers and a date | 18 | A-03, A-04, A-08, A-09, A-10, A-12, A-13, A-14, A-15, A-17, A-18, A-20, A-21, A-22, A-23, A-24, A-25, A-26 |
| Close within scope | 2 | A-05 (RQ-018), A-07 (RQ-028) |
| Retire | 0 | none |

Owner outcome (2026-12-26, A.8): 0 retired; RQ-018, RQ-019, RQ-028 and RQ-054 closed within their demonstrated scopes (2 further new questions register the undemonstrated parts of RQ-019 and RQ-054); RQ-021 and RQ-046 narrowed; RQ-035 and RQ-043 active; 18 deferrals approved as sequencing with routes back. The table above is the audit-lane recommendation before the owner decided.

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
