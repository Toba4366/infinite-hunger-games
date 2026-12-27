# Whole-programme roadmap, revised (draft, 2026-12-25)

> **Superseded 2026-12-26 by designs/ROADMAP_JUNE_2027.md; its hour budget predates deadline-driven planning; kept for the record.** Two statements in the body disagree with FINDINGS.md: line 36's "F-071 and F-072 confirmed at one seed" (FINDINGS grades both preliminary), and its reading of F-007 (FINDINGS grades it unsupported). The body below is unchanged.


Written on the owner's instruction of 2026-12-25 (RESEARCH_DECISIONS.md items 12 and 13): preserve and advance every
original domain, with a dependency graph, so the project is not only a PPO-tuning project. It extends
[RESEARCH_ROADMAP.md](../RESEARCH_ROADMAP.md) (what is next), the domains of
[RESEARCH_CHARTER.md](../RESEARCH_CHARTER.md), [PREREQUISITE_GRAPH.md](PREREQUISITE_GRAPH.md) (items P1 to P23, reused
here by name, not redefined), [CURRICULUM_OPT_ROADMAP.md](CURRICULUM_OPT_ROADMAP.md) (domain B and C stages 1 to 10)
and [EXP7_DESIGN.md](EXP7_DESIGN.md) (domain F). Nothing here is adopted, frozen, authorised or launched. Costs are
rough elapsed machine-hours, taken from those pages (about 0.9 h for a 64-game cold PPO cell that ends at the
criterion, 2.0 h average for 6F stage 1 cells, games-only evaluation at about 10 games a second); information gain
is a judgement, graded high, medium or low, not a measurement. Evidence is retrospective association unless a finding
says it came from a registered experiment.

## 1. Where the evidence stands, in one paragraph

The registry holds 89 questions. Domains B and C hold 41 of them (24 and 17), and nearly all of experiments 6A to 6F, so the
programme has in practice been a PPO-schedule project since November. The cold PPO ladder at 64 games per update works
(F-018, supported at four seeds); the lesson schedule reaches the criterion sooner (F-082a, about 1,450 iterations on
eight fresh seeds) without a detected competence gain (+4.81 solo wins, inconclusive against a 5-win margin); 128
games used about 33 percent more interactions (F-083a). On the other domains the record is thin: one-seed
architecture results, a genetic algorithm that does not learn as configured (F-071, F-072), no registered question in
domain I, three in domain K, and generalisation measured only through opponent fields and one fresh bank (F-081).
This page rebalances the next 135.92 h of official budget toward the gaps.

## 2. The domains

Format per domain: current evidence, open registered questions, next informative step with its prerequisites, rough
cost, information gain. "P" items are in PREREQUISITE_GRAPH.md; "S" items are new here (section 3).

### A. Comparative learning algorithms

- **Evidence.** Gradient methods lead (F-003, F-006); cold REINFORCE learns nothing (F-010); evolution as configured
  does not learn (F-071, F-072, confirmed at one seed); warm beats cold for the GA (F-007) but loses the teacher's
  instincts (F-073); no learner beats the imitation control after run-level correction (RQ-012 not supported, RQ-013
  inconclusive). Every method has one run per cell (RQ-001's gap).
- **Open.** RQ-001 and RQ-002 (confirmation), RQ-058 (a stronger control than imitation), RQ-012, RQ-013, RQ-054.
- **Next step.** (1) The implementation audit of the GA and NEAT that the owner's item 11 names, because F-071 may be
  a configuration defect, not a method result; a finding of "does not learn" is only worth replicating after it.
  (2) A stronger control (RQ-058) built from existing code: imitation with more teacher data, or teacher-anchored PPO.
  Prerequisites: none for the audit; P2 for the comparison.
- **Cost.** Audit 0 h machine; teacher-anchored PPO fine-tuning 4 to 8 cells, 4 to 8 h (from the confirmation reserve).
- **Information gain.** High for the audit (it decides whether domains J and hybrid neuroevolution are worth
  anything); medium for the control.

### B. Reinforcement-learning optimisation

- **Evidence.** Batch size, entropy and rate matter (F-012, F-013, F-017); target-KL does not help (F-078, F-082b);
  whole-budget decay does not help (F-079); the per-lesson schedule saves iterations (F-080, F-082a); 128 games costs
  interactions (F-083a).
- **Open.** RQ-057, RQ-069, RQ-071 to RQ-078, RQ-080 to RQ-089 (designed in CURRICULUM_OPT_ROADMAP.md).
- **Next step.** Stage 2 of 6F (approved, 33 h ceiling), then curriculum stage 3 (the reset ablation). Nothing new is
  proposed here; this domain already has more registered work than budget.
- **Cost.** 33 h (approved), then 20.6 h expected for stage 3.
- **Information gain.** Medium: the optimiser question is well mapped. Its further return is mostly efficiency, not
  understanding, which is the reason the rest of this page exists.

### C. Curriculum learning, scaffolding and retention

- **Evidence.** The ladder lets a cold learner graduate (F-020); the walls are hunt 1 passive and beat 1 (F-028,
  F-030); a criterion pass is worth about one win in eight over luck (F-029); learners stay at the first bars rather
  than forgetting (F-031, F-032); the ladder's contribution to tournament strength is unshown (F-076); no control that
  skips the ladder at power.
- **Open.** RQ-007, RQ-010, RQ-040, RQ-044, RQ-046, RQ-051, RQ-053, RQ-068, RQ-070, RQ-073, RQ-074, RQ-079, RQ-084 to
  RQ-089.
- **Next step.** The free retrospective items first: the stagnation metric redesign validated on the 99 existing runs
  (S1 below), kills per game in hunt 1 passive from existing logs (curriculum stage 5, step 1). Then P13 (a larger
  retention panel, hours of games) so forgetting becomes measurable; then remediation (P12).
- **Cost.** S1 and P13 analysis 0 to 2 h; stage 5 24 cells at 20.6 h expected, conditional on S1 passing.
- **Information gain.** High for S1 (it gates stages 5, 7 and 9 and costs no training); medium for stage 5.

### D. Reward shaping and credit assignment

- **Evidence.** The reward block is the weakest in the record: 42 findings rest on one run per cell. Hiding is the
  default solution (F-051, F-016); kill reward buys hunting and no more wins (F-041); health-potential shaping is
  robustly bad (F-046); the discount hump at 0.995 does not hold at the run level for cold PPO (F-050); the frontier's
  standouts did not replicate (F-047, F-048, F-049).
- **Open.** RQ-016, RQ-025, RQ-026, RQ-032, RQ-034, RQ-035, RQ-038, RQ-039, RQ-042, RQ-045.
- **Next step.** Sparse against dense on the fixed ladder at seeds, with P14 (a reward-term registry, potential-based
  shaping as a real potential) and P5 (transition counter) so the comparison is at equal samples. A reduced arm set:
  default, sparse (win and survival only), potential-based approach term; four seeds each.
- **Cost.** 12 cells, about 10 h at 0.9 h a cell (reward arms that never hunt may run to the cap and cost more; band
  8 to 16 h).
- **Information gain.** High: it supplies run-level evidence where there is none, and F-016/F-051 bear on the
  emergent-behaviour domain too.

### E. Neural architecture, regularisation and complexity

- **Evidence.** 64x32 is the smallest net that copies the teacher (F-054); fine-tune wins fell with size at one seed
  (F-055); zeros never learn, Xavier over He at one seed (F-056); the legality mask's gap did not hold at four seeds
  (F-060). No regularisation result exists.
- **Open.** RQ-004, RQ-005, RQ-043.
- **Next step.** Width and depth of the policy network at the fixed 64-game ladder, three sizes at four seeds, with a
  separate value network and a dropout arm behind P15 flags; performance per parameter (P5). P15 first.
- **Cost.** P15 2 to 3 days of engineering; 12 cells, about 10 h.
- **Information gain.** Medium to high: the field has no run-level architecture result, so almost any informative cell
  moves the record; the 64x32 default has never been challenged under PPO on the ladder.

### Constructive learning, network growth and pruning

- **Evidence.** Net2Wider preserves the policy (F-057); growing from 16 units did not beat starting at 64x32 (F-058,
  preliminary); NEAT's complexification did not change evolution's failure (F-061); speciation collapsed.
- **Open.** RQ-024 (blocked), RQ-030, RQ-041.
- **Next step.** Pruning as the inverse of growth (P16), applied to a trained PPO champion: how much can be removed at
  no competence loss, which also measures how much of 5,872 weights the policy uses (a bridge to information theory,
  domain K). Cheap because it needs no new training, only tournaments of pruned copies.
- **Cost.** P16 3 days of engineering; evaluation 2 to 4 h. Growth at seeds is deferred until E shows size matters.
- **Information gain.** Medium; high if pruning shows heavy redundancy, because that would make growth moot.

### Hybrid neuroevolution

- **Evidence.** Warm GA loses survive skill (F-073); frozen structure or small mutation steps untested (RQ-041).
- **Open.** RQ-009, RQ-023, RQ-027, RQ-041.
- **Next step.** After A's audit: a PPO-seeded population (the champion's weights perturbed), evolution applied only
  to the policy's last layer or to hyperparameters, one seed pilot. Not before the audit; the reason is that
  F-071 and F-072 cannot yet be told apart from a configuration defect.
- **Cost.** 3 to 5 h pilot.
- **Information gain.** Low until the audit is read, then medium.

### F. Multi-agent learning and populations

- **Evidence.** Six copies of no champion beat the voting brain (F-063); a six-copy win rate is a capture rate
  (F-065); 7D: 35 of 173 one-learner champions above 1/24 solo on a fresh bank, one team above 6/24 (63 of 150; F-081);
  ranking half of H-071 inconclusive; head-to-head strength unmeasured because no game seats two policies.
- **Open.** RQ-015, RQ-049, RQ-050, RQ-059, RQ-061 to RQ-067.
- **Next step.** The payoff matrix (S2): P1's heterogeneous-slots slice, then 7D's second pass (panel and pairwise),
  games only. It is the central artefact: it gives the empirical game for RQ-066, the ranking for RQ-050, the
  individual-against-population comparison (owner item 12), and the evaluation object that domains G, J and K reuse.
  Then a reduced 7A pilot (one copy against three copies, equal episodes, four seeds).
- **Cost.** 7D second pass 2 to 4 h of games; 7A pilot 8 cells, about 10 to 15 h (the full 7A is 33 h).
- **Information gain.** High for the payoff matrix (cheap, unlocks four domains); medium for the 7A pilot.

### G. Generalisation and robustness

- **Evidence.** One fresh seed bank exists (F-081); the 6B arms scored about 10 solo wins of 150 higher on fresh seeds
  than their own end tournaments, unexplained (OPEN_QUESTIONS, 7D); five generalise lessons untested as a variant
  family (RQ-017); simulator sweeps deferred (RQ-022); no held-out arena, size, terrain, resource, participant count,
  hazard, duration or observation-quality evaluation of any champion.
- **Open.** RQ-013, RQ-017, RQ-019, RQ-022, RQ-036, RQ-047, RQ-054, RQ-058, RQ-065, RQ-067.
- **Next step.** The generalisation grid (S3): evaluate the existing champions, without training, on held-out
  families. Axes, each one change from the training distribution: arena size (smaller, larger), terrain seed and
  terrain type, resource count (water, food), participant count (fewer and more tributes than 24), hazard level
  (circle speed, chaos), episode duration (`max_days`), opponent kind (archetype fields, P1 pool), and observation
  quality (noise, dropped inputs, delay, behind P17 and a new observation-wrapper option). The first pass uses the 35
  champions already above 1/24 solo. Prerequisites: P2, P8, P3, P17 (arena and rule families), and an
  observation-perturbation wrapper (S4).
- **Cost.** About 35 champions x 12 conditions x 150 games is 63,000 games; at 10 games a second that is about
  1.8 h, band 1 to 4 h (the rate is an assumption).
- **Information gain.** High: it is the largest unmeasured axis, needs no training, and tells whether competence is
  specific to the training distribution, which every training domain needs to know before claiming a gain.

### H. Emergent behaviour

- **Evidence.** Cold graduates hide (F-051); most sampled 0.10-rule champions attack when hurt (F-052, sampled from
  winners); the 64-game champions play differently from the frontier's (F-070); violence does not emerge from the win
  objective alone (F-041). All from replays and small samples.
- **Open.** RQ-016, RQ-037, RQ-055, RQ-060.
- **Next step.** Quantitative descriptors first (the charter's rule): P10 writes per-game descriptors (attack share by
  health state, time to first combat, hiding, resource visits, state-visitation grid); P18 clusters them with a
  bootstrap over runs. Applied to saved champions, with no training. Then behaviour against rank in the payoff matrix.
- **Cost.** P10 and P18 5 to 6 days of engineering; descriptor games for 35 to 100 champions, 2 to 4 h.
- **Information gain.** Medium to high: it converts F-051 and F-070 from anecdote to a measured space, and is the
  prerequisite of quality-diversity (J).

### I. Memory, temporal reasoning and planning

- **Evidence.** None. No question is registered; the charter gates the domain on a measurement.
- **Open.** None (see RQ-NEW-F).
- **Next step.** P19: an offline estimate of how predictable the next outcome is from the current perception vector
  on recorded games. A recurrent brain (P20) is built only if the gap is large. The cheap partial version: compare a
  feed-forward predictor of the next state with and without the previous three observations, on recorded games.
- **Cost.** P19 3 to 4 days; analysis under 1 h machine time; P20 a week, conditional.
- **Information gain.** High for the number it produces (it can close the domain at negligible cost); low for P20.

### J. Evolutionary dynamics and open-ended learning

- **Evidence.** The GA does not learn as configured (F-071, F-072); the curriculum does not help it (RQ-009); the
  warm GA forgets (F-073). No population-level dynamics have been measured because no population has learned.
- **Open.** RQ-009, RQ-023, RQ-027, RQ-041.
- **Next step.** Definitions before runs: novelty (distance to an archive of behaviour descriptors), diversity
  (occupied cells of a MAP-Elites grid), complexity (declared, for example description length of the policy's
  behaviour). Then a league of frozen champions (P1) as a population whose payoff matrix is measured over time, with
  checkpoints (P6): is the league transitive or cyclic, does its best member keep improving (a stagnation metric on
  the population, shared with domain C's)? A quality-diversity trainer (P21) waits on the A audit.
- **Cost.** Definitions 0 h; league dynamics from saved checkpoints 2 to 6 h of games; P21 a week and a pilot of
  about 10 h, conditional.
- **Information gain.** Medium; high only if the audit rescues evolution.

### K. Interdisciplinary connections

- **Evidence.** Three engineering questions only (RQ-018, RQ-021, RQ-056); the literature review section 12
  proposes links; none has a registered, falsifiable question.
- **Open.** RQ-022 (simulator sweeps) is the closest.
- **Next step.** One falsifiable question per field, each answered from an existing artefact where possible:
  - Ecology: does resource scarcity shift the share of attack against flight (Leibo 2017's prediction), a sweep of
    water count against attack share (P22), games only.
  - Economics and contest theory: is a Gamemaker lever a contest-success-function change; does the circle's speed
    set the survivor's equilibrium (RQ-NEW-K).
  - Evolutionary game theory: the payoff matrix's replicator dynamics, the fixed points of a mixed population
    (from S2, no new games).
  - Complex systems and dynamical systems: the learning curve as a trajectory; is promotion a bifurcation; does
    the response of a run to a rate change show hysteresis (6F gives 32 runs of curves already).
  - Information theory: action entropy conditional on observed state bins (P18); the bits of the observation the
    policy uses (pruning and P19).
  - Network science: the encounter graph of a game (who meets whom, who kills whom), degree distributions by
    kind of champion (needs P2 and per-game kill lists).
- **Cost.** Mostly 0 to 3 h of games; P22 contest sweep 4 to 8 h (band 3 to 12).
- **Information gain.** Medium each, individually cheap; the payoff-matrix and entropy items are the ones that cost
  no additional games.

## 3. Cross-cutting items new to this page

- **S1 stagnation metric redesign and retrospective validation** (owner item 8): defines progress, stagnation, mastery,
  recovery, forgetting, floor exposure; validated on the existing 99 runs plus 32 from 6F before any trigger uses it.
  0 h machine. Gates domain C stages 5, 7, 9 and the stagnation metric for J.
- **S2 champion payoff matrix** (owner item 10): P1 slice, P3 panel and pairwise structures, P2, P8, saved
  champions; outputs `pairwise.csv` and a ranking with intervals. Games only.
- **S3 generalisation grid**: the held-out families above, built on P17 and P3's manifest, with the training family
  recorded per game so in and out of distribution are labels in `games.csv`.
- **S4 observation-perturbation wrapper**: noise, dropout, delay on the perception vector at evaluation time only,
  behind a flag that leaves the golden baseline unchanged. 1 to 2 days.
- **S5 instrumentation (owner item 6)**: optional diagnostics off by default (dormant units, effective rank, update
  statistics, per-step recording for P19). Approved in principle after stage 2; behavioural equivalence, checkpoint
  compatibility and overhead measured. Runs through the reviewed engineering process.
- **S6 individual against population competence** (owner item 12): the same champion scored solo, as K copies, and
  in the pairwise field; a within-champion contrast. A product of S2 and 7D's solo and team columns.

## 4. Dependency graph

Arrows read "enables". Dashed arrows are soft: the downstream step can run without it, with less power or less
meaning.

```mermaid
flowchart LR
  subgraph Eng[Instrumentation and engineering]
    P2[P2 per-game outcome file]
    P8[P8 held-out seed bank]
    P6[P6 checkpoints]
    P5[P5 transition counter]
    P1s[P1 slot slice: two policies per game]
    P1[P1 opponent pool]
    P10[P10 behaviour recorder]
    P14[P14 reward registry]
    P15[P15 architecture flags]
    P16[P16 pruning]
    S4[S4 observation wrapper]
    S5[S5 diagnostics]
  end
  P3[P3 cross-tournament]
  S2[S2 payoff matrix]
  P17[P17 arena families]
  S3[S3 generalisation grid]
  S1[S1 stagnation metric]
  P18[P18 behaviour analysis]
  P19[P19 observation information]
  AUD[A audit of GA and NEAT]
  P2 --> P3
  P8 --> P3
  P1s --> P3
  P3 --> S2
  P3 --> P17 --> S3
  S4 --> S3
  S2 --> S3
  P2 --> P10 --> P18
  P6 --> P1
  P1s --> P1
  S2 --> K1[K game theory and contest sweeps]
  P18 --> K2[K information theory and networks]
  P18 --> H[H emergent behaviour]
  P10 --> P19 --> I[I memory: recurrent brain?]
  P10 --> J[J quality-diversity and league dynamics]
  S2 --> J
  P6 --> J
  AUD --> HY[Hybrid neuroevolution]
  AUD --> J
  S1 --> C5[C stages 5 and 7: patience, recovery]
  S5 --> S1
  C5 --> C9[C stage 9 integrated, stage 10 confirmation]
  P5 --> F7A[F 7A copy counts]
  P1 --> F7C[F 7C self-play compositions]
  P14 --> D[D sparse against dense]
  P15 --> E[E width, depth, regularisation]
  P16 --> CL[Growth and pruning]
  E -.-> CL
  S3 -.-> E
  S3 -.-> D
  S3 -.-> C9
  S2 --> F7A
  H -.-> D
  S6[S6 individual against population] --- S2
```

| Step | Enables | Needed by | Kind |
| --- | --- | --- | --- |
| P2 outcome file | P3, P10, S6, reanalysis of RQ-054 | every evaluation | hard |
| P8 seed bank | P3, S3 | every confirmatory evaluation | hard |
| P1 slot slice | P3 panel and pairwise, S2 | F, G, J, K | hard |
| P3 cross-tournament | S2, P17, S3 | F, G, J, K | hard |
| S2 payoff matrix | RQ-050, RQ-066, S6, J league dynamics, K game theory | 4 domains | hard for F and J, soft for G |
| S3 generalisation grid | a meaning for any training gain (in against out of distribution) | B, C, D, E | soft but the most valuable condition on claims |
| P10 recorder | P18, P19, J's grid | H, I, J, K | hard |
| S1 stagnation metric | curriculum stages 5, 7, 9 and J's population stagnation | C, B, J | hard (owner's gate) |
| A audit | hybrid neuroevolution, J | A, J | hard (a result of "does not learn" is only usable after it) |
| P15, P16 | E, growth and pruning | E | hard |
| S5 diagnostics | S1 (plasticity covariates), P19 | B, C, I | soft, after stage 2 |
| 6F stage 2 | the curriculum stages' batch and decay choices | B, C | soft; frozen, running |

## 5. Prioritisation by information gain within the budget

Budget (RESEARCH_DECISIONS.md item 3): 135.92 h elapsed. Stage 2 ceiling 33 h (approved). 40 h confirmation and
replication reserve. 62.92 h exploratory if stage 2 uses its full ceiling. Neither reserve authorises a campaign;
every line below is a proposal that needs its own resource plan.

Ranking rule: information gain per machine-hour, then dependency (a step that unlocks others goes before its
dependents), then the exploratory or confirmatory track.

| Rank | Step | Domain | Track | Cost (h) | Information gain | Why here |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | S1 stagnation redesign and retrospective | C, B | exploratory | 0 | high | gates 3 stages; no training |
| 2 | A audit of GA and NEAT | A, J | engineering | 0 | high | decides whether J and hybrids exist |
| 3 | S2 payoff matrix (7D second pass) | F | exploratory | 2 to 4 | high | four domains read it |
| 4 | S3 generalisation grid on existing champions | G | exploratory | 2 to 6 | high | largest unmeasured axis |
| 5 | P10, P18 descriptors on saved champions | H, K | exploratory | 2 to 4 | medium to high | the quantitative step the charter requires |
| 6 | P19 observation information | I | exploratory | under 1 | high per hour | may close a domain |
| 7 | Pruning of trained champions (P16) | E | exploratory | 2 to 4 | medium | redundancy bears on growth, K |
| 8 | Sparse against dense at seeds (P14) | D | exploratory | 8 to 16 | high | run-level evidence missing |
| 9 | Width, depth, value-net, dropout (P15) | E | exploratory | 8 to 12 | medium to high | no run-level result |
| 10 | Curriculum stage 3 (reset ablation) | C | exploratory | 20.6 | medium | already designed; conditional on rank 1 |
| 11 | Reduced 7A copy-count pilot | F | exploratory | 10 to 15 | medium | after rank 3 |
| 12 | Contest sweep, K games-only items | K | exploratory | 3 to 8 | medium | cheap, falsifiable |

Proposed split of the 62.92 h exploratory pool: ranks 3 to 7 and 12 together about 12 h (games only); rank 8 about
10 h; rank 9 about 10 h; rank 10 up to 20.6 h if rank 1 passes, otherwise freed for rank 11 (12 h); remainder about
6 h unallocated. That sums to about 60 h and keeps a margin; it is a ceiling by the stage rule (stop at the
conservative cost), not a target.

Proposed use of the 40 h confirmation reserve, in order: a fresh-panel evaluation of the six-copy champion
`decay_slow_s22/ppo` at 63 of 150 with the winner's-curse correction (item 10), about 1 h of games; the fresh-seed
confirmation of 6F stage 2 on its prospective criteria, up to 17 h; curriculum stage 10 only if stages 5 and 7 each
help (up to 20.6 h, held back otherwise); teacher-anchored PPO and the replication portfolio (item 11) draw the
rest by a reviewed plan. Not all of these fit: 1 + 17 + 20.6 = 38.6 h leaves 1.4 h, so the portfolio of item 11 is
funded from the exploratory pool or from unused stage 2 contingency, which returns to the unallocated budget.

What is not prioritised and why: growth at seeds (waits on E), the legality mask to 18 seeds (about 57 h, recorded as
probably not worth it), the full 7C league (120 h, beyond the budget), P20 recurrent brain (waits on P19), a
quality-diversity trainer (waits on the audit and on P10).

## 6. The long-term hypothesis

**Hypothesis (co-adaptation, stated as a hypothesis, not a finding).** In this environment the best achievable
competence is not the sum of a best optimiser, a best architecture, a best curriculum and a best opponent population,
each tuned alone. The four co-adapt: the optimal learning-rate schedule depends on the lesson boundaries (6C and
6D point toward this, F-080 and F-082a), the optimal curriculum depends on what the network can represent (width and
plasticity), and the opponent population changes the curriculum's difficulty as it improves. If so, tuning one factor
holding the rest fixed finds a local optimum, and the interactions are where the remaining gain is.

What would support it: non-additive effects in a factorial crossing two of the four factors (for example width by
schedule, or opponent pool by curriculum), with an interaction interval excluding zero at the run level. What would
contradict it: additive effects across factors over several crossings, or an interaction smaller than the
between-run variation (RQ-072). What would not decide it: any single-factor sweep. Not testable until at least two
of the domains E, C and F each have a run-level main effect to cross; sequenced after ranks 8 to 11. The same
hypothesis predicts open-ended dynamics (J), because a co-adapting population has no fixed optimum; that prediction
needs the stagnation metric of S1 applied to the league. Nothing is claimed.

## 7. Proposed registry changes

Highest existing ids are RQ-089 and H-115. The registry owner assigns ids; placeholders are used and do not collide
with the RQ-NEW-1 to RQ-NEW-n of CURRICULUM_OPT_ROADMAP.md section 6 (these are lettered). All are `proposed`,
exploratory origin, and cite no findings beyond those named.

| Placeholder | Domain | Question | Depends on |
| --- | --- | --- | --- |
| RQ-NEW-A | G | Does a champion's solo competence hold on held-out arena families (size, terrain, resource count, hazard level, duration), and which axis costs the most? | P2, P8, P3, P17 |
| RQ-NEW-B | G | How does competence degrade under observation noise, dropped inputs and delay, and does the ordering of champions change? | RQ-NEW-A, S4 |
| RQ-NEW-C | G | Does a champion trained at 24 participants hold at other participant counts, and does the six-copy capture rate scale with the chance line? | RQ-NEW-A, EXP7 2.1 |
| RQ-NEW-D | F, G | Does individual solo competence predict competence as a population member (K copies, pairwise), within champion? | S2, RQ-050 |
| RQ-NEW-E | H | Do quantitative behaviour descriptors (attack share by health, time to first combat, hiding, visitation) separate champions into reproducible clusters, and do they predict rank in the payoff matrix? | P10, P18, S2 |
| RQ-NEW-F | I | How much of the next outcome is predictable from the current perception vector, and does a three-observation history add information? | P10 per-step recording, P19 |
| RQ-NEW-G | cross | Do optimiser, architecture, curriculum and opponent population interact (section 6)? Crossing two factors at four seeds. | RQ-NEW-A, E results, rank 8 to 11 |
| RQ-NEW-H | E, constructive | How much of a trained PPO champion's network can be pruned at no competence loss, and does it differ by lesson reached? | P16 |
| RQ-NEW-I | A, J | Is evolution's failure (F-071, F-072) a method result or a configuration defect, by an implementation audit with a unit-test oracle? | none |
| RQ-NEW-J | J | Is a league of frozen champions transitive or cyclic over checkpoints, and does its best member keep improving (population stagnation)? | S2, P6, S1 |
| RQ-NEW-K | K | Does resource scarcity or circle speed shift attack share and the survivor equilibrium as contest theory predicts? (Narrows RQ-022.) | P22, P3 |
| RQ-NEW-L | K | What is the empirical game's structure (replicator fixed points, effective rank of the payoff matrix, encounter-graph degree distribution) by kind of champion? | S2, P2 |

Hypotheses (placeholders H-NEW-A onward; ids from H-116): H-NEW-A competence falls with arena or participant-count
shift by more than seed noise (null: it does not); H-NEW-B the champion ordering is stable under observation noise
(null: ordering changes); H-NEW-C individual solo competence does not predict population competence within champion
(this is the null and the likely reading of F-063); H-NEW-D descriptors predict payoff-matrix rank beyond solo rate;
H-NEW-E a three-observation history adds no information (null; supports skipping P20); H-NEW-F pruning removes at
least half the weights at no loss; H-NEW-G the optimiser-by-curriculum interaction is non-zero at the run level (the
section 6 hypothesis, one crossing).

Status changes proposed for the owner: none to existing questions. Edits proposed to RESEARCH_ROADMAP.md: replace the
"Then" table's version-numbered rows with the rank order of section 5 and link this page; add a P-item row for S1 to
S6 to PREREQUISITE_GRAPH.md.

## 8. Limits of this page

- Costs are rough; none was measured for the new items, and generalisation games are taken at 10 games a second.
- "Information gain" is the writer's judgement, not a computed expected value.
- 6F stage 2 timing must stay comparable, so no heavy work runs while it trains; the engineering items are for
  after it or for an isolated branch, and nothing here changes a running experiment's code.
- The domain counts (B 24, C 17, G 10, D 10, F 9, E 5, A 4, J 4, K 3, H 3, none in I) come from a script read of the
  registry's domain field, not a row-by-row check.
- Not independently reviewed. A cross-check of facts and terms is required before any item moves to a registry.
