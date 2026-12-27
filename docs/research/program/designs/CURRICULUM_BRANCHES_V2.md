# Curriculum branches for simulator v2 (proposal)

Status: proposal, not authorised. Everything below is a design for the owner and the review lanes to accept, change or
reject. No lesson, flag or threshold here is adopted. Written 2026-12-26 on the owner's decisions of that date
(RESEARCH_DECISIONS.md, "2026-12-26, late night", items 5, 6 and 7). Mechanics named here come from
[SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) (Part I, and Part II sections 14 to 23, which govern where they differ;
milestones M0 to M14 with the splits of section 21). Part II is itself a proposal, and open decisions B-25 to B-32 are in
[SIMULATOR_V2_DECISIONS.md](SIMULATOR_V2_DECISIONS.md). The owner has approved the minimum viable chest (M4a, M5a,
sponsor container), risk attitude with a risk-neutral baseline (B-24) and the usability audit; the B0 to B4 definitions
and scope option P await review.

## 1. What problem this solves

The owner listed twenty lessons for the new mechanics (chests, inventory, caches, sharing, dissolution, fire, signals,
attribute-adapted strategy). A flat list of twenty lessons would repeat the mistake the existing curriculum work already
studied: a long ladder where each rung is a separate campaign, with mastery of early rungs forgotten later (RQ-040) and
forced promotion producing lessons that were never learned (RQ-046, RQ-079). This page groups the lessons into branches
that share a mechanic and a prerequisite, so one branch is one coherent experiment, and it states how to tell what was
taught from what the agent discovered. The behaviours are never hard-coded as the definition of intelligence or
strength: a lesson supplies a situation and a chance to learn; whether a skill appears in unscripted play is measured.

## 2. How this connects to what exists

| Existing item | Connection |
| --- | --- |
| [CURRICULUM_OPT_ROADMAP.md](CURRICULUM_OPT_ROADMAP.md) stages 1 to 10 | That roadmap optimises the v1 ladder (learning-rate schedules, patience, forced promotion, remediation). It is unchanged. Branches inherit its machinery: promotion by criterion with a fresh confirmation batch, patience, and remediation. Stage 5 (forced promotion and remediation) and stage 7 (recovery schedules) are the natural place to decide how a branch handles a stalled lesson. |
| RQ-040 retention panel | The retention probes of section 7 extend it to v2 skills. |
| RQ-044 loot-and-recovery lesson | Becomes part of branches B and D1. |
| RQ-031 interface masks | A branch lesson may hide observations and actions it does not need; RQ-031 is the test of whether that matters. |
| RQ-046, RQ-079, RQ-087 | Promotion mechanisms and remediation apply per branch lesson; mastery is measured by the probes of section 5, not by promotion alone. |
| Research tracks (twelve, through June 14) | Curriculum mastery, stagnation and retention (track 2); resource economics and institutions (9); cooperation, competition and population dynamics (10); heterogeneous agents, beliefs and uncertainty (8); robustness and generalisation (11); the integrated flagship (12). Opponent pools (7) supply the co-players for branches C and D. |
| v1 experiments (6D to 6F) | All remain `hg-env-1.0` results. Branches run only in v2 and never alter a historical result. |

## 3. Lessons and the branch each belongs to

Lesson ids L1 to L20 follow the order of the owner's list (item 6, with the attribute and signalling items of item 5).

| Id | Lesson | Branch |
| --- | --- | --- |
| L1 | Claiming and using chests | A |
| L2 | Inventory and stored-resource management | A |
| L3 | Establishing and protecting caches | B |
| L4 | Recovering and relocating chests | B |
| L5 | Sharing with allies | C |
| L6 | Protecting resources after dissolution | D2 |
| L7 | Looting or breaking former allies' or opponents' chests | D1 |
| L8 | Recognising abandoned resources | D1 |
| L9 | Evaluating acquisition risk | D1 |
| L10 | Warmth and exposure | E |
| L11 | Fire for warmth and cooking | E |
| L12 | Responding to smoke and other signals | F |
| L13 | Concealment, distraction and decoys | F |
| L14 | Adapting hunting, evasion and environmental strategy to attributes and relative strength | G |
| L15 | Remembering resource locations | B |
| L16 | Protecting previously shared resources | C |
| L17 | Finding relocated storage | D1 |
| L18 | Changing locks where enabled | D2 |
| L19 | Anticipating dissolution | D2 |
| L20 | Choosing among defence, concealment, relocation and abandonment | D2 |

Lessons L15 and L17 are two sides of one memory skill (storing and retrieving a location); L15 sits in branch B because
it is needed before relocation is useful, and L17 in D1 because it is a former ally's task.

## 4. Branches and prerequisite graphs

Eight branches. The prerequisites are of two kinds: simulator milestones (M-numbers from the specification) and earlier
lessons. A branch is not started until both exist and have passed their tests. All of it is a proposal.

| Branch | Lessons | Mechanic prerequisites (milestones; spec sections) | Lesson prerequisites |
| --- | --- | --- | --- |
| A. Chest basics and inventory | L1, L2 | M4a, M5a: claim, deposit, withdraw, empty-before-moving, deploy (14) | the existing v1 survival lessons |
| B. Caches, recovery and location memory | L3, L4, L15 | M5a recover and redeploy (14, 17), M2 chest records, location memory and forgetting (15.4); M5b for move time, seal and wear | A |
| C. Sharing and shared resources | L5, L16 | M10 alliances (needs M2, M4a, M5c), M4b give, M5c permissions (15) | A, B |
| D1. Opportunism and search | L7, L8, L9, L17 | M5b damage and abandonment (14.5, B-25), M5c mechanism knowledge (15), M2 (15.4), M1 attributes for risk | A, B (L5 is not a prerequisite; where M10 exists, allied access is an optional contrast) |
| D2. Protection decisions under dissolution | L6, L18, L19, L20 | M10 with the dissolution log (18), M5c, M5d changeable lock and configurations C1 to C4 (16) | B, C, D1 |
| E. Thermal survival and fire | L10, L11 | M6 climate and thermal reserve, M7a fire, heat and cooking (20) | the existing v1 survival lessons |
| F. Signals, concealment and decoys | L12, L13 | M7b smoke, light and cover (20), after M7a; M2 perception | E; D1 helps for pursuit |
| G. Attribute-adapted strategy | L14 | M1 attributes, M6 for environmental strategy, B-04 independent-attributes control | the v1 hunting and combat lessons; E for environmental parts |

Prerequisite graph on the milestones of spec section 21 (an arrow means "must precede"):

```
Milestones: M0 -> M1 -> M2 -> (M4a ->) M5a -> M5b
                              M5a -> M5c -> M5d
                              M5c -> M10 -> M9b (with M9, M11) -> M14
            M1 -> M6 -> M7a -> M7b
            M4a -> M4b

Branches:   v1 survival lessons -> A [M4a, M5a] -> B [M5a, M2]
            B -> C [M4b, M5c, M10] -> D2 [M10, M5d]
            B -> D1 [M5b, M5c] -> D2          (no C -> D1 edge; L5 is an optional contrast, not a prerequisite)
            v1 survival lessons -> E [M6, M7a] -> F [M7b]
            v1 hunting lessons -> G [M1; M6 and E for environmental parts]
```

Only A and most of B are inside scope option P (not yet approved). D1, D2, C, E and F depend on milestones that
spec section 21 places outside it; it ranks M5b, M5c, M10, M5d, then M9b, M6 and M7 next. The order inside a
branch follows the lesson table; lessons inside a branch are not permuted in the first study (a permutation test of
lesson order is a later design).

## 5. Mastery measures per branch

A mastery measure has two parts, both computed from run logs. A probe is a scripted starting situation placed by a
scenario generator, so the situation does not depend on the learner stumbling into it. A frequency measure counts the
skill in unscripted games. A skill counts as learned in the strong sense only if it passes both. Criteria are
placeholders; thresholds are fixed at design time, before reading results.

| Branch | Probe (scripted situation) | Frequency in unscripted full games | Notes |
| --- | --- | --- | --- |
| A | Stocked and empty unclaimed chests placed near the tribute; score the share of correct claim, empty-before-move and collect sequences | claims per tribute per game; collect-after-empty sequence rate; inventory overflow events | The action-sequence checks mirror the state-machine invariants. |
| B | An empty owned chest and a safe site; score recover and redeploy to the site; a displaced-chest task for location recall after a delay | caches established per game; relocations; recall success after k ticks | Memory probes use the chest record, forgetting limits and belief rules CB0 to CB2 (spec 15.4). |
| C | An ally in need and the tribute holding surplus; an ally-owned chest at risk | units shared per ally-day; selectivity by ally health and trust | Compared against the three sharing regimes of B-10 (none, enforced, learned). |
| D1 | Abandoned, unclaimed and owned chests at several distances with the tribute in varied condition; a relocated chest to find | looting rate; pursuit decisions against distance and condition; rediscovery time | Acquisition risk is scored as acceptance rate as a function of risk, not as a fixed rule. |
| D2 | An alliance about to end, with the tribute holding a stocked chest; each of the four protective options available | protective action rate before and after dissolution; lock-change conditionality; choice mix among defend, hide, move, abandon | Conditionality measures separate learned choice from endowed capability (RQ-105). |
| E | Cold start in a cold region at night, with and without fuel cells nearby | fire-lighting rate by temperature band; thermal-stress deaths; cooking uses | Warmth and cooking multipliers are placeholders. |
| F | A distant fire or smoke signal with a friendly, neutral and hostile source; a decoy option | approach and avoidance by source type; decoy index | Intent is not observable; deception is reported as an association. |
| G | Matched pairs differing in strength and body size; choose hunt, evade or approach | hunt and flee action as a function of relative strength | Needs the independent-attributes control (B-04). |

Mastery reporting follows the statistical reporting standard (STATISTICAL_REPORTING_STANDARD.md): probe score with
interval, unit one training run, seed-blocked. Retention (next section) is measured on the same probes.

## 6. The taught-versus-emergent comparison

Question (RQ-112): for a branch, does an explicit lesson teach the skill better than ordinary training with the
mechanic present?

Arms per branch, with blocked seeds:

| Arm | What the learner sees | What it answers |
| --- | --- | --- |
| T, taught | The branch lesson inserted at its place in the curriculum, then the same later lessons | The effect of explicit teaching |
| E, ordinary training (emergent) | The same curriculum without the lesson, with the mechanic present in the later lessons' environments so discovery is possible | Whether the skill appears through ordinary training |
| R, reference | The same curriculum with the mechanic absent | Baseline for what the mechanic costs or adds to the full game |

Matching rules, proposed: equal total training interactions per run (the taught arm's lesson budget is taken from the
same total, not added to it), the same seeds across arms, the same evaluation panels, and identical optimiser settings.
The lesson changes the data the learner sees as well as its content, so the taught arm differs from the control in more
than the instruction; the design reports that as a limitation rather than denying it.

Spec section 20 defines taught (a lesson, reward term or demonstration aimed at the behaviour, recorded in the manifest)
and discovered (above the random-policy rate by a registered margin in a registered number of seeds, with none of the
three); arm E counts as discovery only under that definition.

Outcomes: branch probe score and frequency (section 5), interactions to the mastery criterion, and the held-out solo win
rate of the final policy. Fixed-policy and retrained-policy evaluation are both reported (SIMULATOR_V2_SPEC.md 2.5): for
lessons the retrained protocol is the content, and the fixed-policy protocol is a check that a frozen v1 policy gains
nothing from the mechanic by itself. Hypotheses H-138 and H-139 are exploratory; sample sizes are set at design time with
a power analysis.

## 7. Retention probes across later lessons

Retention (RQ-113) asks whether a skill survives later lessons. Design, proposed:

- Probe battery: every branch's probes of section 5, kept frozen once registered.
- Schedule: probe every earlier branch at the end of every later lesson, and at the end of the run.
- Measures: retention fraction (probe score after a later lesson divided by the branch's peak score), area under the
  retention curve, and time to recover the skill with a short refresher (links RQ-087).
- Compared across: taught against discovered arms (H-139, two-sided), early against late branches, and with against
  without a rehearsal slice of earlier lessons mixed into later ones.
- Also measure interference, branch by branch: does learning D2 reduce C probes, for example.
- The probe set must be run with the learner frozen and without learning, so probing does not train it.

## 8. Rough run counts (estimates)

Run-count arithmetic only, as estimates, using the project's working figures of 1.06 to 1.56 hours per S64-equivalent
run. A lesson's own length, evaluation panels and probe batteries are not included, and no hours are authorised.

| Study | Runs | Rough hours |
| --- | --- | --- |
| One branch, taught-versus-emergent (3 arms), s seeds | 3 x s | 3 x s x 1.06 to 3 x s x 1.56; for s = 8 (an illustrative number, not a power-analysis result), 24 runs and about 25 to 37 h |
| All eight branches, same design | 24 x s | for s = 8, 192 runs and about 204 to 300 h; not recommended as a first step |
| Retention batteries | no extra training runs; evaluation time only, not estimated here | not estimated |

The seed count is a placeholder; the design-time power analysis sets it. Branches differ in what they need first, so a
first study would pick one branch (A, the cheapest and the dependency of the others) as a pilot of the method.

## 9. Order and relationship to the research questions

Proposed order: A as the method pilot (M4a, M5a), then B, then D1 (M5b, M5c), then C and D2 (M10, M5d), with E (M6, M7a)
and F (M7b) in a second lane if one exists, and G alongside whichever attribute milestone is
ready. RQ links: A, B, D1 (RQ-101, RQ-102, RQ-044); C (RQ-115); D2 (RQ-104, RQ-105, RQ-106, RQ-116); E (RQ-110);
F (RQ-111); G (RQ-110, RQ-117); the taught-versus-emergent design (RQ-112); retention (RQ-113).

## 10. What this page does not do

It does not set lesson criteria, promotion thresholds, parameters or costs; it does not authorise a run; it does not
change the v1 curriculum or its roadmap; and it does not claim any taught lesson will beat emergence. Audience and
entertainment measures, where used by the institution questions it connects to, are simulated proxies.
