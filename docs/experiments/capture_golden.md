# `capture_golden.py`

**Source:** [experiments/capture_golden.py](../../experiments/capture_golden.py)
**Depends on:** `argparse`, `contextlib`, `hashlib`, `json`, `math`, `os`, `platform`, `subprocess`, `sys`, `tempfile`, `time`, `pathlib` (standard library); `numpy`; [../game.md](../game.md) (`Game`, its `decision_hooks` and `tick_hooks`), [../arena.md](../arena.md) (the terrain and the four navigation fields), [../brain/init.md](../brain/init.md) (`create_brain`), [../brain/neural.md](../brain/neural.md) (`NeuralBrain`, `MENU_SIZE`), [../config.md](../config.md) (`SimulationConfig`, `NeuralConfig`, `ArenaShape`), [../perception.md](../perception.md) (`VECTOR_SIZE`), [../training/common.md](../training/common.md) (`CurriculumConfig.lessons`, `stage_config`, `LearnerSpec`, `build_learner`, `learner_ids`), [../training/reinforce.md](../training/reinforce.md) (`play_rl_episode`), [../training/ppo.md](../training/ppo.md) (`PPOTrainer`, `PPOConfig`), [../training/genetic.md](../training/genetic.md) (`GeneticTrainer`, `TrainingConfig`), [../training/neat.md](../training/neat.md) (`NeatTrainer`, `NeatTrainerConfig`), [../training/imitation.md](../training/imitation.md) (`ImitationTrainer`, `ImitationConfig`), [../training/runs.md](../training/runs.md) (`save_run`), [render_champions.md](render_champions.md) (`load_spec`, the champion loader `tournament_from_champions.py` reads checkpoints through)
**Used by:** `tests/test_golden.py` ([../tests/test_golden.md](../tests/test_golden.md)); the release gate of 0.12.0 onward
**Writes:** `tests/golden/baseline.json`; reads `tests/golden/champion_batch64_s21.json` and `tests/golden/champion_legal_on_s19.json`

## Purpose

Release 0.12.0 speeds the simulation up, and the promise behind every speed-up is that nothing a tribute can notice changes: the same seed gives the same arena, the same perceptions, the same decisions, the same rewards and the same victor, bit for bit. A promise like that is only worth something if a test can break it. This script captures what the untouched code produces for a fixed matrix of seeded games and a set of tiny seeded trainings, as compact fingerprints, into one JSON file; the test replays them and compares every field. A change that alters a single float anywhere in a game shows up as a different hash, with the game's configuration and seed named.

A fingerprint here is a SHA-256 digest of an array's raw bytes. Two arrays with the same digest are, for every practical purpose, the same bytes; two that differ anywhere differ in their digest. Hashing keeps the file small (149 games and twelve training records in 528 KB) where storing the arrays themselves would take hundreds of megabytes.

Release 0.12.1 widened the capture without touching any existing entry: every game and PPO record of the 0.12.0 file reappears byte for byte in the new one (checked entry by entry when the file was recaptured), with eight more lessons, the other three trainers, more worker counts and a checkpoint round trip added beside them.

## Concepts you need

**The matrix.** Nineteen configurations times a set of seeds times a set of learners, 149 games in all. The configurations: the default 24-tribute field; the combat curriculum's lessons `survive`, `hunt 1 passive`, `beat 1`, `beat 7` and `beat 23`, built with `stage_config` exactly as a trainer builds them (one learner slot plus the lesson's opponents, under the lesson's rules); the masked curriculum's `survive` lesson, which hides most of the perception and most of the menu; a 60 by 60 arena; the round arena; chaos 0 (the default field is chaos 0.5); a field of block brains running the `coward` preset; and, since 0.12.1, the lessons the first capture skipped: `survive the rules` (the game maker's circle and the sponsors on, alone), `hunt 1 aggressive` (one aggressive voter on the 60 by 60 arena), `beat 3`, `beat 11`, `generalise` (the full field under the rules; its per-game variants are chosen by `episode_config` inside a trainer and are not captured here) and the fine curriculum's `hydrate` (hunger switched off by a thousand-day hunger clock), `feed` and `recover` (the sponsors' loot on). The seeds are 16, 19, 20, 21, 22, 7 and 42. The default field gets every seed, the original lessons and the other arenas two or three, the 0.12.1 lessons two (16 and 42).

**The learners.** Each configuration is played with nobody learning (every tribute is the config's brain, the voting brain unless the config says blocks), with one neural learner in slot 0 driven by a random policy (the default 64 by 32 network drawn from seed 1234, "xavier" after its initializer), and with one learner driven by a champion from a finished experiment: `champion_batch64_s21` (experiment 5's batch-size cell, seed 21, no masks) and `champion_legal_on_s19` (the legality-mask cell, seed 19, trained with the legality mask on, so its games exercise the per-step action masks). The 0.12.1 lessons play with nobody learning and with `champion_batch64_s21` only. The two champion files are copies of those runs' `champion.json`, in the shape `ReinforceTrainer.save_policy` writes. The random policy samples at temperature 1, as training does; the champions play greedily, as validation does.

**Two plays of each learner game.** The world fingerprints come from `Game` with the research hooks attached; the learner's rewards exist only inside `play_rl_episode`, which builds its own `Game` and offers no hook. So a learner's game is played twice, once each way, with a brain factory that mirrors the episode routine's, and the script checks the learner chose the same actions in both. The two plays agreeing is itself a guard: it fails if the factory here drifts from the one in `reinforce.py`.

**Two sections.** A game nobody learns in is integer and small-float work (the terrain, the voting brain's sums) that every platform computes the same way; those rows are the `simulation` section, exact everywhere. Anything that passes through a neural network's matrix products can round differently under a different BLAS (the linear algebra library numpy calls), so the learner rows, whose every action follows a neural policy, and every trainer record live in the `network` section: exact on the machine that captured them, platform-dependent in principle. The header records that machine (platform, Python, numpy). The comparison names the section in every finding, and `HG_GOLDEN_NETWORK_TOLERANT=1` relaxes the network section's clear floats (reward sums, losses, fitness) to a relative tolerance of 1e-9 while hashes and the simulation section stay exact.

**Trainers on workers.** Every trainer collects its games in worker processes when asked. A worker must play exactly the game the main process would, so the one-epoch PPO run is captured on one, four and six workers, and the genetic trainer on one and two in both of its modes; the records must be equal apart from the worker count. The three-epoch run on four workers checks that a pool reused across epochs, by a policy that changed between batches, plays the games the policy of the moment asks for.

**One spy per trainer.** Every trainer plays its games through `run_jobs`, the function in `training/common.py` that runs a batch sequentially or on the pool. The script wraps the `run_jobs` name each trainer module imported, so every evaluation, validation and demonstration game is fingerprinted in order without copying any trainer loop. PPO keeps its 0.12.0 wrapper around `_collect` so its records stay byte-identical.

## Walkthrough

### Constants

`XAVIER_SEED` (1234) seeds the random policy. `CHAMPIONS` maps the two champion names to their files under `tests/golden/`. `LEARNERS` is the four learner options and `LESSON_LEARNERS` the two the 0.12.1 lessons use; `GREEDY` says which sample and which take the argmax. `COMBAT_LESSONS`, `FINE_LESSONS` and `MASKED_LESSONS` index the three curricula's stages by name. `SEEDS`, `MATRIX` (config name to its seeds and learners) and the settings dictionaries define the capture: `PPO_SETTINGS` (four episodes, two validation games, seed 16, no showcase recording), `GENETIC_SETTINGS` and `NEAT_SETTINGS` (eight genomes, two generations, two validation games, seed 16), `IMITATION_SETTINGS` (two teacher games, one epoch, batches of 32, two validation games, seed 16), `CHECKPOINT_SEED` (16). `NETWORK_RECORDS` names every trainer record by group and `SMOKE_RECORDS` the ones the ordinary test replays; `NETWORK_TOLERANCE` is 1e-9. `HEAD` (50) is how many of the learner's actions are kept in clear.

### `digest(*arrays)`

The SHA-256 of the arrays' raw bytes, in order, after `np.ascontiguousarray`; the dtype is whatever the array has, so a change of dtype changes the digest too.

### `arena_fingerprint(game)`

The grid size in clear and one digest each for `terrain`, `water_distance`, `water_direction`, `grass_distance` and `grass_direction`.

### `trajectory_fingerprint(episode, pid)`

From one `play_rl_episode` result and one learner id: the step count, digests of the states (the perception vectors as the learner saw them, masked inputs included), the actions and the rewards, the first 50 actions in clear, the reward sum, the digest of the lesson's menu mask and of the per-step allowed rows (each `None` when no such mask applied), and the outcome's `won`, `survival`, `kills` and `loots`.

### `load_champion(name)`, `xavier_policy()`, `learner_spec(name)`

The champion's genome and `NeuralConfig` from its file (lists back to tuples, as `SimulationConfig.from_dict` does); the random policy's genome; and the `LearnerSpec` for a learner name, `None` for nobody.

### `row_config(config_name, learner, seed)`

The `SimulationConfig` of a row. The base is the default field with the seed; when a champion plays, the base's `neural` is the champion's, so its masks and legality switch apply as they did in training. The combat and fine lessons go through `stage_config(base, stage, 1)`; the other configurations change one setting on the base. Added for simulator v2 (RQ-056): `random field` and `neat field` (every tribute that brain), `blocks survivor` and `blocks brawler` (the other presets as whole fields) and `voting endgame` (the endgame instinct on), each at seeds 16 and 21 with the field alone and the random learner.

### `matrix_rows()`, `smoke_rows()`, `row_key(config, learner, seed)`

Every `(config, learner, seed)` of the matrix in a fixed order; the ordinary test's subset (each config's first seed with nobody learning and with the random policy, or with the config's champion where the config has no random policy, plus both champions on the default field and the masked champion on the masked lesson, 40 rows); and the key a row is stored under, `config|learner|seed`.

### `play_hooked(config, spec, greedy)`

Plays one game through `Game` and returns the world record and the learner's menu choices. The brain factory is the one `play_rl_episode` uses, line for line: the learner by `build_learner` at chaos 0 (greedy) or 1 (sampling) with the lesson's masks set, every opponent by `create_brain` with the config's brain, genes and block program. A decision hook appends each tribute's id and 50-value perception vector to the tick's bytes; a tick hook digests the tick and folds that digest into a running hash. The record also holds `rng_final`, the SHA-256 of the shared generator's state after the last tick: a stray extra random draw changes it even when no outcome changes. The record holds the player count, the arena fingerprints, the perception hash, the ticks played, the winner, the elimination order as `[victim id, tick, weapon]` and the placings by player id.

### `capture_game(config_name, learner, seed)`, `capture_games(rows, log=None)`

One row's record: the hooked game, the row's identity in clear, and for a learner the trajectory fingerprint from `play_rl_episode`; raises if the two plays disagree on the learner's actions. `capture_games` does every row of a list, keyed by `row_key`, with an optional progress callback.

### `capture_ppo(workers, epochs=1)`, `ppo_captures(full=True)`

A `PPOTrainer` on the default field with `PPO_SETTINGS`, `workers` and `epochs`. The trainer's `_collect` is wrapped so every batch it collects (training, then validation, per epoch) is kept; each episode of each batch is fingerprinted with `trajectory_fingerprint`. The record also holds the last epoch's numbers (policy and value loss, entropy, training and validation return, survival, win and kill rates, as exact floats) and digests of the policy and value genomes after the last update. `ppo_captures` gives `workers_1` always; with `full`, `workers_4`, `workers_6`, `two_epochs` (one worker, two epochs, so the second batch is collected by a policy the first update changed) and `three_epochs_workers_4` (the four-worker pool reused across three epochs).

`capture_ppo(workers, epochs, plain=True)` runs the plain `ReinforceTrainer` (no PPO update) with the same settings; `network_captures` stores it as `reinforce.epochs_1`.

### `job_fingerprint(result)`, `recorded_jobs(module)`

The fingerprint of one job result, whatever shape the trainer's job function returns: an episode dictionary from `play_rl_episode` becomes one `trajectory_fingerprint` per learner; a demonstration game's `(states, labels)` pair becomes the count and two digests; a self-play evaluation game's four-tuple becomes the `(placement, kills, days)` triples and the loot counts in clear; a self-play validation game's list of triples stays in clear. `recorded_jobs` is a context manager that replaces the `run_jobs` name in a trainer module with a wrapper that plays the batch as before and appends `{"job": <function name>, "results": [...]}` to the list it yields; the original is restored on exit, whatever happens.

### `capture_genetic(opponents, workers)`

A `GeneticTrainer` with `GENETIC_SETTINGS` in the mode given: `"voting"` (each genome alone against the voting brain, scored by episode return) or `"self"` (the eight genomes padded to a 24-tribute field that plays itself, scored by placement). The record: the mode and worker count, per generation every genome's fitness and the champion's validation score and win rate, every batch played, and the digest of the champion genome.

### `capture_neat()`

A `NeatTrainer` with `NEAT_SETTINGS` on one worker. Per generation every genome's fitness, the validation numbers and the champion's hidden-node and connection counts; every batch; the champion as the SHA-256 of its sorted JSON (a NEAT genome is a dictionary of nodes and connections, not one array) with its node, connection, hidden and enabled counts in clear.

### `capture_imitation()`

An `ImitationTrainer` with `IMITATION_SETTINGS` on one worker. The demonstration count, digests of the training and validation states and labels after the shuffle and split, every batch (the two teacher games, then the two validation games), the epoch's training and validation loss and accuracy, validation survival and win rate, and digests of the student after the epoch and of the champion (the student with the best validation loss).

### `capture_checkpoint()`

Checkpoint restoration, the path `experiments/tournament_from_champions.py` relies on: a `PPOTrainer` runs one epoch, `save_run` writes it into a temporary folder (config, history, plots and `champion.json`), `load_spec` from `render_champions.py` reads the champion back, and the same seeded game is replayed greedily through `play_rl_episode` with the live champion and with the restored one. The record holds both genome digests, both action digests, the first 50 actions in clear and `match`, whether the two action sequences are equal. The folder is deleted on the way out.

### `network_captures(full=True)`

The trainer records by group, as the file stores them: `SMOKE_RECORDS` (PPO on one worker, the genetic trainer against the voting brain on one worker, imitation, the checkpoint) or with `full` every record of `NETWORK_RECORDS`.

### `assemble(games, network, header=None)`

The file's layout from captured games and trainer records: rows whose learner is `none` under `simulation`, the other rows under `network.games` beside the trainer groups, the header when given. The tests use it to lay a subset out the way the file is.

### `diff_values(path, expected, actual, out, rel_tol=0.0)`, `compare(baseline, fresh, tolerant=None)`, `round_trip(data)`

A recursive diff that appends one line per differing leaf, `path: expected X, got Y`, walking dictionaries and equal-length lists; with `rel_tol` above zero two floats within that relative distance count as equal, everything else (integers, strings, hashes) is exact. `compare` runs it over the two sections: `simulation[...]` rows always exactly, `network.<group>[...]` records with `NETWORK_TOLERANCE` when `tolerant` is true (the default reads `HG_GOLDEN_NETWORK_TOLERANT`). Rows and records only one side has are skipped, so a subset can be compared against the full file. `round_trip` is a JSON dump and load, so tuples in a fresh capture compare equal to the lists a file reads back as.

### `header(date)`, `capture(date, log=print)`, `main(argv)`

The header records the commit (`git rev-parse HEAD`, read only), the date given on the command line (no clock reads, so a test never depends on today), the Python and numpy versions and the platform, the digests of the random policy and the champion genomes, the matrix and the subset, the trainer record names by group (`network_records`, `smoke_records`) and every trainer's settings; `capture` adds the games, the trainer records and the capture time. `main` writes `--out`, or with `--check FILE` recaptures and prints every differing field, exiting 1 when there are any.

## How to use it

```bash
python experiments/capture_golden.py --out tests/golden/baseline.json --date 2026-12-07   # 79 s on the capture machine
python experiments/capture_golden.py --check tests/golden/baseline.json                   # recapture and diff
python -m pytest tests/test_golden.py -q                                                  # the subset, 39 s
HG_GOLDEN_FULL=1 python -m pytest tests/test_golden.py -q                                 # the whole matrix, 109 s
HG_GOLDEN_NETWORK_TOLERANT=1 python -m pytest tests/test_golden.py -q                     # network floats within 1e-9
```

Recapture only when a change is meant to alter outcomes (a rule change, a reward change), and say so in the changelog with the fields that moved: the baseline is the definition of "unchanged", so rewriting it to make a test pass defeats it. Adding rows or records, as 0.12.1 did, is the other legitimate recapture: diff the old file against the new one entry by entry and report that nothing existing moved.

## Gotchas

- **Two private hooks.** `capture_ppo` wraps `ReinforceTrainer._collect`; the other trainers are watched through the `run_jobs` name their modules imported. If `_collect` or `run_jobs` is renamed or its arguments change, those are the lines to fix.
- **The tolerance covers clear floats only.** Hashes are exact by nature: a BLAS that rounds one weight differently changes the genome digest and the actions that follow it, and tolerant mode still reports those. It makes a numerics-only mismatch readable (the reward sums and losses agree to nine digits while the digests differ), not invisible. `shortcut:` storing the arrays would let hashes be compared with a tolerance too; upgrade when a second capture machine exists.
- **The matrix order is the file order.** Adding a configuration to `MATRIX` changes `header.matrix` and the order rows are captured in, not any row's key or content; row keys are `config|learner|seed`.
- **The spawned workers re-import `__main__`.** Running the capture from a script without an `if __name__ == "__main__"` guard re-runs that script in every worker process (macOS starts workers by spawning). This script and the test are guarded; a one-off driver script must be too.
- **`save_run` draws plots.** The checkpoint record writes a whole run folder, PNGs and GIF included, which is why it takes about five seconds; `research/plots.py` sets the `Agg` backend, so no window opens.
- **`git rev-parse` is the only git call**, and it only reads. Outside a checkout the header says `unknown`.
- **The arrays are not stored.** A failing hash says that a field changed, not how; rerun the two games with the hooks (or `play_rl_episode`) and compare the arrays directly to see where. The first 50 actions in clear usually show the first divergence.
