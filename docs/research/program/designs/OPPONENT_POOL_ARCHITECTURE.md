# The opponent pool: architecture, separated from the policies that fill it

Status: **design, for independent review; nothing here is built.** Evidence grade: design. Written 2026-12-11
against main at f4d2d63 (release 0.12.1 in the tree; 6B suspended and resumable) by the research-architecture lane,
under the owner's decision (9) of 2026-12-11 in [../RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md): "P1's
implementation waits for 6E, but its architecture is designed now." It fills in the P1 entry of
[EXP7_DESIGN.md](EXP7_DESIGN.md) section 6 and the P1 node of [PREREQUISITE_GRAPH.md](PREREQUISITE_GRAPH.md), and it
commits to no experimental composition: 7C's four arms, 7F's one-member pool and 7E's league field are examples the
architecture must be able to express, not choices it makes. Where this page proposes building something before 6E
concludes it says so and marks the item as a proposal for the owner.

Two words are used throughout. The **architecture** is the set of interfaces and the records they leave: what a
pool is, how a game gets its opponents, what is written down so a game can be replayed. A **policy** (in the
software sense, not the reinforcement-learning sense) is a choice made inside those interfaces: which members, which
weights, which sampling rule. 7C varies the policies; the architecture is the same for every arm.

## 1. What the runner does today, and why that fixes the shape

The whole opponent field of a training or tournament game is built by one call, repeated per non-learner slot.
`play_rl_episode` (`hunger_games/training/reinforce.py`, signature at line 262) defines a brain factory (lines 293
to 312): a slot in `learner_ids` gets `build_learner(spec, ...)`; every other slot gets
`create_brain(game_config.brain_name, game_config.chaos, rng, game_config.neural, game_config.endgame_instinct,
game_config.voting_genes, game_config.block_program)`. `create_brain` (`hunger_games/brain/__init__.py`) builds one
kind from one name: a voting brain with one gene vector, a block brain with one program, a neural or NEAT brain
with fresh weights. Two consequences follow:

- The field is uniform. A game today has one learner policy and one opponent kind. Two policies that are not the
  learner cannot share a game, which is why PREREQUISITE_GRAPH.md's review made the per-slot factory a hard
  dependency of P3's panel and pairwise structures.
- Everything a worker needs travels in the job tuple. `_collect` (reinforce.py lines 763 to 789) builds one
  seven-element tuple per game, `(config, scenario, spec, learner_ids, seed, greedy, record)`, and `run_jobs`
  (`hunger_games/training/common.py` line 1280) requires every job to be self-contained because a worker holds no
  state across batches. `_run_episode_job` (reinforce.py line 486) unpacks it positionally. The tournament builds
  the same tuple with `(config, None, spec, learners, 50000 + i, True, False)` (`docs/research/comparison.md`,
  `run_tournament`).

So the only honest place for a heterogeneous field is an eighth element of that tuple, resolved in the parent
before the job is submitted, and the factory's fallback to `create_brain` must stay the default so the golden
baseline (`tests/golden/baseline.json`, `tests/test_golden.py`) is untouched when the element is absent or `None`.

One more existing piece carries most of the weight. `LearnerSpec` (common.py line 992) already describes a
frozen policy of any of the four kinds the project has: `"neural"` (weights plus a `NeuralConfig`), `"neat"` (a
genome dictionary), `"blocks"` (a program dictionary, and `BlockBrain` also accepts a preset name) and `"voting"`
(eight genes). `build_learner` (line 1004) rebuilds any of them in a worker, and `load_champion_spec`
(`hunger_games/research/comparison.py` line 266) reads a `champion.json` into one, with `tests/test_artifacts.py`
checking that the restored spec plays a seeded game action for action. A pool member is therefore a `LearnerSpec`
with provenance attached. Nothing new is needed to represent a member; what is new is the record around it.

## 2. The interfaces

Each interface below has the same four parts: a sketch, the data it records for provenance, the test that would pin
it, and whether it is justified to build before 6E concludes (section 4 collects the answer). File names are
proposals: `hunger_games/training/pool.py` for the module (as EXP7 P1 named it), `docs/training/pool.md` for its
page, `tests/test_pool.py` and `docs/tests/test_pool.md` for the tests.

### 2.1 A member: a frozen spec with provenance

**Sketch.** `MemberSpec` wraps a `LearnerSpec` with the facts that say where it came from. Its identity is a content
hash: the SHA-256 of the canonical JSON of `(kind, genome, neural)`, so two members with the same weights are the
same member whatever file they were read from, and a block preset is pinned to the program it expanded to on the
day (presets are code and can change between versions; `blocks.py` line 842 lists `survivor`, `coward`, `brawler`
today). Frozen members play greedy (chaos 0) as champions do in the tournament (EXP7 3.3, confounders), which keeps
the field deterministic given the game seed; a member's chaos is a recorded field so an evaluation that wants a
stochastic archetype can say so.

**Provenance recorded.** `member_id` (the hash); `kind`; `source` (one of `recent`, `best_so_far`, `league`,
`archetype`, `voter`); `path` (the `champion.json` or `checkpoints/<iteration>.json` it was read from, or none for a
best-so-far draw); `run_folder`; `commit` of the tree that produced the weights (from the run's `summary.json` or
`config.json`); `run_seed`; `iteration`; `lesson` at the time of saving and the promotion-reset flag (EXP7 section
7, item 5: a snapshot before a reset is a different policy); a one-line description of its own training field
(for example "23 voters at default genes"); the bank it was selected on (the legacy 50000 bank for every existing
champion, which is why 7D evaluates on a new bank); `chaos`. For a voter: the genes and whether they are
`teacher_genes`. For a block program: the preset name and the program dictionary.

**Pinning test.** A `MemberSpec` round-trips through JSON with its hash unchanged; two members built from the same
`champion.json` by `load_champion_spec` and by the pool's loader have one `member_id`; a member built from a
`champion.json` plays a seeded game action for action as `tests/test_artifacts.py`'s restored spec does; a member
missing `commit` or `source` is rejected at construction, not at use.

**Before or after 6E.** Before: P3's `members.csv` (EXP7 P3) needs exactly this record, and the owner has
authorised P3 (decision 7). The member format is configuration-agnostic.

### 2.2 The per-slot assignment through one job-tuple field (the heterogeneous-slots slice)

**Sketch.** The job tuple grows by one trailing element, `opponents: dict[int, LearnerSpec] | None`, default
`None`: a mapping from a roster slot to the frozen spec that fills it. The factory in `play_rl_episode` consults
it before `create_brain`: a learner slot is a learner as today; a slot in `opponents` is `build_learner(spec,
member_chaos, rng)`; any other slot falls through to `create_brain` unchanged. `_run_episode_job` forwards the
element; `run_tournament`, `_collect` and `play_confirmation` pass `None` unless told otherwise. The assignment is
resolved in the parent (the trainer or the cross-tournament script) so the worker stays stateless; the tuple
carries specs, not a pool object. This slice is what P3's panel and pairwise structures and 7E's league field need
(PREREQUISITE_GRAPH.md section 2, P3 and P1 entries); it has no sampling and no sources.

Which slots are filled matters: `learner_ids` spreads learners across the podiums (common.py line 1027), and a
frozen opponent's podium position is part of the game. The assignment therefore names slots, and a structure that
wants "the same five in the same slots for every seed and every champion" (EXP7 2.4, the panel) writes a fixed
mapping; one that wants the slots drawn writes the draw into the assignment's key (2.4 below).

Cost note, to be measured rather than assumed: a neural member's genome is pickled into every job that carries it.
EXP7 section 5 budgets a 10 percent surcharge for five neural opponents a game; whether the pickling or the five
forward passes dominates is a profiler question (`experiments/profile_training.py`) for the engineering lane after
the slice exists. A worker-side cache keyed by `member_id` is the obvious option if it matters, and it is not part of
this design.

**Provenance recorded.** Per game, in P2's `games.csv` rows: for every slot, its `member_id` or `voter` or
`learner`; the `assignment_key` (2.4) when the assignment was drawn, or `fixed` when it was written by hand. The
tournament's `summary.json` gains the list of distinct members that appeared.

**Pinning test.** Four things. (a) With the element absent or `None`, `tests/test_golden.py`'s ordinary subset
replays bit for bit, unchanged, which is the gate for touching `play_rl_episode` at all. (b) With `{5: brawler}`
the player in slot 5 is a `BlockBrain` running the brawler program and every other non-learner slot is a
`VotingBrain`, and the arena, the generated tribute traits, the podium positions, every player's starting bars and
the learner's first perception vector equal the unpooled game at the same seed. That equality holds for a brawler
and for a voter because neither constructor takes a generator (`BlockBrain.__init__`, `blocks.py` line 867;
`VotingBrain.__init__`, `voting.py` line 108), so the assignment leaves the game's own dice untouched and the game
diverges only once the brawler acts. (b') It does not hold as written for a neural member. `build_learner`
(`common.py` line 1022) constructs `NeuralBrain(chaos, config, rng)` with the generator the factory is handed, which
is the game's own (`game.py` line 137), and `MLP.__init__` (`mlp.py` lines 41 to 44) draws the starting weights from
it before `set_genome` overwrites them. `Game._create_players` (`game.py` lines 180 to 194) generates every slot's
spec first and then, per slot, builds the brain and draws that player's thirst, hunger and health from the same
generator, so a neural member in slot 5 shifts the starting bars of slot 5 and every later slot relative to the
unpooled game at the same seed, by a number of draws that depends on the member's architecture. The arena, the
traits and the podiums are unchanged (specs are generated before any brain, and `spawn_positions` and
`_spread_high_scorers` take no generator). The slice therefore builds a frozen neural member with a throwaway
generator, `numpy.random.default_rng` seeded from the member's hash, passed to `build_learner` in place of the game's
generator; the golden path is unaffected because no job carries an assignment there. Test (b) then repeats with
`{5: <neural member>}` and the same equality claim. If the engineering lane prefers to keep the game's generator,
test (b) for a neural member is restricted to the arena, traits and podiums, and the perturbation of the starting
bars is recorded as a known property of the slice. In either case the learner's own slot already consumes draws
today (the learner is a `NeuralBrain` built the same way), so this is a difference between members of different
kinds, not a new class of nondeterminism. (c) A `greedy=True` game in the trainer (validation, confirmation,
retention) is never given an assignment unless the caller passes one explicitly, which is EXP7 2.3's rule that the
criterion is judged against 23 voters in every arm.

**Before or after 6E.** Before, as a dependency of P3 (decision 7), and the one piece of P1 whose implementation
the owner's decision (9) did not obviously defer. **Proposal for the owner:** record that the heterogeneous-slots
slice is built under P3's authorisation, on P3's isolated branch toward 0.13.0, with the golden check as its gate,
and that no trainer path draws from it until the pool proper is approved after 6E. It is 1 to 2 days of P1's 4 to 5
(PREREQUISITE_GRAPH.md section 4).

### 2.3 The pool as a versioned specification

**Sketch.** `PoolSpec` is a frozen, serialisable description: a schema version; an ordered list of `MemberSpec`;
the mixture (2.6); the sampling rule (2.4, 2.7); the number of pool slots a game gets and how that number scales
with the lesson's opponent count (a fixed count, or a share of the non-learner slots; which one is a policy for
7C's design, since EXP7 3.3 kept five of 23 to protect the lower lessons' chance lines); the chaos frozen members
play at; and `pool_id`, the hash of all of that. A pool is never mutated. Anything that would change it (a new
checkpoint joining the recent source, a league manifest edit) produces a new `PoolSpec` with a new `pool_id` and a
`parent_pool_id`, written as `pool_versions/<n>.json` in the run folder with the iteration at which it took effect.
`OpponentPool` is the runtime object around a `PoolSpec`: it holds the resolved specs in memory and answers
`assign(key, slots) -> dict[int, LearnerSpec]` (2.4). A pool is reproducible in the strict sense that a
`PoolSpec` file plus the champion and checkpoint files it names rebuilds an `OpponentPool` whose every draw matches.

The sources that fill `members` (recent checkpoints from P6, best-so-far, a league manifest with seed exclusion,
archetypes) are functions from their inputs to a list of `MemberSpec`, and nothing else; section 3 describes them.
The pool does not know which source a member came from except as the member's recorded `source` field, used by the
mixture.

**Provenance recorded.** The `PoolSpec` file itself, per version: `pool_id`, `parent_pool_id`, schema version,
`created_at_iteration`, the member list with full provenance, the mixture, the sampling rule, the slot rule, the
commit of the running tree, and the manifest file the league source read (path and its hash). The run's
`config.json` names the first pool version; `games.csv` rows name the `pool_id` in force for that game.

**Pinning test.** A `PoolSpec` round-trips through JSON with an unchanged `pool_id`; changing any member, weight or
rule changes it; `OpponentPool.from_spec(spec)` with the files present reproduces a recorded assignment for a
recorded key; a missing file fails loudly with the member's provenance in the message; versions in a run folder
have monotone `created_at_iteration` and each names its parent.

**Before or after 6E.** The schema and the loader before (they are P3's manifest format too: "the pool's manifest is
the provenance record 7D's manifest extends", EXP7 P1). The trainer's use of a pool after.

### 2.4 Sampling on a recorded stream, reproducible from the seed

**Sketch.** The trainer draws its training seeds from its own generator (`self.rng`, reinforce.py line 969:
`seeds = [int(self.rng.integers(2**31 - 1)) for _ in range(self.rl.episodes_per_epoch)]`). The pool must not
consume from that generator: if it did, a pooled run and its control at the same seed would play different arenas,
and the pairing by seed that every experiment-7 analysis relies on would be weakened for no reason. That is one of
two channels through which a pool can disturb the pairing. The second is inside the game: a frozen neural member
built with the game's own generator consumes draws at construction and shifts the starting bars of its slot and
every later slot (2.2, test b'). A pooled game and its control at the same seed then share arena, traits and
podiums but not every player's starting bars. The slice closes this channel by building frozen neural members with
a throwaway generator seeded from the member's hash (2.2); if that choice is not taken, the residual perturbation
is recorded against the pairing claim rather than left implicit. Instead of the trainer's generator, the
assignment for one game is a pure function of a key: `assignment_key = (pool_id, game_seed)`, fed to
`numpy.random.default_rng` through a `SeedSequence` so the draw is independent of the game's own dice and of the
trainer's stream. Then "an opponent draw is reproducible from the seed" is literally true: given the pool version
in force and the game seed written in P2's row, `assign` returns the same slots and members on any machine, with
no further state. The key includes `pool_id` rather than the iteration because the pool may change between
iterations; the iteration is recorded for reading, not for reproduction. Nothing in the key depends on the batch
size, so a 64-game and a 128-game control (6E's question) draw the same assignment for the same game seed.

The draw itself: choose which non-learner slots the pool fills (uniform without replacement over the non-learner
slots, or fixed slots when the spec says so), then choose members by the mixture (2.6) and the per-slot rule (2.7).
The RNG stream is one generator per assignment, consumed in a documented order (slots, then sources, then members),
so adding a member to a source changes which member is drawn but not which slots are filled.

**Provenance recorded.** Per game: `pool_id`, `game_seed`, the slot-to-member mapping, and the per-source counts of
that game (how many recent, league, archetype, voter slots it actually had), so the realised mixture can be compared
with the nominal one over a run.

**Pinning test.** Same key, same assignment, across two processes and after a reload from `PoolSpec`; different game
seeds give different assignments at the rate the mixture implies; over 10,000 draws the realised per-source counts
sit inside the binomial interval of the nominal weights; the trainer's `self.rng` state after an update is identical
with the pool on and off (the control's game seeds are untouched); the assignment never names a learner slot.

**Before or after 6E.** The key derivation and the draw are configuration-agnostic and small; they can be built with
the schema. Wiring a draw into `_collect` waits.

### 2.5 Difficulty as a measured attribute

**Sketch.** A member has no hand label of strength. Its difficulty is a rating attached from a cross-tournament:
P3's `ranking.csv` (alpha-rank mass, Bradley-Terry strength, mean finishing rank, solo and team rates on the
held-out bank, EXP7 P3) joined to the pool by `member_id`. A rating is a measurement in a field, so the record names
the field and the bank it came from, and a member rated among voters is not thereby rated among brawlers. The
literature behind the choice of estimator is in LITERATURE_REVIEW_ADDENDUM.md section 4: Bradley-Terry for pairwise
cells, its Plackett-Luce generalisation for one-winner-among-many outcomes (Hunter 2004, which the addendum records
as covering Plackett-Luce from reputation rather than from the text read: "the body is known to treat ties and the
Plackett-Luce ranking model; not confirmed from the abstract"), TrueSkill for team results,
Glickman 1999 and Coulom 2008 for ratings that carry an uncertainty and vary along a run, which checkpoints do. The
architecture requires only that a rating arrives with its source and its interval; which estimator a sampling
policy uses (uniform, prioritised by rating, a "beat the ones you lose to" rule in the AlphaStar manner) is a
policy and is proposed, if at all, in 7C's follow-up design. Ratings can be absent; sampling policies that need
them refuse to run without them rather than falling back to uniform silently.

**Provenance recorded.** Per member, optional `rating`: the estimator, the value, its interval, the `ranking.csv`
path and the commit of the tree that wrote it, the bank (`seed_base`, `games`), the field, and the date.

**Pinning test.** A `PoolSpec` whose member carries a rating without a source file is rejected; attaching ratings
from a `ranking.csv` joins by `member_id` and leaves unmatched members unrated with a warning in the run's event
log; a rating-weighted sampling policy is deterministic given the manifest (same key, same draw) and reduces to the
uniform draw when every rating is equal.

**Before or after 6E.** The field in the schema before (it costs nothing and P3 will produce ratings). Rating-weighted
sampling after, and only as a 7C follow-up.

### 2.6 Composition as mixture weights

**Sketch.** The mixture is a probability vector over sources: in EXP7 P1's notation the brief's alpha (voters),
beta (league), gamma (archetypes) and delta (recent checkpoints), with best-so-far as a fifth term. For each pool
slot the draw first picks a source by these weights, then a member within the source uniformly (or by rating, 2.5).
The number of pool slots is a separate field, so "18 voters + 5 league" is `slots: 5, mixture: {league: 1.0}` and
the voters are the fall-through, while a true mixture is `slots: 5, mixture: {league: 0.6, archetype: 0.4}`. A pure
arm is a mixture with one weight at 1.0: that is how 7C's three pure arms and its control (`slots: 0`) are the same
architecture, and how a mixed arm is a later manifest rather than new code. A source with weight above zero and no
members is a configuration error at pool construction, not a silent fall-through to voters.

**Provenance recorded.** The nominal mixture in the `PoolSpec`; the realised per-source counts per game (2.4) and
their run-level totals in `summary.json`.

**Pinning test.** A mixture that does not sum to one within 1e-9 is rejected; a weight on an empty source is
rejected; realised counts over many draws match the nominal weights within the binomial interval; `slots: 0`
produces the unpooled job tuple exactly (an `opponents` element of `None`, not an empty dict, so the golden path is
taken).

**Before or after 6E.** The schema before; nothing else. The weights of any arm are 7C's decisions.

### 2.7 Shared against independent policies per slot

**Sketch.** When a game has k pool slots, two rules are possible and they measure different things. **Shared**: one
member is drawn and fills all k slots, so the learner faces k copies of one frozen policy (a team, with everything
F-065 says about copies: k copies of a strong checkpoint are a different opponent from one copy). **Independent**:
each slot draws its own member, with or without replacement within the game. 7F's exploiter arm ("the frozen champion
filling five of its 23 opponent slots", EXP7 3.6) is shared with k 5; 7C's league arm ("5 policies sampled each
game", EXP7 3.3) reads as independent without replacement. The rule is a field of the sampling spec with those
three values; it is recorded, not inferred.

**Provenance recorded.** The rule in the `PoolSpec`; per game, the number of distinct members among the pool slots.

**Pinning test.** `shared` yields one distinct `member_id` across the k slots in every draw; `independent_without`
yields k distinct members whenever the source has at least k and raises when it has fewer; `independent_with` may
repeat and its repeat rate over many draws matches the arithmetic for the member count.

**Before or after 6E.** The field in the schema before; the trainer's use after.

### 2.8 Cross-play evaluation hooks

**Sketch.** Three hooks tie the pool to P3 without making P3 depend on the pool's sources. (a) **Export**:
`PoolSpec.members` serialises to P3's members manifest (the same `MemberSpec` records with a `role` column added:
`evaluated`, `panel`, `reserve`, `reference`), so a 7C champion's training pool can be handed to the cross-tournament
as a field with one command and no retyping. (b) **Fixed field**: `OpponentPool.as_fixed_field(slots) ->
dict[int, LearnerSpec]` yields one assignment to be reused for every seed, which is 7E's league field and 7D's
panel. (c) **Held-out check**: a run's `pool_versions/` record every `member_id` the learner ever drew; a function
`held_out(run_folder, candidate_members)` returns the candidates the learner never met, which is what 7E means by
"runs the champion never trained against" (EXP7 3.5) and what domain G means by an opponent axis. The ratings of 2.5
flow back the other way, from P3's `ranking.csv` into the pool's members.

**Provenance recorded.** The exported manifest carries the originating `pool_id` and run folder; 7E's results carry,
per champion and field, whether the field was in-distribution (every member met in training), out-of-distribution
(none met), or mixed, as a column rather than a sentence.

**Pinning test.** Export then import gives an equal member list and equal `member_id`s; `held_out` on a run with a
recorded league draw excludes exactly the drawn members; `as_fixed_field` returns the same mapping on every call.

**Before or after 6E.** The export and the schema sharing before, with P3; `held_out` and `as_fixed_field` are small
and configuration-agnostic and can come with the slice. The training-side record they read (`pool_versions/`) after.

### 2.9 Future coevolution as an interface

**Sketch.** A `PoolUpdater` is a protocol with one method, `update(pool: PoolSpec, event) -> PoolSpec | None`,
called by a training loop at well-defined events (a checkpoint written, a promotion, every N iterations) and
returning either a new version or nothing. It never mutates; every returned spec is a new version with its parent
recorded (2.3). The recent-checkpoint source is the first updater (add the newest checkpoint, drop the oldest beyond
the window). Coevolution in domain J's sense, where the members are the learner's own population (the genetic
algorithm's or NEAT's genomes) and the pool is updated by their fitness, is a later updater behind the same
protocol, and a league with exploiters (Vinyals 2019, LITERATURE_REVIEW_ADDENDUM.md section 4) is another. This
page defines the protocol and its record and implements none of it; the point is that the trainer calls one thing
and the versions it produces are the audit trail, whatever fills them. The hazard the literature names, that a
learner's strength against its own history cycles (Hernandez 2019), is why the primary outcome of every pooled
experiment is measured on the fixed held-out field (EXP7 2.3) and never on the pool.

**Provenance recorded.** Per version: the updater's name and parameters, the event that triggered it, and the
members added and removed with their provenance.

**Pinning test.** An updater that mutates its input is caught (the input's hash is unchanged after the call); a
run's versions form a chain from the first `pool_id` with no gaps; the recent updater's window arithmetic (last 200
iterations, every 50, as EXP7 3.3's example) holds on a synthetic checkpoint folder.

**Before or after 6E.** The protocol definition before, as a type and a docs paragraph, so P6's checkpoint format can
be written against it. Every implementation after.

## 3. The sources, as policies

Each source is a function returning `MemberSpec`s. None of them is part of the architecture; each is a policy that
7C or a later design chooses. They are listed so the schema is known to cover them.

| Source | Input | Members | Provenance peculiar to it | Needs |
| --- | --- | --- | --- | --- |
| `recent(run_dir, last, every)` | the run's own `checkpoints/` (P6) | snapshots of the learner within the last `last` iterations at stride `every` | iteration, lesson, reset flag; the pool version changes as checkpoints arrive, through a `PoolUpdater` | P6, and 6C's promotion-reset decision (EXP7 section 7, item 5) |
| `best_so_far()` | the trainer's current champion spec | one member, the champion at the time of the draw; no file | `iteration` and the champion key (`champion_key`, common.py line 141) at the draw; the `member_id` hash is what makes it reproducible without a file | nothing beyond the slice; a checkpoint write at each champion change is the cleaner record and is P6's job |
| `league(manifest, exclude_seed)` | a YAML manifest of champion files with provenance | the saved champions of experiments 5, 5b and 6 (EXP7 3.3) | the manifest's path and hash; the exclusion applied (every member from the learner's own seed removed, EXP7 3.3); the legacy bank the members were selected on | the schema; the manifest is written by hand or by P9's `cross_tournament:` hook |
| `archetypes(names)` | preset names | block programs from `blocks.py` `PRESETS` | the program dictionary, hashed, so a later edit to a preset is a different member | nothing |
| voters | genes | the fall-through, not a member unless a tuned voter is wanted as one | `teacher_genes` or default | nothing |

The league source's exclusion rule is a policy with a mandatory record: the manifest names the rule and the
members it removed for this learner, so a reviewer can see that no champion of seed 19 faced a seed-19 learner.

## 4. Build before 6E, or wait

The owner's decisions of 2026-12-11 allow P2, P8 and P3 now, on an isolated branch toward 0.13.0 (decision 7), and
defer P1's implementation to after 6E while asking for its architecture now (decision 9). The charter requires that
no software change enters a running experiment and that every new mechanism is an option that leaves the golden
baseline unchanged. Against those rules:

**Independently justified before 6E concludes (proposals, each needing the owner's confirmation that it falls under
P3's authorisation rather than P1's deferral):**

1. The `MemberSpec` record and its hash, the `PoolSpec` schema with the mixture, slot, per-slot and rating fields,
   and the loader: P3's `members.csv` and manifest are this schema, and writing P3 without it would mean two formats
   to reconcile later.
2. The heterogeneous-slots slice: the eighth job-tuple element and the per-slot factory with the golden check, as
   the hard dependency of P3's panel and pairwise structures and 7E's league field (PREREQUISITE_GRAPH.md review,
   fix 1). No trainer path passes anything but `None`.
3. The assignment-key derivation and the pure `assign` function, with the reproducibility and mixture tests: small,
   configuration-agnostic, and the thing P3's panel structure uses to put "the same five in the same slots".
4. The export, `as_fixed_field` and `held_out` hooks of 2.8, as P3 utilities.
5. The `PoolUpdater` protocol as a type with a docs paragraph, so that P6's checkpoint file carries the fields
   (iteration, lesson, reset flag) the recent source will read.

Together these are the 1 to 2 days PREREQUISITE_GRAPH.md gives the slice plus the schema work that P3 would do
anyway. They do not change a default, do not touch `hunger_games/` on main while 6B runs (they live on the 0.13.0
branch), and the golden subset is their gate.

**Wait for 6E, and for the decisions that follow it:**

- Any draw from a pool inside `_collect` or `step_epoch`; the per-update assignment; the `pool:` fields of P9.
- The sources of section 3, because the recent source depends on P6 and on 6C's reset decision, and because the
  share of pool slots per lesson is a 7C design decision that depends on the control's shape after 6E (EXP7 section
  7, item 1: the control's batch may be 128).
- Rating-weighted or any adaptive sampling policy; every `PoolUpdater` implementation; coevolution.
- The composition of any arm. This page expresses 7C's four arms, 7F's shared one-member pool and 7E's league field
  and chooses none of them.
- P6 itself. PREREQUISITE_GRAPH.md lists it at one day with no dependencies, but it writes files from inside the
  trainer's save path and the owner's decision 7 did not name it; it is proposed for the stage boundary after 6E
  with the rest of P1, unless the owner adds it to the 0.13.0 branch.

## 5. What this design does not settle

- The pickling cost of neural members per job (2.2) is unmeasured; the 10 percent surcharge in EXP7 section 5 is a
  design estimate, not a profile.
- The chance lines of a mixed field are unknown (EXP7 2.3), so nothing in this architecture lets a pooled training
  game be judged against a chance line; judgement stays on the 23-voter field by construction (2.2, test c).
- Whether frozen members should play greedy or at the voting brain's chaos is taken from EXP7 3.3 as a recorded
  field, not decided here; a sensitivity arm is a policy question.
- The slot rule for lower lessons (fixed count against share) and the treatment of a pool when the lesson's field is
  smaller than the pool slot count are left to 7C's design, which has the chance-line arithmetic.
- `LearnerSpec` is a dataclass and not frozen in Python's sense; whether `MemberSpec` freezes it or copies it is an
  implementation choice for the engineering lane, with the hash test as the contract either way.

## Review

**2026-12-11, independent design review.** Verdict: the design stands with two corrections applied; nothing in it
changes a default, the golden gate is named, and the owner's deferral of P1's implementation is respected. The
reading by the P3 lane that the shared schema is the one it is writing is still outstanding.

Fixes applied:

1. (medium) Section 2.2, test (b), and the pairing argument of 2.4. The page said the assignment leaves the game's
   own dice untouched. That is true for the brawler the test names and for voters, whose constructors take no
   generator, but a frozen neural member placed through `build_learner` is built from the game's generator and
   `MLP.__init__` draws its starting weights from it before `set_genome` overwrites them; `Game._create_players`
   then draws each player's starting bars from the same generator after that player's brain is built. A neural
   member in slot 5 therefore shifts the starting bars of slot 5 and every later slot relative to the unpooled game
   at the same seed, while arena, traits and podiums are unchanged. Evidence: `hunger_games/game.py` lines 136 to
   137 and 180 to 194, `hunger_games/training/common.py` line 1022, `hunger_games/brain/neural.py` lines 92 to 113,
   `hunger_games/brain/mlp.py` lines 41 to 44, `hunger_games/brain/voting.py` line 108, `hunger_games/brain/blocks.py`
   line 867. Test (b) now states the kinds it holds for, a test (b') names the neural case, the slice builds frozen
   neural members with a throwaway generator seeded from the member's hash (with the restricted equality claim as
   the fallback if that is not taken), and 2.4 names the in-game channel beside the trainer's `self.rng`. The
   learner's own slot already consumes draws today, so this is a difference between member kinds, not a new class
   of nondeterminism.
2. (medium) Section 2.5. Hunter 2004 was cited as supplying the Plackett-Luce generalisation as settled fact. The
   addendum's entry (LITERATURE_REVIEW_ADDENDUM.md lines 330 to 334) carries a verification caveat: the body is known
   by reputation to treat Plackett-Luce, not confirmed from the abstract, and the body was not read. The caveat is
   now carried on the page.

Declined: none.
