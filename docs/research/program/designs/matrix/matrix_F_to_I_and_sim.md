# Completion matrix, part 2: campaigns F to I and the simulator, populations and institutions

Lane: concept-by-concept implementation and evidence audit under item 3 of the owner's 2026-12-26 mandate
([RESEARCH_DECISIONS.md](../../RESEARCH_DECISIONS.md)), covering campaigns F (architectures), G (representation and
interpretability), H (adaptation and efficiency), I (generative modelling) and items 7 to 16 (simulator, populations,
institutions). Written 2026-12-26 from the code at 12dd168 (main is now d691004, after the instrumentation merge), branches `dev-0.13.0` and `proto-numba`,
and the knowledge base. Nothing was run, built or launched for this page; no tests were run.
Evidence grade of this page: audit (reading), not measurement.

## 1. How to read this page

Scope: campaigns F to I and the simulator, population and institutional concepts (mandate items 4 and 7 to 16,
[RESEARCH_DECISIONS.md](../../RESEARCH_DECISIONS.md), 2026-12-26). Implementation status and evidence status are kept
apart. Implementation: missing, partial, implemented, validated, integrated. Evidence: untested, exploratory,
preliminary, confirmed within scope, independently replicated, inconclusive, unsupported, requires replication.
Where FINDINGS.md uses its own grade (supported, contradicted, and so on) the grade is translated and the finding id is
given. Effort: S under 1 day, M 1 to 3 days, L 1 to 2 weeks, XL over 2 weeks. Phases: P1 January, P2 February to
March, P3 April to May, P4 June; "post" means after June 14 with the reason given.

What was checked, and how. Code: `hunger_games/` and `experiments/` on branch `exp6f-log` (same tree as main at
d691004, main after the instrumentation merge), by reading and grep (no code was run for this page). Branch `dev-0.13.0` (557eae6) by `git show` and
`git diff --stat`: it holds `research/outcomes.py` (P2), `research/seeds.py` and `experiments/seed_banks/` (P8),
`research/ranking.py` and `experiments/cross_tournament.py` (P3), the 7D manifests and their tests. It does not hold
`training/pool.py`, so the opponent pool (P1) is not built anywhere. `proto-numba` (e30c397) holds the numba prototype.
The instrumentation (`RLConfig.instrument`) is merged in main as d691004, independently reviewed, with behaviour-neutrality tests in `tests/test_instrumentation.py`; this lane saw it earlier only as uncommitted edits and did not re-read the final code. Knowledge base:
FINDINGS.md, RESEARCH_QUESTIONS.yaml, EXPERIMENT_REGISTRY.yaml, designs/EXP7_*.md, OPPONENT_POOL_ARCHITECTURE.md,
P2_P8_P3_SPEC.md, PREREQUISITE_GRAPH.md, PROGRAM_ROADMAP_2027.md, INSTRUMENTATION_PLAN.md, NUMBA_FEASIBILITY.md,
analyses/RETRO_BEHAVIOUR.md. Dependencies: requirements.txt lists only numpy, matplotlib, pandas, pillow, dearpygui, pyobjc, psutil, pyyaml, pytest, while the experiment interpreter also has PyTorch 2.5.1 with MPS, scikit-learn, umap and scipy (section 1.2); not verified: JAX, MLX, and the exact
grade text of every finding beyond those quoted; literature years are from memory of the canonical papers and are not
re-fetched (the literature lane owns verification).

### 1.1 Facts the whole page rests on

- Every brain is a stateless function of one 50-number vector (`perception.VECTOR_SIZE = 50`,
  `hunger_games/perception.py` line 221). The vector holds own bars, terrain under the feet, directions to the nearest
  water, grass, supply and the centre, the nearest other tribute only, the Gamemaker's circle, the clock, and four
  "field" numbers. `Perception.nearby_players` is a full list of everyone in sight, but `to_vector` keeps one. There is
  no map patch, no history and no entity list in the vector.
- The only learned architecture is a plain numpy MLP with hand-written backprop (`brain/mlp.py`, default hidden
  (64, 32), tanh, 5,872 parameters at 50 inputs and 16 outputs per RETRO_BEHAVIOUR Question 5). The value network is the
  same class. There is no autodiff, no PyTorch, no GPU path. Parallelism is a `ProcessPoolExecutor` over whole games
  (`training/common.py` lines 1058 to 1160); one game is never vectorised.
- Rates: the release report gives about 70,000 environment steps a second and 14.5 to 15.5 games a second at six
  workers (COMPUTE_BUDGET.md); a cold PPO run with the lesson schedule at 64 games per update is 1.0 h expected and 1.5 h conservative
  (measured in 6F: S64 median 0.85 h, range 0.49 to 1.19, n=8; S128 1.35 h; constant-rate C64 1.87 h, C128 3.57 h),
  plus the 210 s cooldown (0.06 h) per run, so a cell is budgeted 1.06 h expected and 1.56 h conservative; games-only evaluation about 10 games a second in the roadmap's assumption. These are the unit costs used for
  the compute columns. A new architecture's cost per update is not measured and is stated as an assumption each time.
- Champion sets: 173 distinct one-learner champions (7D tier 1 manifest; 35 above 1/24 on the fresh bank; 241 older ones form tier 2) and 247 champions in RETRO_BEHAVIOUR.md (an earlier set of saved champions, including six-copy and failed learners; their overlap was not reconciled). Rows that say 173 mean 7D tier 1; rows that say 247 mean the RETRO_BEHAVIOUR set.
- Existing representation work is behavioural, not neural: k-means, Ward clustering and a two-component PCA on 18
  behaviour descriptors of 247 champions (`analyses/RETRO_BEHAVIOUR.md` Question 1, exploratory), a parameter-count
  against wins table (Question 5, Spearman -0.24, p 0.37, 16 rows, exploratory). Nothing inspects weights, activations
  or hidden states.
- Existing diagnostics: the trainer records effective rate, transitions, per-minibatch entropy and clip norms only
  partly; INSTRUMENTATION_PLAN.md designs 15 items; per the coordinator the instrumentation merged in main (d691004) provides gradient norms (global and per layer), step norm and step-to-weight ratio, Adam sqrt second moment, applied rate, clip fraction, approximate KL, explained variance, and (full level) entropy before and after, KL per pass and explained variance after. It does not provide effective rank, gradient-noise scale, update cosine, phase timers, curriculum clocks or a promotion record, so MX-G02 and any row needing those stay missing and depend on a later addition (marked in the rows).

### 1.2 Decisions this page needs from the owner

1. **The autodiff question (D-F0).** Campaign F, G (autoencoders, probes, metric learning), H (LoRA, QAT, mixed
   precision) and I need gradients through architectures that the numpy MLP cannot express without a hand-written
   backward pass per layer. Option A: stay numpy-only, add a small reverse-mode autodiff module (about 400 to 600 lines,
   readable, slow); Option B: add PyTorch as an optional dependency, CPU first, MPS where it runs; Option C: hand-write
   backward passes per architecture (the current style; workable for GRU and one attention block, painful beyond).
   Nothing below depends on the choice except effort and the MPS rows; efforts assume Option B for F to I and say so.
   PyTorch 2.5.1 is installed in the experiment interpreter (the anaconda interpreter used for experiments) with MPS available, as are scikit-learn 1.8.0, umap 0.5.9, numba 0.62.1 and scipy 1.16.2 (reported by the coordinator, not re-checked by this lane); none is in requirements.txt, so using them means adding optional dependencies.
2. **Whether engineered observations are part of the frozen benchmark.** A new observation interface changes what a
   champion sees, so it is a new benchmark version, never a silent change to the default vector (frozen benchmark rule,
   item 7).
3. **Privileged oracles.** Any interface that gives full state (every tribute's position, health and inventory, true
   map) is labelled `oracle` in the manifest and is never entered in a partial-observability comparison. This page treats
   that as a standing rule (MX-F25).

### 1.3 Rules applied to every row

- New features default off; defaults in `config.py` do not change (planning gate). The 1e-4 floor candidate, `max_days`
  and the other recorded defaults are untouched.
- A new architecture is first tested for correctness (shape, gradient check by finite differences, seeded
  determinism, round trip through `champion.json`), then for learning on the imitation task (supervised copy of the
  voting teacher, cheap, no RL noise), then under PPO on the fixed 64-game ladder at four seeds, run level, paired by
  seed, one change at a time. A single-seed win is exploratory only (F-055, F-056b, F-059 all failed or stalled on
  replication or never replicated).
- "Matched budget" means equal learner interactions first (the transition counter, P5) and equal wall clock second,
  both reported (F-017, F-083a precedent). Parameter count is reported beside every result; Question 5 shows size alone
  does not order wins.
- Phase 1 to 4 placement assumes the PROGRAM_ROADMAP_2027.md ordering: stage 2 closed, payoff matrix and P19 first.
  Compute figures are elapsed machine-hours on the M1 at six workers unless stated and carry the assumption beside them.

## 2. Counts and the five highest-value gaps

120 concepts are recorded. Counts are of table rows in sections 3 to 7 (the checkable source), parsed from
those tables, not estimated. A row whose evidence cell says untested has no experiment; a few carry a parenthesis
naming the nearest related finding.

| Campaign | Rows | Implementation status | Evidence status |
| --- | --- | --- | --- |
| F architectures | 27 | missing 25, validated 1, partial 1 | untested 26, preliminary 1 |
| G representation | 18 | missing 14, partial 4 | untested 15, exploratory 3 |
| H adaptation and efficiency | 18 | missing 14, partial 2, integrated 1, implemented 1 | untested 14, preliminary 2, exploratory 1, confirmed within scope 1 |
| I generative | 12 | missing 9, partial 3 | untested 11, exploratory 1 |
| S simulator and populations | 45 | missing 30, partial 13, implemented 2 | untested 36, preliminary 4, exploratory 2, inconclusive 2, confirmed within scope 1 |
| All | 120 | missing 92, partial 23, implemented 3, validated 1, integrated 1 | untested 102, preliminary 7, exploratory 7, confirmed within scope 2, inconclusive 2 |

Target phases: P1 16, P2 31, P3 53, P4 3, post-June 14 17. Every post row states its reason in the table. Effort: S 28,
M 65, L 25, XL 2 (rows with a range count at their first value).

The totals say the position plainly: of 120 concepts, 92 are missing, 23 partial, 3 implemented,
1 validated and 1 integrated; 102 have no evidence at all. No row is independently replicated. The two
confirmed-within-scope rows are engineering facts (seeded determinism, F-066, for the frozen benchmark; the numba
backend's exactness on one machine), not research effects. This page found no evidence that any F to I technique helps or
hurts this simulator, except one-seed size and masking results of campaign E that are preliminary.

### The five highest-value gaps

1. **The memory question is unmeasured (MX-F27, F02, F03, F13, S17).** Every brain is stateless and the observation
   vector has no history, yet nothing says whether that costs competence. P19 (a 3 to 4 day offline tool) gates the
   recurrent brain, and stacking and engineered memory are cheap tests that come first. A clear answer either way
   settles about 10 rows of campaign F and S.
2. **No game seats two different policies (MX-S27, S31, S32, S33).** P1's heterogeneous-slot factory is designed but
   unbuilt; P2, P8, P3 exist only on `dev-0.13.0`, a branch that predates 6D to 6F and must be rebased, not merged.
   Without it head-to-head strength, cycles, exploitability, leagues and pool training (RQ-064 to RQ-067) cannot be
   measured. 7D's single confirmatory test was inconclusive (F-081a).
3. **Saved champions have never been opened (MX-G01, G02, G08, G09, G11, G18).** 173 distinct champions (35 above
   chance) exist with weights; ablation, probes, effective rank and CKA need a read-only recording hook and about 5
   to 8 hours of games, no training. It turns the mandate's mechanism diagnostics into results soonest.
4. **Generalisation and noise panels on existing champions (MX-S44, S13, I12).** No champion has been evaluated off
   its training distribution except by opponent field; about 63,000 games (about 1.8 h, assumed rate) cover arena,
   resource, hazard, size and noise axes. It also supplies the baseline every later environment version needs.
5. **No shared substrate for non-MLP learners (D-F0, MX-F23, F24).** About 45 rows across F, G, H and I need an
   autodiff or framework decision and the minimap and entity-set observation interfaces. Until the owner picks
   option A, B or C (section 1.2) the effort estimates for those rows carry an extra uncertainty of the size of
   the choice (a week or more).



## 3. Campaign F: architectures and observation interfaces

Common to every F row unless a row says otherwise. Dependencies: the autodiff decision D-F0 (section 1.2), an
architecture registry beside `BRAIN_REGISTRY` and a `NeuralConfig` option that selects it (new field, default
`"mlp"`), a champion-file extension so the architecture round-trips (`research/artifacts.py`, `load_champion_spec`), and
P5 (the transition counter, already in 0.12.3 for training and validation) for equal-interaction comparisons.
Required comparison: against the 64x32 MLP on the same observation, then against the MLP given the same information
by hand (stacked or engineered), so an architecture is credited only for what the information alone does not buy.
Confound shared by all: parameter count, information content of the interface, and training cost per update differ at
once; each arm reports all three. Replication: four seeds at run level paired by seed for any claim; a one-seed result
stays exploratory (F-055, F-056b). Evidence on any non-MLP architecture here is untested because none exists.

| ID | Concept and mechanism | Literature | Impl | Code today | Evidence | Effort | Compute | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MX-F01 | Stateless MLP: dense layers on the 50-number vector, no memory | Rumelhart, Hinton, Williams 1986; PPO Schulman 2017 | validated | `brain/mlp.py`, `brain/neural.py`, `tests/test_brains.py`, goldens | preliminary | S (audit) | 0 h (reads F-054 to F-058) | P1 |
| MX-F02 | Observation stacking: concatenate the last k vectors so a stateless net sees a short history | Mnih et al. 2015 (DQN frame stack) | missing | none | untested | M | 12 cells x 1.0 h = 13 h expected, 19 h conservative (assumes a 3x wider first layer costs under 20 percent) | P2 |
| MX-F03 | Engineered persistent memory: hand-built features (last-seen enemy position and age, recent damage, ticks since eating, supply remembered) appended to the vector | Hausknecht and Stone 2015 (the memory problem under partial observability) | missing | none | untested | M | 12 cells = 13 h expected, 19 h conservative | P2 |
| MX-F04 | CNN: convolve learned filters over a local map patch, sharing weights across positions | LeCun et al. 1989; Krizhevsky et al. 2012 | missing | none (no spatial observation exists) | untested | L | about 30 h (12 cells; assumes 3x slower updates, not measured) | P3 |
| MX-F05 | Receptive fields: the input region one unit depends on; grows with depth, kernel, stride | Luo et al. 2016 (effective receptive field) | missing | none | untested | S | under 0.1 h (analysis on a built CNN) | P3 |
| MX-F06 | Stride, padding, pooling: control output size, border handling and local invariance | LeCun et al. 1998 | missing | none | untested | M (inside F04) | 4 cells = 5 h expected, 7 h conservative | P3 |
| MX-F07 | Translation equivariance: shifting the input patch shifts the feature map; tested, not assumed | Cohen and Welling 2016 | missing | none | untested | S | under 0.1 h | P3 |
| MX-F08 | Depthwise separable and dilated convolution: fewer parameters, wider reach | Chollet 2017; Yu and Koltun 2016 | missing | none | untested | M | 4 cells = 5 h expected, 7 h conservative (after F04) | P3 build, experiment post (reason: a 17 by 17 patch is too small for the saving to matter; confirm with F05 first) |
| MX-F09 | Graph neural network over tributes in sight (nodes) with distance edges | Scarselli et al. 2009; Battaglia et al. 2018 | missing | none; `Perception.nearby_players` supplies the nodes | untested | L | about 20 h (assumes 8 cells) | post (reason: needs F24 entity interface and F16 as the stronger baseline; the number of visible entities is not measured, so the benefit over attention is unknown) |
| MX-F10 | Message passing: each node sums transformed neighbour messages for k rounds | Gilmer et al. 2017 | missing | none | untested | M (with F09) | with F09 | post (same reason) |
| MX-F11 | Graph pooling and DiffPool: learned soft clustering of nodes into a coarser graph | Ying et al. 2018 | missing | none | untested | M | with F09 | post (reason: a graph of at most 23 other tributes does not need coarsening; implement only as a teaching module) |
| MX-F12 | Simple recurrent network: hidden state carried tick to tick | Elman 1990 | missing | none | untested | L (trainer path) | 12 cells = about 24 h expected, 35 h conservative (sequence minibatches slow the update; assumed 2x) | P3 |
| MX-F13 | GRU: gated recurrent unit with update and reset gates | Cho et al. 2014 | missing | none | untested | L | 12 cells = about 24 h expected, 35 h conservative (assumed) | P2 (the representative recurrent brain, gated by F27) |
| MX-F14 | LSTM: memory cell with input, forget and output gates | Hochreiter and Schmidhuber 1997 | missing | none | untested | M (after F13) | 12 cells = about 24 h expected, 35 h conservative (assumed) | P3 |
| MX-F15 | State-space model (S4, Mamba): linear recurrence with structured transition, parallel scan | Gu et al. 2022; Gu and Dao 2023 | missing | none | untested | L | about 20 h (assumed) | post (reason: needs the recurrent trainer first; episodes are at most 576 ticks, so the long-range advantage is not obviously needed) |
| MX-F16 | Entity attention: attend over the set of visible entities with a query from the self state | Vaswani et al. 2017; Zambaldi et al. 2019 (relational RL) | missing | none | untested | L | about 30 h (assumed) | P3 |
| MX-F17 | Multi-head attention: several attention maps in parallel, concatenated | Vaswani et al. 2017 | missing | none | untested | M (inside F16) | 4 cells = 7 h expected, 10 h conservative | P3 |
| MX-F18 | Positional encoding: give order or relative position to tokens (sinusoidal, learned, relative dx and dy) | Vaswani et al. 2017; Shaw et al. 2018 | missing | none | untested | S | with F16 | P3 |
| MX-F19 | Causal attention over a history window: each step attends only to earlier steps | Vaswani et al. 2017; Parisotto et al. 2020 (GTrXL) | missing | none | untested | M | 8 cells = 14 h expected, 21 h conservative (assumed) | P3 |
| MX-F20 | Transformer block: attention plus feed-forward with residual links and layer norm | Vaswani et al. 2017 | missing | none | untested | M | with F16 and F19 | P3 (one-block minimum) |
| MX-F21 | Linear and kernelized attention: replace the softmax by a feature map to make cost linear | Katharopoulos et al. 2020; Choromanski et al. 2021 | missing | none | untested | M | 4 cells = 7 h expected, 10 h conservative | post (reason: windows and entity sets are too short for quadratic cost to bind; build as a unit-tested teaching module if time remains) |
| MX-F22 | Mixture of experts: a gate sends each input to top-k small networks | Shazeer et al. 2017; Fedus et al. 2022 | missing | none | untested | M | 8 cells = 12 h expected, 17 h conservative (assumed) | post (reason: no evidence capacity is limiting, and 16-unit nets match 64x32 for warm learners in RETRO Question 5; test F01 capacity sweep first) |
| MX-F23 | Minimap interface: a window of terrain, supply, tribute and hazard channels centred on the player, limited to the vision radius | Mnih et al. 2015; Vinyals et al. 2019 (AlphaStar minimap) | missing | none | untested | M | 0 h (build); validation 2 h of games | P2 |
| MX-F24 | Entity-set interface: a padded, masked list of the visible tributes and supplies with relative features, replacing the nearest-only slot | Zambaldi et al. 2019; Vinyals et al. 2019 | partial | `Perception.nearby_players` exists; `to_vector` keeps one | untested | M | 0 h (build) | P2 |
| MX-F25 | History interface: ring buffer of past observations or actions exposed to the brain | Hausknecht and Stone 2015 | missing | none (shared with F02, F19) | untested | S | with F02 | P2 |
| MX-F26 | Privileged full-state oracle kept apart from partial-observability comparisons: full positions, health, inventories, true map, labelled `oracle` | Pinto et al. 2018 (asymmetric actor-critic); Vinyals et al. 2019 | missing | none; the existing `field_*` inputs are a mild, documented leak of the nightly sky | untested | S | oracle value net trained alongside: 4 cells = 5 h expected, 7 h conservative | P3 |
| MX-F27 | Observation-information gate (P19): how much of the next outcome the current vector predicts, to decide whether memory is worth building | Hausknecht and Stone 2015; Cover and Thomas 2006 (mutual information) | missing | designed in PREREQUISITE_GRAPH.md (P19, 3 to 4 days); needs P10 per-step recording | untested | M | under 1 h on saved games | P1 |

### 3.1 Per-row notes for campaign F

**MX-F01.** Implemented: numpy MLP, Xavier default, tanh, legal-action mask option (`NeuralConfig.legal_mask`),
input mask (`input_mask`, `action_mask`) used by lessons. Validated: F-066 (seeded reproducibility, confirmed),
golden tests, `tests/test_brains.py`, `tests/test_masks.py`, `tests/test_initializers.py`. History: F-054 (grade
contradicted in FINDINGS.md: imitation needing 64x32), F-055 (one seed, fine-tune wins 18, 13, 10 of 75 by size, not
significant), F-056a/b, F-057 (Net2Wider preserves the policy, supported), F-058 (growing from 16 did not beat
64x32, preliminary), RETRO Question 5 (14 distinct champions, Spearman -0.20, p 0.49, exploratory; per parameter the
16-unit nets were best). Confounds: seed 0, different budgets, six-copy rules for those tournaments. Missing: a
run-level width and depth study under PPO on the ladder (P15, RQ-004, RQ-043; roadmap row 9, 8 to 12 h). Plan: P15
flags (separate value network, dropout, activation), three sizes at four seeds. Replication: the 64x32 default has
never been challenged at run level. Phase P1 here means writing the one-page audit that lists which claims in F-054 to
F-058 survive; the experiment itself belongs to campaign C-E rows outside this page.

**MX-F02, F03, F25 (memory by hand).** Why first: the stateless MLP cannot know where an enemy was a moment ago.
Whether that costs anything is unmeasured; the cheap test is to hand the MLP the history and see whether it helps.
Missing: a per-player observation buffer inside `Player`/`Game` (state must be reset per game and per episode, copied
into worker jobs, and kept out of golden hashes when off), wrapper in `NeuralBrain.decide`, input mask support.
Validation: with the option off, goldens byte-identical; with it on, a seeded game replays identically; stacked vector
equals the manual concatenation of past vectors (unit test); no leakage test (the buffer holds only what the player
perceived). Experiment: arms default, stack k=3, stack k=8, engineered memory; four seeds each on the fixed
ladder; primary outcome interactions to the criterion plus solo wins on a fresh bank; Holm over the three contrasts.
Confound: input width changes the first layer's parameter count; report it. Alternative explanation to test: gains
from the extra inputs acting as a regulariser, not as memory (control: stack of identical vectors, same width).
Dependencies: F27 (gate), P5. Replication: confirm any gain on fresh seeds before it enters the benchmark.

**MX-F04 to F08 (convolution).** Premise to check first: the vector has no spatial layout, so a CNN is meaningless
until F23 exists. Missing: Conv2D forward and backward (or autodiff), pooling, padding modes, a gradient check,
an architecture registry entry. Validation: finite-difference gradient check on every layer; a translation test
(F07: shifting the patch and the target by one cell shifts the logits' map; for a policy head with global pooling,
output invariant) ; receptive field computed analytically (F05) and measured as the nonzero gradient footprint;
parameter counts compared to the MLP on the same patch. Plan: build as layer options inside one `conv` brain, imitation
check on the voting teacher with the minimap (a net that cannot copy the teacher on a visible-state task is broken),
then PPO at four seeds. Comparisons: MLP on the flattened minimap (same information, no weight sharing) and MLP on the
vector. Confound: window size equals vision radius 8, so a 17 by 17 patch; most useful content is already summarised
in the vector's direction inputs (not measured). F08's benefit is parameter saving, which only matters if F04 beats the
flattened MLP; run F08 only after that.

**MX-F09 to F11 (graphs).** Missing everything. A graph over the tributes in sight is a set with distance edges, so it
reduces to F16 with a different aggregation; the comparison that matters is GNN against attention on the same entity
interface (F24). Validation: permutation invariance test (reorder nodes, output unchanged), message-passing against a
hand-computed two-node example, DiffPool assignment rows sum to one. Evidence: untested. Disposition: post-June 14
for experiments, with the reason stated in the table; a small tested implementation is allowed in P4 if the critical
path has slack.

**MX-F12 to F15 (recurrence and state space).** Missing: the trainer path is the real cost. PPO today shuffles
independent rows (about 21,700 rows an iteration in the 128-game example); recurrent PPO needs whole-trajectory
minibatches, hidden-state storage per row, truncated back-propagation through time, and hidden-state reset at episode
starts and across the six-copy slots. Validation: with a gate fixed open and weights tied, a GRU equals the hand
recurrence; carrying state across two ticks equals running the sequence; a recurrent brain with zero recurrent weights
matches an MLP exactly; a memory task (the policy must recall a past cue) that the MLP provably fails and the GRU
solves, so that "no gain on the game" can be read. History: none. Prior: PROGRAM_ROADMAP_2027.md plans P20 only if
P19 shows a gap; this page keeps that gate but builds the GRU anyway in P2 if F27 finishes first, because the gate
cannot show a recurrent net is unnecessary, only that the vector predicts well. Comparisons: F02/F03 (history by hand)
first; recurrence is credited only for gains beyond them. Confounds: hidden size, sequence length in BPTT, the effect
of multi-worker state handling. Replication: four seeds minimum, and a second environment version because memory
benefits should grow when perception noise (MX-S13) is on.

**MX-F16 to F22 (attention).** Missing: multi-head attention with masks (padding and visibility), relative-position
features, layer norm, residual wiring, backward passes. Validation: attention weights sum to one over valid entities;
permutation equivariance of the entity encoder; a mask test (padded entities receive zero weight and zero gradient);
causal test for F19 (changing a future step leaves earlier outputs unchanged); single-head equals multi-head with one
head; layer norm against a reference. F18: positional encoding is tested by a task where order matters and by showing
that removing it breaks that task and not a task where order does not. F21: kernelized attention against softmax
attention error on random inputs, and a measured cost crossover (not expected below hundreds of tokens). F22: expert
load balance (no collapse to one expert), top-k gate gradient check. Comparisons: entity attention against the MLP
on the nearest-only vector and against the MLP on a padded flattened entity list. Evidence untested for all.
Disposition: F16 to F20 in P3 as a single reviewed module; F21 and F22 post-June 14 with the reasons given.

**MX-F23, F24, F26 (interfaces).** Existing precedent: `input_mask`/`action_mask` lessons (F-026, preliminary: per-lesson
interface masks did not change what cold PPO became) and the legality mask (F-059 one seed, F-060 four seeds not
significant, same direction). Both are interface changes judged at low power. Rule: a new interface is a new
environment-observation version with its own id in the manifest, goldens untouched when off. F26 oracle: a critic that
sees full state and an actor that does not (asymmetric actor-critic) is allowed as a labelled arm; an actor that sees
the oracle is a separate result class never pooled with partial-observability results; a test asserts every oracle
interface sets a flag that the analysis scripts refuse to mix. The existing `field_known`, `field_strength`,
`strongest_remaining`, `my_rank` inputs are a documented partial leak (nightly sky); they stay in the frozen
benchmark.

**MX-F27.** P19 as designed: offline estimate of predictability of the next outcome from the vector on recorded games,
with a supervised predictor bound. Missing: P10 per-step recording. It is also the first G row's data source. A gap
result opens F13 with evidence; a no-gap result supports skipping recurrence for this simulator version only (the
simulator without belief states or noise, MX-S13).


## 4. Campaign G: representation learning and interpretability

Common to every G row. Data source: the 173 distinct champions of the 7D tier 1 manifest
(`experiments/cross_manifests/exp7d_tier1.yaml`, `exp7d_members.csv`, branch dev-0.13.0) plus 241 older ones, each a
`champion.json` of weights, and games replayed on a fresh seed bank (P8) to record states, hidden activations and
actions. Missing for all: a recording hook that stores the pre-activation and post-activation of each layer per
decision (a read-only forward pass; no change to play), a per-decision state file keyed by game seed and tick (P10's
per-step option), and an `analysis` module that holds the shared functions. Instrumentation merged in main (d691004) records
trainer-side numbers (rates, KL, entropy, clip norms) and not network-side ones, so it does not cover this.
Statistical rule: a representation claim is about the saved champions as sampled, not about methods (FINDINGS.md
rule 7); champions that share a run folder, seed or lineage are not independent (F-069, F-081 rule 8), so effects are
computed at the run level. A finding about representations is exploratory until a pre-registered prediction is
confirmed on champions not used to form it (hold out the 7D tier 2 set or fresh training seeds). Replication: any
claim that a structure (a dead unit, a direction, a cluster) means something needs an intervention (ablate or edit it
and observe behaviour), not a correlation alone.

| ID | Concept and mechanism | Literature | Impl | Code today | Evidence | Effort | Compute | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MX-G01 | PCA: rotate onto directions of largest variance; used on activations, weights or behaviour descriptors | Pearson 1901; Hotelling 1933 | partial | `analyses/scripts/retro_behaviour/retro_behaviour.py` (2 components on 18 behaviour descriptors, 247 champions); no activation or weight use | exploratory | S | under 0.2 h | P1 |
| MX-G02 | SVD and effective rank: singular values of weight and activation matrices; entropy-based effective rank measures how many directions are used | Roy and Vetterli 2007; Kumar et al. 2021 (implicit under-parameterization) | missing | named as an optional diagnostic in PROGRAM_ROADMAP_2027.md S5; not built | untested | S | under 0.2 h on saved champions; per-iteration cost to be measured if recorded in training | P1 |
| MX-G03 | k-means clustering of states, activations or descriptors | Lloyd 1982; MacQueen 1967 | partial | same retro script (k=7 chosen by silhouette 0.40, Ward cross-check ARI 0.71) | exploratory | S | under 0.1 h | P1 |
| MX-G04 | Spectral clustering: cluster by eigenvectors of a similarity-graph Laplacian | Shi and Malik 2000; Ng, Jordan, Weiss 2001 | missing | none | untested | S | under 0.1 h | P2 |
| MX-G05 | UMAP: nonlinear low-dimensional embedding preserving local neighbourhoods; for pictures, not for inference | McInnes, Healy, Melville 2018 | missing | none; umap 0.5.9 is installed in the experiment interpreter but not in requirements.txt | untested | S (if optional umap-learn) / L (from scratch) | under 0.1 h | P2 (optional dependency, owner decision) |
| MX-G06 | Linear probes: fit a linear model from a layer's activations to a named quantity to ask what the layer encodes | Alain and Bengio 2017 | missing | none | untested | M | under 0.5 h per layer set | P2 |
| MX-G07 | Feature attribution: gradient times input, integrated gradients, permutation importance, to ask which inputs drive a decision | Sundararajan et al. 2017; Simonyan et al. 2014 | missing | none; `brain/mlp.py` has the backward pass an input gradient needs | untested | M | under 0.5 h | P2 |
| MX-G08 | Neuron ablation: zero or mean-replace one hidden unit and measure behaviour change | Morcos et al. 2018 (on the importance of single directions) | missing | none | untested | S | 35 champions x 64x32 units x 30 games = about 67,000 games, about 2 h at 10 games/s (assumes 30 games a unit is enough, to be checked by power) | P2 |
| MX-G09 | Feature (input) ablation: remove an input group at test time | Breiman 2001 (permutation importance) | partial | `NeuralConfig.input_mask` hides inputs (used per lesson); no post-hoc ablation script | untested | S | 35 champions x 50 inputs x 30 games = about 52,500 games, about 1.5 h (assumed 10 games/s) | P1 |
| MX-G10 | Mechanistic interpretability: reverse-engineer a small circuit (which units compute "enemy near and hurt, attack") and verify by editing weights | Olah et al. 2020; Elhage et al. 2021 | missing | none | untested | L | 2 to 4 h of games for interventions | P3 (scope: one or two small champions) |
| MX-G11 | Representation similarity (RSA) and CKA: compare two networks' activations on the same inputs | Kriegeskorte et al. 2008; Kornblith et al. 2019 | missing | none | untested | M | 173 champions: 14,878 pairs on 2,000 states each; under 1 h | P1 |
| MX-G12 | Metric learning: learn an embedding in which similar states or behaviours are close (triplet or contrastive loss) | Hadsell et al. 2006; Schroff et al. 2015 | missing | none | untested | M | under 1 h | P3 |
| MX-G13 | Autoencoder: encoder and decoder trained to reconstruct the input through a bottleneck | Hinton and Salakhutdinov 2006 | missing | none | untested | M | under 0.5 h per dataset | P3 |
| MX-G14 | Denoising autoencoder: reconstruct clean input from a corrupted one | Vincent et al. 2008 | missing | none | untested | S (after G13) | under 0.5 h | P3 |
| MX-G15 | VAE: autoencoder with a probabilistic latent regularised toward a prior | Kingma and Welling 2014 | missing | none | untested | M | under 1 h | P3 |
| MX-G16 | Variational information bottleneck: penalise information about the input kept in a representation, used as a regulariser or as a probe of what is needed | Alemi et al. 2017; Tishby et al. 2000 | missing | none | untested | M | under 1 h as a probe; a PPO use is 12 cells = 13 h expected, 19 h conservative | P3 (probe), post (policy regulariser; reason: needs F01 audit and a stable hold-out) |
| MX-G17 | Contrastive and self-supervised representation learning of states (predict future, contrast positives and negatives) | van den Oord et al. 2018 (CPC); Chen et al. 2020 (SimCLR); Laskin et al. 2020 (CURL) | missing | none | untested | L | 1 to 2 h pretraining, then PPO arms 8 cells = 8 h expected, 12 h conservative | P3 for the pretraining and probe, post for RL use (reason: needs a measured representation deficit from G01 to G11 first) |
| MX-G18 | Retrospective analysis of existing champions with the tools above | none | partial | `analyses/RETRO_BEHAVIOUR.md` (behaviour descriptors, 247 champions), RETRO_RUN_LEVEL_TESTS.md; weights never inspected | exploratory | M | 2 to 4 h of games (roadmap rank 5, P10 and P18 descriptors) | P1 |

### 4.1 Per-row notes for campaign G

**MX-G01, G03, G18 (what exists).** RETRO_BEHAVIOUR.md Question 1 clustered 247 champions into k=7 behavioural kinds
(K1 hiders and non-learners, K3 and K4 experiment-4 cold and warm PPO, and so on) with a silhouette of 0.40; the
kinds are real but not sharply separated, k=4 to 6 give 0.38 to 0.39, and the first two components carry 34 and 27
percent of variance. Exploratory; descriptors were chosen by the analyst; champions of one run folder are not
independent; no prediction was held out. Confound: cold REINFORCE champions (34) dominate K1 by failing to
learn. Extension needed: the same PCA and k-means on hidden activations, so the question "do behavioural kinds
correspond to representational kinds" has an answer. Replication: F-081 E3 found the kinds re-emerge on fresh-game
descriptors (adjusted Rand 0.55 team, 0.67 solo over 54 champions, exploratory), which is the closest thing to a
replication. Both are exploratory labels, not confirmed kinds (H-071's "distinct kind" half is untested).

**MX-G02.** Why: a policy that collapses to a few active directions has low effective rank; the instrumentation
plan and the optimizer campaign want a measurement of dormant units and rank loss during training, and the saved
champions give the first cross-section for free. Plan: stable-rank and entropy-effective-rank of each layer's weights
and of activations over 2,000 recorded decisions; correlate with solo wins at the run level (Spearman, 173
champions, caveat F-069); do not claim rank explains competence without an intervention. Validation: matrices of known
rank (identity, rank-1, random) return the known values; numpy `svd` against a hand power iteration. Dependency:
recording hook; the per-iteration version is not among the diagnostics the merged instrumentation (d691004) provides (effective rank is absent there), so the per-iteration version needs a later addition.

**MX-G04, G05.** Spectral clustering and UMAP are for pictures and for a second opinion on k-means, not for
evidence. Spectral: a numpy implementation with `eigh` on a k-nearest-neighbour Laplacian is S. UMAP: from scratch is a
large job (fuzzy simplicial set, spectral initialisation, stochastic optimisation); the sensible route is an optional
dependency; the owner decides. Validation: two-moons and concentric circles where k-means fails and spectral
succeeds; UMAP trustworthiness score against PCA on the descriptor table. Evidence untested. Limit: embedding
distances are not quantitative; no inference from a UMAP picture.

**MX-G06.** Probes need targets with meaning: own health, nearest-enemy health, "will the policy attack within 3
ticks", "is water within sight", hazard distance, time since last seen enemy (needs F03/S09 style tracking).
Controls the plan must include: a probe on a randomly initialised network of the same shape, a probe with shuffled
labels, and probe capacity limited to linear (a high-accuracy nonlinear probe says the probe learned the task).
Validation: a synthetic network whose hidden units encode a known variable by construction, probe recovers it.
Confound: input variables are linearly present in layer 1 trivially; the informative layers are deeper.

**MX-G07.** Gradient-times-input and integrated gradients give an importance per input per decision; averaged over
games they give a profile per champion, comparable to G09's ablation profile (agreement is the validation: two
methods that disagree widely say neither is trustworthy; Adebayo et al. 2018 sanity checks, randomised-weights test,
are required). Existing: the MLP's backward pass can return input gradients without new maths. Tanh saturation makes
raw gradients small; report both.

**MX-G08, G09 (ablation).** G09 is cheap because `input_mask` exists. Plan: for each champion and each input group (own
bars, terrain, directions, nearest tribute, hazard, clock, field), replace by the neutral value `NeuralBrain` already
uses for hidden inputs ("nothing there"), play 30 games on a fresh bank, record solo win rate and behaviour
descriptors against the unablated champion on the same seeds (paired). Confound: ablated inputs put the network out of
its training distribution; mean-replacement and neutral-value replacement can disagree; report both. Neuron ablation:
64+32 units per champion; correct for multiplicity (Holm within champion), and treat "no change" as inconclusive unless
the interval excludes a stated margin. Replication: the same pattern in champions trained at different seeds (the five
6A to 6C training seeds are the natural set).

**MX-G10.** Scope warning: mechanistic claims about a 5,872-parameter MLP are feasible for narrow behaviours
(attack when hurt, FINDINGS F-052; flee at low health) and not for a champion's whole policy. Plan: pick a behaviour
that distinguishes two champions in the F-070 or F-052 data, find units whose ablation removes it, verify by
patching activations from the other champion, state the claim as "this unit set is necessary and sufficient for this
behaviour on this distribution". Evidence untested. Effort L because the interventions need design per behaviour.

**MX-G11.** Linear CKA between layer activations of two champions on shared states (Kornblith 2019); add
permutation and noise baselines; networks with different widths are comparable by CKA, not by weight distance.
Question it answers: do champions of the same behavioural kind (G18) share representations, and do seeds of the same
setting. Validation: CKA of a layer with itself is 1, with an orthogonal rotation is 1, with an independent random
layer is near 0; compare against a published implementation's values on a toy.

**MX-G12 to G17 (learned representations).** All of G12 to G17 train a model of the states, not the policy, so they run
offline on recorded states first (cheap, no RL), and only if a representation deficit or a useful latent shows up
do they go into the policy (post-June 14 for RL use, with the stated reason). Training data: recorded decisions from
the voting teacher, from the champions, and from random play (three sources, so a representation is not an artefact of
one policy). Validation per row: reconstruction error against PCA of the same dimension (an autoencoder that cannot beat
PCA is not learning anything nonlinear); VAE: KL and reconstruction reported separately, prior-sample sanity check,
posterior-collapse check; denoising: error at several corruption levels; VIB: the information-rate against accuracy
curve; contrastive: nearest-neighbour retrieval accuracy and linear-probe accuracy (G06) as the downstream test;
metric learning: triplet accuracy on held-out states and a degenerate-collapse check. Confounds: the vector has
discrete (one-hot terrain, kinds) and continuous parts; mixed reconstruction losses need weighting, reported.
Comparisons: PCA at equal dimension, random projection. The generative uses of G13 and G15 are cross-listed in
campaign I (MX-I01, I02). The VIB policy regulariser is a regularisation question (campaign B) and is held until the
F01 audit and a stable evaluation exist.


## 5. Campaign H: adaptation and efficiency

Common to every H row. Two kinds of claim must stay apart: whether a technique preserves or changes the learned
behaviour (a scientific question, judged on win rates and descriptors against the unmodified champion on the same
seeds), and whether it saves time, memory or parameters (an engineering measurement, judged on timing and counts under
the project's equivalence standard: bit-for-bit for anything that touches the default path, FINDINGS.md F-066 and
NUMBA_FEASIBILITY.md section 3). Any change that reorders floating-point sums (batched matrix products, threads,
float32, GPU) cannot be bit-exact and so can never replace the validated default in a confirmatory experiment;
it can be an optional backend, labelled in every manifest, and it is validated statistically (same distribution of
outcomes at paired seeds, equal action agreement above a stated threshold). Do not mix backends inside one
confirmatory comparison (decision of 2026-12-12, item 6). Required comparison for each adaptation or compression
method: the uncompressed or fully fine-tuned champion on the same fresh seed bank (P8), at the same number of
games, with an equivalence margin set before the run. Hardware rule: M1 laptop, no CUDA. Statements below say exactly
which part can and cannot be checked here.

| ID | Concept and mechanism | Literature | Impl | Code today | Evidence | Effort | Compute | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MX-H01 | LoRA: freeze a weight matrix and train a low-rank additive update B A | Hu et al. 2022 | missing | none (growth by Net2Wider exists: `brain/grow.py`, F-057) | untested | M | 12 cells x 0.5 h = 6 h (assumes adaptation to a modified environment is about half a cold cell; no measurement) | P3 |
| MX-H02 | Full against parameter-efficient fine-tuning: all weights, last layer only, biases only, LoRA | Houlsby et al. 2019; Ben Zaken et al. 2022 (BitFit) | partial | full fine-tuning is the warm start (imitation to PPO, REINFORCE; `training/*`); no partial-freeze option | preliminary (F-008 fine-tuning beats the teacher, F-011 entropy rises, F-015 longer may hurt; all one or two seeds) | M | 16 cells x 0.5 h = 8 h (assumed) | P3 |
| MX-H03 | Structured pruning: remove whole hidden units by importance | Li et al. 2017; Molchanov et al. 2017 | missing | none; P16 designed (PREREQUISITE_GRAPH.md), growth in `grow.py` is the inverse | untested | M | 2 to 4 h of games (35 champions x 6 sparsity levels x 30 games = 6,300 games, about 0.2 h; the rest is fine-tune-after-prune arms) | P2 |
| MX-H04 | Unstructured pruning: zero individual small weights, optionally with rewinding | Han et al. 2015; Frankle and Carbin 2019 | missing | none | untested | S | with H03 | P2 |
| MX-H05 | Post-training quantization: round weights and activations to int8 after training | Jacob et al. 2018; Nagel et al. 2021 | missing | none | untested | S to M | 35 champions x 4 precisions x 150 games = 21,000 games, about 0.6 h (assumed 10 games/s) | P2 |
| MX-H06 | Quantization-aware training: simulate rounding in the forward pass, straight-through gradients | Jacob et al. 2018; Courbariaux et al. 2015 | missing | none | untested | M | 8 cells = 8 h expected, 12 h conservative (assumed) | P3 |
| MX-H07 | Mixed precision: float16 or bfloat16 compute with float32 master weights and loss scaling | Micikevicius et al. 2018 | missing | none; numpy arrays are float64 unless set | untested | M | numerics checks under 0.5 h | P3 (numerics only on M1) |
| MX-H08 | Rematerialization (gradient checkpointing): recompute activations in the backward pass to save memory | Chen et al. 2016 | missing | none | untested | M | under 0.5 h | P4 (teaching module; no research question depends on it) |
| MX-H09 | Early exit: an intermediate head decides when confident, skipping later layers | Teerapittayanon et al. 2016; Graves 2016 | missing | none | untested | M | 35 champions x 150 games = 5,250 games, about 0.15 h per setting | P3 |
| MX-H10 | Scaling laws: how outcome varies with parameters, data and compute | Kaplan et al. 2020 | partial | one-seed size comparisons (F-055, F-058; RETRO Question 5, 14 champions, Spearman -0.20, p 0.49) | exploratory | L | 3 sizes x 3 budgets x 3 seeds = 27 cells = about 28 h expected, 42 h conservative (assumed budget scale; sizes need P15) | P3 |
| MX-H11 | Compute-optimal training: choose model size and tokens (here interactions) for a compute budget | Hoffmann et al. 2022 | missing | none | untested | M (analysis) | 0 h after H10 | P4 |
| MX-H12 | Vectorised simulation: step many games or many players as array operations rather than Python loops | Makoviychuk et al. 2021 (Isaac Gym); Freeman et al. 2021 (Brax) | missing | none; the simulator is object-per-player Python | untested | XL | spike only: under 1 h | post (reason: more than two weeks and must reproduce the golden games bit for bit; a spike in P4 scopes it) |
| MX-H13 | Batched inference: one matrix product for all brains of one policy in a tick | standard | missing | none (each player decides on its own; not verified in detail) | untested | M | profile 0.5 h; training arms if kept: 4 cells = 5 h expected, 7 h conservative | P2 (spike), backend only |
| MX-H14 | Parallel experience collection: workers play whole games, parent updates | Mnih et al. 2016 (A3C); Espeholt et al. 2018 (IMPALA) | integrated | `training/common.py` (`run_jobs`, `ProcessPoolExecutor`), `tests/test_worker_pool.py`, F-009 | preliminary (F-009: 3.13x for 16 games, 6 workers, one machine) | S (audit) | 0 h | P1 |
| MX-H15 | GPU-native training on Apple Silicon (PyTorch MPS) | Paszke et al. 2019; Apple MPS documentation | missing | none; PyTorch 2.5.1 with MPS is installed in the experiment interpreter, not in requirements.txt | untested | L | benchmark 2 h | P3 (conditional on D-F0 option B) |
| MX-H16 | Distributed gradients: workers compute gradients on their shard of rows, the parent averages | Dean et al. 2012; Goyal et al. 2018 | missing | none (workers return experience, not gradients) | untested | M | 1 h correctness plus 1 h scaling on 6 processes | P3 |
| MX-H17 | Ring all-reduce: ranks pass chunks around a ring (reduce-scatter then all-gather), moving 2(N-1)/N of the data per rank | Patarasuk and Yuan 2009; Sergeev and Del Balso 2018 (Horovod) | missing | none | untested | M | under 0.5 h | P3 (simulation and process prototype) |
| MX-H18 | Alternative numerical backends: numba compiled perception; others (JAX, MLX, Cython) | Lam et al. 2015 (numba) | implemented | `proto-numba` e30c397: `hunger_games/perception_numba.py`, 24 tests; `designs/NUMBA_FEASIBILITY.md` | confirmed within scope (exact on one machine; speedup 1.17x at 64 games, 1.10x at 16, one machine) | S (review, integration) | 0 h | P1 |

### 5.1 Per-row notes for campaign H

**MX-H01, H02 (adaptation).** Why: LoRA and its relatives matter when a large pretrained model is adapted cheaply.
Here the model has 5,872 parameters, so the saving is trivial (a rank-1 adapter on a 64 by 32 matrix adds 96
parameters against 2,048) and the honest purpose is to learn the mechanism and ask a behavioural question: when a
champion is moved to a changed environment, does restricting which parameters change help or hurt retention of the old
skills (the retention panel, P13)? That question needs an environment change, so it depends on MX-S01 (versioned
extension) or an existing change (held-out arena or rule family, P17). Missing: a freeze mask per parameter group
and a low-rank adapter layer in `mlp.py` or the new architecture registry; checks: with adapter zero-initialised the
network's output equals the base exactly; merged weights `W + BA` give the same outputs as the adapter path; only
adapter parameters receive gradient (assert the others are unchanged to the bit). Existing evidence relevant to
full fine-tuning only: warm PPO beat the teacher (F-008), the default PPO update raises entropy (F-011), longer
warm fine-tuning may hurt (F-015, the three are one or two seeds each). Confounds: adaptation budget, learning rate
(PEFT usually wants higher), which layers; report parameters trainable. Comparisons: full, head-only, bias-only, LoRA
r in 1, 4, at equal interactions, on the target environment and on the source environment (forgetting). Replication:
four seeds, run level.

**MX-H03, H04 (pruning).** Existing precedent: NEAT pruned its own start from 816 to 423 connections
(LITERATURE_REVIEW.md 6.2, as quoted there; the P4 section 3.6 source was not re-read), and `grow.py` widens
networks function-preservingly. Plan (P16): magnitude pruning of a trained champion at 10, 30, 50, 70, 90, 95
percent unstructured and by unit norm for structured, evaluated by games only, then optional fine-tune-after-prune
and lottery-ticket rewinding (re-initialise to the original init under the mask). Validation: pruned network has
exactly the target sparsity; a zero mask reproduces the original bit for bit; structured removal of a unit with
zero outgoing weights changes no output; the pruned dense matrices equal the masked ones. Outcome: the sparsity at
which the paired solo win rate stays within an equivalence margin set before the run (suggested one win in 150, to
be fixed by the statistical reviewer), with the interval. The roadmap rates this high information per cost (a result
bears on growth and on information-theory questions). Confound: a champion's win rate against the voting field is a
noisy 150-game estimate (standard error about 0.02 at 0.07 win rate), so most pruning levels will be inconclusive
unless more games per level are played; budget 600 games per level for the key champions.

**MX-H05, H06, H07 (numerics).** PTQ in numpy: per-tensor symmetric int8 with a calibration pass on recorded states;
validation: a quantise-dequantise round trip error bound of half a step, int8 matrix product with int32 accumulation
equals the float product of the dequantised values, action agreement with the float policy on 100,000 recorded
decisions, then paired win rates on 150 games. QAT adds fake-quant nodes and a straight-through estimator inside the
trainer; validation: with 32-bit rounding it equals the baseline, gradient flows through the rounding. M1 limits:
numpy has no int8 matmul speed advantage, so only accuracy and memory can be measured here, not integer-hardware
speed (the claim "int8 is faster" is not testable on this machine without a supported runtime; not verified which
runtimes run on M1). Mixed precision: float16 in numpy is emulated and slow; the checkable claims are numerics:
loss and gradient agreement with float64 to a stated tolerance, loss scaling prevents underflow in a constructed case,
policy action agreement. bfloat16 on MPS depends on the macOS and torch versions (torch 2.5.1 is installed; bfloat16 support on MPS was not checked). Evidence untested.
Confound: the policy is small and decisions are discrete, so rounding noise matters only near ties; report the
fraction of decisions whose top-two logit gap is below the rounding step.

**MX-H08, H09.** Rematerialization is only meaningful where activations are large: recurrent sequences (F12 to F15)
and attention windows (F19). On the current 21,700-row, 64-wide batches memory is not binding (not measured). Plan: a
checkpointed recompute in the recurrent path with a test that gradients equal the stored-activation gradients to
1e-10, and a measured peak-memory curve with `tracemalloc` or resource counters. It is a teaching module; no research
question depends on it. Early exit: add a small action head after layer 1; exit when the head's top probability
exceeds a threshold; metrics: fraction exited, action agreement with the full network, win-rate change, multiply
count saved. Gotcha: the saving in multiply-adds is real but wall-clock on this workload is dominated by the
simulator (perception about 40 percent of an iteration per MAINT_NEXT_PLAN rank 14, as quoted in NUMBA_FEASIBILITY.md;
network share not verified), so report counts, not seconds.

**MX-H10, H11 (scaling).** Existing: F-055 and F-058 and RETRO Question 5 show no ordering of wins by size at seed 0
across 14 champions with unequal budgets; this is exploratory and unsupported as a scaling statement because budget
varies with size. A scaling study needs sizes (hidden widths 16, 64x32, 128x64 and a third), interaction budgets
(for example 0.25, 0.5, 1.0 of the median cell), and seeds; the outcome is interactions-to-criterion and solo wins.
Cost is dominated by whether larger networks need new P15 flags and whether numpy forward and backward costs grow.
Fit: a power law with confidence bands by bootstrap over seeds; with three sizes the exponent's uncertainty will be
wide; say so. H11 is arithmetic on H10's fit plus measured seconds per interaction; it is not separately
experimental. Confound: the curriculum's patience counts iterations, so interactions per lesson vary with batch size
(F-083a); fix the batch.

**MX-H12, H13 (vectorising).** H12: the simulator keeps players as Python objects and perceives them one by one;
vectorising across games (a structure-of-arrays environment stepped in lockstep) would be a rewrite of `game.py`,
`player.py`, `perception.py` and the arena helpers, and its release gate is bit-identical replay of the golden
games (149 golden rows). Not feasible before June 14 beside the research, so only a scoped spike (which functions
vectorise exactly; which draws consume the generator in what order) is planned. H13 batched inference: a batched
forward over all brains of one policy changes only the order of summation inside matrix products, so it is not
bit-identical (a float64 difference near 1e-16 can flip a near-tie decision). Therefore an optional backend with a
documented statistical-equivalence test, off by default, never mixed with the exact backend in one comparison.
The expected gain is bounded by the network's share of an iteration (not measured here; `experiments/profile_training.py`
measures phases and is the tool). Do not start before that number exists.

**MX-H14.** Implemented and integrated: persistent `ProcessPoolExecutor` per worker count, self-contained jobs,
progress watchdog (0.12.2), tests in `tests/test_worker_pool.py` and `tests/test_orchestrator.py`. Evidence: F-009
(3.13x for a 16-game, 6-worker iteration, one machine; F-066 shows seeded reproducibility across runs and versions,
confirmed). Missing: the scaling curve over worker counts 1, 2, 4, 6 (Amdahl fit) for 16, 64, 128 games, which is
cheap to run and is the real validation of the claim; not done. Thermal effects (item 22 of the mandate) confound
timing; record the thermal state beside every timing.

**MX-H15 (GPU on M1).** What can be validated here: that a PyTorch MPS implementation of the MLP, the GRU and an
attention block gives the same outputs and gradients as the CPU version to float32 tolerance (many ops fall back
to the CPU on MPS; the fallback list for torch 2.5.1 on this machine was not checked), that a PPO update on MPS reaches the
same learning curve statistically, and the batch size at which MPS beats CPU. For a 64x32 network I expect the CPU to
win at every batch the project uses (kernel launch and transfer overhead), which is a prediction to test, not a
finding. What cannot be validated: CUDA kernels, multi-GPU, tensor cores, the throughput of large models; the
M1 has one shared-memory GPU. Because the simulator is CPU-bound, even a faster update bounds the whole-iteration
speedup by the update's share (not measured). Evidence untested; defers to D-F0.

**MX-H16, H17 (distributed).** What can be validated on one M1: correctness and the algebra. H16: shard the rows of a
PPO batch over N processes, each returns a sum of per-row gradients and a row count, the parent forms the global
mean; test that this equals the single-process gradient to 1e-12 in float64, that Adam steps then agree, and that
learning curves are statistically indistinguishable at paired seeds. Costs measurable here: pickling and
inter-process transfer of about 5,872 floats per worker per step. H17: implement reduce-scatter and all-gather on N logical ranks in one
process (arrays), then on N real processes with pipes or shared memory; test equality with `np.sum` for N from 1 to 8,
vector lengths not divisible by N, and count steps (2(N-1)) and bytes per rank (2(N-1)/N of the vector). What cannot be
validated: network bandwidth and latency effects, topology on real clusters, overlap of communication with
computation, stragglers across machines, NCCL or MPI behaviour, true multi-node scaling. Loopback timing on one machine
must not be presented as a scaling result. Both are teaching and prototype items; the research value is nil for
a 5,872-parameter model and the documentation must say so.

**MX-H18 (numba and other backends).** Status from NUMBA_FEASIBILITY.md (2026-12-12): two integer or comparison
kernels wired (`scan_resources`, `downhill_direction`), the float `nearby_players` kernel left unwired because it was
slower (17.3 microseconds against 5.8 in Python, single process); exact on 149 golden rows, 24 backend tests, 168,000
reviewer cases with 0 disagreements at reachable positions; speedup 1.17x at 64 games and 1.10x at 16 games on an
idle machine, one CPU, numba 0.62.1, numpy 1.26.4, Python 3.11 (scope of the claim stated there; not rerun here). The
4- and 6-worker PPO golden records and the 2-worker genetic records were not run with numba. Plan: independent review
and integration as an off-by-default option (owner item 15 of 2026-12-25), then run the four worker-pool golden
records, then one timing comparison under thermal control. JAX, MLX and Cython were not evaluated, and whether
they run on this machine is not verified; they are post-June 14 unless D-F0 chooses a framework that brings one with it.


## 6. Campaign I: generative and latent-variable modelling

Common to every I row. Nothing generative exists beyond hand-written procedural generation: `noise.py` (Perlin
height maps), `terrain.py` (thresholds into water, sand, grass, rock), `resources.py` (Cornucopia and ring layouts),
`scenario.py` (hand-placed scenarios) and the Gamemaker's levers. There is no registered question in the generative
domain (PROGRAM_ROADMAP_2027.md section 1: "no registered question in domain I" refers to its own lettering; the
mandate's campaign I is the generative campaign, and no RQ exists for it either, not verified beyond a grep of
RESEARCH_QUESTIONS.yaml). A generative model earns its place only by answering a question a procedural generator
cannot: does the model produce environments or behaviours with measured diversity and controlled difficulty that
champions have not seen, so that generalisation panels (MX-S44) can use them? Therefore every model here is judged
twice: as a model (reconstruction or likelihood, sample quality, coverage, mode collapse) and as a tool (do generated
arenas play legally, have a winner in the game, differ from the training arenas, and move champions' outcomes).
Framework dependency: D-F0. Model validation without simulation: quantitative checks on toy 2D data with known
distributions (two moons, mixture of Gaussians) first, because a model that fails there will not work on arenas.
Evidence untested for all rows. No human preference data is created (item 13 of the mandate).

| ID | Concept and mechanism | Literature | Impl | Code today | Evidence | Effort | Compute | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MX-I01 | Autoencoder as a generative or latent tool (decode from a sampled latent) | Hinton and Salakhutdinov 2006 | missing | none (shared with MX-G13) | untested | M | under 0.5 h | P3 |
| MX-I02 | VAE: sample the latent from a prior and decode; ELBO training | Kingma and Welling 2014; Rezende et al. 2014 | missing | none (shared with MX-G15) | untested | M | under 1 h | P3 |
| MX-I03 | GAN: generator against discriminator in a minimax game | Goodfellow et al. 2014; Arjovsky et al. 2017 (Wasserstein) | missing | none | untested | M | under 2 h on toy data and 32 by 32 arenas (assumed) | post (reason: unstable training, and VAE or diffusion covers the use; toy-scale implementation in P4 if the critical path has slack) |
| MX-I04 | Normalizing flows: invertible maps giving exact likelihood | Rezende and Mohamed 2015; Dinh et al. 2017 (RealNVP) | missing | none | untested | M | under 1 h on toy and descriptor data | post (reason: exact density is useful for behaviour distributions but needs I10 first) |
| MX-I05 | DDPM: learn to reverse a gradual noising process | Ho et al. 2020; Sohl-Dickstein et al. 2015 | missing | none | untested | L | 2 to 6 h CPU for 32 by 32 arenas (assumed; slow in numpy) | post (reason: cost and need not shown; P4 toy-scale if time) |
| MX-I06 | DDIM: deterministic fast sampling from a trained diffusion model | Song, Meng, Ermon 2021 | missing | none | untested | S (after I05) | with I05 | post (with I05) |
| MX-I07 | Conditional generation: sample given a label (difficulty, biome mix, number of water cells) | Mirza and Osindero 2014; Ho and Salimans 2022 | missing | none | untested | M | under 1 h | P3 (conditional VAE) |
| MX-I08 | Environment generation: learned arenas and resource layouts that play legally | Volz et al. 2018; Dennis et al. 2020 (PAIRED); Wang et al. 2019 (POET) | partial | procedural Perlin terrain and layouts (`noise.py`, `terrain.py`, `resources.py`) | untested (as a learned method) | L | 8 h of validity and diversity games | P3 |
| MX-I09 | Latent states: a compact learned state for planning or analysis | Ha and Schmidhuber 2018 (World Models); Hafner et al. 2019 | missing | none (shared with G13 to G17) | untested | L | 3 h | P3 (analysis), post (planning use) |
| MX-I10 | Behaviour distributions: a generative model of the champions' behaviour descriptors or action sequences, for sampling opponents or checking coverage | Cully et al. 2015 (MAP-Elites, for the archive view); Eysenbach et al. 2019 (DIAYN) | missing | descriptor vectors exist (RETRO_BEHAVIOUR.md; P10 designed) | untested | M | under 1 h | P3 |
| MX-I11 | Scenario diversity: a measured coverage of arena and rule variation, and generators ranked by it | Mouret and Clune 2015; Dennis et al. 2020 | partial | seeds and layouts vary games; `scenario.py` hand-built; no coverage measure | untested | M | 2 h | P2 (measure on procedural families first) |
| MX-I12 | Controlled difficulty: a knob that moves champions' win rate or survival time monotonically | Portelas et al. 2020 (ALP-GMM); Dennis et al. 2020 | partial | lessons raise difficulty (hunt rates, opponent kinds, six-copy field); Gamemaker speed (F-067: a faster Gamemaker kills every tribute) | exploratory (lesson ladder F-020, F-028; F-067 preliminary) | M | 4 h of games | P2 |

### 6.1 Per-row notes for campaign I

**MX-I01, I02, I07, I09, I10 (the latent-variable core).** One implementation serves campaigns G and I: an encoder,
decoder and sampler, a plain autoencoder, a VAE with the ELBO split into reconstruction and KL, a conditional VAE
with a label input. Data choices decide everything, so three are defined: (a) arenas as grids of terrain and supply
channels (the input for I08, I11), (b) the 50-number perception vector over recorded decisions (the input for G and
I09), (c) the behaviour descriptor table (I10). Validation: gradient checks, toy 2D data, posterior-collapse and
mode-coverage checks, a sampling test that the decoded arena has terrain codes in the legal set and at least one
water source and one grass patch within reach (otherwise tributes die for reasons unrelated to skill). Required
comparison: the procedural generator at matched settings, on three measures (legal fraction, diversity, effect on a
panel of 35 champions' solo win rates). Existing evidence relevant to difficulty: F-067 (a faster Gamemaker kills
every tribute including the imitation control, one training seed) is the only environment-difficulty finding. Latent
states for planning (a world-model) are post-June 14: they require a transition model and a planner, which the
project has neither.

**MX-I03 to I06 (GAN, flows, diffusion).** These are listed so nothing is dropped. Disposition: a toy-scale
implementation each (2D data and 32 by 32 arenas), validated by their own standard tests (GAN: mode coverage on a
Gaussian mixture, discriminator not saturating; flow: change-of-variables log-determinant checked by finite
differences, invertibility error under 1e-10; DDPM: forward noising matches its closed form, noise predictor reduces
loss, samples approach the data statistics; DDIM: eta zero is deterministic and the same latent gives the same sample,
step-count against error curve), and no application to the simulator until the VAE route has shown that a learned
generator is useful at all. Reason for post-June 14: the incremental scientific value over I02 is not established, and the
effort, mostly in a numpy-only code base without autodiff, is large (XL for DDPM from scratch on CPU is plausible
if D-F0 is option A). If D-F0 is option B the same models are L.

**MX-I08, I11, I12 (applications).** I08: generated arenas must satisfy legality (connected walkable region, supplies
reachable, no tribute starts in water unless `allow_water_podiums`), and the check must run before a champion is
tested, with the reject rate reported. I11: define coverage on environment descriptors (water fraction, mean distance
to water, rock fraction, supply density, central supply distance, arena size) and report the volume covered by
procedural, VAE and held-out sets; the metric is an analyst's choice and is labelled so. I12: difficulty is not
assumed monotone; the plan is a dose-response curve for each lever (Gamemaker speed, hunt difficulty, supply density,
participant count) over the existing champions, read as a monotonicity test (Spearman across dose, per champion,
then across champions), and only a lever with a monotone response becomes a "difficulty knob". It uses existing
levers and needs no new model, so it is P2 and also feeds MX-S31 (generalisation panels) and the benchmark tiers
(MX-S45). Confound: win rate floors near 1/24 for weak champions hide a lever's effect; use survival time and
placement beside wins. Replication: a monotone result on one panel is exploratory until reproduced on champions not used
to choose the lever.


## 7. Simulator, populations and institutions (MX-S)

Standing constraints from the mandate, kept outside the table because they are rules, not concepts to build.
**No swimming attribute** (item 8): water stays a terrain with a slow-crossing cost (`terrain.py`), and no attribute
modifies it. **No crafting system** (item 10), including for fires (item 11): chests hold found, sponsored or placed
consumables only. **Defaults do not change** (planning gate); every extension below is a flag, default off, with
the 2026-12 benchmark untouched, and `tests/golden/baseline.json` byte-identical when all flags are off.
**Balancing values are reviewed experimental parameters** (item 8): each attribute's effect sizes live in config with a
justification and a sensitivity sweep, never as unexplained constants. **No fabricated human-preference data** (item 13).

Common to every S row. Dependencies: S01 (version stamp), a per-extension manifest field so every result states the
environment version, the P2 outcomes file and P8 seed bank (on dev-0.13.0, not yet in main), and for anything that
changes observations the F23/F24 interface rule (a new observation version). Validation pattern for every mechanic:
(1) flag off reproduces the goldens; (2) a unit test per rule (a conservation or accounting identity where one exists:
items are neither created nor destroyed except by stated rules); (3) a seeded replay test; (4) a fixed-policy
evaluation of existing champions in the new version (what the mechanic does to policies that did not train for it),
then (5) a retrained-policy evaluation (what training under it produces), reported separately (item 7). Equal-footing
rule: a new mechanic that helps only one learner family is a confound, so the voting teacher, the block programs and
the NEAT brain must be able to use it (or be explicitly shown not to). The frozen benchmark keeps the current
champions' results valid; results in a new version are never pooled with it.

| ID | Concept and mechanism | Literature | Impl | Code today | Evidence | Effort | Compute | Phase |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MX-S01 | Frozen benchmark plus versioned extensions: current rules fixed as v1, each extension a named, flagged version recorded in every manifest | Henderson et al. 2018; Cobbe et al. 2020 (Procgen); Machado et al. 2018 | partial | defaults in `config.py`, goldens `tests/golden/*`, `test_golden.py`, F-066 (reproducibility confirmed); no environment-version field | confirmed within scope (F-066, determinism) | M | 0 h | P1 |
| MX-S02 | Fixed-policy against retrained-policy evaluation protocol | Packer et al. 2018; Cobbe et al. 2019 | partial | fixed-policy: `research/comparison.py`, `experiments/tournament_from_champions.py`, `cross_tournament.py` (dev-0.13.0); retrained: the 6A to 6F cells; no written protocol for new mechanics | preliminary (F-081 fixed policies on a fresh bank, supported per policy; retraining only in the default environment) | S | 0 h | P1 |
| MX-S03 | Strength attribute: scales damage dealt, carrying limit and some actions' cost | analogous to character stats in role-playing game balance; no canonical paper | missing | none; fights use `threat_level` = 0.4 survival_score + 0.4 weapon + 0.2 health plus chaos luck (`player.py`) | untested | M | fixed-policy eval 35 champions x 150 games = 0.5 h; retraining 12 cells = 13 h expected, 19 h conservative | P2 |
| MX-S04 | Intelligence attribute: sets perception accuracy and belief quality (not the policy's parameters) | none canonical; Rabinowitz et al. 2018 (machine theory of mind) for the modelling side | missing | none | untested | M | with S03 | P2 (with S13) |
| MX-S05 | Body size: affects damage taken, speed or energy use, visibility to others | allometric scaling in biology (Kleiber 1932) as the analogy | missing | none | untested | M | with S03 | P2 |
| MX-S06 | Agility (candidate): movement and dodge | none | missing | none | untested | S | a pilot only if a question needs it | post (reason: the owner asked for strength, intelligence and body size first; added where a question requires it) |
| MX-S07 | Endurance (candidate): bar drain rates and rest recovery | none | missing | thirst and hunger days are global config (`thirst_days`, `hunger_days`) | untested | S | as S06 | post (same reason) |
| MX-S08 | Combat proficiency (candidate): hit and block quality, separate from strength | none | missing | partly proxied by `training_score` and weapon quality | untested | S | as S06 | post (same reason) |
| MX-S09 | Survival knowledge (candidate): foraging and hunting yield | none | partial | `survival_score` (0.05 to 0.95, = 0.6 training/12 + 0.4 uniform, `game.py` 219 to 221) scales hunting yield (`HUNT_STEP`) | exploratory (it is used in every run; its effect alone was never isolated) | S | 0 h | P2 (isolate as a baseline attribute) |
| MX-S10 | Correlated endowments: attributes drawn jointly (a correlation matrix), so no tribute is best at everything | Rabe-Hesketh and Skrondal style multivariate models; standard multivariate normal sampling | missing | `training_score` and `survival_score` are already correlated by construction (0.6 versus 0.4 weights) | untested | M | covered in S03 | P2 |
| MX-S11 | District advantages: districts shift attribute means or access (careers train, sponsors favour them) | the source series; no research paper | partial | `career_districts` (1, 2, 4) raise sponsor favour (`sponsors.py`, `districts.py`); no per-district attribute shift; district not in the observation | untested | M | covered in S03 | P2 |
| MX-S12 | Inherent against acquired: separate fixed endowment from skills gained in play (training, practice, injuries) | Ericsson et al. 1993 (deliberate practice) as framing | partial | acquired: weapon, kills, pickups counters exist; no acquired skill that changes capabilities | untested | M | with S03 | P3 |
| MX-S13 | Perception noise: observations corrupted by noise, dropout or delay, scaled by intelligence | Kaelbling et al. 1998 (POMDPs); Zhang et al. 2020 (robust RL) | missing | none; note `config.noise` and `noise.py` are terrain generators, not perception noise | untested | M | fixed-policy panel on 35 champions x 5 noise levels x 150 games = 26,000 games, about 0.7 h | P2 |
| MX-S14 | Belief models, heuristic: priors, persistence of last-seen positions with decay, recovery-aware (what happens after losing sight) | Kaelbling et al. 1998; Hausknecht and Stone 2015 | missing | none | untested | M | with S13 | P3 |
| MX-S15 | Belief models, filtering: Bayesian or particle filter over opponent and supply locations | Thrun, Burgard, Fox 2005 | missing | none | untested | L | 2 h | P3 |
| MX-S16 | Belief models, learned: a recurrent or attention module trained to predict hidden state | Ha and Schmidhuber 2018; Hafner et al. 2019 | missing | none | untested | L | with F12 to F20 | post (reason: needs S14 as the engineered baseline and F13 as the learner) |
| MX-S17 | Persistent entity records: what a player remembers about each other entity (last seen place and time, health, weapon), updated from perception only | Wang et al. 2018 (object-centric state); Zambaldi et al. 2019 | missing | none (`Perception.nearby_players` is memoryless) | untested | M | covered in F03 | P2 |
| MX-S18 | No hidden-state leakage: a test that records, for every observation, only what the player could perceive | Pinto et al. 2018 (privileged information as the thing to avoid in the actor) | missing | none; existing leak: `field_*` inputs, documented | untested | S | 0 h | P2 (with S17) |
| MX-S19 | Inventory and carrying capacity: a slot or weight limit on food, medicine and weapons | none | partial | `food`, `medicine`, `weapon_quality` (best only) in `Player`; no limit | untested | M | covered in S03 | P3 |
| MX-S20 | Ownership: items and chests have owners; claimed and unclaimed states | none | missing | none | untested | M | with S19 | P3 |
| MX-S21 | Theft: take items from another player or an unattended pile, with detection and cost | Axelrod 1984 on exploitation incentives as context | missing | none | untested | M | with S19 | P3 |
| MX-S22 | Sharing: give items to another player | Axelrod 1984; Foerster et al. 2016 on communication | missing | none | untested | M | with S19 | P3 |
| MX-S23 | Chests: limited consumable deployment resources (found, sponsored or placed at the central supply), unclaimed when natural, emptied before moving; no crafting | none | missing | related: Cornucopia and ring layouts (`resources.py`), sponsor parachutes (`sponsors.py`) | untested | L | 6 h of games to tune scarcity | P3 (the full lifecycle rule set is a proposal to the owner first) |
| MX-S24 | Biomes and climate from several spatial fields (height, moisture, temperature) feeding terrain, resources and hazards | Perlin 1985; Whittaker 1962 (biome diagram) | partial | one height field and thresholds (`noise.py`, `terrain.py`, `TerrainConfig`); hunt difficulty per terrain | untested | L | 4 h | P3 |
| MX-S25 | Day and night: a cycle that changes visibility or activity | none | partial | `ticks_per_day`, `day_fraction` in the vector; time counts hunger and thirst days; no light effect (not verified beyond grep) | untested | S | 2 h | P3 |
| MX-S26 | Hazards beyond the shrinking circle (cold, heat, flood, predators) | none | partial | Gamemaker safe circle only (`gamemaker.py`, `in_danger_zone`, F-067) | preliminary (F-067: a faster Gamemaker kills everyone, one training seed) | L | 4 h | P3 |
| MX-S27 | Opponent pools (P1): frozen specs with provenance, mixture weights, per-slot brain factory | Bansal et al. 2018; Vinyals et al. 2019 (league) | missing | design only (`OPPONENT_POOL_ARCHITECTURE.md`); `training/pool.py` absent on main and dev-0.13.0 | untested (F-064 one seed; 7D anchor E6 exploratory) | L | engineering 3 to 5 days; 7C arms later | P2 |
| MX-S28 | Self-play: the learner against copies or recent versions of itself | Samuel 1959; Silver et al. 2017; Hernandez et al. 2019 (self-play cycles) | partial | `learners` copies of the current policy in a game (six-copy rules, `training/reinforce.py`); no frozen-snapshot self-play | preliminary (F-063, F-065, F-034: six-copy results mix capture rate and crowding) | M | 7A pilot 8 cells = 10 to 15 h (roadmap) | P2 |
| MX-S29 | Leagues: a historical pool of snapshots with matchmaking | Vinyals et al. 2019; Lanctot et al. 2017 (PSRO) | missing | P6 `checkpoint_every` designed, not in code | untested | L | 7E league field after P1 and P6 | P3 |
| MX-S30 | Coevolution: populations that evolve against one another | Rosin and Belew 1997; Stanley and Miikkulainen 2002 | missing | GA and NEAT exist (`training/genetic.py`, `training/neat.py`) but evolve against fixed voters; F-071, F-072, F-061 say as configured they did not learn | inconclusive (F-071, F-072: as configured it did not learn; a configuration defect is not excluded) | L | after the GA implementation audit | post (reason: the audit of the GA and NEAT (owner item 11, 2026-12-25) must precede) |
| MX-S31 | Cross-play and the payoff matrix: every pair of champions in one game | Balduzzi et al. 2019 (Re-evaluating evaluation); Omidshafiei et al. 2019 (alpha-rank) | partial | dev-0.13.0: `experiments/cross_tournament.py`, `research/ranking.py` (Bradley-Terry, paired by seed), `research/outcomes.py`; the 7D first pass played solo and six-copy against voters only; no two-champion game | inconclusive (7D's single confirmatory test, F-081a, category 4a); head-to-head untested | M | 2 to 4 h of games (roadmap S2) | P1 (P1 slice then second pass) |
| MX-S32 | Non-transitivity: cycles among champions (rock-paper-scissors structure) | Czarnecki et al. 2020 (spinning tops); Balduzzi et al. 2018 | missing | none (EXP7_READINESS.md section 3.5 plans the analysis; ranking.py has no cycle measure) | untested | M | 0 h after S31 | P2 |
| MX-S33 | Exploitability: how much a best response (fresh learner or best member of the saved set) beats a champion | Lanctot et al. 2017; Timbers et al. 2022 | missing | designed as 7F and RQ-067 | untested | L | 7F pilot, hours to tens of hours (to be costed after P1) | P3 |
| MX-S34 | Alliances: persistent cooperation links between tributes (shared vision, sharing, assistance, loyalty) | Axelrod 1984; Leibo et al. 2017 (sequential social dilemmas) | missing | none | untested | L | 10 h | P3 |
| MX-S35 | Reputation: a record of past conduct visible to others | Nowak and Sigmund 1998 (indirect reciprocity) | missing | none; `favor` is the sponsors' view, not a peer reputation | untested | M | with S34 | P3 |
| MX-S36 | Betrayal: breaking an alliance for gain, with consequences | Axelrod 1984; Rapoport and Chammah 1965 | missing | none | untested | M | with S34 | P3 |
| MX-S37 | Enforced against learned cooperation, kept apart: rule-imposed teams against cooperation that policies discover | Foerster et al. 2018 (LOLA); Jaques et al. 2019 | missing | none | untested | M | with S34 | P3 |
| MX-S38 | Sponsors: rule-based gifts by favour | none | implemented | `sponsors.py`, config `sponsor_gift_chance`; no dedicated test file (sponsors appear only in passing in lesson, retention and reward tests; depth not verified) | exploratory (a default; its effect alone not isolated) | S (audit) | 0 h | P1 |
| MX-S39 | Gamemakers: rule-based intervention (shrinking circle after quiet days) | none | implemented | `gamemaker.py`; no dedicated test file (depth of incidental coverage not verified) | preliminary (F-067) | S (audit) | 0 h | P1 |
| MX-S40 | Institutional baselines: do-nothing, random, fixed-schedule and favourite-boosting Gamemakers and sponsors, as comparators for any learned designer | none | partial | flags exist (`sponsors_enabled`, `gamemaker_enabled`, speed levers) but no baseline suite or metrics harness | untested | M | 4 to 8 h of games (roadmap K sweep, rank 12, 3 to 8 h) | P2 |
| MX-S41 | Entertainment, fairness, uncertainty and cost as separate configurable quantities | Elo-style fairness and suspense measures from game design (Bartle; no canonical paper); outcome-uncertainty measures (Rottenberg 1956 economic analogue) | missing | none; per-game outcomes (P2) and telemetry exist to compute inputs | untested | M | 0 h (metrics on stored games) | P2 |
| MX-S42 | Learned designer (Gamemaker or sponsor policy) | Dennis et al. 2020 (PAIRED); Zhao et al. 2021 | missing | none | untested | XL | n/a | post (reason: the owner ordered baselines first; needs S40, S41 and a stable champion panel) |
| MX-S43 | Architecture-environment interactions: which architecture helps in which environment version, for mechanism | Cobbe et al. 2019; Henderson et al. 2018 | missing | none | untested | L | architectures x versions x 4 seeds; a 3 x 3 grid = 36 cells = about 38 h expected, 55 h conservative | P3 (a reduced 3 x 2 grid) |
| MX-S44 | Generalization panels: held-out arenas, sizes, resource and hazard settings, participant counts, opponent kinds, observation quality | Cobbe et al. 2019; Packer et al. 2018 | partial | held-out seed bank P8 (dev-0.13.0, `research/seeds.py`, `seed_banks/`); roadmap S3 grid and P17 designed; no held-out arena evaluation done | untested (7D: the 6B arms scored about 10 solo wins of 150 higher on fresh seeds than at their end tournaments, unexplained) | M | 35 champions x 12 conditions x 150 games = 63,000 games, about 1.8 h (roadmap, assumed 10 games/s) | P1 |
| MX-S45 | Flagship benchmark tiers: separate learned quality from mechanical advantage (attributes, chests) and from privileged information; original assets; success is not a 100 percent win rate | Bellemare et al. 2013; Cobbe et al. 2020 | missing | none | untested | L | tier definitions 0 h; tier runs from S44 and S31 | P4 |

### 7.1 Per-row notes for simulator and populations

**MX-S01, S02 (benchmark and protocols).** The frozen benchmark is the set of defaults in `config.py` and the golden
games, which have held across releases (F-066, confirmed, seeded reproducibility across runs and code versions).
Missing: an `environment_version` string stored in `config.json`, in every manifest and in the P2 outcomes sidecar,
plus a rule that results carry it. Fixed-policy evaluation of a champion in a changed environment answers "how
brittle is this policy"; retrained evaluation answers "what does learning produce here"; they differ and are never
averaged (item 7). Protocol: fixed-policy first (cheap, games only); retrain only for a mechanic that moves
fixed-policy results beyond the equivalence margin or that the new mechanic makes unlearnable by an old interface.
Confound: a retrained policy has also had a different training budget; hold interactions fixed. Replication: four
seeds run level for retraining, 150 fresh seeds for fixed-policy panels.

**MX-S03 to S12 (attributes and endowments).** Today a tribute has a district, a sex, a `training_score` (1 to 12, normal
mean 6.5, sd 2.5, rounded and clipped, `game.py` line 219) and a `survival_score` derived from it plus noise. The
sponsor favour uses training score and career status. Fight damage uses weapon quality; a fight's strength is
`threat_level` plus chaos-scaled luck. Missing: explicit attributes strength, intelligence and body size as separate
fields on `Player` and `PlayerSpec`, a joint sampler, exposure in the observation (own attributes visible, others'
attributes estimated, not read; a vector extension, hence a new observation version), and effects on defined
mechanics. Principles to enforce by test: no attribute dominates (a sweep showing win probability against attribute
value is not monotone-everywhere for every attribute pair; a Pareto check), attribute draws are independent of the
policy, and the same draw is reused when comparing policies on one seed. Design questions: strength raises damage and
capacity but costs energy (hunger drain) so it is not free; body size raises damage taken tolerance and visibility to
others (a cost); intelligence raises perception accuracy and belief quality (S13 to S16). Balance values are
reviewed parameters: each gets a table in the design page, a sensitivity sweep and an independent review before
freezing. The correlation matrix (S10) must be reported, and a test confirms the realised sample correlation is within
sampling error of the specified one. District advantage (S11) is currently only sponsor favour for districts 1, 2, 4;
the plan adds a mean shift per district to the joint sampler and a toggle that removes it, so the effect of the
advantage is isolated from the attribute draw. Inherent against acquired (S12): acquired changes are kept in a
separate field so analyses can attribute outcome differences. Required comparison: fixed-policy champions with and
without attributes (does heterogeneity change their ranking?), then retrained cold PPO at four seeds under attributes.
Candidates S06 to S08 are post-June 14 with the stated reason: only where a registered question needs one.
Sample-size caution: the effect of one attribute on a 1-in-24 win probability needs hundreds of games per condition;
use survival time and placement as secondary outcomes.

**MX-S13 to S18 (perception and beliefs).** Missing everything. Noise forms to implement as options: Gaussian on
continuous inputs, dropout of the nearest-tribute slot with a probability, delay by k ticks, reduced vision radius,
mislabelled distance by a factor; strength scaled by the observer's intelligence; applied only inside the perception
path so the true state is never altered. Belief heuristics (S14): last-seen position retained with an age and a decay,
a prior over where supplies sit given terrain, recovery-aware (after taking damage from an unseen source, raise the
threat prior near the last known direction). Filtering (S15): a grid-based Bayes filter over each opponent's location,
comparing to the heuristic on a prediction task before use in a policy. Learned (S16): post-June 14 behind F13. No
leakage (S18): a test that fuzzes the true state of unseen entities and asserts the observation is unchanged;
a second test that the persistent record (S17) updates only with entities currently in perception. Expected effect:
a stateless MLP degrades under noise; entity memory and recurrence should help (a testable prediction for F02, F03,
F13). Required comparisons: the same champions evaluated in clean and noisy panels; retrained policies with each
information interface. Confound: noise lowers every champion; use paired ratios per champion, not raw rates.
Evidence untested.

**MX-S19 to S23 (items and chests).** Existing: one weapon slot (best quality), integer food and medicine counts, supplies
on the ground and in sponsor parcels, loot from the Cornucopia layout. Missing: capacity limits (slots or weight),
item identity (ownership requires items with ids), drop and pick-up rules, theft and sharing actions (the action
menu has 16 outputs; any new action changes the network's output size, a new interface version and a legal-action
mask extension), chest objects and their lifecycle. Lifecycle to propose to the owner before building (item 10): a chest
is a consumable deployment (found, sponsored or placed at the central supply), starts unclaimed when natural, must be
emptied before it can be moved, may have a limited number of uses, and disappears when emptied; exact rules need the
owner's decision. Accounting test: total items in the world plus in packs plus consumed equals items created, per tick,
over random policies on many seeds. No crafting means no item transformation rules anywhere in the code (a test that
no code path creates a new item from other items). Evidence untested; costs scale with extra training cells for
retrained policies, so fixed-policy evaluation comes first.

**MX-S24 to S26 (biomes, time, hazards).** Existing: one fractal height map (Perlin, `scale`, `octaves`,
`persistence`, `lacunarity`), thresholds producing water, sand, grass, rock, per-terrain hunting difficulty, and the
Gamemaker's shrinking circle with its observation inputs. Missing: independent moisture and temperature fields,
climate effects on bars (cold drains hunger faster, heat drains thirst faster), biome-conditioned resource spawn,
fire as a hazard without crafting (a naturally occurring spreading hazard, rule-based), and a day-night effect
(night reduces vision radius, say). Specialisation "must be learned" (item 11): no hand-coded rule tells a policy to use
a biome. Validation: field statistics (marginals and correlations between fields as specified), reproducibility by
seed, climate effect checked on a stationary probe agent, and the usual flag-off golden. F-067 is the only hazard
finding: a faster Gamemaker killed every tribute including the imitation control (one training seed, preliminary).

**MX-S27 to S33 (populations and Experiment 7).** State of the code. Main has no pool, no checkpoint snapshots, and
a uniform field built from `brain_name` for every non-learner slot; dev-0.13.0 adds P2 (per-game and per-copy
outcomes; `research/outcomes.py`, 597 lines, 363 test lines), P8 (held-out seed bank; `research/seeds.py`, 804 lines),
P3 (`experiments/cross_tournament.py`, 1,273 lines; `research/ranking.py`, 669 lines; the 7D manifests), with
the changelog reporting 305 passed tests and byte-identical goldens (from that branch's commit message, not re-run
here). The 0.13.0 branch is based on a pre-6D point: its diff against main shows 6D to 6F manifests and tests
removed, so it must be rebased, not merged as is (merging would delete stage 1 and 2 files; verified from
`git diff --stat main dev-0.13.0`: 172 files changed, 13,421 insertions, 27,483 deletions). 7D has been run (EXP-7D):
173 distinct one-learner champions, 35 above 1/24 on the fresh bank by exact binomial with Holm over 346; one team
(`decay_slow_s22/ppo`, 63 of 150) above 6/24; the confirmatory test C2 inconclusive (category 4a, +0.072, 95 percent
interval -0.029 to +0.173, p 0.13, 6 against 34 champions). It did not measure head-to-head (no game seats two
policies), cycles or exploitability. Self-play today means six copies of one network (F-065: a capture rate; copies
kill copies). Plan: build P1 (member specs, a per-slot factory, an eighth job-tuple element, fallback to `create_brain`
so goldens stay identical), then the S31 payoff matrix at the heterogeneous-slots level, then S32 analyses (the
spinning-top prediction, cycle rank by Schur or SVD of the antisymmetric part, replicator dynamics; Bradley-Terry
alone cannot see cycles, and ranking.py provides no cycle measure), then S28 and S29 league arms, then S33. Winner's
curse: the best of 173 observed team rates is an overestimate (0.42), so a fresh-panel replay of
`decay_slow_s22/ppo` is the pre-authorised replication (item 10 of 2026-12-25); not yet run. S33 exploitability: an
upper-bound on strength is the best response; with a finite saved set the best response in the set is a lower bound
only, stated as such; a fresh learner trained against one frozen champion is the 7F pilot (RQ-067). Required comparison for
pool training (RQ-064, RQ-065): a pool-trained learner against voter-trained learners on held-out co-players,
not against voters alone (strength against one's own pool cycles; Hernandez 2019). Replication: payoff results need
fresh seeds and fresh champions (new training seeds), not re-reading the same 173. Cost: P1 3 to 5 engineering days;
payoff second pass 2 to 4 h; 7A pilot 10 to 15 h; the full 7C league 120 h is beyond what the plan funds (roadmap).
S30 coevolution waits for the GA audit: F-071 and F-072 show no learning as configured, so a coevolution result would
confound the method with a configuration defect.

**MX-S34 to S37 (alliances).** Missing entirely and not designable without new actions (propose alliance, accept,
share, break) and new observations (who allies with whom). Enforced cooperation (S37) is a rule: allies cannot attack
each other; learned cooperation is a policy outcome with no such rule; the two must be separate arms and labelled in
every result. Reputation (S35): per-player record of cooperation and defection visible to others within sight or
through the nightly sky. Betrayal (S36): leaving or attacking an ally with a reputation cost and a loot gain.
Validation: conservation and rule tests; a scripted block-program pair that cooperates (tit-for-tat) as a positive
control, and always-defect as a negative control, so the simulator rewards what theory says it should
(Axelrod 1984); then learners. Dependencies: S17 (records), S22 (sharing), S27 (pool for co-players). Evidence untested;
the first claim to test is whether learners ever form alliances without enforcement, which is a hypothesis with a
likely null in a 24-player free-for-all with one winner (stated as a prior, not a finding). The reward has a single
winner, so the incentive to cooperate is weak by design; a team-win variant is a new environment version.

**MX-S38 to S42 (institutions).** Existing rule-based sponsors (favour from training score, career district, kills;
parcels for need) and Gamemaker (quiet days, then shrinking circle) are implemented; their effect alone is not
isolated in any registered experiment. Baseline suite plan (S40): no sponsors, uniform-random sponsors,
favourite-boosting, need-based; no Gamemaker, constant-rate, event-triggered; each evaluated by fixed-policy
panels and reported on four separate quantities (S41): entertainment (a measure of lead changes or number of
engagements per game; the specific definition is the analyst's and labelled so), fairness (dispersion of survival or
win probability across attribute and district groups at equal skill), uncertainty (entropy of the winner
distribution or predictability of the winner from state at fixed time), and cost (items delivered, circle area).
No fabricated human preference: "entertainment" is a stated proxy, not a claim about audiences. A learned designer
(S42) is post-June 14.

**MX-S43 to S45 (interactions, generalisation, tiers).** Interactions are claimed only from a factorial layout
with the interaction contrast pre-registered (architecture x environment version, run level, seeds paired), as in
6D/6F; mean effects alone cannot reveal mechanism, and the diagnostic set (activations, probes G06, ablations G08, CKA
G11) is what turns an interaction into a mechanism claim. Reduced grid for P3: three architectures (MLP, stacked
MLP, GRU or attention, whichever passes its gates) by two versions (default and noise-on), four seeds each, 24 cells,
about 22 h at 1.06 h expected and 1.56 h conservative a cell, about 25 h expected and 37 h conservative (assumption: equal cell cost, not true for recurrent nets). Generalisation panels (S44):
the roadmap's S3 grid gives the axis list (arena size, terrain type and seed, resource counts, participant count,
hazard level, duration, opponent kind, observation quality); the 7D observation that fresh-seed solo wins ran about
10 of 150 above the 6B arms' end tournaments is unexplained and is the first thing the panel should resolve (possible
cause not established). Benchmark tiers (S45): tier A the frozen 2026 benchmark and voting field (learned
quality, no mechanical advantage); tier B attributes and chests on with matched, symmetric endowments;
tier C noise and memory; tier D mixed populations from a pool; tier E institutional variation. A flagship agent is
scored per tier with the policy's own attribute draw held equal to opponents', so advantage cannot come from a
better draw; scoring uses placement and survival as well as wins; success is not a 100 percent win rate (item 16)
and with 24 tributes the chance line is 1/24. Assets must be original (no copying of the series' art or text).


## 8. What was not done, and questions for the owner

Not done. No code was run and no test was executed; every implementation status comes from reading files and
`git show`. The instrumentation was seen only as uncommitted edits before its review and merge (d691004); its final code was not re-read. Literature years and author lists are from
memory of the canonical papers and were not re-fetched; they are pointers for the literature lane to verify, and a
few (for example the game-design fairness citations in MX-S41) are loose analogies and are labelled so. FINDINGS.md was read
at section headings and the findings quoted; grade text for findings not quoted was not verified. Compute figures
follow the common rule: 1.0 h expected, 1.5 h conservative per 64-game lesson-schedule cold PPO run plus 210 s cooldown (6F measurements quoted in section 1.1), games-only about 10 games a second (not re-measured); new architectures' update costs are assumptions, stated as a scale factor in each row. Rows with cell counts give expected and conservative hours, rescaled by 1.18 and 1.73 from the earlier 0.9 h basis. Whether any deep-learning library is installed here was not checked. Nothing in this
page changes a default.

Questions for the owner.

1. D-F0: numpy autodiff module, optional PyTorch (CPU, MPS where it works), or hand-written backward passes per
   architecture (section 1.2)? It sets the effort of about 45 rows.
2. May new observation interfaces (minimap, entity set, history) and new actions (share, steal, ally) be treated as
   new benchmark versions with their own ids, leaving the 2026 default untouched?
3. The chest lifecycle (item 10) needs the owner's rules before building: uses per chest, who may open, whether an
   emptied chest vanishes, how sponsors place one.
4. Optional dependencies: umap, scikit-learn, scipy, numba and PyTorch exist in the experiment interpreter but not in requirements.txt. May they be added as optional extras (MX-G05, D-F0)?
5. Rebasing `dev-0.13.0` onto main (to bring P2, P8, P3 in without deleting 6D to 6F files) is an engineering step
   that needs a reviewed plan; it is the gate for MX-S31 to S33.
6. The post-June 14 dispositions (F09 to F11, F15, F21, F22, I03 to I06, S06 to S08, S16, S30, S42, H12) keep every
   concept on the list with its reason. Say which, if any, should move earlier at the cost of a named row.
