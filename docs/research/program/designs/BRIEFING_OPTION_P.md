# Briefing: the scope of option P

For the owner, December 2026. Option P is a **proposal**. Nothing here is implemented and no run is launched. Sources:
[SIMULATOR_V2_DECISIONS.md](SIMULATOR_V2_DECISIONS.md) ("Option P"), [SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md)
sections 12 and 21, and [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md) section 12.

Option P is your required minimum (M0, M1, M2, M8, M12), plus the approved minimum viable chest, plus the approved risk
dimension, plus the rule-based Gamemaker interventions and measures (M9, M11). A **milestone** (M-number) is one block of
simulator work. A **lane-day** is one working day of one implementation lane. All lane-days are estimates.

## 1. What is delivered

| Milestone | Deliverable | Lane-days | Needs |
| --- | --- | --- | --- |
| M0 | Flags (all default off), environment version ids, run manifests, one random generator per feature family, tick benchmark, golden gate (v1 reproduced exactly) | 10 to 14 for M0, M1, M8 and M12 together | none |
| M1 | Strength, intelligence, body size; correlation sampler; district shifts | (above) | M0 |
| M8 | Sponsor budget, rules, announcements, drops | (above) | M0 |
| M12 | Flagship tiers T1, T2, T3a; fixed-policy and retrained-policy evaluation harness | (above) | M1, M8 |
| M2 | Noisy perception, opponent records, chest-location records, rules B0 to B4, both never-encountered priors, leakage tests, the `BeliefVotingBrain` scripted rule | 3 to 5 | M0, M1 |
| B-24 | Risk scalar `k_averse` for the scripted brain (positive is averse; 0 is the risk-neutral baseline); probe for learned policies | 2 | M2 |
| M4a | Typed inventory with weights and capacity, carried chest, pick up and drop | 2 to 3 | M0, M1 |
| M5a | Chest record and state machine: claim, deposit, withdraw, collect, recover, deploy, empty-before-moving, release on death; natural and central placement; conservation and ownership tests | 5 to 7 | M4a, M2 |
| Sponsor container | Empty chest delivered by a sponsor | 1 | M5a, M8 |
| M9, M11 | Named Gamemaker interventions (circle, centre supply drop, announcement only, none) and operational measures | 3 to 5 | M0, M8 |
| **Total** | | **26 to 37** | |

**Why 26 to 37.** An earlier version said 26 to 38 while the spec's rows added to 25 to 36. Both pages are now reconciled:
M0, M1, M8 and M12 are 10 to 14, M2 is 3 to 5 (its base of 2 to 4 plus 1 of growth), and the rows of spec section 21 add to
26 to 37. The roadmap now carries 29 to 39 for E12 (23 to 32 at P0, 6 to 7 at P1), so P lies within that budget and does
not exceed it at either end.

**[Dated note 2026-12-26, after the owner's decision: the roadmap now carries 34 to 59 lane-days plus 3 to 5 for contracts; see the status section at the end.]**

**Inside the total.** The scripted belief-reading rule is part of M2, and the tick benchmark (including about 0.5 lane-day for
timing a full training iteration) is part of M0. The rule may not fit M2's 3 to 5 lane-days.

**Possibly outside the total.** Rebuilding the threat input from perceived or believed health
([BRIEFING_B0_B4_BELIEFS.md](BRIEFING_B0_B4_BELIEFS.md), point 2) is arguably new work; it is small (estimate, under 1
lane-day). The learned personality input that RQ-094 needs is a separate engineering item (E20) and is not part of P.

**Extension Q = P plus M5b and M5c: 32 to 45 lane-days.** It needs a second lane. R (Q plus M10, then M6 and M7) is at least 50 to 77. It adds damage, destruction,
abandonment, move time, seal and wear (M5b, 3 to 4), and permissions, grant and revoke, and mechanism knowledge
(M5c, 3 to 4).

**[Dated note 2026-12-26, after the owner's decision: "needs a second lane" is superseded. Three simulator lanes are planned and Q is the preferred target.]**

## 2. The experimental runs: 57 runs

One run is one training run of the S64 working configuration, at 1.06 h expected and 1.56 h conservative with cooldown.

| Study | Arms | Runs | Expected h | Conservative h | Milestones |
| --- | --- | --- | --- | --- | --- |
| Belief (design B, recommended) | N0 (null control: larger input, fed zeros), B0, B1, B4; 8 seeds each | 32 | 33.9 | 49.9 | M0, M1, M2 |
| Chest | N0; C1 natural chests; C2 plus central chests; C3 plus sponsor containers; C4 C3 with recover on; 5 seeds each | 25 | 26.5 | 39.0 | M2, M4a, M5a, M8 |
| **Total** | | **57** | **60.4** | **88.9** | |

Optional: a scarcity arm (half the food) on N0 and C3, 10 runs, 10.6 h and 15.6 h, giving 67 runs, 71.0 h and 104.5 h.
The risk study uses games only, with no training; its hours are not measured.

The alternative belief design A (30 runs, 31.8 h and 46.8 h) would give 55 runs, 58.3 h and 85.8 h.

**[Dated note 2026-12-26, after the owner's decision: design B was approved with amendments; design A will not run.]**

**What these runs can detect.** In training interactions to the win criterion (single-run SD of its log 0.278; simulation in
the belief briefing): design B, a ratio of about 1.77 (1.92 conservative) with three contrasts; the chest study, 5 seeds per
arm with several contrasts, only about 2.8 or more. The primary outcomes named for the two studies (days survived; share of
consumption from a chest) have no measured spread, so their power is unknown.

The attribute runs (W27, 12 runs) and the flagship (W28, 40 runs) use M1 and M12 but are already in the roadmap. They are
not part of the 57.

## 3. What is deferred, and why

| Deferred | Lane-days (estimate) | Why | Needs first |
| --- | --- | --- | --- |
| M5b: damage, destruction, abandonment, move time, seal, wear | 3 to 4 | Capacity. First in line after P | M5a |
| M5c: permissions, grant and revoke, mechanism knowledge | 3 to 4 | Capacity; needs its own study | M5a, M2 |
| M5d: changeable locks, configurations 2 to 4, pry | 3 to 4 | Needs a study that separates endowed ability from learned choice | M5c, M1 |
| M4b: give, steal, death drops | 1 to 2 | Not needed for the chest study; death drops change incentives | M4a |
| M10: alliances, dissolution, sharing | 7 to 13 | Too large for one lane before June 14 | M2, M4a, M5c |
| M9b: victory rules (modes 2 to 4) | 5 to 8 | Joint victory needs alliances | M9, M10, M11 |
| M3: belief rules B5 to B7 | 2 to 4 | Run only if the simpler rules show an effect (my suggestion) | M2 |
| M6: climate, regions, day and night | 5 to 10 | Large; endurance waits with it | M0, M1 |
| M7a, M7b: fire, heat, cooking, smoke, cover | 6 to 9 | Fire needs climate; smoke needs fire | M6 |
| M13: learned beliefs B8, B9 | over 10 | Belongs to the architecture campaign, post June 14 | M2 |
| M14: learned Gamemakers (modes 5 and 6) | over 10 | Rule-based baselines come first | M9b |
| Flagship tier T3b (chest) | none listed | Optional once the chest meets its definition of done | M5a |
| Flagship tier T3c (favourable biome) | with M6 | Needs climate | M6 |
| Stocked sponsor chests | about 1, plus 5 runs | Empty containers come first (your decision) | M5a, M8 |

**[Dated note 2026-12-26, after the owner's decision: the reasons "capacity" and "too large for one lane" in this table assumed one lane. M5b and M5c are now in Q; M10, M6 and M7 are stretch work (R).]**

## 4. Research questions under option P

"Testable" means the mechanism exists and can be measured. It does not mean runs are funded or a design is registered.
"Priced" says whether the runs are inside the 57.

### Testable before June 14, if the milestone arrives on time

| Question | What it asks, in short | Enabled by | Extent | Priced |
| --- | --- | --- | --- | --- |
| RQ-120, beliefs (B-05) | Does a persistent health belief change behaviour and survival, and which rule matters | M2 | Partly: B0, B1, B4 retrained; B2 and B3 scripted; the time-dependent prior has no experiment | Yes (32) |
| RQ-120, risk (B-24, H-147) | How an uncertain estimate is acted on | M2, B-24 | Scripted agents controlled; learned policies only probed | Games only |
| Attributes and endowment (W27, W28) | Effect of strength, size, intelligence | M1, M12 | Yes | In existing roadmap |
| RQ-095 | Sponsor institutions, one shared population | M8 | Yes | No (W47) |
| RQ-036 | Impatient Gamemaker against reward change | M9 (v1 already allows a version) | Partly | No |
| RQ-044 | Loot-and-recovery lesson | M4a, M5a to pair it with chests | Partly | No |
| RQ-093 | Does memory architecture help (history, GRU, entity attention) | M2 gives a setting where memory matters | Testable in v1 already; richer under M2 | No (W26) |
| RQ-112, RQ-113 | Taught against discovered skills, and retention | M4a, M5a for the chest-basics and cache branches | Partly: branches A and B only | No |
| RQ-119 | How to measure behavioural diversity | none (offline) | Yes, with or without P | Zero compute |

### Not testable under P

| Question | What it asks, in short | Missing milestone |
| --- | --- | --- |
| RQ-094, RQ-096 | Personalities, and their interaction with sponsors | personality input (E20), not in P |
| RQ-101 | Ownership and access institutions | M5c, M10; the registry also makes it depend on RQ-094 and RQ-095 |
| RQ-102 | Is unlimited redeployment self-limiting | Partly W71 (weight, capacity, actions); not testable as a full study under P, rest post. Registry depends on RQ-101. The mechanism exists (M5a; C4 against C3 is a narrow look) |
| RQ-103 | Territoriality around stocked chests | Partly W71 (location behaviour); not testable as a full study under P, rest post. Registry depends on RQ-101 and RQ-114. Positions can be logged under M5a |
| RQ-114 | Supply and scarcity with finite chests | W71 optional arm, not counted; partial evidence only, not testable as a full study under P. Registry depends on RQ-101. The optional scarcity arm is a narrow look |
| RQ-104, RQ-106 | Behaviour after and before an alliance ends | M10 |
| RQ-105 | Four access-control configurations | M5c, M5d |
| RQ-107, RQ-108, RQ-109 | Victory rules as an institution | M9b, M14 |
| RQ-110, RQ-111 | Fire and smoke | M6, M7 |
| RQ-115 | Sharing among allies | M10 |
| RQ-116 | Costly actions as commitment | M5c, M5d, M10 (only relocation exists under P) |
| RQ-117 | Comparative advantage across regions | M6 (and M10 for allied pairs) |
| RQ-118 | Adaptation to environmental and rule change | M6, M9b (M9 interventions give a narrow version) |

## 5. Effect on capacity

Current figures from roadmap section 12.7, after your later decisions. The decisions page used older ones (647.1 and
955.0 h). Capacity after the 20 percent reserve: 2,176 h expected, 1,632 h conservative.

| Load, hours expected / conservative | P0 | P1 | P0 + P1 | Conservative P0 + P1 against 1,632 h |
| --- | --- | --- | --- | --- |
| Roadmap now (chest study W71 in P0, W48 removed) | 721.4 / 1,064.9 | 616.5 / 921.4 | 1,337.9 / 1,986.3 | 354.3 over |
| Plus P with design B (belief study added), W47 unchanged | 755.3 / 1,114.8 | 616.5 / 921.4 | 1,371.8 / 2,036.2 | 404.2 over |
| Plus P with design B, W47's whole allowance (27 / 43) absorbed | 755.3 / 1,114.8 | 589.5 / 878.4 | 1,344.8 / 1,993.2 | 361.2 over |

- The roadmap's P0 already includes the chest study, so only the belief study (33.9 and 49.9 h) is added; adding all 57
  option P runs would count the chest study twice.
- The last row is the most that could be removed, and it removes too much: W47 also holds institutional and attribute
  work. The true figure lies between the last two rows. So P adds roughly **6.9 to 49.9 conservative hours** to the
  overcommitment.
- P0 alone still fits: 1,114.8 h against 1,632 h, and under the roadmap's 1,306 h warning line.
- These include W49. Dropping W49 lowers P1 by 25.4 h and 37.4 h.
- April: conservative P0 would be 208.8 + 49.9 = 258.7 h against 288 h plannable. The chest study in May (39.0 h) fits the
  297.6 h of May room, but takes it from P1.
- **Lane-days.** The roadmap's P0 is 228 to 323 lane-days, against 242 for two lanes and 363 for three. That already
  includes the chest, risk and belief-growth work, so nothing more moves into P0.

**[Dated note 2026-12-26, after the owner's decision: the current figures are P0 755.3 / 1,114.8 h, P0 + P1 2,023.0 h conservative (391.0 h over), and P0 242 to 355 lane-days.]**

## 6. Risks

1. **Dates.** M1 is needed by March 1, the release candidate by March 31, M12 by April 15, chests by May 1. With one
   simulator lane, May 1 is at risk.
   **[Dated note 2026-12-26, after the owner's decision: the one-lane condition in risk 1 is superseded; on three lanes P ends by March 29 in the parallel plan's high case.]**
2. **Throughput.** Spec estimates per tick, unmeasured: beliefs 5 to 15 percent, inventory 2 to 5, chests 3 to 8. A rough
   prototype of the belief records suggests about 45 percent of a scripted game tick before optimisation (loaded machine).
   Higher costs raise every run-hour figure above.
3. **Weak studies.** 5 to 8 seeds detect only large effects. A null result will be inconclusive.
4. **Belief study limits.** B2 and B3 get no retrained test, the time-dependent prior gets no experiment, and the new
   scripted rule may not fit in M2. See the belief briefing.
5. **Chests may go unused.** A retrained policy may never use them, especially without scarcity. The optional arm is the
   check. A feature that is built but not used in an experiment is recorded as "built, not evaluated".
6. **Larger input.** 50 to about 80 numbers. A v1 champion cannot use the new inputs, and cross-version comparisons must be
   labelled.
7. **Chest count confound.** Arms C1 to C3 change the number of chests as well as their source. Total food and medicine
   supply must be held equal to v1.

## 7. What you still need to decide

For P itself:

**[Dated note 2026-12-26, after the owner's decision: items 1, 2 and 5 are decided or replaced (see below). Items 3 and 4 and the open B-25 to B-32 remain, with revised recommendations on the decisions page. Item 6 is done in BELIEF_STUDY_DESIGN_B.md.]**

1. Commit to P (26 to 37 lane-days), P plus Q (needs a second lane), or the minimum only.
2. The belief items in the belief briefing, including design A (30 runs) or design B (32 runs, recommended).
3. **B-27, a dead tribute's carried chest.** (Superseded 2026-12-26: the owner decided that the death-drop flag is preserved and no mechanic bypasses it, so option (b) is not adopted; see SIMULATOR_V2_DECISIONS.md.) Affects M5a. Recommended at the time: (b) always dropped. It creates a small reason to
   kill even with death drops off, which must be reported.
4. **B-29, is the number of chests controlled.** Affects the chest study. Recommended: (a) fixed and reported per arm,
   sponsor containers counted.
5. Whether P's studies replace W48 and part of W47, or are added to them.
6. If design B: rewording of RQ-120's candidate design, H-145 and H-146.

Open but **not** blocking P: B-25 (abandonment, M5b), B-26 and B-28 (permissions, M5c), B-30 and B-32 (joint victory, M9b,
M10), B-31 (rule change costs, M9b). B-30 to B-32 can wait; B-25, B-26 and B-28 matter if you choose Q.

## Status after the owner's decision of 2026-12-26

The analysis above is kept as written. This section says what changed.

| Item | Decision or current position |
| --- | --- |
| Scope | P is the committed minimum. Q is the preferred expanded target. R is a stretch with its objectives kept |
| Lanes | Several in parallel to June 14: three on the simulator, about five implementation lanes in all |
| P effort | 34 to 59 lane-days at three lanes, plus 3 to 5 for contracts (base 26 to 37) |
| Q effort | 8 to 13 lane-days more, if Q is M5b plus M5c. Whether Q also includes alliances, locks, victory rules, fire and smoke is open for the owner; the recommendation is to add them one at a time |
| R effort | 23 to 51 lane-days beyond Q for M10, M6 and M7, outside every total |
| Belief study | Design B, with amendments: [BELIEF_STUDY_DESIGN_B.md](BELIEF_STUDY_DESIGN_B.md). 32 runs, 33.9 / 49.9 h, P0 |
| Machine hours | P0 755.3 / 1,114.8 h; P1 607.6 / 908.2 h; P0 + P1 conservative 391.0 h over 1,632 h |
| Unchanged | Experiments run one at a time. More lanes add no machine hours |

The arithmetic is in [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md) section 13.
