# Simulator v2: the 24 decisions with their scientific consequences

Status: for the owner's review, December 2026. This page restates Part B of
[OWNER_DECISION_PACKAGE_2026-12.md](OWNER_DECISION_PACKAGE_2026-12.md) (decisions B-01 to B-23, already cross-checked) and adds B-24 (risk attitude, which Part B does not cover) and,
for every decision, its dependencies and its consequences on ten research dimensions. The owner decided B-01 to B-23 on 2026-12-26 (night); this page records each decision, and B-24 and the proposals below are not yet decided. The mechanics
are in [SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md); the schedule is in [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md).

## Decision table B-25 to B-32 (for the owner, 2026-12-26)

**Decision status, 2026-12-27 (current; it supersedes the status paragraph, the "Items that remain the owner's" list and
the statuses in the tables below, which are kept as the record of what was proposed).**

| ID | Status | What the owner decided |
| --- | --- | --- |
| B-25 | **Approved** | Abandonment timeout off by default, with 48 ticks as an experimental arm |
| B-26 | **Approved with a clarification** | Ownership transfer may clear ownership-based permissions, but must not erase previously acquired knowledge of chest locations or access mechanisms. Knowledge, permission and physical access remain distinct (spec 15.3) |
| B-27 | **Confirmed** | When the death-drop flag is off, the carried chest is retired, with no alternative death-drop mechanism |
| B-28 | **Approved** | Unauthorised deposits into restricted chests are distinguished from deposits into public or unclaimed chests (spec 15.2) |
| B-29 | **Approved as a provisional baseline** | 6 natural, 3 central, plus sponsor containers. Chest abundance and chest density are future experimental variables (RQ-129) |
| B-30 | **Approved** (later, 2026-12-27) | All three rules, and an alliance with only one surviving member still dissolves (spec 19.7) |
| B-31 | **Approved** (later, 2026-12-27) | `r` = 1 is the baseline, with 0.5, 2 and 4 as experimental arms; the credibility cost multiplier and quick-reversal penalty are retained. `r` changes both the budget cost and the audience approval penalty (RQ-130) |
| B-32 | **Approved as an extension** | Retain the solo-victory baseline, and compare full individual rewards against split rewards |

**Standing rule: scope (owner, 2026-12-27).** These decisions are sufficient for now, and the simulator's scope is not to be
expanded further until implementation catches up with the design. The lead applies it this way (lead's implementation,
not the owner's words): no new simulator mechanics or decision items until then; proposals go to a parking list without being designed.

**Parking list** (proposals held, not designed): none.

**Superseded 2026-12-27, later** (the B-30 and B-31 rows as first recorded that day):

| ID | Status | What the owner decided |
| --- | --- | --- |
| B-30 | **Approved in principle as an extension; clarification awaiting the owner's confirmation** | The owner asked to clarify when dissolution becomes suspended, so that joint-victory eligibility does not prematurely prevent voluntary dissolution. The lead's proposal is in spec 19.7 |
| B-31 | **Awaiting the owner after explanation** (not finalised) | The owner asked what `r` = 1 represents, its units and which actions incur the cost (below) |

**B-31: what `r` = 1 means (explanation for the owner; spec section 19.3).**

- `r` is a dimensionless ratio: the cost of the Gamemaker's `revoke_joint` intervention divided by the cost of its
  `enable_joint` intervention.
- Costs are in the Gamemaker's own budget units, separate from the sponsor budget. `c_enable` = 1 unit and
  `c_revoke` = `r` x `c_enable`.
- `r` also scales the simulated audience-approval penalty: `a_revoke` = `r` x `a_enable`, with `a_enable` = 0.05 on a
  0-to-1 proxy scale (`proxy_audience`).
- Only those two Gamemaker interventions, decided at most once per day, incur it. Tributes' grant and revoke actions on
  chest permissions are different actions and cost nothing under `r`.
- `r` = 1 is the symmetric control: revoking joint victory costs exactly what enabling it costs. The sweep is 0.5, 2 and 4.
- The credibility penalty (a revoke within 48 ticks of an enable multiplies `proxy_credibility` by 1 - lambda, lambda 0.3)
  is separate from `r`. Spec 19.3 also has a cost multiplier, 1 + gamma x (1 - `proxy_credibility`) with gamma 1, on top of
  the base costs, so once credibility is below 1 the amount actually charged is higher than the base cost.

**Status of 2026-12-26, superseded 2026-12-27:**

**Status, 2026-12-26, end of day.** B-27 is **decided** by the owner. B-25, B-26 and B-28 to B-32 are **awaiting the
owner**; their entries are proposals. Core option Q is approved and committed. A **flag** is a configuration switch that is off by default. With every flag off the simulator is
`hg-env-1.0`, the frozen benchmark, and the fixed-rule baselines stay the defaults. A **lane-day** is one working day of one
implementation lane; all costs are unmeasured estimates, and "inside Mx" means no separate estimate exists. **Tiers:** P is
the committed minimum (M0, M1, M2, M8, M12, the minimum viable chest, B-24, M9, M11); Q adds M5b and M5c and is
approved and committed (owner, 2026-12-26). **Ext** names a modular future extension (section "Modular future extensions"). Every audience,
entertainment, fairness and credibility value is a **simulated proxy**, not a measured human preference.

| ID | Question | Proposed default (field = value) | Alternatives | Cost | Scientific consequence of the default | Recommendation | Tier |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B-25 | When is a chest abandoned? | `chests.abandon_timeout` = off (only death releases); when on, 48 ticks (range 24 to 192). `chests.abandon_action` = off | Timeout on by default; timeout plus distance; explicit action only | Inside M5b (3 to 4) | A living owner keeps the right to recover. Distant caches stay locked in ownership | Off; study 48 ticks as an arm (revised) | Q |
| B-26 | Do permissions survive an ownership change? | Cleared on release or claim; no field, a rule inside `chests.permissions` = off | Pass to the new owner; keep only public access | Inside M5c (3 to 4) | A new owner starts private. Former grantees still know how to open | Clear | Q |
| B-27 | What happens to a carried chest when its holder dies? | **Decided:** follow the death-drop flag, `inventory.death_drops` (B-07; off by default). On: dropped at the death cell, deployed, empty, unclaimed. Off: retired and recorded in the ledger. No second field | Always drop (would bypass the flag; not adopted); always retire | Inside M5a (5 to 7); the drop branch for chests moves into M5a, unmeasured | With drops off, carried chests give no kill incentive, and the chest supply falls as carriers die, so retired chests are reported per game | **Decided by the owner: the flag is preserved** | P |
| B-28 | May a tribute without permission deposit, knowing how to open? | No: withdraw only, once `chests.permissions` is on. No separate field | Allow deposit | Inside M5c | A rival cannot restock a chest to block its owner moving it. With permissions off (option P) anyone adjacent can | No; allow it as a later arm | Q |
| B-29 | Is the number of chests controlled? | A registered, reported setting of every arm: 6 natural, 3 central, plus sponsor containers. No field yet | Uncontrolled; identical total in all arms | Inside M5a | Storage capacity is visible as a variable. Arms C1 to C3 of the chest study change it on purpose | Control and report; equal totals only where institutions are compared (revised wording) | P |
| B-30 | Do alliances still end below three alive under joint victory? | Suspended for eligible groups while the rule is joint; no field. `gamemaker_rules.victory.mode` = `single` | Always applies; joint groups of three or more only | Inside M10 (7 to 13) and M9b (5 to 8) | Pairs can win jointly. An ineligible pair is still dissolved, labelled forced | Suspend for eligible groups | Ext: victory rules |
| B-31 | Do introducing and revoking a rule cost the same, and is credibility visible? | `r` (revoke cost over introduce cost) = 1; `show_credibility` = off | `r` of 0.5, 2 or 4; show credibility | Inside M9b | A symmetric control. Tributes cannot read a hint about future changes | `r` = 1, sweep the rest, hidden | Ext: victory rules |
| B-32 | Who may win jointly, and what is the reward? | `k_joint` = 2, `T_elig` = 24 ticks, full win reward each | Groups of 3; other ages; split reward | Inside M9b | No last-minute pairs. Total reward paid rises in joint games, so returns are not comparable with single-survivor | As proposed, with a split-reward arm | Ext: victory rules |

**Flag-off check.** No default above changes historical behaviour with its feature off: each applies only when `chests`,
`alliances` or a non-`single` victory mode is on. The earlier B-25 recommendation (timeout on) would have changed the
approved minimum viable chest, so it is revised to off.

### B-27 rule: no silent bypass of the death-drop flag

Owner decision 2026-12-26: the death-drop flag is preserved, and no other mechanic may bypass it silently. The lead reads
"preserved" as option (a) of the B-27 entry: with the flag off, a dead holder's carried chest is retired. The owner is asked
to confirm that off branch when reviewing this table.

1. A **dead tribute's items** are its carried inventory and any chest it was carrying. Deployed chests it owned are not
   carried; they follow the owner rule (unclaimed, contents kept, unmoved).
2. Any mechanic that would move, transfer, destroy or newly expose those items (death drops, looting, alliance sharing or
   dissolution, theft, a sponsor or Gamemaker action, a hazard, clean-up at game end) must read
   `inventory.death_drops` first.
3. With the flag off, no mechanic puts them into the world or into another tribute's hands. They are retired.
4. Each such action appends one event: tick, dead tribute, mechanic, flag value, items, destination or `retired`.
5. **Conservation test (required before the mechanic merges).** For each such mechanic, with the flag on and off: items
   before the death equal items on the ground plus items held plus items retired; with the flag off nothing of the dead
   tribute's becomes obtainable; every change has its event. A mutant that ignores the flag must fail the test.
6. A mechanic that is meant to override the flag needs an owner decision, its own named flag and the same event.

SIMULATOR_V2_SPEC.md and BRIEFING_OPTION_P.md record the decision; this page holds the rule.

### Reconciliation by instruction area

Verdicts: **valid**, **revised** (by the late-night instructions or later approvals), **superseded**, **owner** (conflict or
choice needing the owner).

| Instruction area | Entries that touch it | Verdict per older recommendation |
| --- | --- | --- |
| Recoverable empty owned chests | B-09, B-21, B-25, B-29 | B-09 (a) valid, now an owner rule on every move path. B-21 (a) "no recovery" superseded by late night item 1. B-25 timeout revised to off, since a release ends the owner's right to recover. B-29 see above |
| Relocation after alliance dissolution | B-09, B-21, B-23, B-30; spec 18 | B-23 (a) revised: baseline under single survivor only, four dissolution types. Relocation is `recover`, walk, `deploy`, so it needs an empty chest. Dissolution itself needs M10 |
| Unclaimed storage after an owner's death | B-07, B-22, B-27 | Deployed chests: valid, unclaimed with contents kept (owner rule). Carried chest: follows the death-drop flag (B-27, decided) |
| Persistent knowledge of accessible chests | B-10, B-26, B-28; spec 15 | Valid: dissolution erases no knowledge and revokes no physical access; only forgetting, moving or a lock change remove access. B-26 is consistent with this |
| Intelligence-dependent locks and access control | B-03, B-28; spec 16 | B-03 (a) "perception and memory only" revised: locks gated or scaled by intelligence are optional, flagged configurations with random-assignment controls. An endowment gain is not credited as learned skill |
| Resource economics and property rights | B-07, B-08, B-20, B-21, B-22, B-25, B-28, B-29 | B-08 valid (supply controlled). B-20 (a) valid; its "constraint 3" (consumable chests) superseded. B-21 superseded. B-22 valid, revised: central chests may be claimed and moved once empty |
| Fire, smoke, warmth, cooking, environment | B-01, B-02, B-15, B-17, B-19 | B-02, B-19 valid. B-15 valid; M6 and M7 need benchmarks. B-17 T3c valid but waits for M6. "Not before June 14 with one lane" superseded by parallel lanes; fire and smoke are in R |
| Expanded curriculum lessons | B-01, B-25; CURRICULUM_BRANCHES_V2.md | No older B recommendation on lessons. Lessons using abandonment, permissions, locks or fire need M5b, M5c, M5d or M6 |
| Victory eligibility enabled and revoked | B-12, B-23, B-30, B-32 | B-12 (a)/(b) "team win as a later config" superseded: the Gamemaker may enable and revoke joint victory, six configurations. Single survivor stays the start and the baseline |
| Intervention costs, credibility, audience approval | B-13, B-14, B-31 | B-13 (a) valid; "no proxy is used as a reward" revised: a learned Gamemaker (modes 5 and 6) needs one registered objective with floors. B-14 valid: the proxies stay unvalidated |

### Every older entry against the late-night revisions

| Entries | Verdict |
| --- | --- |
| B-04, B-05, B-06, B-07, B-10, B-11, B-14, B-16, B-18, B-19, B-24 | Valid. B-05 extends to chest-location memory (spec 15.4); a carried chest counts toward B-06 load; new victory and access flags get B-16 version ids |
| B-02, B-08, B-15, B-17 | Valid, with the notes in the matrix |
| B-22 | Recommendation valid; rules extended (claim, move once empty) |
| B-01, B-03, B-13, B-23 | Revised (see the dated notes in each section) |
| B-09, B-12, B-21 | Earlier recommendation superseded (dated notes) |
| B-20 | Recommendation valid; the consumable-chest premise superseded |
| Scope plan, usability audit | One-lane statements superseded: P is the committed minimum, core Q approved and committed (2026-12-26), broader items modular extensions, lanes run in parallel |

### Items that remain the owner's

**Superseded 2026-12-27** by the status block above. Only B-31 and confirmation of the B-30 clarification remain. (Later the same day both were approved.)

B-27 and the contents of Q are decided (2026-12-26, end of day).

1. **B-25, B-26, B-28, B-30, B-31.** Recommendations above can be accepted as they stand.
2. **B-29.** Accept "controlled and reported per arm" rather than one fixed total (recommended), because the chest study
   varies the count. With B-27 decided, retired chests are part of that report.
3. **B-32.** Full reward each (recommended) or split as the default; it sets the incentive to ally.
4. **B-27 off branch.** Confirm that "flag off" means the carried chest is retired (see the B-27 rule).

## Modular future extensions (kept from the broader option Q objectives)

Owner decision 2026-12-26: core Q (M5b, M5c on P) is approved; the broader objectives stay in the roadmap as modules. A
module is not in any committed total. The contract layer is the set of reviewed interfaces in
[PARALLEL_ENGINEERING_PLAN.md](PARALLEL_ENGINEERING_PLAN.md) section 2.1. Every module uses its flag schema, config keys,
random-stream allocation and checkpoint compatibility rules; the column lists what else it touches. A review checks the
condition on the date and reports the result, including "condition not met". Dates are proposals.

| Module | Content | Research questions | Further contract dependencies | Milestone dependencies | Review trigger |
| --- | --- | --- | --- | --- | --- |
| Ext: alliances | M10: alliances, dissolution, sharing | RQ-104, RQ-106, RQ-115, RQ-116 | Entity state (records, items), observation and action layout, event log | M2, M4a, M5c | Q merged; April 15 |
| Ext: locks | M5d: changeable locks, pry | RQ-105 (and RQ-116) | Entity state (knowledge), action layout, event log | M5c, M1 | M5c merged and a study that separates endowed from learned ability; April 15 |
| Ext: victory rules | M9b: changeable victory rules, modes 2 to 4 | RQ-107, RQ-108, RQ-109 | Observation layout (announcements), event log | M9, M10, M11 | M10 and M11 merged; May 15 |
| Ext: fire | M6 climate, then M7a fire and cooking | RQ-110, RQ-117, RQ-118 | Entity state (grid fields), observation layout, event log | M0, M1 (M6); M6 (M7a) | M6: P merged and lane A free, March 31; M7a: M6 passes family review, May 15 |
| Ext: smoke | M7b: smoke and cover | RQ-111 | Observation layout (visibility), event log | M7a | M7a passes its review; May 15 |

## How to read this page

- Milestones M0 to M14 are those of spec section 12. Work packages W27, W28, W47, W48, W50, W60 and engineering item E12 are
  those of the roadmap (E12 is the simulator work: a P0 part for M0, M1, M2, M8, M12 and a P1 part for M4, M5, M9, M11). Effort bands are the spec's: S about a day, M 2 to 4
  days, L 1 to 2 weeks, XL over 2 weeks. All costs are design estimates until the M0 benchmark exists.
- "v1" is the frozen benchmark `hg-env-1.0`. With every flag off, v2 must reproduce v1 byte for byte (spec 2.4).
- Code facts used below, from the current simulator: `Game` owns one `np.random.Generator` (`self.rng`) that is passed to arena
  generation, brain factories, sponsors, movement, hunting and attack, and to the turn-order shuffle in `Game.step`; so any new
  draw taken from it shifts every later v1 draw. `Perception` and `NearbyPlayer` currently expose exact health and a
  threat estimate for every visible player. `hunger_games/sponsors.py` and `hunger_games/gamemaker.py` already implement the v1
  sponsor gifts and the shrinking safe circle; v2 institutions extend them. Water is a terrain with a fixed move success of 0.5.
- Cells say "none" only with a reason. Where a recommendation and an alternative differ materially on a dimension, the cell
  begins with **DIFFERS**.
- The ten dimensions, in the order of every table: learning (agent learning and decision-making); diversity (behavioural
  diversity); strategy (strategic interactions); resources (resource competition); indiv/pop (individual versus population
  performance); partial obs (partial observability and uncertainty); generalisation; evolution/MARL (evolutionary and
  multi-agent research); historical (comparability with v1 results and frozen experiments); compute (tick cost, memory,
  determinism).

## Fixed owner constraints (not options)

From RESEARCH_DECISIONS.md, entries "2026-12-26", "2026-12-26, later" item 7, "night" and "late night". No generalized
crafting, crafting proficiency or chest recipes. No independent swimming characteristic. **Chests are finite, transferable
resources** (late night; this revises the earlier "consumable deployment resource"), acquired through discovery,
sponsorship or natural placement; deployment never destroys one. Stocked unclaimed chests must be emptied before collection
and stocked owned chests before relocation. **No starting-inventory chests** (still holds). Perception is
intelligence-dependent and opponent-health beliefs persist. Perception accuracy, belief updating and risk attitude are three
distinct mechanisms and a study that varies one fixes the other two. Every balancing value is an experimental parameter.
Fixed-rule environments stay as controlled baselines, and no historical experiment is affected. Heterogeneous agents,
environmental specialization, storage, alliances and institutional research are priorities.

## Status of this page and what the owner has decided

On 2026-12-26 (night) the owner decided B-01 to B-23 (RESEARCH_DECISIONS.md, entry "2026-12-26, night", item 2). Each decision
section below begins with a line marked **Owner decision 2026-12-26**, which states what the owner decided, and keeps the
earlier recommendation and alternatives for the record. The owner's wording governs where it differs from the earlier
recommendation. Balancing values stay experimental parameters until reviewed and validated.

**Later the same day** the owner (late night) revised B-09, B-12, B-21, B-22 and B-23, and then approved the minimum viable
chest, B-24 (risk attitude) and the usability audit. **Still awaiting the owner's review:** the B0 to B4 definitions (a
briefing was requested), scope option P (a briefing was requested), and the new decisions B-25 to B-32.

**Revised 2026-12-26 by the owner's decisions on the three briefings:** option P is the committed minimum, option Q the preferred expanded target (superseded later on 2026-12-26: core Q, M5b and M5c, is approved and committed; the broader Q items are modular future extensions), and parallel
engineering lanes are approved. The belief study design B is approved with amendments.

**Revised 2026-12-26, end of day:** core Q is approved and committed; the broader Q objectives are modular extensions;
B-27 is decided; B-25, B-26 and B-28 to B-32 await the owner.

**Revised 2026-12-27:** B-25, B-26, B-28, B-29 and B-32 are approved, B-27 is confirmed, B-30 is approved in principle with
its clarification awaiting confirmation, and B-31 awaits the owner. The decision table's status block at the top governs.

**Revised 2026-12-27, later:** B-30 and B-31 are approved. No item of B-25 to B-32 awaits the owner.

The following **were** proposals when this page was first written (those approved since are marked in their sections): the minimum viable chest (section "Minimum viable
chest"), the minimum persistent health-belief system (section "Minimum persistent health-belief system"), the risk-attitude
decision B-24, the scope plan (section "Scope plan for B-01") and the usability audit. They are marked "Proposal" where they
appear. The owner's earlier request for these four items stands.

## Scope plan for B-01

**Owner decision 2026-12-26.** M0, M1, M2, M8 and M12 are the minimum required scope. This page does not re-argue that
minimum. Other milestones are not automatically postponed: advanced beliefs, inventory, storage, environmental
specialisation, gamemaker institutions and alliances stay in the prioritised roadmap, with inventory and chests first among
them. The question left open, and the subject of this proposal, is the order and cost of the later milestones within the
remaining June 14 capacity.

**Proposal.** Units: a lane-day is one working day of one implementation lane; the roadmap does not say how many lanes are
available for simulator work, so totals are given for the owner to compare against it. Bands are the spec's (S about 1 day, M 2
to 4, L 5 to 10 working days, XL over 10). Every figure marked "author's estimate" is mine, because the spec gives no band
for the item; all are design estimates until the M0 benchmark exists. Machine hours use the roadmap's basis of 1.06 h
expected and 1.56 h conservative per S64 run including the 210 s cooldown.

### Facts that shape the plan

1. **The roadmap already budgets part of the later work.** E12 has two parts: the P0 part (M0, M1, M2, M8, M12; 12 to 18
   lane-days; M1 needed by March 1 for W27, M12 by April 15 for W28) and a P1 part (M4, M5, M9, M11: inventory, chests,
   gamemakers, measures; 14 to 18 lane-days; due May 1). An earlier version of this page priced chests, institutions and
   inventory as extra lane-days on top of the first release. That double counted the roadmap's P1 part, and the corrected
   comparison below is against the budget the roadmap already carries (now 29 to 39 lane-days in all: 23 to 32 in P0, 6 to 7
   in P1, after the chest engineering moved to P0).
2. **The B4 inconsistency is resolved by the owner's B-05 decision**: B0 to B4 are built in the first belief milestone, M2. The
   spec's milestone table (section 12) must be corrected to put B3 and B4 in M2 (they are short rules once the record store
   exists). M3 then keeps B5 to B7, and B8 and B9 stay M13. This makes M2 larger than the spec's band: the author's estimate is 3 to
   5 lane-days instead of 2 to 4 (see the minimum persistent health-belief system).
3. **Chests need two milestones M8 does not provide.** Sponsor chest delivery needs M5, and M5 needs M4; both are in the roadmap's P1
   part, not in the minimum. Until they exist the sponsors deliver v1-style gifts only, and B-08, B-09, B-20, B-21 and B-22 have
   nothing to run, and the flagship tier T3b cannot run. Chests come first among the later milestones, so the plan builds a minimum
   viable chest first inside the P1 part.
4. **Institutional research needs M9 and M11.** W47 (institutional baselines) depends on M9, and B-13's recorders are M11, which
   needs M8 and M9. Both are in the roadmap's P1 part.
5. **Risk attitude has no milestone in the spec.** B-24 proposes one, built in M2.

### Costs of the pieces (author's estimates beyond the spec's bands)

| Piece | Milestones | Lane-days | Where it sits in the roadmap |
| --- | --- | --- | --- |
| Owner's minimum, as the spec has it | M0, M1, M2 (B0 to B2), M8, M12 | 12 to 18 | E12 P0 part |
| Persistent health beliefs (B3, B4, prior for never-encountered opponents, variance, leakage harness) | M2 growth | +1 | Adds to the P0 part |
| Risk-attitude minimum implementation (B-24) | M2 | +2 | Adds to the P0 part |
| Minimum viable chest (with the late-night rules) | M4a, M5a, sponsor container delivery in M8 | 8 to 11 (M4a 2 to 3, M5a 5 to 7, sponsor container 1) | Inside the P1 part |
| Institutions | M9 (M), M11 (S) | 3 to 5 | Inside the P1 part |
| Rest of inventory (give, steal, death drops, B-07) | M4b | 1 to 2 | P1 part, if room |
| Advanced rule-based beliefs | M3 (B5 to B7) | 2 to 4 | P2 in the roadmap |
| Environmental specialisation | M6 (L), M7 (M) | 7 to 14 | P2 in the roadmap |
| Alliances | M10 (L) | 5 to 10 | P2 in the roadmap |

### Option P: the complete scope (proposal, awaiting the owner's review)

Option P is the owner's minimum, plus the approved minimum viable chest, plus the approved risk dimension, plus the
Gamemaker institution and measures. All lane-days are estimates.

**Superseded 2026-12-26 in status by the owner's later approval:** option P is the committed minimum, no longer a proposal.

**Delivered.**

| Piece | Exactly what | Lane-days |
| --- | --- | --- |
| M0 | Flags, version ids, manifests, per-family generators, tick benchmark, golden gate | 10 to 14 for M0, M1, M8 and M12 together |
| M1 | Strength, intelligence, body size; correlation sampler; district shifts | 10 to 14 for M0, M1, M8 and M12 together |
| M2 | Noisy perception, opponent records, chest-location records, belief rules B0 to B4 with both never-encountered priors, leakage tests | 3 to 5 |
| M8 | Sponsor budget, rules, announcements, drops | 10 to 14 for M0, M1, M8 and M12 together |
| M12 | Flagship tiers T1, T2, T3a; fixed-policy and retrained harness | 10 to 14 for M0, M1, M8 and M12 together |
| B-24 | Scalar `k_averse` (0 is the risk-neutral baseline) for the scripted brain, and the probe for learned policies | 2 |
| Chest (M4a, M5a, sponsor container) | The approved minimum viable chest | 8 to 11 |
| M9, M11 | Named Gamemaker interventions (circle, centre supply drop, announcement only, none) and the operational measures | 3 to 5 |

Total **26 to 37 lane-days**, no more than the 29 to 39 the roadmap now carries for E12 (its low end is below 29).

**Deferred (not in option P).** Damage, destruction, abandonment, deployment-time, seal and wear parameters (M5b).
Permissions, grant and revoke, mechanism locks, pry (M5c, M5d). Alliances, dissolution, sharing (M10). Give, steal, death
drops (M4b). Dynamic victory rules (M9b) and learned Gamemakers (M14). Belief rules B5 to B9 (M3, M13). Climate, fire,
smoke (M6, M7). Flagship tiers T3b (optional once the chest passes its definition of done) and T3c (needs M6).

**What becomes experimentally testable.**

| Question | Under option P |
| --- | --- |
| Belief rules and priors (B-05): which assumption about unseen opponents changes behaviour and survival | Yes, the belief study below. **No registered research question covers it yet**; one is needed |
| Risk attitude (B-24) | Yes for scripted agents; learned policies are probed, not controlled |
| Attributes and endowment (W27, W28) | Yes, as in the minimum |
| RQ-095, sponsorship institutions with a homogeneous population | Yes (M8), if a design is registered |
| RQ-102, is the lack of a redeployment limit self-limiting | Partly: weight, capacity and action count only; no deployment time, seal or wear |
| RQ-103, territoriality around stocked chests | Partly: location behaviour is measurable; no permissions |
| RQ-114, supply and scarcity with finite chests | Partly: the W71 optional scarcity arm gives partial evidence only; not testable as a full study under P (it depends on RQ-101) |
| RQ-101 ownership and access institutions; RQ-104 to RQ-106 dissolution and locks; RQ-107 to RQ-109 victory rules; RQ-110, RQ-111 fire and smoke; RQ-115 sharing | No |

**Experiments priced in option P** (machine hours including the 210 s cooldown, expected and conservative): belief study (design B) 32
runs, 33.9 and 49.9 h; chest study 25 runs, 26.5 and 39.0 h; total **57 runs, 60.4 and 88.9 h**. The optional scarcity
extension adds 10 runs (10.6 and 15.6 h): 71.0 and 104.5 h in all. The risk factorial uses games only and no training.

**Alternatives.** Q is P plus M5b and M5c (32 to 45 lane-days; needs a second lane); R is Q plus M10, then M6 and M7

(at least 50 to 77; not before June 14 with one lane). The order after P is in spec section 21.

**Superseded 2026-12-26 by the owner's approval of parallel engineering lanes:** "needs a second lane" and "not before June 14
with one lane" above, and the March 31 gate below, are no longer limits. Corrected wording: core Q (P plus M5b and M5c) is
approved and committed (2026-12-26), built in parallel lanes, with the broader items as modular extensions; R is a stretch
target.

**Recommendation (proposal).** Commit to P. Decide on M5b and M5c at the March 31 release-candidate tag if the benchmark is
within the 2 percent target and the chest core is on schedule. P is the smallest plan under which the chest rules, the
persistent-health-belief constraint and risk separation are exercised by an experiment.

### Effect on the roadmap (proposal)

- **Packages that move.** The chest core of W48 (P1, 19 and 28 h) moves to P0 as the chest study; the belief part of W47
  (P1, 27 and 43 h as a whole) moves to P0 as the belief study. The institutional part of W47 stays P1 (needs M9).
- **P0 load.** The current roadmap P0 is 721.4 expected and 1,064.9 conservative hours (ROADMAP_JUNE_2027.md section 12)
  and already includes the chest study. Option P with design B adds only the belief study's 33.9 and 49.9 h, giving 755.3
  (27.8 percent of 2,720) and 1,114.8 (54.6 percent of 2,040).
- **Calendar.** The belief study needs the March 31 release candidate and fits April. The chest milestone is due May 1; the
  chest study runs in May. With one lane the May 1 date is at risk.
- **Benchmark.** Spec estimates per tick, unmeasured: records and beliefs 5 to 15 percent, inventory 2 to 5, chests 3 to 8.
  With the belief and chest blocks on, the policy input grows from 50 to 80 numbers. The flags-off path stays within the
  2 percent target (B-15), and every new draw comes from a family generator, never `Game.rng`.

## Minimum viable chest (approved)

**Owner approval 2026-12-26**, subject to the earlier constraints: former allies keep previously acquired knowledge of
chest locations and access methods; alliance dissolution never automatically erases knowledge or revokes physical access;
moving a chest, or intentionally changing its access mechanism, may provide alternatives, subject to observation,
intelligence and implementation rules. The text below is updated to the late-night rules (recovery and claiming are now
part of the minimum). Numbers, arms and costs stay estimates and experimental parameters; arm C4 and the updated costs postdate
the approval, and no run is launched by it.

**How the approval holds in this design** (spec 15). The minimum viable chest has no permissions and no locks: any adjacent
tribute can open any deployed chest, so nothing can be revoked. Location knowledge is a per-tribute record that only
forgetting, a refuting visit or a new sighting changes. When permissions and alliances arrive (M5c, M10), granting a
permission also teaches the access method, so a lapsed permission removes no physical access.

### Essential and optional mechanics

| Mechanic | Class | Reason |
| --- | --- | --- |
| Spawn: natural chests (6) and central supply (3), deployed, unclaimed, stocked | Essential | Sources 1 and 3; calibration counts (B-08, B-22) |
| Spawn: sponsor container (empty carried chest) | Essential | Source 2; B-20 first treatment |
| `claim` an unclaimed chest, stocked or empty | Essential | Owner rule; claiming never moves a chest |
| `deploy` (carried to environment; the chest is never destroyed) | Essential | Late night, item 1 |
| `deposit`, `withdraw` of food and medicine | Essential | Without them a chest is not storage |
| `collect` (empty unclaimed) and `recover` (empty owned), then redeploy, no cap | Essential | Late night, item 1; `recover` sits behind its own flag so it can be a control |
| Empty-before-moving on every move path, checked when the move completes | Essential | B-09 as revised |
| Death of an owner: deployed chests become unclaimed and keep contents | Essential | Late night, item 1 |
| Ownership, provenance, chest-count and content conservation | Essential | Owner asks for invariant tests (spec 14.4, 14.6) |
| Chest-location records with forgetting | Essential | Approval condition; records come with M2 |
| Permissions, `grant`, `revoke`, changeable lock, `pry` | Later (M5c, M5d) | Need their own studies |
| Damage, destruction, abandonment, move time, seal, wear | Later (M5b) | Priority 1 after option P |
| Weapons, give, steal, death drops | Out | M4b |

### Milestones, modules and cost

- **Milestones.** M0 and M1 (prerequisites; M1 for body-size carrying capacity), then a first part of M4 (**M4a**: typed inventory
  with weights and capacity, carried chest item, `pick_up` and `drop` of items), then **M5a**, also called M5-MVC (the chest record, the state
  machine, `claim`, `deploy`, `deposit`, `withdraw`, `collect`, `recover`, natural and central placement), and the sponsor
  container delivery inside M8 (needs M5a).
- **Code modules.** `hunger_games/config.py` (extension flags and counts); a new `hunger_games/chests.py` (chest state as arrays: x,
  y, place, holder, owner, provenance, `moves`, contents counts); `hunger_games/player.py` and `resources.py` (typed inventory,
  carried chest); `hunger_games/actions.py` (new `ActionType` members); `hunger_games/perception.py` (blocks, `VECTOR_SIZE`,
  `VECTOR_NAMES`); `hunger_games/brain/neural.py` (`MENU_SIZE` and the legal-action mask); `hunger_games/game.py`
  (`_resolve_action`, placement hook, supply calibration); `hunger_games/arena.py` (natural and central placement, from the family
  generator); `hunger_games/sponsors.py` (empty container gift); `hunger_games/recorder.py` and `records.py` (events: deploy,
  claim, deposit, withdraw, collect, recover); tests and a docs page for each.
- **Cost.** M4a 2 to 3 lane-days, M5a 5 to 7, sponsor container 1: **8 to 11 lane-days**, author's estimate (the spec gives M4
  2 to 4 and M5 5 to 10 for the full versions). The pack fields of v1 `player.py` were not re-audited for this estimate.
- **Observation changes.** Block `inventory`, 8 numbers: load fraction; counts of food, medicine, carried chest and one spare; distance
  and direction to the nearest remembered chest from own memory (3); adjacent-to-chest flag. Block `chest-visible`, 6 numbers for the
  nearest visible chest: relative position (2); owner state as one-hot none, me, other (3); full or empty (1). Together 14 more
  inputs, appended after the existing ones (the prefix rule), so `VECTOR_SIZE` goes from 50 to 64 for this block alone.
- **Action changes.** Eight entries appended to the flat action menu: `claim`, `recover`, `deploy`, `collect`, `deposit_food`, `deposit_medicine`,
  `withdraw_food`, `withdraw_medicine`. The existing menu is a flat categorical with a legality mask, so a factored head is not
  needed for the MVC, and illegal actions (no chest adjacent, chest not empty for `collect`) are masked. Weapons are not storable in
  the MVC.

### Tests the MVC must carry

Invariants IC-1 to IC-11 and the tests of spec 14.6: chest and content conservation every tick, at most one owner, no
duplication, a stocked chest never moves on any path, death releases ownership and keeps contents, deployment changes only
the chest's place, supply calibration against v1, and the golden gate with every flag off.

### Evaluating experiment (proposal)

- **Question.** Do learned tributes use chests (deposit, withdraw, collect), does stored supply change survival, and does the
  empty-before-moving rule at the central supply change opening-phase behaviour, with total supply controlled?
- **Arms, 5 seeds each (the S64 working configuration).** N0 null-block control (enlarged input fed zeros, chest actions masked); C1
  natural chests only; C2 natural plus central stocked chests; C3 C2 plus sponsor empty containers (C1 to C3 with `recover`
  off); C4 C3 with `recover` on, the value of owner relocation (with `recover` off, unclaimed chests can still be collected). 5 arms, 25 runs. Total chest count is held fixed across C4 and C3.
- **Primary outcome.** The fraction of consumption events that came from a chest, with an interval; secondary, days survived and
  the opening-phase action counts. The spec sets no power target (STATISTICAL_REPORTING_STANDARD.md governs), so 5 seeds detect large
  effects only and the report must say so.
- **Cost.** 25 runs at 1.06 and 1.56 h per run including cooldown: **26.5 h expected, 39.0 h conservative**. Optional extension: a
  scarcity arm (half the food supply) on N0 and C3, 10 more runs, 10.6 and 15.6 h (37.1 and 54.6 h in all), because chests may be
  used only under scarcity (spec 5.6). The roadmap prices W48 at 19 and 28 h, so the 25-run core is 7.5 h and 11 h above it. A
  fixed-policy check with v1 champions (passive mechanical effect and conservation) is games-only and not priced in the roadmap
  (estimate under 2 h, unmeasured).
- **Retraining.** Included above: every arm is a retrained arm; the null-block control is arm N0.

### Definition of done (proposal)

A chest feature counts as completed only when all of the following hold. (1) **Built:** merged with tests and a docs page, and the
golden gate (v1 config and v2 code with all flags off, including the final `Game.rng` state) passes. (2) **Usable by agents:** every
new action is in the action menu with a correct legality mask, the new observation blocks are populated and appear in a learned
policy's input, and a scripted exerciser agent completes the full lifecycle (claim, empty, recover or collect, deploy, deposit, withdraw)
in a test game. (3) **Experimentally tested:** the evaluating experiment above has run, is reported with intervals, and at least one
retrained policy shows a nonzero use rate of each new action, or the report states which actions were never used. (4) **Documented:**
the benchmark cost per flag is recorded, and the changelog, docs page and results page exist. A feature that is built but not
usable, or usable but never tested in an experiment, is recorded as "built, not evaluated" and is not counted as completed.

## Minimum persistent health-belief system (proposal, awaiting the owner's review)

**What is decided.** The owner decided (B-05) that the first belief milestone builds B0 to B4; that beliefs about never-encountered
opponents (full-health and time-dependent assumptions) are distinct from beliefs about previously observed ones (recovery toward
full health, persistence at the last observed value, deterioration); that perception accuracy, memory capacity, belief updating and
risk attitude are experimentally distinguishable; that pessimism is not intelligence and optimism is not low intelligence; and that
B5 to B9 stay in the roadmap. **Placement.** B3 and B4 go in M2 with B0 to B2; the spec's milestone table is corrected to match
its text. M2 is therefore the single belief milestone before June 14.

### The five layers, each with its own data structure

| Layer | Meaning | Structure | Written by |
| --- | --- | --- | --- |
| 1. True state | What the simulator holds | Existing `Player` objects and `Game` state (health, location, inventory) | The game rules only; never passed to the observation builder |
| 2. Perceived information | What the sensor reports this tick | `Report` arrays for the pairs in sight: reported health, threat rebuilt from reported health (spec 4.2; never from true health), noise sigma used; reported health is `clip(h + eps, 0, 1)` with `sigma = sigma_0 * exp(-0.25 z_I) * (1 + 0.5 d / vision)` (spec 4.2) | The perception call |
| 3. Remembered observations | What is kept and for how long | `RecordStore`, a struct of arrays of shape (24, 23, F): `ever_encountered`, `last_seen_tick`, `last_health_reported`, `last_sigma`, `last_survival`, `last_weapon`, `last_x`, `last_y`. A record older than `memory_ticks = base * (1 + 0.3 z_I)` is evicted; `ever_encountered` is kept | The perception call and events the agent was party to |
| 4. Inferred belief | The belief rule applied to a record | `BeliefModel.estimate(record, now) -> (mean, variance)`, one object per rule, pure functions of the record and the clock | On demand, nearest K = 3 |
| 5. Uncertainty | Variance carried with each belief | `belief_var`, a float beside `belief_mean`: observation variance at last sighting plus `q * dt`; maximal for a never-encountered or evicted opponent | Same call as layer 4 |

### Belief rules B0 to B4: exact definitions (proposal, awaiting the owner's review)

The owner decided that B0 to B4 are built first (B-05). These formulas are this page's proposal for what they are.
Notation: `h` is the last reported (noisy) health of an opponent, `dt` is ticks since that report (24 ticks are a day; a game
is at most 576), and each rule gives the mean belief. Parameters are experimental and flagged for review.

| Rule | Name | Belief about a previously seen opponent now out of sight | Parameters |
| --- | --- | --- | --- |
| B0 | No memory (v1) | None. The opponent is absent from the observation | none |
| B1 | Full-health reset | `1.0` for every `dt` of 1 or more | none |
| B2 | Recovery toward full health | `h + (1 - h) * (1 - exp(-dt / tau))` | tau 24 ticks, range 6 to 96 |
| B3 | Deterioration | `h * exp(-dt / tau_b)` if `h < 0.5`, else `h` | tau_b 96 ticks (new proposal), range 24 to 384 |
| B4 | Last-observation persistence | `h` | none |

**Opponents never encountered** (and records dropped by the memory limit) have no `h`. Two priors, independent of the rule
above: **N-full**, mean `1.0`; **N-time**, mean `1 - c * t / T`, with `t` the current tick, `T` = 576 and `c` = 0.25 (new
proposal, range 0 to 0.5).

**Memory base (provisional).** `base = 192` ticks (8 days, a third of the longest game), range 24 to unlimited, with unlimited
as the control. Rationale: it is long enough for B2 (tau 24) to finish its change and for B3 (tau_b 96) to reach `exp(-2)`,
about 0.14 of the reading, before a record is dropped, and it equals the chest-memory value (spec 15.4). It is not measured.

**Uncertainty.** `var = sigma_last^2 + q * dt`, capped at `var_max = 1/12` (the variance of a uniform guess on 0 to 1);
never-encountered opponents have `var_max`. `q` = 0.0005 per tick (new proposal). B0 has neither mean nor variance. The
same variance rule is used by B1 to B4, so they differ only in the mean.

**Information available to the agent:** its own noisy sightings, the tick, its own state and public announcements. Never
the opponent's true current health, position or inventory.

**Implementation requirements:** M0; M1 (intelligence sets noise and memory); the record store of spec 4.4; one pure
function per rule; the two priors; the scripted voting brain reading beliefs; the leakage tests below.

**Computational cost:** one arithmetic expression per record; at most 24 by 23 records. Spec estimate for records and
rule-based beliefs together: 5 to 15 percent more time per tick (unmeasured). The policy input grows by 16 numbers.

**The scripted belief-reading rule (M2).** A new brain, `BeliefVotingBrain`, a subclass of the v1 voting brain that
replaces only the danger vote (`_vote_danger`). The v1 `VotingBrain` is unchanged.

1. **Target:** the nearest opponent among those in sight and those with a record (distance to the last seen cell).
2. **Health and spread:** in sight, the reported health and `std` = the report's sigma; out of sight, the belief mean and
   `std = sqrt(var)`. B0 has no records, so only visible targets.
3. **Strength:** `threat_hat = 0.4 survival + 0.4 weapon + 0.2 h`, then
   `threat_used = clip(threat_hat + k_averse * std, 0, 1)`. `std` is applied on the threat scale. Carrying it through the 0.2
   health weight instead would move the decision by at most about 0.06 and would probably be undetectable.
4. **Decision:** as v1, with `advantage = my_strength - threat_used`. Confident: attack only a visible target in reach,
   otherwise move toward the (last seen) cell. Not confident: flee from that cell, with v1's two weights by distance.
   `closeness` is clipped at 0, so a remembered target beyond sight range plus one casts no votes.

**What a retrained policy can undo.** It receives the belief mean and the time since seen. B2 can be inverted to the last
reading, and so can B3, whose outputs for readings below and above 0.5 do not overlap (B2's inversion is exact on paper and
numerically weak after long gaps). Retrained contrasts between update rules therefore mostly test presentation. **The
scripted contrasts are the primary test of differences between rules.**

**The N-time prior adds nothing to a retrained policy.** It is a fixed function of the day fraction, which the policy
already has (input 40). Options: (a) drop the retrained N-time arm; (b) make the time-dependent prior depend on something the
policy lacks. **Recommendation: (a).** Inventing new information would change the owner's definition of the prior. Note that
the rule above never targets an opponent with no location, so N-time has no scripted effect either: it is implemented and
unit-tested, and is not experimentally compared until a rule that reads it is designed.

**Keeping the mechanisms distinguishable.** Perception accuracy enters only through `sigma` (`beliefs.perception`); memory capacity
only through `memory_ticks` (`beliefs.records`); belief updating only through the rule (`beliefs.update`); risk attitude only after
layer 5 (B-24). Intelligence scales sigma and `memory_ticks` through two separate switches, so each can be varied alone. **No rule
parameter is a function of intelligence**, so pessimism (full-health prior) is a rule choice and cannot stand in for high
intelligence, and optimism (deterioration) cannot stand in for low intelligence. A test enforces this: two agents that differ only
in `z_I`, given identical records and clock, receive identical belief means and variances.

### Observation and cost

- **Observation.** The nearest K = 3 records (by last seen location), five numbers each (relative last location 2, time since
  seen, belief mean, belief standard deviation), plus **one number: the never-encountered prior mean at this tick**. Without
  that sixteenth input a never-encountered opponent has no location and no slot, so the prior could not reach a policy and the
  time-dependent prior could not be represented at all (for a retrained policy it still adds nothing, see above). 16 inputs, so `VECTOR_SIZE` goes from 50 to 66 for this block. B0 feeds zeros for the
  record slots. The visible-player health entries carry the noisy report. No new actions.
- **Modules.** `hunger_games/config.py` (flags); a new belief module with the record store and the rules; `perception.py` (noisy
  report, blocks); `game.py` (the perception call); `brain/voting.py` (the scripted brain must read the belief so fixed-policy
  evaluation of B-03 and B-05 is possible; see the usability audit); `brain/neural.py` (input size); tests and a docs page.
- **Cost.** M2 grows to **3 to 5 lane-days** (chest-location records included) (spec band 2 to 4 for B0 to B2): B3, B4, the prior, the variance field and the leakage
  harness add 1. Tick cost 5 to 15 percent with records on (spec estimate); no `Game.rng` draws (noise from the family
  generator).

### Leakage tests (rule L1 of the spec, made executable)

1. **Shuffle test.** At tick t, for one observer, permute the hidden state (health, thirst, hunger, location, inventory,
   attributes not visible) of every tribute not in the observer's vision; the rebuilt observation must be byte-identical. 200
   observers over 20 games per belief rule.
2. **Perturbation of true state outside perception.** Change one hidden value by a large amount for a tribute out of sight; every
   observation feature must be unchanged.
3. **Ablation removing the true-state path.** Build the observation twice: once from the normal call and once from a builder whose
   signature is only `(record view, own state, public state)`, with the `Game` object absent and the out-of-sight players replaced
   by sentinels that raise on any attribute read; the two outputs must be byte-identical and no sentinel may fire.
4. **Boundary assertion.** `observation_audit` mode asserts at the observation boundary that the builder's inputs are only those
   three types and that none holds a reference to a `Player` or a `Game`; and the record-source test asserts every record write was
   preceded in the same tick by a perception of that target or an event involving it.
5. **Negative control.** A deliberately leaky builder (reads true health) must fail tests 1 to 3; if it passes, the tests are broken.
6. **Intelligence independence test** (above): belief rules do not read `z_I`.
7. **True-health leak.** With beliefs on, hold every reported value fixed (a stub supplies them) and change the true health of
   every other tribute, visible ones included. The whole observation, the threat slot included, must be byte-identical. It
   fails if true health reaches any slot. Tests 1 to 3 cannot catch this, because the target is in sight.
8. **Death timing.** Kill an unseen tribute. The **record slots** must be unchanged. Public inputs (alive fraction, field
   strength) may change on the same tick: v1 updates them immediately, with no nightly delay, and that immediate update is the
   public announcement.

**Deaths and records.** A belief record is never deleted or altered because its opponent died. A death becomes known only
through the public channels above. Forgetting (the memory limit) is the only thing that drops a record.

### Evaluating experiment (proposal)

- **Question.** Does a persistent belief about opponents' health change what learned tributes do and how long they survive, and which
  assumption (for opponents seen before, for opponents never seen) matters?
- **Fixed during the study.** Perception noise sigma_0 = 0.10, intelligence z_I = 0 for all agents (so memory capacity is constant),
  risk attitude neutral (B-24). Only the belief rule varies.
- **Two designs for the owner.** N0 is the null-block control (enlarged input, no noise, belief inputs zero); B0 is noise on with
  no memory.

| Design | Retrained arms | Runs, machine hours (expected, conservative) | Smallest detectable ratio on log O3 (80 percent power, Bonferroni) |
| --- | --- | --- | --- |
| A (as first proposed) | N0, B0, B2, B4, B3 (N-full), B4 with N-time; 5 seeds | 30 runs, 31.8 and 46.8 h | about 2.8 (5 contrasts) |
| B (**recommended**) | N0, B0, B1, B4 (N-full); 8 seeds | 32 runs, 33.9 and 49.9 h | about 1.77, 1.92 conservative (3 contrasts) |

  Design B's contrasts each add one thing: B0 against N0 (noise), B1 against B0 (remembering where and when), B4 against B1
  (remembering how healthy). B2 and B3 are compared with scripted agents, games only. B is recommended because it detects
  much smaller effects for 2 more runs, and it drops the uninformative N-time arm. It gives no retrained test of B2 or B3.
  The B0 to B4 definitions still await the owner's review.
- **Power caveat.** The ratios come from the between-run SD measured for log O3 (training interactions to the win criterion,
  v1, no noise), and assume every run reaches the criterion. The named primary outcome, days survived, has **no measured
  spread**, so no power statement can be made for it.
- **Outcome.** Primary, days survived per game; secondary, attack rate on opponents estimated below half health, and the share of
  engagements with opponents last seen out of vision. Fixed-policy evaluation: the scripted voting brain with belief inputs, games
  only. The usability check: zeroing the belief inputs at evaluation must change at least one retrained policy's action
  distribution, else the policy ignores the feature.
- **Cost.** Design B, 32 runs at 1.06 and 1.56 h: **33.9 h expected, 49.9 h conservative**, retraining included. The
  roadmap prices all of W47 at 27 and 43 h, so the belief study alone exceeds it; the roadmap lane must reconcile.
- **n.** No power target is set by the spec. A null result at these sizes is inconclusive.

### Definition of done (proposal)

Built (tests, docs page, golden gate with flags off including the final `Game.rng` state); usable by agents (belief inputs in the
policy input and in the scripted brain, with a scripted exerciser showing the belief changes its decisions); experimentally tested
(the study above reported with intervals); leakage tests 1 to 8 green. Without the study the feature is "built, not evaluated".

## Summary table

Decisions B-01 to B-23 are the owner's of 2026-12-26 (night, five revised late night); B-24 is approved; B-27 is decided; B-25, B-26 and B-28 to B-32 await the owner.

**Superseded 2026-12-27** (the last clause above): see the decision status of 2026-12-27 at the top of this page. Only B-31 and
confirmation of the B-30 clarification still await the owner. (Superseded later the same day: both are approved.)

| ID | Topic | Owner decision or status | Dimensions most affected |
| --- | --- | --- | --- |
| B-01 | Scope before June 14 | M0, M1, M2, M8, M12 are the minimum; other milestones stay in the prioritised roadmap, inventory and chests first | evolution/MARL, historical, compute |
| B-02 | First attribute set | Strength, intelligence, body size; endurance with the environmental mechanics, never a swimming attribute | diversity, historical, compute |
| B-03 | Intelligence cost and benefit | Perception and memory first; reasoning, learned beliefs, planning later; no optimiser-speed multiplier | partial obs, learning, indiv/pop |
| B-04 | Attribute correlation | R(S,B) = 0.4 provisional, with the independent-attributes control | diversity, indiv/pop, generalisation |
| B-05 | Belief models | B0 to B4 in the first belief milestone; never-encountered and previously observed beliefs distinct; B5 to B9 kept | partial obs, learning, compute |
| B-06 | Drowning and heavy loads | Move-success penalty first; health consequences as reviewed extensions | diversity, strategy, resources |
| B-07 | Item death drops | Behind an independent flag; incentive effects investigated | strategy, resources, indiv/pop |
| B-08 | Chest numbers | 6 natural and 3 central chests as calibration values; supply controlled | resources, historical |
| B-09 | Full-chest rule scope | Empty-before-moving extends to owned chests. Revised late night: every move path, claiming included | strategy, resources |
| B-10 | Information in alliances | Automatic sharing, explicit communication and no-sharing controls | evolution/MARL, strategy, partial obs |
| B-11 | Public reputation | None in the first alliance implementation; registered as future research | partial obs, strategy |
| B-12 | Endgame with alliances | Single survivor is the baseline; a team-victory configuration kept. Revised late night: Gamemaker may enable and revoke joint victory | strategy, historical |
| B-13 | Entertainment definitions | Operational measurements, components reported without an aggregate | evolution/MARL (institutions), generalisation |
| B-14 | Human study | Deferred; any future study follows ethics requirements | generalisation |
| B-15 | Performance gate | 2 percent all-flags-off initial target; repeated benchmarks; backends only with exactness or comparability | compute, historical |
| B-16 | Versioning identifier | Scheme covering configuration, code, observation and action schemas, dependencies, provenance | historical, generalisation |
| B-17 | Flagship tier increments | Provisional advantages, each with a matched baseline; no policy credit for endowment, sponsorship, a found chest or placement | indiv/pop, generalisation, resources |
| B-18 | Retrained-policy compute | Retraining charged to the owning campaign; flagship costs to its packages | learning, evolution/MARL, compute |
| B-19 | Sleep state | No sleep | strategy, historical |
| B-20 | Empty carried chests | Empty carried chests and sponsor containers first; stocked sponsor deliveries a separate treatment | resources, strategy |
| B-21 | Chest recovery and redeployment | No recovery or redeployment of deployed chest items by default; collecting emptied natural and central chests stays possible. Revised late night: recovery and redeployment permitted, no initial cap | resources, strategy, compute |
| B-22 | Central-supply chests | Stocked, unclaimed chests in and around the central supply, emptied before collection. Revised late night: central chests may be claimed, and moved once empty | strategy, resources, learning |
| B-23 | Alliance dissolution below three alive | Automatic dissolution as baseline; persistent-alliance configurations kept; forced dissolution never counted as betrayal. Revised late night: four dissolution types distinguished | strategy, historical |
| B-24 | Risk attitude | Approved: distinct dimension with a risk-neutral baseline; implementation by scripted `k_averse` and probe proposed | partial obs, learning, strategy |
| B-25 | Abandonment criterion | Proposal (new) | strategy, resources |
| B-26 | Permissions across ownership change | Proposal (new) | strategy, evolution/MARL |
| B-27 | A dead tribute's carried chest | Decided: the death-drop flag is preserved; no silent bypass | resources, strategy |
| B-28 | Deposit by knowledge alone | Proposal (new) | strategy |
| B-29 | Chest count as a controlled quantity | Proposal (new) | resources, historical |
| B-30 | Dissolution rule under joint victory | Proposal (new) | strategy |
| B-31 | Revoke and introduce costs | Proposal (new) | evolution/MARL |
| B-32 | Joint-victory eligibility and reward | Proposal (new) | strategy, learning |

Conflicts with the constraints (resolved in the constraint's favour in Part B): B-22 option (a) of the spec is removed;
B-21's recovery is off by default; B-06 option (c) would change spec rule 3.3 and let endurance act as a swimming trait, so it
is not recommended; B-03 option (b) is rejected on scientific grounds, not by a constraint.

---

## B-01. Scope before June 14

**Owner decision 2026-12-26.** The minimum required scope is M0, M1, M2, M8 and M12. Other milestones are not automatically postponed: advanced beliefs, inventory, storage, environmental specialisation, gamemaker institutions and alliances stay in the prioritised roadmap, inventory and chests first. The plan for those later milestones is the proposal in "Scope plan for B-01".

**Revised 2026-12-26 by the minimum viable chest approval and the P, Q, R approvals:** M4a, M5a, M9 and M11 are in the committed
minimum (option P); they are no longer a stretch goal.

**Question.** Which of M1 to M12 are inside the June 14, 2027 deliverables?
**Earlier recommendation (kept for the record).** (a) M0, M1, M2, M8, M12, with M4 and M5 as a stretch goal. The owner's decision above keeps (a) as the minimum and puts the other milestones in the prioritised roadmap; the proposed order and cost are in "Scope plan for B-01".
**Alternatives.** (b) (a) plus M4 and M5; (c) all of M0 to M12; (d) M0 only.
**Dependencies.** M0 is the only unconditional prerequisite. M8 needs M5 for chest drops, so with the minimum alone sponsors cannot deliver
chests (see "Scope plan for B-01"). Roadmap: E12 P0 part (12 to 18 lane-days; M1 needed by March 1 for W27, M12 by April 15 for W28) and E12 P1 part (M4, M5, M9, M11; 14 to 18 lane-days; due May 1),
W27, W28, W47 (needs M2, M8 and M9), W48 (needs M4, M5), W50, W60. The roadmap's OD-4 proposes M4, M5, M9, M11 as P1 and M3, M6,
M7, M10 as P2.

| Dimension | Consequence |
| --- | --- |
| Learning | (a) allows attribute-conditioned and noisy-perception training (W27, W28) but no inventory decisions; (c) would add intertemporal choices but not before agents can be trained on them. |
| Diversity | (a) gives endowment diversity (M1) and no environmental niches (M6 absent); **DIFFERS** (c) adds climate and region niches that produce specialisation. |
| Strategy | (a) leaves theft, storage and alliance strategies as design only; (c) opens them. |
| Resources | (a) keeps v1 supply plus sponsor drops without chests; **DIFFERS** (b), (c) add stored and contested supply. |
| Indiv/pop | (a) supports the flagship tier ladder (T1, T2, T3a); T3b and T3c need M5 and M6, absent in (a). |
| Partial obs | (a) delivers noisy perception and records (M2) with B0 to B2; belief comparison B3 to B7 waits for M3. |
| Generalisation | (a) gives a few v2 variants; (c) many, but each thinner in retraining budget. |
| Evolution/MARL | (a) cannot examine alliances (M10) before the deadline; the roadmap already moves M10 to P2. |
| Historical | (a) touches few code paths, so the golden gate is easiest to hold; (c) multiplies the places v1 can drift. |
| Compute | (a) about 5 M-sized items; each extra milestone multiplies the all-on cost (estimated 50 to 100 percent all-on, a product not a sum). |

## B-02. First attribute set

**Owner decision 2026-12-26.** Strength, intelligence and body size first; endurance arrives with the relevant environmental mechanics as a general characteristic, never a swimming attribute.

**Question.** Strength, intelligence and body size only, or add endurance now?
**Recommendation.** (c) three attributes now, endurance when climate (M6) lands.
**Alternatives.** (a) three attributes with endurance never planned; (b) add endurance now.
**Dependencies.** M1; M6 (thermal reserve); spec 3.3 water formula (z_E is 0 until endurance exists); B-16 (a new attribute changes
the observation block and therefore the version id); B-06 (any endurance term in drowning); roadmap W27 (three attributes only).

| Dimension | Consequence |
| --- | --- |
| Learning | Three attributes give a smaller observation block and a cleaner no-dominance sweep; (b) adds a fourth input and a fourth axis for the policy to condition on. |
| Diversity | **DIFFERS** (b) adds a fourth body-type axis immediately; (c) adds it only where it has a role. |
| Strategy | None before M6: with no thermal or water-endurance role, endurance would be a pure stamina bonus with no interaction to study. |
| Resources | None: endurance does not touch supply until climate exists. |
| Indiv/pop | Fewer axes make tier and endowment effects easier to attribute; (b) widens the attribution problem. |
| Partial obs | None: endurance is observed the same way as the other attributes (spec 3.7). |
| Generalisation | Adding endurance later is a held-out attribute test: a policy trained on three can be probed when a fourth appears, provided the prefix rule keeps indices stable. |
| Evolution/MARL | None specific; a larger genome input under neuroevolution is the only effect. |
| Historical | (c) and (a) leave early v2 results unchanged when endurance arrives; (b) would put a different version id on the first release. |
| Compute | Under 3 percent per attribute per tick; (c) defers the cost with the feature. |

## B-03. Intelligence cost and benefit

**Owner decision 2026-12-26.** Perception and memory first; reasoning, learned beliefs and planning later; no optimiser-speed multiplier for intelligence.

**Revised 2026-12-26 by the late-night instructions (item 3):** "perception noise and record memory only" below now has an
exception: intelligence-dependent locking or access control (spec 16), optional and flagged, with random-assignment controls.

**Question.** Keep intelligence perception-only, or give it another benefit?
**Recommendation.** (a) perception noise and record memory only, with the specified metabolic cost.
**Alternatives.** (b) add a faster-learning effect; (c) add a planning effect on actions.
**Dependencies.** M1, M2; constraint 5 and constraint 6; B-04 (the S-B correlation does not include I, but the no-dominance sweep
covers I); B-05 (belief model fixed while noise varies). Roadmap W27, W47.

| Dimension | Consequence |
| --- | --- |
| Learning | (a) leaves the optimiser untouched, so learning curves stay comparable across intelligence levels; **DIFFERS** (b) changes the optimiser's speed per agent and cannot be separated from training. |
| Diversity | (a) yields diversity through information quality; (c) would add an action-level difference that mixes with perception effects. |
| Strategy | (a) lets better-informed agents act on better targets and flee threats earlier; (c) would give strategy differences not tied to information. |
| Resources | The metabolic upkeep (0.08 on hunger, 0.05 on thirst per spec) makes intelligence cost a resource; the no-dominance test decides if it is enough. |
| Indiv/pop | (a) lets "does perception pay for its upkeep" be answered; high-I agents can lose individually if upkeep exceeds benefit. |
| Partial obs | (a) is the intended operationalisation of constraint 5: noise falls as exp(-0.25 z_I), memory rises with 1 + 0.3 z_I. (b) and (c) blur it. |
| Generalisation | (a) transfers across arenas because it acts on observation only; (b) is a training-time effect with no meaning at evaluation. |
| Evolution/MARL | (a) is evolvable as a trait with a cost; (b) would be an optimiser trait, not an environment trait, and cannot be selected. |
| Historical | (a) with intelligence at z = 0 equals v1 exactly; (b), (c) add non-v1 behaviour even at neutral settings if not carefully gated. |
| Compute | (a) one scaling per visible pair; (b), (c) require extra state or compute per agent. |

## B-04. Correlation default

**Owner decision 2026-12-26.** Strength-body size correlation 0.4 as a provisional configuration with the mandatory independent-attributes control; it is not an empirical value. Correlation and endowment studies are kept.

**Question.** R(S,B) = 0.4 with a mandatory R = 0 control, or independent attributes only?
**Recommendation.** (a) 0.4 default plus the R = 0 control.
**Alternatives.** (b) independent only; (c) a sweep over R in {0, 0.2, 0.4, 0.6}.
**Dependencies.** M1 (copula sampler, a generic function of the correlation matrix); the per-family generator infrastructure so
draws do not disturb v1 draws; W27 arms; B-17 (tier increments are in z units, so R affects what +1 z means).

| Dimension | Consequence |
| --- | --- |
| Learning | Correlated endowments make the joint distribution the policy sees narrower; (b) makes attributes independently informative, easier to learn from. |
| Diversity | **DIFFERS**: R = 0.4 concentrates agents on "large and strong" and "small and weak" types; (b) spreads them over all four corners. |
| Strategy | Correlation changes which combinations exist to fight or avoid; the control isolates it. |
| Resources | Large bodies cost more upkeep (spec 3.2), so correlation changes how supply per capita is spent. |
| Indiv/pop | The control tells whether a dominant body type comes from the attribute or from the correlation structure. |
| Partial obs | None: the structure of endowment does not alter what is seen; an agent only sees noisy versions of others' attributes. |
| Generalisation | (c) supports a held-out R test; (a) gives one in-distribution R and one control. |
| Evolution/MARL | A population with a given R is the starting distribution for selection; changing R changes the evolutionary baseline. |
| Historical | None for v1 (all attributes off). Within v2, R is part of the version id. |
| Compute | One-off sampling at game start; the generator must be separate from `Game.rng`. |

## B-05. Belief model priority

**Owner decision 2026-12-26.** B0 to B4 are built in the first belief milestone and the B4 inconsistency is corrected (B3 and B4 move to M2 in the milestone table). Beliefs about never-encountered opponents (full-health and time-dependent assumptions) are kept distinct from beliefs about previously observed ones (recovery toward full health, persistence at last observed, deterioration). Perception accuracy, memory capacity, belief updating and risk attitude are experimentally distinguishable; pessimism is not intelligence and optimism is not low intelligence. B5 to B9 stay in the roadmap.

**Question.** Which of the belief models B0 to B7 are built first?
**Earlier recommendation (kept for the record).** (a) B0, B1, B2, B4 in M2; B5 and B7 only if an agent shows benefit. The owner's decision builds B0 to B4 in M2.
**Alternatives.** (b) all of B0 to B7 in M2 and M3; (c) B0, B4, B5 only.
**Dependencies.** M2, M3; the entity record store (decision-independent); constraint 5 and 6. Spec inconsistency, now resolved: the milestone table put B3 and B4 in M3 while the text put B4 in M2; the owner's decision places B0 to B4 in M2, so the table is corrected and M3 keeps B5 to B7. The minimum persistent health-belief system is the proposal for how M2 delivers them. W47 (noise belief models).

| Dimension | Consequence |
| --- | --- |
| Learning | Cheap models give the policy a stable, interpretable input; (b) adds comparison arms that need retraining each. |
| Diversity | None directly: belief models are shared infrastructure, not agent traits, unless one is assigned per agent. |
| Strategy | A persistent health belief lets an agent attack a weakened opponent seen earlier; the staleness rule (B4 against B1) shapes how long that holds. |
| Resources | None direct. Indirectly, accurate beliefs reduce wasted foraging toward contested supplies. |
| Indiv/pop | Better beliefs help the owner of the model; if every agent has them the advantage is relative. |
| Partial obs | Central: B0 to B4 compare fixed, time-dependent and persistence priors; **DIFFERS** (b) adds the mechanistic B5 and filter B7 for a proper uncertainty treatment. |
| Generalisation | A belief model that uses the environment's own physics (B5) may transfer across arenas better than a tuned decay. |
| Evolution/MARL | Beliefs of opponents are a prerequisite for modelling opponents in self-play and league work. |
| Historical | Off by default: B0 reproduces v1 exact health. A model is a flag value hashed into the version id. |
| Compute | B0 to B4 about 5 to 15 percent per tick; B7 5 to 40 percent (nearest K only to hold the low end). |

## B-06. Drowning and heavy loads

**Owner decision 2026-12-26.** A movement-success penalty for heavy loads in water first; health consequences as reviewed extensions.

**Question.** Should heavy loads in deep water cost health, or only reduce move success?
**Recommendation.** (a) move success only in the first release.
**Alternatives.** (b) health cost proportional to load fraction in deep water; (c) health cost with an endurance term (a change to spec 3.3, not recommended).
**Dependencies.** M1 (water formula), M4 (loads exist only with inventory); constraint 2; B-02 (endurance); M6 (cold-water heat loss is separate).

| Dimension | Consequence |
| --- | --- |
| Learning | (a) keeps a smooth, non-lethal signal near water; **DIFFERS** (b) adds a lethal tail that produces sparse, high-variance rewards. |
| Diversity | (a) lets body type drive movement only; (b) adds a niche for light-loaded agents; (c) would make endurance a de facto swimmer. |
| Strategy | (b) makes water a defensive barrier against laden pursuers; (a) makes it a delay. |
| Resources | (b) discourages carrying hoards across water, which interacts with storage questions. |
| Indiv/pop | (b) can kill agents outright and so dominate early-game outcomes; (a) does not. |
| Partial obs | None: the rule is applied by the environment; agents learn it by experience. |
| Generalisation | A load-only rule is simple to transfer; (c) would couple generalisation to endurance. |
| Evolution/MARL | (b) adds a selective pressure; (a) none. |
| Historical | None: v1 water has no load, so (a) leaves the v1 path unchanged; (b), (c) apply only with inventory on. |
| Compute | (a) none; (b) a health term in water cells only (S). |

## B-07. Item death drops

**Owner decision 2026-12-26.** Death drops behind an independent flag, with their incentive effects investigated.

**Question.** With inventory on, do killed tributes drop their goods?
**Recommendation.** (b) a sub-flag in the `inventory` family, off by default; the first inventory study runs both ways.
**Alternatives.** (a) always on with inventory; (c) never.
**Dependencies.** M4; RQ-037 (kill reward); conservation tests (dropped goods must be counted); W48.

| Dimension | Consequence |
| --- | --- |
| Learning | Drops add a kill incentive; the policy can learn to hunt for goods. **DIFFERS** (c) removes the incentive entirely. |
| Diversity | Drops can split agents into raiders and gatherers. |
| Strategy | Central: kills have a material payoff, which interacts with alliances (allies would loot allies) and theft. |
| Resources | Drops redistribute goods to the killer's side of the map; conserved supply is unchanged but its location moves. |
| Indiv/pop | A drop-driven kill incentive favours aggressive individuals at the population's expense. |
| Partial obs | Visible dropped goods are a new cue; agents must infer where kills happened. |
| Generalisation | A policy trained with drops may over-hunt in a world without them; the sub-flag supports the test. |
| Evolution/MARL | Strong selective pressure toward violence in evolutionary runs. |
| Historical | Off by default; v1 has no goods. Part of the version id. |
| Compute | One flag; dropped goods are a few more objects (S). |

## B-08. Chest numbers

**Owner decision 2026-12-26.** Six naturally placed and three central-supply chests as calibration values; total resource supply is controlled when studying storage.

**Question.** Six natural chests and three at the centre are placeholders. Is there a target share of world supply stored in chests?
**Recommendation.** (a) keep 6 and 3, calibrated so total supply equals v1; a pre-registered sweep later.
**Alternatives.** (b) a target share (for example 20 percent); (c) sweep the count now.
**Dependencies.** M5; B-22 (the centre draws from the same budget); B-17 (T3b found chest); B-21; W48.

| Dimension | Consequence |
| --- | --- |
| Learning | A conserved supply keeps the reward scale unchanged; the policy only has to learn where supply sits. |
| Diversity | Few chests create few niches; more chests allow more storage specialists. |
| Strategy | Chest count sets how many contested sites exist. |
| Resources | Central: conserving supply isolates the effect of storage from total scarcity; **DIFFERS** (b) changes how much supply is exposed to loss or theft. |
| Indiv/pop | Concentrated supply favours early arrivals; dispersed supply favours the well-informed. |
| Partial obs | Chest contents are hidden until opened (spec 5.4), a new source of uncertainty. |
| Generalisation | One fixed count tests one point; (c) later tests the response curve. |
| Evolution/MARL | Count is a design parameter for later mechanism-design work. |
| Historical | Conservation against v1 supply keeps total food and water comparable with v1 results. |
| Compute | At most about 30 chests, a spatial hash; 3 to 8 percent per tick. |

## B-09. Full-chest rule scope

**Owner decision 2026-12-26.** The empty-before-moving rule extends to owned chests.

**Owner revision 2026-12-26 (late night).** Empty unclaimed chests can be claimed and collected; stocked unclaimed chests must be emptied before collection; stocked owned chests must be emptied before relocation; claiming a stocked chest never bypasses the rule. It applies on every move path (spec 14.4, IC-5).

**Superseded 2026-12-26 by the late-night decision:** the recommendation to record the rule as a flagged proposal. Corrected
wording: empty-before-moving for owned chests is an owner rule on every move path.

**Question.** The rule that a full chest must be emptied before moving: apply to owned chests too?
**Recommendation.** (a) apply to all chests, recorded as a flagged proposal beside the fixed owner rule for unclaimed chests.
**Alternatives.** (b) unclaimed only; (c) unclaimed, with a separate rule for owned chests.
**Dependencies.** M5 (one predicate in the move check); B-21 (recover depends on it); B-22; constraint 4.

| Dimension | Consequence |
| --- | --- |
| Learning | (a) keeps the choice "empty it or leave it" a real one; **DIFFERS** (b) lets an agent learn claim-then-carry, an exploit. |
| Diversity | (a) discourages a pure-courier strategy. |
| Strategy | (a) forces storage to be about deposit, withdraw and defence; (b) makes the first claimant a winner by exploit. |
| Resources | (b) lets a full chest be removed from the contest in one tick, defeating the owner's rule. |
| Indiv/pop | (b) favours the first agent to the chest strongly. |
| Partial obs | None: the rule is visible to agents as a failed move. |
| Generalisation | A rule that matches the owner's intent generalises across arenas; (b) invites an arena-specific exploit. |
| Evolution/MARL | An exploit would dominate evolutionary search quickly. |
| Historical | None: chests are new. |
| Compute | One predicate (S). |

## B-10. Information in alliances

**Owner decision 2026-12-26.** Automatic sharing, explicit communication and no-sharing controls; imposed and learned cooperation are kept distinct.

**Question.** Do allies share position and health automatically, or through an action?
**Recommendation.** (a) both arms (enforced and learned `send`) plus a none arm.
**Alternatives.** (b) enforced only; (c) learned only.
**Dependencies.** M10 (L), M2 (records), M4; B-11, B-12, B-23; extended leak tests; W60 (P2).

| Dimension | Consequence |
| --- | --- |
| Learning | The learned arm requires learning a communication action under sparse reward; **DIFFERS** (b) removes that hard problem. |
| Diversity | Learned communication can produce roles; enforced sharing cannot. |
| Strategy | Central: separates cooperation that must be discovered from cooperation that is imposed. |
| Resources | Shared positions let allies coordinate on supply but also on contested chests. |
| Indiv/pop | Allied agents trade individual position for group information. |
| Partial obs | Enforced sharing is a direct reduction of partial observability within the alliance; the learned arm must not receive it (leak test). |
| Generalisation | A learned protocol may fail with a partner trained differently. |
| Evolution/MARL | Core: emergent communication, enforced against learned. |
| Historical | None: alliances are new and off by default. |
| Compute | Pairwise arrays, 3 to 8 percent per tick. |

## B-11. Public reputation

**Owner decision 2026-12-26.** No public reputation in the first alliance implementation; reputation, private trust and information institutions are registered as future research.

**Question.** Does a public reputation channel exist in the first release?
**Recommendation.** (a) not now; private trust only; (b) as its own later study.
**Alternatives.** (b) a separate switch, off by default; (c) on.
**Dependencies.** M10; changes the no-leak rule; B-10.

| Dimension | Consequence |
| --- | --- |
| Learning | (a) keeps the learning problem to pairwise trust; (c) adds a global signal. |
| Diversity | A public score can produce reputation-seeking behaviour. |
| Strategy | **DIFFERS** (c) enables deterrence by reputation; (a) does not. |
| Resources | None direct. |
| Indiv/pop | A public score punishes defectors for everyone, a population-level effect. |
| Partial obs | A global score is a broadcast channel that shifts what every agent can know; (a) keeps the information structure intact. |
| Generalisation | None before it exists. |
| Evolution/MARL | A classic indirect-reciprocity setting for later. |
| Historical | None: off by default. |
| Compute | One array; deferred. |

## B-12. Endgame with alliances

**Owner decision 2026-12-26.** Single survivor is the baseline; a team-victory configuration is kept.

**Owner revision 2026-12-26 (late night).** The standard game starts with single-survivor victory; the Gamemaker may enable joint victory when it serves its objectives and revoke it if justified, under budget, audience, fairness and credibility constraints. Six configurations are preserved (spec 19). The single-survivor text above and the table below are kept for the record.

**Superseded 2026-12-26 by the late-night decision (item 4):** the question, recommendation and alternative (b) below.
Corrected wording: games start with single-survivor victory, and joint victory is a Gamemaker institution that can be enabled
and revoked (spec 19).

**Question.** Keep the single-survivor win, or add a team win?
**Recommendation.** (a) single survivor; (b) team win as a later registered config.
**Alternatives.** (b) team win now as a separate config; (c) replace.
**Dependencies.** M10; B-23; the reward (each change gets its own version id).

| Dimension | Consequence |
| --- | --- |
| Learning | (a) keeps the v1 reward; **DIFFERS** (b) changes the objective, so reward and policy behaviour are not comparable. |
| Diversity | A team win enables genuine team strategies. |
| Strategy | (a) forces the last allied pair to break by design; (b) removes that betrayal incentive. |
| Resources | None direct. |
| Indiv/pop | (a) keeps individual and group goals in conflict; (b) aligns them within a team. |
| Partial obs | None. |
| Generalisation | (b) is a different game, so results do not transfer to (a). |
| Evolution/MARL | Single-survivor is a social dilemma; team win is a cooperative game. |
| Historical | (a) keeps comparability with v1; (b) breaks it. |
| Compute | None. |

## B-13. Entertainment definitions

**Owner decision 2026-12-26.** Entertainment, fairness, uncertainty and cost proxies are operational measurements, not validated human preferences, and are reported as components without an arbitrary aggregate.

**Revised 2026-12-26 by the late-night instructions (item 4):** learned Gamemaker modes need one registered proxy as an
objective, with floors on the others (spec 19.4). All such values remain simulated proxies.

**Question.** Are the operational definitions of entertainment, fairness, uncertainty and cost acceptable as computed proxies?
**Recommendation.** (a) accept, with the standing disclaimer that they are not validated against human judgement.
**Alternatives.** (b) revise; (c) drop entertainment, keep fairness, uncertainty and cost.
**Dependencies.** M11 (S), needs M8 and M9; event log (decision-independent); B-14; RQ-036, RQ-060; W47.

| Dimension | Consequence |
| --- | --- |
| Learning | None unless a proxy is used as a reward; the proposal does not. |
| Diversity | Measures could reward varied outcomes; they are not summed by default. |
| Strategy | A rule-based gamemaker optimising a proxy will shape strategy. |
| Resources | The cost measure tracks supply used for interventions. |
| Indiv/pop | Fairness is a population measure over individuals' outcomes. |
| Partial obs | The uncertainty proxy is about outcome predictability, not agent belief. |
| Generalisation | **DIFFERS** (c) drops the spectacle side of RQ-036 and RQ-060. |
| Evolution/MARL | Enables institutional research: sponsors and gamemakers as designers. |
| Historical | None: pure functions of the event log, stored per game. |
| Compute | One pass over the event log per game; no per-tick cost. |

## B-14. Human study

**Owner decision 2026-12-26.** Human studies are deferred; any future study follows institutional ethics requirements.

**Question.** Is a human preference study ever wanted, and who handles ethics review?
**Recommendation.** (a) not in this program.
**Alternatives.** (b) later separate project with ethics review; (c) now.
**Dependencies.** None in code; B-13; M14 (learned designer needs an objective).

| Dimension | Consequence |
| --- | --- |
| Learning | No human-derived objective for a learned designer (M14). |
| Diversity | None. |
| Strategy | None. |
| Resources | None. |
| Indiv/pop | None. |
| Partial obs | None. |
| Generalisation | No claim about audience preference can be made. |
| Evolution/MARL | A learned designer has only proxy objectives (B-13). |
| Historical | None. |
| Compute | None. |

## B-15. Performance gate

**Owner decision 2026-12-26.** The 2 percent all-flags-off threshold is the initial target, with reliable repeated benchmarks; compiled or accelerated backends where justified, with exactness or established comparability before adoption.

**Question.** Is a 2 percent all-flags-off slowdown a fair gate, and may a compiled backend be a prerequisite for heavier extensions?
**Recommendation.** (a) keep 2 percent, confirmed or changed when M0 measures; allow a compiled backend as a prerequisite for B7 and climate.
**Alternatives.** (b) 5 percent; (c) no gate.
**Dependencies.** M0 (`benchmark_tick.py`); NUMBA_FEASIBILITY.md; ENGINEERING_PLAN_2027 (numba not recommended as a prerequisite); W30.

| Dimension | Consequence |
| --- | --- |
| Learning | Slower games reduce samples per wall-clock hour and so the budget of every campaign. |
| Diversity | None direct. |
| Strategy | None. |
| Resources | None. |
| Indiv/pop | None. |
| Partial obs | None. |
| Generalisation | A compiled backend would need parity tests on every extension. |
| Evolution/MARL | Evolutionary runs are game-count heavy, so tick cost bites hardest there. |
| Historical | **DIFFERS** (c) lets the v1 path slow silently, hurting all benchmark runs; a compiled backend adds a second code path whose determinism must match. |
| Compute | Central: (a) caps drift; the all-on cost is a product (estimated 50 to 100 percent). |

## B-16. Versioning identifier

**Owner decision 2026-12-26.** The versioning scheme, covering configuration, code, observation and action schemas, dependency versions and provenance (wider than a hash of the configuration alone).

**Question.** Accept `hg-env-1.0` for the frozen benchmark and hash-derived `hg-env-2.<n>` ids for bundles?
**Recommendation.** (a) accept.
**Alternatives.** (b) hand-assigned ids; (c) semantic version only.
**Dependencies.** M0 (manifest fields, loader tolerance, orchestrator refusal to mix ids); affects every table in W27, W28, W50.

| Dimension | Consequence |
| --- | --- |
| Learning | A trained policy records the id of the environment it learned in. |
| Diversity | None. |
| Strategy | None. |
| Resources | None. |
| Indiv/pop | None. |
| Partial obs | None. |
| Generalisation | Cross-version evaluation (train on one id, test on another) becomes an explicit, recorded design. |
| Evolution/MARL | None specific. |
| Historical | Central: a derived id cannot drift from the configuration; **DIFFERS** (b) can drift, silently mixing balancing changes into old tables. |
| Compute | Hashing a config at start; negligible. |

## B-17. Flagship tier increments

**Owner decision 2026-12-26.** Flagship advantages are provisional, each with a matched baseline; policy learning is never credited for endowment, sponsorship, a found chest or placement; the unassisted flagship stays central, with ablations, independent training replications, held-out evaluations and generalisation tests.

**Question.** Are +1 z on three attributes (T2), a `favourite` sponsor (T3a), an optional found chest near the podium (T3b) and a favourable biome (T3c) the intended advantages, and at what sizes?
**Recommendation.** (a) accept as proposals pending independent review of sizes; T3b stays optional and must be a found chest; advantages never combined. The owner's decision adds that a matched baseline gets each advantage and that policy learning is never credited for endowment, sponsorship, a found chest or placement.
**Alternatives.** (b) different sizes; (c) drop T3b.
**Dependencies.** M12, M1, M8; M5 for T3b; M6 for T3c; B-04 (z units); B-22; W28 (40 runs, P0).

| Dimension | Consequence |
| --- | --- |
| Learning | Each tier is a 2 by 2 of policy by advantage; baselines receive the same advantage. |
| Diversity | None: tiers are controlled comparisons. |
| Strategy | T3b near the podium creates an early contest around the chest. |
| Resources | T3a and T3b add supply to one agent; the 2 by 2 design controls for it. |
| Indiv/pop | Central: a flagship claim is stated per tier, so an advantage is not credited to policy. |
| Partial obs | None direct. |
| Generalisation | Tiers test whether the flagship's gain survives endowment, institutional and environmental advantages separately. |
| Evolution/MARL | A tiered benchmark for a population of baselines. |
| Historical | T1 is the v1 comparison; later tiers are new. |
| Compute | Configurations and registered ids; W28 cost scales with 5 tiers by 8 seeds. |

## B-18. Retrained-policy compute

**Owner decision 2026-12-26.** Retraining is charged to the owning campaign and flagship costs to its packages; the June 14 capacity model applies, with no lifetime cap.

**Question.** Which campaigns carry the compute of retrained-policy evaluation (one training run per arm per seed)?
**Recommendation.** (c) the flagship budget for the tiers, otherwise (a) the owning campaign.
**Alternatives.** (a) the owning campaign; (b) a shared v2 pool.
**Dependencies.** M12 harness; W27, W28, W47, W48, W50 (the roadmap charges it there); the 210 s cooldown and wall-clock limits; null-block control arms.

| Dimension | Consequence |
| --- | --- |
| Learning | Retraining answers whether a mechanic changes what is learned; fixed-policy evaluation only measures transfer. |
| Diversity | Retraining can reveal new behaviour; fixed policies cannot. |
| Strategy | Strategies adapted to a mechanic appear only with retraining. |
| Resources | None direct. |
| Indiv/pop | Retrained opponents change the population a policy faces. |
| Partial obs | None direct. |
| Generalisation | Skipping retraining leaves every v2 result a transfer result only. |
| Evolution/MARL | Retraining against adapted opponents is the multi-agent question. |
| Historical | None: results are on new ids. |
| Compute | Central: arms times seeds, doubled by null-block controls; the limit is wall clock, not budget. |

## B-19. Sleep state

**Owner decision 2026-12-26.** No sleep state.

**Question.** Add a sleep mechanic or leave it out?
**Recommendation.** (a) leave out.
**Alternatives.** (b) separate proposal later.
**Dependencies.** None now; would interact with M6 and theft.

| Dimension | Consequence |
| --- | --- |
| Learning | None: no sleep action or state to learn. |
| Diversity | A sleep state would add a temporal niche. |
| Strategy | Theft has no "target asleep" term, which keeps theft analysable by attributes and perception. |
| Resources | None. |
| Indiv/pop | None. |
| Partial obs | A sleeping agent would add hidden state. |
| Generalisation | None. |
| Evolution/MARL | None. |
| Historical | None: no change. |
| Compute | None. |

## B-20. Empty carried chests

**Owner decision 2026-12-26.** Empty carried chests and empty sponsor containers first; stocked sponsor deliveries are a separate treatment.

**Superseded 2026-12-26 by the late-night decision (item 1):** "constraint 3" below (chests are consumable). A sponsored
container is a finite, transferable chest. The recommendation (a) stands.

**Question.** A carried chest is always empty. Is an empty container worth sponsoring?
**Recommendation.** (a) empty carried chests for sponsorship; the centre handled by B-22.
**Alternatives.** (b) loadable carried chests with a `load` action; (c) sponsorship delivers a stocked chest deployed in place.
**Dependencies.** M5, M8 (chest drops need M5); B-22; B-09; constraint 3 and 4.

| Dimension | Consequence |
| --- | --- |
| Learning | (a) keeps the action space unchanged; (b) adds `load`. |
| Diversity | (a) makes a sponsored chest a capacity opportunity. |
| Strategy | **DIFFERS** (c) makes sponsorship a resource gift as well as a capacity gift. |
| Resources | (a) adds no supply; (c) adds supply that must be conserved against v1. |
| Indiv/pop | A sponsor's choice of recipient creates an inequality. |
| Partial obs | None. |
| Generalisation | (b) widens the empty-before-moving rule to carried chests, beyond what has been reviewed. |
| Evolution/MARL | Sponsor policy is an institutional design variable. |
| Historical | None: sponsorship is already in v1 as gifts, but chests are new. |
| Compute | (a) specified (L); (b) adds an action (S to M). |

## B-21. Chest recovery and the redeployment cap

**Owner decision 2026-12-26.** No recovery or redeployment of deployed chest items by default. This is distinct from collecting naturally placed or central chests after they are emptied, which stays possible. Tests for ownership, provenance, conservation and consumption on deployment.

**Owner revision 2026-12-26 (late night).** This supersedes the decision above. Empty owned chests can be recovered and redeployed; deployment moves a chest from carried inventory into the environment and never destroys it; there is no redeployment limit initially, and weight, action cost, deployment time, vulnerability and possibly durability are to be investigated as constraints (spec 17). The consumable-chest reading, the consumption-on-deployment test and the alternatives below are kept for the record.

**Superseded 2026-12-26 by the late-night decision (item 1):** the dependency on constraint 3 and the table's "keeps chests
consumable". Corrected wording: recovery and redeployment are permitted with no initial cap.

**Question.** May an owner recover an empty deployed chest and redeploy it up to two times?
**Earlier recommendation (superseded by the owner's decision).** (a) no recovery by default.
**Alternatives (now future configurations, not registered arms).** (b) recovery once; (c) recovery with a cap of 2. Both would make a deployed chest a partly reusable tool, which does not sit with constraint 3 (chests are consumable deployment resources); they would need the owner to relax constraint 3 explicitly first, and neither is in the minimum viable chest.
**Dependencies.** M5; B-09 (recover depends on the empty rule); constraint 3.

| Dimension | Consequence |
| --- | --- |
| Learning | (a) shrinks the state machine; recovery adds a delayed, multi-step plan. |
| Diversity | Recovery allows courier strategies. |
| Strategy | **DIFFERS** (c) makes a chest a reusable tool, a cheap capacity shuttle. |
| Resources | (a) keeps chests consumable per constraint 3. |
| Indiv/pop | Recovery favours agents who can protect a chest. |
| Partial obs | None. |
| Generalisation | With recovery excluded there is no sensitivity arm; a future configuration could add one. |
| Evolution/MARL | A reusable asset allows asset accumulation. |
| Historical | None. |
| Compute | (a) fewer states and tests; recovery adds a durability counter. |

## B-22. Form of central-supply chests

**Owner decision 2026-12-26.** Stocked, unclaimed chests in and around the central supply, emptied before collection.

**Owner revision 2026-12-26 (late night).** Central chests stay stocked and unclaimed and must be emptied before collection. They may also be claimed; claiming does not allow moving a stocked chest; once empty they can be collected or recovered and redeployed without limit.

**Question.** Should central-supply chests be stocked, unclaimed, deployed chests rather than empty carried items?
**Earlier recommendation (now settled by the owner).** (b) stocked, unclaimed, deployed chests that must be emptied before moving, in and around the central supply; the variant (c) with a few extra empty carried containers is not part of the decision.
**Alternatives.** (a) empty carried items only, not permitted by constraint 4.
**Dependencies.** M5; B-08 (supply budget recount), B-09, B-20; constraint 4; W28 T3b.

| Dimension | Consequence |
| --- | --- |
| Learning | The Cornucopia choice becomes a timing problem: take a few items now or spend ticks emptying. |
| Diversity | Splits agents into grabbers and emptiers. |
| Strategy | Central: emptying a chest under contest exposes the emptier to attack. |
| Resources | The centre draws from the stocked-chest budget, which must be recounted to conserve supply against v1. |
| Indiv/pop | Early arrivals gain; the empty-first rule delays that gain and gives followers a chance. |
| Partial obs | Contents of a central chest are hidden until opened. |
| Generalisation | Opening-phase behaviour affects every game, so results depend strongly on this form. |
| Evolution/MARL | A clean social dilemma at the start of every game. |
| Historical | **DIFFERS** from v1's open supply at the centre; with chests off, v1 is unchanged. |
| Compute | No extra cost beyond B-08's count. |

## B-23. Alliance dissolution when fewer than three are alive

**Owner decision 2026-12-26.** Automatic dissolution as the baseline; persistent alliances under single-survivor rules and collective victory kept as configurations; forced dissolution or unavoidable endgame competition is never classified as spontaneous betrayal.

**Owner revision 2026-12-26 (late night).** Dissolution type now matters: voluntary, emergent betrayal, forced, and induced by changed victory eligibility are distinguished (spec 18.2). Former allies may revoke access, withdraw, recover and relocate empty owned chests, protect or abandon storage, loot, attack storage and decide whether to pursue. Automatic dissolution below three alive is the single-survivor baseline; its interaction with joint victory is open decision B-30.

**Revised 2026-12-26 by the late-night decision (item 4):** recommendation (a) applies under single-survivor victory; under
joint victory see B-30.

**Question.** Should an alliance end automatically when fewer than three tributes are alive?
**Recommendation.** (a) end it, and report the consequence in every analysis.
**Alternatives.** (b) the last allied pair persists and breaks by the win condition; (c) tie it to B-12.
**Dependencies.** M10 (one rule); B-12.

| Dimension | Consequence |
| --- | --- |
| Learning | A forced break can look like betrayal to a learner; (a) removes a misleading signal. |
| Diversity | None. |
| Strategy | **DIFFERS** (b) reports betrayal rates inflated by the win condition. |
| Resources | None. |
| Indiv/pop | None. |
| Partial obs | None. |
| Generalisation | Reporting keeps betrayal rates interpretable across setups. |
| Evolution/MARL | A rule that decides how cooperation is scored. |
| Historical | None: alliances are new. |
| Compute | One rule (S). |

## B-24. Risk attitude: representation and milestone

**Owner approval 2026-12-26.** Risk attitude is a distinct research dimension, with a **risk-neutral baseline** and controlled
comparisons of alternative risk preferences. **Sign convention (stated once, used everywhere):** the parameter is `k_averse`; the decision treats an opponent's strength
as its estimate plus `k_averse * std` (clipped to 0 to 1). Positive is **risk-averse** (the opponent is treated as stronger, so the
agent engages less), negative is risk-seeking, zero is neutral. The baseline is `k_averse = 0`: every study runs at `k_averse = 0` unless risk attitude is the
factor under study, and the comparisons are `k_averse = +1` (averse) and `k_averse = -1` (seeking) against it, holding perception, memory and
belief rule fixed. The implementation below (approach 1 and the probe) is the proposed way to do this; it controls `k` only for
scripted agents.

**Status.** Dimension and baseline approved (above); the approaches are the assessment behind the proposal. Part B has no decision for risk attitude, although the owner's constraint
(and B-05) require perception accuracy, belief updating and risk attitude to be experimentally distinguishable. Spec 4.1 names
risk attitude ("how the policy uses an estimate, learned or a scripted bias") but gives no flag design, range or milestone.

**Question.** How is risk attitude represented, in which milestone is it built, and what is the minimum implementation?

**What risk attitude means here.** Risk attitude is how a decision uses an estimate and its uncertainty (layer 5 of the belief
system), after perception, memory and belief updating. It must not be changed by intelligence, noise, memory length or the
belief rule, and it must not be implied by a pessimistic prior (B-05).

### Approaches assessed

| Approach | Mechanism | Fit with the current PPO and NumPy stack | Cost (author's estimate) | What it lets us study | Confounds |
| --- | --- | --- | --- | --- | --- |
| 1. Fixed risk parameter | A scalar `k_averse`: scripted brains use `mean + k_averse * std` as the opponent's strength (sign convention above) | Fits; no training change; needs the scripted voting brain to read beliefs | S to M, about 2 lane-days with a probe harness | Effect of opponents' risk on outcomes; a known risk setting as a controlled factor | Applies to scripted agents only; learned agents' attitude is not set; thresholds in the voting brain interact with belief variance |
| 2. Nonlinear utility (CARA, CRRA) on reward or health | Transform per-step reward or the health-loss term, for example a convex penalty `damage_taken * loss^p` | Fits; a `RewardConfig` field; NumPy | S to M, 1 to 3 lane-days, plus retraining arms | Whether a risk-averse reward changes learned engagement | A per-step transform is not a utility of the return (the utility of a sum is not the sum of utilities); changes reward scale and so the effective learning rate; entangled with reward-design studies (W20) |
| 3. Distributional RL | Learn the distribution of returns; choose actions by a risk measure | Poor fit: PPO has a scalar value head (`training/ppo.py`); needs a new critic and a projection step; better with the optional PyTorch backend, whose staged plan is not complete | XL, over 10 lane-days | The full return distribution; any risk measure after training | New architecture and critic confound risk with capacity; PyTorch results are labelled and not pooled with NumPy |
| 4. CVaR objectives | Optimise the mean of the worst alpha fraction of returns | Partial fit: tail-weighting of episode returns in the policy gradient is possible in NumPy | M to L, 4 to 8 lane-days, plus tuning | Behaviour under an explicit worst-case objective | With alpha 0.1 only about a tenth of games drive the gradient, so risk is confounded with sample efficiency; high variance at 64 games per update |
| 5. Learned preferences | A per-agent k sampled each game, shown to the policy as an input, with the reward linked to k | Fits (one more input, reward from approach 2); NumPy | M, 3 to 5 lane-days, plus retraining | How one policy conditions on preference; evolved or mixed populations | Needs approach 2 for k to mean anything; a visible k is a signal to opponents; the policy must learn the mapping |
| 6. State-dependent preferences | `k_averse` falls as health falls (a desperation rule) | Fits as a scripted rule on approach 1 or inside approach 2 | S on top of approach 1 | Gambles by weak agents; how risk and health interact | A learned policy already conditions on health, so state dependence cannot be told from ordinary policy behaviour unless it is scripted or in the reward only |

### Proposed minimum viable implementation (one approach)

**Approach 1, with a behavioural probe for learned agents.** (a) A flag family `beliefs.risk` with a single parameter `k_averse`, default 0
(neutral, equals v1 behaviour). (b) The scripted voting brain is the `BeliefVotingBrain` rule of the belief system (`threat_used = threat_hat + k_averse * std`). (c) A **risk probe** for learned policies: build a test observation, hold the belief mean fixed, vary the belief
standard deviation, and record the shift of the action distribution; this measures a learned policy's risk attitude by intervention,
without changing perception, memory or the belief rule. (d) `k_averse` never depends on intelligence, noise, memory length or the belief rule
(a test checks this). **Milestone:** M2, beside the belief system, about 2 lane-days (author's estimate; the spec gives no band).
**Dependencies:** M0 (flag), M2 (estimates and variance exist only with noise and records), B-03 and B-05 (the mechanisms it must
stay separable from), the no-leak harness (a scalar must not carry hidden truth). **Evaluation:** a factorial fixed-policy study of
`k_averse` in {-1, 0, +1} crossed with belief rule (B4 against B2; B0 has no mean or variance for it to act on) with scripted agents, games only (6 cells; cost not measured, estimated
at a few hours), plus the probe applied to the 16 retrained B1 and B4 policies of the belief study, which have a standard-deviation input
(no extra training).

**Rule for studies.** Any study that varies perception accuracy (B-03) or belief updating (B-05) holds risk attitude fixed at the
same value in every arm, or varies it factorially in a registered design. A study that varies risk attitude fixes the other two in
the same way.

### Later research extensions (not part of the minimum)

In order: state-dependent k (approach 6, S); a convex damage reward (approach 2, 1 to 3 lane-days, then 15 runs for three exponents
at 5 seeds, 15.9 and 23.4 h, plus the null-block control); learned preferences (approach 5, 3 to 5 lane-days); CVaR (approach 4);
distributional RL (approach 3, after the PyTorch comparability study). Each needs its own pre-registered design and its own
confound control.

| Dimension | Consequence of the minimum implementation (approach 1 plus the probe) |
| --- | --- |
| Learning | Training is unchanged for learned agents; their risk attitude is measured, not set. **DIFFERS** approaches 2, 4 and 5 change the objective or the input and so the learning problem. |
| Diversity | Scripted opponents at several k values give controlled behavioural spread; learned spread needs approach 5. |
| Strategy | Risk decides whether an agent attacks on an uncertain weak estimate or waits; it matters only once perception is noisy. |
| Resources | Cautious agents stay near known supply and avoid contested sites; the effect is small before chests exist. |
| Indiv/pop | A risk-seeking script can beat cautious ones while lowering population survival; the factor separates this from perception skill. |
| Partial obs | Central: the third mechanism of the constraint. With perception and belief fixed it shows how an uncertain estimate is acted on. |
| Generalisation | A policy trained against one k mix may fail against another; scripted k values supply held-out mixes. |
| Evolution/MARL | **DIFFERS** approach 5 makes risk evolvable and the mix endogenous; the minimum keeps it exogenous, easier to interpret. |
| Historical | Off by default; `k_averse = 0` equals v1. Part of the version id. |
| Compute | One multiply-add per estimate for scripted agents; no random draws; negligible against the belief system's 5 to 15 percent. |

---

## New open decisions from the late-night rules (all proposals, awaiting the owner's review)

**Revised 2026-12-26:** the decision table at the top of this page governs where it differs from this one (B-25 default off;
B-29 wording).

| ID | Question | Options | Recommendation and reason |
| --- | --- | --- | --- |
| B-25 | When is a chest abandoned? ("abandoned chests may become unclaimed") | (a) only an explicit `abandon` action; (b) no owner interaction for a timeout; (c) timeout and owner far away; (d) never, only death releases | (b), 48 ticks (range 24 to 192), with the explicit action as a later flag. No extra action, computable from logs. The cost: a distant hidden cache is released too, so include a no-timeout control |
| B-26 | Do permissions survive an ownership change? | (a) all cleared on release or claim; (b) pass to the new owner; (c) survive only public access | (a). The new owner never gave them. Former grantees keep their knowledge of the method either way |
| B-27 | **Decided by the owner 2026-12-26: the death-drop flag is preserved and no mechanic bypasses it; the lead reads this as option (a), with the flag-off branch (the carried chest is retired) to be confirmed by the owner; the recommendation in the last column was not adopted.** What happens to a chest a tribute carries when it dies? | (a) follows the death-drop flag B-07: dropped at the death cell (deployed, empty, unclaimed) when on, retired when off; (b) always dropped; (c) always retired | (b). Chests are finite transferable resources and this never removes one. It does create a small kill incentive with death drops off, which (a) avoids; (b) needs that effect reported |
| B-28 | May a tribute who knows the method, without permission, deposit? | (a) no, withdraw only; (b) yes | (a) once permissions exist. Otherwise a rival can restock a chest to stop its owner moving it. (b) is an interesting later arm |
| B-29 | Is the number of chests controlled, as item supply is? | (a) fixed and reported per arm; sponsor containers count; (b) free | (a). A movable chest is storage capacity, so more chests is more of a resource |
| B-30 | Does "alliances end below three alive" apply under joint victory? | (a) suspended for eligible groups while the rule is joint; (b) always applies; (c) joint groups of three or more only | (a). Under (b) no pair could ever win jointly |
| B-31 | Do introducing and revoking a rule cost the same, and can tributes see credibility? | ratio 1, 0.5, 2 or 4; credibility hidden or shown | Ratio 1 as the control and sweep the rest; hidden by default, since showing it hints at the future |
| B-32 | Who is eligible to win jointly, and what is the reward? | group of at most 2 or 3; minimum alliance age; full reward each or split | At most 2, age 24 ticks, full reward each, with a split-reward arm |

---

## Cross-decision interactions

1. **B-01, B-20, B-17 and B-22 (M5 gap; see "Scope plan for B-01").** M8 sponsor containers, T3b in B-17 and the central chests in B-22 all need M5, which is outside the owner's minimum but inside the roadmap's E12 P1 part (due May 1). Until M4 and M5 exist these decisions have no result; the minimum viable chest is the proposal to deliver them first.
2. **B-01 and the roadmap (M9, M11).** W47 (institutional baselines) needs M9, and B-13's recorders need M8 and M9 (M11); both are in the roadmap's P1 part, after the chests in the proposed order.
3. **B-05, B-01 and the milestone table.** B4 was in M2 by text but M3 by table; the owner's decision puts B0 to B4 in M2, so the table is corrected. Constraint 5 (persistent opponent-health beliefs) is then delivered inside the minimum, provided the health-belief proposal's study is run.
4. **B-03, B-04 and B-05 (constraint 6).** Intelligence sets noise; the belief model sets how noise is used; risk attitude is decided by B-24, which this page adds because Part B has none. A study that varies B-03's intelligence must fix the belief model (B-05) and the B-24 risk setting, or vary them factorially.
5. **B-07, B-09, B-21 and B-22.** Death drops supply goods, the full-chest rule controls chest transport, an emptied chest can be moved and redeployed without limit (late night), and stocked centre chests make emptying a contest. Together they set the theft and looting economy; the first inventory study should not vary more than one of them at a time.
6. **B-07, B-12 and B-23.** Death drops reward kills; single survivor forces the last allies to fight; dissolution below three removes the alliance. All three act on betrayal rates, so betrayal must be reported with all three settings.
7. **B-02, B-15, B-16 and B-18.** Each attribute or belief block enlarges the observation, which raises the first-layer cost (about 2x with everything on), changes the version id, and multiplies retraining compute. The prefix rule keeps old indices stable but a v1 champion cannot use new blocks.
8. **B-04 and B-17.** Tier advantages are +1 z, so the meaning of "z" depends on the correlation structure and on the endowment distribution; changing R changes the size of T2.
9. **B-06 and B-02 (constraint 2).** Adding endurance later and changing drowning to include endurance would together create a swimming trait; keeping B-06 (a) and B-02 (c) together protects constraint 2.
10. **B-10, B-11 and B-12.** Enforced sharing, public reputation and team win each change information or incentive; the first alliance study should hold two of the three at the v1 setting.
11. **B-08 and B-22 (supply conservation).** The centre's stocked chests and the six natural chests must share a single supply budget equal to v1's supply; counting them separately would add supply.
12. **B-15 and B-05.** The B7 filter is the main reason a compiled backend is wanted; if B7 is deferred (B-05 (a)), the compiled backend is not needed before June 14.

## Usability audit (approved)

**Owner approval 2026-12-26.** The audit is approved. It is updated below for the late-night rules; rows marked "new" were added
after the approval and are part of the same standing rule (a feature counts only when usable and experimentally tested).

**Superseded 2026-12-26 by the owner's approval of parallel engineering lanes:** "unless a second lane exists" and
"post-June 14 with one lane" in the table below, and "nothing can be used before June 14" for M10. Corrected wording: these
belong to Q or R and are scheduled by lane capacity and dependencies.

The first version went through all 24 decisions and listed every feature that is nominally in scope under the owner's minimum (M0, M1, M2, M8,
M12) or under the proposed plan P, but that agents cannot use, or that cannot be evaluated or investigated scientifically. A
feature is "usable" when it is in the observation or action menu and reachable by a scripted exerciser, and "evaluable" when an
experiment can measure its effect. Decisions not listed have no such gap (for example B-14, B-19, which build nothing, and B-15,
B-16 once their tooling exists). Costs are author's estimates in lane-days and machine hours (1.06 and 1.56 h per run).

| Decision | Feature | Why it is unusable or unevaluable | Fix and cost |
| --- | --- | --- | --- |
| B-01 | Sponsor chest drops in M8; flagship tier T3b | They need M5, which the minimum excludes | Minimum viable chest in plan P: 8 to 11 lane-days |
| B-01 | Institutional baselines (W47), entertainment proxies (B-13) | They need M9 and M11, outside the minimum | M9 and M11, 3 to 5 lane-days, inside the roadmap's P1 part |
| B-03 | Intelligence benefit (noise and memory) and its no-dominance test | The scripted voting brain does not read noisy health or records, so a fixed-policy test would show no benefit; only a retrained policy could show it | The voting brain reads belief inputs: part of the 1 to 2 lane-days of M2 growth; the retrained study (33.9 and 49.9 h) |
| B-04 | The independent-attributes control | W27 has 4 cells by 3 seeds (12 runs); the roadmap row does not say the control is among the cells, and 3 seeds are too few to separate correlation from attribute effects | If absent, add the control: 12 runs, 12.7 and 18.7 h; or label the result exploratory |
| B-05 | Beliefs B3 to B7 comparison; persistent health beliefs | B0 to B4 now in M2, but without scripted use or a retrained study the belief rules cannot be told apart | The belief study above (design B, 32 runs); B5 to B7 stay in M3 (2 to 4 lane-days) |
| B-06 | Load term of the water move-success formula | Load is zero until inventory exists (M4a), so the formula has no load effect before then | M4a is in the minimum viable chest (included) |
| B-07 | Death drops behind a flag | Needs M4b; no study before it | M4b, 1 to 2 lane-days, then a paired arm of 5 runs (5.3 and 7.8 h), outside plan P |
| B-08 | Chest counts 6 and 3; supply control | Only testable with M5; the calibration test is the first check | Included in the minimum viable chest; scarcity extension 10 runs (10.6 and 15.6 h) |
| B-09 | Empty-before-moving for owned chests | Owned chests exist only after `deploy`, and the rule bites only when `collect` exists | Both in the minimum viable chest; unit tests plus the chest study |
| B-10, B-11, B-12, B-23 | Alliances, sharing arms, team victory, dissolution | M10 is not in plan P; nothing can be used before June 14 | M10, 5 to 10 lane-days; three-arm study (enforced, learned, none) at 5 seeds is 15 runs, 15.9 and 23.4 h; priced as P2 in the roadmap |
| B-13 | Entertainment, fairness, uncertainty, cost recorders | M11 needs M9 as specified | Build M11 against M8 and the v1 gamemaker events if the owner accepts it: about 1 lane-day; no retraining |
| B-15 | The 2 percent gate | The tick benchmark measures the game only, not the larger policy input that every flag adds (50 to about 80 numbers) | Benchmark both the game tick and a full training iteration per flag in `benchmark_tick.py`: about 0.5 lane-day inside M0 |
| B-17 | Tier T3c (favourable biome) | Needs M6, outside plan P | Drop T3c from the June 14 tiers, or add M6, 5 to 10 lane-days |
| B-17 | Matched baselines | A baseline must receive the same advantage; scripted baselines must be able to use a found chest and a sponsor | Chest and sponsor access in the voting brain: included in the chest lane (about 1 lane-day) |
| B-20 | Stocked sponsor deliveries as a separate treatment | Owner decided empty containers first; the stocked treatment is not in the minimum viable chest | A later arm (about 1 lane-day and 5 runs, 5.3 and 7.8 h) |
| B-21 | Recovery and redeployment (revised: permitted) | Usable in the minimum viable chest; without time, seal or wear the only costs are weight and ticks | Arm C4 of the chest study (5 runs); M5b, 3 to 4 lane-days, then a parameter sweep (not priced) |
| B-24 | Risk attitude in learned agents | The minimum sets k only for scripted agents; learned risk is measured by a probe, not controlled | Learned preferences (approach 5) in the later extensions: 3 to 5 lane-days |
| Chest options | Locks, `grant`, `pry`, concealment, `attack_chest` | Not in the minimum viable chest (`claim` now is) | Keep out of June 14 unless a second lane exists; not counted as completed |
| New: B-05 | The never-encountered prior | It had no observation input | One input added (see the belief system) |
| New: abandonment | "Abandoned chests may become unclaimed" | No criterion and not in the minimum | B-25 and M5b |
| New: permissions | Grant and revoke without alliances | Usable only through explicit grants; alliance permissions need M10 | M5c, 3 to 4 lane-days, then a design for RQ-101 (not priced) |
| New: locks C2 to C4 | Lock change and its gates | Needs M5c and M5d and a random-gate control | M5d, 3 to 4 lane-days |
| New: dissolution labels | The four classes | Nothing to label before M10 | With M10, 1 to 2 lane-days |
| New: victory rules | Modes 2 to 6 | Joint victory needs alliances; learned modes need M14 | M9b, 5 to 8 lane-days after M10 |
| New: fire and smoke | Heat, cooking, smoke, cover | Needs M6; no thermal survival pressure without it | 11 to 19 lane-days for M6 and M7; post-June 14 with one lane |


## Simulator infrastructure that does not depend on any open question

These items can proceed now, with the corrections below applied to Part B's list. **None of them may alter existing
experimental behaviour or pre-empt an option.** Each is built so a proposed value (such as the 2 percent gate) is a parameter,
not a constant, and each must pass the all-flags-off golden check before merging.

| Work | Spec section | Guard against changing behaviour or pre-empting an option |
| --- | --- | --- |
| Versioning scaffold: `ExtensionConfig`, per-family flags defaulting off, manifest fields, loader tolerance for historical configs | 2.2, 2.3, M0 | Defaults off; historical configs load unchanged. The id hash is not built here (it depends on B-16). |
| Per-family random generators | 2.4, M0 | They must not draw from `Game.rng`, so no v1 draw moves, and must not be seeded in a way that fixes B-04's sampler design. |
| Golden gate in two modes, comparing outcomes and the final `Game.rng` state | 2.4, M0 | Test only; extension of the goldens to uncovered brains depends on A-03 and is not included. |
| Observation and action prefix rules | 2.2, M0 | Existing indices never move; adding a block cannot reorder v1's. |
| `benchmark_tick.py` | 11, M0 | Measures only; the gate value stays a parameter (B-15). |
| Fixed-policy and retrained-policy evaluation harness, matched seeds, null-block control | 2.5, M12 harness part | No tier definitions (B-17) and no budget allocation (B-18). |
| Strict no-leak test harness | 4.5, M2 harness part | Defined before any belief model; chooses none. |
| Conservation and state-invariant test frameworks | 5.6 | Cases for B-07, B-21 and B-22 are added after those decisions; the framework fixes no rule. |
| Entity record store as a struct of arrays | 4.4, M2 | Not read by any v1 path; memory only when the family is on. |
| Copula sampler as a generic function of a correlation matrix | 3.5, M1 | R is a parameter (B-04); not wired into any default. |
| Event log (the raw narrative record) | 8.4, M11 | Append-only and draws no random numbers; the proxy definitions (B-13) are not built here. |
| Parameter register with a "for independent review" flag | 10 | Registry only. |
| Documentation page, tests and changelog line for each new module | project workflow | Required for every change. |

B-24's scalar and the flag family for it are infrastructure only in the sense of the flag scaffold; the scalar's semantics wait for B-24.

Corrections to Part B's list applied above, and effect of the owner's decisions. Several items Part B marked as waiting are now
decided and may be built, but only inside the plan and with the guards above: the version identifier (B-16, the scheme is
decided and is wider than a hash of the configuration), the entertainment and related recorders (B-13, components with no
aggregate), chests (B-08, B-09, B-20 to B-22), alliances (B-10 to B-12, B-23), flagship tiers (B-17) and death-drop code (B-07).
Climate still waits for the endurance and environmental decisions (B-02). The B4 milestone assignment is settled (B-05, M2).
The golden extension to uncovered brains is an engineering prerequisite for any change that relies on it (RQ-056 decision).
