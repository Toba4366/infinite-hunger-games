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

Main is at 77dc8f1 (planning documents) and already holds: the per-update diagnostics behind `RLConfig.instrument`
(d691004), the 210 s cooldown and macOS thermal gate in the orchestrator (77898c4), and the orthogonal-initialiser fix
(07ac5d8), and the registry reconciliation (678f4c7). 6F stage 2 is complete and accepted, with F-084a and F-084b
recorded (RESEARCH_DECISIONS.md, 2026-12-26, item 1); its deferred fresh-seed S128g against S128 replication is
registered as EXP-6F-S2-REP and is W35 here. Nothing in this roadmap has been launched.

## 0. The answer in one table

| Quantity | Expected basis | Conservative basis |
| --- | --- | --- |
| Machine capacity, 170 days | 2,720 h (16 h a day) | 2,040 h (12 h a day) |
| Plannable after a 20 percent reserve for reruns and thermal holds | 2,176 h | 1,632 h |
| P0 (must for June 14): 30 work packages | 647 h | 955 h |
| P1 (should): 21 work packages | 622 h | 930 h |
| P2 (if capacity): 10 work packages | 407 h | 593 h |
| All three tiers | 1,676 h | 2,478 h |
| P0 + P1 against plannable capacity | 1,269 of 2,176 h (fits, 907 h spare) | 1,885 of 1,632 h (253 h over) |
| P0 + P1 + P2 against plannable capacity | 1,676 of 2,176 h (fits, 500 h spare) | 2,478 of 1,632 h (846 h over) |
| Engineering lane-days, P0 / P0+P1 / all | 185 to 278 / 294 to 445 / 359 to 542 | same (not machine-dependent) |

In plain terms. Machine hours are not the binding constraint for P0: P0 uses 47 percent of gross conservative
capacity (955 of 2,040 h). Engineering and independent-review effort is the binding constraint for P1. At the
conservative capacity about 253 h of P1 does not fit by simple arithmetic, and about 387 h does not fit once the
calendar is respected (no launches after May 31, no room in February or March); the packages affected are listed by id in
section 6. At expected capacity everything fits. Three owner decisions (autodiff route, the rebase of the two-policy branch, approval of the two 6G code options)
sit at the head of the critical path and are needed by January 10 (day 15; section 7).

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

| Tier | Packages | Runs | Expected h | Conservative h | Share of gross conservative capacity (2,040 h) | Share of gross expected capacity (2,720 h) |
| --- | --- | --- | --- | --- | --- | --- |
| P0 | 30 (W01 to W30) | 431 | 647.1 | 955.0 | 46.8 percent | 23.8 percent |
| P1 | 21 (W31 to W51) | 208 | 622.3 | 930.2 | 45.6 percent | 22.9 percent |
| P2 | 10 (W52 to W61) | 56 | 406.9 | 592.5 | 29.0 percent | 15.0 percent |
| All | 61 | 695 | 1,676.3 | 2,477.7 | 121.5 percent | 61.6 percent |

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

Two facts reduce the usable room below the arithmetic. February and March have no room for P1 at conservative demand
(P0 alone uses 85 and 82 percent of their conservative capacity, so those months draw 24 h on the reserve). June 1 to 14
cannot host new launches (last launch date May 31; the 14 days are for reruns and write-up). The usable P1 room at
conservative capacity is therefore January 127 h, April 142 h and May 298 h, 567 h, less the 24 h drawn in February and
March: about 543 h, not 677 h. Against P1's 930 h conservative, about 387 h (42 percent) does not fit. Little of P1 is
ready to run in January (W37, W39 and part of W38), so the realistic figure is nearer the April and May room alone
(440 h). At expected capacity the same calendar leaves 1,350 h of room for P1's 622 h, and everything fits.

### 6.3 What is cut first when the conservative case occurs: the P1 order

P1 packages in the order they are kept. A package is dropped from the tail, never a package whose gate has failed
silently. Cumulative conservative hours are against the 543 h of calendar-aware room.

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
room after P1), but their engineering (65 to 97 lane-days) does not fit alongside P0 and P1 on three lanes, so they are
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
| OD-4 | Simulator scope and open questions of `SIMULATOR_V2_SPEC.md` section 13 | This roadmap proposes, for Q1: M0, M1, M2, M8, M12 before June 14 as P0; M4, M5, M9, M11 as P1; M3, M6, M7, M10 as P2; M13 and M14 after June 14. Then Q2 (attribute set: strength, intelligence, body size only), Q4 (R(S,B) = 0.4 with a mandatory zero-correlation control), Q15 (a 2 percent all-flags-off slowdown gate; numba as a prerequisite is not recommended, see ENGINEERING_PLAN_2027 section 2.3), Q16 (the ids `hg-env-1.0` and `hg-env-2.<n>`), Q17 (tier increments) and Q18 (which budget carries retrained-policy evaluation: this roadmap charges it to W27, W28, W47, W48, W50). Q8, Q9 and Q20 (the chest rules, mandate item 10 asks for a proposal) are needed by March 1 for M5 only | Jan 31 for Q1, Q2, Q4, Q15 to Q18; Mar 1 for the chest questions | E12, W27, W28, W47, W48, W50, W60 |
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
about 120 h). RQ-064 and RQ-067 are partly addressed by W49 and W61 if capacity allows (reduced pool, exploitability
pilot). Two questions are retired and four closed in the audit (OD-10).

### 9.3 Work-package extensions

- P2 packages W52 to W61 (407 h expected, 593 h conservative; 65 to 97 lane-days of engineering): by default post-June 14,
  taken earlier only if section 6 shows spare capacity.
- 6G: lesson-specific batch, the fourth corner of the update-frequency by cadence table, and interactions before stage
  3 (E29), beyond W52.
- Curriculum: stage 6 lesson-specific optimisation (needs a shared-schedule shortfall first), stage 8 adaptive batch and
  target-KL (counted once with 6G), E16 adaptive curricula, RQ-088 joint adaptation.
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
