# Roadmap to June 14, 2027

Status: PROPOSAL for the owner's review. Written 2026-12-26; day 1 of 170 is 2026-12-27. Nothing here is frozen, authorised or
launched, and no experiment was run to write it. It answers items 2, 18, 19 and 21 of the owner's mandate
([RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md), 2026-12-26). It sits on top of the completion matrix
([matrix_A_to_E.md](matrix/matrix_A_to_E.md), [matrix_F_to_I_and_sim.md](matrix/matrix_F_to_I_and_sim.md)), the
evidence audit ([rq_evidence_audit.md](matrix/rq_evidence_audit.md)), the 6G design
([EXP6G_MECHANISM_DESIGN.md](EXP6G_MECHANISM_DESIGN.md)), the simulator specification
([SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md)) and the capacity figures of
[COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) section 7. The older drafts
[PROGRAM_ROADMAP_2027.md](PROGRAM_ROADMAP_2027.md) and [ENGINEERING_PLAN_2027.md](ENGINEERING_PLAN_2027.md) were used as
input and checked, not trusted (section 10).

## Status at writing

Main is at 374a164 (this roadmap's first reconciliation) and already holds: the per-update diagnostics behind `RLConfig.instrument`
(d691004), the 210 s cooldown and macOS thermal gate in the orchestrator (77898c4), and the orthogonal-initialiser fix
(07ac5d8), and the registry reconciliation (678f4c7). 6F stage 2 is complete and accepted, with F-084a and F-084b
recorded (RESEARCH_DECISIONS.md, 2026-12-26, item 1); its deferred fresh-seed S128g against S128 replication is
registered as EXP-6F-S2-REP and is W35 here. Nothing in this roadmap has been launched.

Reconciled 2026-12-26 (night) with the owner's decisions, the coursework audit, the PyTorch plan and the 6G design: and again the same day with the late-night
decisions and the approvals after them (minimum viable chest, risk attitude, usability audit): the headline table
below carries the recomputed totals; the base figures of section 4 are kept and section 12 shows each change and its arithmetic.

## 0. The answer in one table

| Quantity | Expected basis | Conservative basis |
| --- | --- | --- |
| Machine capacity, 170 days | 2,720 h (16 h a day) | 2,040 h (12 h a day) |
| Plannable after a 20 percent reserve (applied once, capacity side) | 2,176 h | 1,632 h |
| P0 (must for June 14): 36 work packages (section 13; was 35) | 755.3 h (was 721.4) | 1,114.8 h (was 1,064.9) |
| P1 (should): 24 work packages, including 3 conditional (W49, W66, W69; was 2) | 607.6 h (was 616.5; now 623.2, 14.7) | 908.2 h (was 921.4; now 926.3, 14.7) |
| P2 (if capacity): 11 work packages | 408.0 h | 594.1 h |
| All three tiers | 1,770.9 h (was 1,745.9) | 2,617.1 h (was 2,580.4) |
| P0 + P1 against plannable capacity | 1,362.9 of 2,176 h (fits, 813.1 h spare; was 838.1) | 2,023.0 of 1,632 h (391.0 h over; was 354.3) |
| P0 + P1 + P2 against plannable capacity | 1,770.9 of 2,176 h (fits, 405.1 h spare; was 430.1) | 2,617.1 of 1,632 h (985.1 h over; was 948.4) |
| Engineering lane-days, P0 / P0+P1 / all | 242 to 355 / 366.5 to 540.5 / 431.5 to 637.5 (was 228 to 323 / 350.5 to 502.5 / 415.5 to 599.5) | same (not machine-dependent) |

**Superseded 2026-12-28 by section 14.7** (the table is kept as the record). With the measured 6G diagnostic overhead:
P0 786.6 / 1,152.3 h, P1 623.2 / 926.3 h, P2 424.2 / 615.6 h, all tiers 1,834.0 / 2,694.2 h; plannable from December 28 is
2,163.2 / 1,622.4 h; P0 + P1 is 1,409.8 h (753.4 spare) and 2,078.6 h (456.2 over). The conservative P1 that does not fit
once the calendar is respected is 590.6 h.

Before any 2026-12-26 reconciliation the table read P0 647.1 / 955.0 h, P1 622.3 / 930.2, P2 406.9 / 592.5, P0 + P1 conservative
253 h over; after the first one P0 694.9 / 1,025.9, P1 635.5 / 949.4, 343.3 h over. The approved minimum viable chest adds 11.0 h
conservative to that overrun (12.8). Package counts are those of W01 to W69 and W71 by tier (W62 counted in P0 and P1; W48 folded
into W71; W70 is a proposal and not counted). The belief study and the rest of simulator option P await the owner and are not in any
total (12.4).

**Updated 2026-12-26 late (section 13).** The table above now carries belief design B in P0, the 8-run W49 screen in P1 and the parallel-lane lane-days. The "was" values are those of section 12. The statements in the paragraph above that the belief study awaits the owner and that P is not in any total are superseded.

In plain terms (section 12.8 has the current arithmetic). Machine hours are not the binding constraint for P0: P0 uses 52 percent of gross conservative
capacity (1,065 of 2,040 h). Engineering and independent-review effort is the binding constraint for P1. At the
conservative capacity about 354 h of P1 does not fit by simple arithmetic, and about 489 h does not fit once the
calendar is respected (no launches after May 31, no room in February or March); the packages affected are listed by id in
section 6. At expected capacity everything fits. Three owner decisions (autodiff route, the rebase of the two-policy branch, approval of the two 6G code options)
sit at the head of the critical path and are needed by January 10 (day 15; section 7).

*(2026-12-26 late: P0 is now 55 percent of gross conservative capacity (1,115 of 2,040 h). The conservative overrun is 391 h, and 525 h does not fit once the calendar is respected; section 13.)*

## 1. Purpose, scope and the finite catalogue

**Purpose.** Show, with estimates and dependencies, what can be completed by June 14, 2027 on one MacBook M1, in what
order, at what cost in machine hours and in engineering effort, and what does not fit. After June 14 the owner reviews
and writes; this roadmap therefore ends in an owner review pack, not a paper.

**Scope rules carried from the mandate.**
- Item 18: estimates, dependencies, critical path, an honest feasibility statement, no silent scope removal, a finite
  catalogue. Anything that does not fit is named by id as at risk or as a post-June 14 extension, with its reason.
- Item 2: no machine-hour cap; plan against capacity; experiments run one at a time with the 210 s cooldown;
  escalate when the deadline is threatened.
- Item 4 and the 2026-12-25 entry: S64 stays the working configuration; the 1e-4 floor is a candidate, not a default;
  no default in `config.py` changes under this roadmap (planning gate).
- Item 7: the current simulator is the frozen benchmark `hg-env-1.0`; v2 work is versioned extensions that default off.

**The catalogue (finite, by id; rows are not copied here).**

| Part | Size | Where the rows are |
| --- | --- | --- |
| Concepts, campaigns A to E | 123 rows (A 16, B 22, C 31, D 25, E 29) | `matrix_A_to_E.md`, ids A01 to E29 |
| Concepts, campaigns F to I and simulator, populations, institutions | 120 rows (F 27, G 18, H 18, I 12, S 45) | `matrix_F_to_I_and_sim.md`, ids MX-F01 to MX-S45 |
| Registered questions | 89: 63 resolve before June 14, 20 deferred, 2 retired, 4 closed | `rq_evidence_audit.md` sections 1 and 3 |
| Objectives that resolve the 63 questions | O-01 to O-27 | `rq_evidence_audit.md` section 3.1 |
| Unregistered extensions after June 14 | 18 lines (RQ-NEW-A to L and six others) | `rq_evidence_audit.md` section 3.3 |

Every concept row and every objective is assigned to one work package (WP, section 4) or to the post-June 14 list
(section 9). Column "Covers" in section 4 is the assignment. A concept that appears in the matrix as "done" (for
example B19, B20, C01, C13, D01, D02, E01, E08, E12) needs no work package.

**Not planned here.** The paper-level writing, the literature review beyond what a registered design needs, and any
paid or external compute.

## 2. Work packages and the dependency graph

Three kinds of package: **E** engineering (human or agent lane-days, no machine hours worth counting), **W** experiments
and evaluations (machine hours), and **S19-n** the owner's fourteen deliverables (section 3). Engineering packages are defined in
section 5; experiment packages in section 4. In the graph an arrow reads "must finish before the target can start".
Dashed arrows are soft: the target can start with less power or meaning.

```mermaid
flowchart LR
  subgraph OWN[Owner decisions]
    OD1[OD-1 autodiff route]
    OD2[OD-2 rebase dev-0.13.0]
    OD3[OD-3 6G code options]
    OD4[OD-4 simulator scope and questions]
    OD5[OD-5 section 22.4 text, coursework assessment]
  end
  subgraph ENG[Engineering]
    E01[E01 release A, estimators]
    E02[E02 6G options]
    E04[E04 curriculum options]
    E07[E07 autodiff substrate]
    E08[E08 architecture interfaces, recurrent, attention]
    E09[E09 two-policy games, rebase]
    E10[E10 generalisation panel]
    E11[E11 recorder and descriptors]
    W05[W05 champion interpretability]
    E12[E12 simulator v2: M0 M1 M2 M8 M12]
  end
  subgraph EXP[Experiments]
    W08[W08 S64 reference]
    W13[W13 6G screening]
    W14[W14 6G stage 3]
    W01[W01 stagnation metric S1]
    W09[W09 stage 3 ablation]
    W11[W11 stage 5]
    W12[W12 stage 7]
    W10[W10 settings screen]
    W31[W31 stage 10 confirmation]
    W03[W03 payoff matrix]
    W04[W04 generalisation grid]
    W26[W26 architecture core]
    W27[W27 attributes]
    W28[W28 flagship, tiers]
    W29[W29 copy counts 7A]
    W49[W49 pool and arch x env grid]
    W50[W50 recipe under v2]
  end
  SYN[S19-12 to S19-14 synthesis and owner review pack]
  OD3 --> E02 --> W13 --> W14
  OD3 --> E04
  E01 --> W08
  E04 --> W09
  W08 --> W09
  W08 --> W10
  W01 --> W11
  W01 --> W12
  W08 --> W11
  W08 --> W12
  W13 --> W14
  W09 --> W31
  W11 --> W31
  W12 --> W31
  W14 --> W31
  OD2 --> E09 --> W03
  E09 --> W29
  E10 --> W04
  E09 --> E10
  OD1 --> E07 --> E08 --> W26
  E11 --> W26
  E11 --> W05
  W05 --> W26
  E04 --> W11
  E04 --> W12
  OD4 --> E12
  E12 --> W27
  E12 --> W28
  W09 --> W28
  W11 --> W28
  W12 --> W28
  W14 --> W28
  W26 --> W49
  W03 --> W49
  E12 --> W49
  E12 --> W50
  W31 -.-> W50
  W28 --> SYN
  W04 --> SYN
  W03 --> SYN
  W26 --> SYN
  W49 --> SYN
  W50 --> SYN
  OD5 --> SYN
```

**Other dependencies, kept out of the figure for legibility.** W02 (evolution audit) gates W25. W03 needs the
heterogeneous-slot game from E09. W05 (champion interpretability) needs the read-only hook from E11. W06 (the imitation
screening harness) gates W21, W22, W23, W24 and W42 (the RL arms are chosen from the screens). W08 is the reference
for W09, W10, W11, W12, W18, W19 (as the schedule arm), W20, W22, W37 and W51; it is charged once. W14 supplies the S64
and S128 references that W36 reuses (W35 runs both of its arms on a new seed block). W01 passing is a gate for W11 and W12; if the redesigned stagnation metric
fails its selectivity conditions, that is the answer to RQ-084, W11 and W12 do not run as designed, and their 42 h
expected (62 h conservative) return to the pool (this is not a slip).

**Critical path, in one line.** Owner decisions (by January 10) -> E02 and E04 code -> W08 reference and W13 6G
screening -> W14 and W09, W11, W12 -> recipe freeze (target April 20) -> W28
flagship tier training and evaluation (needs E12 through M12) -> analysis freeze June 8 -> owner review pack June 14.
W31, the independent confirmation of the adopted recipe, is P1 and runs beside W28; the flagship recipe is frozen on W09,
W11, W12 and W14, not on W31. If W31 does not confirm the recipe, W28 is rerun on the earlier recipe (67.6 to 99.6 h, drawn
from the reserve); that is a named risk of S19-5.

*(2026-12-28: W13 is now 86.4 to 122.3 h and W14 56.5 to 77.7 h; section 14.7.)*

Durations on that path, with their basis: E02 and E04 together 11 to 16 lane-days (section 5); W13 68.1 to 99.7 h
(4 to 8 calendar days at 12 to 16 h a day, because runs are sequential); W14 43.5 to 62.8 h (3 to 5 days); W09, W11, W12
together 59 to 87 h; W28 67.6 to 99.6 h. Float: W28 is planned to start April 21. With the
machine dedicated to it, 99.6 h conservative plus a 20 percent rerun allowance is 120 h, about 10 days at 12 h a day,
so its latest start that still finishes before the last launch date (May 31) is about May 20. That is roughly four
weeks of float, and it holds only if W28 pre-empts P1 work in the queue. Every day an owner decision is late comes off
this float day for day.

**Second path, nearly as long.** OD-1 -> E07 substrate (5 to 8 lane-days for the PyTorch route) -> E08 (22 to 30
lane-days) -> W26 (74 to 109 h) -> W49. Needed ready by about March 10; W26 must finish by April 15 for W49 to run before the May 15 design cutoff, so the float is about 5 weeks. The simulator path
OD-4 -> E12 (12 to 18 lane-days for M0, M1, M2, M8, M12) is shorter but carries W27 (needs M1 by March 1) and W28 (needs
M12 by April 15).

*(2026-12-26 late: E12's committed part is now 34 to 59 lane-days plus 3 to 5 for contracts, on three concurrent lanes, not 12 to 18. W49 is now an 8-run screen that launches by May 31; section 13.)*

## 3. The owner's June 14 deliverables and the monthly milestones

The owner's section 19 text ("By June 14, I want the following available for my personal review") is quoted verbatim
below and numbered as the owner numbered it. Labels S19-1 to S19-14 refer to these items. The matching text is also in
[RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md) under item 19 of the 2026-12-26 entry.

| Item | Owner's text (verbatim) | Work packages | Tier |
| --- | --- | --- | --- |
| S19-1 | A complete research question registry with the disposition of every planned question. | W01 (registry disposition column, with the audit) | P0 |
| S19-2 | A concept-by-concept implementation and scientific evidence matrix. | W01 (matrix merge into `COMPLETION_MATRIX.md`, status re-checks such as C09) | P0 |
| S19-3 | Independently reviewed implementations of the planned capabilities. | E01 to E12 and E14 (independent review of every code package); W30 (goldens) | P0, P1 |
| S19-4 | Reproducible experimental results and documented analysis procedures. | every W package through E14 (manifest, frozen analysis, results page); W08, W30 (reproduction rerun of one run per campaign) | P0, P1 |
| S19-5 | Confirmation or replication of the most consequential findings. | W14, W15, W31, W35, W36, W38, W39, W50 | P0, P1 |
| S19-6 | Transparent documentation of negative and inconclusive findings. | W01, W02, W25 and every W package (results pages record null and inconclusive outcomes; E16) | P0 |
| S19-7 | Mechanistic analyses where the evidence supports them. | W13, W14, W33, W34 (6G diagnostics), W05, W45, W09 (reset mechanism) | P0, P1 |
| S19-8 | A stable, versioned simulator and research infrastructure. | E01, E09, E10, E12, W27, W28 (benchmark tiers), W47, W48, W60 | P0, P1, P2 |
| S19-9 | Longitudinal computational performance measurements. | W30 (benchmark history, bench-1 baseline in January, then monthly), E01 | P0 |
| S19-10 | Organized data, checkpoints, and experimental provenance. | E01, E14, W08 (provenance and hashes in every manifest); E16 (data and checkpoint organisation) | P0 |
| S19-11 | Reproducible visualizations and tables. | E16 (tables and figures regenerated from run folders by script); every W results page | P0 |
| S19-12 | A consolidated scientific synthesis of the research program. | E16, from all P0 results (June 1 to 14) | P0 |
| S19-13 | An explicit record of remaining limitations, unresolved questions, and genuinely deferred investigations. | E16 and section 9 of this page; the completion matrix dispositions (W01) | P0 |
| S19-14 | A prioritized list of candidate manuscripts and their supporting evidence. | E16 (candidate manuscripts from W09 to W14, W31; supporting evidence tables); the owner leads writing after June 14 | P0 |

Notes on the mapping. The owner's list names no flagship agent, although mandate item 16 does; W28 is kept in P0 because
item 16 asks for it and because it exercises S19-8 (a stable, versioned simulator with benchmark tiers) and S19-5
(a consequential finding carried to a flagship). If the owner reads S19 as exhaustive, W28 (67.6 h expected, 99.6 h
conservative) can move to P1 without changing any other package. Items S19-3, S19-4 and S19-10 to S19-14 are met mostly by engineering
and write-up effort (E14, E16), not machine hours. The campaign letters are not deliverables; they are the work that
feeds items 4, 5 and 7.

Rules used throughout. A milestone's exit criteria are checked by the lead against recorded artefacts, not against
intent. "Data freeze" means no new run is launched; reruns of failed or thermally interrupted runs of frozen designs
continue until the last launch date.

### Month 1: January (December 27 to January 31, 36 days)

Theme: decisions, the substrate, the reference arm, the first screens. The machine is under-used this month because
engineering gates most experiments; that is by design and is why the cheap analysis packages go first.

- Entry: this roadmap reviewed; OD-1 to OD-5 answered (target January 10).
- Work: E01, E02, E03, E09 start; E07 starts when OD-1 is answered; W01, W02, W06 (January part), W07, W08, W13, W15, W16, W17,
  W19, W21, W30. Matrix files merged into `COMPLETION_MATRIX.md`.
- Machine load: 148.8 h expected, 218.2 h conservative, of 576 and 432 h of capacity (26 and 51 percent).
- Exit: reference arm W08 done and its determinism check against 6F passed; 6G screening W13 analysed or running with
  its behaviour gate green; the stagnation metric redesign (W01) reports pass or fail; evolution audit (W02) reported;
  rebase of `dev-0.13.0` merged; instrumentation estimators and release A merged; no open P0 design without an
  independent reviewer assigned. Deliverables moved: S19-1, S19-2 (merged pages), S19-6 (first negative results), S19-9 (baseline), S19-7 (6G screening).

### Month 2: February (28 days)

Theme: curriculum and validation core, evaluation of existing champions.

- Entry: January exit met, or the slip is recorded (section 8).
- Work: W03, W04, W05, W06 (February part, after E03, E05 and E06 are merged by February 15), W09, W10, W11, W14, W18,
  W25; E04, E08 progress; E12 M0 and M1; 6G stage 3
  designed and frozen after the stage 1 and 2 analysis (conditional on a promoted arm).
- Machine load: 192.0 h expected, 285.5 h conservative, of 448 and 336 h (43 and 85 percent). February is the tightest
  month on the conservative basis, followed by March.
- Exit: payoff matrix and generalisation grid first pass reported; stage 3 (W09) analysed; the 6G promotion decision
  made by the frozen rule; settings screen W10 analysed; the 6F-style statistical review passed for every design due
  in March. Deliverables moved: S19-4, S19-5 (6G stage 3), S19-6, S19-7.

### Month 3: March (31 days)

Theme: screens across the campaigns, the first v2 release, the architecture core.

- Entry: February exit met; substrate (E07) and observation interfaces (E08) merged by about March 10.
- Work: W12, W20, W22, W23, W26, W27, W29; E12 M2, M8, M12 development; first v2 release candidate tagged by March
  31 (M0, M1, M2, M8, M12 merged, goldens identical with all flags off, measured throughput cost recorded).
- Machine load: 206.9 h expected, 304.9 h conservative, of 496 and 372 h (42 and 82 percent). 18 percent is left against a
  reserve target of 20 percent, so no P1 package starts in February or March.
- Exit: stage 7 and reward block analysed; width by depth and the architecture core reported; attribute retraining
  reported; recipe candidate named for stage 10. Deliverables moved: S19-3, S19-4, S19-8 (first v2 release), S19-9.

### Month 4: April (30 days)

Theme: confirmation, recipe freeze, flagship training starts, P1 begins.

- Work: W24, W28 (starts April 21 after the recipe freeze), W31, W35 (EXP-6F-S2-REP), W36, W33, W34, W37, W40; E12 M4, M5, M9, M11
  begin (P1).
- Machine load, P0 only: 99.4 h expected, 146.4 h conservative, of 480 and 360 h (21 and 41 percent). The remaining
  room goes to P1 in the order of section 6.
- Exit: recipe frozen (target April 20) on the results of W09, W11, W12 and W14, with W31 under way; flagship tier configurations frozen with hashes; 6G stage 3
  analysed. Deliverables moved: S19-5 (stage 10, 6G confirmation), S19-8 (tier configurations).

*(2026-12-26 late: M9 and M11 are now committed (P0), and the simulator order follows the three-lane waves of section 13.3.)*

### Month 5: May (31 days)

Theme: flagship completion, P1 breadth, last design cutoff.

- Work: W28 finishes by May 20; P1 packages by section 6 order; designs finalised by May 15, last launch May 31.
- Machine load: all P0 is done; the month holds P1 (up to 372 h conservative less a 20 percent reserve = 298 h).
- Exit: every P0 package analysed; every P1 package either launched by May 15 or moved to section 9 with its reason.
  Deliverables moved: S19-3 to S19-5, S19-7, S19-8, S19-10.

### Month 6: June 1 to June 14 (14 days)

Theme: close-out. No new design. Reruns of interrupted frozen runs only until June 5.

- Data freeze June 5; analysis freeze June 8; results pages, cross-checks, docs pages, README and CHANGELOG, owner
  review pack June 9 to June 14.
- Machine load: reruns and reproduction checks only, at most 168 h conservative capacity (224 h expected), planned load under 40 h.
- Exit (June 14): items S19-1 to S19-14 each with a status; every concept id with a final disposition; every
  deferred item in section 9 with its reason; the reproduction check (a seeded determinism rerun of one run per
  campaign) green.

## 4. De-duplicated compute budget

### 4.1 Unit costs and how they were chosen

- **Planning unit.** One cold PPO run on the lesson schedule at 64 games per update (S64) is 1.0 h expected and 1.5 h
  conservative, plus the 210 s (0.058 h) cooldown, so 1.06 h and 1.56 h per run. Basis: 6F orchestrator-ledger median
  0.85 h, range 0.49 to 1.19, n = 8 (S64); S128 median 1.35 h (0.59 to 2.54, n = 8); constant-rate C64 1.87 h and C128
  3.57 h. The unit is rounded up from the median to allow for new arms that cost more than the measured ones.
- **Where a design supplies its own figures** (6G: W13, W14, W33, W34) those figures are used as written, including
  setup and tournament overhead (wall clock 68.1 h expected, 99.7 h conservative for 45 runs). 6G uses S64 0.85 h
  expected and 1.2 h conservative, below the unit; the difference is under 10 percent of those packages.
- **Games-only work** assumes about 10 games a second (not re-measured) and carries a 1.5 to 1.7 times conservative
  factor.
- **Unmeasured cost factors.** Recurrent and attention networks (W26, W44, W58), DQN (W43), Muon (W40), the flagship's
  larger observation (W28) and the v2 retraining arms assume a multiple of the unit stated in the source rows. Those
  assumptions are 22 percent of P0 hours (142 of 647 expected; 209 of 955 conservative: W26 and W28). A measured cost
  from the first completed run replaces the assumption (section 8, trigger T2).
- **Reserve.** 20 percent of gross capacity is held back for reruns, thermal holds (not counted inside the cooldown),
  sleeps and the owner's own use of the machine, which is 408 h at conservative capacity and 544 h at expected
  capacity. Stated as a rule: planned load, summed over tiers in order, must stay at or under 80 percent of capacity.
  The 40 h confirmation-and-replication reserve of the 2026-12-25 entry is inside this reserve and inside P1 (W31, W35,
  W36, W38), not in addition to it (decision 15: the reserve is dynamic).
- **Tier meaning.** P0: required for June 14; without it one of the owner's items S19-1 to S19-14 (section 3) is missing. P1: should be done; the
  matching item exists without it but is weaker. P2: only if capacity remains. Tier assignment is a proposal.

### 4.2 The work packages

*(2026-12-28: the 6G rows, W13, W14, W33, W34 and W52, have new hours in section 14.7.)*

Costs are in elapsed machine hours with cooldown included, "runs" counts training runs (a run is one configuration and
one seed) and is blank for games-only or analysis work. Totals follow the table.

| WP | Work package | Covers | Runs | Expected h | Conservative h | Tier | Depends on |
|---|---|---|---|---|---|---|---|
| W01 | Retrospective package (stagnation metric, progression, variance components, H-083 replay, legacy recounts, parity table) | O-02 to O-05, D24, D25, E14, B11, F01 | games or analysis | 3.0 | 5.0 | P0 | none |
| W02 | Evolution implementation audit | O-01 | games or analysis | 0.7 | 1.0 | P0 | none |
| W03 | Fresh-bank replay, payoff matrix, retention panel | O-06, O-07, O-25, E17, MX-S31, S32 | games or analysis | 6.4 | 9.6 | P0 | E09 two-policy games |
| W04 | Generalisation and noise panel on existing champions | O-08, MX-S44, MX-S13 | games or analysis | 6.0 | 10.0 | P0 | E10 (after E09) |
| W05 | Champion interpretability and compression, core set | MX-G01-03, G09, G11, G18, F27, H03-H05, B12, B13 | games or analysis | 12.0 | 18.0 | P0 | E11 |
| W06 | Imitation-task screening harness; January part 6 h expected, 9 h conservative (initialiser and activation screens on existing code), February part 30 h, 45 h (optimisers, regularisers, objectives, normalisers, scalers) | A01-A09, B01-B10, C02-C11, C14-C24, C29-C31, D03-D04 | games or analysis | 36.0 | 54.0 | P0 | January part none; February part E03, E05, E06 by Feb 15 |
| W07 | Stronger imitation baselines | O-09 | games or analysis | 1.5 | 2.5 | P0 | none |
| W08 | Shared S64 reference arm, 8 fresh seeds (47 to 54), charged once | reference for W09 to W16, W20, W22, W25 | 8 | 8.5 | 12.5 | P0 | E01 |
| W09 | Stage 3: global-decay and Adam-state-reset arms (2 x 8) | O-21, E05, E06, A12, RQ-089 | 16 | 17.0 | 25.0 | P0 | W08, E04 |
| W10 | Settings screen: entropy x initial rate (8 new cells x 4 seeds) and 2 decay constants x 4 seeds | O-15, E03, E04, B15, D11 | 40 | 42.4 | 62.4 | P0 | W08 |
| W11 | Stage 5: adaptive patience and remediation on hunt 1 passive (2 arms x 8) | O-20, E13, E15, E21 | 16 | 17.0 | 25.0 | P0 | W01 (S1 passes), W08, E04 |
| W12 | Stage 7: recovery schedules incl. the 1e-4 floor (6 arms x 4 seeds) | O-24, E02, E18-E20 | 24 | 25.4 | 37.4 | P0 | W01, W08, E04 |
| W13 | 6G screening, stages 1 and 2 (45 runs, wall clock) | O-23, E10, E11, E24-E28, RQ-078, RQ-082 | 45 | 68.1 | 99.7 | P0 | E02 (owner approval of two code options) |
| W14 | 6G stage 3: fresh-seed confirmation of one promoted arm (36 runs) | O-23, RQ-078 | 36 | 43.5 | 62.8 | P0 | W13 |
| W15 | Teacher-anchored and gentler PPO fine-tuning (also covers B05, B18 anchors) | O-10, B05, B18 | 8 | 4.5 | 8.0 | P0 | E01 |
| W16 | Method-by-start matrix, 5 seeds | O-11 | games or analysis | 11.0 | 16.0 | P0 | none |
| W17 | Cold REINFORCE at 64 and 128 games | O-12 | 10 | 4.0 | 5.0 | P0 | none |
| W18 | Horizon, GAE and discount at S64 (also covers the D08 lambda sweep) | O-14, D08, D10 | 12 | 12.7 | 18.7 | P0 | W08 |
| W19 | Lessons against straight-to-field at equal samples | O-16 | 10 | 10.0 | 15.0 | P0 | W08 |
| W20 | Reward block: default, sparse, potential approach, kill 0 against 2 | O-17 | 18 | 19.1 | 28.1 | P0 | E01, E11 |
| W21 | Initialiser reference-arm package, de-duplicated (C02-C08 share arms) | O-18 (init half), C02-C11 | games or analysis | 27.5 | 37.5 | P0 | W06 (January part) |
| W22 | Width by depth by 4 sizes x 5 seeds, plus a rate pilot | O-18, C25, RQ-004 | 28 | 29.7 | 43.7 | P0 | E06 |
| W23 | Optimiser arms: SGD with momentum and AdamW (pilot 9 + final 8 runs each) | A01, A02, A04, A13, B03 | 34 | 36.0 | 53.0 | P0 | W06, E03 |
| W24 | Regularisation arms: L2, dropout, observation noise (5 seeds x 2 strengths) | B02, B06, B09, B21, B22 | 30 | 31.8 | 46.8 | P0 | E05 |
| W25 | Evolution rerun after the audit (GA, NEAT, cold and warm) | O-19, D21, D22 | games or analysis | 5.0 | 9.0 | P0 | W02 |
| W26 | Architecture core: stacking, GRU, one entity-attention block | F02, F13, F16-F18, F20, F24, F25, MX-F27 gate | 36 | 74.0 | 109.0 | P0 | E07, E08, E11, W05 |
| W27 | Attribute retraining (strength, intelligence, size; 4 cells x 3 seeds) | S03-S05, S09, S10, S11 | 12 | 12.7 | 18.7 | P0 | E12 (M0, M1) |
| W28 | Flagship agent: 5 tiers x 8 seeds at 1.5x assumed cell cost, plus tier evaluation games | item 16, MX-S45 | 40 | 67.6 | 99.6 | P0 | E12 (M0, M1, M2, M8, M12), W08, recipe freeze on W09, W11, W12, W14 |
| W29 | Copy-count pilot 7A (equal episodes, equal wall clock) | O-26, S28, RQ-061, RQ-062 | 8 | 10.0 | 15.0 | P0 | E09 |
| W30 | Benchmark history, overhead and thermal baselines, goldens | engineering gate, A14-A16, H14, S01, S38, S39 | games or analysis | 4.0 | 7.0 | P0 | E01 |
| W31 | Stage 10: independent confirmation of the adopted recipe (12 seeds x 2) | stage 10 | 24 | 25.4 | 37.4 | P1 | W09, W11, W12, W14 |
| W32 | Owner factorial: patience x recovery (3 new cells x 8) | stage 9 | 24 | 25.4 | 37.4 | P1 | W11, W12 |
| W33 | 6G conditional target-KL arm and four extra references | O-23 | 12 | 17.5 | 25.8 | P1 | W13 |
| W34 | 6G minibatch-size arm and 32-game dose arm | E09, E25 (2b), E24 | 16 | 13.5 | 20.0 | P1 | W13 |
| W35 | EXP-6F-S2-REP: fresh-seed replication of S128g against S128, 8 seeds per arm, both arms new (16 runs at the ledger medians 1.33 h and 1.35 h, plus cooldown; conservative at 1.5 times) | O-22a, RQ-057 | 16 | 22.4 | 33.1 | P1 | new seed block (OD-8), run after W14 |
| W36 | Schedule against constant rate at S64, 12 seeds | O-22b, RQ-077 | 12 | 24.0 | 35.0 | P1 | W14 |
| W37 | Batch ladder 16, 32, 64 | O-13, RQ-048 | 8 | 8.0 | 10.0 | P1 | W08 |
| W38 | Recipe replication at 8 fresh seeds, team tournaments (if replay interval excludes 0.25) | O-27 | 8 | 8.6 | 12.6 | P1 | W03 |
| W39 | Rotate-on against rotate-off pair (only if the H-083 replay is ambiguous) | O-04 | 8 | 3.0 | 12.5 | P1 | W01 |
| W40 | Optimiser arms: signSGD, Muon, clip sweep, Adam betas | A05, A06, A08-A11 | games or analysis | 67.4 | 100.4 | P1 | W23 |
| W41 | Regularisation arms: L1, activation and multiplicative noise, adaptive entropy, KL penalty | B01, B07, B08, B16, B17 | games or analysis | 74.2 | 109.2 | P1 | W24 |
| W42 | Activation, layer norm and residual RL arms | C14-C19, C22, C24 | games or analysis | 34.0 | 50.0 | P1 | W21 |
| W43 | Algorithm variants: REINFORCE variants, value, clip sweep, DQN, auxiliary loss | D05-D07, D09, D12, D14 | games or analysis | 67.0 | 98.4 | P1 | E13 |
| W44 | Architecture: engineered memory, CNN with minimap and strides | F03-F08 (F08 experiment is post), F23 | games or analysis | 48.0 | 71.0 | P1 | E08 |
| W45 | Interpretability, probes, mechanism, generative set, difficulty knob | G04-G08, G10, G12-G15, G16 (probe), G17 (probe and pretraining), I01, I02, I07-I12 | games or analysis | 32.5 | 50.0 | P1 | W05, W26 |
| W46 | Adaptation and efficiency: LoRA, PEFT, early exit, quantisation, GPU and distributed spikes | H01, H02, H07, H09, H13, H15-H17 | games or analysis | 21.0 | 32.0 | P1 | E07 |
| W47 | Attributes follow-ups, noise belief models, institutional baselines | S12-S15, S17, S18, S40, S41 | games or analysis | 27.0 | 43.0 | P1 | E12 (M2, M8, M9) |
| W48 | Inventory and chests | S19-S23 | games or analysis | 19.0 | 28.0 | P1 | E12 (M4, M5) |
| W49 | Reduced pool training and architecture-environment grid | S27, S43, RQ-064 reduced | 40 | 42.0 | 62.0 | P1 | W03, W26, E12 |
| W50 | Recipe replication under simulator v2 versions (8 seeds x 3) | item 7, S02 | 24 | 25.4 | 37.4 | P1 | E12, W31 (soft) |
| W51 | Growth and pruning at seeds (pruning of champions is in W05) | C26-C28, RQ-030 | 16 | 17.0 | 25.0 | P1 | W22 |
| W52 | 6G second promoted arm and stack; interactions stage | O-23, E29 | 24 | 56.4 | 83.0 | P2 | W14 |
| W53 | Lesson-specific optimisation, adaptive KL, adaptive batch, adaptive curricula (stages 6 and 8, E16) | E07, E16, E22, E23 | 32 | 34.0 | 50.0 | P2 | W09-W12 |
| W54 | Shampoo and further tuned-rate optimiser families | A07, A13 | games or analysis | 27.0 | 40.0 | P2 | W40 |
| W55 | Regularisation and augmentation remainder | B04, B10, B14 prototype | games or analysis | 17.0 | 25.0 | P2 | W41 |
| W56 | Interactions among init, activation, normalisation; muP | C12, C29 | games or analysis | 60.0 | 80.0 | P2 | W21, W42 |
| W57 | Further algorithms: replay, multi-task, contrastive, hybrid neuroevolution | D13, D15, D19, D23 | games or analysis | 44.0 | 65.0 | P2 | W43, W25 |
| W58 | Architecture remainder: RNN, LSTM, causal attention, oracle | F12, F14, F19, F26 | games or analysis | 67.0 | 98.0 | P2 | W26 |
| W59 | Scaling-law budget axis, QAT | H06, H08, H10, H11, H18 decision | games or analysis | 26.0 | 40.0 | P2 | W22 |
| W60 | Biomes, hazards, day-night, alliances | S24-S26, S34-S37 | games or analysis | 41.5 | 61.5 | P2 | E12 (M6, M7, M10) |
| W61 | Reduced league, exploitability pilot, reduced 7C | S29, S33, RQ-064, RQ-067 | games or analysis | 34.0 | 50.0 | P2 | W49 |

### 4.3 Totals, by tier

(Superseded by section 12.7 for the tier totals 647.1 / 955.0 and 622.3 / 930.2 below.)

| Tier | Packages | Runs | Expected h | Conservative h | Share of gross conservative capacity (2,040 h) | Share of gross expected capacity (2,720 h) |
| --- | --- | --- | --- | --- | --- | --- |
| P0 | 30 (W01 to W30) | 431 | 647.1 | 955.0 | 46.8 percent | 23.8 percent |
| P1 | 21 (W31 to W51) | 208 | 622.3 | 930.2 | 45.6 percent | 22.9 percent |
| P2 | 10 (W52 to W61) | 56 | 406.9 | 592.5 | 29.0 percent | 15.0 percent |
| All | 61 | 695 | 1,676.3 | 2,477.7 | 121.5 percent | 61.6 percent |

Section 12.7 supersedes these totals (P0 721.4 / 1,064.9, P1 616.5 / 921.4, P2 408.0 / 594.1); the table above is the pre-reconciliation base.

Some P1 and P2 entries are not counted as runs because their run counts are not fixed by a design (the matrix rows give
an hour figure, not a cell count); the run total is therefore a lower bound and the hours are the planning quantity.

### 4.4 De-duplication, where the savings came from

The earlier review that summed the matrix files to about 2,200 h did so row by row. The rows share arms, so they are
charged here once. The main cases, with the basis of each:

| Case | Row-by-row | Charged here | Basis |
| --- | --- | --- | --- |
| Initialisers C02 to C08 (seven rows) | 87.5 h | 27.5 h expected, 37.5 h conservative in W21 (the matrix subtotal is 30 h and 40 h including a 2.5 h imitation screen, which sits in W06) | one imitation screen, then RL only for Xavier against He plus two leading candidates; `matrix_A_to_E.md`, note after C11 |
| Entropy, initial rate, decay constant, Adam betas rows (B15, E03, E04, A11, D11) | about 111 h (24 + 38 + 24 + 25) | W10 42.4 h expected, 62.4 h conservative (rate and decay); betas in W40 | one factorial instead of four sweeps; entropy x rate at 4 seeds, 8 new cells beside the shared centre |
| Horizon and GAE (D08, D10, O-14) | 38 h and 6 to 19 h as two items | W18 12.7 h, 18.7 h | the same two factors; counted once |
| Tuned-rate comparison A13 | about 100 h for each optimiser family | W23 and W40: 17 runs per optimiser (9 pilot + 8 final), 18 h expected, 26.5 h conservative each | a 9-run rate pilot on the imitation-chosen range instead of a 5-seed pilot at 3 to 4 rates |
| Adam-state reset and promotion-reset ablation (A12, E05, E06, O-21) | 25 h + 25 h + 25 h | W09 17.0 h, 25.0 h | the same arms |
| Warm-start anchors (B05, B18, O-10) | 12.5 h + 12.5 h + 4.5 to 8 h | W15 4.5 h, 8 h | one family of anchored arms |
| S64 reference arm | one 8-seed arm per row, 8.5 h expected, 12.5 h conservative | W08 once (8.5, 12.5); W14 supplies the fresh-seed S64 reference for W36 | all comparisons on seeds 47 to 54 share one arm; confirmations on 55 to 66 share another |
| Stage 10 and O-22 | 11 to 17 h + 24 to 35 h + 25.4 to 37.4 h | W31, W35, W36 as separate packages; W35 (EXP-6F-S2-REP) is priced at 16 runs because both arms need fresh seeds (22.4 h expected, 33.1 h conservative against the audit's 11 to 17 h for one arm); W36's S64 comparator is shared with W14 | the S64 comparator is charged once; the S128 comparator is not shared, because the registered replication needs its own seeds. If its prospective criteria allow reusing W14's S128 arm, about 11 h expected and 17 h conservative could be saved; not taken |
| Pruning and function-preserving transforms (C27, C28, H03, H04) | 12.5 h plus games | W05 (games, in core set), W51 | pruning of saved champions needs games only |

What was not de-duplicated, and could be. Architecture arms in W26, W44 and W58 each carry their own S64 comparison;
if the architecture protocol reuses W08's seeds, about 8 runs (8.5 h expected, 12.5 h conservative) per architecture
family could be saved. I did not take that saving because a changed observation size makes the comparison arm
different (the observation interface changes what a champion sees). It is a possible 20 to 30 h.

### 4.5 Month by month load (P0 only; P1 fills what is left)

(Superseded by section 12.8, Calendar, for the monthly P0 loads and the room for P1 below.)

| Month | Days | Capacity, conservative (12 h/day) | Capacity, expected (16 h/day) | P0 planned, expected | P0 planned, conservative | P0 share of conservative capacity | Room for P1 at conservative, after the 20 percent reserve |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Jan (Dec 27 to Jan 31) | 36 | 432 | 576 | 148.8 | 218.2 | 51 percent | 127 h |
| Feb | 28 | 336 | 448 | 192.0 | 285.5 | 85 percent | none (-17 h) |
| Mar | 31 | 372 | 496 | 206.9 | 304.9 | 82 percent | none (-7 h) |
| Apr | 30 | 360 | 480 | 99.4 | 146.4 | 41 percent | 142 h |
| May | 31 | 372 | 496 | 0 | 0 | 0 | 298 h |
| Jun 1 to 14 | 14 | 168 | 224 | 0 | 0 | 0 | 134 h (reruns only) |
| Total | 170 | 2,040 | 2,720 | 647.1 | 955.0 | 47 percent | 677 h (net of the two negative months) |

P0 package-to-month assignment: January W01, W02, W06 (January part, 6 h expected, 9 h conservative), W07, W08, W13, W15, W16, W17, W19, W21, W30;
February W03, W04, W05, W06 (February part, 30 h, 45 h), W09, W10, W11, W14, W18, W25; March W12, W20, W22, W23, W26, W27, W29; April W24, W28. The 677 h of room is the
sum of the last column and equals 1,632 h plannable less 955 h of P0. P1 is ordered in section 6.


### 4.6 Objectives to work packages

O-01 W02. O-02, O-03, O-05 W01. O-04 W01 (replay) and W39 (the pair, conditional). O-06, O-07, O-25 W03. O-08 W04.
O-09 W07. O-10 W15. O-11 W16. O-12 W17. O-13 W37. O-14 W18. O-15 W10. O-16 W19. O-17 W20. O-18 W21 (initialisers) and
W22 (width by depth). O-19 W25. O-20 W11. O-21 W09. O-22 W35 and W36. O-23 W13 (screening), W14 (stage 3), W33 and W34
(conditional and extra arms), W52 (second promoted arm, stack, interactions). O-24 W12. O-26 W29. O-27 W38. All 27
objectives have a package.
## 5. Engineering effort (a separate constraint)

(The lane-day totals 185 to 278, 294 to 445 and 359 to 542 below are superseded by section 12.7; E07 and new packages E17 to E24 are in 12.1.)

Machine hours say what the laptop can do. They do not say whether the code, the designs, the independent reviews and the
write-ups exist in time. This section estimates that effort in lane-days: one focused working day of one person or one
agent lane, including the code, its tests, the docs page and the changelog line that the project's definition of
finished requires.

**Basis.** The matrices give an effort band per row: S under 1 day, M 1 to 3, L 1 to 2 weeks, XL over 2 weeks. I
used 1, 3, 7.5 and 15 days. Summed row by row without de-duplication, the non-post rows come to about 633 lane-days;
that is an upper bound because rows share modules. The packages below are de-duplicated, and come to about 70 percent
of that bound. Package sizes are estimates, not measurements, and "low" and "high" are my judgement of a plausible
range. Experiment pipeline effort (E14) is the largest single line: each experiment needs a design that an independent
reviewer approves, a manifest, an analysis script, a results page and a cross-check, which I put at 3 to 5 lane-days.

**Capacity assumption.** 170 days contain about 121 weekdays. Three concurrent lanes give about 363 lane-days; two give
242. Whether three sustained lanes are available is not something this page can verify; independent review lanes count
inside the same total. The owner's own decisions and reviews are not lane-days and are tracked as decisions (section 7).

*(2026-12-26 late: superseded. About five implementation lanes are planned, three of them on the simulator; the lane totals are in section 13.4.)*

| Package | Content | Tier | Lane-days, low to high | Needed by |
| --- | --- | --- | --- | --- |
| E01 | Release A hygiene (A1 to A6 of ENGINEERING_PLAN_2027, status not verified: the plan predates the instrumentation merge, which is now in main), estimators still missing (A14 to A16, E28: effective rank, gradient noise, update cosine, phase timers, curriculum clocks, promotion record) | P0 | 9 to 12 | Jan 20 |
| E02 | 6G options: `updates_per_iteration`, `lesson_window`, evaluation cadence; planning-gate plan first | P0 | 3 to 4 | Jan 14 |
| E03 | Optimiser interface, SGD, momentum, AdamW, tuning protocol (A01, A02, A04, A13) | P0 | 4 to 6 | Feb 1 |
| E04 | Curriculum options: global decay, Adam-state reset, `lr_floor`, stagnation detector, adaptive patience, recovery schedules, remediation (E02 to E06, E13 to E15, E18 to E21 of the matrix) | P0 | 8 to 12 | Feb 5 |
| E05 | Regularisation framework: L2, dropout, observation noise, consistent log-probabilities under noise (B21) | P0 | 6 to 8 | Feb 15 |
| E06 | Initialiser and activation flags, width-and-depth flags (P15), output-layer gain, observation scaling | P0 | 3 to 4 | Feb 15 |
| E07 | Autodiff substrate. PyTorch as an optional dependency (CPU first, MPS where it runs): 5 to 8. A numpy reverse-mode module: 15 to 25. Hand-written backward passes for GRU and one attention block only: 12 to 16. The P0 figure assumes the first | P0 | 5 to 8 | Jan 25 |
| E08 | Observation interfaces (history, entity set), recurrent trainer path with sequence minibatches, one attention block | P0 | 22 to 30 | Mar 10 |
| E09 | Rebase of `dev-0.13.0` (P2, P8, P3), heterogeneous-slot game (P1 slice), 7A harness | P0 | 8 to 13 | Feb 5 |
| E10 | Generalisation panel: arena families (P17), observation-perturbation wrapper (S4), manifests | P0 | 5 to 7 | Feb 10 |
| E11 | Behaviour recorder (P10), descriptors (P18), observation-information gate (P19), read-only champion hook | P0 | 10 to 13 | Feb 15 |
| E12 | Simulator v2 first release: M0, M1, M2, M8, M12 (about 5 M-sized items) | P0 | 12 to 18 | M1 Mar 1; M12 Apr 15 |
| E14 | Experiment pipeline for about 20 P0 experiments, 3 to 5 each | P0 | 60 to 100 | continuous |
| E15 | Flagship tier harness and original assets | P0 | 5 to 8 | Apr 15 |
| E16 | Synthesis: results pages, docs pages, README, CHANGELOG, reproducibility package, owner review pack | P0 | 25 to 35 | Jun 14 |
| P0 total | | | 185 to 278 | |
| E03 (P1 part) | signSGD, Muon, SVD and Newton-Schulz, clipping | P1 | 8 to 12 | Apr 1 |
| E05 (P1 part) | L1, activation and multiplicative noise, KL penalty, adaptive entropy | P1 | 4 to 6 | Apr 1 |
| E06 (P1 part) | Layer and RMS normalisation, residuals | P1 | 5 to 7 | Apr 1 |
| E08 (P1 part) | Minimap, CNN, engineered memory | P1 | 12 to 16 | Apr 15 |
| E12 (P1 part) | M4, M5, M9, M11 (inventory, chests, gamemakers, measures) | P1 | 14 to 18 | May 1 |
| E13 | DQN, auxiliary loss, algorithm variants | P1 | 12 to 18 | Apr 15 |
| E14 (P1 part) | About 18 P1 experiments | P1 | 54 to 90 | continuous |
| P1 total | | | 109 to 167 | |
| E03, E08, E12, E13, E14 (P2 parts) | Shampoo; RNN, LSTM, causal attention; M3, M6, M7, M10; replay, multi-task, contrastive; about 8 experiments | P2 | 65 to 97 | |
| P2 total | | | 65 to 97 | |
| All tiers | | | 359 to 542 | |

**What the totals say.** P0 needs 185 to 278 lane-days, 51 to 77 percent of the 363 available at three lanes. P0 plus P1 needs 294 to 445: between 81 and 123 percent of 363, so P1 is feasible only if three
lanes are sustained and the estimates are not at the high end. At two lanes (242 days) P0 fits only at the low end of its range, and P1
does not fit. P2 engineering does not fit in any case I can construct; I carry it as "if capacity" and it should be read as
unlikely.

**Where effort is least certain.** E07 and E08 (the substrate choice moves it by 10 to 20 days); E12 (the spec's own
estimate for the first release is 2 to 3 weeks, for all of M0 to M12 3 to 4 months; no throughput cost is measured yet);
E14 (the review queue, not the coding, is usually what waits).

## 6. Feasibility, stated plainly

### 6.1 What fits, on each combination of demand and capacity

(Superseded by section 12.8: the 1,269, 1,885, 253 and 846 h figures in 6.1 to 6.3 are the pre-reconciliation values.)

Plannable capacity is 80 percent of gross (section 4.1): 1,632 h conservative, 2,176 h expected, 2,720 h upper.

| Demand | Against conservative capacity (1,632 h) | Against expected capacity (2,176 h) | Against upper capacity (2,720 h) |
| --- | --- | --- | --- |
| P0 expected (647 h) | fits, 985 h spare | fits, 1,529 h spare | fits |
| P0 conservative (955 h) | fits, 677 h spare | fits, 1,221 h spare | fits |
| P0 + P1 expected (1,269 h) | fits, 363 h spare | fits, 907 h spare | fits |
| P0 + P1 conservative (1,885 h) | does not fit, 253 h over | fits, 291 h spare | fits |
| All tiers expected (1,676 h) | does not fit, 44 h over | fits, 500 h spare | fits |
| All tiers conservative (2,478 h) | does not fit, 846 h over | does not fit, 302 h over | fits, 242 h spare |

Reading the table. The combination that matters most for a promise is the diagonal: expected demand against expected
capacity (everything fits with 500 h spare), and conservative demand against conservative capacity (P0 fits with 677 h
spare; P1 does not fully fit). Mixing the two bases (conservative demand against expected capacity) is also shown because
the 12 h a day assumption may be too low if the owner's own use of the laptop is lighter than assumed; that is a fact
only measurement of the first two months can establish (trigger T4).

### 6.2 The calendar matters as much as the totals

(Superseded by section 12.8: the 543 h of room and the 387 h that does not fit are now 432.7 h and 488.7 h.)

Two facts reduce the usable room below the arithmetic. February and March have no room for P1 at conservative demand
(P0 alone uses 85 and 82 percent of their conservative capacity, so those months draw 24 h on the reserve). June 1 to 14
cannot host new launches (last launch date May 31; the 14 days are for reruns and write-up). The usable P1 room at
conservative capacity is therefore January 127 h, April 142 h and May 298 h, 567 h, less the 24 h drawn in February and
March: about 543 h, not 677 h. Against P1's 930 h conservative, about 387 h (42 percent) does not fit. Little of P1 is
ready to run in January (W37, W39 and part of W38), so the realistic figure is nearer the April and May room alone
(440 h). At expected capacity the same calendar leaves 1,350 h of room for P1's 622 h, and everything fits.

### 6.3 What is cut first when the conservative case occurs: the P1 order

(The cumulative hours and the 543 h line are pre-reconciliation; section 12.8 gives 432.7 h and 12.2 the new P1 packages.)

P1 packages in the order they are kept. A package is dropped from the tail, never a package whose gate has failed
silently. Cumulative conservative hours are against the 543 h of calendar-aware room.

*(2026-12-26 late: the current order, with cumulative hours against 382.8 h of room, is in section 13.8.)*

| Order | Package | Conservative h | Cumulative conservative h | Fits in 543 h |
| --- | --- | --- | --- | --- |
| 1 | W31 stage 10 confirmation of the adopted recipe | 37.4 | 37.4 | yes |
| 2 | W38 recipe replication at fresh seeds, team tournaments | 12.6 | 50.0 | yes |
| 3 | W35 EXP-6F-S2-REP, S128g against S128, both arms on fresh seeds | 33.1 | 83.1 | yes |
| 4 | W36 schedule against constant rate at S64 | 35.0 | 118.1 | yes |
| 5 | W39 rotate-on against rotate-off pair | 12.5 | 130.6 | yes |
| 6 | W37 batch ladder 16, 32, 64 | 10.0 | 140.6 | yes |
| 7 | W33 6G conditional target-KL arm and references | 25.8 | 166.4 | yes |
| 8 | W34 6G minibatch and 32-game dose arms | 20.0 | 186.4 | yes |
| 9 | W32 owner factorial, patience x recovery | 37.4 | 223.8 | yes |
| 10 | W50 recipe replication under v2 versions | 37.4 | 261.2 | yes |
| 11 | W47 attribute follow-ups, belief models, institutional baselines | 43.0 | 304.2 | yes |
| 12 | W49 reduced pool training and architecture-environment grid | 62.0 | 366.2 | yes |
| 13 | W48 inventory and chests | 28.0 | 394.2 | yes |
| 14 | W40 optimiser arms: signSGD, Muon, clipping, Adam betas | 100.4 | 494.6 | yes |
| 15 | W41 regularisation arms: L1, activation noise, KL penalty, adaptive entropy | 109.2 | 603.8 | no (partly) |
| 16 | W51 growth and pruning at seeds | 25.0 | 628.8 | no |
| 17 | W45 interpretability, probes, generative set | 50.0 | 678.8 | no |
| 18 | W42 activation, normalisation and residual RL arms | 50.0 | 728.8 | no |
| 19 | W43 algorithm variants (REINFORCE variants, value, clip sweep, DQN, auxiliary) | 98.4 | 827.2 | no |
| 20 | W44 architecture: engineered memory, CNN | 71.0 | 898.2 | no |
| 21 | W46 adaptation and efficiency | 32.0 | 930.2 | no |

The order puts confirmation of what is already in hand before breadth, then the simulator work that the flagship and
population deliverables lean on, then campaign breadth. It is a proposal; the owner may prefer breadth (campaign B, D, F
or H) over confirmation. Changing the order does not change the totals.

### 6.4 At risk, named by id

**At conservative capacity**, P1 packages W41 (part), W51, W45, W42, W43, W44 and W46 are at risk. Their concept ids
(from the Covers column) are: B01, B07, B08, B16, B17 (W41); C26 to C28 (W51); G04 to G08, G10, G12 to G17, I01, I02,
I07 to I12 (W45); C14 to C19, C22, C24 (W42); D05 to D07, D09, D12, D14 (W43); F03 to F07, F23 (W44); H01, H02, H07,
H09, H13, H15 to H17 (W46). For each, the imitation-task screen in W06 and the matching P0 representative still run, so a
concept at risk keeps a screening-level result; what is lost is the reinforcement-learning arm or the second
architecture. Anything not launched by May 15 moves to section 9 with the reason "calendar", not "dropped".

**At any capacity**, P2 packages W52 to W61 are "if capacity". At expected capacity all ten fit (407 h against 511 h of
room after P1; superseded by section 12.8), but their engineering (65 to 97 lane-days) does not fit alongside P0 and P1 on three lanes, so they are
at risk on engineering, not on machine hours.

**Risks to P0 itself, by size.** (1) W26 and W28 rest on unmeasured cost factors (22 percent of P0 hours; if the
recurrent, attention and flagship runs cost twice the assumed multiple, P0 conservative rises by about 209 h to about
1,164 h, 57 percent of gross conservative capacity, and still fits). (2) The curriculum path W11 and W12 is gated by W01; a failed gate frees hours but removes O-20 and
O-24 as designed; they then become "answered negatively by RQ-084" with the redesign recorded, not removed.
(3) The 6G stage 3 package W14 is conditional on a promoted arm; if no arm is promoted its 43.5 h expected is freed and
O-23 reports "mechanism unidentified at this precision" (design section 11). (4) Owner decisions late by more than
two weeks (section 8, T8). (5) E07 and E08 slip, which moves W26 and with it the architecture results. (6) A thermal event of the kind that
slept the machine 15 times in 6F; the reserve and the pre-launch checks (E01) are the mitigation.

### 6.5 Statement on scope

No research concept is silently removed. Every one of the 243 matrix rows is in one of three places: marked done in
the matrix with no package needed (9 rows: B19, B20, C01, C13, D01, D02, E01, E08, E12); named in the Covers column of at least one work package in section 4 (212 rows, checked by
a script that expands every id range in that column and compares it with the matrix); or in the post-June 14 list of
section 9 (22 rows, each with the reason given in its row), plus four rows partly post (F08 experiment, G16 and G17 in
policy use, I09 in planning use). Every one of the 89 registered questions and 27 objectives is accounted for in
`rq_evidence_audit.md` and in section 9 or section 4. A concept whose arm does not fit at conservative capacity is
listed in 6.4, and its disposition in the completion matrix is "scheduled, at risk", not "dropped".

## 7. Decisions needed from the owner

Ordered by the date the critical path needs them. "Late" means each day of delay comes off the float day for day.

| ID | Decision | Options and my recommendation | Needed by | What it blocks |
| --- | --- | --- | --- | --- |
| OD-1 | Autodiff route for campaigns F, G, H, I (matrix `D-F0`) | A: numpy reverse-mode module, 400 to 600 lines, slow, 15 to 25 lane-days. B: PyTorch as an optional dependency, CPU first, MPS where it runs, 5 to 8 lane-days; PyTorch 2.5.1 with MPS is already in the experiment interpreter but is not in `requirements.txt`. C: hand-written backward passes for a GRU and one attention block only, 12 to 16 lane-days. Recommendation: B for the research arms, with the numpy MLP kept as the teaching reference and the golden path, and a determinism check on every module. The recommendation is mine; the choice also carries the teaching-codebase value of readable code, which is the owner's to weigh | Jan 10 | E07, E08, W26, W44, W45, W46, W49 (about 45 matrix rows; the critical second path) |
| OD-2 | Rebase of `dev-0.13.0` onto main (brings P2 per-game outcomes, P8 seed bank, P3 cross-tournament without deleting 6D to 6F files) | Approve a reviewed rebase plan: rebase, not merge; the branch predates 6D to 6F. 3 to 5 lane-days plus review | Jan 10 | E09, W03, W29, W49, W61 (every two-policy result: payoff matrix, copy counts, pools, leagues, exploitability) |
| OD-3 | The two default-off 6G code options (`updates_per_iteration`, `lesson_window`) and the evaluation-cadence option, together with the E04 curriculum options (global decay, Adam-state reset, `lr_floor`, detector, recovery), each as a numbered plan under the planning gate; scope of screening (45 runs, 68.1 h expected, 99.7 h conservative wall clock); permission to drop E2 and P (about 11 h) if the machine is needed | Approve the plan as written in `EXP6G_MECHANISM_DESIGN.md` sections 9 and 12. Neither option changes a default | Jan 10 | E02, W13, W14, W33 to W36 (the whole 6G line of work, S19-7) |
| OD-4 | Simulator scope and open questions of `SIMULATOR_V2_SPEC.md` section 13 | This roadmap proposes, for Q1: M0, M1, M2, M8, M12 before June 14 as P0; M4, M5, M9, M11 as P1; M3, M6, M7, M10 as P2; M13 and M14 after June 14. Then Q2 (attribute set: strength, intelligence, body size only), Q4 (R(S,B) = 0.4 with a mandatory zero-correlation control), Q15 (a 2 percent all-flags-off slowdown gate; numba as a prerequisite is not recommended, see ENGINEERING_PLAN_2027 section 2.3), Q16 (the ids `hg-env-1.0` and `hg-env-2.<n>`), Q17 (tier increments) and Q18 (which budget carries retrained-policy evaluation: this roadmap charges it to W27, W28, W47, W48, W50). Q8, Q9 and Q20 (the chest rules, mandate item 10 asks for a proposal) are needed by March 1 for M5 only | Jan 31 for Q1, Q2, Q4, Q15 to Q18; Mar 1 for the chest questions | E12, W27, W28, W47, W48, W50, W60 **Decided 2026-12-26 late:** P committed (now including M9, M11 and the minimum chest), Q preferred, R stretch; section 13.3. |
| OD-5 | The text the repository lacks: (a) the remainder of section 22.4, which the owner's message cuts off after "recorded separately from scientific stopping criteria, algorithmic failures"; (b) the coursework assessment and the concept lists of sections 4A to 4E that the matrices were built from | Supply or confirm (the fourteen deliverables are now quoted in section 3 and no longer open). For (b) item 3 says every coursework concept gets an explicit disposition, which cannot be checked against a syllabus the repository does not hold | Jan 10 | S19-2 sign-off on the coursework dispositions; no work package depends on the thermal remainder, since the cooldown and the state gate are already merged, but the lead cannot confirm the rest of item 22 is implemented as the owner meant it |
| OD-6 | Optional dependencies: PyTorch, scikit-learn, scipy, umap, numba as optional extras in `requirements.txt` (matrix question 4) | Allow them as optional extras, never in the default path | Jan 10 | W05 (UMAP), W26, W46 |
| OD-7 | Which of the 17 rows marked post-June 14 in `matrix_F_to_I_and_sim.md` section 8 (F09 to F11, F15, F21, F22, I03 to I06, S06 to S08, S16, S30, S42, H12) should move earlier, and at the cost of which named row | Keep as is | Feb 1 | none on the critical path |
| OD-8 | Seed blocks: the curriculum roadmap proposes 47 to 54 for the S64 reference and its stages; 6G stage 3 uses 55 to 66 | Keep both; confirm no third use, and register new blocks for W35 (EXP-6F-S2-REP, 16 runs) and W31 | Jan 10 | W08, W14 |
| OD-9 | Whether a second run host (the owner's other machine, no paid resources) is available for the stage 10 confirmation, as the curriculum roadmap suggests ("ideally on a second run host") | If not available, W31 runs on this machine with the O4 drift check, and its wall-clock outcome is secondary | Apr 1 | W31 (the strength of D12) |
| OD-10 | Confirmation of the retired and closed statuses in the audit: RQ-021, RQ-046 retired; RQ-018, RQ-019, RQ-028, RQ-054 closed | Confirm | Feb 1 | the catalogue count only |

Not needing a decision but stated so it is not assumed: no human preference study is planned (simulator spec Q14), so
reward modelling and DPO-style objectives (D17, D18) stay in section 9.

## 8. Escalation triggers

The lead checks these at every milestone and at each month-end. A trigger that fires is reported to the owner the same
day with the numbers, the options and a recommendation; the mandate (items 2 and 21) already requires escalation when
the deadline is threatened.

| ID | Trigger | Why this level |
| --- | --- | --- |
| T1 | The critical path slips by more than 7 days cumulatively against the dates in section 3 (notify), or by more than 14 days (escalate with a re-scoped plan) | the float is about four weeks (section 2); 14 days is half of it |
| T2 | The first five completed packages average more than 1.3 times their expected hours, or any single package exceeds its conservative figure by 25 percent | the unit comes from a median at n = 8 and several packages rest on assumed multiples; applied to the conservative figure, 1.3 turns P0's 955 h into about 1,241 h, 76 percent of plannable capacity |
| T3 | At any month-end, remaining P0 conservative hours exceed 80 percent of the remaining plannable capacity to the last launch date (May 31) | this is the roadmap's own feasibility rule applied to what has actually happened |
| T4 | Average machine availability under 10 h a day over any 14 days, from the active-time ledger (holds, sleeps, the owner's use) | the conservative basis is 12 h a day; 10 h is a 17 percent shortfall, which turns P0 from comfortable to tight |
| T5 | Serious or critical thermal state persisting past two cooldown cycles, or three or more thermal interruptions in a week | mandate item 22 already requires a pause and a notification |
| T6 | A determinism or behaviour-neutrality gate fails twice in a row (for example the 6G reference reruns, or the golden suite) | findings about the code come before findings about learning (6G design section 11) |
| T7 | By the end of February, less than 60 percent of the P0 engineering planned for Jan and Feb (E01 to E04, E06, E07, E09, E10, E11: about 70 lane-days at the midpoint) is merged | engineering is the binding constraint; a shortfall here predicts the March load |
| T8 | An owner decision of section 7 is more than 5 days past its "needed by" date | each day counts against the critical path; the lead then states which package waits |
| T9 | A P0 gate fails (W01, the 6G determinism gate, W02) | not a slip: the lead re-plans, records the answer as a result, and reports the freed hours |
| T10 | More than three designs wait for independent review for more than 5 days | review, not coding, is usually what waits |
| T11 | P0 conservative total, re-estimated from actuals, exceeds 80 percent of conservative plannable capacity (1,306 h), or the P0 + P1 conservative total exceeds 1,632 h and the owner has not yet confirmed the section 6.3 order | a standing check of the headline numbers: today P0 is 955 h and P0 + P1 is 1,885 h |
| T12 | Any proposal to change a recorded default, to change a registered confirmatory hypothesis or stopping rule after results, to push, or to use paid or external compute | the charter already escalates these; listed so a roadmap shortcut never takes them silently |

## 9. Post-June 14 extensions and deferred items

Nothing here is dropped. Each item names its reason; items marked "calendar" are moved only if they are not launched by
May 15 (section 6.4), and return to the front of the post-June 14 queue.

### 9.1 Concepts the matrices place after June 14 (22 rows, plus parts of four)

| Ids | Reason (from the matrix row) |
| --- | --- |
| B14 Bayesian regularisation | value is exploration and diagnostics; a diagonal-Laplace prototype of about 1 h can run on the imitation task if cheap |
| D16 meta-learning, D20 reparameterisation | no recurrent state; the action space is a 16-item discrete menu |
| D17 reward modelling, D18 preference learning | need the owner's decision on a synthetic preference oracle; no human study planned |
| MX-F09, F10, F11 graph networks, message passing, graph pooling | need the entity interface (F24) and attention (F16) as the stronger baseline; at most 23 other tributes |
| MX-F15 state-space models | need the recurrent trainer first; episodes are at most 576 ticks |
| MX-F21 linear attention, F22 mixture of experts | windows and entity sets are too short for quadratic cost to bind; no evidence that capacity is limiting |
| MX-H12 vectorised simulation | more than two weeks and must reproduce the golden games bit for bit; a one-hour spike only |
| MX-I03 GAN, I04 normalising flows, I05 DDPM, I06 DDIM | unstable or costly, and VAE or conditional generation covers the use; toy scale only if time |
| MX-S06, S07, S08 agility, endurance, combat proficiency | the owner asked for strength, intelligence and body size first; added where a question needs one |
| MX-S16 learned belief models | need S14 as the engineered baseline and F13 as the learner |
| MX-S30 coevolution | needs the GA and NEAT audit (W02) and its rerun (W25) first |
| MX-S42 learned designer | the owner ordered rule-based baselines first; needs S40, S41 and a stable champion panel |
| Parts: MX-F08 depthwise and dilated convolution (build in W44, experiment post), MX-G16 information-bottleneck regulariser (probe in W45), MX-G17 contrastive pretraining in RL (probe in W45), MX-I09 latent states for planning | a 17 by 17 patch is too small for the saving; policy use needs a measured representation gap |

### 9.2 Registered questions deferred after June 14 (20 questions)

RQ-010, RQ-030, RQ-031, RQ-033, RQ-035, RQ-036, RQ-038, RQ-039, RQ-041, RQ-043, RQ-044, RQ-049, RQ-056, RQ-060,
RQ-063, RQ-064, RQ-067, RQ-071, RQ-075, RQ-088. The reasons are in `rq_evidence_audit.md` section 3.2 and are not
repeated; the common ones are a gate that must pass first (RQ-030 on W22; RQ-041 on W02; RQ-063 on W29; RQ-088 on
W11, W12, W13), a new simulator feature (RQ-044, RQ-060), or cost against value (RQ-043 about 57 h, RQ-064's full league
about 120 h). RQ-064 is now a major objective with a reduced study W63 in P0 (section 12); RQ-067 is partly addressed by W61 and W28 robustness. No question is retired; the owner closed four within their demonstrated scope and narrowed two (RESEARCH_DECISIONS.md, night entry), and the deferrals of 9.2 now have route-backs in 12.3.

### 9.3 Work-package extensions

- P2 packages W52 to W61 (407 h expected, 593 h conservative, superseded by 408.0 / 594.1 h with W65, section 12.7; 65 to 97 lane-days of engineering): by default post-June 14,
  taken earlier only if section 6 shows spare capacity.
- 6G: lesson-specific batch, the fourth corner of the update-frequency by cadence table, and interactions before stage
  3 (E29), beyond W52.
- Curriculum: stage 6 lesson-specific optimisation (needs a shared-schedule shortfall first), stage 8 adaptive batch and
  target-KL (counted once with 6G), E16 adaptive curricula, RQ-088 joint adaptation is no longer here: it is the culminating package W32 (section 12.2).
- Full 7C league (about 120 h by the older estimate), full 7F exploitability at scale, the 18-seed legality-mask test
  (about 57 h; recorded as probably not worth it).
- Simulator: M13 learned belief models, M14 learned designer, a human preference study, M3, M6, M7, M10 if not reached.
- Engineering: numba adoption (only under the five conditions of `ENGINEERING_PLAN_2027.md` section 2.3), mid-variant
  checkpointing (TD-059, a design note first), a second run host for confirmation.
- The unregistered extensions of `rq_evidence_audit.md` section 3.3 (RQ-NEW-A to RQ-NEW-L and six others). Those that
  overlap W03, W04, W05 (RQ-NEW-A to E, I, L) are answered in part by the packages; they are registered by the lead when
  the matrix is merged, so they carry ids.
- Writing after June 14 is the owner's: the manuscript on curriculum-aware optimisation, mastery validation, individual
  against population competence, and the literature review beyond what a registered design needs.

## 10. Where the inputs disagree, and what this roadmap used

1. **The coursework assessment and the end of section 22.4 are not in the repository.** The deliverables text was supplied on 2026-12-26 and is quoted in section 3. Still open as OD-5.
2. **Per-run cost.** `CURRICULUM_OPT_ROADMAP.md` prices 24 runs at 11.8 to 28.6 h (mean 0.86 h, S64 maximum 1.19 h,
   cooldown not included, an older 0.9 h basis). `rq_evidence_audit.md` prices the same 24 runs at 25 to 38 h (1.06 h
   expected, 1.56 h conservative with cooldown). Used: the audit's unit, as the task prescribes. Effect: the
   curriculum stages and the factorial are 23 percent more expensive on the expected basis (25.4 against 20.6 h) and 31
   percent more on the conservative basis (37.4 against 28.6 h) than the roadmap that designed them says.
3. **6G unit.** `EXP6G_MECHANISM_DESIGN.md` uses S64 0.85 h expected and 1.2 h conservative, S128 1.40 and 1.7, below the
   planning unit. Used: the design's own figures for W13, W14, W33 to W36; the difference is under 10 percent of those
   packages. The audit quotes O-23 as "64 to 95 h" (training hours plus cooldown); the design also states 68.1 and 99.7 h
   of wall clock. Used: wall clock.
4. **Matrix compute columns mix bases.** `matrix_A_to_E.md` states "12.5 h" arms as conservative figures, to be multiplied
   by 0.68 for expected; `matrix_F_to_I_and_sim.md` states both, rescaled by 1.18 and 1.73 from an earlier 0.9 h basis; the
   audit mixes older warm-cell and imitation figures (its own basis notes say so). Used: recomputed from run counts and
   the unit where a run count exists; the quoted figure where it does not.
5. **The earlier total of about 2,200 h.** I could not reproduce it from the matrix files, and the files do not say whether
   it was an expected or a conservative sum. The bottom-up totals here (1,676 h expected, 2,478 h conservative for all
   tiers) are not comparable to it: they add packages the row sums lacked (flagship, retrained-policy v2 evaluation, 6G
   stage 3, confirmation arms) and remove the shared arms of section 4.4.
6. **Stale row, now corrected.** `matrix_A_to_E.md` C09 reported the orthogonal initialiser as defective (14 of 64 columns
   all zero). The fix is merged in main (commit 07ac5d8); the row now says validated and that no recorded run used it. In
   W21, C09 is done (no repair task); it remains only as a screening arm.
7. **Engineering plan overtaken.** `ENGINEERING_PLAN_2027.md` was written while stage 2 was about to run and sequences the
   instrumentation after it. The instrumentation (`RLConfig.instrument`), the thermal cooldown gate and the initialiser
   fix are now merged in main. Its release A items (watchdog on a monotonic clock, pre-launch power check, TD-075, the
   curriculum golden records) have no merge evidence that I found, so E01 keeps them. It also uses version names 0.12.4,
   0.12.5 and 0.13.0, while the two-policy branch is already called `dev-0.13.0`; the owner assigns versions.
8. **The older roadmap's budget is obsolete.** `PROGRAM_ROADMAP_2027.md` allocates 135.92 h and ranks steps within it.
   Its domain list, its S1 to S6 items and its dependency graph are reused; its budget is not. Its domain letters (A to K) and
   the mandate's campaign letters (A to I) mean different things (audit section 4, item 11); this roadmap uses the
   mandate's.
9. **Matrix phases.** Both matrices assign phases P1 January to P4 June, with 53 of the F to I rows in P3 (April to May).
   That cannot all run in two months with the P0 work this roadmap adds; the matrix phases are not adopted, the tiers are.
10. **Overlap between 6G stage 3, O-22 and curriculum stage 10.** All three need fresh S64 and S128 comparators. Used:
    W14 supplies them once (seeds 55 to 66) and W36 reuses its S64 arm. W35, the registered replication
    EXP-6F-S2-REP, runs both arms on its own fresh seeds (16 runs), and W31 uses another block; both are still to be named
    (OD-8). The curriculum roadmap's stage 8 and 6F's cadence follow-up are one experiment, charged once in
    6G.
11. **Charter pointers.** The charter says `designs/ROADMAP_JUNE_2027.md` is in preparation (this file) and that the three
    matrix parts are to be merged into `designs/COMPLETION_MATRIX.md`. The merge is a P0 task in W01 (S19-2).

## 11. What this roadmap did not do

- No run, benchmark or test was executed. Every hour figure is arithmetic on the unit of section 4.1 or a number quoted
  from the file named beside it. The unit's own uncertainty (n = 8, range 0.49 to 1.19 h for S64) is not propagated; the
  conservative column is the guard, not an interval.
- Capacity is the assumption of `COMPUTE_BUDGET.md` section 7.1 (12, 16 and 20 h a day). It has not been checked against
  the active-time ledger since the cooldown gate was merged.
- Engineering estimates are bands, not measurements; the number of concurrent lanes is an assumption.
- The branch states (`dev-0.13.0`, `proto-numba`) and the merge status of the release A items were taken from the matrix
  files, not re-checked.
- Not independently reviewed. The project's rule is that a cross-check of facts and terminology runs before any page of
  this kind is committed or its figures are used to launch an experiment.

## 12. Reconciliation with the owner's decisions of 2026-12-26 (night and evening)

Status: PROPOSAL, same standing as the rest of this page. Sources: [RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md)
entries "2026-12-26, night" and "2026-12-26, evening"; [OWNER_DECISION_PACKAGE_2026-12.md](OWNER_DECISION_PACKAGE_2026-12.md)
section A.8; [COURSEWORK_AUDIT.md](../coursework/COURSEWORK_AUDIT.md) section 7; [PYTORCH_BACKEND_PLAN.md](PYTORCH_BACKEND_PLAN.md)
sections 14 and 16; [EXP6G_MECHANISM_DESIGN.md](EXP6G_MECHANISM_DESIGN.md) section on cost; [SIMULATOR_V2_DECISIONS.md](SIMULATOR_V2_DECISIONS.md).
Second pass: RESEARCH_DECISIONS.md entries "2026-12-26, late night" and "approvals after the late-night revisions";
[SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) Part II and section 21; RESEARCH_QUESTIONS.yaml RQ-101 to RQ-120;
[CURRICULUM_BRANCHES_V2.md](CURRICULUM_BRANCHES_V2.md); [BRIEFING_W49_GRID.md](BRIEFING_W49_GRID.md). Sections 0 and 4.3 show the recomputed totals. Where a figure in sections 4 to 6 differs from this
section, this section is current; the older tables are kept as the base from which the delta is computed. No run was made.
Section 6.2, 6.3 and the month table of 4.5 were not rewritten; 12.8 gives their current values.

The completion matrix file `COMPLETION_MATRIX.md` named in section 3 does not exist yet (its merge is part of W01), so no
matrix file was edited. The track and milestone-kind columns below are the data it should carry when it is merged.

### 12.1 The twelve research tracks

The owner's twelve tracks (night entry, item 5). Every package has one primary track. Packages that serve several tracks
are assigned to the track that first needs them, and the assignment is a judgement (assumption), not a measurement.
Track T12 also holds the shared infrastructure (benchmarks, goldens, the experiment pipeline E14, synthesis E16),
so its lane-days are not flagship effort alone.

| Track | Experiment packages (W) | P0 h exp / cons | P1 h exp / cons | P2 h exp / cons | Engineering packages (E) | Lane-days P0 | Lane-days P1 |
|---|---|---|---|---|---|---|---|
| T1 Optimisation mechanisms and adaptive learning | W06, W10, W13, W14, W23, W32, W33, W34, W35, W36, W37, W40, W52, W53, W54, W66 | 226.0 / 331.9 | 189.1 / 277.9 | 117.4 / 173.0 | E02, E03, E17 | 14 to 17 | 18 to 22 |
| T2 Curriculum mastery, stagnation and retention | W01, W08, W09, W11, W12, W19, W31, W39 | 80.9 / 119.9 | 28.4 / 49.9 | 0.0 / 0.0 | E04, E24 | 9 to 13 | 0 to 0 |
| T3 Comparative learning algorithms | W07, W15, W16, W17, W18, W43, W57, W62 | 34.8 / 52.2 | 67.3 / 98.9 | 44.0 / 65.0 | E13 | 0 to 0 | 12 to 18 |
| T4 Reward shaping and behavioural emergence | W20 | 19.1 / 28.1 | 0.0 / 0.0 | 0.0 / 0.0 | none | 0 to 0 | 0 to 0 |
| T5 Architectures, regularisation and constructive learning | W05, W21, W22, W24, W26, W41, W42, W44, W45, W46, W51, W55, W56, W58, W59, W67, W68 | 177.1 / 258.3 | 236.8 / 351.8 | 170.0 / 243.0 | E05, E06, E07, E08, E11, E18 | 54 to 70 | 32.5 to 42.5 |
| T6 Evolutionary and hybrid learning | W02, W25 | 5.7 / 10.0 | 0.0 / 0.0 | 0.0 / 0.0 | none | 0 to 0 | 0 to 0 |
| T7 Opponent pools, self-play and empirical game theory | W03, W49, W61, W63 | 48.8 / 72.0 | 25.4 / 37.4 | 34.0 / 50.0 | E09, E19 | 13 to 18 | 0 to 0 *(2026-12-26 late: P1 hours 16.5 / 24.2; section 13.)* |
| T8 Heterogeneous agents, beliefs and uncertainty | W27, W47 | 12.7 / 18.7 | 27.0 / 43.0 | 0.0 / 0.0 | E12, E20 | 28 to 37 | 6 to 7 *(2026-12-26 late: P0 hours 46.6 / 68.6 with W73; lane-days 42 to 69 P0, 8 to 13 P1.)* |
| T9 Resource economics and institutions | W60, W71 | 26.5 / 39.0 | 0.0 / 0.0 | 41.5 / 61.5 | none | 0 to 0 | 0 to 0 |
| T10 Cooperation, competition and population dynamics | W29, W69 | 10.0 / 15.0 | 8.5 / 12.5 | 0.0 / 0.0 | E22 | 2 to 2 | 0 to 0 |
| T11 Robustness and generalisation | W04, W38, W50 | 6.0 / 10.0 | 34.0 / 50.0 | 0.0 / 0.0 | E10 | 5 to 7 | 0 to 0 |
| T12 The integrated flagship agent and program infrastructure | W28, W30, W64, W65 | 73.8 / 109.8 | 0.0 / 0.0 | 1.1 / 1.6 | E01, E14, E15, E16, E21, E23 | 103 to 159 | 54 to 90 |
| Total | 69 counted packages (W01 to W69 less W48, plus W71; W62 split in two tiers), W70 not counted | 721.4 / 1064.9 | 616.5 / 921.4 | 408.0 / 594.1 | | 228 to 323 | 122.5 to 179.5 *(2026-12-26 late: 71 counted packages; hours 755.3 / 1,114.8, 607.6 / 908.2, 408.0 / 594.1; lane-days 242 to 355 and 124.5 to 185.5.)* |

Notes on the table. Hours are the figures of section 12.2 and 12.8 (planning unit 1.06 h expected and 1.56 h conservative
per S64 run, 4.1). Lane-days are low to high bands from section 5 with the changes of 12.5 to 12.7. P2 engineering
(65 to 97 lane-days, section 5) is not allocated to tracks because the source gives no split by package. E packages by track:
E01, E14, E15, E16 (T12); E02, E03 (T1); E04 (T2); E05, E06, E07, E08, E11 (T5); E09 (T7); E10 (T11); E12 (T8); E13 (T3).
New engineering packages: E17 coursework diagnostics and small additions to E01, E03, E08, E16 (T1; the audit's +7 P0 and +10 P1
lane-days, charged here as one line for traceability; the additions to E01 and E16 would belong to T12 if split);
E18 PyTorch stages not in the P0 slice (T5); E19 opponent-pool architecture (T7); E20 RQ-094 to RQ-096 personality and
sponsorship harness (T8); E21 golden-coverage extension (T12); E22 RQ-063 instrumentation (T10); E23 RQ-097 (T12);
E24 RQ-098 variance components (T2).

### 12.2 Packages by track, with tier, hours and milestone kinds

Kind codes (the eight kinds of the evening entry, item 6, with the night entry's six-way split mapped onto them):
IMP implementation; COR engineering correctness (the night entry's "validation"; assumption that the two mean the same);
EXP exploratory; CON confirmatory; REP independent replication; MEC mechanism; GEN generalisation; FLG flagship integration.
A CON tag is an intent: it holds only if the design is registered prospectively with a frozen analysis; otherwise the
package reports as EXP. Every E package is IMP, with COR through its independent review; E15 is IMP and FLG. Tags are
mine and the owner may change them. Hours for W62 are the sum of its P0 and P1 parts.

| WP | Package | Track | Tier | Expected h | Conservative h | Milestone kinds |
|---|---|---|---|---|---|---|
| W01 | Retrospective package (stagnation metric, progression, variance components, H-083 replay, legacy recounts, par | T2 | P0 | 3.0 | 5.0 | EXP COR |
| W02 | Evolution implementation audit | T6 | P0 | 0.7 | 1.0 | COR |
| W03 | Fresh-bank replay, payoff matrix, retention panel | T7 | P0 | 6.4 | 9.6 | EXP |
| W04 | Generalisation and noise panel on existing champions | T11 | P0 | 6.0 | 10.0 | GEN |
| W05 | Champion interpretability and compression, core set | T5 | P0 | 12.0 | 18.0 | EXP MEC |
| W06 | Imitation-task screening harness; January part 6 h expected, 9 h conservative (initialiser and activation scre | T1 | P0 | 36.0 | 54.0 | EXP |
| W07 | Stronger imitation baselines | T3 | P0 | 1.5 | 2.5 | EXP |
| W08 | Shared S64 reference arm, 8 fresh seeds (47 to 54), charged once | T2 | P0 | 8.5 | 12.5 | EXP (reference arm) |
| W09 | Stage 3: global-decay and Adam-state-reset arms (2 x 8) | T2 | P0 | 17.0 | 25.0 | MEC EXP |
| W10 | Settings screen: entropy x initial rate (8 new cells x 4 seeds) and 2 decay constants x 4 seeds | T1 | P0 | 42.4 | 62.4 | EXP |
| W11 | Stage 5: adaptive patience and remediation on hunt 1 passive (2 arms x 8) | T2 | P0 | 17.0 | 25.0 | EXP |
| W12 | Stage 7: recovery schedules incl. the 1e-4 floor (6 arms x 4 seeds) | T2 | P0 | 25.4 | 37.4 | EXP |
| W13 | 6G screening, stages 1 and 2 (45 runs, wall clock) | T1 | P0 | 68.1 | 99.7 | MEC EXP |
| W14 | 6G stage 3: fresh-seed confirmation of one promoted arm (36 runs) | T1 | P0 | 43.5 | 62.8 | CON |
| W15 | Teacher-anchored and gentler PPO fine-tuning (also covers B05, B18 anchors) | T3 | P0 | 4.5 | 8.0 | EXP |
| W16 | Method-by-start matrix, 5 seeds | T3 | P0 | 11.0 | 16.0 | EXP |
| W17 | Cold REINFORCE at 64 and 128 games | T3 | P0 | 4.0 | 5.0 | EXP |
| W18 | Horizon, GAE and discount at S64 (also covers the D08 lambda sweep) | T3 | P0 | 12.7 | 18.7 | EXP |
| W19 | Lessons against straight-to-field at equal samples | T2 | P0 | 10.0 | 15.0 | CON |
| W20 | Reward block: default, sparse, potential approach, kill 0 against 2 | T4 | P0 | 19.1 | 28.1 | EXP |
| W21 | Initialiser reference-arm package, de-duplicated (C02-C08 share arms) | T5 | P0 | 27.5 | 37.5 | EXP |
| W22 | Width by depth by 4 sizes x 5 seeds, plus a rate pilot | T5 | P0 | 29.7 | 43.7 | EXP |
| W23 | Optimiser arms: SGD with momentum and AdamW (pilot 9 + final 8 runs each) | T1 | P0 | 36.0 | 53.0 | EXP |
| W24 | Regularisation arms: L2, dropout, observation noise (5 seeds x 2 strengths) | T5 | P0 | 31.8 | 46.8 | EXP |
| W25 | Evolution rerun after the audit (GA, NEAT, cold and warm) | T6 | P0 | 5.0 | 9.0 | EXP COR |
| W26 | Architecture core: stacking, GRU, one entity-attention block | T5 | P0 | 74.0 | 109.0 | EXP |
| W27 | Attribute retraining (strength, intelligence, size; 4 cells x 3 seeds) | T8 | P0 | 12.7 | 18.7 | EXP |
| W28 | Flagship agent: 5 tiers x 8 seeds at 1.5x assumed cell cost, plus tier evaluation games | T12 | P0 | 67.6 | 99.6 | FLG GEN |
| W29 | Copy-count pilot 7A (equal episodes, equal wall clock) | T10 | P0 | 10.0 | 15.0 | EXP |
| W30 | Benchmark history, overhead and thermal baselines, goldens; extended golden coverage (RQ-056) | T12 | P0 | 5.1 | 8.6 | COR |
| W31 | Stage 10: independent confirmation of the adopted recipe (12 seeds x 2) | T2 | P1 | 25.4 | 37.4 | CON REP |
| W32 | Owner factorial, patience x recovery, extended as the culminating joint-adaptation study (RQ-088) | T1 | P1 | 25.4 | 37.4 | EXP MEC |
| W33 | 6G conditional target-KL arm and four extra references | T1 | P1 | 17.5 | 25.8 | MEC |
| W34 | 6G minibatch-size arm and 32-game dose arm | T1 | P1 | 13.5 | 20.0 | MEC |
| W35 | EXP-6F-S2-REP: fresh-seed replication of S128g against S128, 8 seeds per arm, both arms new (16 runs at the le | T1 | P1 | 22.4 | 33.1 | REP |
| W36 | Schedule against constant rate at S64, 12 seeds | T1 | P1 | 24.0 | 35.0 | CON |
| W37 | Batch ladder 16, 32, 64 | T1 | P1 | 8.0 | 10.0 | EXP |
| W38 | Recipe replication at 8 fresh seeds, team tournaments (if replay interval excludes 0.25) | T11 | P1 | 8.6 | 12.6 | REP GEN |
| W39 | Rotate-on against rotate-off pair (only if the H-083 replay is ambiguous) | T2 | P1 | 3.0 | 12.5 | CON |
| W40 | Optimiser arms: signSGD, Muon, clip sweep, Adam betas | T1 | P1 | 67.4 | 100.4 | EXP |
| W41 | Regularisation arms: L1, activation and multiplicative noise, adaptive entropy, KL penalty | T5 | P1 | 74.2 | 109.2 | EXP |
| W42 | Activation, layer norm and residual RL arms | T5 | P1 | 34.0 | 50.0 | EXP |
| W43 | Algorithm variants: REINFORCE variants, value, clip sweep, DQN, auxiliary loss | T3 | P1 | 67.0 | 98.4 | EXP |
| W44 | Architecture: engineered memory, CNN with minimap and strides | T5 | P1 | 48.0 | 71.0 | EXP |
| W45 | Interpretability, probes, mechanism, generative set, difficulty knob | T5 | P1 | 32.5 | 50.0 | MEC |
| W46 | Adaptation and efficiency: LoRA, PEFT, early exit, quantisation, GPU and distributed spikes | T5 | P1 | 21.0 | 32.0 | EXP |
| W47 | Attributes follow-ups, noise belief models, institutional baselines | T8 | P1 | 27.0 | 43.0 | EXP |
| W48 | Inventory and chests: folded into W71, no hours of its own | T9 | none | 0.0 | 0.0 | none |
| W49 | Conditional 8-run screen, recurrence by observation noise ([W49_SCREEN_SPEC.md](W49_SCREEN_SPEC.md)). Was, until 2026-12-26 late: the 24-run reduced 3 x 2 grid (S43), 25.4 / 37.4 h, held for owner review | T7 | P1 (conditional) | 16.5 | 24.2 | EXP |
| W50 | Recipe replication under simulator v2 versions (8 seeds x 3) | T11 | P1 | 25.4 | 37.4 | REP GEN |
| W51 | Growth and pruning at seeds (pruning of champions is in W05) | T5 | P1 | 17.0 | 25.0 | EXP |
| W52 | 6G second promoted arm and stack; interactions stage | T1 | P2 | 56.4 | 83.0 | MEC |
| W53 | Lesson-specific optimisation, adaptive KL, adaptive batch, adaptive curricula (stages 6 and 8, E16) | T1 | P2 | 34.0 | 50.0 | EXP |
| W54 | Shampoo and further tuned-rate optimiser families | T1 | P2 | 27.0 | 40.0 | EXP |
| W55 | Regularisation and augmentation remainder | T5 | P2 | 17.0 | 25.0 | EXP |
| W56 | Interactions among init, activation, normalisation; muP | T5 | P2 | 60.0 | 80.0 | EXP |
| W57 | Further algorithms: replay, multi-task, contrastive, hybrid neuroevolution | T3 | P2 | 44.0 | 65.0 | EXP |
| W58 | Architecture remainder: RNN, LSTM, causal attention, oracle | T5 | P2 | 67.0 | 98.0 | EXP |
| W59 | Scaling-law budget axis, QAT | T5 | P2 | 26.0 | 40.0 | EXP |
| W60 | Biomes, hazards, day-night, alliances | T9 | P2 | 41.5 | 61.5 | EXP |
| W61 | Reduced league, exploitability pilot, reduced 7C | T7 | P2 | 34.0 | 50.0 | GEN |
| W62 | Analysis read-outs (grouped split, ridge baseline, reference panel, Jacobian and curvature) | T3 | P0 (1.1/2.0) and P1 (0.3/0.5) | 1.4 | 2.5 | COR |
| W63 | Reduced opponent-pool study (RQ-100, RQ-064, RQ-049 archetype arm) | T7 | P0 | 42.4 | 62.4 | EXP GEN |
| W64 | Cross-worker-count reproducibility (RQ-097) | T12 | P0 | 1.1 | 1.6 | COR |
| W65 | Uncontended iteration rate of extended variants (RQ-099) | T12 | P2 | 1.1 | 1.6 | COR |
| W66 | 6G conditional U2g-stale arm (stage 2, conditional on the registered trigger) | T1 | P1 | 10.9 | 16.2 | MEC |
| W67 | PyTorch backend: parity, gradient, masking, reproducibility checks (P0 slice of stages 1 to 3, 5, 7 to 9) | T5 | P0 | 2.1 | 3.3 | COR |
| W68 | PyTorch backend: optimiser and PPO-loss parity, benchmarking, extensibility (stages 4, 6, 10, 11) | T5 | P1 | 10.1 | 14.6 | COR |
| W69 | RQ-063 follow-on: switch off learner-on-learner attacks (after 7A) | T10 | P1 | 8.5 | 12.5 | MEC |
| W71 | Minimum viable chest study, 25 runs (owner-approved) | T9 | P0 | 26.5 | 39.0 | EXP |
| W72 | Theft and sharing (MX-S21, S22): route-back, **not in any total** | T9 | P2 | 7.6 (est.) | 11.2 (est.) | EXP |
| W73 | Belief study, design B, 32 runs ([BELIEF_STUDY_DESIGN_B.md](BELIEF_STUDY_DESIGN_B.md)); added 2026-12-26 late | T8 | P0 | 33.9 | 49.9 | EXP |

Changed or new packages, in words:
- **W63 (new, P0): reduced opponent-pool study (RQ-100; RQ-064 elevated to a major objective; the archetype arm of RQ-049).**
  Cost 40 runs at 1.06 h expected and 1.56 h conservative: 42.4 h and 62.4 h (A.8 quotes 42.0 and 62.0 for W49; the
  difference is the unit rounding). Engineering E19, 5 lane-days (A.8), needed by March 31. Design sketch (proposal; the
  pool architecture in [OPPONENT_POOL_ARCHITECTURE.md](OPPONENT_POOL_ARCHITECTURE.md) fixes the interfaces): the control is
  the W08 arm, 23 voting brains on seeds 47 to 54, reused and charged once. Five treatment arms, 8 fresh seeds each, S64:
  (1) recent frozen checkpoints of the learner as opponents; (2) a historical checkpoint population sampled across the
  whole run; (3) archetype opponents (rule-based or imitation-trained fields); (4) self-play, the current policy in the
  opponent slots; (5) adaptive opponents, sampled by measured difficulty (section 2.5 and 2.6 of the architecture design).
  Primary outcome: standardised solo win rate against the standard field; secondary: win rate against held-out fields, using
  the W03 evaluation panel (those games are games-only and assumed to fit inside W03's 6.4 h and 9.6 h; not verified).
  Gates: the 7A result (W29, March) where it bears on design; the heterogeneous-slot game (E09). Timing: designed by the
  March freeze, launched in April, before the May 15 design cutoff. Statistics: five treatment contrasts against one control
  need a multiplicity correction (STATISTICAL_REPORTING_STANDARD.md governs). Precision at 8 seeds per arm, paired against the reused
  W08 control (lead computation by simulation, 100,000 draws; outcome log O3; difference SD 0.394, 0.45 conservative): unadjusted 95 percent
  half-width 0.329 (0.376); minimum detectable effect at power 0.8 is 0.456 log, ratio 1.58 (0.520, ratio 1.68); with Bonferroni over the
  5 arms the half-width is 0.487 (0.557) and the minimum detectable effect 0.629 log, ratio 1.88 (0.718, ratio 2.05). This is a
  screening-scale study: it detects only large pool effects, and smaller effects will read as inconclusive, which is not evidence of no
  effect. It is the reduced study the owner asked to fit before June 14; a full study is conditional on its results. If a different
  primary outcome is chosen at design time these figures must be recomputed. Pool results gate RQ-049, the pool half of RQ-065 and RQ-067.
- **W71 (new, P0, approved): minimum viable chest study.** 25 runs (arms N0 and C1 to C4, 5 seeds each), 26.5 h and 39.0 h,
  in May after the chest milestone (due May 1; the "at risk with one lane" wording is superseded 2026-12-26 late: on three lanes the whole of P ends by March 29 in the plan's high case). W71 cannot run before its engineering (M4a, M5a, sponsor container, 8 to 11 lane-days), so that work is in P0 with it
  (lead decision; the decisions page had left it in E12's P1 part). W71 replaces W48 (19.0 / 28.0 h), accepted on condition
  that it covers W48's objectives. It does so only in part: W48 was "inventory and chests", MX-S19 to S23; W71 covers capacity
  (S19), ownership (S20) and chests (S23), but not theft of carried items (S21) or sharing (S22), which are carried by W72
  (registered below, outside the June 14 totals). If W48 has to survive for them, up to 19.0 / 28.0 h returns to P1 (12.8). The optional scarcity arm (10 runs, 10.6 / 15.6 h, RQ-114) is not counted. Five seeds detect large
  effects only.
- **W71 and W72 split of W48.** W71 replaces W48's capacity (MX-S19), ownership (S20) and chest (S23) concepts; W72 carries the
  rest, theft (S21) and sharing (S22), so nothing is dropped.
- **W72 (new, P2, route-back, outside the June 14 totals): theft and sharing.** Prerequisites (spec section 21): M4b (give, steal,
  death drops; needs M4a) for theft and giving; M10 (alliances; needs M2, M4a, M5c) as well for allied sharing. Linked questions:
  RQ-104 (actions after dissolution, including looting), RQ-115 (learned against imposed and no sharing), RQ-101 (how access
  rules change storing, sharing and stealing). Estimate: 2 of W48's 5 concepts, so 0.4 x 19.0 / 28.0 = 7.6 / 11.2 h, about 7 runs
  at 1.06 / 1.56 h (an estimate from an equal per-concept share, not a design; a three-arm sharing study at 5 seeds would alone be
  15 runs, 15.9 / 23.4 h on the decisions page). Review trigger: when M4b or M10 is scheduled.
- **W49 (changed, P1, provisionally kept, DO NOT LAUNCH BEFORE OWNER REVIEW):** [BRIEFING_W49_GRID.md](BRIEFING_W49_GRID.md)
  finds the interaction badly underpowered and recommends instead a conditional 8-run noise-on extension of W26, about 12 / 18 h
  (16.5 / 24.2 h if every run is priced at the W26 rate), reported as an exploratory screen. It is not adopted here; its effect is in
  12.8. The pool half moved to W63; what stays is the reduced 3 x 2 architecture-environment grid of MX-S43
  (24 runs, 25.4 h and 37.4 h; assumption: 6 cells x 4 seeds, from the matrix row's "36 cells = 38 h" for 3 x 3). The old W49
  carried 42.0 h and 62.0 h for pool and grid together; the split is a net increase of 25.8 h expected and 37.8 h
  conservative. Correction after cross-check: the old W49 row was 40 runs at 42.0 h and 62.0 h covering pool and grid together, and
  A.8 and RQ-100 assign all 42.0 / 62.0 h to the reduced pool study, which W63 now matches. The additive reading above is the base case
  because it is the conservative planning choice: W63 takes the pool study and the grid is not run inside it. The alternative, stated
  plainly: if the grid is dropped or absorbed (non-additive reading), W49 leaves the plan, P1 falls by 25.4 / 37.4 h and the totals of
  12.7 and 12.8 change as shown there.
  *(2026-12-26 late: decided. The grid is replaced by the screen; section 13.2.)*
- **W32 (extended, P1, no hour change): RQ-088 as the culminating package.** Cost per A.8, 25.4 h and 37.4 h, equal to W32.
  It now depends on the single-lever reports W09, W11, W12, W13, W14 and is scheduled last among the optimisation packages
  (May). It moves from section 9.3 (post-June 14) into the plan.
- **W27 and W47 (no hour change): RQ-060 split.** RQ-094 (personalities) is carried by W27 (P0) after M1 and the personality
  input (E20); RQ-095 (sponsorship institutions) by W47 (P1, first in the P1 order after W31 and W38) after M8; RQ-096
  (interaction) is not estimated in the registry and is not costed here (unresolved). A.8 prices the three together at 12.7 h and
  18.7 h, which is W27's own cost; no extra hours were added (assumption).
- **W64 (new, P0): RQ-097**, one seed at 1, 3 and 6 workers, 1.1 h and 1.6 h, E23 1 lane-day. The cross-machine part needs a
  second machine (OD-9) and is not costed. Scheduled January, as a release gate.
- **RQ-098 (inside W01, no hours):** variance components of the pooled tests, E24 1 lane-day.
- **W65 (new, P2): RQ-099**, about one S64-run equivalent, 1.06 h and 1.56 h (shown as 1.1 and 1.6). The registry says it
  overlaps the W30 baselines; no saving is taken.
- **W30 (extended, P0): RQ-056.** Golden coverage of genetic, NEAT, imitation, self-play, combat lessons, fine curriculum and
  six-worker pools: +1.1 h and +1.6 h (A.8), so W30 is 5.1 h and 8.6 h; E21, 3 lane-days. The extension is an engineering
  prerequisite completed before any change that relies on it is merged. In progress on branch `simv2-infra`; review
  date 2027-03-01; a second stall triggers a diagnosis.
- **W62 (new, coursework):** P0 part 1.1 h and 2.0 h, P1 part 0.3 h and 0.5 h (COURSEWORK_AUDIT 7.2); E17 as above. The
  audit's four dependency changes (7.3) apply: D26 before 2027-01-20; A18 and the A17 probe-bank hook before W08 launches (if
  the hook is late W08 is rerun, 8.5 h and 12.5 h, from the reserve); TD-088 decided before W21.
- **W66 (new, P1, conditional): 6G U2g-stale.** 8 runs: 10.1 h and 15.4 h training plus cooldown; wall clock 10.9 h and 16.2 h with
  0.1 h setup per run (the design's 79.0 and 115.9 h less W13's 68.1 and 99.7 h). Runs only if the registered trigger rule
  holds. That rule is already registered, fixed before stage 1 and never revised: see the trigger box in
  EXP6G_MECHANISM_DESIGN.md, conditions (a) to (e); it needs a third code option. Counted in the P1 total as
  a conservative planning choice, like the other conditional packages; if it does not fire, the hours return to the pool.
  The write-up must state that it cannot fully separate policy freshness from PPO's treatment of older-policy experience,
  and that an inconclusive result at 8 seeds is not evidence that freshness is irrelevant.
- **W13 (unchanged): 6G stage 1 and 2 screening**, 45 runs, 63.6 h and 95.2 h training plus cooldown, 68.1 h and 99.7 h wall
  clock. W14, W33, W34 unchanged.
- **W69 (new, P1, conditional): RQ-063 follow-on.** Change from A.8, which routes RQ-063 as a W29 (P0) follow-on: I placed it in P1 as a judgement call, because it is conditional on the 7A result (an inconclusive 7A does not close it) and P0 should not carry conditional follow-ons; moving it to P0 adds 8.5 / 12.5 h to P0 and removes the same from P1 with no change to the combined totals. After the W29 report, 8.5 h and 12.5 h (A.8), E22 2 lane-days for the
  behaviour, resource and experience-correlation instrumentation built beforehand. An inconclusive 7A does not close it.
- **W67 and W68 (new): PyTorch engineering checks**, section 12.7.
- **W70 (proposal, not counted): PyTorch Design 2 stage C1**, section 12.7.

### 12.3 Deferral route-backs from A.8, placed at their review dates

Dates come from the month assignments of section 3 (assumption) unless the owner fixed one. None of these excludes a question
after June 14. Costs are A.8's; where a route-back is already priced inside a package, no hours are added.

| Question | Review date or trigger (this plan's date) | Package and tier | Hours added by this section |
|---|---|---|---|
| RQ-056 | 2027-03-01 (owner); any second stall | W30 extended, E21 (P0) | 1.1 / 1.6 |
| RQ-071 | W01 report (January) | W01, then W33 and W53 | none (inside W01) |
| RQ-033 | W17 report (January) | W17 then W18 (P0) | none (inside W18) |
| RQ-041 | W02 report (January), W25 (February) | W25 (P0), W57 (P2) | none |
| RQ-010 | W03 report (February) | W03 (P0) | none |
| RQ-031 | E06 merge (February 15) | W26 and curriculum stages | none |
| RQ-030 | W22 report (March; a decision point) | W51 (P1) | none |
| RQ-038, RQ-039 | W20 report (March) | W20 (P0) | none |
| RQ-063 | W29 report (March) | W69 (P1, conditional) | 8.5 / 12.5 |
| RQ-060 (RQ-094 to 096) | M8 merge (March 31 candidate) | W27 (P0), W47 (P1) | none |
| RQ-075 | W13 report (January to February) | W33 (P1) | none; A.8 prices the 2 x 2 at 21.2 / 31.2 against W33's 17.5 / 25.8 (gap 3.7 / 5.4 not added, unresolved) |
| RQ-064, RQ-100, RQ-049 | design freeze March 31; launch April; cutoff May 15 | W63 (P0), E19 | 42.4 / 62.4 |
| RQ-067 | flagship freeze (April 20) | W28 robustness, W61 (P2) | none |
| RQ-088 | W12 and W14 reports (March, February) | W32 (P1), last | none |
| RQ-044, RQ-036 | M5a merge, M9 merge (May 1) | W71 (P0), W47 (P1) | none (RQ-044's loot-and-recovery lesson is in branch B, not budgeted) |
| RQ-097, RQ-098 | January (release gate) | W64 (P0), W01 | 1.1 / 1.6 |
| RQ-099 | after W30 baselines | W65 (P2) | 1.1 / 1.6 |

### 12.4 Simulator: approved work, pending decisions, later milestones

**Committed (in the totals).**
| Item | Engineering | Machine hours (expected / conservative) | Where |
|---|---|---|---|
| Minimum M0, M1, M2, M8, M12 (B-01) | 12 to 18 lane-days | inside W27, W28 | E12 P0 |
| M2 growth for B0 to B4 (B-05; definitions still await review) | +1 | none | E12 P0 |
| B-24 risk attitude, risk-neutral baseline (approved) | +2, inside M2 | none; the risk factorial is games only | E12 P0 |
| Minimum viable chest: M4a, M5a, sponsor container (approved) | 8 to 11, moved from E12's P1 part to P0; W71 depends on it; due May 1 | none | E12 P0, now 23 to 32 |
| Chest study (approved) | none | 26.5 / 39.0 (25 runs) | W71, P0 |

E12's P1 part is now 6 to 7 lane-days (14 to 18 less 8 to 11) and keeps M9, M11 (3 to 5) and M4b if room (1 to 2).

**Usability audit (approved), consequences.** A feature counts only when agents can use it and an experiment has evaluated it;
otherwise it is "built, not evaluated". The voting brain reads beliefs and can use chests (inside the M2 and chest lanes, about
1 lane-day for chests). `benchmark_tick.py` measures a game tick and a full training iteration per flag (about 0.5 lane-day inside M0).
Contingent and not added: (a) if W27's 4 cells lack the independent-attributes control, add 12 runs, 12.7 / 18.7 h, or call W27
exploratory; (b) drop flagship tier T3c from June 14 (it needs M6); (c) M11 against M8 alone (about 1 lane-day) needs the owner;
(d) stocked sponsor deliveries are a later arm (5 runs, 5.3 / 7.8 h).

**Awaiting the owner (outside every total).**
| Item | Figures | Note |
|---|---|---|
| Rest of option P | option P is 26 to 37 lane-days in all, including the approved parts above | Is no more than the 29 to 39 lane-days now carried for E12 (23 to 32 in P0, 6 to 7 in P1), so it does not exceed that budget; the pending part is the order of work, not extra budget beyond that **Decided 2026-12-26 late:** committed. E12 is now 34 to 59 lane-days plus 3 to 5 for contracts (was 29 to 39). |
| Belief study, design A | 30 runs, 31.8 / 46.8 h | RQ-120 **Not chosen (2026-12-26 late).** |
| Belief study, design B (recommended) | 32 runs, 33.9 / 49.9 h | Exceeds W47's whole 27.0 / 43.0 h allowance by 6.9 / 6.9 h; the decisions page would move it to P0 **Approved with amendments (2026-12-26 late); P0 as W73.** |
| Option Q (P plus M5b, M5c) | 32 to 45 lane-days | **Committed: core Q approved 2026-12-26 (end of day); was the preferred target earlier that day.** Was: needs a second lane, decision point March 31. Now 8 to 13 lane-days over P at three lanes, in P1; section 13.3 |
| Option R (Q plus M10, M6, M7) | at least 50 to 77 lane-days | **Stretch (2026-12-26 late), outside the totals.** Was: not before June 14 with one lane |
| B-25 to B-32 | abandonment, permissions on ownership change, carried chest at death, deposit without permission, chest count, joint-victory dissolution, rule costs and credibility, joint-victory eligibility | B-27 decided 2026-12-26; the others open; recommendations on the decisions page *(2026-12-26 late: the decision table at the top of SIMULATOR_V2_DECISIONS.md now recommends B-25 timeout off and a reworded B-29.)* |

If design B is adopted: P0 becomes 755.3 / 1,114.8 h; P0 + P1 conservative 2,036.2 h (404.2 h over) with W47 unchanged, or
1,993.2 h (361.2 h over) if all of W47 is removed (too generous: its institutional part stays). April's conservative P0 load would
be 208.8 + 49.9 = 258.7 h against 288 h plannable.

*(2026-12-26 late: adopted. With the W49 screen as well, P0 + P1 conservative is 2,023.0 h, 391.0 h over; April's P0 is 258.7 h.)*

**Later milestones by dependency** (lane-days, spec section 21). None fits before June 14 with one lane beyond option P, and option P
itself only at or below the middle of its range.
| Order | Milestone | Lane-days | Needs | June 14 |
|---|---|---|---|---|
| 1 | M5b damage, abandonment, move costs | 3 to 4 | M5a | Only with a second lane (option Q) |
| 2 | M5c permissions, mechanism knowledge | 3 to 4 | M5a, M2 | Only with a second lane (option Q) |
| 3 | M10 alliances and dissolution labels | 7 to 13 | M2, M4a, M5c | No |
| 4 | M5d changeable lock, C2 to C4 | 3 to 4 | M5c, M1 | No |
| 5 | M9b victory institution | 5 to 8 | M9, M10, M11 | No |
| 6 | M6 climate, then M7a fire and cooking, M7b smoke and cover | 5 to 10, then 3 to 5 and 3 to 4 | M0, M1; M7 needs M6 | No |
| 7 | M3 (B5 to B7), M4b (give, steal, death drops) | 2 to 4, 1 to 2 | M2; M4a | M4b only if room in P1 |
| 8 | M14 learned Gamemakers | over 10 | M9b | No |

**Superseded 2026-12-26 late.** The text above the table and its "June 14" column assumed one simulator lane. With three lanes: M5b and M5c are Q (P1, after M5a merges); M10, M6, M7a and M7b are R (stretch) and M5d and M9b are beyond R (stretch), all with triggers in section 13.9; M3, M4b, M13 and M14 come after R.

The P2 engineering band (65 to 97) and W60 (41.5 / 61.5 h) still name M3, M6, M7, M10 as "if capacity"; on the figures above they
should be read as post-June 14 with one lane. M5b, M5c, M5d and M9b are not in any lane-day total.

*(2026-12-26 late: "post-June 14 with one lane" is superseded. These are stretch items on parallel lanes; section 13.3.)*

**Curriculum branches** ([CURRICULUM_BRANCHES_V2.md](CURRICULUM_BRANCHES_V2.md), proposal; primary track is my assignment). No
branch run is budgeted; one branch with 3 arms and 8 seeds would be 24 runs, about 25 to 37 h, outside every total.
| Branch | Primary track (also) | Needs | Under option P |
|---|---|---|---|
| A chest basics and inventory | T9 (T2) | M4a, M5a | Yes (mechanics approved); the method pilot |
| B caches, recovery, location memory | T9 (T2) | M5a, M2; M5b for move time, seal, wear | Mostly |
| C sharing | T10 (T9) | M4b, M5c, M10 | No |
| D1 opportunism and search | T9 (T10) | M5b, M5c | No |
| D2 protection under dissolution | T10 (T9) | M10, M5c, M5d | No |
| E thermal survival and fire | T11 (T8) | M6, M7a | No |
| F signals, concealment, decoys | T10 (T8) | M7b | No |
| G attribute-adapted strategy | T8 (T11) | M1; M6 for environmental parts | Attribute parts only (M1) |

**RQ-101 to RQ-120** (registered, not authorised, compute not estimated unless stated; "post" means after June 14, a
sequencing decision and not an exclusion).
| Questions | Package or route-back | Review trigger |
|---|---|---|
| RQ-101 ownership and access institutions | post (M5c); second lane only. **Superseded 2026-12-26 late:** M5c is in Q; the study also needs M10 and is unpriced | M5c merge; was: M5c decision, March 31 |
| RQ-102 redeployment limit; RQ-103 territoriality | partly W71 (weight, capacity, actions; location behaviour); rest post (M5b, M5c) | W71 report (May) |
| RQ-104 to RQ-106 dissolution, locks, pre-emptive securing | post (M10, M5d) | M10 merge |
| RQ-107 to RQ-109 victory rules | post (M9b, M14) | M9b merge; RQ-119 for RQ-109 |
| RQ-110, RQ-111 fire, smoke | post (M6, M7) | M6 merge |
| RQ-112, RQ-113 taught against discovered, retention | post, or a branch A pilot if room (25 to 37 h) | chest definition of done (May) |
| RQ-114 supply and scarcity | W71 optional arm, not counted | W71 shows low chest use, or the owner asks |
| RQ-115 to RQ-117 sharing, commitment, specialisation | post (M10; M5c, M5d; M6) | the milestone's merge |
| RQ-118 adaptation to change | post (M6, M9b) | M6 merge |
| RQ-119 diversity measure | offline, no compute, T8; lane-days not budgeted | after RQ-094 data |
| RQ-120 persistent health beliefs | the pending belief study (design A or B) | owner's review of B0 to B4 |

### 12.5 PyTorch: stages A, B and D scheduled; objective C shown as a proposal

The owner approved the staged approach in principle: correctness and benchmarking first; the comparability study is not
authorised and only its proposal is scheduled (night entry, item 3; evening entry, item 5). NumPy stays the historical reference.
- **Engineering (objectives A, B, section D): 26.5 lane-days, about 12 h expected and 18 h conservative** (PYTORCH_BACKEND_PLAN
  section 16). Split by the plan's own P0-slice advice (stages 1, 2, 3, 5, 8 and minimal 7 and 9, 13 to 15 lane-days): E07 is raised
  from 5 to 8 to 13 to 15 lane-days (P0); the other 11.5 to 13.5 lane-days (stages 4, 6, 10, 11 and the rest of 7 and 9) are E18 (P1).
  This answers OD-1 as the plan states (PyTorch as an optional backend); the owner approval of the dependency (OD-6) is still
  to be confirmed. Machine hours by stage from the plan's table: W67 (P0) stages 1, 2, 3, 5, 7, 8, 9 = 2.1 h and 3.3 h; W68
  (P1) stages 4, 6, 10, 11 = 10.1 h and 14.6 h. The sum, 12.2 h and 17.9 h, rounds to the plan's 12 and 18. Stage 9 is counted
  in full in W67 although only a minimal version is in the P0 slice (assumption, conservative).
- **Design 2, stage C1: proposal awaiting approval, 78 h expected and 115 h conservative (74 runs, 37 pairs), not committed
  capacity (W70).** It is not in any total. It would be P1 on the plan's own advice, needing April room; C2 and C3 (104 h and
  153 h more) only if C1 concludes equivalent. Effect if the owner approves C1: P0 + P1 conservative demand 1,986.3 + 115 = 2,101.3 h
  against 1,632 h (469.3 h over); expected 1,337.9 + 78 = 1,415.9 h against 2,176 h (760.1 h spare). April's conservative room
  after the changes here is 79.2 h, less than C1's 115 h, so C1 would displace another P1 package; the plan's statement
  that C1 fits April (142 h) predates W63.
- Cross-backend claims (that a Torch result confirms or extends a NumPy-validated recipe: W31, W50 and any Torch W49 or W63
  arm) are not made without objective C. Torch architecture runs are labelled as Torch results.

### 12.6 Coursework delta

Applied as stated by the audit: W62, E17, small additions; P0 647.1 / 955.0 becomes 648.2 / 957.0 h; P0 lane-days +7, P1 +10,
all tiers +17 (the 17 in E17 and the small additions). Phase 2 (original course materials) is pending the owner's grant of the
dedicated local folder; its results may add packages and are not anticipated here.

### 12.7 Tier totals (recomputed)

Base values from section 4.3 (647.1 / 955.0; 622.3 / 930.2; 406.9 / 592.5). Each step is a hand-checkable sum.

| Step | P0 exp / cons | P1 exp / cons | P2 exp / cons |
|---|---|---|---|
| Base (section 4.3) | 647.1 / 955.0 | 622.3 / 930.2 | 406.9 / 592.5 |
| Coursework W62 | +1.1 / +2.0 | +0.3 / +0.5 | |
| W63 reduced pool study | +42.4 / +62.4 | | |
| W49 reduced to the grid (42.0 / 62.0 to 25.4 / 37.4) | | -16.6 / -24.6 | |
| W64 RQ-097 | +1.1 / +1.6 | | |
| W30 golden coverage (RQ-056) | +1.1 / +1.6 | | |
| W67 / W68 PyTorch engineering checks | +2.1 / +3.3 | +10.1 / +14.6 | |
| W66 U2g-stale (conditional) | | +10.9 / +16.2 | |
| W69 RQ-063 follow-on (conditional) | | +8.5 / +12.5 | |
| W65 RQ-099 | | | +1.1 / +1.6 |
| Subtotal (first reconciliation) | 694.9 / 1,025.9 | 635.5 / 949.4 | 408.0 / 594.1 |
| W71 chest study (approved) | +26.5 / +39.0 | | |
| W48 folded into W71 | | -19.0 / -28.0 | |
| **New totals** | **721.4 / 1,064.9** | **616.5 / 921.4** | **408.0 / 594.1** |
| Change from base | +74.3 / +109.9 | -5.8 / -8.8 | +1.1 / +1.6 |

Non-additive reading of W49 (grid dropped or absorbed): P1 is 616.5 - 25.4 = 591.1 h expected and 921.4 - 37.4 = 884.0 h
conservative; all tiers 1,720.5 and 2,543.0 h; P0 + P1 1,312.5 and 1,948.9 h.

**Superseded 2026-12-26 late.** The "New totals" row is replaced by section 13.1: P0 755.3 / 1,114.8, P1 607.6 / 908.2, P2 408.0 / 594.1. The non-additive reading no longer applies.

All tiers (additive base case): 721.4 + 616.5 + 408.0 = 1,745.9 h expected; 1,064.9 + 921.4 + 594.1 = 2,580.4 h conservative.
Lane-days, low and high ends:
- P0: 217 to 309, plus 2 (B-24), plus 1 (M2 growth, B-05), plus 8 to 11 (chest engineering moved from P1) = 228 to 323.
- P1: 130.5 to 190.5, less 8 to 11 = 122.5 to 179.5.
- P0 + P1: 228 + 122.5 = 350.5 and 323 + 179.5 = 502.5 (the move does not change it).
- All tiers, with P2's 65 to 97: 415.5 to 599.5. W66 and W69 are counted although conditional.
- Three lanes (363): P0 alone is 63 to 89 percent; P0 + P1 is 97 to 138 percent. Two lanes (242): P0 fits at the low end only.

*(2026-12-26 late: these lane-day sums are superseded by section 13.4.)*

### 12.8 Capacity check

Capacity: 170 days x 16 h = 2,720 h expected, x 12 h = 2,040 h conservative. The 20 percent reserve is applied once, on the capacity
side: 2,720 x 0.8 = 2,176 h and 2,040 x 0.8 = 1,632 h. Demand carries no reserve.

| Demand | Against 1,632 h (conservative) | Against 2,176 h (expected) |
|---|---|---|
| P0 | 1,064.9: fits, 567.1 h spare (52.2 percent of gross 2,040) | 721.4: fits, 1,454.6 h spare (26.5 percent of gross 2,720) |
| P0 + P1 | 1,064.9 + 921.4 = 1,986.3: **354.3 h over** | 721.4 + 616.5 = 1,337.9: fits, 838.1 h spare; conservative demand 1,986.3 against expected capacity, 189.7 h spare |
| P0 + P1, non-additive W49 | 1,948.9: **316.9 h over** | 1,312.5: fits, 863.5 h spare; 1,948.9 leaves 227.1 h spare |
| All tiers | 2,580.4: **948.4 h over**; non-additive 2,543.0, 911.0 h over | 1,745.9: fits, 430.1 h spare; conservative demand is 404.4 h over |

**P0 + P1 conservative overrun, before and after.** Base roadmap 253 h; first reconciliation 343.3 h (1,975.3 h); now 354.3 h
(1,986.3 h). The approved chest study raises it by 11.0 h (39.0 added to P0, 28.0 of W48 removed from P1); if W48 has non-chest work
that survives, the rise is 39.0 h and the overrun 382.3 h. B-24 adds no machine hours. If the owner also adopts belief design B the
overrun is 361.2 to 404.2 h (12.4).

*(2026-12-26 late: the overrun is now 391.0 h; section 13.1.)*

**W49 alternative from the briefing** (replace the 24-run grid with the conditional 8-run W26 extension; not adopted): P1
616.5 - 25.4 + 12 = 603.1 h expected, 921.4 - 37.4 + 18 = 902.0 h conservative, P0 + P1 1,966.9 h (334.9 h over). At 16.5 / 24.2 h:
P1 607.6 / 908.2, P0 + P1 1,973.1 h (341.1 h over).

*(2026-12-26 late: a screen replaced the grid, with different triggers from the briefing's extension. Its planning price is 16.5 / 24.2 h.)*

Calendar. P0 by month (conservative, expected): January 222.4 and 151.5; February 289.8 and 194.7; March 304.9 and 206.9; April 208.8
and 141.8; May 39.0 and 26.5 (W71); sum 1,064.9 and 721.4. Room for P1 at conservative capacity after the reserve: January 123.2,
February -21.0, March -7.3, April 79.2, May 297.6 - 39.0 = 258.6. Usable: 123.2 + 79.2 + 258.6 = 461.0, less 28.3 drawn in February
and March, = 432.7 h (was 471.7). P1 conservative 921.4 h leaves 488.7 h (53 percent) that does not fit; non-additive 884.0 h leaves
451.3 h. At expected capacity the room is 1,301.9 - 26.5 = 1,275.4 h against 616.5 h. P1 stays ordered by 6.3 (without W48); W66 and
W69 slot after W34, W49 after W50. The P0 conservative load 1,064.9 h is within the T11 line of 1,306 h.

*(2026-12-26 late: April P0 is 258.7 / 175.7 h and the usable P1 room is 382.8 h; section 13.6.)*

Overcommitment, stated plainly. At the conservative basis the plan is over: P0 + P1 by 354.3 h (22 percent of the plannable 1,632 h),
and the engineering band exceeds three lanes at its upper end (P0 + P1 at 350.5 to 502.5 lane-days against 363; P0 alone 228 to
323 is 63 to 89 percent of 363 and above the two-lane 242 at its upper end). The first P1 packages to give way remain the tail of 6.3;
W41, W42 to W46, W51 and W68's benchmark part are at risk by id. The approved chest moves more work into P0 and into May, where a
late chest milestone (one lane) would leave W71 little float before the May 31 last launch. *(2026-12-26 late: the one-lane reason is superseded; a late chest milestone remains a risk to W71.)*

### 12.9 Unresolved

1. W49 versus W63 pricing (12.2, 12.7, 12.8): the old W49 (42.0 / 62.0 h) covered pool and grid together and A.8 gives all of it to the
   pool study. Base case is additive (grid kept as W49 at 25.4 / 37.4 h); the non-additive reading drops the grid. The owner decides whether
   the grid is wanted; both totals are shown.
2. RQ-096 has no cost; RQ-075's A.8 price exceeds W33 by 3.7 h and 5.4 h.
3. Lane-days of A.8 route-backs not listed as E packages (RQ-010 0.5, RQ-030 0.5, RQ-031 3, RQ-033 0.5, RQ-036 3, RQ-038 1,
   RQ-039 0.5, RQ-041 4, RQ-044 4, RQ-049 1, RQ-060 5 beyond E20, RQ-067 3, RQ-071 1.5, RQ-075 1, RQ-088 3) are assumed inside E04, E06,
   E12, E14 and the experiment pipeline; not added, to avoid double counting. If they are extra, P0 + P1 lane-days rise by up to about 30.
4. Awaiting the owner: rest of option P, the belief study design, options Q and R, B-25 to B-32, B0 to B4 definitions (12.4). W71
   covers W48's S19, S20 and S23 but not S21 (theft) or S22 (sharing); W72 carries those as a route-back outside the totals, reviewed when M4b or M10 is scheduled.
   *(2026-12-26 late: item 1 is closed by the screen. In item 4, option P, design B and the standing of Q and R are decided; B-25 to B-32 and the contents of Q remain open.)*
5. Track and milestone-kind assignments (12.1, 12.2) are proposals; E17's split across T1 and T12 is not done.
6. P2 engineering is not allocated to tracks; coursework phase 2 may add packages.
7. W63's precision at 8 seeds per arm is now recorded in 12.2 (screening scale; recompute if the primary outcome changes); PyTorch objective C is not authorised. The W66 trigger is
   already registered (EXP6G_MECHANISM_DESIGN.md trigger box, conditions (a) to (e)); nothing is left to write, only to evaluate it
   once at the stage 1 analysis.
8. Section 12 was fact cross-checked on 2026-12-26 (PASS WITH FIXES: every tier total, track sum and capacity figure recomputed;
   the six fixes, W49 readings, W66 trigger, option P wording, W69 tier flag, supersession pointers and status line, applied).
9. W61 still depends on W49 (section 4.2). If the owner drops W49, W61 is rerouted to W63, as BRIEFING_W49_GRID.md says it should be, and
   is not blocked by the drop. RQ-049, RQ-064 and RQ-100 now route to W63 and no longer name W49.
   *(2026-12-26 late: section 13.2 reroutes this dependency; the grid is replaced by the W49 screen, the interaction
   question is RQ-124, and W61 routes to W63.)*
   RQ-120 records designs A and B in design_options; its compute still shows A.
10. The second-pass edits of section 12 were fact cross-checked on 2026-12-26 and the fixes applied.

## 13. Reconciliation after the owner's decisions of 2026-12-26 (late)

Status: PROPOSAL, same standing as the rest of this page. The decisions themselves are the owner's; the schedule and
arithmetic are the lead's. Sources: [RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md), the entry "decisions on the three
briefings"; [PARALLEL_ENGINEERING_PLAN.md](PARALLEL_ENGINEERING_PLAN.md) (the "plan"); [W49_SCREEN_SPEC.md](W49_SCREEN_SPEC.md);
[BELIEF_STUDY_DESIGN_B.md](BELIEF_STUDY_DESIGN_B.md); [BRIEFING_OPTION_P.md](BRIEFING_OPTION_P.md). Where this section
differs from an earlier one, this section is current. No run was made.

Terms. A **lane** is one agent working on one branch in its own worktree (a separate working copy of the repository). A
**lane-day** is one working day of one lane. **Plannable capacity** is gross machine capacity less the 20 percent reserve:
2,176 h expected, 1,632 h conservative. **P**, **Q** and **R** are the committed, preferred and stretch simulator scopes.

### 13.1 Tier totals in machine hours

| Step | P0 exp / cons | P1 exp / cons | P2 exp / cons |
|---|---|---|---|
| Section 12.7 | 721.4 / 1,064.9 | 616.5 / 921.4 | 408.0 / 594.1 |
| W73 belief study, design B (32 runs) | +33.9 / +49.9 | | |
| W49 grid removed | | -25.4 / -37.4 | |
| W49 screen added (planning price) | | +16.5 / +24.2 | |
| **Now** | **755.3 / 1,114.8** | **607.6 / 908.2** | **408.0 / 594.1** |

- P0 + P1: 755.3 + 607.6 = **1,362.9 h** expected; 1,114.8 + 908.2 = **2,023.0 h** conservative.
- All tiers: 1,362.9 + 408.0 = **1,770.9 h**; 2,023.0 + 594.1 = **2,617.1 h**.
- **Conservative overrun:** 2,023.0 - 1,632 = **391.0 h** (24 percent of plannable). The same figure by steps: 354.3 (before)
  - 37.4 (grid out; 316.9) + 49.9 (belief study) + 24.2 (screen) = 391.0.
- At the screen's flat price (8.5 / 12.5 h): P1 599.6 / 896.5, P0 + P1 1,354.9 / 2,011.3, overrun 379.3 h.
- At expected capacity: P0 + P1 leaves 813.1 h, all tiers leave 405.1 h. Conservative P0 + P1 demand against expected
  capacity leaves 153.0 h; conservative all-tier demand is 441.1 h over it.
- P0 alone fits: 1,114.8 h is 517.2 h under plannable conservative capacity and under the 1,306 h line of trigger T11.
  The second half of T11 fires (P0 + P1 is over 1,632 h), so the owner should confirm the order of 13.8.

*(2026-12-26, possible double count: W47 (P1, 43 h) still includes "noise belief models", which W73 (P0) now carries. To
resolve it, remove W47's belief-model portion when its design is frozen. That portion is unpriced, since W47 has no
breakdown, so the totals above keep all of W47.)*

Not in any total: the scripted belief screen (at most 4 h, about 2 h estimated); trained follow-up arms it may promote
(16 runs, 17.0 / 25.0 h); the W49 confirmatory study (64 to 80 runs, about 100 to 125 / 147 to 184 h); two default runs if
the screen needs the commit check (about 3.1 / 4.6 h); W70, W72 and the chest scarcity arm.

### 13.2 W49: the screen and what stays open

The screen crosses a memoryless network with a GRU (a recurrent network) and observation noise off with on. It has 8 new
runs and reuses 8 from W26. Its eligibility trigger reads no W26 outcome: W26 has completed its registered runs, the GRU
passed its implementation and behaviour-neutrality gates, the noise flag is merged and validated by May 15, the backend and
observation layout match the reused cells (otherwise the weaker fresh-seed layout), and a launch slot exists by May 31.
The reused runs make the interaction estimate share data and error with W26's architecture comparison (correlation about
-0.71 under equal, independent variances), so the two are never combined as independent evidence, and the screen is never
called a replication. **W26's design must state before launch that
it runs both architectures on seeds 47 to 50 with one backend.** A result that does not meet the criteria is inconclusive,
not evidence of no interaction.

| Grid question kept | Where it stands |
|---|---|
| RQ-093 memory, recurrence, attention | Screen covers GRU only; W26 and W58 carry the rest |
| RQ-120, partial observability and perception accuracy | W73; the screen noises one quantity |
| RQ-091 observation noise | W24 (as a regulariser) |
| RQ-125 world noise against agent memory | Screen and W73 each cover one side |
| RQ-126 temporal attention | Not tested by the screen; W58 |
| RQ-127 environmental generalisation by architecture | Not tested by the screen |
| RQ-118, RQ-065, RQ-017 environmental generalisation | Not tested by the screen; W04, W61, W63 |
| Architecture-by-environment interaction (MX-S43), RQ-124 | Screen, then the escalation below |

Escalation: if the estimated interaction ratio is at least 1.5 (or at most 0.67) and its 80 percent interval excludes no
effect, a fresh-seed 2 x 2 confirmatory study of 64 to 80 runs is proposed to the owner (P2, deferred, review trigger in
13.9). W61 no longer waits on the grid; it routes to W63.

### 13.3 Simulator scope: P, Q, R

| Scope | Standing | Content | Lane-days at three lanes | In totals |
|---|---|---|---|---|
| P | Committed, P0 | M0, M1, M2, M8, M12, minimum chest (M4a, M5a, sponsor container), B-24 risk, M9, M11 | 34 to 59, plus 3 to 5 contract days | Yes |
| Q | Committed (core Q, approved 2026-12-26) | P plus M5b (damage, abandonment, move cost) and M5c (permissions, knowledge) | 8 to 13 more | Yes |
| R | Stretch | M10 alliances; M6 climate; M7a fire and cooking; M7b smoke and cover | 23 to 51 more | No |

The committed figure replaces 29 to 39. Base work is 26 to 37; three-lane overhead (15 to 30 percent per extra lane) gives
26 x 1.3 = 34 and 37 x 1.6 = 59. M4b (give, steal, death drops), 1 to 2 lane-days formerly "if room" in E12's P1 part,
leaves the totals and follows R.

| R item | Objectives kept | Depends on |
|---|---|---|
| M10 alliances, dissolution, sharing | RQ-104, RQ-106, RQ-115, RQ-116 | M2, M4a, M5c |
| M6 climate and regions | RQ-117, RQ-118 | M0, M1 |
| M7a fire and cooking; M7b smoke and cover | RQ-110, RQ-111 | M6; smoke needs fire |
| M5d changeable locks (see below) | RQ-105 | M5c, M1 |
| M9b victory rules (see below) | RQ-107, RQ-108, RQ-109 | M9, M10, M11 |

**Where locks and victory rules sit.** M5d and M9b are beyond R (stretch), in the plan and in the
decision table of SIMULATOR_V2_DECISIONS.md. They are listed here so neither is lost. With them, R's increment is about 33 to
70 lane-days instead of 23 to 51 (base 58 to 89 for everything, times 1.3 and 1.6, less Q's 42 to 72).

**Contents of Q: decided (reading A), 2026-12-26, end of day; see section 14.** The comparison is kept for the record.

| Reading | Q contains | Base lane-days | Three-lane lane-days (increment over P) | P0 + P1 lane-days |
|---|---|---|---|---|
| A (decisions page, plan) | M5b, M5c | 32 to 45 | 42 to 72 (8 to 13) | 366.5 to 540.5 |
| B (the owner's wording read as inclusion) | A plus M10, M5d, M9b, M6, M7a, M7b | 58 to 89 | 75 to 142 (41 to 83) | 399.5 to 610.5 |

**Recommendation: reading A as Q's core, then add M10, M5d, M9b, M6 and M7 one at a time, in that order, only when a lane
and its review time are free.** Reason: the plan rates Q feasible with moderate confidence and R not feasible as research
(high case ends June 11, after the May 15 design cutoff; no R study is priced). Reading B (610.5 lane-days at the high end) exceeds the nominal 605
lane-days of five lanes. **[Decided: reading A; the other items are modular extensions]**

Order with three lanes (plan, section 2.2): contracts and M0; then M1, M2, M4a, M8, M9; then B-24, M5a, sponsor container,
M11, M12 (P complete); then M5b and M5c (Q complete); then R pieces, and only if Q is merged by April 15. P's critical path
(the longest chain that must run in order) is 14 to 20 lane-days, Q's 19 to 27. Three-lane finish dates, high case: P
March 29, Q April 22.

### 13.4 Engineering effort against capacity

| Tier | Section 12 | Change | Now |
|---|---|---|---|
| P0 | 228 to 323 | less E12's 23 to 32, plus 34 to 59, plus 3 to 5 | **242 to 355** |
| P1 | 122.5 to 179.5 | less E12's 6 to 7, plus Q's 8 to 13 | **124.5 to 185.5** |
| P0 + P1 | 350.5 to 502.5 | sum | **366.5 to 540.5** |
| All tiers (P2 65 to 97) | 415.5 to 599.5 | sum | 431.5 to 637.5 |

The plan's figures agree with this roadmap's own tables: E12 was 23 to 32 in P0 and 6 to 7 in P1, and both sums above
reproduce. One overlap: P2's 65 to 97 already names M3, M6, M7 and M10, so R's lane-days are not added to the last row.

| Demand | Two lanes (242) | Three lanes (363) | Five lanes (605) |
|---|---|---|---|
| P0, 242 to 355 | 100 to 147 percent | 67 to 98 percent | 40 to 59 percent |
| P0 + P1, 366.5 to 540.5 | 151 to 223 percent | 101 to 149 percent | 61 to 89 percent |
| All tiers, 431.5 to 637.5 | 178 to 263 percent | 119 to 176 percent | 71 to 105 percent |

The plan is three concurrent simulator lanes and about five implementation lanes in all, plus independent reviewers. The
demand figures carry three-lane overhead; a two-lane plan would charge a little less. Five lanes is 605 **nominal**
lane-days (121 weekdays x 5). It is not shown to be usable: the plan itself assumes a lane advances on 40 to 70 percent of
days, and the lead's review time (5 to 12 h a week for the simulator lanes alone) is unmeasured. Check both at the end of
January and February.

### 13.5 Engineering capacity is not compute capacity

Experiments still run one at a time on one laptop, with the 210 s cooldown and thermal holds. More lanes change who can
write and review code. They add no machine hours and remove none from the totals of 13.1. Heavy tests and benchmarks run
only between experiments; the plan's quiet windows (about 4 h a week, roughly 90 h to June 14) come out of the 20 percent
reserve. A running experiment stays on its frozen commit in its own worktree. A feature with no experiment is recorded as
"built, not evaluated".

### 13.6 Projected and actual machine occupancy

Hours, expected / conservative. P0 includes W73 in April. P1 is not assigned to months; its column is the room left.

| Period | Plannable, conservative | P0 projected | Room for P1, conservative | Actual |
|---|---|---|---|---|
| Before December 27: 6F stage 1 | outside the window | | | 64.74 elapsed |
| Before December 27: 6F stage 2 | outside the window | | | 16.97 elapsed |
| January (from December 27) | 345.6 | 151.5 / 222.4 | 123.2 | |
| February | 268.8 | 194.7 / 289.8 | -21.0 | |
| March | 297.6 | 206.9 / 304.9 | -7.3 | |
| April | 288.0 | 175.7 / 258.7 | 29.3 | |
| May | 297.6 | 26.5 / 39.0 | 258.6 | |
| June 1 to 14 | 134.4 | reruns only, under 40 | no new launches | |
| Total to May 31 and June | 1,632 | 755.3 / 1,114.8 | | |

Usable P1 room at conservative capacity: 123.2 + 29.3 + 258.6 - 28.3 = **382.8 h** (was 432.7; less W73's 49.9). P1 needs
908.2 h, so **525.4 h (58 percent) does not fit**. At expected capacity the room is 1,275.4 - 33.9 = 1,241.5 h against
607.6 h, and everything fits. The actual column is filled from run ledgers at each month-end
([COMPUTE_BUDGET.md](../COMPUTE_BUDGET.md) sections 6.7 and 6.8 hold the two entries above).

### 13.7 Required, desired and stretch, by kind of work

One label per package, its main one. Implementation: code and its correctness checks. Exploratory: estimates, no claim
of confirmation. Confirmation: prospectively registered with a frozen analysis. Replication: a finding repeated on fresh
seeds. Generalisation: performance outside the training conditions. Section 12.2 keeps the finer tags.

| Label | Required (P0, 36) | Desired (P1, 24) | Stretch (P2, 11; R) |
|---|---|---|---|
| Implementation | E packages of P0; simulator P; W02, W30, W62, W64, W67 | E packages of P1; Q (M5b, M5c); W62, W68 | W65; R milestones |
| Exploratory | W01, W03, W05 to W13, W15 to W18, W20 to W27, W29, W63, W71, W73 | W32 to W34, W37, W40 to W47, W49, W51, W66, W69 | W52 to W60 |
| Confirmation | W14, W19 | W31, W36, W39 | none |
| Replication | none | W35, W38, W50 | none |
| Generalisation | W04, W28 (the flagship) | none as main label (W38 and W50 also test it) | W61 |

W62 is counted once in P0 and once in P1. Confirmation and replication rules: a screen never confirms; a confirmation
uses fresh seeds and a frozen analysis; a replication runs both arms on its own seed block; the 40 h
confirmation-and-replication reserve stays inside the 20 percent reserve and P1. An exploratory result that matters is
labelled exploratory until W14, W31, W35, W36 or a new registered study carries it.

The **flagship agent (W28) stays P0**, 67.6 / 99.6 h.

### 13.8 Order of work under the conservative shortfall

The shortfall sets order and priority. It deletes no objective.

1. Owner decisions, the simulator contracts, the 6G gates and the W08 reference arm.
2. The P0 critical path: W13, W14, W09, W11, W12, recipe freeze, W28. The rest of P0 by month.
3. Simulator P (engineering, in parallel), then W73 in April and W71 in May.
4. P1 machine hours in the order below: confirmation and replication first.
5. Simulator Q as engineering in parallel; its studies are not priced.
6. R and P2, only if capacity and review time remain.

| Order | Package | Conservative h | Cumulative | Fits in 382.8 h |
|---|---|---|---|---|
| 1 | W31 | 37.4 | 37.4 | yes |
| 2 | W38 | 12.6 | 50.0 | yes |
| 3 | W35 | 33.1 | 83.1 | yes |
| 4 | W36 | 35.0 | 118.1 | yes |
| 5 | W39 | 12.5 | 130.6 | yes |
| 6 | W37 | 10.0 | 140.6 | yes |
| 7 | W33 | 25.8 | 166.4 | yes |
| 8 | W34 | 20.0 | 186.4 | yes |
| 9 | W66 (conditional) | 16.2 | 202.6 | yes |
| 10 | W32 | 37.4 | 240.0 | yes |
| 11 | W50 | 37.4 | 277.4 | yes |
| 12 | W47 | 43.0 | 320.4 | yes |
| 13 | W49 screen (conditional) | 24.2 | 344.6 | yes |
| 14 | W69 (conditional) | 12.5 | 357.1 | yes |
| 15 | W68 | 14.6 | 371.7 | yes |
| 16 | W62, P1 part | 0.5 | 372.2 | yes |
| 17 | W40 | 100.4 | 472.6 | no (partly) |
| 18 to 23 | W41, W51, W45, W42, W43, W44 | 109.2, 25.0, 50.0, 50.0, 98.4, 71.0 | 876.2 | no |
| 24 | W46 | 32.0 | 908.2 | no |

W40 to W46 and W51 are "scheduled, at risk" (W40 is newly at risk). A package not launched by May 15 moves to section 9
with the reason "calendar". Section 12.2 calls W47 "first in the P1 order after W31 and W38" W47 is third in 12.2, 11th in
6.3 and 12th here (W66 shifts it); the 13.8 order governs, and W47 fits either way.

### 13.9 Review triggers for deferred work

The lead checks each on its date and reports the result, including "condition not met". Dates are proposals.

| Deferred item | Condition | Review by |
|---|---|---|
| W49 screen, if not run | Which of its trigger conditions failed; not evidence about the interaction | May 15 |
| W49 confirmatory 2 x 2 (64 to 80 runs), and any 3 x 2 (96 to 180) | Screen meets the escalation rule of 13.2, a cell has 2 or more censored runs, or observed SD above 0.45 | June 8; goes to the owner review pack |
| Trained B2 or B3 arms | Scripted screen meets all six promotion criteria | May 15 |
| B5 to B7 (M3) | W73 shows an effect of an update rule | June 14 |
| N-time prior (RQ-122) | A rule exists that reads it | June 14 |
| Learned beliefs B8, B9 (M13) | M2 merged and W73 analysed | June 14 |
| Q: M5b, M5c | B-25, B-26, B-28 answered and M5a merged | February 15 |
| M10 | Q merged | April 15 |
| M6 | P merged by March 31 and lane A free | March 31 |
| M7a, M7b | M6 passes its family review | May 15 |
| M5d | M5c merged, and a study that separates endowed from learned ability | April 15 |
| M9b (modes 2 to 4) | M10 and M11 merged | May 15 |
| M14 learned Gamemakers | M9b merged | June 14 |
| M4b and W72 theft and sharing | M4b or M10 scheduled | April 15 |
| W70 PyTorch stage C1 (78 / 115 h) | Owner approval; April now has 29.3 h of room, so it would need May and displace P1 | April 1 |
| Chest scarcity arm (10 runs, 10.6 / 15.6 h) | W71 shows low chest use, or the owner asks | May 31 (last launch) |
| Stocked sponsor chests (5 runs); flagship tiers T3b, T3c | Chest meets its definition of done; T3c also needs M6 | May 1 |
| W27 independent-attributes control (12 runs) | W27's four cells lack it at design review | March 1 |
| W52 to W61, W65 (P2) | P0 on track and expected-basis room confirmed by actual hours | April 30 |
| Concepts of section 9.1, questions of 9.2, RQ-101 to RQ-120 rows of 12.4 | The route-backs of 12.3 and the milestone triggers above | June 14 |
| Coursework phase 2 | The owner's local folder exists | February 1 |

### 13.10 Not done here

No run, test or benchmark. No new estimate of per-run hours or lane-days: all are from the sources above. RQ-121 to
RQ-128, H-145 and H-146 were added or amended on 2026-12-26. Cross-checked 2026-12-26 (pass with fixes, fixes applied).

## 14. Capacity after the owner's decisions of 2026-12-26 (end of day)

Status: PROPOSAL. The hour figures of 14.1 to 14.6 are superseded by 14.7 (2026-12-28). The decisions are the owner's; the options below are not decided. Where this differs from section 13,
this section is current. No run was made. Priority stays with experimental integrity, independent replication, the flagship
agent and the manuscripts. No statistical standard (seeds, controls, confidence intervals, frozen analyses, reviews) is
lowered to meet June 14.

**Status 2026-12-27 (owner).** Neither option A nor option B of 14.6 is chosen; both are preserved as contingency plans.
Actual machine utilisation, engineering throughput and remaining projected costs are reassessed monthly, with a formal
decision checkpoint on April 30, or earlier if the critical path becomes threatened. Priority order: the flagship agent,
confirmation, replication and manuscript evidence. Cheaper substitutes are evaluated by the evidence they actually provide,
and are never treated as equivalent to full experiments.

### 14.1 Forecast

| Quantity | Expected | Conservative |
|---|---|---|
| P0 | 755.3 h | 1,114.8 h |
| P1 | 607.6 h | 908.2 h |
| P0 + P1 against plannable (2,176 / 1,632 h) | 1,362.9 h, 813.1 spare | 2,023.0 h, **391.0 over** |
| P1 against usable room after the calendar | 607.6 of 1,241.5 h, fits | 908.2 of 382.8 h, **525.4 does not fit** |

**Superseded 2026-12-28 by 14.7** (kept as the record).

The two conservative figures differ by 134.4 h (525.4 - 391.0). That is June's plannable capacity, which the plain sum
counts and the calendar cannot use for new launches. An option closes the gap for real only if P1 falls to 382.8 h, not
merely P0 + P1 to 1,632 h.

The W13 and W14 hours assume the wall-clock design. The scientific cap that replaces it (owner decision, item 1) is not yet
fixed, so recompute 68.1 / 99.7 h and 43.5 / 62.8 h when the 6G design is frozen.

**Engineering.** Core Q is committed, so committed lane-days are P0's 242 to 355 plus Q's 8 to 13 = **250 to 368**. That is
69 to 101 percent of three lanes (363) and 41 to 61 percent of five (605). Q was already inside P1, so P0 + P1 stays 366.5
to 540.5. Q's studies are not priced in machine hours. The modular extensions are outside every total.

**Occupancy, projected against actual.** Projections are in 13.6. Actual inside the window: none, because the window opens
December 27. Before it: 64.74 h (6F stage 1) and 16.97 h (6F stage 2). Fill the actual column from run ledgers at each
month-end.

### 14.2 Critical path

| By | Must happen | For |
|---|---|---|
| January 10 | OD-1, OD-2, OD-3 answered | E07, two-policy results, 6G |
| Before W13 launches (January) | 6G scientific cap independently reviewed and design frozen; reproducibility gates passed; W08 done | W13, W14, recipe |
| January 31 | W13 running or analysed; W01 gate reported | W14, W11, W12 |
| February 15 | B-25, B-26, B-28 answered (Q); E03, E05, E06 merged | Q, W06 |
| End of February | W09 analysed; 6G promotion decision | recipe |
| March 1 | M1 merged | W27, P's chain |
| March 10 | E07, E08 merged | W26 |
| March 31 | First v2 release candidate (M0, M1, M2, M8, M12) | W73, flagship tiers |
| April 15 | W26 finished; M12 merged | W49, W28 |
| April 20 | Recipe frozen on W09, W11, W12, W14 | W28, W31 |
| April 21 to May 20 | W28 flagship (67.6 / 99.6 h); W31 under way | flagship, manuscripts |
| May 1 | Chest milestone merged | W71 |
| May 15 | Last study design | all |
| May 31 | Last launch; W31, W35, W36, W38 launched earlier in the 13.8 order | replication |
| June 5 / June 8 | Data freeze / analysis freeze | manuscripts |
| June 9 to 14 | Results pages, cross-checks, synthesis (E16), candidate manuscripts | S19-12, S19-14 |

Manuscripts rest on W09 to W14 and W31. The flagship rests on the recipe freeze, so a slip in W13, W14, W09, W11 or W12
moves W28 day for day.

### 14.3 Inexpensive retrospective, scripted or evaluation-only alternatives

Each is capped at 10 percent of the trained package's conservative hours. P0 fits (517.2 h spare), so none is offered for a
P0 package. Where a screen is already inside W06 or W05 (P0) its marginal cost is zero; the arithmetic still charges the cap.
An alternative never replaces the trained question; that question stays registered.

| WP (cons h) | Alternative, cap | Can establish | Cannot establish |
|---|---|---|---|
| W40 (100.4) | W06 imitation screen of the optimisers, 10.04 | Which optimisers fit the teacher data faster or better | Any effect on PPO learning |
| W41 (109.2) | W06 screen; noise applied to saved champions in games, 10.92 | Supervised overfitting effects; robustness of existing policies | What regularising during RL does |
| W42 (50.0) | W06 screen of activations and normalisers, 5.0 | Trainability on the imitation task | RL returns or stability |
| W43 (98.4) | Reanalysis of W16, W17, W25 and existing logs, 9.84 | Differences among methods already run | Anything about variants never run (DQN, auxiliary loss). Weakest substitute |
| W44 (71.0) | W05 feature ablation and W06 screen of engineered features, 7.1 | Whether champions use the information; supervised benefit | Whether memory or a CNN changes what RL learns |
| W46 (32.0) | Quantisation and early exit on saved champions, 3.2 | Play-strength loss against speed | LoRA, PEFT or distributed training |
| W51 (25.0) | W05 games-only pruning; existing docs/results/growth_* runs, 2.5 | Pruning tolerance; a description of earlier growth runs | Growth under the current recipe at matched seeds |
| W45 (50.0) | None: already analysis work | n/a | n/a |
| W37 (10.0) | Reanalysis of docs/results/batch_size and batch64, 1.0 | Direction of the batch effect in earlier runs | A matched-seed ladder under the current recipe |
| W32 (37.4) | Main effects from W11 and W12, 3.74 | Each factor alone | The patience by recovery interaction |
| W33 (25.8) | Post-hoc KL from W13 logs, 2.58 | An association | That a KL target changes outcomes |
| W47 (43.0) | Scripted screen of institutions, beside the belief screen, 4.3 | Effects on scripted play | Effects on learned policies |
| W49 (24.2) | W26 champions evaluated under noise, 2.42 | Robustness of policies trained without noise | The interaction in training. It shares W26's policies and is not independent of W26 |
| W34 (20.0), W66 (16.2), W69 (12.5) | None found: each needs new training | n/a | n/a |
| W31, W35, W36, W38, W39, W50 | **Not offered**: confirmation and replication | n/a | A retrospective or fixed-policy check is not a replication |

W39 and W38 are already gated by cheap analyses (W01's H-083 replay, W03's replay interval). If W49's alternative is run, it
runs after the trigger of the W49 spec is recorded.

### 14.4 Conditional expansion (runs only if the trigger fires)

| Package | Trigger | Hours, conservative |
|---|---|---|
| Deferred packages of 14.5, restored from the bottom of the ranking upwards | At the April 30 check, actual hours leave room, after the reserve, for the whole package before May 31 | per package |
| W14 freed hours to the next P1 package | No 6G arm promoted | frees 62.8 |
| W38 / W39 | Replay interval excludes 0.25 / H-083 replay ambiguous | 12.6 / 12.5 |
| W66 / W69 | Registered 6G trigger (a) to (e) / after the W29 report | 16.2 / 12.5 |
| W49 screen | Outcome-independent trigger of its spec | 24.2 |
| W49 confirmatory (64 to 80 runs) | Screen's escalation rule | about 147 to 184; owner approval |
| Trained B2 or B3 arms | Scripted screen meets its promotion criteria | 25.0 |
| Chest scarcity arm | W71 shows low chest use, or the owner asks | 15.6 |
| P2 (W52 to W61, W65) | April 30: P0 on track and actual hours confirm the expected basis | 594.1 |
| Modular extensions | Triggers in SIMULATOR_V2_DECISIONS.md | studies not priced |

Conditional packages already inside P1 (W49, W66, W69) return their hours if they do not fire: up to 24.2 + 16.2 + 12.5 =
52.9 h. The options below do not count on that.

### 14.5 Potential deferrals past June 14, smallest scientific cost first

The ranking is the lead's judgement.

| Rank | WP | Cons h | Cumulative | Scientific cost of deferring |
|---|---|---|---|---|
| 1 | W46 | 32.0 | 32.0 | No adaptation or efficiency results; nothing in the flagship or first manuscripts depends on them |
| 2 | W51 | 25.0 | 57.0 | Growth stays on earlier evidence; W05 keeps games-only pruning |
| 3 | W44 | 71.0 | 128.0 | Engineered memory and CNN untested in RL; W26 keeps the architecture core |
| 4 | W43 | 98.4 | 226.4 | Algorithm variants untested; W16, W17 keep the method comparisons |
| 5 | W42 | 50.0 | 276.4 | Activation and normalisation in RL untested beyond W21; W06 screen only |
| 6 | W41 | 109.2 | 385.6 | L1, noise and KL-penalty regularisers untested in RL; W24 keeps the core arms |
| 7 | W40 | 100.4 | 486.0 | Optimiser breadth lost; W23 keeps SGD with momentum and AdamW |
| 8 | W45 | 50.0 | 536.0 | Fewer mechanistic analyses for manuscripts; W05 and the 6G diagnostics remain |
| 9 | W47 | 43.0 | 579.0 | Attribute follow-ups and institutional baselines untrained |
| 10 | W32 | 37.4 | 616.4 | The owner's patience by recovery interaction is unanswered |
| 11 | W34, W33 | 45.8 | 662.2 | The 6G mechanism claim is narrower; this weakens a manuscript |

Not offered: W31, W35, W36, W38, W39, W50 (replication and confirmation), W28 (flagship) and any P0 package.

### 14.6 Two ways to close the gap (options, not decisions)

**Contingency plans, neither chosen (owner, 2026-12-27).**

**Option A, deferral only.** Defer ranks 1 to 8 (536.0 h). P0 + P1 = 2,023.0 - 536.0 = 1,487.0 h, 145.0 spare against 1,632.
P1 = 908.2 - 536.0 = 372.2 h against 382.8 of room: fits, 10.6 spare. (Ranks 1 to 7, 486.0 h, close the 391.0 but leave
P1 at 422.2 h, 39.4 over the calendar room.) These are the packages section 13.8 already puts at risk, plus part of W40.

**Option B, cheap alternatives for the seven breadth packages.** Ranks 1 to 7 become the alternatives of 14.3: 486.0 h of
training becomes at most 48.6 h (10.04 + 10.92 + 5.0 + 9.84 + 7.1 + 3.2 + 2.5), saving 437.4 h. P0 + P1 = 1,585.6 h, 46.4
spare: the 391.0 is closed. P1 = 470.8 h, still 88.0 over the calendar room. Adding the deferral of W45 and W47 (93.0 h)
gives 377.8 h, 5.0 spare. Option B gives partial answers for seven packages and loses W47's trained arms; option A keeps W47
and reports less on those seven. Alternatives that are evaluation-only can run in June if their designs are frozen by May 15
and the owner accepts evaluation after the launch cutoff; this page does not assume that.

In both options the trained questions move to section 9 with the reason "calendar", a review date and their 14.3 result if
any. Confirmation, replication, W28 and the manuscript evidence are untouched. If actual occupancy runs at the expected
basis (16 h a day), nothing needs deferring and 14.4 restores packages. Margins of 5 to 11 h are thin: W26 and W28 rest on
unmeasured cost factors.

Possible double count, not used above: W47 still includes belief models that W73 carries (13.1).

### 14.7 Recalculation with the measured diagnostic overhead (owner, 2026-12-28)

Sections 4.1 (68.1 / 99.7 h), 12 (the W66 and W13 bullets, 63.6 / 95.2 / 68.1 / 99.7 h) and 12.2 (the W13 and W14 rows) also carry pre-gate-4 figures; they are superseded by this section.

This subsection is current. Where it differs from 4.2, 13.1, 13.6, 13.8 or 14.1 to 14.6, those figures are superseded; they
are left in place as the record. No run was made: this is arithmetic on existing measurements and estimates. June 14, 2027
is the deadline; there is no lifetime compute cap. Options A and B stay contingencies; neither is chosen.

**Basis.**
- Diagnostic overhead: gate 4 (EXP6G_MECHANISM_DESIGN.md), mechanism level over off, n = 5 pairs per arm, early lessons
  only. Expected uses the mean: S64 1.210, S128 1.218, S128g 1.254, U2g 1.249. Conservative uses the upper 95 percent
  limit: 1.296, 1.258, 1.357, 1.332. Arms not measured (E2, E8, EV, P, KL, minibatch, dose, promoted arms) use 1.25 and
  1.357; that is an assumption. Arms with more or fewer optimizer steps per iteration may differ. Late lessons are unmeasured.
- Applied to the 6G packages only (W13, W14, W33, W34, W52, W66), which run at `instrument = "mechanism"`. The old 10
  percent allowance is removed first. Every other package keeps its figure: its diagnostics level is not fixed, and it is
  assumed to run at the level its unit cost was measured at (off). If all other P0 hours ran at mechanism level, P0
  conservative would rise by up to about 222 h (952.3 x 0.233; an over-estimate, because games-only work is in that sum).
- Run hours at level off are the design's (means of 6F, n = 8 per arm, and guesses for new arms); U2g is S128g times 1.131
  (measured, n = 5). Setup and final tournament: 0.1 h a run. Cooldown: 210 s (0.0583 h) a run.
- The 10 h safety stop (owner, 2026-12-28) is a ceiling and changes no estimate. A new diagnostics-off timing benchmark
  and any diagnostic speed-up are not priced; the 6G campaign (frozen before launch) keeps the overhead above.

**6G packages, old against new** (package hours: training, setup and cooldown; no holds or reruns).

| Package | Runs | Old exp / cons | New exp / cons | Of which diagnostic overhead | Setup | Cooldown |
|---|---|---|---|---|---|---|
| W13 stage 1 | 20 | part of 68.1 / 99.7 | 36.3 / 47.7 | 6.4 / 10.7 | 2.0 | 1.2 |
| W13 stage 2 | 25 | part of 68.1 / 99.7 | 50.1 / 74.7 | 9.2 / 18.6 | 2.5 | 1.5 |
| **W13 total** | 45 | **68.1 / 99.7** | **86.4 / 122.3** | 15.7 / 29.3 | 4.5 | 2.6 |
| **W14** (stage 3, one arm) | 36 | **43.5 / 62.8** | **56.5 / 77.7** | 9.4 / 16.8 | 3.6 (was not counted) | 2.1 |
| W33 (KL arm and 4 references) | 12 | 17.5 / 25.8 | 22.7 / 32.2 | 4.0 / 7.5 | 1.2 | 0.7 |
| W34 (minibatch and dose arms) | 16 | 13.5 / 20.0 | 18.2 / 26.1 | 3.1 / 6.2 | 1.6 | 0.9 |
| W66 (U2g-stale, conditional) | 8 | 10.9 / 16.2 | 16.6 / 21.8 | 3.1 / 5.1 | 0.8 | 0.5 |
| W52 (P2) | 24 | 56.4 / 83.0 | 72.6 / 104.5 | 13.8 / 26.5 | 2.4 | 1.4 |

W13 stage 1's conservative figure did not fit its 45 h launch budget (46.5 h of attempt time: 44.5 h training plus 2.0 h
setup); the owner raised the budget to 50 h on 2026-12-28, with 45 h kept as the escalation threshold
(EXP6G_MECHANISM_DESIGN.md section 8).

W34 has no per-arm breakdown, so its old hours are scaled as a whole (its conservative figure is assumed to hold the 10
percent allowance). W14 with two promoted arms and their stack (60 runs) is 91.8 / 132.5 h in training and cooldown, plus
6.0 h setup; it is not in the totals.

**Tier totals.**

| Demand | Old exp / cons | New exp / cons |
|---|---|---|
| P0 | 755.3 / 1,114.8 | **786.6 / 1,152.3** |
| P1 | 607.6 / 908.2 | **623.2 / 926.3** |
| P0 + P1 | 1,362.9 / 2,023.0 | **1,409.8 / 2,078.6** |
| P2 | 408.0 / 594.1 | 424.2 / 615.6 |
| All tiers | 1,770.9 / 2,617.1 | 1,834.0 / 2,694.2 |

**Capacity** now counts from December 28: 169 days, gross 2,028 h conservative (12 h a day) and 2,704 h expected (16 h),
plannable (80 percent) 1,622.4 and 2,163.2 h. It was 170 days, 1,632 and 2,176 h.

| Check | Old | New |
|---|---|---|
| P0 + P1 expected against plannable | 813.1 h spare | 753.4 h spare |
| P0 + P1 conservative against plannable | **391.0 h over** | **456.2 h over** (the demand is 55.6 h higher and capacity 9.6 h lower) |
| P0 conservative against plannable | 517.2 h spare | 470.1 h spare (under the T11 line) |
| P0 + P1 conservative against gross conservative | 17.0 h under | 50.6 h over |
| P1 usable room, expected / conservative | 1,241.5 / 382.8 h | 1,197.4 / 335.7 h |
| P1 that does not fit, conservative | 525.4 h | 590.6 h |

**Month by month, conservative.** P0 by month: January 245.0 (was 222.4; W13), February 304.7 (was 289.8; W14), March
304.9, April 258.7, May 39.0. Room for P1: January 91.0 (plannable now 336.0), February -35.9, March -7.3, April 29.3,
May 258.6. Usable: 91.0 + 29.3 + 258.6 - 43.2 = 335.7 h. Expected P0: January 169.8, February 207.7, others unchanged.

**Machine occupancy to June 14, P0 + P1.**

| Component, hours | Expected | Conservative | Basis |
|---|---|---|---|
| 6G training at diagnostics off | 146.7 | 196.6 | design run hours |
| 6G diagnostic overhead | 35.3 | 64.9 | gate 4, above |
| 6G setup | 11.7 | 11.7 | 0.1 h a run |
| 6G cooldowns | 6.8 | 6.8 | 117 runs x 210 s |
| All other packages (setup, cooldowns inside) | 1,209.3 | 1,798.6 | unchanged figures; at least 530 runs, so at least 31 h is cooldown |
| **Package total** | **1,409.8** | **2,078.6** | |
| Thermal holds | 0 | 37.7 | none recorded in 6F stage 2 (12 runs) or gate 4; conservative: one extra 210 s on each of at least 647 runs |
| Reruns and interruptions | 13.2 | 58.3 | no retry in 107 ledger cells, 6A to 6F stage 2; 1/107 and 3/107 (95 percent upper bound for none seen) of package hours |
| **Occupancy** | **1,423.0** | **2,174.6** | 53 percent of 2,704; 107 percent of 2,028 |

Holds, reruns and sleeps are also what the 20 percent reserve is for, so the plannable checks above do not add them again.
One run stopped at 10 h and retried from scratch can cost up to 10 h more; the 2.8 percent allowance covers about six such
events across P0 + P1. P0 alone with both allowances is about 1,212 h conservative and fits.

**P1 order (13.8) against 335.7 h.** W33, W34 and W66 are now 32.2, 26.1 and 21.8 h. Cumulative: W31 37.4, W38 50.0, W35
83.1, W36 118.1, W39 130.6, W37 140.6, W33 172.8, W34 198.9, W66 220.7, W32 258.1, W50 295.5, W47 338.5. W50 is now the
last that fits; W47 misses by 2.8 h, and W49 screen, W69, W68 and W62 (P1) no longer fit.

**Contingencies, recomputed (neither chosen).**
- Option A (defer ranks 1 to 8, 536.0 h): P0 + P1 1,542.6 h, 79.8 spare, but P1 390.3 h is 54.6 over the room (it fitted
  before). Ranks 1 to 10 (616.4 h) are now needed: P1 309.9 h, 25.8 spare.
- Option B (cheap alternatives for ranks 1 to 7): P0 + P1 1,641.2 h, 18.8 over (was 46.4 spare). With W45, W47 and W32
  also deferred, P1 is 358.5 h, still 22.8 over the room.
- Rank 11 (W34, W33) is now 58.3 h, not 45.8. W14 freed by no promoted arm is 77.7 h. Conditional P1 packages return up
  to 58.5 h if they do not fire.

**Engineering and independent review.** Lane-days are unchanged: P0 242 to 355, P0 + P1 366.5 to 540.5, against 363 (three
lanes) and 605 nominal (five) over about 121 weekdays; five lanes is not shown to be usable (13.4). New on 2026-12-28 and
not priced: the diagnostic-performance lane and the orchestrator cooldown-persistence debt. Assumption for review, not
measured: every design and code package gets one independent review, turnaround 1 day expected and 3 conservative, inside
E14's 3 to 5 lane-days per experiment; trigger T10 watches the queue; the lead's 5 to 12 h a week (13.4) is unmeasured.
Heavy engineering waits for quiet windows while 6G runs. Check lanes and review turnaround at each month-end.
