# Parallel engineering plan for simulator v2, to June 14, 2027

Status: PROPOSAL, written 2026-12-26. Nothing here is implemented and no run is launched. Sources:
[BRIEFING_OPTION_P.md](BRIEFING_OPTION_P.md), [ROADMAP_JUNE_2027.md](ROADMAP_JUNE_2027.md) sections 5 and 12,
[SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) sections 12 and 21, [SIMULATOR_V2_DECISIONS.md](SIMULATOR_V2_DECISIONS.md),
[AGENT_HANDOFF.md](../AGENT_HANDOFF.md) and the M0 infrastructure plan on the `simv2-infra` branch.

## 0. Summary

- Run **three concurrent simulator lanes**. A fourth does not shorten P or Q, because the dependency chain sets the date.
- **P** (the committed minimum) fits, with moderately high confidence.
- **Core Q** (M5b, M5c on P) is approved and committed by the owner (2026-12-26, end of day). It fits, with moderate confidence.
- **R** (stretch) does not fit as research. Parts of its code may be built. Its studies are not priced and the machine
  plan is already over at the conservative capacity.
- The old "one lane" limit was a budget of about 36 lane-days. It was not a calendar limit.

Terms. A **lane** is one AI agent working on one branch in one worktree (a second working copy of the repository). A
**lane-day** is one working day of one lane, including code, tests, docs page and changelog line. A **contract** is a
written and reviewed interface that two lanes both depend on. A **golden test** replays a stored game or training step
and requires identical output. The **critical path** is the longest chain of work that must happen in order.
**Integration** is combining branches and proving the result still works.

Constraints that bound what parallel work buys:

- One M1 laptop with 4 performance and 4 efficiency cores. Experiments run one at a time, with a 210 s cooldown after each.
- Timing outcomes are measured on that machine. A test suite or benchmark run beside an experiment disturbs them.
- The scarce resources are the lead's review time, review-agent rounds (1 to 2 per change), and shared files.
- With every flag off, historical outputs must be reproduced. Old golden values are never regenerated.
- A frozen experiment runs from a frozen commit in its own worktree. Nothing merged later reaches it.

## 1. Organisation

### 1.1 Feature lanes

| Family | Content (as the owner listed it) | Milestones | Lane slot |
| --- | --- | --- | --- |
| F1 | Attributes, perception, memory, beliefs, risk attitude | M1, M2, B-24, M3, M13 | A |
| F2 | Inventory, chests, ownership, relocation, access control | M4a, M4b, M5a to M5d, sponsor container | B |
| F3 | Alliances, sponsorship, dynamic victory rules | M8, M9, M9b, M10, M14 | C |
| F4 | Environmental specialisation, climate, fire, smoke | M6, M7a, M7b | A, after F1's P work |
| F5 | Shared infrastructure, instrumentation, curriculum prerequisites | M0, M11, M12 | C, shared with F3 |

Five families share three slots. A family without an open dependency does not get a lane.

### 1.2 Continuing roles

| Role | Held by | Cadence |
| --- | --- | --- |
| Architecture (contracts, hook points) | F5 lane drafts, independent reviewer approves, lead decides | Before wave 1, then on any contract change |
| Statistical methodology | Independent reviewer agent | Each study design, before freeze and at analysis |
| Scientific validation (leak, conservation, no-dominance, null-control tests) | Family lane writes, independent reviewer checks | Each family merge |
| Performance | F5 lane | Benchmark at each integration gate; trend monthly |
| Technical debt | Each lane logs it; lead triages | Weekly; one cleanup slot after each gate |
| QA (suite, golden, flake tracking) | Independent reviewer agent | Each merge |
| Security | Security-review agent | Each commit |
| Integration | Lead | One merge train per week, two at most |
| Documentation | Family lane writes its pages; read-only docs audit agent checks | Same commit; audit at each gate |

The reviewer of a change is never the lane that wrote it.

## 2. Dependency graph

```mermaid
graph TD
  C[Shared contracts] --> M0
  M0 --> M1
  M0 --> M8
  M0 --> M9
  M1 --> M2
  M1 --> M4a
  M1 --> M6
  M2 --> B24[B-24 risk]
  M2 --> M3
  M2 --> M5a
  M4a --> M5a
  M4a --> M4b
  M5a --> SC[Sponsor container]
  M8 --> SC
  M5a --> M5b
  M5a --> M5c
  M2 --> M5c
  M5c --> M5d
  M1 --> M5d
  M2 --> M10
  M4a --> M10
  M5c --> M10
  M8 --> M11
  M9 --> M11
  M1 --> M12
  M8 --> M12
  M9 --> M9b
  M10 --> M9b
  M11 --> M9b
  M6 --> M7a
  M7a --> M7b
  M2 --> M13
  M9b --> M14
```

| Node | Family | Lane-days | Needs | Reason for the edge | Option |
| --- | --- | --- | --- | --- | --- |
| M0 flags, versions, generators | F5 | 3 to 4 | contracts | Every mechanic sits behind a flag and its own generator | P |
| M1 attributes | F1 | 2 to 3 | M0 | Needs the flag | P |
| M8 sponsor institution | F3 | 2 to 3 | M0 | Needs the flag | P |
| M12 tiers and evaluation harness | F5 | 3 to 4 | M1, M8 | Tiers are attribute and sponsor advantages | P |
| M2 perception, records, B0 to B4 | F1 | 3 to 5 | M0, M1 | Intelligence sets perception noise | P |
| B-24 risk scalar | F1 | 2 | M2 | Risk acts on an uncertain estimate | P |
| M4a typed inventory | F2 | 2 to 3 | M0, M1 | Body size sets capacity | P |
| M5a chest core | F2 | 5 to 7 | M4a, M2 | Chests are items; locations live in the record store | P |
| Sponsor container | F2 | 1 | M5a, M8 | A chest delivered by a sponsor | P |
| M9 and M11 interventions, measures | F3, F5 | 3 to 5 | M0, M8 | Measures read institution events | P |
| M5b damage, abandonment, move costs | F2 | 3 to 4 | M5a | Changes the chest state machine | Q |
| M5c permissions, mechanism knowledge | F2 | 3 to 4 | M5a, M2 | Knowledge is a record; access applies to chests | Q |
| M10 alliances | F3 | 7 to 13 | M2, M4a, M5c | Trust uses records; sharing uses items and permissions | R |
| M6 climate | F4 | 5 to 10 | M0, M1 | Endurance and regions need attributes | R |
| M7a fire and cooking | F4 | 3 to 5 | M6 | Fire needs moisture and vegetation | R |
| M7b smoke and cover | F4 | 3 to 4 | M7a | Smoke needs fire | R |
| M4b give, steal, death drops | F2 | 1 to 2 | M4a | Item transfers | after R |
| M3 belief rules B5 to B7 | F1 | 2 to 4 | M2 | Same record store | after R |
| M5d changeable locks | F2 | 3 to 4 | M5c, M1 | Gates need knowledge and attributes | after R |
| M9b victory rules | F3 | 5 to 8 | M9, M10, M11 | Joint victory needs alliances and measures | after R |
| M13 learned beliefs, M14 learned Gamemakers | F1, F3 | over 10 each | M2; M9b | Baselines come first | post June 14 |

The split of the spec's joint "10 to 14" for M0, M1, M8 and M12 is my assumption.

### 2.1 Contracts that are reviewed before parallel work starts

One lane-week is budgeted for these (3 to 5 lane-days). The gate for each is one independent review and the lead's
approval. A later change to a contract passes the same gate.

| Contract | Content | Owner | Consumers | Extra gate check |
| --- | --- | --- | --- | --- |
| Extensions flag schema | One sub-dataclass per family, prerequisites in `validate()`, all off | F5 | all | All-off serialises as v1 does |
| Entity and state representation | Array layouts for inventory, chest, ownership, knowledge and memory stores; one hook point per family in the game step | F2 for items and chests, F1 for records | F1 to F4 | Conservation and ownership invariants written as test names |
| Observation and action layout | A fixed canonical order of named blocks; new blocks and actions are appended; the enabled block list is versioned | F5 | all, neural brain | Indices of v1 and of released blocks never move |
| Event log and instrumentation | Append-only event records, field names, no random draws | F5 | M11, all studies | A statistician confirms each registered outcome can be computed from it |
| Random stream allocation | One named generator per mechanism, for example `beliefs.perception` and `chests.placement`; no family draws from `Game.rng` | F5 | all | Test: drawing from one stream leaves every other stream and `Game.rng` unchanged |
| Config and environment keys | Key names under `extensions` and `environment`; missing key means off | F5 | all, run manifests | Every historical `config.json` still loads |
| Checkpoint compatibility | A checkpoint stores its environment version id and block list; loading a mismatch is refused; resume uses the same commit | F5 | trainers, evaluation | Test of the refusal |

The M0 plan already supplies first versions of the flag schema, generators and environment record.

### 2.2 Order with three lanes

| Wave | Lane A | Lane B | Lane C | Gate that ends it |
| --- | --- | --- | --- | --- |
| 0 | contract review (records) | contract review (items, chests) | M0 finished and merged | contracts approved |
| 1 | M1, then M2 | M4a once M1 merges | M8, M9 | M1, M8, M2, M4a on main |
| 2 | B-24 | M5a, sponsor container | M11, M12 | **P complete** |
| 3 | M6 (stretch) | M5b, then M5c | validation and study support | **Q complete** |
| 4 | M7a, M7b | M5d or M4b | M10 (stretch) | R pieces, only if Q is merged by April 15 |

M5b and M5c both edit the chest state machine, so one lane does them in turn.

Critical paths, in lane-days. **P: 14 to 20** (M0, M1, M2, M5a, sponsor container). **Q: 19 to 27** (M0, M1, M2, M5a,
M5b, M5c, in one lane; 16 to 23 if M5b and M5c could run apart). **R: 23 to 36** (M0, M1, M2, M5a, M5c, M10).

## 3. Branches and worktrees

- One branch per family and milestone, for example `sim-f2-chest-core`. Short-lived: merge each milestone, not each family.
- One integration branch, `sim-integration`, cut from `main`. Only reviewed family branches enter it. Only it enters `main`
  for simulator work.
- Every worktree sits under the home directory. Never under `/private/tmp`, where the system cleaner has deleted files.
- Merge train (branches merged one at a time, checked after each): contracts, M0, M1, M8, M2, M4a, M9, M5a, sponsor
  container, M11, M12, B-24, M5b, M5c, then R pieces.
- Rebase (replay a branch on the newer base) after each merge train and at least weekly. Only unpushed branches.
- **Golden files.** `tests/golden/baseline.json` is frozen after M0. Each family adds its own file with keys prefixed
  `f1_` to `f5_`. Entries are appended, never edited. A change to an existing value fails review.
- **Shared files.** F5 owns `config.py`, the block registry and `docs/README.md`. `game.py` is changed only at the hook
  point named in the contract; a second hook needs an architecture review. F5 owns `extensions.py`, and each family edits
  only its own sub-dataclass.
- **CHANGELOG.** Each branch keeps its line in the same commit, as the project rule requires. Set git's built-in
  `merge=union` for `CHANGELOG.md` in `.gitattributes`, and the lead reads the Unreleased block for duplicates at each train.
- **Frozen experiments.** Each runs from its own detached worktree at the frozen commit, never from the main checkout.
  Nobody checks out, merges, rebases, edits or tests in it. Its worktree and branch are not removed until its analysis is
  done. No package is installed or upgraded in the experiment interpreter while a registered experiment is open.
  Earlier experiments ran from the main checkout; this rule replaces that practice.

## 4. Compute scheduling

| Class | What | When |
| --- | --- | --- |
| (a) Registered experiment | A frozen run and its cooldown | Has priority over everything |
| (b) Heavy check | Full suite, full golden run, benchmarks, any multi-process or training test | Only when no run or cooldown is active |
| (c) Light work | Editing, reading, review, one single-process test file under 10 s | Any time |

Rules:

1. (b) runs between stages, between queued campaigns, or during a hold the operator set, after the 210 s cooldown. A
   **thermal** hold is not a window: load would delay the recovery it is waiting for.
2. While a run or its cooldown is active, lanes run only quick tests: one file, one process, started with `nice` (lower
   scheduling priority), one lane at a time, nothing written under `results/`. `nice` reduces the disturbance; it does not
   remove it.
3. Benchmarks run only on a quiet machine: no experiment, no other lane testing, thermal state nominal.
4. Every test run made while an experiment is active is logged: start, end, lane, command. The log is kept outside
   `results/`. Timing analyses flag any run whose interval overlaps an entry.
5. A run is never paused or re-timed to make room for engineering unless its registered plan allows it.

**Quiet windows.** These are estimates; no stage calendar exists. Conservative P0 load is about 43 h a week in January,
69 to 72 h in February and March, and about 60 h in April before P1 (an estimate:
258.7 h with the belief study over 30 days, roadmap section 13.6), against 84 h a week of budgeted capacity (12 h a day).
If queued runs are launched back to back, idle time collects at the end of each queue. I expect 1 to 2 natural windows a
week. Schedule 2 more of about 2 h each, placed at queue boundaries, for 2 to 4 windows a week. The reserved 4 h is
about 5 percent of weekly conservative capacity and comes from the 20 percent reserve. A merge train with full suite,
golden run and benchmark takes about 30 to 60 minutes, so two windows cover one or two trains.

## 5. Revised capacity assessment

### 5.1 Assumptions (none is measured)

- **Overhead.** Each lane beyond the first adds 15 to 30 percent to the total effort, for rebases, conflicts in the five
  shared files, extra review rounds and contract changes. With n lanes, effort is multiplied by 1 + h(n - 1), where h is
  0.15 to 0.30. Parallel efficiency is the inverse of that multiplier.
- **Duty factor.** A lane advances its milestone on 40 to 70 percent of working days. The rest is waiting for review,
  quiet windows, the lead or an owner decision.
- **Fixed time.** 3 to 5 working days of contract work (1 to 2 for one lane) and 3 to 5 days of final integration.
- **Start** January 4, 2027. Working days are converted to calendar days at 7 to 5.
- Working days = contract time + max(critical path, effort / n) / duty factor + final integration.
- Low, middle and high cases take all low, all middle and all high inputs together.

| Lanes | Parallel efficiency | Effective speed | Lead review and integration, h a week | Risk to the running experiment |
| --- | --- | --- | --- | --- |
| 1 | 1.00 | 1.0 | 2 to 4 | Low |
| 2 | 0.77 to 0.87 | 1.5 to 1.7 | 3 to 8 | Low to moderate |
| 3 | 0.62 to 0.77 | 1.9 to 2.3 | 5 to 12 | Moderate; needs the check log and windows |
| 4 | 0.53 to 0.69 | 2.1 to 2.8 | 7 to 16 | Higher; lanes queue for windows and are tempted to test beside runs |

Lead hours assume one mergeable change per 2 to 3 lane-days and 1.5 to 3 h of lead time each. They exclude the lead's
work on the research experiments and the owner's own review time. The hours are the figure to check after the first two
merge trains.

### 5.2 Effort charged, in lane-days, including overhead

| Option | Base | 1 lane | 2 lanes | 3 lanes | 4 lanes |
| --- | --- | --- | --- | --- | --- |
| P | 26 to 37 | 26 to 37 | 30 to 48 | 34 to 59 | 38 to 70 |
| Q | 32 to 45 | 32 to 45 | 37 to 58 | 42 to 72 | 46 to 86 |
| R | at least 50 to 77 | 50 to 77 | 57 to 100 | 65 to 123 | 72 to 146 |

### 5.3 Finish dates, low / middle / high (calendar days from January 4)

| Option | 1 lane | 2 lanes | 3 lanes | 4 lanes |
| --- | --- | --- | --- | --- |
| P | 58 / 88 / 139: Mar 3, Apr 2, May 23 | 38 / 60 / 98: Feb 11, Mar 5, Apr 12 | 36 / 54 / 84: Feb 9, Feb 27, Mar 29 | 36 / 54 / 84: same as 3 |
| Q | 70 / 106 / 167: Mar 15, Apr 20, Jun 20 | 46 / 71 / 116: Feb 19, Mar 16, Apr 30 | 46 / 70 / 108: Feb 19, Mar 15, Apr 22 | 46 / 70 / 108: same as 3 |
| R | 106 / 169 / 279: Apr 20, Jun 22, Oct 10 | 66 / 110 / 189: Mar 11, Apr 24, Jul 12 | 54 / 89 / 158: Feb 27, Apr 3, Jun 11 | 54 / 86 / 142: Feb 27, Mar 31, May 26 |

### 5.4 Verdict

Dates to meet: M1 by March 1, release candidate March 31, M12 by April 15, chests by May 1, last study design May 15.

| Option | Feasible by June 14 | Confidence | Why |
| --- | --- | --- | --- |
| P | Yes, at 2 or 3 lanes. One full-time lane misses May 1 in the high case | Moderately high at 3 lanes | High case ends March 29, about a month before the chest date |
| Q | Yes, at 2 or 3 lanes | Moderate | High case ends April 22 at 3 lanes. Needs B-25, B-26 and B-28 answered by about February 15. Q's studies are not priced |
| R | No, as research. Code for some pieces may land | Low for code by May 15 | High case ends June 11 at 3 lanes, after the last design date. The estimate is "at least". M10, M6 and M7 have no priced runs |

Three lanes are recommended over two. They give little on the middle case but two to four weeks of margin on P's and
R's high cases, and keep a lane free for validation and study support. The cost is 4 to 11 more lane-days on P than
two lanes, and more lead time. Drop to two lanes if the lead's measured load passes about 10 h a week, or if two merge
trains in a row slip.

Building a feature is not evaluating it. Under the usability audit, a feature with no experiment is recorded as "built,
not evaluated". The roadmap's P0 plus P1 is already
391 h over (roadmap section 13) the conservative machine capacity, so parallel
engineering adds no experiment hours.

### 5.5 Modular extensions

The owner's decision of 2026-12-26 (end of day) keeps the broader option Q objectives as modular future extensions:
alliances (M10), locks (M5d), victory rules (M9b), fire (M6, M7a) and smoke (M7b). Their research questions, contract
dependencies and review triggers are in SIMULATOR_V2_DECISIONS.md, section "Modular future extensions". The earlier
"R" scope is alliances, fire and smoke from that list. None is in a committed total. M3, M4b, M13 and M14 stay later work.

Committed simulator engineering is P (34 to 59) plus contracts (3 to 5) plus core Q (8 to 13) = **45 to 77 lane-days**.
With the other P0 engineering this is 250 to 368 committed lane-days (roadmap section 14.1). Projected against actual
lane-days: actual is zero for the window, which opens December 27.

## 6. Gates

| Gate | When | Passes when |
| --- | --- | --- |
| G0 contract review | Before parallel implementation | Section 2.1 contracts reviewed and approved |
| G1 family review | Before a branch enters integration | Independent review and security review; its tests, docs page and changelog line; golden all-off identical, run in a quiet window |
| G2 integration review | Before integration enters `main` | On a quiet machine: ruff, full suite, full golden run, all-flags-off benchmark within the 2 percent target, interaction tests for the flags that are now on together, docs audit |
| Always | Every merge | No file in an active experiment's frozen worktree changes |

If a gate fails, the branch leaves the train. The others continue.

## 7. Risks

| Risk | Mitigation |
| --- | --- |
| Two lanes build conflicting implementations | Contracts first; one owner per store and per shared file; one integration branch |
| A family's random draws shift another's, breaking goldens | One named stream per mechanism; independence test; `rng_final` compared in the golden gate |
| Observation layout churn breaks trained checkpoints | Canonical block order, append only, block list stored in the checkpoint, mismatch refused; freeze the layout before the release candidate and before the flagship recipe |
| Review bottleneck | At most three lanes; small branches; one or two trains a week; measure lead hours from the first train |
| Scope creep from free lanes | A lane takes only a node in section 2; a new node needs the lead and, for scope, the owner |
| Weaker scientific standards to fit the dates | Not permitted. Gates, seeds, controls and reviews are not reduced to meet a date. A late feature moves to "built, not evaluated" or after June 14 |
| Checks disturb experiment timing or heat | Section 4 rules and log |
| Throughput cost of new mechanics raises run hours | Benchmark per flag at each G2; recompute the machine plan if the cost exceeds the spec's estimate |
| Owner decisions arrive late | B-27 is decided (death-drop flag preserved; rule in SIMULATOR_V2_DECISIONS.md, with its conservation test in M5a); B-29 before M5a (about February 1); B-25, B-26, B-28 for Q; B-30 to B-32 only if M9b or M10 is built |
| Wrong overhead or duty figures | Record actual lane-days and waiting days per milestone; recompute section 5 at the end of January and February |

## 8. Recommended roadmap changes

1. **Lanes.** Three concurrent simulator lanes, in addition to the lanes for the other engineering packages and the
   independent reviewers. State the lead's review time as a tracked limit.
2. **P is committed.** Move M9 and M11 from P1 to P0. E12 committed becomes 26 to 37 lane-days of base work, 34 to 59
   with three-lane overhead, plus 3 to 5 for contracts. It replaces the 29 to 39 carried now.
3. **Core Q is committed** (approved 2026-12-26). M5b and M5c are the first P1-tier simulator item, 6 to 8 lane-days of base work, 8 to 13 with
   overhead. Decision points: B-25, B-26, B-28 by February 15; start after M5a merges.
4. **R is stretch.** List section 5.5 with its triggers, outside every total, at least 18 to 32 lane-days of base work
   beyond Q (23 to 51 with three-lane overhead).
5. **Totals** (roadmap section 12.7 less its E12 figures, plus the above):

| Tier | Now | Recommended |
| --- | --- | --- |
| P0 lane-days | 228 to 323 | 242 to 355 |
| P1 lane-days | 122.5 to 179.5 | 124.5 to 185.5 |
| P0 + P1 | 350.5 to 502.5 | 366.5 to 540.5 |

6. **Capacity basis.** The roadmap compares these with three lanes in all (363 lane-days), which they exceed at the high
   end. The recommendation needs about five implementation lanes in all (three simulator, two other), 605 nominal
   lane-days. Whether the lead can review that much is not yet known. Check it at the end of January.
7. **Machine hours.** No change from this plan, other than the reserved check windows taken from the 20 percent reserve.
