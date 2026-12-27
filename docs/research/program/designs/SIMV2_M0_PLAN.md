# Simulator v2, milestone M0 infrastructure: plan

Status: plan written 2026-12-26 before any code, for the simulation infrastructure lane. Source documents:
[SIMULATOR_V2_SPEC.md](SIMULATOR_V2_SPEC.md) sections 2 and 11, and the owner's decisions of "2026-12-26, night" in
[RESEARCH_DECISIONS.md](../RESEARCH_DECISIONS.md): RQ-056 (extend golden coverage before any change that relies on
it merges), B-15 (2 percent all-flags-off threshold, measured with repeated benchmarks) and B-16 (the environment
version covers configuration, code, observation and action schemas, dependency versions and provenance).

Scope is only what does not depend on an unresolved parameter choice. No mechanic, no balancing value, no tier
preset and no observation or action change is built here. Every flag defaults off, and with every flag off the
simulator is the current simulator.

## Order of work

### Step 1. Golden-coverage extension (lands first)

What the existing goldens do not cover, found by reading `experiments/capture_golden.py` and
`tests/test_arena_equivalence.py`:

- brains as a whole field: only `voting` (default) and `blocks` with the `coward` preset are played. Not covered:
  `random`, `neat` (a field of fresh minimal NEAT genomes), block presets `survivor` and `brawler`, and the voting
  brain with the endgame instinct on.
- trainers: PPO, genetic (voting and self), NEAT, imitation are covered. The plain REINFORCE trainer
  (`ReinforceTrainer` without the PPO update) is not.
- the final state of `Game.rng` after a game: not recorded anywhere, so a stray extra draw at the end of a game
  that happens not to change the outcome would pass.

Changes:

1. `experiments/capture_golden.py`: every simulation record gains `rng_final` (SHA-256 of the generator's
   `bit_generator.state` JSON after the game). New matrix configs: `random field`, `neat field`, `blocks survivor`,
   `blocks brawler`, `voting endgame`, each with the field alone and, for `random field` and `neat field`, the seeded
   random learner. New network record `reinforce.epochs_1`.
2. `tests/golden/baseline.json` is recaptured from the unchanged simulator. Proof of neutrality: every field that
   existed before is identical (a script compares old and new JSON key by key; only additions and the header
   differ).
3. Mode 2 of the spec's CI check: `tests/test_golden.py` gains a test that replays the golden rows with
   `extensions` set explicitly all off (after step 2 exists), and asserts byte-identical records, `rng_final`
   included. Mode 1 is the existing replay.
4. `tests/test_arena_equivalence.py` stores no rng state; the three stored games gain a final-state check computed
   from the live code compared with the same game played twice, plus the same check with explicit all-off
   extensions. The reference JSON is not rewritten.

Proof: `HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py tests/test_arena_equivalence.py` passes on the
untouched simulator before and after step 2.

### Step 2. Versioning scaffold

New `hunger_games/extensions.py`: `ExtensionConfig` with one sub-dataclass per family (`attributes`, `beliefs` with
its three flags, `inventory`, `chests`, `climate`, `alliances`, `sponsor_rules`, `gamemaker_rules`), every flag
False, and `validate()` for the prerequisites the spec states without ambiguity (chests need inventory, alliances
need entity records and inventory, belief update needs entity records). Parameters, tiers and sub-flags that the
spec leaves open are not added.

`hunger_games/config.py`: `SimulationConfig.extensions` (default all off). `to_dict` leaves the key out while
everything is off, so a v1 config serialises byte-for-byte as before; `from_dict` supplies all-off when the key is
missing (spec V3), so every historical run folder loads.

New `hunger_games/environment.py`: `environment_record(config)` returns the components (configuration hash with
the seed excluded, simulation-code hash over the package's simulation source files, observation schema,
action schema, numpy and Python versions, git commit and dirty flag as provenance) and `environment_version_id`,
`hg-env-<label>+<12 hex>`, a hash of the components. `training/runs.py` writes the record under a new
`environment` key in `config.json` (additive; existing keys unchanged).

Proof: golden mode 2 (above); the full suite; unit tests that the id is stable across calls and changes when each
component changes, and that `to_dict` of a default config has no `extensions` key.

### Step 3. Per-family random generators

In `extensions.py`: `FamilyGenerators(seed)`, a lazy mapping from family name to
`numpy.random.default_rng(SeedSequence([seed, *name.encode()]))` (spec V2). `Game` gets one attribute
`family_rngs = FamilyGenerators(self.seed)`; nothing is created until a family asks, and nothing is asked while
flags are off. It never receives `Game.rng`.

Proof: a test that `Game.rng.bit_generator.state` is unchanged after creating and drawing from every family; that
a family's stream is independent of which other families were drawn first; and the golden `rng_final`.

### Step 4. `experiments/benchmark_tick.py`

Compares two checkouts ("trees"), for example main and this branch. At least 20 paired rounds of 2 games each: one
process per tree per round, the order alternating, both trees on the same seeds (100 to 139). The output is the
geometric mean of the per-seed ratios (tree B's seconds per tick over tree A's) and its one-sided 95 percent upper
bound, from a bootstrap over whole rounds. The gate passes if the upper bound is below 1.02; any tick-count mismatch
is a FAIL. An A/A run (the same tree twice) comes first. Each tree's commit and dirty flag are recorded, and a dirty
tree gets no verdict without `--allow-dirty`. A 210 second cooldown (`--cooldown`) and a thermal check through
`hunger_games/research/thermal.py` come before the first game. No wall-clock numbers go into tests.

Proof: it changes no simulator file; tests run it on a tiny arena. The all-flags-off overhead is measured and
reported, not asserted by a test.

## Documentation and bookkeeping

Docs pages for `extensions.py`, `environment.py`, `experiments/benchmark_tick.py`, the new test files; pages for
changed `config.py`, `game.py`, `training/runs.py`, `experiments/capture_golden.py`, `tests/test_golden.py` and
`tests/test_arena_equivalence.py`; links in `docs/README.md`; one CHANGELOG line under Unreleased, Added.

## Deferred (needs an owner decision or later milestone)

Tier presets and sub-flag parameters (spec section 9), observation and action extension (V4, V5), the
orchestrator's refusal to compare runs of different `env_version_id` (spec 2.3), putting the id into
`complete.json` and orchestrator cell provenance, flag-dependency rules that depend on unwritten sub-flags.

## Open design points (from the independent review; not changed)

- The environment version id hashes the whole configuration, which includes learner settings (network size, reward).
  For runs with lessons, `config.json` records only the final stage's configuration. A future rule that refuses to
  compare runs with different ids could therefore block valid comparisons (for example two network sizes on the same
  world). Decide what belongs in the id before building that rule.

## Performance gate: not yet passed

The 2 percent all-flags-off gate (B-15) awaits a paired re-measure on a quiet machine with
`experiments/benchmark_tick.py`: first an A/A run (the same tree twice) to show the noise is small enough, then
main against this branch.

## Performance gate result (2026-12-26)

Run on a quiet machine (one-minute load average 2.9 to 3.4, no test or training process running), with
`experiments/benchmark_tick.py`, 20 paired, interleaved rounds of 2 games per tree, seeds from 100, after a 210 s
cooldown. A/A first (main 71339ca against itself): ratio 0.9912, one-sided 95% upper bound 1.0036, PASS, 0 tick
mismatches. Main 71339ca against this branch (uncommitted, so run with `--allow-dirty`): ratio 0.9902, upper bound
1.0014, PASS, 0 tick mismatches. The A/A run shows a slot difference of about 0.9 percent with identical code, the same
size as the branch's apparent speed-up, so the result is read as "no regression detected" (upper bound below the 1.02
gate), not as a speed-up. Each benchmark measured about 27 to 28 s of game time, a small sample of the default arena.
