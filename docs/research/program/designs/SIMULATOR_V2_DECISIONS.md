# Simulator v2: the 24 decisions with their scientific consequences

Status: for the owner's review, December 2026. This page restates Part B of
[OWNER_DECISION_PACKAGE_2026-12.md](OWNER_DECISION_PACKAGE_2026-12.md) (decisions B-01 to B-23, already cross-checked) and adds B-24 (risk attitude, which Part B does not cover) and,
for every decision, its dependencies and its consequences on ten research dimensions. The owner decided B-01 to B-23 on 2026-12-26 (night); this page records each decision, and B-24 and the proposals below are not yet decided. The mechanics
are in [SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md); the schedule is in [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md).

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

From RESEARCH_DECISIONS.md, entries "2026-12-26" and "2026-12-26, later" item 7. No generalized crafting, crafting
proficiency or chest recipes. No independent swimming characteristic. Chests are limited consumable deployment resources
acquired through discovery, sponsorship or natural placement. Unclaimed stocked chests in the central supply must be emptied
before they can be moved. Perception is intelligence-dependent and opponent-health beliefs persist. Perception accuracy, belief
updating and risk attitude are three distinct mechanisms and a study that varies one fixes the other two. Heterogeneous agents,
environmental specialization, storage, alliances and institutional research are priorities. No starting-inventory chests
(owner, 2026-12-26, night).

## Status of this page and what the owner has decided

On 2026-12-26 (night) the owner decided B-01 to B-23 (RESEARCH_DECISIONS.md, entry "2026-12-26, night", item 2). Each decision
section below begins with a line marked **Owner decision 2026-12-26**, which states what the owner decided, and keeps the
earlier recommendation and alternatives for the record. The owner's wording governs where it differs from the earlier
recommendation. Balancing values stay experimental parameters until reviewed and validated.

The following are **proposals awaiting the owner's review**, not decisions: the minimum viable chest (section "Minimum viable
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
   comparison below is against the budget the roadmap already carries (26 to 36 lane-days in all).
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
| Persistent health beliefs (B3, B4, prior for never-encountered opponents, variance, leakage harness) | M2 growth | +1 to +2 | Adds to the P0 part |
| Risk-attitude minimum implementation (B-24) | M2 | +2 | Adds to the P0 part |
| Minimum viable chest | M4a, M5-MVC, sponsor container delivery in M8 | 7 to 10 (M4a 2 to 3, M5-MVC 4 to 6, sponsor container 1) | Inside the P1 part |
| Institutions | M9 (M), M11 (S) | 3 to 5 | Inside the P1 part |
| Rest of inventory (give, steal, death drops, B-07) | M4b | 1 to 2 | P1 part, if room |
| Advanced rule-based beliefs | M3 (B5 to B7) | 2 to 4 | P2 in the roadmap |
| Environmental specialisation | M6 (L), M7 (M) | 7 to 14 | P2 in the roadmap |
| Alliances | M10 (L) | 5 to 10 | P2 in the roadmap |

### Options for the order of the later milestones (the minimum is fixed)

The roadmap's budget is 12 to 18 (P0 part) plus 14 to 18 (P1 part), so 26 to 36 lane-days.

| Option | Order within the remaining capacity | Total lane-days | Against the roadmap's 26 to 36 | Experiments added, machine hours (expected, conservative) | Not reached before June 14 |
| --- | --- | --- | --- | --- | --- |
| P (recommended) | M2 growth and B-24 in the P0 part (15 to 22); then the P1 part chest-first: minimum viable chest (7 to 10), then M9 and M11 (3 to 5) | 25 to 37 | Overlaps the band (its top, 37, is one lane-day above 36); net cost is the 3 to 4 lane-days of M2 growth and B-24 | Belief study 31.8, 46.8; chest study 21.2, 31.2; total 53.0, 78.0 | M3, M4b, climate, alliances |
| Q | P, then M4b and M3 | 28 to 43 | Up to 7 lane-days over | P plus advanced-belief and death-drop arms (not yet designed, not priced) | Climate, alliances |
| R | Q, then M6 and M7 (environmental specialisation) | 35 to 57 | Up to 21 lane-days over; needs a second lane or experiments after June 14 | Q plus climate arms (W60 prices S24 to S26 and S34 to S37 at 41.5 and 61.5 h with alliances) | Alliances |

Alliances (M10) stay in the prioritised roadmap after these options.

**Recommendation (proposal).** Commit to P. Treat Q as the next step at a dated decision point (suggested: the March 31
release-candidate tag) if the M0 benchmark shows the all-flags-off cost within the 2 percent initial target and M4a to M5-MVC are on
schedule. Do not commit to R before the P studies have reported. Reason: the owner ranked chests first, and P is the smallest plan
under which the chest constraints, the persistent-health-belief constraint and the risk-attitude separation are exercised by an
experiment, not only implemented, while staying inside the budget the roadmap already carries.

### Effect on the roadmap (proposal)

- **Packages that move.** The chest core of W48 (inventory and chests, P1, 19 h expected and 28 h conservative) moves to P0 as a
  minimum-viable-chest study, and the belief part of W47 (P1, 27 and 43 h as a whole) moves to P0 as the health-belief study. The
  institutional part of W47 stays P1 (needs M9). W28's tier T3b stays optional until M5-MVC passes its definition of done. W27 and
  W28 are unaffected except that the null-block control arm has a different input size once the observation grows.
- **P0 load.** If neither study overlaps what W47 and W48 already hold, P0 rises from 647.1 expected hours to 700.1 (25.7 percent of
  2,720 hours) and from 955.0 conservative hours to 1,033.0 (50.6 percent of 2,040). The overlap with W47 and W48 reduces P1 by the
  same amount; the roadmap lane must assign it, and this page does not.
- **Calendar.** The belief study needs the M2 release (March 31 candidate) and fits April, whose P0 load rises from 146.4 to about
  193 conservative hours of 360 (about 54 percent), leaving about 95 h of P1 room after the 20 percent reserve. The chest
  milestone is due May 1 in the roadmap's P1 part; the chest study runs after it, in May, where P0 load is 0 and P1 room is 298 h.
  M4 and M5 depend only on M0 and M1, so they can start after March 1 and run beside M2, M8 and M12 if a second lane exists;
  with one lane the May 1 date is at risk and the chest study moves later in May.
- **Benchmark implications.** Spec estimates per tick for 24 tributes: attributes under 3 percent, perception noise 3 to 8, records
  and rule-based beliefs 5 to 15, inventory 2 to 5, chests 3 to 8. Under P that is about 8 to 23 percent with the belief system on and
  about 5 to 13 percent with the minimum chest on, each over the v1 tick; the two are not additive in the worst case. The policy input
  grows from 50 to about 79 numbers (about 1.6 times the first-layer cost). The all-flags-off path must stay within the 2 percent
  initial target (B-15), measured by repeated benchmarks. Determinism: every new draw (noise, chest placement, sponsor container
  delivery, copula) comes from a per-family generator, never `Game.rng`, so a flags-off game and its final generator state equal
  v1's; the golden gate runs in both modes before each merge.

## Minimum viable chest (proposal, awaiting the owner's review)

**What is decided and what is proposed.** The owner decided (B-08, B-09, B-20, B-21, B-22 and the constraint list) that chests
come from three sources only (discovery, sponsorship, natural placement or central supply); that there is no starting-inventory
chest and no crafting; that 6 natural and 3 central-supply chests are calibration values with total supply controlled; that the
empty-before-moving rule covers unclaimed and owned chests; that carried chests and sponsor containers are empty; that deployed
chest items are not recovered or redeployed by default while natural and central chests can be collected once emptied; and that
central chests are stocked, unclaimed, in and around the central supply, and emptied before collection. What follows is the
proposal for the smallest chest system that honours those decisions and can be tested with learned agents before June 14.

### Essential and optional mechanics

| Mechanic | Class | Reason |
| --- | --- | --- |
| Spawn: natural chests (6, deployed, unclaimed, stocked) | Essential | Source 1 (discovery); the owner's calibration count |
| Spawn: central supply (3, deployed, unclaimed, stocked, in and around the centre) | Essential | Source 3; constraint 4 binds here |
| Spawn: sponsor container (empty carried chest delivered by a sponsor drop) | Essential | Source 2; B-20 first treatment |
| Carried versus deployed (a carried chest is an empty container of weight 1.0; `deploy` consumes the carried item and creates a deployed chest object, empty) | Essential | The lifecycle the owner defined; consumption on deployment is tested |
| Store and retrieve (`deposit` and `withdraw` of food and medicine, one item per tick) | Essential | Without it a chest is not storage |
| Empty-before-moving rule, for unclaimed and owned chests (B-09) | Essential | Constraint 4 and B-09; moving means `collect` |
| `collect` of a natural or central chest, once empty, becomes a carried chest (at most once per chest) | Essential | Owner decision B-21: collecting stays possible |
| Provenance and ownership as records (`provenance` in natural, central, sponsor; `owner` none or a tribute id set by `deploy`) | Essential | The owner asks for ownership and provenance tests; the owned-chest rule needs an owner field |
| Supply conservation (chest contents drawn from the v1 supply budget) | Essential | B-08: total supply controlled |
| `claim`, locks, `grant` and `revoke`, `pry`, concealment | Optional | Permissions and theft; need alliances and carry a large action increase |
| Destruction (`attack_chest`) | Optional | Needs the gamemaker and hazards for full meaning |
| Recovery and redeployment of deployed chest items | Excluded by default | Owner decision B-21; see B-21 |
| Weapons, give, steal, death drops | Out of the chest MVC | M4b |

The `deploy` and `collect` rules together mean a chest has at most one relocation (`moves_used` at most 1) and is a consumable
resource: a sponsor container is used up when deployed, and a collected natural or central chest, once redeployed, cannot be
collected again. The single relocation limit is this page's proposal; the owner's text says collecting stays possible and
redeployment of deployed items is off by default, and does not give a cap.

### Milestones, modules and cost

- **Milestones.** M0 and M1 (prerequisites; M1 for body-size carrying capacity), then a first part of M4 (**M4a**: typed inventory
  with weights and capacity, carried chest item, `pick_up` and `drop` of items), then **M5-MVC** (the chest object, the state
  machine, `deploy`, `deposit`, `withdraw`, `collect`, natural and central placement), and the sponsor container delivery inside M8
  (needs M5-MVC).
- **Code modules.** `hunger_games/config.py` (extension flags and counts); a new `hunger_games/chests.py` (chest state as arrays: x,
  y, state, owner, provenance, `moves_used`, contents counts); `hunger_games/player.py` and `resources.py` (typed inventory,
  carried chest); `hunger_games/actions.py` (new `ActionType` members); `hunger_games/perception.py` (blocks, `VECTOR_SIZE`,
  `VECTOR_NAMES`); `hunger_games/brain/neural.py` (`MENU_SIZE` and the legal-action mask); `hunger_games/game.py`
  (`_resolve_action`, placement hook, supply calibration); `hunger_games/arena.py` (natural and central placement, from the family
  generator); `hunger_games/sponsors.py` (empty container gift); `hunger_games/recorder.py` and `records.py` (events: deploy,
  deposit, withdraw, collect); tests and a docs page for each.
- **Cost.** M4a 2 to 3 lane-days, M5-MVC 4 to 6, sponsor container 1: **7 to 10 lane-days**, author's estimate (the spec gives M4
  2 to 4 and M5 5 to 10 for the full versions). The pack fields of v1 `player.py` were not re-audited for this estimate.
- **Observation changes.** Block `inventory`, 8 numbers: load fraction; counts of food, medicine, carried chest and one spare; distance
  and direction to the nearest remembered chest from own memory (3); adjacent-to-chest flag. Block `chest-visible`, 6 numbers for the
  nearest visible chest: relative position (2); owner state as one-hot none, me, other (3); full or empty (1). Together 14 more
  inputs, appended after the existing ones (the prefix rule), so `VECTOR_SIZE` goes from 50 to 64 for this block alone.
- **Action changes.** Six entries appended to the flat action menu: `deploy`, `collect`, `deposit_food`, `deposit_medicine`,
  `withdraw_food`, `withdraw_medicine`. The existing menu is a flat categorical with a legality mask, so a factored head is not
  needed for the MVC, and illegal actions (no chest adjacent, chest not empty for `collect`) are masked. Weapons are not storable in
  the MVC.

### Tests the MVC must carry (owner's list)

Ownership (owner set by `deploy` only; none for natural and central; an owned chest that holds items cannot be collected).
Provenance (each chest keeps its source; central chests stay stocked until emptied). Conservation (items on ground, carried and in
chests equal the v1 supply plus sponsor deliveries minus consumption, every tick, 1,000 random games; chests-on supply equals
v1's after calibration). Consumption (deploying a carried chest removes the item; a collected chest cannot be collected twice).
Empty-before-moving (a full chest never moves, claim-free, owned or unclaimed). Golden gate with every flag off.

### Evaluating experiment (proposal)

- **Question.** Do learned tributes use chests (deposit, withdraw, collect), does stored supply change survival, and does the
  empty-before-moving rule at the central supply change opening-phase behaviour, with total supply controlled?
- **Arms, 5 seeds each (the S64 working configuration).** N0 null-block control (enlarged input fed zeros, chest actions masked); C1
  natural chests only; C2 natural plus central stocked chests; C3 C2 plus sponsor empty containers. 4 arms, 20 runs.
- **Primary outcome.** The fraction of consumption events that came from a chest, with an interval; secondary, days survived and
  the opening-phase action counts. The spec sets no power target (STATISTICAL_REPORTING_STANDARD.md governs), so 5 seeds detect large
  effects only and the report must say so.
- **Cost.** 20 runs at 1.06 and 1.56 h per run including cooldown: **21.2 h expected, 31.2 h conservative**. Optional extension: a
  scarcity arm (half the food supply) on N0 and C3, 10 more runs, 10.6 and 15.6 h (31.8 and 46.8 h in all), because chests may be
  used only under scarcity (spec 5.6). The roadmap prices W48 at 19 and 28 h, so the 20-run core is about 2 h and 3 h above it. A
  fixed-policy check with v1 champions (passive mechanical effect and conservation) is games-only and not priced in the roadmap
  (estimate under 2 h, unmeasured).
- **Retraining.** Included above: every arm is a retrained arm; the null-block control is arm N0.

### Definition of done (proposal)

A chest feature counts as completed only when all of the following hold. (1) **Built:** merged with tests and a docs page, and the
golden gate (v1 config and v2 code with all flags off, including the final `Game.rng` state) passes. (2) **Usable by agents:** every
new action is in the action menu with a correct legality mask, the new observation blocks are populated and appear in a learned
policy's input, and a scripted exerciser agent completes the full lifecycle (collect an emptied chest, deploy it, deposit, withdraw)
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
| 2. Perceived information | What the sensor reports this tick | `Report` arrays for the pairs in sight: reported health, reported threat, noise sigma used; reported health is `clip(h + eps, 0, 1)` with `sigma = sigma_0 * exp(-0.25 z_I) * (1 + 0.5 d / vision)` (spec 4.2) | The perception call |
| 3. Remembered observations | What is kept and for how long | `RecordStore`, a struct of arrays of shape (24, 23, F): `ever_encountered`, `last_seen_tick`, `last_health_reported`, `last_sigma`, `last_x`, `last_y`. A record older than `memory_ticks = base * (1 + 0.3 z_I)` is evicted; `ever_encountered` is kept | The perception call and events the agent was party to |
| 4. Inferred belief | The belief rule applied to a record | `BeliefModel.estimate(record, now) -> (mean, variance)`, one object per rule, pure functions of the record and the clock | On demand, nearest K = 3 |
| 5. Uncertainty | Variance carried with each belief | `belief_var`, a float beside `belief_mean`: observation variance at last sighting plus `q * dt`; maximal for a never-encountered or evicted opponent | Same call as layer 4 |

### Belief rules (B0 to B4, as the owner decided)

Never-encountered opponents (no record): prior **full health** (mean 1.0, maximal variance) or a **time-dependent prior**
`mean(t) = 1 - c * t / T` (c a parameter, T the game length; the opponent is assumed to have lost health as the game progresses;
an own-state-anchored variant is a registered alternative). Previously encountered opponents: **recovery toward full health** (B2),
**persistence at the last observed value** (B4), **deterioration** (B3, drift below 0.5 only), with B0 (no memory; an unseen opponent
is absent) as the baseline and B1 (full health after a sighting) as a special case of the prior. A record evicted by the memory limit
falls back to the never-encountered prior, so memory capacity and update rule stay separate. All rule parameters (tau, tau_b, c, q)
are experimental parameters, flagged for review.

**Keeping the mechanisms distinguishable.** Perception accuracy enters only through `sigma` (`beliefs.perception`); memory capacity
only through `memory_ticks` (`beliefs.records`); belief updating only through the rule (`beliefs.update`); risk attitude only after
layer 5 (B-24). Intelligence scales sigma and `memory_ticks` through two separate switches, so each can be varied alone. **No rule
parameter is a function of intelligence**, so pessimism (full-health prior) is a rule choice and cannot stand in for high
intelligence, and optimism (deterioration) cannot stand in for low intelligence. A test enforces this: two agents that differ only
in `z_I`, given identical records and clock, receive identical belief means and variances.

### Observation and cost

- **Observation.** The nearest K = 3 records, five numbers each (relative last location 2, time since seen, belief mean, belief
  standard deviation): 15 more inputs, so `VECTOR_SIZE` goes from 50 to 65 for this block, and the visible-player health entries
  carry the noisy report. No new actions.
- **Modules.** `hunger_games/config.py` (flags); a new belief module with the record store and the rules; `perception.py` (noisy
  report, blocks); `game.py` (the perception call); `brain/voting.py` (the scripted brain must read the belief so fixed-policy
  evaluation of B-03 and B-05 is possible; see the usability audit); `brain/neural.py` (input size); tests and a docs page.
- **Cost.** M2 grows to **3 to 5 lane-days** (spec band 2 to 4 for B0 to B2): B3, B4, the prior, the variance field and the leakage
  harness add 1 to 2. Tick cost 5 to 15 percent with records on (spec estimate); no `Game.rng` draws (noise from the family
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

### Evaluating experiment (proposal)

- **Question.** Does a persistent belief about opponents' health change what learned tributes do and how long they survive, and which
  assumption (for opponents seen before, for opponents never seen) matters?
- **Fixed during the study.** Perception noise sigma_0 = 0.10, intelligence z_I = 0 for all agents (so memory capacity is constant),
  risk attitude neutral (B-24). Only the belief rule varies.
- **Arms, 5 seeds each.** N0 null-block control (enlarged input, no noise, belief inputs zero); B0 noise on, no memory; R recovery
  toward full health; P persistence; D deterioration (R, P, D with the full-health prior); P+T persistence with the time-dependent
  prior. 6 arms, 30 runs. A full 2 (prior) by 3 (rule) crossing plus B0 and N0 would be 8 arms and 40 runs (42.4 and 62.4 h); the 6
  arm core does not estimate the prior-by-rule interaction and the report must say so.
- **Outcome.** Primary, days survived per game; secondary, attack rate on opponents estimated below half health, and the share of
  engagements with opponents last seen out of vision. Fixed-policy evaluation: the scripted voting brain with belief inputs, games
  only. The usability check: zeroing the belief inputs at evaluation must change at least one retrained policy's action
  distribution, else the policy ignores the feature.
- **Cost.** 30 runs at 1.06 and 1.56 h: **31.8 h expected, 46.8 h conservative**, retraining included (every arm is retrained). The
  roadmap prices all of W47 at 27 and 43 h, so the belief study alone exceeds it; the roadmap lane must reconcile.
- **n.** 5 seeds per arm detect large effects only; no power target is set by the spec.

### Definition of done (proposal)

Built (tests, docs page, golden gate with flags off including the final `Game.rng` state); usable by agents (belief inputs in the
policy input and in the scripted brain, with a scripted exerciser showing the belief changes its decisions); experimentally tested
(the study above reported with intervals); leakage tests 1 to 6 green. Without the study the feature is "built, not evaluated".

## Summary table

Decisions B-01 to B-23 are the owner's of 2026-12-26 (night); B-24 is a proposal.

| ID | Topic | Owner decision (B-24: proposal) | Dimensions most affected |
| --- | --- | --- | --- |
| B-01 | Scope before June 14 | M0, M1, M2, M8, M12 are the minimum; other milestones stay in the prioritised roadmap, inventory and chests first | evolution/MARL, historical, compute |
| B-02 | First attribute set | Strength, intelligence, body size; endurance with the environmental mechanics, never a swimming attribute | diversity, historical, compute |
| B-03 | Intelligence cost and benefit | Perception and memory first; reasoning, learned beliefs, planning later; no optimiser-speed multiplier | partial obs, learning, indiv/pop |
| B-04 | Attribute correlation | R(S,B) = 0.4 provisional, with the independent-attributes control | diversity, indiv/pop, generalisation |
| B-05 | Belief models | B0 to B4 in the first belief milestone; never-encountered and previously observed beliefs distinct; B5 to B9 kept | partial obs, learning, compute |
| B-06 | Drowning and heavy loads | Move-success penalty first; health consequences as reviewed extensions | diversity, strategy, resources |
| B-07 | Item death drops | Behind an independent flag; incentive effects investigated | strategy, resources, indiv/pop |
| B-08 | Chest numbers | 6 natural and 3 central chests as calibration values; supply controlled | resources, historical |
| B-09 | Full-chest rule scope | Empty-before-moving extends to owned chests | strategy, resources |
| B-10 | Information in alliances | Automatic sharing, explicit communication and no-sharing controls | evolution/MARL, strategy, partial obs |
| B-11 | Public reputation | None in the first alliance implementation; registered as future research | partial obs, strategy |
| B-12 | Endgame with alliances | Single survivor is the baseline; a team-victory configuration kept | strategy, historical |
| B-13 | Entertainment definitions | Operational measurements, components reported without an aggregate | evolution/MARL (institutions), generalisation |
| B-14 | Human study | Deferred; any future study follows ethics requirements | generalisation |
| B-15 | Performance gate | 2 percent all-flags-off initial target; repeated benchmarks; backends only with exactness or comparability | compute, historical |
| B-16 | Versioning identifier | Scheme covering configuration, code, observation and action schemas, dependencies, provenance | historical, generalisation |
| B-17 | Flagship tier increments | Provisional advantages, each with a matched baseline; no policy credit for endowment, sponsorship, a found chest or placement | indiv/pop, generalisation, resources |
| B-18 | Retrained-policy compute | Retraining charged to the owning campaign; flagship costs to its packages | learning, evolution/MARL, compute |
| B-19 | Sleep state | No sleep | strategy, historical |
| B-20 | Empty carried chests | Empty carried chests and sponsor containers first; stocked sponsor deliveries a separate treatment | resources, strategy |
| B-21 | Chest recovery and redeployment | No recovery or redeployment of deployed chest items by default; collecting emptied natural and central chests stays possible | resources, strategy, compute |
| B-22 | Central-supply chests | Stocked, unclaimed chests in and around the central supply, emptied before collection | strategy, resources, learning |
| B-23 | Alliance dissolution below three alive | Automatic dissolution as baseline; persistent-alliance configurations kept; forced dissolution never counted as betrayal | strategy, historical |
| B-24 | Risk attitude | Proposal: scripted scalar k plus a behavioural probe, built in M2 | partial obs, learning, strategy |

Conflicts with the constraints (resolved in the constraint's favour in Part B): B-22 option (a) of the spec is removed;
B-21's recovery is off by default; B-06 option (c) would change spec rule 3.3 and let endurance act as a swimming trait, so it
is not recommended; B-03 option (b) is rejected on scientific grounds, not by a constraint.

---

## B-01. Scope before June 14

**Owner decision 2026-12-26.** The minimum required scope is M0, M1, M2, M8 and M12. Other milestones are not automatically postponed: advanced beliefs, inventory, storage, environmental specialisation, gamemaker institutions and alliances stay in the prioritised roadmap, inventory and chests first. The plan for those later milestones is the proposal in "Scope plan for B-01".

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

**Status.** Proposal, awaiting the owner's review. Part B has no decision for risk attitude, although the owner's constraint
(and B-05) require perception accuracy, belief updating and risk attitude to be experimentally distinguishable. Spec 4.1 names
risk attitude ("how the policy uses an estimate, learned or a scripted bias") but gives no flag design, range or milestone.

**Question.** How is risk attitude represented, in which milestone is it built, and what is the minimum implementation?

**What risk attitude means here.** Risk attitude is how a decision uses an estimate and its uncertainty (layer 5 of the belief
system), after perception, memory and belief updating. It must not be changed by intelligence, noise, memory length or the
belief rule, and it must not be implied by a pessimistic prior (B-05).

### Approaches assessed

| Approach | Mechanism | Fit with the current PPO and NumPy stack | Cost (author's estimate) | What it lets us study | Confounds |
| --- | --- | --- | --- | --- | --- |
| 1. Fixed risk parameter | A scalar k: decisions use `mean + k * std` of the belief (k below 0 risk-averse, above 0 risk-seeking) in scripted brains | Fits; no training change; needs the scripted voting brain to read beliefs | S to M, about 2 lane-days with a probe harness | Effect of opponents' risk on outcomes; a known risk setting as a controlled factor | Applies to scripted agents only; learned agents' attitude is not set; thresholds in the voting brain interact with belief variance |
| 2. Nonlinear utility (CARA, CRRA) on reward or health | Transform per-step reward or the health-loss term, for example a convex penalty `damage_taken * loss^p` | Fits; a `RewardConfig` field; NumPy | S to M, 1 to 3 lane-days, plus retraining arms | Whether a risk-averse reward changes learned engagement | A per-step transform is not a utility of the return (the utility of a sum is not the sum of utilities); changes reward scale and so the effective learning rate; entangled with reward-design studies (W20) |
| 3. Distributional RL | Learn the distribution of returns; choose actions by a risk measure | Poor fit: PPO has a scalar value head (`training/ppo.py`); needs a new critic and a projection step; better with the optional PyTorch backend, whose staged plan is not complete | XL, over 10 lane-days | The full return distribution; any risk measure after training | New architecture and critic confound risk with capacity; PyTorch results are labelled and not pooled with NumPy |
| 4. CVaR objectives | Optimise the mean of the worst alpha fraction of returns | Partial fit: tail-weighting of episode returns in the policy gradient is possible in NumPy | M to L, 4 to 8 lane-days, plus tuning | Behaviour under an explicit worst-case objective | With alpha 0.1 only about a tenth of games drive the gradient, so risk is confounded with sample efficiency; high variance at 64 games per update |
| 5. Learned preferences | A per-agent k sampled each game, shown to the policy as an input, with the reward linked to k | Fits (one more input, reward from approach 2); NumPy | M, 3 to 5 lane-days, plus retraining | How one policy conditions on preference; evolved or mixed populations | Needs approach 2 for k to mean anything; a visible k is a signal to opponents; the policy must learn the mapping |
| 6. State-dependent preferences | k rises as health falls (a desperation rule) | Fits as a scripted rule on approach 1 or inside approach 2 | S on top of approach 1 | Gambles by weak agents; how risk and health interact | A learned policy already conditions on health, so state dependence cannot be told from ordinary policy behaviour unless it is scripted or in the reward only |

### Proposed minimum viable implementation (one approach)

**Approach 1, with a behavioural probe for learned agents.** (a) A flag family `beliefs.risk` with a single parameter k, default 0
(neutral, equals v1 behaviour). (b) The scripted voting brain applies `mean + k * std` where it currently uses an opponent's
health or threat. (c) A **risk probe** for learned policies: build a test observation, hold the belief mean fixed, vary the belief
standard deviation, and record the shift of the action distribution; this measures a learned policy's risk attitude by intervention,
without changing perception, memory or the belief rule. (d) k never depends on intelligence, noise, memory length or the belief rule
(a test checks this). **Milestone:** M2, beside the belief system, about 2 lane-days (author's estimate; the spec gives no band).
**Dependencies:** M0 (flag), M2 (estimates and variance exist only with noise and records), B-03 and B-05 (the mechanisms it must
stay separable from), the no-leak harness (a scalar must not carry hidden truth). **Evaluation:** a factorial fixed-policy study of
k in {-1, 0, +1} crossed with belief rule (B0 against B4) with scripted agents, games only (6 cells; cost not measured, estimated
at a few hours), plus the probe applied to the 25 retrained policies of the belief study (no extra training).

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
| Historical | Off by default; k = 0 equals v1. Part of the version id. |
| Compute | One multiply-add per estimate for scripted agents; no random draws; negligible against the belief system's 5 to 15 percent. |

---

## Cross-decision interactions

1. **B-01, B-20, B-17 and B-22 (M5 gap; see "Scope plan for B-01").** M8 sponsor containers, T3b in B-17 and the central chests in B-22 all need M5, which is outside the owner's minimum but inside the roadmap's E12 P1 part (due May 1). Until M4 and M5 exist these decisions have no result; the minimum viable chest is the proposal to deliver them first.
2. **B-01 and the roadmap (M9, M11).** W47 (institutional baselines) needs M9, and B-13's recorders need M8 and M9 (M11); both are in the roadmap's P1 part, after the chests in the proposed order.
3. **B-05, B-01 and the milestone table.** B4 was in M2 by text but M3 by table; the owner's decision puts B0 to B4 in M2, so the table is corrected. Constraint 5 (persistent opponent-health beliefs) is then delivered inside the minimum, provided the health-belief proposal's study is run.
4. **B-03, B-04 and B-05 (constraint 6).** Intelligence sets noise; the belief model sets how noise is used; risk attitude is decided by B-24, which this page adds because Part B has none. A study that varies B-03's intelligence must fix the belief model (B-05) and the B-24 risk setting, or vary them factorially.
5. **B-07, B-09, B-21 and B-22.** Death drops supply goods, the full-chest rule controls chest transport, collecting an emptied natural or central chest lets it be moved once, and stocked centre chests make emptying a contest. Together they set the theft and looting economy; the first inventory study should not vary more than one of them at a time.
6. **B-07, B-12 and B-23.** Death drops reward kills; single survivor forces the last allies to fight; dissolution below three removes the alliance. All three act on betrayal rates, so betrayal must be reported with all three settings.
7. **B-02, B-15, B-16 and B-18.** Each attribute or belief block enlarges the observation, which raises the first-layer cost (about 2x with everything on), changes the version id, and multiplies retraining compute. The prefix rule keeps old indices stable but a v1 champion cannot use new blocks.
8. **B-04 and B-17.** Tier advantages are +1 z, so the meaning of "z" depends on the correlation structure and on the endowment distribution; changing R changes the size of T2.
9. **B-06 and B-02 (constraint 2).** Adding endurance later and changing drowning to include endurance would together create a swimming trait; keeping B-06 (a) and B-02 (c) together protects constraint 2.
10. **B-10, B-11 and B-12.** Enforced sharing, public reputation and team win each change information or incentive; the first alliance study should hold two of the three at the v1 setting.
11. **B-08 and B-22 (supply conservation).** The centre's stocked chests and the six natural chests must share a single supply budget equal to v1's supply; counting them separately would add supply.
12. **B-15 and B-05.** The B7 filter is the main reason a compiled backend is wanted; if B7 is deferred (B-05 (a)), the compiled backend is not needed before June 14.

## Usability audit (proposal, awaiting the owner's review)

I went through all 24 decisions and listed every feature that is nominally in scope under the owner's minimum (M0, M1, M2, M8,
M12) or under the proposed plan P, but that agents cannot use, or that cannot be evaluated or investigated scientifically. A
feature is "usable" when it is in the observation or action menu and reachable by a scripted exerciser, and "evaluable" when an
experiment can measure its effect. Decisions not listed have no such gap (for example B-14, B-19, which build nothing, and B-15,
B-16 once their tooling exists). Costs are author's estimates in lane-days and machine hours (1.06 and 1.56 h per run).

| Decision | Feature | Why it is unusable or unevaluable | Fix and cost |
| --- | --- | --- | --- |
| B-01 | Sponsor chest drops in M8; flagship tier T3b | They need M5, which the minimum excludes | Minimum viable chest in plan P: 7 to 10 lane-days |
| B-01 | Institutional baselines (W47), entertainment proxies (B-13) | They need M9 and M11, outside the minimum | M9 and M11, 3 to 5 lane-days, inside the roadmap's P1 part |
| B-03 | Intelligence benefit (noise and memory) and its no-dominance test | The scripted voting brain does not read noisy health or records, so a fixed-policy test would show no benefit; only a retrained policy could show it | The voting brain reads belief inputs: part of the 1 to 2 lane-days of M2 growth; the retrained study (31.8 and 46.8 h) |
| B-04 | The independent-attributes control | W27 has 4 cells by 3 seeds (12 runs); the roadmap row does not say the control is among the cells, and 3 seeds are too few to separate correlation from attribute effects | If absent, add the control: 12 runs, 12.7 and 18.7 h; or label the result exploratory |
| B-05 | Beliefs B3 to B7 comparison; persistent health beliefs | B0 to B4 now in M2, but without scripted use or a retrained study the belief rules cannot be told apart | The belief study above (30 runs); B5 to B7 stay in M3 (2 to 4 lane-days) |
| B-06 | Load term of the water move-success formula | Load is zero until inventory exists (M4a), so the formula has no load effect before then | M4a is in the minimum viable chest (included) |
| B-07 | Death drops behind a flag | Needs M4b; no study before it | M4b, 1 to 2 lane-days, then a paired arm of 5 runs (5.3 and 7.8 h), outside plan P |
| B-08 | Chest counts 6 and 3; supply control | Only testable with M5; the calibration test is the first check | Included in the minimum viable chest; scarcity extension 10 runs (10.6 and 15.6 h) |
| B-09 | Empty-before-moving for owned chests | Owned chests exist only after `deploy`, and the rule bites only when `collect` exists | Both in the minimum viable chest; unit tests plus the chest study |
| B-10, B-11, B-12, B-23 | Alliances, sharing arms, team victory, dissolution | M10 is not in plan P; nothing can be used before June 14 | M10, 5 to 10 lane-days; three-arm study (enforced, learned, none) at 5 seeds is 15 runs, 15.9 and 23.4 h; priced as P2 in the roadmap |
| B-13 | Entertainment, fairness, uncertainty, cost recorders | M11 needs M9 as specified | Build M11 against M8 and the v1 gamemaker events if the owner accepts it: about 1 lane-day; no retraining |
| B-15 | The 2 percent gate | The tick benchmark measures the game only, not the larger policy input that every flag adds (50 to about 79 numbers) | Benchmark both the game tick and a full training iteration per flag in `benchmark_tick.py`: about 0.5 lane-day inside M0 |
| B-17 | Tier T3c (favourable biome) | Needs M6, outside plan P | Drop T3c from the June 14 tiers, or add M6, 5 to 10 lane-days |
| B-17 | Matched baselines | A baseline must receive the same advantage; scripted baselines must be able to use a found chest and a sponsor | Chest and sponsor access in the voting brain: included in the chest lane (about 1 lane-day) |
| B-20 | Stocked sponsor deliveries as a separate treatment | Owner decided empty containers first; the stocked treatment is not in the minimum viable chest | A later arm (about 1 lane-day and 5 runs, 5.3 and 7.8 h) |
| B-21 | Recovery and redeployment arms | Excluded by default | Future configuration only: not registered; see B-21 |
| B-24 | Risk attitude in learned agents | The minimum sets k only for scripted agents; learned risk is measured by a probe, not controlled | Learned preferences (approach 5) in the later extensions: 3 to 5 lane-days |
| Chest options | `claim`, locks, `grant`, `pry`, concealment, `attack_chest` | Optional in the minimum viable chest, so these actions would be unusable and unevaluated | Keep them out of scope for June 14, or add each with its own study; not counted as completed |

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
