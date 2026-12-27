# Simulator v2 specification: versioned extensions to the Hunger Games environment

**Date:** 2026-12-26. **Author:** the simulator-specification lane. **Status:** design only. Nothing here is
implemented, and every parameter value below is a proposal flagged **[for independent review]**, because the
owner's mandate (RESEARCH_DECISIONS.md, 2026-12-26, items 7 to 13 and 16) makes balancing values reviewed
experimental parameters, not facts.
**Implementation status of every mechanic in this file:** missing. **Evidence status:** untested.
**Scope marker:** the whole of this specification is post-baseline work. Which parts fall before the June 14, 2027
deadline is a roadmap question (section 12 gives costs; item Q1 asks the owner).

## 0. Summary

The current simulator (called v1 from here on) stays the reference benchmark. Every new mechanic is an extension
with its own on/off flag, defaulting off. With all flags off, v2 code must reproduce v1 exactly: the same random
draws, the same observation vector, the same golden files in `tests/golden`. Extensions are grouped into
topics: attributes, perception and beliefs, inventory and chests, biomes and climate, alliances, sponsors,
gamemakers, and the flagship benchmark tiers. The configuration has nine flagged sub-dataclasses (`attributes`,
`beliefs`, `inventory`, `chests`, `climate`, `alliances`, `sponsor_rules`, `gamemaker_rules`; `beliefs` carries three
separate flags) and one non-flag field, `tier`, a named preset that only selects values of the other flags (tiers
are configurations, not mechanics). Each topic has a rule set, a parameter table, observation and
action changes, and a test plan. Section 12 orders the work into milestones M0 to M12 with effort, risk and the
campaigns that depend on each. Section 13 lists the open questions for the owner.

## 1. What v1 is (the grounding for every rule below)

Read from `hunger_games/` at commit 12dd168. Everything in this section is a description of existing behaviour.

| Area | v1 fact | Source |
| --- | --- | --- |
| Arena | 120 by 120 grid, one Perlin height field classified into water, sand, grass, rock by two thresholds. `HUNT_DIFFICULTY` and `MOVE_SUCCESS` are per-terrain tables (grass 1.0, sand 0.85, rock 0.6, water 0.5 move success). | `terrain.py`, `config.py` |
| Clock | 24 ticks per day, 24 days, so at most 576 ticks. Thirst drains over 3 days, hunger over 7. | `config.py` |
| Tribute | 24 tributes. Endowments are only `training_score` (1 to 12, normal around 6.5), `survival_score` (0.05 to 0.95, 60 percent from training score, 40 percent uniform), district, sex. | `game.py` lines 212-231 |
| Combat | Each side rolls `threat_level` (0.4 survival + 0.4 weapon + 0.2 health) plus `chaos` times normal(0, 0.2). Higher roll wins; a tribute whose health reaches 0 or below is eliminated; loser takes 0.35 + 0.45 times the winner's weapon quality; winner takes 0.05 + 0.10 times the loser's weapon quality. Reach is 1, 2 or 3 cells by weapon tier. | `player.py` `attack` |
| Needs | Thirst, hunger, health on 0 to 1 bars. Bleeding below health 0.5. Death at thirst 0 or hunger 0. | `player.py` |
| Inventory | Three counters on the player: `food`, `medicine`, `weapon_quality`. No capacity, no weight, no ownership. Items on the ground are one `ResourceKind` per cell. | `player.py`, `resources.py` |
| Actions | `rest, move, drink, eat, hunt, pick_up, heal, attack, flee`, move and flee in 9 directions. | `actions.py` |
| Observation | `Perception.to_vector()`, length 50 (`VECTOR_SIZE`). Own bars, own scores, nearest water and grass direction and distance, nearest resource, the nearest other player's relative position, threat and exact health, the circle distance, day fraction, alive fraction, field-knowledge summary. Vision radius 8, landmark radius 30. | `perception.py` |
| Opponent information | Other tributes within 8 cells are seen with their exact health and threat. Nothing is remembered. | `player.py` `perceive` |
| Gamemaker | One rule: after one quiet day (no eliminations) a lethal ring shrinks toward the centre over 6 days; 0.08 health per tick outside; minimum radius 8. | `gamemaker.py` |
| Sponsors | Once a day, each living tribute in need (health under 0.6, thirst or hunger under 0.35) rolls `sponsor_gift_chance` (0.5) scaled by favour (training score, career district, kills). Delivers one medkit, 3 food, or 0.6 water directly into the hands. | `sponsors.py` |
| Layouts | `ring` (default) and `cornucopia`; both place food, weapons, medkits. Medkits are rare. | `resources.py` |
| Test anchor | `tests/test_golden.py` with `tests/golden/` and `tests/golden_arena/`, plus `tests/test_arena_equivalence.py`. | tests |

Two consequences matter for design. First, v1 gives every agent full information about the health of anyone in
sight and none about anyone out of sight, so a belief model has nothing to do yet; extension P1 changes that on
purpose. Second, the observation is a fixed 50-number vector and `NeuralConfig.input_mask` exists, so a v1-trained
policy can be run in v2 if the v2 vector starts with the 50 v1 numbers and appends new blocks (rule V4 below).

## 2. Versioning and evaluation protocol

### 2.1 Environment version ids

- `hg-env-1.0` is v1: the environment as of commit 12dd168 with the defaults in the README table. It is frozen.
  A bug fix that changes any random draw or any outcome is not allowed under this id; it creates `hg-env-1.1`
  with a documented erratum and a bridge study, the way the project already treats rule regimes (0.7 to 0.9
  versus 0.11 rules in FINDINGS.md).
- `hg-env-2.<n>` ids are for extension bundles. The version id is a derived label, not a free field: it is a hash
  of the sorted set of enabled extensions and their parameter values, plus the major number. Two runs with the same
  extension flags and parameters have the same id; a changed balancing value changes the id.

### 2.2 Configuration

Add to `SimulationConfig` one field, `extensions: ExtensionConfig`, a nested dataclass with one sub-dataclass per
family (`attributes`, `beliefs`, `inventory`, `chests`, `climate`, `alliances`, `sponsor_rules`,
`gamemaker_rules`) plus the preset field `tier` (section 9; it holds no flag of its own and expands to values of the
others). Each sub-dataclass has `enabled: bool = False` as its first field, except `beliefs`, which has three
separate flags (`perception_noise`, `belief_update`, `entity_records`, defaulting off), because 4.1 requires the three
mechanisms to be separable. Rules:

- **V1 (off means absent).** When a family's `enabled` is False, no code path of that family runs and no random
  number is drawn from the shared generator on its behalf. This is what keeps the golden files unchanged.
- **V2 (separate generators).** Each enabled family draws from its own generator seeded with
  `numpy.random.SeedSequence([game seed, *family-name bytes])` (not Python's `hash()`, which is randomised per
  process and would make runs irreproducible), never from `Game.rng`. Turning one family on then does not shift the random stream
  of the others, so ablations stay clean. (v1 draws come from one shared generator; a family that must interleave
  draws with v1 events, for example attribute-dependent combat noise, uses `Game.rng` only when its flag is on.)
- **V3 (round trip).** `to_dict` writes `extensions`; `from_dict` supplies all-off when the key is missing, so
  every historical run folder loads as `hg-env-1.0`.
- **V4 (observation prefix).** The v2 observation is the 50 v1 numbers followed by one fixed-size block per
  enabled family, in a fixed family order. A disabled family contributes no block (not a block of zeros), so the
  vector length is a function of the enabled set and is recorded as `observation_size` in the run's manifest. A
  v1 policy is evaluated in v2 by slicing the first 50 numbers; a v2 policy is evaluated in v1 by zero-padding.
- **V6 (flag dependencies, validated at config load).** A config that enables a family without its prerequisites
  is rejected with an error, not silently repaired:

| Flag | Requires |
| --- | --- |
| `chests` | `inventory` |
| `inventory.give`, `inventory.steal`, `inventory.death_drops` | `inventory` |
| `inventory.steal` | `inventory` (no sleep state exists in this version, so no `climate` dependency; see Q19) |
| `climate.fire` | `climate` |
| `alliances` | `beliefs.entity_records` (trust is stored in records) and `inventory` for sharing arms |
| `beliefs.belief_update` | `beliefs.entity_records` |
| `beliefs.entity_records` | none (works with or without `perception_noise`) |
| `sponsor_rules` chest drops | `chests` |
| `gamemaker_rules` hazards | `climate` |
| attribute-dependent thermal terms | `climate` (without it the term is simply absent, not an error) |

- **V5 (action prefix).** New actions are appended to the action enumeration after the 9 v1 kinds, in family order.
  A disabled family's actions are not offered; a legal-action mask (`NeuralConfig.legal_mask` already exists)
  covers the rest.

### 2.3 What a run records

Every run's manifest gains: `env_version_id`, the full extension configuration, the observation size, the action
set, the code commit, and the hash of the v1-equivalence golden file at that commit. The research orchestrator
refuses to compare two runs in one table unless their `env_version_id` matches or the comparison is explicitly
declared a cross-version comparison and labelled as such.

### 2.4 Keeping historical comparisons valid

- All 6D to 6F results are `hg-env-1.0` results and stay so. No v1 policy checkpoint is retrained or overwritten.
- A CI-style check runs the golden test in two modes: v1 config, and v2 code with every flag explicitly off. Both
  must give byte-identical game results over the existing golden seeds, and the final state of `Game.rng` after each game must also be identical (a test that compares only outcomes would miss a stray random draw that happens not to change the result). This test is milestone M0's exit gate and
  runs before every later milestone merges.
- New extensions never edit v1 constants. A parameter that v2 makes variable (for example `DRINK_AMOUNT` scaled by
  body size) reads `base * modifier`, where the modifier is exactly 1.0 when the family is off.

### 2.5 Fixed-policy and retrained-policy evaluation

Each substantial mechanic gets both evaluations, because they answer different questions.

| Protocol | Procedure | Question it answers | What it cannot answer |
| --- | --- | --- | --- |
| **Fixed-policy (transfer) evaluation** | Take a frozen v1 policy set (the S64 working configuration, several seeds, plus the scripted voting baseline). Run N games with the mechanic switched on, and N matched games with it off, same seeds. Report win rate, survival days, kills, and the placement distribution with intervals. | How much does the mechanic change outcomes for an agent that has not adapted? A mechanical-effect size. | Whether a policy can exploit the mechanic. A mechanic that does nothing to a fixed policy may matter a lot once learned. |
| **Retrained-policy evaluation** | Train the same learner (same recipe, same compute) from scratch under the mechanic, several seeds, and compare with v1-trained controls at equal training games. Evaluate each in its own world and cross-evaluated in the other. | Does the mechanic change what is learnable, and does learned behaviour specialise? | Mechanical size (confounded with adaptation). |

Required for every substantial mechanic: both, with the same seeds blocked between arms, a pre-registered primary
outcome, cross-evaluation (v1 policy in v2 world, v2 policy in v1 world), and a behaviour-neutrality check
(behaviour count: action histograms under the fixed policy). "Substantial" means any family with a flag; the
smaller pieces within a family get fixed-policy evaluation only. Sample size follows the project's reporting
standard (STATISTICAL_REPORTING_STANDARD.md); this spec does not set power targets and says so.

**Known confounds and the controls they require.**
- *Matched seeds are matched only partly.* Same game seed means the same arena and roster only until some family
  draws from `Game.rng`. Families that must interleave with v1 events (combat noise with attributes on) do draw
  from it, so after the first such draw the two arms' games diverge. Matching therefore means matched arena,
  roster and starting attributes, not matched trajectories; analyses must not treat arms as paired beyond that.
- *Null-block control for retrained arms.* A larger observation vector changes the network (a wider input layer,
  different initial weights, different effective learning rate on the first layer). Every retrained comparison
  includes a control arm: a v1-world policy trained with the enlarged input layer fed zeros in the new block
  (and the new action slots masked). Differences between the mechanic arm and the null-block arm, not the plain v1
  arm, are attributable to the mechanic.
- *Opponent population.* Each study names the opponent population explicitly: self-play copies of the learner,
  scripted voting brains with default genes, a frozen earlier checkpoint, or a mix with stated proportions. A
  result is stated for that population only.
- *Behaviour count* means the action histogram per policy per arm (counts of each action kind per game), nothing
  more.

## 3. Attributes

### 3.1 Principle

Attributes are inherent endowments: values a tribute has at the start and that do not change within a game (an
acquired skill is a separate, later mechanism; see 3.5). No attribute may be dominant: each must have a benefit and a cost, and strength and body size are proposed with costs in two systems each.
Intelligence is proposed with two weak costs of one physiological story (3.2); if the independent review judges
that insufficient, the principle is weakened for intelligence to "one cost, shown by test not to be dominant". The
decisive check is the no-dominance test (3.6), which must show that no attribute setting has a win rate above
the others by more than a pre-registered margin when the agents are equally good. **Which attribute combination
is balanced is itself an experimental parameter [for independent review]; this spec proposes, a review lane
calibrates.**

v1 already has two endowment numbers: `survival_score` and `training_score`. In v2 with attributes on, they keep
their v1 meaning (so district-dependent sponsor favour still works) and the new attributes are added beside them.
`threat_level` stays as the v1 formula when attributes are off; with them on, combat uses 3.2.

### 3.2 First three attributes

All attributes are standardised to a latent score z (mean 0, standard deviation 1) and mapped to a modifier by
`1 + k * z`, clipped to a range, so that 0 is average and the v1 value is the average. Proposed initial values:

**Strength (S).** Physical force.
- Benefit: fight damage dealt times `1 + 0.20 z_S` (clip 0.6 to 1.4); carrying capacity times `1 + 0.25 z_S` (clip
  0.5 to 1.5); `MOVE_SUCCESS` on rock times `1 + 0.05 z_S`.
- Cost, system 1 (food): hunger drains times `1 + 0.10 z_S` (muscle needs fuel). Cost, system 2 (climate,
  proposal): heat tolerance times `1 - 0.10 z_S` (muscle mass dissipates heat poorly), active only with `climate`.
- Question posed: do agents with different physical endowments learn different engagement policies (fight
  versus avoid)?

**Intelligence (I).** Information processing and planning (it changes what is known, not the world).
- Benefit: perception noise on remote information shrinks, `sigma = sigma_0 * exp(-0.25 z_I)` (section 4); entity
  record memory length times `1 + 0.3 z_I`. Intelligence changes only what is known (perception and memory); it has
  no effect on hunting, combat or movement, and no action-level noise is added.
- Cost, system 1 (food, proposal): hunger drain times `1 + 0.08 z_I` (neural tissue is expensive). Cost, system 2
  (water and heat, proposal): thirst drain times `1 + 0.05 z_I` and, with `climate`, heat tolerance times
  `1 - 0.05 z_I`. Both come from one story (a high-metabolism brain), so this is a weaker second cost than the
  other attributes have; whether 0.08 and 0.05 together are enough is a review question and the no-dominance
  test (3.6) is where it is settled. There is **no combat benefit**.
- Question posed: does better perception pay for its upkeep, under which food scarcity?

**Body size (B).** Mass and stature.
- Benefit: damage taken times `1 - 0.15 z_B` (clip 0.7 to 1.3); damage dealt times `1 + 0.10 z_B`; carrying capacity
  times `1 + 0.30 z_B`; cold tolerance in climate mode (lower surface area per unit mass).
- Cost: hunger and thirst drain times `1 + 0.20 z_B` and `1 + 0.10 z_B`; **stealth**: another tribute's detection
  radius for this one is `vision_radius * (1 + 0.15 z_B)` (larger bodies are seen from farther); heat tolerance
  falls with size in hot regions; move success on rock and in water per 3.3.
- Question posed: does the cost of size select for different behaviour than the benefit would suggest?

The coefficients are deliberately modest and **symmetric in sign structure**: each attribute has a stated cost, and
the table in 3.5 tests it. All numbers [for independent review].

### 3.3 Aquatic and other movement follows from mechanics, not from a swimming attribute

There is no swimming attribute (owner's instruction). Water in v1 is a terrain with `MOVE_SUCCESS` 0.5 and no
other effect. In v2 with attributes on, water cells are governed by physical quantities the agent already has:

- **Move success in deep water** = `base_water_success * f(strength, body size, endurance, load)`, where load is
  carried weight divided by capacity. The form below is a **hand-set proposal, not a derived physical law**. It
  stands in for quantities this grid world does not simulate: strength stands in for propulsion, body size for drag
  (a larger body is slower) offset by buoyancy (a larger body floats better), load for added mass and lost
  buoyancy, and endurance for sustained effort. The signs of the coefficients (strength +, body size -, load -,
  endurance +) are the proposal; the review lane should decide whether body size should be net positive or
  negative in water. Initial form: `p = clip(0.5 + 0.10 z_S - 0.05 z_B - 0.30 * load_fraction +
  0.10 z_E, 0.05, 0.95)`. E (endurance) is used only if that attribute is enabled; otherwise z_E is 0.
- **Cold-water heat loss**: with climate on, each tick in water subtracts temperature reserve at a rate that falls
  with body size (see 6.4); long swims can bring hypothermia. This produces specialisation among body types
  without a swimming rule.
- **Drowning**: not added in the first version; an open question (Q6) whether heavy loads in deep water should
  cost health. If added, it is a function of load fraction only.

### 3.4 Candidate later attributes, each with its question

Not for the first release. Each is built only if its question is accepted and the first three are validated.

| Attribute | Mechanical role | Scientific question | Overlap risk |
| --- | --- | --- | --- |
| Agility | Chance to avoid an attack (dodge), move success on rock and slopes, flee success | Does a speed-for-power trade-off support a hit-and-run policy? | Overlaps strength through combat; define it as defence-only |
| Endurance | Slower accumulation of fatigue and cold stress; larger temperature range; hunger drain flat | Do long-horizon survival policies appear when endurance is high? | Needs the fatigue system (climate); build with climate |
| Combat proficiency | Accuracy and weapon-use bonus; acquired by use (3.5) | Does skill acquisition change the value of seeking fights? | Mostly an acquired skill, not an endowment |
| Survival knowledge | Hunt, forage, water-finding and shelter yield; acquired from experience | Is knowledge transferable between agents via alliances (section 7)? | Inheritable only through teaching or alliance information |

### 3.5 Endowment distributions, correlations and districts

- **Sampling.** Draw a latent vector z = (z_S, z_I, z_B, plus later attributes) from a multivariate normal
  with correlation matrix R through a **Gaussian copula**: sample correlated normals, map each coordinate through
  the standard normal CDF to uniform, then through the inverse CDF of that attribute's marginal (initially
  normal truncated at +/- 2.5). With R equal to the identity the attributes are independent. Proposed initial
  correlations, all configurable and **[for independent review]**: R(S,B) = +0.4 (big people tend to be strong),
  R(S,I) = 0, R(I,B) = 0. A second configuration with R(S,B) = 0 is a mandatory control, because correlated
  endowments confound attribute effects.
- **Total budget option.** A config switch `attribute_budget` constrains the sum of standardised attribute
  modifiers to a constant (an allocation model), so no tribute is good at everything. Off in the first
  release; used in the "balanced tiers" benchmark.
- **District advantage.** Each district has a mean shift per attribute (for example a resource-rich district gets
  +0.3 in the mean of z_S), kept in a table in `districts.py` extension and flagged as parameters. District shifts
  are applied to the mean before the copula, so they stack with career-district favour from the sponsors; the
  tier design (section 9) separates them.
- **Inherent versus acquired versus resources versus training versus help.** Five channels, each its own switch so
  a study can vary one:

| Channel | Mechanism | Changes within a game? |
| --- | --- | --- |
| Inherent endowment | Attributes above | No |
| Acquired skill | Counters that grow with use (hunt count, fight count), later; with a ceiling and decay | Yes |
| Initial resources | Starting inventory by district (food, a weapon tier, a medkit; **never a chest**, because chests have exactly three sources, 5.4) | Spent during the game |
| Training | The existing `training_score` (its role in v1 stays) | No |
| External help | Sponsors, gamemaker deployments, allies (sections 7 and 8) | Yes |

A study that varies advantages must declare which channel it changes. The flagship tiers (section 9) are built
from these channels.

### 3.6 Tests

- Property tests: modifiers equal 1.0 at z = 0 and are monotone; clipping holds.
- Copula test: sample 10,000 draws, check the empirical correlation matches R within 0.03 and the marginals
  (Kolmogorov-Smirnov against the normal truncated at +/- 2.5).
- Golden: attributes off equals v1.
- **No-dominance test.** With 24 tributes the chance win rate is about 4.2 percent (1/24), so an absolute band of
  +/- 5 percentage points around it would accept nearly any result and cannot detect dominance. The test is relative.
  One tribute has z = +1.5 on one attribute (others 0) among 23 at z = 0, over 5,000 games per attribute (a
  rotating slot, so position does not matter). The statistic is the **win-rate ratio** to the chance rate 1/24
  (and, as a second statistic, the expected placement share). Pre-registered margin (proposal, **[for independent
  review]**): the ratio must lie between 0.67 and 1.5 for every attribute, and the three ratios must differ from one
  another by less than a factor of 1.5, with intervals reported. A failure triggers a rebalancing round, not an
  ad hoc patch. Interval half-width at 5,000 games and p about 0.042 is about 0.6 percentage points, so ratios
  of 1.5 (a 2-point change) are detectable.
- **Limitation of the scripted population and the learned-policy variant.** The default-gene voting brain does not
  read perception noise, belief records or intelligence-dependent memory, so intelligence's benefit is never
  exercised by this test: it measures only intelligence's cost, and would call intelligence dominated by
  construction. The test is therefore run in two populations: (a) scripted voting brains, valid for strength and body
  size and reported as "intelligence cost only"; (b) a **learned-policy variant** with policies trained in the v2
  world with perception noise on (the retrained protocol of 2.5), the only population in which intelligence's
  benefit exists. Intelligence's no-dominance claim rests on (b) alone.
- **Aquatic movement test.** Water move success is monotone in strength, falls with load fraction, and matches the
  stated formula at hand-computed inputs; a heavy tribute in deep water at load fraction 1.0 reaches the clip floor.
- **No-combining test.** An enumeration test lists every action kind and asserts none takes two inventory items and
  yields a new item type (no crafting exists); chests are only moved, never created, by actions.
- Cost-visible test: with each attribute at +2, check the cost shows up (hunger drain, detection radius, etc.)
  by reading the recorded quantity, not only the outcome.

### 3.7 Observation block `attributes` (what an agent knows of attributes)

Own attributes (3 numbers, standardised z divided by 2.5): strength, intelligence, body size, always observed by
their owner exactly (a tribute knows its own body), constant within a game. Opponent attributes: only **body size
is visible**, as one number for the nearest visible tribute (scaled z_B, noised by the 4.2 mechanism when it is on,
because appearance is a perceived quantity). Strength is not observed directly (it is only inferable from
outcomes: damage seen, weapons carried); intelligence is never observed. The entity record (4.4) stores body size as
the only attribute field `last_attributes` can legitimately hold. The block adds 4 numbers when `attributes` is on.

## 4. Perception and beliefs

### 4.1 Separable mechanisms

Three mechanisms, each with its own flag and parameter group, never merged: (a) **perception accuracy**
(what the sensor reports, noise as a function of intelligence), (b) **belief updating** (how the record turns a
report into an estimate), (c) **risk attitude** (how the policy uses an estimate, learned or a scripted bias).
A study that changes one fixes the other two. The test plan includes an interaction table across the three.

### 4.2 Perception accuracy (family `beliefs.perception`)

v1: exact health and threat for any tribute within 8 cells. v2 proposal: the reported health of an opponent is
`h_reported = clip(h_true + eps, 0, 1)`, `eps ~ Normal(0, sigma)`, with
`sigma = sigma_0 * exp(-0.25 z_I) * (1 + 0.5 * d / vision_radius)`: noise grows with distance, and shrinks with
intelligence. Initial sigma_0 = 0.10, range 0 to 0.30, **[for independent review]**. `sigma_0 = 0` is exactly v1
(with the mechanism's flag on). The threat number is noised the same way. Own-state values (own health, thirst)
are never noised. Noise is drawn from the family generator (rule V2).

Temporally correlated noise (candidate belief-model item 5 in 4.3) is a property of the noise process, so it
lives here: `eps_t = rho * eps_{t-1} + sqrt(1 - rho^2) * N(0, sigma)`, per (observer, target) pair, with
rho in {0, 0.5, 0.9}.

### 4.3 Belief models for an opponent not currently observed (family `beliefs.update`)

When an opponent leaves vision, the agent has no new report. What does it assume about that opponent's health?
Candidates, each a separate implementation behind one interface `BeliefModel.estimate(record, now) -> (mean,
uncertainty)`, so they can be compared on identical games:

| id | Model | Rule | Question it poses |
| --- | --- | --- | --- |
| B0 | v1 equivalent | No memory; an unseen opponent is absent from the observation. | The baseline. |
| B1 | Fixed conservative prior | Unseen opponent assumed at full health (1.0), uncertainty maximal. | Does a pessimistic (about my safety) fixed assumption protect agents, and at what cost to aggression? |
| B2 | Time-dependent pessimistic prior | Estimate relaxes to 1.0 as time since last seen grows: `h = last + (1 - last)(1 - exp(-dt / tau))`. tau initial 24 ticks, range 6 to 96. | A wounded opponent heals or finds a medkit; how fast should the assumption move? |
| B3 | Time-dependent optimistic prior | Estimate drifts downward from the last value (bleed): `h = last * exp(-dt / tau_b)` with bleeding only below 0.5. | Do agents exploit injured opponents who in fact deteriorate? |
| B4 | Last-observation persistence | `h = last` for any dt. | The simplest memory baseline. |
| B5 | Recovery-aware updating | Expected health change uses the environment's own physics (v1 `BLEED_PER_TICK` 0.004 below 0.5; `REST_AMOUNT` 0.02, which applies only at health 0.5 or above because v1 `rest` does nothing below the wound threshold; medkit 0.40 with an estimated chance of having one): `h(t+dt) = h(t) + drift(h, dt)` with a variance that grows as `dt * q`. | Is a mechanistic prior better than a flat one? |
| B6 | Temporally correlated noise model | Estimator that knows the noise is autocorrelated with rho and discounts repeated reports accordingly. | Does modelling the noise process matter? |
| B7 | Bayesian filter | Discretised health (20 bins), transition matrix built from B5's physics, observation likelihood from 4.2's noise; posterior mean and variance fed to the policy. | Is a proper filter better than heuristics, given the compute cost? |
| B8 | Learned transition model | A small network trained on logged games to predict next-health distribution from (last health, dt, last location, season); frozen at evaluation. | Does learning the dynamics improve on B5/B7? |
| B9 | Recurrent or attention memory in the policy | The agent's network carries state (a GRU, or attention over the last K entity records) and learns its own belief. No hand-written belief. | The end of the line: does an agent given raw history learn what B1 to B8 encode by hand? |

B0 to B7 are rule-based and cheap. B8 and B9 are learned and belong to the architecture campaign (F); they are
specified here only to fix the interface and the leakage rules.

### 4.4 Persistent entity record (family `beliefs.records`)

Each agent keeps one record per other tribute it has ever perceived. Fields:

| Field | Meaning | Updated when |
| --- | --- | --- |
| `identity` | Tribute id (not name, not district unless seen) | First encounter |
| `ever_encountered` | Boolean | First encounter |
| `last_seen_tick` | Tick of the last observation | Each observation |
| `last_health` | The last reported health (noisy, from 4.2) | Each observation |
| `last_location` | Last observed (x, y), with the tick | Each observation |
| `last_resources` | Last observed weapon tier, visible carried-item flags | Each observation |
| `last_attributes` | Attributes visible from appearance (body size is visible; intelligence is not; strength is partly visible through weapon use) | Each observation |
| `estimated_condition` | Output of the selected belief model (mean) | Every tick (cheap) or on demand |
| `uncertainty` | Output variance or width | Same |
| `encounter_history` | Short list of events: saw, fought, was attacked by, was helped by, shared with; bounded to K (initial 8) | On the event |
| `relationships` | Alliance state, trust score, reputation seen (section 7) | On the event |

Memory cost: 24 tributes by at most 23 records, constant arrays (struct of numpy arrays, shape (24, 23, F)), not
Python objects, because throughput matters (section 12). The observation block includes the nearest-K records
(K = 3) as (relative last location, time since seen, estimated condition, uncertainty); the nearest in sight is
still the v1 entry.

### 4.5 Strict no-leak rule

**Rule L1.** A belief, a record, a feature or a reward-relevant observation may be a function only of the agent's
own history of legitimate observations (including its own actions and the results of its own actions) and of
public announcements it received. It may not read the target's current hidden state, an unobserved tribute's
location, health or inventory, the gamemaker's undisclosed plans, or any other agent's private record.

Mechanics that need to enforce it: records are written only inside the perception call and the event handlers
of events the agent was party to; `estimated_condition` is computed from the record and the clock alone; the
function that builds the observation takes `(record_store_for_this_agent, own_state, public_state)` and has no
reference to the `Game` object.

Tests:
1. **Shuffle test.** Run a game to tick t. For one observer, copy the world, then permute the hidden state of
   every tribute not currently in the observer's vision (health, thirst, hunger, location, inventory, attributes
   not visible). Rebuild the observer's observation vector; it must be byte-identical to the unshuffled one.
   Repeat for 200 observers and 20 games per belief model.
2. **Perturbation test.** Change one hidden value by a large amount and confirm a zero change of every
   observation feature that does not depend on it by the rules.
3. **Record-source test.** Instrument writes to records; assert that every write was preceded in the same tick
   by a perception of that target or an event involving it.
4. **Training-time test.** The reward may use privileged information (the project already does), but an
   `observation_audit` mode checks the policy input only.
5. **Negative control.** A deliberately leaky implementation (reads true health) must fail the shuffle test; if
   the test passes it, the test is broken.

## 5. Inventory, carrying capacity, ownership, theft, sharing, and chests

### 5.1 Principle: intertemporal choice, not crafting

The aim is a decision: consume now, carry, or save. There is **no crafting of any kind**: no combining items, no
building a chest from materials, no recipes. A chest is a limited consumable resource that exists in the world
because the world put it there.

### 5.2 Inventory and carrying capacity (family `inventory`)

- Item types: food (weight 0.1 each), water ration (0.15), medkit (0.2), weapon (by tier: rock 0.2 to bow 0.5),
  chest-item (a carried, undeployed chest, 1.0 when empty, plus contents), and later keys or tokens (none in v1).
  Initial weights **[for independent review]**.
- Capacity `C = C_0 * (1 + 0.25 z_S + 0.30 z_B)` with `C_0 = 2.0` weight units, clip 1.0 to 4.0. Equal to unlimited
  (v1) when the family is off.
- Load fraction `L = carried weight / C`. Effects, all above 1.0 only in a small slope: move success times
  `1 - 0.30 max(0, L - 0.5)`; hunger drain times `1 + 0.10 L`. A tribute cannot pick up an item that would put
  `L` above 1.2 (it must drop something). These are parameters.
- Actions: `drop(item_kind)` (a new action), `pick_up` (extended; picks the best item or the item type given by a
  parameter). The "which item" choice is a small discrete sub-action, to avoid a large action space.

### 5.3 Ownership, theft and sharing

- **Ownership.** Carried items are owned by the carrier. A dropped item is unowned (anyone can pick it up) after
  `T_drop = 3` ticks; before that it is "reserved" for the dropper (a short grace so that a tribute can drop and
  re-pick without losing it). **[for independent review]**
- **Theft.** `steal(target)` (new action) is allowed when the target is within 1 cell and not allied. Success
  chance `p = clip(0.4 + 0.15 (z_S,thief - z_S,target) + 0.1 (stealth difference by body size), 0.05, 0.9)`
  (initial theft coefficients, **[for independent review]**). v2 defines no sleep state, so there is no "target
  asleep or watching" term; if one is wanted, a sleep mechanic is a separate proposal (Q19). On success
  the thief takes one item chosen by a fixed rule (food first, then medicine, then weapon, then chest-item). On
  failure the target is alerted, and a fight may be resolved under the existing combat rule. The thief's
  record always gets an event. The victim's record gets a "stolen from by j" event only if the victim perceived j
  at that tick (j within vision); otherwise the victim learns only the legitimate own-state fact that an item is
  missing, with no identity (rule L1: an event is written to a record only when its subject was perceived).
- **Giving and sharing.** `give(target, item_kind)` transfers one item to an adjacent tribute. Allowed to anyone;
  an ally gives for free; a non-ally who is given something only receives it (no obligation rule). Reciprocity must
  be learned, not enforced (section 7).
- **Death drops.** When a tribute dies its carried items drop at its cell as a loot pile, unowned immediately. v1
  discards them; with the family on this becomes a mechanism for killing-for-resources, a new incentive that must
  be flagged in analyses.

### 5.4 Chests

A chest is a limited consumable deployment resource. **Provenance.** The owner's item 10 specifies only: no
crafting; chests are limited consumable deployment resources; they come from three sources (found, sponsored,
placed at the central supply); naturally placed chests start unclaimed; a full unclaimed chest must be emptied before
it can be moved; and that the full lifecycle is to be proposed. Everything else in this section (claim, locks,
the extension of the empty-before-moving rule to owned chests, prying, grant and revoke, durability, destruction,
recovery, the redeployment cap, concealment, all numbers) is **proposed, not owner-specified**, and the whole
lifecycle is a proposal under item 10 awaiting review (Q9).

Two different objects must never be confused:

- **Chest item (carried).** A container in an inventory. Weight 1.0. **A carried chest is always empty** (proposed,
  not owner-specified): there is no action that loads a carried chest, so the question of moving a full chest never
  arises for carried chests, and a chest can only be deployed empty. Contents enter a chest only by `deposit` after
  deployment. It has no location while carried. (Consequence: a sponsor-sent or centre-placed chest is an empty
  container that trades capacity and effort for a later storage place; this is flagged in Q9.)
- **Chest object (deployed).** A storage object on a cell. Has a location, an owner or none, a capacity `K_c`
  weight units (initial 3.0), a contents list, a lock state, and a durability.

**Acquisition (three sources only).**
1. *Found naturally.* A small number of chest objects (initial 6 in the arena, range 0 to 20) are placed at
   generation as **unclaimed, deployed, full** storage objects (full of mixed supplies from the same loot table as
   ground resources; contents are a fixed budget, so total world supply is conserved against v1 when the
   family is calibrated).
2. *Sent by sponsors.* A sponsor drop (section 8) may deliver a chest item (carried, sealed) to a tribute instead of
   loose items. It is one extra form of a gift, at a cost to the sponsor budget.
3. *Placed at the central supply.* The ring layout's centre (Cornucopia analogue) places a small number of chest
   items (initial 3, range 0 to 8) as pickable carried items, so the contest at the centre can include containers.
There is no fourth source and no crafting.

**Unclaimed chests.** A naturally placed chest starts unclaimed (owner-specified). The rules for opening and claiming are proposed, not owner-specified:
- **Opening.** A tribute adjacent to an unclaimed chest may `withdraw` from it; anyone may.
- **Claiming.** A tribute claims an unclaimed chest by `claim` (new action, one tick). The chest becomes owned.
  An unclaimed chest has no lock.
- **Moving.** A deployed chest is moved only if empty. The rule for unclaimed chests (a **full unclaimed chest must
  be emptied before it can be moved**) is owner-specified; extending it to owned chests, to close a claim-then-carry
  loophole, is proposed, not owner-specified, and `recover` below depends on it. Moving a chest means picking it up as a chest item (it becomes carried, 1.0 weight), destroying
  nothing.

**Deployment of a carried chest.** `deploy` (new action, one tick, takes the carried chest item and places a
chest object on the current cell, owned by the deployer and empty (proposed, not owner-specified).
A carried chest item is consumed by deployment (limited resource): the chest object persists, but the player no
longer has a chest item. A chest can only be deployed on walkable land, not in water, not on a cell that already
has an object.

**Capacity (proposed).** Deployed chest capacity `K_c` weight units. `deposit(item_kind)` and
`withdraw(item_kind)` (new actions) each move one item per tick between an adjacent tribute and the chest.

**Access permissions (proposed, not owner-specified).** Owner: full. Allies on the owner's allowance list: deposit and withdraw, if the owner set
the permission (a flag in the chest state, changed by a new `grant(target)` action; revoked by `revoke`; section
7 links this to alliances). Others: cannot open a locked chest. A chest is locked when owned and `lock` has been
set (a cheap, default-on state on claim; initial lock strength `s_lock = 1.0`).

**Theft from a chest (proposed, not owner-specified).** `pry(chest)` (new action, multi-tick: a progress counter that decays when interrupted).
Success needs `ceil(T_pry)` consecutive adjacent ticks, `T_pry = 4 / (1 + 0.2 z_S)` ticks (initial; range 2 to 8).
While prying the tribute is visible as "busy". Success opens the chest for one withdrawal batch. The owner is
notified only through the encounter-history event if they are near; otherwise not at all (no leak, rule L1).

**Concealment (proposed, not owner-specified).** Chest visibility to others: seen within `vision_radius_chest = 3` (a smaller radius than for
tributes, since a chest is a small object) unless it is placed on a rock or in a cave cell (climate section 6),
which halves it. Concealment is therefore a location choice, not a hidden-state trick. The owner's position and
its own chest are in the owner's own memory only.

**Destruction (proposed, not owner-specified).** Durability 3 hit points. Attack on a chest (using `attack` with a chest as the target, a new
target kind) costs the attacker one tick per hit, with a damage chance that depends on weapon tier. A destroyed
chest spills its contents on the ground as unowned loot. Environmental events (gamemaker, fire 6.5) may damage it.

**Recovery of a deployed chest (proposed, not owner-specified).** An owner may `recover` an owned deployed chest only if it is empty (consistent
with the full-chest rule) and only once: it becomes a carried chest item again with half its durability (initial,
**[for independent review]**) to prevent infinite carry-and-redeploy loops at no cost. Number of redeployments per
chest is capped at 2.

**Why this produces the intertemporal choice.** Food and medicine consumed now fill a bar; carried, they cost
capacity, speed and food (L effects); deposited in a chest, they are safe from carrying costs and unreachable by
pickpockets, but exposed to prying, to destruction, and to being far from the tribute when needed. The unit of
choice (eat, carry, deposit, give) is itself an observable action distribution.

### 5.5 Observation and action changes

Observation block `inventory` (8 numbers): load fraction; counts by type (4); distance and direction to nearest
known own chest (3, from own memory only); whether adjacent to any chest (1). Block `chest-visible`, the nearest
visible chest: relative position (2), owner state (unclaimed, mine, other, allied: 4 one-hot), full or empty (1).
Actions appended: `drop, give, steal, claim, deploy, deposit, withdraw, grant, revoke, pry, recover, attack_chest`.
Twelve actions is a large increase; the action head may be factored (kind, then item, then target), as the
existing MOVE and FLEE already factor direction. Milestones M4 and M5 must justify whether to split `inventory` into two
stages: (a) items, capacity, drop, give; (b) chests. Recommended: yes.

### 5.6 Tests

- Conservation: total item weight in the world (ground + inventories + chests) equals the initial total plus
  sponsor deliveries minus consumption, every tick, for 1,000 random games.
- Chest state machine: property-based test over random action sequences; invariants: a full chest is never
  moved; a deployed chest has exactly one location; recovery caps hold; no item has two owners.
- Golden: family off equals v1.
- Fixed-policy: seed-matched games with chests on/off using the frozen v1 policies (expected: nearly no effect
  because v1 policies never open a chest; the test measures the passive mechanical effect and confirms
  conservation).
- Retrained: does a learned policy use deposit and withdraw at all, and under what scarcity (a sweep of the food
  scarcity parameter)? Primary outcome: the fraction of consumption events that came from a chest (with interval)
  and the days survived.

## 6. Biomes and climate

### 6.1 Multiple spatial fields (family `climate`)

v1 has one field (height from Perlin noise), classified into terrain. v2 adds fields, each from an independent
Perlin octave set generated with the same arena seed (so the world is reproducible):

- **Elevation** (the existing height field, unchanged).
- **Temperature base** `T(x, y) = T_0 - lapse * elevation + latitude gradient + noise`, range -1 (cold) to +1
  (hot).
- **Moisture** `M(x, y)` from noise plus proximity to water (distance decay).
- **Vegetation** `V(x, y)` derived: `clip(a M + b (1 - |T|) - c slope, 0, 1)`, an output not an input.

All four fields are stored once as `float32` arrays in the arena (cheap; 120 by 120 by 4).

### 6.2 Regions

Regions are a **derived label** from the fields: caves (rock and elevation above a threshold and low light flag),
forest (V high, M medium), plains (V medium, M low-medium), arid (V low, M low, T high), cold (T low), aquatic
(water plus shoreline). A cell has one region, assigned by thresholds, so the v1 terrain classification remains
intact: terrain stays the primary type and region is an attribute that modifies rates. Region modifiers (initial,
all **[for independent review]**):

| Region | Food (hunt yield) | Water | Temperature stress | Concealment | Move |
| --- | --- | --- | --- | --- | --- |
| Forest | x1.4 | x1.0 | low | +0.3 | 0.9 |
| Plains | x1.0 | x1.0 | mild | 0 | 1.0 |
| Arid | x0.4 | x0.3 (water cells rare) | hot, rises by day | 0 | 0.9 |
| Cold | x0.6 | x1.0 | cold, rises by night | 0 | 0.9 |
| Cave | x0.2 | seep chance | none | +0.6 | 0.8 |
| Aquatic | x0.8 (fishing via hunt) | x1.0 | water-chill | n/a | per 3.3 |

### 6.3 Day-night

`day_fraction` already exists in the observation. Add a light level `l(t) = 0.5 + 0.5 cos(2 pi (t / 24 - 0.5))`,
cold stress scaled by darkness, vision radius multiplied by `0.5 + 0.5 l` (initial; range 0.3 to 1.0), and hazards
(below) active at specified phases. The v1 constant vision radius is the daylight value.

### 6.4 Temperature stress

Each tribute has a `thermal_reserve` in [0, 1], 1.0 at the start. Per tick:
`reserve -= k_stress * max(0, |T_local - T_comfort| - tolerance)` (the thresholds 0.3 reserve, 20 percent penalty and 0.01 damage below are proposals **[for independent review]**); reserve regenerates at rate `k_rest` when
within tolerance and resting, faster beside a fire (6.5). `tolerance = tol_0 * (1 + 0.20 z_B + 0.15 z_E)`.
When reserve falls below 0.3, move success and fight damage dealt fall by 20 percent (a graduated effect); at 0
the tribute takes health damage (0.01 per tick, initial). Initial `k_stress = 0.02`, `tol_0 = 0.3`.
This is the only route by which body size gets its cold advantage; there is no table lookup by attribute name.

### 6.5 Hazards and fires (no crafting)

- **Hazards.** A hazard is a gamemaker or natural event that damages cells for a time: `flood` (water raises over
  low cells), `wildfire` (spreads through high-vegetation cells), `cold snap`, `heat wave` (global
  temperature shifts). The circle in v1 is a separate, existing hazard and is unchanged.
- **Fire as a standalone action.** `light_fire` (new): costs a resource, paid from the **world and the body, never from the
  inventory**: the tribute must stand on a cell with vegetation V above a threshold (initial 0.3), the action
  lowers that cell's V by 0.2 (the fuel, a property of the cell, never an item), and it costs 0.01 of the
  tribute's hunger bar. Fuel is never an inventory item and never carried, so no hidden crafting step exists (there
  is no `gather` action in this version). It creates a fire object on the tribute's cell lasting
  `T_fire = 12` ticks (initial; range 4 to 48), with warmth radius 2, light, and the ability to cook (an `eat`
  at a fire gives x1.25 food value, a **proposed multiplier [for independent review]**, so fires have a use beyond warmth). Fires are visible at 2 times vision
  radius at night (a conspicuousness trade-off). Fires can spread to cells with V above a threshold, at a small
  chance; they can burn chests. There is no recipe: the cost is paid in a plain resource and a tick.
- **Cooking** is not crafting: it is a multiplier on `eat` beside a fire, not a new item.

### 6.6 Specialisation must be learned, never instructed

No part of the climate mechanics tells an agent where to go. The rules above only change rates. To prevent
instruction: (a) no scripted brain uses regions in its decision rule, in this release; (b) region and field
values enter the observation only as the agent's local sensed values (its own cell's temperature, moisture, and
the nearest-region direction by sense, never a map); (c) the testing question "do populations specialise?" is
answered by measured occupancy of regions by attribute type after training, not by programming a preference.

### 6.7 Observation and action changes

Observation block `climate` (about 10 numbers): local temperature, moisture, vegetation, light, thermal reserve,
region one-hot (6), local fire flag, direction to nearest fire seen. Actions appended: `light_fire` (one new
kind, no parameter). No `gather` action exists.

### 6.8 Tests

Field determinism (same seed, same fields); fields in range; region partition covers every cell exactly once;
thermal reserve monotone toward equilibrium; fire lifetime and spread property tests; golden with climate off.
Fixed-policy: a v1 policy dropped into a cold world shows measurable cold deaths (the mechanical size).
Retrained: occupancy shift and survival by attribute type.

## 7. Alliances

### 7.1 Mechanism (family `alliances`)

Alliances are small groups (size 2 to 4, initial cap 3). The mechanism is a set of **primitives**, each of which
exists independently, and cooperation is what agents do with them. This keeps **enforced** cooperation (rules that
oblige) apart from **learned** cooperation (behaviour that arises):

- Alliance formation: `propose(target)` and `accept` (two new actions; a pair becomes allied when one proposes and
  the other accepts within `T_prop = 6` ticks). No forced alliances in the learned arm.
- **Sharing.** Allies may `give` and access each other's chests (grant). Enforced version (an "enforced" control
  arm): allies automatically split food above a threshold. Learned version: no automatic split.
- **Information.** Allies see each other's last known location and condition within the entity record
  (an extension of 4.4, still obeying rule L1: only what the ally sent or the alliance rule discloses, and
  disclosure is itself a rule the config states). **In the enforced arm only**, allies share their current position
  and health every tick. **In the learned arm this sharing is off**: allies see what any tribute sees, and share
  information only through an explicit action (a `send` action carrying position or health, a candidate extra
  action, Q10); otherwise enforced information would sit inside the learned arm and confound it.
- **Assistance.** Allies within 3 cells of an attacked ally may join the fight (new action `assist`, using the
  existing combat rule with the ally's threat added at 50 percent). Not automatic in the learned arm.
- **Loyalty and reputation.** `trust(i, j) in [0, 1]` stored in each agent's own record: increases when j gave or
  assisted i, falls when j stole, attacked or abandoned i. Reputation is the aggregate of observed behaviour,
  stored in each observer's records, not a global score. A public reputation channel (everyone knows) is a
  separate switch, off by default, because it changes the information structure.
- **Termination.** Any member may `leave` (action). Alliances end automatically when a member dies. An alliance
  ends at the game's endgame when fewer than 3 are alive (**a proposal, not owner-specified**; otherwise the last two allies would be forced to fight
  by the win condition; the v1 win is single survivor, so the last allied pair breaks by design, a fact the
  analyses must report).
- **Betrayal.** An allied member may `attack` or `steal` from an ally; no rule prevents it. A betrayal is an event
  recorded in both parties' encounter histories and drops trust. The alliance dissolves for the betrayer on that
  tick, and for the victim if they survive.
- **Persistent memory after termination.** The ex-ally's record keeps its relationship history and trust. The
  alliance flag is cleared, but the trust and the encounter history remain until the record expires (a function
  of intelligence, section 3.2). So grudges and gratitude persist, and are learned from experience.

### 7.2 Enforced versus learned cooperation

Three arms, always run together: **enforced** (sharing and assistance triggered by rules), **learned** (primitives
only, the agent decides), and **none** (family off). A result about cooperation is reported against all three. A
claim that "cooperation emerged" requires the learned arm to differ from the none arm and requires a check that the
learned behaviour is not the enforced rule rediscovered. The enforced arm is **not** assumed to be an upper bound:
a learned policy can cooperate more selectively than a blanket rule and do better, or worse, and which is an
empirical result.

### 7.3 Observation, action, tests

Observation block: own alliance size, ally positions (relative), ally health, trust of the nearest 3 records,
proposals pending (3 flags). Actions: `propose, accept, leave, assist` plus the inventory actions that already
exist. Tests: alliance state machine invariants (symmetry: i allied to j iff j allied to i; cap enforced; death
terminates); trust update monotonicity; no hidden information in ally broadcasts (L1 shuffle test extended);
golden with the family off. Evaluation: fixed-policy produces no alliances (v1 never proposes), so only the
retrained protocol is informative; a scripted "tit-for-tat" baseline agent is required as a reference, written as
a rule-based brain.

## 8. Sponsors and Gamemakers as institutions

### 8.1 Rule-based first

A learned designer (a policy that decides drops or interventions to maximise something) comes after the rule-based
institutions are measured. The order matters: a learned designer needs a baseline and a defined objective, and
this spec does not invent either from human preferences. **No fabricated human-preference data**: there is no
simulated audience trained to mimic human taste, and no claim in any result that an outcome is "more entertaining
to humans". Entertainment is defined operationally (8.4) as a computed quantity, and called that.

### 8.2 Sponsors (family `sponsor_rules`)

v1 sponsors are one daily roll per needy tribute. The v2 institution has:
- **Budget.** A daily budget `B_s` (initial 6 resource units per day for 24 tributes; range 0 to 20), spent on
  gifts; gifts cost units by type (medkit 2, food ration 1, water 1, chest item 2, weapon tier up 3).
- **Incentive rules.** A **rule** per experiment, selected by name: `need` (v1: highest need gets the gift),
  `favourite` (highest favour), `underdog` (lowest ranked alive), `balanced` (a mix), `lottery` (uniform among alive).
  Each has a documented formula using public quantities only (health, bars, kills, favour).
- **Announcements.** Sponsors may announce (a public message to all): "a drop at location X at tick t". Receivers
  see the announcement in an observation block (location, remaining ticks) and decide; this creates a contest.
- **Resource drops.** A drop is a pile (or a chest item) placed at a cell, visible by the announcement or by being
  seen. Drops are a sponsor-to-world action; gifts are a sponsor-to-tribute delivery (v1 behaviour). Both exist.

### 8.3 Gamemakers (family `gamemaker_rules`)

v1 has one intervention (the shrinking circle). Rule-based v2 interventions, selected by name and each a named
rule with a trigger and a budget (`interventions_per_game`, initial 4):
- `circle` (v1, unchanged; with the family on, the existing timing).
- `supply drop at the centre` (a chest item or loot pile; trigger: quiet period).
- `hazard` (flood, wildfire, cold snap; trigger: quiet period, or a fixed schedule).
- `announcement only` (a public message with no action, to separate information effects from effects of the
  event).
- `none`.
Rules use public quantities and the gamemaker's own state. A gamemaker has an **objective function** defined
operationally per section 8.4; a rule is a (trigger, action, cost) triple, not a goal.

### 8.4 Four separately configurable quantities

Entertainment, fairness, uncertainty and cost are four computed measures stored per game, each with a config
weight and a flag, never summed unless an analysis chooses to:

| Quantity | Operational definition (proposal) | Notes |
| --- | --- | --- |
| Entertainment, individual appeal | Per tribute, an index of narrative events experienced: lead changes in rank, near-deaths survived (health under 0.2 then above 0.5), kills, alliances formed and broken | Defined as events per tribute, not as human taste |
| Entertainment, aggregate | Per game: time-weighted count of eliminations, spread of eliminations over time (a flat spread scores higher), entropy of who is leading, number of lead changes | Separately configurable from individual |
| Fairness | One minus the Gini coefficient of resource received (sponsor gifts plus drops) across tributes, and the dependence of outcome on district after attribute adjustment | Computed, not enforced |
| Uncertainty | The entropy of the win-probability distribution (from a fixed reference predictor evaluated on public state) averaged over time | Higher means a less predictable winner |
| Cost | Total sponsor and gamemaker budget used | The cost of institutions |

The entertainment measures are described as "operational proxies, not validated against any human judgement". A
disclaimer line is required in any results page that shows them.

### 8.5 Ethics note for any future human study

This specification generates no human-preference data and recommends none be fabricated or inferred from model
output. A future study that asks people to rate games, or that trains a gamemaker on such ratings, is human-subjects
research: it needs ethics review at the owner's institution, informed consent, a clear statement that the content
is a fictional survival simulation with violent outcomes (content-warning the raters; a way to stop), data
minimisation, no personal data in the repository (the repo is public), and a preregistered use of the data. Raters
must not be used to optimise for harmful outcomes in a way that generalises to real settings; the project would
state the scope (a game simulation, not a model of any real institution). Not part of this release, not
authorised by this document. The owner decides if and when.

### 8.6 Observation, action, tests

Observation block `institutions`: active announcements (location relative, ticks left, type: 6), the sponsor's
public rule name (one-hot, so agents can learn it), days since last intervention. Actions: none (agents do not
act on institutions directly; they respond). Tests: budget never exceeded; rule determinism given seed; each rule
picks the expected recipient on a hand-built state; announcement visibility obeys L1 (receivers are all alive
agents, or a configured subset; nobody else); entertainment functions are pure functions of the recorded event log
(tested against hand-computed examples). Evaluation: fixed-policy under each rule gives mechanical effects on
win-rate dispersion; retrained arms ask whether policies learn to exploit a rule (for example, standing in
need).

## 9. Flagship benchmark tiers (mandate item 16)

The flagship agent is a learned policy evaluated on a ladder that separates its learned quality from mechanical
advantages. Success is not a 100 percent win rate (owner's statement), so a tier's criterion is a stated
target relative to baselines, not a ceiling. All tiers are fixed configurations with registered `env_version_id`s.

| Tier | World | What varies | What it measures |
| --- | --- | --- | --- |
| T0 (reference) | `hg-env-1.0` | Nothing | Continuity with all prior work; the existing benchmarks and chance baselines |
| T1: ordinary attributes | v2 with attributes on; copula R as 3.5; no district shifts; sponsors `need`; no chests, climate or alliances | Endowment drawn at random, flagship agent in a random slot | Learned quality under heterogeneous but balanced endowments: win rate, survival, against scripted and earlier-policy baselines with the same attribute draw |
| T2: enhanced attributes | T1, but the flagship agent's endowment is raised by a fixed amount (for example +1 z on each of the three) | A mechanical advantage granted to the agent | The size of the advantage that attributes carry, against a policy-only comparison. Reported as the difference from T1, to prevent a result from being attributed to policy that is attributable to endowment |
| T3a: sponsor advantage | T1 plus a sponsor `favourite` rule favouring the flagship | An external-help advantage by sponsor | The size of the sponsor effect |
| T3b: chest advantage (optional) | T1 plus `chests`, with one natural chest placed within a stated distance of the flagship's podium (a found chest, source 1; never a starting-inventory chest, which would be a fourth source) | A storage advantage | The size of a nearby unclaimed chest; omit if the owner prefers no chest advantage |
| T3c: biome advantage | T1 plus `climate`, flagship podium in a region whose food and thermal modifiers favour the flagship's attributes | An environmental advantage | The size of the starting-biome effect |

Tiers T2, T3a, T3b and T3c are never combined into one advantage. Each is paired with T1 as a 2 by 2: **policy
(flagship learned policy versus a scripted baseline, a frozen v1-trained policy, and an earlier checkpoint) by
advantage (absent versus present)**. The baselines receive the same advantage as the flagship in the advantaged
cell (the same +1 z, the same favourite sponsor rule, the same start region), so the effect of the policy is separated
from the effect of the advantage and an interaction can be estimated. The opponent population (23 other tributes)
is named per study (2.5). The same flagship checkpoint is evaluated on all tiers; the headline claim is stated per tier and the advantages
are reported as differences, never summed into one number. Matched seeds across tiers; a scripted baseline and a
v1-trained policy appear in every tier as references. The tiers each have a **fixed-policy** reading (does the
checkpoint beat baselines in each) and a **retrained** reading (does training in the tier change the policy).
Because each tier reduces to a configuration, adding a tier is a config file and a registered id.

## 10. Parameter register

Every proposed parameter, to be copied into an experimental parameter table for the independent review lane. All
**[for independent review]**; none is a decision.

| Family | Parameter | Initial | Range |
| --- | --- | --- | --- |
| attributes | strength damage coefficient | 0.20 | 0 to 0.4 |
| attributes | strength capacity coefficient | 0.25 | 0 to 0.5 |
| attributes | strength hunger-drain cost | 0.10 | 0 to 0.3 |
| attributes | intelligence noise coefficient | 0.25 | 0 to 0.5 |
| attributes | intelligence hunger-drain cost | 0.08 | 0 to 0.3 |
| attributes | body size damage-taken coefficient | 0.15 | 0 to 0.3 |
| attributes | body size hunger-drain cost | 0.20 | 0 to 0.4 |
| attributes | body size detection-radius coefficient | 0.15 | 0 to 0.4 |
| attributes | R(S,B) | 0.4 | 0 to 0.8 |
| attributes | strength heat-tolerance cost | 0.10 | 0 to 0.3 |
| attributes | intelligence thirst-drain cost | 0.05 | 0 to 0.2 |
| attributes | intelligence heat-tolerance cost | 0.05 | 0 to 0.2 |
| attributes | body size carrying coefficient | 0.30 | 0 to 0.5 |
| attributes | body size thirst-drain cost | 0.10 | 0 to 0.3 |
| attributes | body size damage-dealt coefficient | 0.10 | 0 to 0.3 |
| attributes | strength rock move coefficient | 0.05 | 0 to 0.15 |
| attributes | marginal truncation (z limit) | 2.5 | 2.0 to 3.0 |
| attributes | no-dominance margin (win-rate ratio) | 0.67 to 1.5 | review |
| attributes | water move: strength, body size, load, endurance coefficients | +0.10, -0.05, -0.30, +0.10 | review each |
| attributes | water base success | 0.5 | 0.3 to 0.7 |
| beliefs | sigma_0 | 0.10 | 0 to 0.30 |
| beliefs | belief time constant tau | 24 ticks | 6 to 96 |
| beliefs | noise autocorrelation rho | 0.5 | 0 to 0.9 |
| beliefs | entity-record history length K | 8 | 4 to 32 |
| beliefs | memory-length intelligence coefficient | 0.30 | 0 to 0.6 |
| beliefs | nearest records in observation (K_obs) | 3 | 1 to 6 |
| beliefs | filter health bins | 20 | 10 to 40 |
| beliefs | optimistic bleed time constant tau_b | 48 ticks | 12 to 192 |
| beliefs | noise distance factor | 0.5 | 0 to 1.0 |
| inventory | base capacity C_0 | 2.0 | 1.0 to 4.0 |
| inventory | load move penalty slope | 0.30 | 0 to 0.6 |
| inventory | drop reservation ticks | 3 | 0 to 10 |
| inventory | item weights (food, water, medkit, weapon, chest) | 0.1, 0.15, 0.2, 0.2 to 0.5, 1.0 | review |
| inventory | load hunger-drain slope | 0.10 | 0 to 0.3 |
| inventory | maximum load fraction | 1.2 | 1.0 to 1.5 |
| inventory | theft base chance and coefficients | 0.4; 0.15 strength, 0.1 stealth | review |
| chests | natural chests per arena | 6 | 0 to 20 |
| chests | central-supply chest items | 3 | 0 to 8 |
| chests | chest capacity K_c | 3.0 | 1 to 6 |
| chests | prying time T_pry | 4 ticks | 2 to 8 |
| chests | durability | 3 | 1 to 6 |
| chests | recover durability fraction | 0.5 | 0.25 to 1.0 |
| chests | lock strength s_lock | 1.0 | 0 to 3 |
| chests | chest vision radius | 3 | 1 to 6 |
| chests | concealment factor (rock, cave) | 0.5 | 0 to 1 |
| chests | pry strength coefficient | 0.2 | 0 to 0.5 |
| chests | redeployments cap | 2 | 0 to 4 |
| climate | temperature stress rate k_stress | 0.02 | 0 to 0.06 |
| climate | tolerance tol_0 | 0.3 | 0.1 to 0.6 |
| climate | night vision factor | 0.5 | 0.3 to 1.0 |
| climate | fire duration T_fire | 12 ticks | 4 to 48 |
| climate | thermal reserve low threshold; penalty; damage | 0.3; 20 percent; 0.01 per tick | review |
| climate | fire vegetation threshold; fuel use; hunger cost | 0.3; 0.2; 0.01 | review |
| climate | cooking multiplier | 1.25 | 1.0 to 1.5 |
| climate | fire night visibility factor | 2 | 1 to 3 |
| alliances | cap size | 3 | 2 to 4 |
| alliances | proposal window | 6 ticks | 2 to 24 |
| sponsors | daily budget B_s | 6 | 0 to 20 |
| sponsors | gift costs (medkit, food, water, chest, weapon tier) | 2, 1, 1, 2, 3 | review |
| gamemaker | interventions per game | 4 | 0 to 10 |
| tiers | T2 endowment raise | +1 z on each of three | 0.5 to 2 |
| performance | all-flags-off slowdown gate | 2 percent | 1 to 5 percent |

## 11. Throughput and performance risk

The simulator's throughput matters: every extension is paid for in every training game. From the existing
perception-backend study (NUMBA_FEASIBILITY.md), perception was about 40 percent of a training iteration, and a
compiled prototype saved about 15 percent of iteration time. This spec has no new measurements; the costs below
are **design estimates** to be replaced by a benchmark in milestone M0 (a `benchmark_tick.py` harness that times
a game with each flag on). Estimates are the extra time per tick relative to v1 for 24 tributes:

| Mechanic | Cost driver | Estimate | Mitigation |
| --- | --- | --- | --- |
| Attributes | A handful of multiplications per action | under 3 percent | Precompute modifier arrays at game start |
| Perception noise | One normal draw per visible pair | 3 to 8 percent | Draw per tick in one vector call |
| Entity records and rule-based belief | A (24, 23, F) array updated for visible pairs; belief computed on demand for the nearest K | 5 to 15 percent | Struct of arrays, no Python objects |
| Bayesian filter B7 | 20-bin update per pair per tick: about 24 by 23 by 20 operations | 20 to 40 percent if all pairs, 5 to 10 percent if only the nearest K | Compute only for nearest K; vectorise |
| Learned models B8/B9 | Network forward pass per entity | Dominated by the policy network; measure | Batch across tributes |
| Inventory and weights | Per-action weight update | 2 to 5 percent | Counters not lists |
| Chests | A sparse object list (at most about 30) and per-tick state machine | 3 to 8 percent | Spatial hash by cell |
| Climate fields | Computed once at generation; local lookup per perception | 3 to 6 percent per tick; generation under 10 ms | Precompute region and light per tick |
| Fires and hazards | Sparse active set | 1 to 5 percent | Active-set list |
| Alliances | Pairwise trust arrays | 3 to 8 percent | Arrays |
| Institutions | Few per day | under 2 percent | None |
| Larger observation | Larger input layer | Policy cost grows with vector length (50 to about 110 with everything on, about 2x first-layer cost) | Input masks per lesson |
| Everything on | Product, not sum, in the worst case | 50 to 100 percent | Flag-gated; a lesson turns on only what it uses |

The gate: no merged milestone slows the all-flags-off path by more than 2 percent in the benchmark (a
**[for independent review]** threshold) and the report records the measured cost per flag. An extra 2 to 3 times
cost for all-on would change the compute plan of every campaign that uses it, and the roadmap lane must use the
measured, not estimated, costs.

## 12. Implementation plan

Effort: S (about a day), M (2 to 4 days), L (about 1 to 2 weeks), XL (more than 2 weeks) of focused work. Risk
refers to throughput and to the golden gate. Dependencies are earlier milestones.

| Milestone | Content | Effort | Depends on | Throughput risk | Tests (beyond the golden gate) |
| --- | --- | --- | --- | --- | --- |
| M0 | Versioning scaffold: `ExtensionConfig`, flags, `env_version_id`, manifest fields, loader tolerance, observation and action prefix rules, per-family generators, `benchmark_tick.py` | M | none | Low | Golden unchanged with explicit all-off; round trip of historical configs; version id stability |
| M1 | Attributes (S, I, B), copula sampler, district shifts, modifiers | M | M0 | Low | Copula, modifier monotonicity, no-dominance sweep |
| M2 | Perception noise and the entity record store (4.2, 4.4) with B0 to B2 | M | M0, M1 (intelligence) | Medium | Shuffle and perturbation leak tests, record-source test, negative control |
| M3 | Remaining rule-based belief models B3 to B7 | M | M2 | Medium (B7) | Model comparison on identical games; filter calibration |
| M4 | Inventory, capacity, drop, give, steal, death drops | M | M0, M1 | Low | Conservation, state invariants |
| M5 | Chests (5.4) | L | M4 | Low to medium | Chest state machine property tests, full-chest rule, recovery caps, conservation |
| M6 | Climate fields, regions, day-night, thermal reserve | L | M0, M1 | Medium | Field determinism, region partition, thermal dynamics |
| M7 | Fires and hazards | M | M6 | Low | Fire lifetime, spread, damage to chests |
| M8 | Sponsor institution (budget, rules, announcements, drops) | M | M0; M5 for chest drops | Low | Budget, rule determinism, announcement visibility |
| M9 | Gamemaker institution (named interventions) | M | M0, M6 for hazards | Low | Trigger and cost tests |
| M10 | Alliances (primitives, trust, memory after termination, tit-for-tat baseline) | L | M2, M4 | Medium | State machine, trust update, leakage extended |
| M11 | Entertainment, fairness, uncertainty, cost measures and recorders | S | M8, M9 | Low | Hand-computed examples |
| M12 | Flagship tiers, fixed-policy and retrained-policy evaluation harness | M | M1, M8; T3b needs M5, T3c needs M6 | Low | Matched-seed pipeline, tier configuration round trip |
| M13 | Learned belief models B8, B9 | XL | M2, architecture campaign | High | Leakage test on recurrent state; held-out transition accuracy |
| M14 | Learned designer (sponsor/gamemaker policy) | XL | M8, M9, M11, an operational objective | High | After rule-based baselines; separate design |

Critical path to a first v2 study: M0, M1, then M2 (intelligence needs perception); a tier study with sponsor advantage also needs M8. M4 and M6 are independent of
each other after M0 and can run in parallel lanes.

**Which campaign depends on which milestone** (campaign letters from RESEARCH_DECISIONS.md item 4: A optimizers,
B regularization, C initialization and normalization, D learning algorithms and objectives, E curriculum-aware
optimization, F spatial, relational and temporal architectures, G representation learning and interpretability, H
adaptation and efficiency, I generative and latent-variable modelling; item 12 Experiment 7 and populations; item
14 architecture-environment interactions; item 16 flagship):

| Campaign or item | Needs | Why |
| --- | --- | --- |
| A to E (optimizer, regularization, init, algorithm, curriculum) | None; they stay on `hg-env-1.0` | Frozen benchmark means these are unaffected; a later replication in v2 needs M0 and the milestone of the chosen mechanic |
| F spatial, relational, temporal architectures | M2 (records), M3, M10 for relational; M6 for spatial fields; M13 for learned memory | Memory and relation structures need the entities and fields to exist |
| G interpretability | M1 (attributes make concept probes meaningful), M2 | Probes for "belief about opponent health" need a defined belief |
| H adaptation and efficiency | M1, M6 (transfer across attribute or biome shifts) | Adaptation needs a shift to adapt to |
| I generative and latent-variable | M2 to M3, M13 | Latent beliefs are the generative target |
| Experiment 7 and populations; item 14 interactions | M1, M2; M10 for alliance populations; M5 for storage | Population differences require heterogeneous agents |
| Item 16 flagship | M12 (tiers), M1, M8; M5 for T3b, M6 for T3c | Tier definitions |
| Item 13 institutions | M8, M9, M11 | |

Any of these may be rescheduled; M0 is the unconditional prerequisite for every v2 item and is the only milestone
with no scientific content.

**Order and risk summary.** The earliest scientifically useful release is M0 plus M1 plus M2 plus M8 plus M12 (attributes,
noisy perception and the sponsor institution, with tiers T1, T2 and T3a; T3b and T3c wait for M5 and M6), roughly 5 M: about two to three weeks of one engineer's focused time,
by the effort bands above. The whole of M0 to M12 is by the same bands about 3 to 4 months of focused work, and
M13 and M14 are post-June 14 candidates. These are effort-band sums, not a schedule; the roadmap lane owns the
schedule. **Not measured:** actual throughput cost, which is why M0 includes the benchmark.

## 13. Open design questions for the owner

1. **Scope before June 14.** Which of M1 to M12 are inside the June 14, 2027 deliverables, and which are marked
   post-June 14? This spec orders them but does not choose.
2. **Attribute set for the first release.** Strength, intelligence, body size only (this spec's proposal), or add
   endurance now because the thermal reserve (6.4) benefits from it?
3. **Intelligence cost.** Intelligence has a metabolic cost and no combat benefit in this proposal. Do you want
   intelligence to also help in some other concrete way (for example, faster learning of skills), or keep it
   perception-only?
4. **Correlation default.** R(S,B) = 0.4 with a mandatory R = 0 control, or only independent attributes for the
   first study?
5. **Belief model priority.** Which of B1 to B7 should be built first? This spec suggests B0, B1, B2, B4 in M2, then
   B5 and B7 only if an agent shows measurable benefit.
6. **Drowning and heavy loads.** Should heavy loads in deep water cost health, or only reduce move success?
7. **Item death drops.** With inventory on, killed tributes drop their goods (a new incentive to kill). Accept, or
   make death drops optional?
8. **Chest numbers.** Six natural chests and three at the centre are placeholders; is there a target for the
   share of world supply that is stored in chests?
9. **Full-chest rule scope.** The rule "a full unclaimed chest must be emptied before it can be moved" is applied
   here to owned chests too (to prevent claim-then-carry exploits). Is that intended, or should owned chests be
   movable when full?
10. **Information in alliances.** Do allies automatically share position and health, or only what they choose to
    send through an action? The first is simpler and enforced; the second is learned communication and costs a
    new action.
11. **Public reputation.** Should the public (everyone sees) reputation channel exist at all in the first
    release, or only private trust?
12. **Endgame with alliances.** The win condition is a single survivor. Keep it, or add a team win (survival of
    an alliance) as a separate config that changes the incentives?
13. **Entertainment definitions.** Are the proposed operational definitions (8.4) acceptable as computed
    proxies, with no claim about humans, or do you want a different set?
14. **Human study.** Is a human preference study ever wanted? If so, who handles ethics review and by when? This
    spec assumes no.
15. **Performance gate.** Is a 2 percent all-flags-off slowdown a fair gate, and may a compiled backend (the
    numba prototype) be a prerequisite for the heavier extensions (B7, climate)?
16. **Versioning identifier.** Accept `hg-env-1.0` for the frozen benchmark and hash-derived `hg-env-2.<n>` ids for
    bundles?
17. **Flagship tier increments.** T2 raises the flagship's endowment by +1 z on the three attributes; T3a uses a
    `favourite` sponsor, T3b an optional found chest near the flagship's podium, T3c a favourable biome. Are those the
    intended advantages, and at what sizes?
18. **Retrained-policy compute.** Retrained-policy evaluation costs a full training run per arm per seed; which
    campaigns' compute budget carries it?
19. **Sleep state.** v2 defines none, so theft has no "target asleep" term. Add a sleep mechanic as a separate
    proposal, or leave it out?
20. **Empty carried chests.** Carried chests are always empty in this proposal (this resolves the full-chest
    contradiction). Is an empty container still worth sponsoring or placing at the centre, or should a carried
    chest be loadable (which needs a new load action and a rule for deploying a full one)?
