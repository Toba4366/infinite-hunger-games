# Engineering prerequisites for the remaining domains, as a dependency graph

Written 2026-12-07 against main at 02d787b (release 0.12.1), to go with [EXP7_DESIGN.md](EXP7_DESIGN.md). It
lists what has to be built before each experiment of the roadmap's "Then" table
([../RESEARCH_ROADMAP.md](../RESEARCH_ROADMAP.md)) can run, which experiments each item unlocks, and an order of
building that favours the items several domains share. Every item is an option behind a flag that leaves the golden
baseline (`tests/golden/baseline.json`) unchanged, documented under the four-step definition of done. Where a
capability exists already it is named with its file so it is not rebuilt. Items P1 to P9 are defined in
EXP7_DESIGN.md section 6; the rest are new here. Effort is a judgement in days of one lane plus its reviewer,
not a measurement. Evidence grade: design.

## 1. What exists and is reused

| Capability | Where | Used by |
| --- | --- | --- |
| Seeded tournament on a fixed bank, one spec with K copies | `hunger_games/research/comparison.py` `_play_tournament` (line 729) | every evaluation |
| Per-copy outcomes and game-level flags in the episode result | `hunger_games/training/reinforce.py` lines 450 to 461 | P2 persists them |
| Behaviour telemetry attached to every learner game | `BehaviorTelemetry` in `play_rl_episode` (line 317) | H, P2 |
| Uniform opponent field from `brain_name`, `voting_genes`, `block_program` | `reinforce.py` lines 304 to 312; `hunger_games/brain/__init__.py` `create_brain` | P1 replaces it per slot |
| Block-program archetypes (survivor, brawler, coward) | `hunger_games/brain/blocks.py`; `docs/results/archetypes/` | P1 members, 7E fields |
| Champion files read back as specs | `load_champion_spec` (0.12.1) | P1, P3, P6 |
| Promotion ledger and retention matrices | `experiments/analyze_promotions.py`, `experiments/analyze_retention.py`, the retention panel (`--cold-set retention_games`) | C |
| Function-preserving growth, NEAT, interface masks | `hunger_games/brain/grow.py`, `hunger_games/brain/neat.py`, `neural.input_mask` and `action_mask` | E, constructive learning |
| Procedural arenas, scenarios, Gamemaker levers, chaos | `hunger_games/terrain.py`, `arena.py`, `scenario.py`, `gamemaker.py`, `config.py` | G, K |
| Common seeds for evolution, one genome per game | `common_seeds` (0.10.0; RQ-009 notes it) | J |
| Manifest orchestrator with ledger, watchdog, retries | `experiments/orchestrate.py`, `experiments/manifests/` | every matrix |
| Step-counting profiler | `experiments/profile_training.py` | P5 borrows its hook |

## 2. The prerequisites

Format: id, what it is in one line, depends on, unlocks (experiments and domains), effort.

### Shared by three or more domains

- **P2 per-game outcome file.** One row per game and copy in every tournament and confirmation batch (seed, slot,
  won, survival, kills, opponent kills, copy kills, finishing rank, telemetry counts). Depends on: nothing.
  Unlocks: 7A to 7E (F), 7E field drops (G), per-game behaviour descriptors (H), the TD-036 reanalysis with the run
  as the unit (RQ-054), reward-against-competence tables (D). Effort: 1 to 2 days.
- **P8 held-out tournament seed base.** `tournament_seed_base` on the runner and the launcher. Depends on: nothing.
  Unlocks: every confirmatory evaluation from experiment 7 on (G first). Effort: hours.
- **P3 cross-tournament script with a provenance manifest.** Solo, team-at-K, panel and pairwise structures on the
  held-out bank; `members.csv`, `games.csv`, `pairwise.csv`, `ranking.csv` (alpha-rank, Bradley-Terry, mean rank).
  Depends on: P2, P8 for the solo and team structures; P1's heterogeneous-slots slice (the job-tuple field and the
  per-slot brain factory, without the sampling sources) is a hard dependency of the panel and pairwise structures,
  because `play_rl_episode` builds every non-learner slot with one `create_brain` call (`reinforce.py` lines 293 to
  312) and cannot put two policies in one game today. Unlocks: 7D's first pass (solo, team) with P2 and P8; 7D's
  second pass (panel, pairwise) and 7E's league field with P1 (F; RQ-050, RQ-066, RQ-059, RQ-013), 7E's uniform
  fields (G) without it, the
  behaviour-against-ranking join (H), the empirical game for contest-theory questions (K), coevolution evaluation
  (J). Effort: 3 to 4 days.
- **P1 opponent pool.** Members as frozen specs, block programs or voters with genes; mixture weights; sources:
  recent checkpoints, best-so-far, historical league with a provenance manifest and seed exclusion, archetypes; a
  per-slot brain factory through one new job-tuple field. Depends on: P6 (recent checkpoints); the
  heterogeneous-slots slice depends on nothing and can be built first. Unlocks: 7D's panel and pairwise structures
  and 7E's league field (the slice), 7C and 7F (F), held-out co-player fields (G), coevolution and leagues over the learner's own population (J), the
  Gamemaker-against-field questions (K). Effort: 4 to 5 days with its golden check.
- **P6 checkpoint snapshots.** `checkpoint_every` writes `checkpoints/<iteration>.json` with lesson, validation rate
  and the reset flag. Depends on: nothing. Unlocks: P1's recent pool (F), retention against dated checkpoints and
  "selection of checkpoints accounted for" (C), the behaviour-over-training trajectory (H), growth-step analyses (E).
  Effort: 1 day.
- **P5 learner-transition counter.** `transitions` in `IterationStats` and the learning rows. Depends on: nothing
  (the profiler's hook exists). Unlocks: equal-transition readings in 7A (F), 6E's follow-ups on batch size (B),
  performance per sample (E), sparse-against-dense at equal samples (D). Effort: 1 day.
- **P10 behaviour descriptor recorder.** The telemetry already attached per game written to a per-game descriptor
  file (attack share by health state, time to first combat, hiding, resource visits, state-visitation grid) rather
  than summarised from 30 replays after the fact; a declared behaviour characterisation (LITERATURE_REVIEW.md
  14.12) kept as a versioned schema. Depends on: P2 (same writer). Unlocks: H (clustering, trajectory analysis,
  behaviour against performance across training with P6), J's MAP-Elites grid and novelty measure, F's "kind"
  labels in 7D. Effort: 2 to 3 days.

### Domain C, the curriculum as a subject (v0.15.x)

- **P11 learning-progress patience.** Fire the patience on a flat validation slope over a window rather than on an
  iteration count (LITERATURE_REVIEW.md 14.8), as a `patience_mode` option. Depends on: nothing. Unlocks: the
  adaptive-promotion and lesson-granularity experiments. Effort: 1 to 2 days.
- **P12 remediation and stage-specific margins.** Send a learner back to a lesson its retention panel fails
  (`remediate: true`), and a per-lesson `margin` beside the global one. Depends on: P6 for "back to" a saved
  state, else the current weights. Unlocks: retention, transfer and forgetting experiments; the reverse curriculum
  for beat 1 (14.9). Effort: 2 days.
- **P13 larger retention panel with backward-transfer scoring.** `retention_games` above five with the promotion
  measure as the score (14.10), so a slip is distinguishable from a one-game miss (F-031: half the slips are one
  game short). Depends on: nothing. Unlocks: the retention questions C asks (RQ-040, H-058). Effort: hours; the
  cost is in games, not code.
- **P4 copy, field, validation and friendly-fire options** (EXP7 P4). The field option is for the training lessons
  only; the tournaments already play `num_players` slots (EXP7 2.1). Unlocks 7A and 7B (F) and a solo-judged
  curriculum (C). Effort: 2 days.
- **P23 copy-aware telemetry** (EXP7 P23). Encounters with a copy, nearest-copy distance by alive bin and same-target
  convergence, per copy and game, joined to P2's rows; `telemetry.py` today records only the nearest visible tribute
  (line 86) and `nearest_threat` (line 167). Depends on: P2 (same writer), P4 (the learner slots it must know).
  Unlocks: 7B's mechanism measurements (F); nothing in 7A needs it. Effort: 1 to 2 days.

### Domain D, reward shaping (v0.16.x)

- **P14 reward term registry with potential-based shaping done as a potential.** A named list of terms with their
  weights written to `config.json` and the learning rows, and a shaping option that is a difference of potentials
  (the 0.9 health-potential term failed at 0 of 600; RQ-042 asks for the correct form). Depends on: nothing.
  Unlocks: the sparse-against-dense matrix, term interactions, reward-hacking checks against P2's competence rows.
  Effort: 2 days.
- **P5 transition counter** for equal-sample comparisons (above).

### Domain E, architecture and constructive learning (v0.17.x, v0.18.x)

- **P15 architecture options behind flags.** Separate value network, dropout under a stochastic policy, activation
  choice, parameter count written to the rows. Depends on: nothing. Unlocks: depth, width and regularisation
  experiments; performance per parameter with P5. Effort: 2 to 3 days.
- **P16 pruning and weight inheritance for the GA.** Magnitude pruning as a growth-reverse step in `grow.py`; a
  frozen-weight mask for the warm GA (RQ-041). Depends on: nothing. Unlocks: the pruning and hybrid-neuroevolution
  experiments. Effort: 3 days.

### Domain G, generalisation (v0.19.x)

- **P8 held-out bank**, **P3 cross-tournament**, **P1 pool** (above) cover held-out seeds and opponents.
- **P17 held-out arena and rule families.** Named arena families (terrain seeds, layouts, presets) and rule variants
  selectable per tournament structure in P3's manifest, with the training family recorded, so in-distribution and
  out-of-distribution are labels in `games.csv`. Depends on: P3. Unlocks: terrain, size, resource, chaos and rule
  generalisation. Effort: 2 days.

### Domain H, emergent behaviour (v0.20.x)

- **P10 behaviour recorder** (above), **P6 checkpoints** for behaviour across training, **P3** for behaviour
  against rank.
- **P18 behaviour analysis script.** Clustering of the descriptor vectors, state-visitation heatmaps, and an
  information measure (action entropy conditional on observed state bins) with a bootstrap over runs. Depends on:
  P10. Unlocks: the quantitative-descriptors-first programme the charter requires before replays are read. Effort:
  3 days.

### Domain I, memory and planning (v0.21.x)

- **P19 observation-information measurement.** An offline tool that estimates how much of the next outcome is
  predictable from the current perception vector (mutual information or a supervised predictability bound) on
  recorded games, so the charter's gate ("only after the observation space's information limits are measured") has a
  number. Depends on: P10's per-step recording option. Unlocks: whether a recurrent brain is worth building.
  Effort: 3 to 4 days.
- **P20 recurrent brain** behind `brain_name`. Built only if P19 shows a gap. Effort: a week with its trainer path.

### Domain J, evolutionary dynamics and open-ended learning (v0.22.x and on)

- **P1 pool** as the league and coevolution object, **P3** for evaluating a population, **P10** for the behaviour
  characterisation a quality-diversity grid needs.
- **P21 quality-diversity archive.** A MAP-Elites grid over P10's declared characterisation, with novelty as the
  distance to the archive, as a trainer option for the GA and NEAT (one genome per game on common seeds, which
  exists). Depends on: P10, P1. Unlocks: novelty, diversity and complexity measures with definitions declared before
  claims (charter domain J). Effort: a week.

### Domain K, interdisciplinary (ongoing)

- **P3** (the empirical game), **P1** (field composition), the existing Gamemaker and resource levers. One new item:
- **P22 contest-design sweep manifest.** An orchestrator manifest shape for sweeping Gamemaker and scarcity levers
  against a fixed champion set with P3 as the evaluator (water count against attack share, Leibo 2017's
  prediction; circle speed against the survivor equilibrium). Depends on: P3, P9. Effort: 1 day.

## 3. The graph

```
P2 outcome file ──┬──> P3 cross-tournament ──> P17 arena families (G)
P8 seed base ─────┘    ^    │   ^                 └──> P22 contest sweep (K)
P1 slots (panel, ──────┘    │   │
  pairwise, league field)   │   │
P6 checkpoints ──> P1 pool ─┘   │
                       │        │
                       └──> P21 QD archive (J) <── P10 behaviour recorder <── P2 ──> P23 copy telemetry (7B)
                                                        │
                                                        ├──> P18 behaviour analysis (H)
                                                        └──> P19 observation information (I) ──> P20 recurrent brain
P4 copy/field/validation options (F, C)    P5 transition counter (F, B, E, D)    P9 orchestrator fields
P11 LP patience, P12 remediation (P6), P13 retention panel (C)
P14 reward registry (D)    P15 architecture flags, P16 pruning (E)
```

Experiments unlocked at each node: P2 + P8 + P3 unlock 7D's first pass (solo benchmark, team at K) and 7E's uniform
fields, with no training; P1's heterogeneous-slots slice unlocks 7D's second pass (panel, pairwise) and 7E's league
field, still with no training; P4 (+ P5) unlocks 7A, and P4 + P23 unlock 7B; P6 + P1 unlock 7C and 7F and every pool-based experiment of G and J; P10
unlocks the whole of H and J's measures; the domain-specific items unlock their own v0.15 to v0.18 experiments and
share nothing but the orchestrator.

## 4. Recommended build order

Ranked by (shared across domains) x (unblocks the next experiment) / effort, and by what can be built while
experiment 6 runs without touching its pinned code (new modules and flags off by default do not enter a running
experiment; a release that changes a default waits for the stage boundary).

1. **P2 per-game outcome file** (1 to 2 days). Five domains read it; it lets RQ-054 be answered on existing data
   the moment the next tournament runs; nothing depends on anything else.
2. **P8 held-out seed base** (hours). Needed before any experiment-7 evaluation; trivial.
3. **P3 cross-tournament with manifest** (3 to 4 days, with P2 and P8 in), solo and team structures. Unlocks 7D's
   first pass on the champions that already exist, which is experiment 7's first result and the solo half of the
   owner's RQ-050 answer, and costs a few machine-hours.
4. **P1's heterogeneous-slots slice** (1 to 2 days of P1's total, no sources), then P3's panel and pairwise
   structures (included in P3's days). Unlocks 7D's second pass and 7E's league field; the ranking RQ-050 and RQ-066
   ask for needs this step, not step 3 alone.
5. **P6 checkpoints** (1 day), then the rest of **P1 opponent pool** (3 to 4 days). Unlocks 7C and 7F and is the
   object domains G and J build on; the league manifest and P3's manifest share one schema.
6. **P4 copy, field and validation options** (2 days), **P5 transition counter** (1 day) and **P23 copy-aware
   telemetry** (1 to 2 days). P4 and P5 unlock 7A; P4 and P23 unlock 7B; P4's friendly-fire flag needs the golden
   check.
7. **P9 orchestrator fields** (1 day) once P1 and P4 have names to pass.
8. **P10 behaviour recorder** (2 to 3 days). The first H item and the characterisation J needs; built after P2
   because it is the same writer.
9. Then the domain-specific items in roadmap order: P11 to P13 (C), P14 (D), P15 and P16 (E), P17 (G), P18 (H),
   P19 then conditionally P20 (I), P21 (J), P22 (K).

The three to build first are P2, P3 (with P8 inside it) and P1 (its heterogeneous-slots slice first, because 7D's
panel and pairwise structures cannot run without it; its sources with P6 after): together they unlock every stage
of experiment 7, and P1 and P3 are the two objects the later domains G, H, J and K evaluate with.

## 5. What is not here

No item for anytime-valid confirmation or rotating held-out panels (v0.13.x, experiment 6's follow-ups), which
belong to the curriculum rules rather than to the domains above and are listed in the roadmap already. No item for
mid-variant checkpoint resume (the debt `docs/research/comparison.md` names under "Not in 0.12.1"), which is
reliability, not research capability; P6's snapshots are the policy weights only and do not make a run resumable.

## Review

2026-12-07, independent design review applied by the editor. Verdict: the graph stands with two corrections, both
carried over from the EXP7_DESIGN.md review.

Fixes applied:

1. P3's panel and pairwise structures, and 7E's league field, need two or more policies in one game, which
   `play_rl_episode` cannot do today (one `create_brain` call for every non-learner slot). P1's per-slot factory,
   as a heterogeneous-slots slice without the sampling sources, is now a hard dependency of those structures: the
   P3 and P1 entries, the ASCII graph, the unlock sentence of section 3 and the build order of section 4 say so,
   and 7D is split into a first pass (solo, team; after P2 + P8 + P3) and a second pass (panel, pairwise; after the
   slice). The document's own P3 entry and graph already drew P1 into P3; the unlock sentence and build order
   contradicted them.
2. P23 copy-aware telemetry is added with its own effort line (1 to 2 days) as a prerequisite of 7B, because the
   encounter-with-copy, nearest-copy and same-target counts the EXP7 design attributed to the existing telemetry
   do not exist in `hunger_games/research/telemetry.py`. P4's note records that the field option is for training
   lessons only, since the tournaments already hold the roster at `num_players` (EXP7 2.1).

Findings declined: none.
