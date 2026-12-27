# `config.py`

**Source:** [hunger_games/config.py](../hunger_games/config.py)
**Depends on:** the standard library only (`dataclasses.dataclass`, `dataclasses.field`, `enum.Enum`). Inside `to_dict_raw` and `to_dict` it imports `dataclasses.MISSING`, `fields` and `asdict` lazily.
**Used by:** almost everything. [arena.py](arena.md) (`ArenaShape`, `SimulationConfig`), [terrain.py](terrain.md) (`TerrainConfig`), [resources.py](resources.md) (`LayoutName`), [sponsors.py](sponsors.md), [gamemaker.py](gamemaker.md), [game.py](game.md), [runner.py](runner.md), [recorder.py](recorder.md), [init.md](init.md), [main.md](main.md), [brain/init.md](brain/init.md) and [brain/neural.md](brain/neural.md) (`NeuralConfig`), `research/experiments.py`, [training/genetic.md](training/genetic.md) (`NeuralConfig`, `SimulationConfig`), [training/reinforce.md](training/reinforce.md) (reads `config.reward`), [training/imitation.md](training/imitation.md) (reads `config.neural` and overrides `chaos` for demonstrations), `ui/app.py`, `ui/session.py`, `ui/painter.py`, the three `experiments/run_*.py` scripts, and every test file.

## Purpose

This file is the control panel. It does nothing on its own. It only declares settings, with defaults, that every other module reads. If you want the games to behave differently, change a value here (or pass a different value when you build a `SimulationConfig`) instead of editing the simulation code.

There are two enums (fixed multiple-choice settings), four small nested dataclasses (noise, terrain, neural network, reward function) and one master dataclass, `SimulationConfig`, that holds everything. The dashboard in `hunger_games/ui` edits these same objects, and the command line in [main.md](main.md) reads its defaults from them so nothing drifts.

## Concepts you need

**Dataclasses.** `@dataclass` looks at the annotated fields of a class and writes `__init__`, `__repr__` and `__eq__` for you. `SimulationConfig(width=60, seed=3)` works because the decorator generated an `__init__` with one keyword argument per field.

**Default factories.** A mutable default (a nested dataclass, a list) must not be shared between instances. `field(default_factory=NoiseConfig)` builds a fresh `NoiseConfig` for every `SimulationConfig`.

**Enums.** `ArenaShape.ROUND` is a named constant with a `.value` of `"round"`. `ArenaShape("round")` goes the other way. JSON and the command line use the string; the code uses the enum.

**Properties.** `@property` turns a method into something you read like an attribute: `config.ticks_per_game`, not `config.ticks_per_game()`. The three properties here derive numbers from fields so nobody has to repeat the arithmetic.

**Pickling.** The dashboard and the multi-core runner send configs to worker processes by pickling them. A config saved by an older version of this file may be missing fields that were added later. `to_dict_raw` guards against that.

**Measured defaults.** Some defaults were chosen by running the simulator and counting, not by taste. The comments in the source say which, and this page repeats the numbers.

## Walkthrough

### `ArenaShape`

```python
class ArenaShape(Enum):
    OPEN_FIELD = "open_field"
    ROUND = "round"
```

The outline of the arena. `OPEN_FIELD` is the square forest of the 74th games. `ROUND` carves a circle out of the grid, like the 75th games' clock arena.

### `LayoutName`

```python
class LayoutName(Enum):
    CORNUCOPIA = "cornucopia"
    RING = "ring"
```

How supplies are scattered. `CORNUCOPIA` piles everything in the centre. `RING` is the video's redesign: cheap supplies at the edge, weapons in the centre.

### `NoiseConfig`

```python
@dataclass
class NoiseConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `scale` | `40.0` | Cells per hill. Bigger means smoother, wider hills. |
| `octaves` | `5` | Layers of detail stacked together. |
| `persistence` | `0.5` | How much quieter each extra layer is. |
| `lacunarity` | `2.0` | How much finer each extra layer is. |

Read by [noise.md](noise.md) through [arena.md](arena.md).

### `TerrainConfig`

```python
@dataclass
class TerrainConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `water_threshold` | `0.25` | Heights below this are water. |
| `sand_size` | `0.10` | Height band above the water that is sand. |
| `grass_size` | `0.50` | Height band above the sand that is grass. |

Whatever height is left at the top becomes rock, so rock needs no setting. Thresholds are relative: shrink `sand_size` and grass starts lower. Read by [terrain.md](terrain.md).

### `NeuralConfig`

```python
@dataclass
class NeuralConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `hidden_layers` | `(64, 32)` | Width of each hidden layer in order. `(64, 32)` is two layers; `(16,)` is one. |
| `activation` | `"tanh"` | Squashing function: `tanh`, `relu`, `leaky_relu`, `sigmoid` or `selu`. |
| `initializer` | `"xavier_uniform"` | How starting weights are drawn (see [brain/initializers.md](brain/initializers.md)). |
| `init_scale` | `0.05` | Constant or spread for the constant, uniform and normal initializers. |
| `sparsity` | `0.1` | Fraction of non-zero weights for the sparse initializer. |
| `input_mask` | `None` | Indices of the 50-value perception the brain may see; the rest read as their neutral "nothing there" value (`MASK_NEUTRAL` in `brain/neural.py`) before the network. `None` means all. Set per lesson by the masked lesson curriculum. |
| `action_mask` | `None` | Menu indices the brain may choose; the rest can neither be picked nor learned about. `None` means all. |
| `legal_mask` | `False` | Forbid menu items the world cannot carry out this tick, combined with the lesson's `action_mask` by logical AND. |

Why `hidden_layers` is `(64, 32)`: measured with imitation pretraining ([training/imitation.md](training/imitation.md)), a `(64, 32)` network copies the voting brain 80 percent of the time, where a single 16-neuron layer manages 64 percent. The cost is size: 5872 parameters instead of 1088, which makes the genetic algorithm's search space bigger and champion files larger. With 50 inputs and 16 outputs the parameter count is the sum over layers of `n_in * n_out + n_out`.

Why `legal_mask` is `False`: six actions can be picked with no effect this tick (drink with no water in reach, eat with no food, heal with no medkit, pick up with nothing here, attack or flee with nobody in sight). Turning `legal_mask` on forbids those six whenever they would be no-ops, on top of whatever `action_mask` already hides, so a network cannot waste a tick choosing an action the world would ignore. Off is the default because every experiment before version 0.9.0 measured behaviour without it; a wasted tick was the only penalty for picking an illegal action.

Read by [brain/neural.md](brain/neural.md).

### `RewardConfig`

```python
@dataclass
class RewardConfig:
```

The per-tick score a reinforcement-learning tribute receives. Only `training/reinforce.py` reads it. The genetic algorithm ignores it and scores whole games by placing; the imitation trainer ignores it and copies a teacher.

| Field | Default | Meaning |
| --- | --- | --- |
| `survive_tick` | `0.01` | Reward for every tick survived. |
| `win` | `5.0` | Bonus for winning the games. |
| `death` | `-3.0` | Penalty for dying. |
| `kill` | `1.0` | Bonus per elimination. |
| `damage_taken` | `-2.0` | Penalty per point of health lost. A full bar lost costs this much. |
| `need_gain` | `0.5` | Bonus per point of thirst or hunger restored while that bar was below half. |
| `approach` | `0.0` | Bonus per cell moved closer to water while thirsty (below half), or to grass while hungry with no food. A dense "shaping" reward, off by default. |
| `placement` | `2.0` | End-of-game bonus scaled by placing: this much for first, nothing for last. |
| `discount` | `0.98` | How much a reward one tick later is worth compared to now. |
| `survive_decay` | `0.0` | Exponent on the alive fraction that scales `survive_tick`. |
| `kill_endgame` | `0.0` | Extra bonus per kill, scaled by the dead fraction. |
| `potential_thirst` | `0.0` | Weight on the thirst bar in the shaping potential `phi`. |
| `potential_hunger` | `0.0` | Weight on the hunger bar in `phi`. |
| `potential_health` | `0.0` | Weight on the health bar in `phi`. |
| `potential_weapon` | `0.0` | Weight on carrying a weapon in `phi`. |
| `potential_hazard` | `0.0` | Weight subtracted from `phi` while the tribute stands in the shrinking circle's danger zone. |
| `potential_water_when_thirsty` | `0.0` | Weight on distance-to-water in `phi`, counted only while thirst is below half and unmet. |
| `potential_grass_when_hungry` | `0.0` | Weight on distance-to-grass in `phi`, counted only while hunger is below half and unmet. |

Design reasoning: the small `survive_tick` gives a constant pull toward staying alive, the large `win` and `death` values anchor the ends, and `need_gain` only pays out below half a bar so drinking when already full is not rewarded.

Why `approach` is `0.0`: a fresh network dies of thirst before it ever drinks, so it never sees the `need_gain` reward, and a shaping term that pays for walking toward water was one way to fix that. The preferred way is to pretrain the network by imitation ([training/imitation.md](training/imitation.md)) and warm-start the trainer from it. That gives the network the whole of the voting brain's instincts, not just "walk to water", and leaves the reward describing what we actually want. Set `approach` above zero only to compare the two approaches. The bookkeeping in `play_rl_episode` runs either way; at `0.0` it adds nothing.

The eight fields below `discount` come from the reward-engineering brief that also shapes [experiments/analyze_behaviour.md](experiments/analyze_behaviour.md) and are all off by default, each isolating one idea from that brief.

`survive_decay` reshapes the survival tick, `survive_tick * alive_fraction ** survive_decay`, so a game with everyone still alive pays the full tick and a game down to a final pair pays less as the exponent rises. At `0.0` the fraction is raised to the zeroth power and always equals 1, so nothing changes; the reward stays the constant pull it always was. The brief's worry is that a flat `survive_tick` pays a tribute for stalling out a long endgame instead of finishing it, and this exponent lets that payment shrink as the field thins without touching the tick's value at the start of the game.

`kill_endgame` adds `kill_endgame * dead_fraction` on top of the flat `kill` bonus for every elimination. `dead_fraction` is 0 for the first kill of a full field and approaches 1 as only a few tributes remain, so the bonus grows exactly as fights become rarer and more decisive. At `0.0` a kill in the final pair is worth the same as the game's first kill.

`potential_thirst`, `potential_hunger`, `potential_health` and `potential_weapon` are the weights of a potential function `phi(state) = potential_thirst * thirst + potential_hunger * hunger + potential_health * health + potential_weapon * has_weapon`, zero for a dead tribute. Every tick adds `discount * phi(after) - phi(before)` to the reward, the potential-based shaping construction from Ng, Harada and Russell (1999). Written out over a whole episode, consecutive `phi` terms cancel (telescope) except the very first and the very last, so the total shaping reward an episode collects depends only on where the tribute started and ended, never on the path between: a network cannot pick up shaping reward by pacing back and forth near water without actually improving its bars. That is what "cannot be farmed" means, and it is the guarantee `need_gain` and `approach` do not have, because both pay per tick for progress a policy could otherwise repeat by degrading and re-improving a bar. With every weight at `0.0`, `phi` is `0.0` everywhere and the term adds nothing.

`potential_hazard`, `potential_water_when_thirsty` and `potential_grass_when_hungry` extend the same `phi` with terms that only apply in context, the brief's harder cases. `potential_hazard` is subtracted from `phi` while the tribute is standing inside the game makers' shrinking safe-circle danger zone, and is absent otherwise, so it shapes toward leaving the zone rather than rewarding distance from a hazard that is not currently a threat. `potential_water_when_thirsty` adds `potential_water_when_thirsty * (1 - scaled distance to the nearest water)` to `phi`, but only while thirst is below half and unmet, so a tribute that is not thirsty gets no credit for standing near a lake. `potential_grass_when_hungry` does the same for hunger and the nearest grass tile. Gating on "the need is real" keeps these potentials from paying for a location a tribute has no reason to seek, which is what "contextual" means for this pair.

### `SimulationConfig`

```python
@dataclass
class SimulationConfig:
```

The master object handed to `Game`, `Runner`, `Renderer` and the dashboard. Every field with its default:

| Field | Default | Meaning |
| --- | --- | --- |
| `width` | `120` | Arena width in cells. |
| `height` | `120` | Arena height in cells. |
| `shape` | `ArenaShape.OPEN_FIELD` | Arena outline. |
| `layout` | `LayoutName.RING` | Supply layout. |
| `allow_water_podiums` | `True` | Whether podiums may stand in water. |
| `num_players` | `24` | Tributes entering the arena (two per district). |
| `brain_name` | `"voting"` | Default brain: `"voting"`, `"random"`, `"neural"`, `"neat"` or `"blocks"`. |
| `start_thirst_min` | `1.0` | Starting thirst is drawn between this and 1.0. |
| `start_hunger_min` | `1.0` | Same for hunger. |
| `start_health_min` | `1.0` | Same for health. |
| `career_districts` | `(1, 2, 4)` | Districts whose tributes attract sponsors. |
| `chaos` | `0.5` | Randomness dial, 0.0 deterministic to 1.0 chaotic. |
| `seed` | `None` | Random seed. `None` picks a fresh one each game. |
| `ticks_per_day` | `24` | Simulation steps per in-game day. |
| `max_days` | `24` | Strict cutoff. Longer games end in a draw. |
| `vision_radius` | `8` | Cells a player can see other players and supplies. |
| `landmark_radius` | `30` | Cells a player can spot a lake or a meadow. |
| `thirst_days` | `3.0` | Days from a full thirst bar to death. |
| `hunger_days` | `7.0` | Days from a full hunger bar to death. |
| `sponsors_enabled` | `True` | Whether sponsors may send gifts. |
| `sponsor_gift_chance` | `0.5` | Daily chance a fully favoured tribute in need gets a gift. |
| `gamemaker_enabled` | `True` | Whether the safe circle may shrink when the games go quiet. |
| `quiet_days_before_intervention` | `1.0` | Days without an elimination before the game makers step in. |
| `intervention_days` | `6.0` | Days of shrinking for the circle to close from the edge to the centre. |
| `cannon_and_sky` | `True` | Tributes know how many remain and how strong they are. |
| `endgame_instinct` | `False` | Bold tributes head for the centre once fewer than half remain. |
| `voting_genes` | `None` | The eight voting-brain genes every voting opponent uses (`GENE_NAMES` in [brain/voting.md](brain/voting.md)); `None` means the hand-tuned defaults. The combat lessons set aggression 0 and caution 1 for opponents that never fight, then aggression 1 and caution 0. |
| `block_program` | `None` | The program every `"blocks"` tribute runs when the roster gives it none ([brain/blocks.md](brain/blocks.md)): a preset name (`"survivor"`, `"coward"`, `"brawler"`), a program dictionary saved by the dashboard's block editor, or `None` for the survivor. With `brain_name` `"blocks"` this is what a whole field of archetype opponents plays. Saved and loaded as it is (a string or a dictionary are both JSON). |
| `noise` | `NoiseConfig()` | Perlin noise settings. |
| `terrain` | `TerrainConfig()` | Terrain thresholds. |
| `neural` | `NeuralConfig()` | Neural brain architecture. |
| `reward` | `RewardConfig()` | Reinforcement-learning reward function. |

Why `gamemaker_enabled` is `True`: measured over 20 seeded games, a strict day cutoff with neither the circle nor the endgame instinct ends no game with a victor. The circle is slow (`intervention_days` of 6) and rarely kills, so it is on by default. See [gamemaker.md](gamemaker.md) for the full trade-off.

The field `extensions: ExtensionConfig` (last in the class) holds the simulator v2 feature flags. Every flag is off by default and nothing reads them yet. `__setstate__` gives a config pickled before the field existed the all-off value.

### `SimulationConfig.ticks_per_game`

```python
@property
def ticks_per_game(self) -> int
```

`max_days * ticks_per_day`. With defaults that is 576 ticks. `Game.is_over` compares the clock against this.

### `SimulationConfig.thirst_per_tick`

```python
@property
def thirst_per_tick(self) -> float
```

`1.0 / (thirst_days * ticks_per_day)`. With defaults, 1/72 of the bar per tick, so a full bar lasts exactly three days. This is the number behind the "dies of thirst on day three" problem that imitation pretraining exists to solve.

### `SimulationConfig.hunger_per_tick`

```python
@property
def hunger_per_tick(self) -> float
```

`1.0 / (hunger_days * ticks_per_day)`. With defaults, 1/168 per tick.

### `SimulationConfig.to_dict_raw`

```python
def to_dict_raw(self) -> dict
```

A shallow dictionary with one entry per field, values untouched (enums stay enums, nested configs stay objects). It is the "copy with changes" helper:

```python
from hunger_games.config import SimulationConfig

base = SimulationConfig(seed=7)
faster = SimulationConfig(**{**base.to_dict_raw(), "max_days": 10})
```

Every trainer uses it this way to give each game its own seed, and the imitation trainer also overrides `chaos` for the teacher's demonstration games.

It tolerates old pickles. For each declared field it checks `hasattr(self, name)`. If an older config lacks the field, it falls back to the field's default, or calls the default factory. This is why a dashboard launched before a field was added no longer crashes its worker processes.

### `SimulationConfig.to_dict`

```python
def to_dict(self) -> dict
```

A deep, JSON-friendly dictionary. `dataclasses.asdict` recurses into the nested configs, then `shape` and `layout` are replaced by their string values. Tuples (`hidden_layers`, `career_districts`) are left as tuples; `json.dumps` writes them as lists. The `extensions` key (the simulator v2 flags, see [extensions.md](extensions.md)) is removed while every flag is off, so a version 1 configuration serialises exactly as it did before the field existed.

### `SimulationConfig.from_dict`

```python
@classmethod
def from_dict(cls, data: dict) -> "SimulationConfig"
```

The inverse of `to_dict`. Copies the input, turns the two strings back into enums (defaulting to the class defaults if missing), rebuilds `NoiseConfig`, `TerrainConfig`, `NeuralConfig` and `RewardConfig` from their sub-dictionaries (an empty dictionary gives defaults), and converts `hidden_layers` and `career_districts` back from lists to tuples. The `extensions` dictionary goes through `ExtensionConfig.from_dict`; a missing key gives all flags off, so every older config file loads as version 1, and a flag set without its prerequisite raises `ValueError`.

```python
import json
from hunger_games.config import SimulationConfig

text = json.dumps(SimulationConfig(max_days=12).to_dict())
again = SimulationConfig.from_dict(json.loads(text))
assert again.max_days == 12 and again.neural.hidden_layers == (64, 32)
```

## How to use it / experiment

Build a config with keyword arguments and hand it to a game:

```python
from hunger_games.config import ArenaShape, SimulationConfig
from hunger_games.game import Game

config = SimulationConfig(shape=ArenaShape.ROUND, seed=42, endgame_instinct=True)
result = Game(config).run()
print(result.winner_name, result.days)
```

Things worth trying:

- Set `gamemaker_enabled=False` and `endgame_instinct=True` to see whether the instinct alone ends games.
- Set `cannon_and_sky=False` to hide the field from the tributes. The four field slots of the perception vector become zeros (and `my_rank` 0.5).
- Shrink `intervention_days` to make the circle bite faster, or raise `quiet_days_before_intervention` to give tributes more time.
- Change `reward` and retrain with `experiments/run_rl.py` to see what behaviour a different reward buys. Try `RewardConfig(approach=0.05)` against a warm start from imitation to see which gets a policy to water sooner.
- Compare `NeuralConfig(hidden_layers=(16,))` with the default under imitation pretraining and watch `val_accuracy` in the run folder.

Sweeps over any field, including nested ones written as `"terrain.water_threshold"`, are handled by `research/experiments.py`.

## Gotchas

- The command line in [main.md](main.md) exposes `gamemaker_enabled` as the flag pair `--gamemaker` / `--no-gamemaker`, defaulting to the config value (on). Pass `--no-gamemaker` to test a design with no intervention.
- `to_dict_raw` is shallow. The copy shares its `noise`, `terrain`, `neural` and `reward` objects with the original. Mutating `copy.neural.hidden_layers` would affect both (though tuples cannot be mutated, `activation` can be reassigned).
- `from_dict` requires every key it does not default to be present with the right name; extra keys raise `TypeError` from the generated `__init__`.
- A saved genome only fits the `hidden_layers` it was trained with. Champion files made before the default changed from `(16,)` to `(64, 32)` hold 1088 numbers and will not load into a default brain; `GeneticTrainer.load_champion` returns the matching `neural` config so you can build the right one.
- `max_days` is a strict cutoff. A game that reaches it ends in a draw, with every survivor sharing a placing.
- `seed=None` means a new random seed per `Game`. To reproduce a batch, set a seed; `Game` adds its `game_id` to it so each game in the batch still differs.
- `start_*_min` values above 1.0 are clamped by `Game._start_value` (`min(minimum, 1.0)`), so they cannot make bars start above full.
