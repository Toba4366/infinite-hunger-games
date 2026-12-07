# `neat.py`

**Source:** [hunger_games/training/neat.py](../../hunger_games/training/neat.py)
**Depends on:** `json`, `time`, `collections.abc.Callable`, `dataclasses`, `pathlib` (standard library); `numpy`; [brain/neat.py](../brain/neat.md) (`InnovationTracker`, `NeatConfig`, `NeatGenome`, and `NeatBrain` inside `champion_brain`); [brain/neural.py](../brain/neural.md) (`MENU_SIZE`); [hunger_games/config.py](../config.md) (`SimulationConfig`); [hunger_games/perception.py](../perception.md) (`VECTOR_SIZE`); [hunger_games/recorder.py](../recorder.md) (`Recording`); [research/telemetry.py](../research/telemetry.md) (`BehaviorTelemetry`); [hunger_games/scenario.py](../scenario.md) (`Scenario`); [training/common.py](common.md) (`Curriculum`, `EventLog`, `IterationStats`, `LearnerSpec`, `champion_key`, `count_confirmations`, `episode_config`, `learner_ids`, `run_jobs`, `stage_config`, `stage_learners`, and the rest of its shared pieces); [training/reinforce.py](reinforce.md) (`play_rl_episode`); [training/retention.py](retention.md) (`retention_panel`, imported inside `step` when `retention_games > 0`)
**Used by:** [training/__init__.py](init.md) (re-exports `NeatTrainer`, `NeatTrainerConfig`); [training/runs.py](runs.md) (`save_run` reads `settings`, `config`, `history`, `history_rows()`, `learning_history`, `events`, `champion`, `save_champion`); [research/comparison.py](../research/comparison.md) (the `"neat"` method); [ui/session.py](../ui/session.md) (`Session.start_training` builds a `NeatTrainer` for the `"neat"` method; NEAT champions are given to tributes as dictionaries); [ui/app.py](../ui/app.md) (`NeatTrainerConfig` backs the NEAT controls); `tests/test_methods.py`

## Purpose

This file evolves NEAT genomes: the shape of the network as well as its weights. The genome, its mutations and its crossover are in [../brain/neat.md](../brain/neat.md). This file is the population loop around them.

The population starts as minimal genomes, inputs wired straight to the outputs. Each generation every genome plays as the learner against voting opponents and is scored by its episode return, the same score every other trainer uses. Genomes are grouped into species by structural similarity. Fitness is shared within a species, so a big species cannot crowd everyone out. Each species is given offspring in proportion to its share of the total adjusted fitness, and offspring come from crossover and mutation. Species that stop improving for too long are removed. This follows the original NEAT paper and the Monopoly video's use of it.

The trainer also reports game-level win rates. A game is won when any of the genome's copies was the victor. The champion's validation returns its score and its win rate, and the curriculum is promoted on validation wins.

**How it relates to the Monopoly video.** The video scored each NEAT genome by playing it in games against other members of the population, a tournament fitness. Here fitness is the episode return against fixed voting opponents. That makes fitness absolute rather than relative: a score of 4.0 in generation 2 means the same as 4.0 in generation 20, and the curve can be compared with the other four trainers. The genetic trainer's `opponents="self"` mode is the closest thing to the video's tournament in this project.

## Concepts you need

**Species.** A group of genomes whose compatibility distance to the species' representative is below a threshold. Species protect new structure: a genome that just grew a node is usually worse for a while, and inside its own small species it only competes with similar genomes.

**Fitness sharing.** Each genome's fitness is divided by the size of its species. A species of 20 has to be very good to earn as many offspring as a species of 2.

**Stagnation.** A species whose best fitness has not improved for a number of generations is removed, so a dead end does not hold population slots forever.

**Elitism.** The best genome of a large enough species is copied unchanged into the next generation.

**Adaptive threshold.** The compatibility threshold moves each generation: down when there are fewer species than the target, up when there are more. This keeps the species count near `target_species` without hand tuning. Since 0.10.0 it moves by a factor (0.9 down, 1.1 up) with a floor of 0.001, not by a step of 0.3 with a floor of 0.5: the distance divides structural differences by the genome size, so for an 816-connection genome it is a number near 0.1 to 0.25, and the 0.9.0 floor sat above every distance the population had. Every NEAT run of experiment 4 counted one species for 8,150 generations because of that.

**Episode return.** The learner's total reward in one game under `RewardConfig`, computed by `play_rl_episode` in [reinforce.md](reinforce.md). The same game and the same reward the RL trainers use, with the NEAT genome in the learner slots.

**Game-level win.** `play_rl_episode` returns `learner_won`, true when any learner copy won the game. Every win rate in this file is a fraction of games with that flag.

**Growing interface.** With a masked curriculum (see `CurriculumConfig.lessons(masked=True)` in [common.md](common.md)) the first lesson only shows the network a handful of perception inputs and lets it choose from a handful of actions. `growing_interface` starts every genome's structure wired only among that first lesson's active inputs and outputs, rather than the full 50-input, 16-output interface every genome would otherwise start with, however few of those the first lesson actually uses. When a later lesson unmasks more inputs or actions, every genome in the population (and the champion) gets new zero-weight connections wiring the newly active nodes in, all under the same innovation numbers, so the unlocking is structural for the whole population at once rather than something individual genomes have to discover by mutation.

**Cascade-NEAT.** A different way of growing structure at a promotion (Kohl and Miikkulainen 2009): instead of letting the population mutate its way to more structure, freeze the current champion's connections, add one new hidden node wired from every node the champion actually uses to every output it uses, and restart the whole population from that seed. The champion's existing behaviour is preserved (its old connections are frozen, not retrained), and the new node is the only thing free to adapt to the harder lesson. This is a stronger, coarser move than `growing_interface`: it always adds capacity at a promotion, whether or not the interface changed.

## Walkthrough

### `NeatTrainerConfig`

```python
@dataclass
class NeatTrainerConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `population_size` | `48` | Genomes per generation |
| `generations` | `30` | Generations `run()` plays |
| `rounds_per_generation` | `1` | Games each genome plays per generation |
| `learners_per_game` | `1` | Learner copies per game (one since 0.10.0; several slots of the same genome gave a steadier score at the price of copies fighting each other, see [reinforce.md](reinforce.md)) |
| `survival_threshold` | `0.3` | Fraction of each species allowed to reproduce |
| `stagnation` | `15` | Generations without improvement before a species is removed |
| `target_species` | `8` | The number of species aimed for; the compatibility threshold adjusts to reach it |
| `crossover_rate` | `0.75` | Chance a child comes from crossover rather than a mutated clone |
| `elite_species_size` | `5` | Champions of species at least this big are copied unchanged |
| `validation_games` | `6` | Greedy validation games on fixed seeds for the champion |
| `validation_seed` | `90000` | The first validation seed (game `i` uses `validation_seed + i` when the seeds are fixed) |
| `rotate_validation` | `True` | Every generation plays a fresh block of validation seeds through `validation_seeds` in [common.md](common.md); on since 0.11.0 because experiment 5's baseline overfitted the fixed seeds, passing windows that fresh seeds failed. `False` restores the fixed seeds of the 0.10 rules |
| `workers` | `1` | CPU cores for the episode jobs |
| `seed` | `None` | Seed for the trainer's own randomness |
| `record_showcase` | `True` | Record one game per generation for the training feed |
| `growing_interface` | `False` | Grow the interface with the curriculum: start with connections only among the first lesson's unmasked inputs and actions, and add zero-weight connections (shared innovation numbers) when a later lesson unmasks more. Needs a masked curriculum; without masks the whole interface is active from the start |
| `cascade` | `False` | Cascade-NEAT (Kohl and Miikkulainen 2009): at every promotion, freeze the champion's structure, add one hidden node wired from every active input and hidden node to every active output, and restart the population from it |
| `common_seeds` | `True` | Draw the round seeds once per generation and play every genome on the same games (common random numbers), so selection compares genomes on the same maps and opponents rather than on map luck; `False` draws a fresh seed per genome per round, as every run before 0.10.0 did |
| `retention_games` | `0` | After every promotion, replay this many greedy games on each lesson already passed and keep the panel in the record's extras (see [retention.md](retention.md)). `0` means never |
| `neat` | `NeatConfig()` | Mutation and speciation settings (see [../brain/neat.md](../brain/neat.md)) |

Design reasoning: with 48 genomes and 1 round, a generation is 48 games, each with 6 copies of one genome against 18 voting opponents. That is twelve times the games of a REINFORCE epoch, which is why NEAT is the slowest method per iteration even now that each decision is a compiled forward pass.

### `Species`

```python
@dataclass
class Species:
```

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `id` | `int` | required | Id, from the trainer's `next_species_id` counter |
| `representative` | `NeatGenome` | required | The genome new members are compared against |
| `members` | `list[NeatGenome]` | `[]` | Members this generation |
| `best_fitness` | `float` | `-inf` | Best fitness ever seen in this species |
| `stale` | `int` | `0` | Generations since the best improved |

### `_neat_job(args)`

```python
def _neat_job(args: tuple) -> dict:
```

Unpacks a job tuple for the process pool and calls `play_rl_episode(*args)`. The tuple is `(config, scenario, LearnerSpec("neat", genome_dict), learner_ids, seed, greedy, record)`.

### `NeatTrainer`

```python
class NeatTrainer:
    method = "neat"
```

Evolves NEAT genomes against voting opponents.

#### `__init__(config, neat, scenario=None, initial_genome=None, curriculum=None)`

Since 0.10.1 a curriculum passed in is told the trainer's `learners_per_game` and `validation_games` (`curriculum.config.learners`, `games_per_iteration`), which its significance test needs, and a counter of confirmation batches played starts at zero.

```python
def __init__(self, config: SimulationConfig, neat: NeatTrainerConfig, scenario: Scenario | None = None, initial_genome: dict | None = None, curriculum: Curriculum | None = None) -> None:
```

Stores the settings, seeds `self.rng` from `neat.seed`, and makes an `InnovationTracker`. Sets `self._active = self._interface(self._first_config()) if neat.growing_interface else (None, None)`: the input and output node ids the first lesson's masks allow, or `(None, None)` (everything active) when `growing_interface` is off. The population is built one of two ways:

- **`initial_genome is None`:** `population_size` minimal genomes from `NeatGenome.minimal(VECTOR_SIZE, MENU_SIZE, self.rng, neat.neat, self.tracker, *self._active)`, all sharing the tracker, so they have identical structure and innovation numbers and differ only in weights. With `growing_interface` on, the minimal genome is wired only among `self._active`'s nodes instead of every input and output.
- **`initial_genome` given (a warm start):** the dictionary is rebuilt with `from_dict`, the tracker's counters are set past the genome's highest innovation number and node id, and `tracker.reserve_interface(VECTOR_SIZE, MENU_SIZE)` reserves the whole interface's innovation block so a later unlock cannot hand those numbers to an unrelated new gene. The population is `population_size` copies. The first copy is exact; every other copy is mutated once.

Then `species = []`, `next_species_id = 0`, `compatibility_threshold = neat.neat.compatibility_threshold`, an empty `history` (and `learning_history`, which is the same list object), an `EventLog`, `generation = 0`, the stop flag, the start time, `best = None`, `best_key = None` (the champion's `(stage, validation win rate, validation score)` key), `best_species_id = None`, `_last_wins = []` (the game-level win flags of the last evaluation) and `best_mean_score = -inf`.

Only a NEAT dictionary fits `initial_genome`. The dashboard drops a neural warm start when the method is NEAT, and the method comparison only passes a champion of the same kind.

#### `settings` (property)

```python
@property
def settings(self):
```

Returns `self.neat`, for `save_run`.

#### `_learner_ids()`

```python
def _learner_ids(self) -> list[int]:
```

`learner_ids(config.num_players, stage_learners(curriculum, neat.learners_per_game))`; with the default of 1 that is `[0]`; with 6 of 24 and no stage override it would be `[0, 4, 8, 12, 16, 20]`. A hunting lesson with `Stage.learners` set uses that count instead (see [common.md](common.md)).

#### `_first_config()`

```python
def _first_config(self) -> SimulationConfig:
```

The config the population's starting interface is built from: without a curriculum, `self.config`; with one, `stage_config(self.config, curriculum.stage_spec, neat.learners_per_game)`, the first lesson's own masks and rules. Called once, in `__init__`, before any generation has run.

#### `_interface(config)` (static)

```python
@staticmethod
def _interface(config: SimulationConfig) -> tuple[tuple[int, ...] | None, tuple[int, ...] | None]:
```

The active input and output node ids a config's masks allow, as `(inputs, outputs)`. Input node ids are the perception indices directly (`config.neural.input_mask`, or `None` for every input). Output node ids follow the inputs and the bias node in NEAT's numbering, so an allowed action index `o` becomes node id `VECTOR_SIZE + 1 + o` (or `None` for every output, from `config.neural.action_mask`). `__init__` and `_apply_curriculum` both call this to compare one lesson's interface with another's.

#### `_apply_curriculum()`

```python
def _apply_curriculum(self) -> None:
```

Without a curriculum, nothing. With one, `self.config = stage_config(base, curriculum.stage_spec, neat.learners_per_game)`: the learner copies plus the lesson's opponents, with the lesson's rule overrides applied to the config the curriculum started from (`_stage_base`).

With `growing_interface` on, it then compares this lesson's `_interface(self.config)` against `self._active`. When a lesson has unmasked more inputs or actions, every genome in the population (and `self.best`, if there is one) gets `genome.unlock(*active, tracker)` called on it, adding zero-weight connections for the newly active nodes under shared innovation numbers; `self._active` is updated, and a `"growth"` event logs how many connections were added across the population. A lesson that unmasks nothing new (or a curriculum without masks) leaves the interface as it was.

#### `_cascade()`

```python
def _cascade(self) -> None:
```

Cascade-NEAT's step at a promotion. Copies `self.best`, calls `seed.add_cascade_node(self.rng, neat.neat, tracker)` to freeze the champion's existing connections and add one new hidden node wired from every active input and hidden node to every active output, then rebuilds the whole population as clones of that seed (the first copy exact, every other mutated once, so only the new node's connections can change at first). Because every genome's structure just changed, `self.species` is reset to `[]` so speciation starts fresh next generation. Logs a `"growth"` event naming how many connections are frozen versus trainable in the seed (`seed.trainable_count`). Called from `step()` right after a promotion, only when `neat.cascade` is on and `self.best is not None`.

#### `_episode_config(seed)`

`episode_config(self.config, curriculum.stage_spec, seed)`: evaluation games of a lesson with `variants` each get one randomly chosen rule set; validation keeps `self.config`.

#### `_play(jobs)`

```python
def _play(self, jobs: list[tuple]) -> list[dict]:
```

Runs episode jobs through `run_jobs` in [common.md](common.md), the persistent worker pool, when `workers > 1` and there is more than one job, else in sequence. Results come back in job order.

#### `evaluate(on_progress=None)`

```python
def evaluate(self, on_progress: Callable[[int, int], None] | None = None) -> tuple[list[dict], Recording | None]:
```

Scores every genome by its mean episode return against voting opponents. `_voting_jobs` builds one job per genome per round: with `common_seeds` (the default) the round seeds come from `_round_seeds`, drawn once for the generation and shared by every genome, else each job draws its own; every job is `greedy=True`, and `record` only for the first genome's first round when `record_showcase` is on. Then `_last_wins`, `_last_kills`, `_last_hunts` and `_last_loots` are emptied and the jobs are played. For each result: the outcomes (one per learner slot) are averaged into the owning genome's total, the telemetry summary is collected, `int(result["learner_won"])` is appended to `_last_wins`, every learner's `kills` is extended onto `_last_kills`, `int(result["learner_hunted"])` is appended to `_last_hunts`, `int(result.get("learner_looted", False))` is appended to `_last_loots`, the recording is kept as the showcase, and `on_progress(done, total)` is called. Finally `genome.fitness = total / count` for every genome. Returns `(telemetry_list, showcase)`.

`_last_wins`, `_last_hunts` and `_last_loots` each have one entry per job, so with the defaults that is 48 flags, one per game of the generation; `_last_kills` has one entry per learner slot per job (48 times `learners_per_game`). Unlike the genetic trainer's `evaluate_against_voting` (see [genetic.md](genetic.md)), these lists are actually filled here, so a NEAT curriculum stage judged on `kills`, `hunt_rate` or `loot_rate` can be earned normally.

Note `greedy=True`: NEAT genomes play with chaos 0 and take the argmax. There is no exploration noise in the episodes; the variety comes from mutation.

#### `play_confirmation(games, seed, metric="win_rate")`

Games won out of `games` fresh games, seeds `seed` onward, by the champion genome played greedily against the config's opponents, as the validation games are played. The score is on `metric`: games won, games with a kill (`hunt_rate`), games with a successful pick-up or heal (`loot_rate`), or the mean survival share (`survival`, a float), through `count_confirmations`. The curriculum's confirmation batch (`run_confirmation` in [common.md](common.md)) and the comparison's criterion call it; a window that passed the significance test must be confirmed on these games before a promotion or the criterion stands (since 0.10.1).

#### `validate(genome)`

```python
def validate(self, genome: NeatGenome) -> tuple[float, float]:
```

Mean return and game-level win rate of a genome on this generation's validation seeds, `validation_seeds(validation_seed, validation_games, self.generation, rotate_validation)` ([common.md](common.md)): a fresh block per generation by default, `validation_seed + i` with `rotate_validation=False`. Greedy, never recorded. The return is averaged over every learner slot of every game; the win rate is the mean of `learner_won` over the games. Returns `(0.0, 0.0)` when `validation_games <= 0`.

#### `speciate()`

```python
def speciate(self) -> None:
```

Assigns every genome to a species by distance to the species' representative:

1. Empty every existing species' `members` (the species objects and their representatives survive from the previous generation).
2. For each genome, walk the species in order and join the first whose representative is closer than `compatibility_threshold`. If none fits, found a new `Species` with a copy of the genome as representative, log an `"evolution"` event (`new species N founded (H hidden nodes)`), and advance `next_species_id`.
3. Drop species with no members and log how many died out.
4. Nudge the threshold toward the target: if there are fewer species than `target_species`, multiply it by `0.9` (never below `0.001`); if more, by `1.1`. A small factor matters: a large one halves the count one generation and doubles it the next and never settles.
5. Give every surviving species the member closest to its old representative as its new representative (a copy), so a species drifts with its members instead of being pinned to its founder.

With the default threshold of 3.0 and minimal genomes at distance about 0.13, the first generation is one species. The threshold then falls by a tenth per generation, passing 0.25 after about 24 generations and 0.1 after about 32, and species appear as weights and structure diverge; on a population of four families of mutated genomes it settles at exactly the target of eight (`tests/test_evolution_fixes.py`).

#### `reproduce()`

```python
def reproduce(self) -> None:
```

Builds the next population from the species:

1. **Stagnation.** For each species, if its best member's fitness beats `best_fitness`, update it and reset `stale`; otherwise add one to `stale`.
2. **Removal.** Keep species with `stale < stagnation`, or whose id is `best_species_id` (the champion's species). Log how many were removed. If nothing survives, keep the first species.
3. **Adjusted fitness.** `floor` is the lowest fitness in any species. Each member's `adjusted = (fitness - floor + 1e-3) / len(species.members)`. The shift makes every value positive so shares work with negative returns; the division is fitness sharing. Species totals are summed into `grand`.
4. **Offspring per species.** `tracker.reset_generation()`, then for each species: `share = round(population_size * total / grand)`; members sorted best first. If the species has at least `elite_species_size` members and `share > 0`, the best member is copied unchanged and `share` drops by one. Parents are the top `ceil(len(members) * survival_threshold)`, at least one. For each remaining share: with more than one parent and probability `crossover_rate`, pick two parents at random, order them fitter first, and `fitter.crossover(other, rng)`; otherwise copy a random parent. Every child is mutated. The species' representative becomes a copy of its best member.
5. **Fill or trim.** While there are fewer children than `population_size`, add a mutated copy of the best genome in the whole population. Then cut to `population_size`.

The `adjusted` attribute is set on the genome objects on the fly; it is not a field of `NeatGenome`.

#### `step(on_progress=None)`

Since 0.10.1, after the curriculum has observed the iteration, a window that passed leaves `pending_confirmation` set, and the step plays the confirmation batch through `run_confirmation` before deciding whether a promotion happened: the result goes into the row's `extra["confirmation"]` and the event log, and the retention panel and growth hooks run only when the promotion stands.

```python
def step(self, on_progress: Callable[[int, int], None] | None = None) -> IterationStats:
```

One generation, in this order:

1. Start the clocks.
2. `_apply_curriculum()`.
3. `telemetry, showcase = self.evaluate(on_progress)`.
4. The generation's champion is the fittest genome, and `val_score, val_win_rate = self.validate(champion)` scores it on the generation's validation seeds.
5. `key = champion_key(stage, val_win_rate, val_score)` ([common.md](common.md)). If there is no best yet or `key` beats `best_key`, store a copy as `self.best` with the key, and log a `"record"` event with its fitness, hidden node count and connection count. The overall champion is therefore the best genome at the highest curriculum stage reached, by validation wins, not the highest training fitness.
6. Merge the telemetry with `BehaviorTelemetry.merge`.
7. `scores` is every genome's fitness; `mean_score` their mean.
8. `speciate()`, remember `best_species_id` when this generation's champion is the overall champion (`key >= best_key`), log an `"evolution"` event (`generation G: S species, best B, mean M`), then `reproduce()`.
9. Build the `IterationStats` with `iteration=generation`, the scores, `entropy` and `mean_length` (`mean_survival_ticks`) from the merged telemetry, `win_rate` = the mean of `_last_wins` (game-level, over every evaluation game), `val_score`, `val_win_rate`, timings, the curriculum's stage and opponents (or `num_players - 1`), `extra={"species", "hidden_nodes", "connections", "trainable", "threshold"}` (`trainable` is `champion.trainable_count`, the connections Cascade-NEAT has not frozen; equal to every connection when `cascade` is off), `learner=champion.to_dict()`, the telemetry and the showcase. Append it to `history`.
10. Update `best_mean_score`. Then the curriculum: `judged_win` is `val_win_rate` when `validation_games > 0`, else `stats.win_rate`; `kills`, `hunts` and `loots` are the means of `_last_kills`, `_last_hunts` and `_last_loots` (`0.0` when a list is empty). Call `curriculum.observe(mean_score, judged_win, survival, kills, hunts, loots)` with `survival = stats.mean_length / config.ticks_per_game`. On promotion, log a `"curriculum"` event with the opponent count, appending `" (patience ran out)"` when `curriculum.last_promotion_forced` is true (see [common.md](common.md)); then, if `neat.cascade` is on and `self.best is not None`, call `_cascade()`; then, if `neat.retention_games > 0`, import `retention_panel` from [retention.md](retention.md) and store the panel in `stats.extra["retention"]`, replaying that many greedy games of the champion on every lesson before the one just entered.
11. `generation += 1` and return the stats.

The population is replaced in step 8, so `scores` and `learner` describe the population that was just scored, and the champion survives as an elite only if its species is large enough.

#### `run(on_iteration=None, on_progress=None)`

```python
def run(self, on_iteration: Callable[[IterationStats], None] | None = None, on_progress: Callable[[int, int], None] | None = None) -> list[IterationStats]:
```

Clears the stop flag, loops `step` while `generation < neat.generations` and not stopped, calling `on_iteration(stats)` after each. Returns `history`. A second `run()` continues.

#### `stop()`

```python
def stop(self) -> None:
```

Sets the flag; `run()` returns after the current generation.

#### `champion` (property)

```python
@property
def champion(self) -> dict | None:
```

The best genome so far as a `to_dict()` dictionary, or `None` before the first generation. Unlike the other trainers, the champion is a dictionary, not an array.

#### `champion_spec()` and `learner_spec()`

```python
def champion_spec(self) -> LearnerSpec:
def learner_spec(self) -> LearnerSpec:
```

Both return `LearnerSpec("neat", self.champion)`. `learner_spec` is the same as `champion_spec` here, because a population has no single "current" learner.

#### `champion_brain(chaos=0.0)`

```python
def champion_brain(self, chaos: float = 0.0):
```

A `NeatBrain` wrapping a copy of `best`, or of `population[0]` if nothing has been evaluated.

#### `save_champion(path)`

```python
def save_champion(self, path: str | Path) -> None:
```

Writes JSON in the shared champion file shape:

| Key | Value |
| --- | --- |
| `brain_name` | `"neat"` |
| `genome` | The champion dictionary (`nodes`, `connections`, `fitness`) |
| `fitness` | `best.fitness`, or `0.0` |
| `generations` | `len(history)` |
| `method` | `"neat"` |

There is no `neural` key. `GeneticTrainer.load_champion` leaves a dictionary genome as it is, and the dashboard's "Load champion into all" gives it to tributes as `brain_name="neat"`.

#### `history_rows()`

```python
def history_rows(self) -> list[dict]:
```

`[stats.to_row() for stats in self.history]`. Because `history` is the `IterationStats` list, the rows have `iteration`, `mean_score`, `best_score`, `win_rate`, `val_score`, `val_win_rate` and `extra_species`, `extra_hidden_nodes`, `extra_connections`, `extra_trainable`, `extra_threshold`. `training_run_plots` reads the first four extras for its `"neat"` branch; `extra_trainable` is new and not yet drawn by any chart, but it is in every row for a reader who wants to see how a `cascade` run's trainable connection count grows relative to its total.

## How to use it / experiment

**A minimal run.**

```python
from hunger_games.config import SimulationConfig
from hunger_games.training import NeatTrainer, NeatTrainerConfig

config = SimulationConfig(width=80, height=80, max_days=8)
trainer = NeatTrainer(config, NeatTrainerConfig(population_size=24, generations=10, seed=0))
trainer.run(on_iteration=lambda s: print(s.iteration, round(s.best_score, 2), round(s.val_win_rate, 2), s.extra["species"], s.extra["hidden_nodes"]))
trainer.save_champion("neat_champion.json")
```

**Grow faster.** `NeatTrainerConfig(neat=NeatConfig(add_node_rate=0.1, add_connection_rate=0.2))` adds structure sooner. Watch `neat_structure.png` in the run folder: hidden nodes should climb in steps as species with new nodes take over.

**Keep more species.** `target_species=12` drives the threshold lower. Fewer members per species means weaker fitness sharing per genome and more elites (species must reach `elite_species_size`).

**Grow the interface and the structure with the curriculum.**

```python
from hunger_games.training import Curriculum, CurriculumConfig, NeatTrainer, NeatTrainerConfig

lessons = CurriculumConfig.lessons(masked=True)
curriculum = Curriculum(lessons)
trainer = NeatTrainer(
    config,
    NeatTrainerConfig(generations=500, growing_interface=True, cascade=True, retention_games=10, seed=0),
    curriculum=curriculum,
)
trainer.run(on_iteration=lambda s: print(s.iteration, s.extra["hidden_nodes"], s.extra["trainable"]))
print(curriculum.failed)
```

`growing_interface=True` means every genome starts wired only to the first lesson's unmasked inputs and actions, and gains new zero-weight connections whenever a later lesson unmasks more. `cascade=True` also adds a fresh hidden node and restarts the population at every promotion, on top of whatever `growing_interface` unlocked. `retention_games=10` replays the champion on every lesson passed so far after each promotion, and `curriculum.failed` after the run lists any lesson only passed on patience.

**Warm start from a saved NEAT champion.**

```python
from hunger_games.training import GeneticTrainer
data = GeneticTrainer.load_champion("neat_champion.json")
trainer = NeatTrainer(config, NeatTrainerConfig(seed=1), initial_genome=data["genome"])
```

**With the curriculum.** `NeatTrainer(config, settings, curriculum=Curriculum(CurriculumConfig()))`. Every generation's games are sized to the stage, and `curriculum.png` shows the ladder. The champion moves up once it has won at least half of its validation games over the last five generations; there is no timeout by default.

**Watch the champion.** `trainer.champion_brain()` gives a `NeatBrain`; the dashboard's Network tab draws the champion as a graph, columns by depth.

**Use the cores.** `workers=4` parallelises the 48 games of a generation. A `__main__` guard is needed on macOS; see [genetic.md](genetic.md).

## Gotchas

- **Still slow per generation.** A default generation is 48 games. The forward pass is now compiled (about 30 microseconds per decision, see [../brain/neat.md](../brain/neat.md)), so the cost is the games themselves, not the network. Expect a generation to take many times longer than a REINFORCE epoch on the same config. Lower `population_size` or the map size for experiments.
- `validate` scores the generation's champion, while `champion` and `champion_brain` give the best genome ever. After a bad generation the two differ, and so does the win rate the curriculum sees.
- `win_rate` on the record is over every evaluation game of the population, not the champion's games. It says how often any genome's copies won. `val_win_rate` is the champion's.
- With `validation_games=2` the validation win rate per generation is 0, 0.5 or 1. The curriculum averages five generations, so one lucky pair cannot promote on its own, but the signal is coarse. Raise `validation_games` for a steadier ladder.
- Stagnation never removes the champion's species: `step()` records `best_species_id` after speciation, and `reproduce()` keeps that species alive however stale it is.
- `evaluate` plays greedily (chaos 0). A genome's fitness is deterministic for a given seed, so `rounds_per_generation=1` scores each genome on one game. Raise it, or `learners_per_game`, for a steadier score.
- The first generation is a single species with 48 members, so the elite rule fires once and 47 children are bred from the top `ceil(48 * 0.3) = 15` parents.
- `IterationStats.learner` is a dictionary. Code that expects a flat array (the dashboard's gene history reads the connection weights out of it) must check the type.
- `history` and `learning_history` are the same list, so `save_run` writes the same rows to `history.json` and `learning.json`.
- `save_run(trainer, "neat", ...)` is the only method name whose x axis is `iteration` in `training_run_plots`; pass another name and the plots raise `KeyError`.
- Champion files have no `neural` key. Code that reads `data["neural"]` without a `.get` fails on a NEAT champion.
- `workers > 1` pickles a `LearnerSpec` holding the genome dictionary for every job, once per genome per round. Large genomes make that noticeable. Each worker also recompiles the genome's evaluation plan, because the plan is a cache that is not part of `to_dict()`.
- `initial_genome` must be a dictionary from `to_dict()`. A flat array raises inside `from_dict`.
- `growing_interface` needs a masked curriculum to do anything useful; without `neural.input_mask` or `neural.action_mask` set anywhere, `_interface` always returns `(None, None)`, `self._active` never changes, and every genome starts fully wired regardless of the flag.
- `cascade` resets `self.species = []` at every promotion, so speciation and stagnation tracking start over each time; a species that had been stable for many generations before a promotion leaves no trace after one.
- `cascade` and `growing_interface` can both fire at the same promotion: the interface unlock happens in `_apply_curriculum` (called before `evaluate`), the cascade node in `step`'s curriculum block (called after). A promotion with both flags set can therefore add an unlocking round of zero-weight connections and a cascade node in the same generation.
- `retention_games > 0` multiplies the cost of a promotion by `retention_games * (lessons already passed)` extra greedy episodes; it is `0` by default for that reason, and it stacks with the cost of a `cascade` restart.
