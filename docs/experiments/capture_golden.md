# `capture_golden.py`

**Source:** [experiments/capture_golden.py](../../experiments/capture_golden.py)
**Depends on:** `argparse`, `hashlib`, `json`, `platform`, `subprocess`, `sys`, `time`, `pathlib` (standard library); `numpy`; [../game.md](../game.md) (`Game`, its `decision_hooks` and `tick_hooks`), [../arena.md](../arena.md) (the terrain and the four navigation fields), [../brain/init.md](../brain/init.md) (`create_brain`), [../brain/neural.md](../brain/neural.md) (`NeuralBrain`, `MENU_SIZE`), [../config.md](../config.md) (`SimulationConfig`, `NeuralConfig`, `ArenaShape`), [../perception.md](../perception.md) (`VECTOR_SIZE`), [../training/common.md](../training/common.md) (`CurriculumConfig.lessons`, `stage_config`, `LearnerSpec`, `build_learner`, `learner_ids`), [../training/reinforce.md](../training/reinforce.md) (`play_rl_episode`), [../training/ppo.md](../training/ppo.md) (`PPOTrainer`, `PPOConfig`)
**Used by:** `tests/test_golden.py` ([../tests/test_golden.md](../tests/test_golden.md)); the release gate of 0.12.0 onward
**Writes:** `tests/golden/baseline.json`; reads `tests/golden/champion_batch64_s21.json` and `tests/golden/champion_legal_on_s19.json`

## Purpose

Release 0.12.0 speeds the simulation up, and the promise behind every speed-up is that nothing a tribute can notice changes: the same seed gives the same arena, the same perceptions, the same decisions, the same rewards and the same victor, bit for bit. A promise like that is only worth something if a test can break it. This script captures what the untouched code produces for a fixed matrix of seeded games, as compact fingerprints, into one JSON file; the test replays the games and compares every field. A change that alters a single float anywhere in a game shows up as a different hash, with the game's configuration and seed named.

A fingerprint here is a SHA-256 digest of an array's raw bytes. Two arrays with the same digest are, for every practical purpose, the same bytes; two that differ anywhere differ in their digest. Hashing keeps the file small (117 games and three training runs in 293 KB) where storing the arrays themselves would take hundreds of megabytes.

## Concepts you need

**The matrix.** Eleven configurations times a set of seeds times a set of learners, 117 games in all. The configurations: the default 24-tribute field; the combat curriculum's lessons `survive`, `hunt 1 passive`, `beat 1`, `beat 7` and `beat 23`, built with `stage_config` exactly as a trainer builds them (one learner slot plus the lesson's opponents, under the lesson's rules); the masked curriculum's `survive` lesson, which hides most of the perception and most of the menu; a 60 by 60 arena; the round arena; chaos 0 (the default field is chaos 0.5); and a field of block brains running the `coward` preset. The seeds are 16, 19, 20, 21, 22, 7 and 42. The default field gets every seed, the lessons and the other arenas two or three, so the whole capture stays near a hundred games.

**The learners.** Each configuration is played with nobody learning (every tribute is the config's brain, the voting brain unless the config says blocks), with one neural learner in slot 0 driven by a random policy (the default 64 by 32 network drawn from seed 1234, "xavier" after its initializer), and with one learner driven by a champion from a finished experiment: `champion_batch64_s21` (experiment 5's batch-size cell, seed 21, no masks) and `champion_legal_on_s19` (the legality-mask cell, seed 19, trained with the legality mask on, so its games exercise the per-step action masks). The two champion files are copies of those runs' `champion.json`, in the shape `ReinforceTrainer.save_policy` writes. The random policy samples at temperature 1, as training does; the champions play greedily, as validation does.

**Two plays of each learner game.** The world fingerprints come from `Game` with the research hooks attached; the learner's rewards exist only inside `play_rl_episode`, which builds its own `Game` and offers no hook. So a learner's game is played twice, once each way, with a brain factory that mirrors the episode routine's, and the script checks the learner chose the same actions in both. The two plays agreeing is itself a guard: it fails if the factory here drifts from the one in `reinforce.py`.

**PPO on workers.** The trainer collects episodes in worker processes when asked. A worker must play exactly the game the main process would, so the one-epoch run is captured on one worker and on four, and the two records must be equal apart from the worker count.

## Walkthrough

### Constants

`XAVIER_SEED` (1234) seeds the random policy. `CHAMPIONS` maps the two champion names to their files under `tests/golden/`. `LEARNERS` is the four learner options; `GREEDY` says which sample and which take the argmax. `COMBAT_LESSONS` and `MASKED_LESSONS` index the two curricula's stages by name. `SEEDS`, `MATRIX` (config name to its seeds and learners) and `PPO_SETTINGS` (four episodes, two validation games, seed 16, no showcase recording) define the capture. `HEAD` (50) is how many of the learner's actions are kept in clear.

### `digest(*arrays)`

The SHA-256 of the arrays' raw bytes, in order, after `np.ascontiguousarray`; the dtype is whatever the array has, so a change of dtype changes the digest too.

### `arena_fingerprint(game)`

The grid size in clear and one digest each for `terrain`, `water_distance`, `water_direction`, `grass_distance` and `grass_direction`.

### `trajectory_fingerprint(episode, pid)`

From one `play_rl_episode` result and one learner id: the step count, digests of the states (the perception vectors as the learner saw them, masked inputs included), the actions and the rewards, the first 50 actions in clear, the reward sum, the digest of the lesson's menu mask and of the per-step allowed rows (each `None` when no such mask applied), and the outcome's `won`, `survival`, `kills` and `loots`.

### `load_champion(name)`, `xavier_policy()`, `learner_spec(name)`

The champion's genome and `NeuralConfig` from its file (lists back to tuples, as `SimulationConfig.from_dict` does); the random policy's genome; and the `LearnerSpec` for a learner name, `None` for nobody.

### `row_config(config_name, learner, seed)`

The `SimulationConfig` of a row. The base is the default field with the seed; when a champion plays, the base's `neural` is the champion's, so its masks and legality switch apply as they did in training. The lessons go through `stage_config(base, stage, 1)`; the other configurations change one setting on the base.

### `matrix_rows()`, `smoke_rows()`, `row_key(config, learner, seed)`

Every `(config, learner, seed)` of the matrix in a fixed order; the ordinary test's subset (each config's first seed with nobody learning and with the random policy, plus both champions on the default field and the masked champion on the masked lesson, 24 rows); and the key a row is stored under, `config|learner|seed`.

### `play_hooked(config, spec, greedy)`

Plays one game through `Game` and returns the world record and the learner's menu choices. The brain factory is the one `play_rl_episode` uses, line for line: the learner by `build_learner` at chaos 0 (greedy) or 1 (sampling) with the lesson's masks set, every opponent by `create_brain` with the config's brain, genes and block program. A decision hook appends each tribute's id and 50-value perception vector to the tick's bytes; a tick hook digests the tick and folds that digest into a running hash. The record holds the player count, the arena fingerprints, the perception hash, the ticks played, the winner, the elimination order as `[victim id, tick, weapon]` and the placings by player id.

### `capture_game(config_name, learner, seed)`

One row's record: the hooked game, the row's identity in clear, and for a learner the trajectory fingerprint from `play_rl_episode`. Raises if the two plays disagree on the learner's actions.

### `capture_games(rows, log=None)`

Every row of a list, keyed by `row_key`, with an optional progress callback.

### `capture_ppo(workers, epochs=1)`

A `PPOTrainer` on the default field with `PPO_SETTINGS`, `workers` and `epochs`. The trainer's `_collect` is wrapped so every batch it collects (training, then validation, per epoch) is kept; each episode of each batch is fingerprinted with `trajectory_fingerprint`. The record also holds the last epoch's numbers (policy and value loss, entropy, training and validation return, survival, win and kill rates, as exact floats) and digests of the policy and value genomes after the last update.

### `ppo_captures(full=True)`

`workers_1` always; with `full`, `workers_4` and `two_epochs` (one worker, two epochs, so the second batch is collected by a policy the first update changed).

### `diff_values(path, expected, actual, out)`, `compare(baseline, fresh)`, `round_trip(data)`

A recursive diff that appends one line per differing leaf, `path: expected X, got Y`, walking dictionaries and equal-length lists; `compare` runs it over the `games` and `ppo` sections of two captures (rows only one side has are skipped, so a subset can be compared against the full file); `round_trip` is a JSON dump and load, so tuples in a fresh capture compare equal to the lists a file reads back as.

### `header(date)`, `capture(date, log=print)`, `main(argv)`

The header records the commit (`git rev-parse HEAD`, read only), the date given on the command line (no clock reads, so a test never depends on today), the Python and numpy versions and the platform, the digests of the random policy and the champion genomes, the matrix and the subset, and the PPO settings; `capture` adds the games, the PPO records and the capture time. `main` writes `--out`, or with `--check FILE` recaptures and prints every differing field, exiting 1 when there are any.

## How to use it

```bash
python experiments/capture_golden.py --out tests/golden/baseline.json --date 2026-12-06   # 101 s on the capture machine
python experiments/capture_golden.py --check tests/golden/baseline.json                   # recapture and diff, 81 s
python -m pytest tests/test_golden.py -q                                                  # the subset, 39 s
HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q                                 # the whole matrix, about 2.5 minutes
```

Recapture only when a change is meant to alter outcomes (a rule change, a reward change), and say so in the changelog with the fields that moved: the baseline is the definition of "unchanged", so rewriting it to make a test pass defeats it.

## Gotchas

- **`capture_ppo` wraps a private method.** `_collect` is the one place every batch passes through, so wrapping it beats copying the trainer's loop; if `ReinforceTrainer._collect` is renamed or its arguments change, this is the line to fix.
- **Floats are compared exactly.** The reward sums and the PPO metrics are stored as Python's `repr`, which JSON round-trips bit for bit. A different BLAS or CPU can round a matrix product differently; the baseline was captured on one machine (the header says which), and a mismatch confined to the PPO metrics and genomes on another machine is a numerics difference, not a simulation one.
- **The spawned workers re-import `__main__`.** Running the capture from a script without an `if __name__ == "__main__"` guard re-runs that script in every worker process (macOS starts workers by spawning). This script and the test are guarded; a one-off driver script must be too.
- **`git rev-parse` is the only git call**, and it only reads. Outside a checkout the header says `unknown`.
- **The arrays are not stored.** A failing hash says that a field changed, not how; rerun the two games with the hooks (or `play_rl_episode`) and compare the arrays directly to see where. The first 50 actions in clear usually show the first divergence.
