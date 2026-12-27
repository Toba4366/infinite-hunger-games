# `reinforce.py`

**Source:** [hunger_games/training/reinforce.py](../../hunger_games/training/reinforce.py)
**Depends on:** `json`, `time`, `collections.abc.Callable`, `dataclasses`, `pathlib` (standard library); `numpy`; [brain/__init__.py](../brain/init.md) (`Brain`, `create_brain`); [brain/grow.py](../brain/grow.md) (`widen`, `widen_adam`); [brain/mlp.py](../brain/mlp.md) (`MLP`, `Adam`); [brain/neural.py](../brain/neural.md) (`MASK_NEUTRAL`, `MENU_SIZE`, `NeuralBrain`, `softmax`); [hunger_games/config.py](../config.md) (`NeuralConfig`, `SimulationConfig`, and through it `RewardConfig`); [hunger_games/game.py](../game.md) (`Game`); [hunger_games/perception.py](../perception.md) (`VECTOR_SIZE`); [hunger_games/player.py](../player.md) (`Player`); [hunger_games/recorder.py](../recorder.md) (`Recorder`, `Recording`); [hunger_games/research/telemetry.py](../research/telemetry.md) (`ACTION_NAMES`, `BehaviorTelemetry`); [hunger_games/scenario.py](../scenario.md) (`Scenario`); [training/common.py](common.md) (`Curriculum`, `EventLog`, `IterationStats`, `LearnerSpec`, `build_learner`, `champion_key`, `count_confirmations`, `episode_config`, `learner_ids`, `memory_mb`, `run_confirmation`, `run_jobs`, `stage_config`, `stage_learners`); [training/retention.py](retention.md) (`retention_panel`, imported inside `_measure_retention` so this module does not import the module that in turn imports it)
**Used by:** [training/__init__.py](init.md) (re-exports `EpochStats`, `ReinforceTrainer`, `RLConfig`); [training/ppo.py](ppo.md) (`PPOTrainer` subclasses `ReinforceTrainer`, `PPOConfig` subclasses `RLConfig`); [training/imitation.py](imitation.md) (`play_rl_episode` plays the student's greedy validation games); [training/neat.py](neat.md) (`play_rl_episode` scores every genome); [training/genetic.py](genetic.md) (`_run_episode_job` in `"voting"` mode); [training/retention.py](retention.md) (`_run_episode_job`, imported inside `retention_panel`); [research/comparison.py](../research/comparison.md) (`_run_episode_job` for the tournament, and the `"reinforce"` method); [training/runs.py](runs.md) (`save_run`); [hunger_games/ui/session.py](../ui/session.md) (`ReinforceTrainer` with `initial_genome` and `curriculum`); [hunger_games/ui/app.py](../ui/app.md) (`RLConfig`); [experiments/run_rl.py](../experiments/run_rl.md); `tests/test_methods.py`; `tests/test_research.py`; `tests/test_feed.py`; `tests/test_imitation.py`

## Purpose

This file trains the neural brain by reinforcement learning. The genetic algorithm in [genetic.md](genetic.md) scores whole games. This trainer scores every action: after each tick a learning tribute gets a reward built from the weights in `RewardConfig`, and the policy network is nudged to make well-rewarded actions more likely. A second network, the value network, predicts how much reward is still to come from a state. Subtracting that prediction (the "baseline") makes the learning signal far less noisy. This is REINFORCE with a learned baseline, the simplest actor-critic method, written in plain numpy on top of the `MLP` class.

It also holds `play_rl_episode`, the episode player every other trainer borrows. It puts any learner described by a `LearnerSpec` (neural, NEAT or voting) into the learner slots, plays a game against the config's brain, and returns the experience, the outcomes, a game-level `learner_won` flag and the telemetry. The imitation, genetic and NEAT trainers and the method comparison's tournament all score with it.

Everything a researcher asks for is logged per epoch in `EpochStats`, and the shared `IterationStats` is appended to `learning_history` with events and the curriculum. Win rates are game-level: a game is won when any learner copy was the victor. The curriculum is promoted on validation wins. The constructor accepts an `initial_genome`, so the policy can start from a network that already has instincts. The recommended flow is to pretrain by imitation ([imitation.md](imitation.md)) and then reinforce from that champion.

## Concepts you need

**Policy.** A function from state to a probability for each action. Here the state is the 50-value perception vector (`VECTOR_SIZE`), the actions are the neural brain's 16-item menu (`MENU_SIZE`), and the policy is the `MLP` inside a `NeuralBrain` followed by a softmax.

**Episode, return, discount.** One game is an episode. Each learner collects a list of rewards, one per decision. The return at step `t` is `G_t = r_t + gamma * r_{t+1} + gamma^2 * r_{t+2} + ...`, with `gamma = RewardConfig.discount = 0.98`.

**Policy gradient.** To make action `a` more likely in state `s`, increase `log p(a | s)`. REINFORCE multiplies that push by how good the outcome was. The loss for one sample is `-log p(a) * A` where `A` is the advantage.

**Baseline and advantage.** `A = G - V(s)`, the return minus what the value network predicted. Actions that did better than expected get pushed up, worse than expected pushed down.

**Entropy.** `H = -sum_a p(a) log p(a)`, in nats. A uniform policy over 16 actions has `H = ln 16 = 2.77`; a certain policy has `H = 0`. An entropy bonus keeps the policy exploring.

**Shaping.** A dense reward that pays out for progress toward a goal. `RewardConfig.approach` is one: a bonus per cell moved closer to water while thirsty. It is off by default (`0.0`).

**Potential-based shaping.** A way to add dense reward without changing which policy is optimal (Ng, Harada and Russell 1999). Pick a potential function `phi(state)`, a single number that stands for "how good is this state," and add `gamma * phi(next_state) - phi(state)` to every step's reward. Because this term telescopes and cancels out over a full episode (its sum along any path between two fixed states is always the same), it cannot change the ranking of policies, only how quickly they are found. `potential()` builds `phi` from the survival bars (thirst, hunger, health, weapon quality); `context_potential()` builds a second potential from the tactical context (nearing water while thirsty, nearing food while hungry, standing in the closing circle). Both are off by default, since every weight in `RewardConfig` that feeds them is `0.0`.

**Growing a network mid-training.** `grow_on_promotion` widens the policy's hidden layers with Net2WiderNet (see [../brain/grow.md](../brain/grow.md)) so a network with more capacity meets a harder lesson, without losing what it already learned: the widened network computes exactly the same function as before the morph, just with room to grow. `_grow_for_next_lesson` measures how much a morph actually changed the policy's behaviour with `KL(before || after)`, the Kullback-Leibler divergence between the action probabilities just before and just after widening, averaged over a panel of recent states; it should be near zero, since a correct Net2WiderNet morph is function-preserving.

**Greedy versus sampling.** During training the learner samples from the softmax at temperature 1 (`chaos=1.0`). During validation it takes the argmax (`chaos=0.0`).

**Game-level win.** Six learner copies share one game and only one tribute can be the victor. `play_rl_episode` reports `learner_won`, true when any copy won. `win_rate` and `val_win_rate` are the fraction of games with `learner_won`, so they can reach 1.0. The per-copy `won` flags are still in `outcomes`.

**Hooks.** `Game.decision_hooks` are called right after a brain decides; `Game.tick_hooks` at the end of each tick. Most of the reward is computed in a tick hook and attached to the most recent decision.

**Learner spec.** A `LearnerSpec` is a kind plus a genome. `build_learner` turns it into a brain inside the worker. See [common.md](common.md).

## Walkthrough

### `RLConfig`

```python
@dataclass
class RLConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `epochs` | `30` | Rounds of collect-then-update `run()` performs |
| `episodes_per_epoch` | `24` | Games played per epoch to collect experience; with one learner per game this is the number of learner trajectories per update, and 24 keeps the 0.9.0 default of 4 games of 6 copies |
| `learners_per_game` | `1` | Tributes per game driven by the policy (the rest use the config's brain). One since 0.10.0: six copies in one arena fought each other, inflated every win rate (a game counted as won when any copy won) and let the hunting lessons be passed by copies killing copies, so the copy count is now an experimental condition, not the definition of the problem |
| `learning_rate` | `1e-3` | Adam step size for the policy network |
| `value_learning_rate` | `3e-3` | Adam step size for the value network |
| `entropy_bonus` | `0.01` | Weight `beta` of the entropy term |
| `value_hidden` | `(32,)` | Hidden layer widths of the value network |
| `validation_games` | `6` | Games per epoch with the greedy policy on fixed seeds (six since 0.10.0: with one learner a win is rarer, and two games made the win criterion a coin flip) |
| `validation_seed` | `90000` | First validation seed (game `i` uses `validation_seed + i` when the seeds are fixed) |
| `rotate_validation` | `True` | Every epoch plays a fresh block of validation seeds through `validation_seeds` in [common.md](common.md); on since 0.11.0 because experiment 5's baseline overfitted the fixed seeds, passing windows that fresh seeds failed. `False` restores the fixed seeds of the 0.10 rules |
| `max_grad_norm` | `5.0` | Gradients with a larger combined length are scaled down |
| `workers` | `1` | CPU cores for collecting episodes |
| `seed` | `None` | The trainer's own seed |
| `record_showcase` | `True` | Whether to record the first training game of every epoch for the dashboard's training feed |
| `grow_on_promotion` | `0` | Units added to every hidden layer of the policy each time the curriculum promotes it (Net2WiderNet, see [../brain/grow.md](../brain/grow.md)): the network keeps computing the same function and gains capacity for the harder lesson. `0` means never |
| `grow_patience` | `0` | Widen by `grow_on_promotion` units when validation has not improved for this many iterations. `0` means never. This is the growing-network brief's other trigger: capacity is added when learning has stalled, not only when the lesson changes |
| `retention_games` | `0` | After every promotion, replay this many games with the sampled policy, as the promotion was judged, on each lesson already passed and keep the win rate, survival share and kills per copy in the record's extras (see [retention.md](retention.md)). `0` means never |
| `lr_schedule` | `"constant"` | Since 0.12.0. How the policy step size changes over the run: `constant`, `linear`, `cosine` or `lesson` (see `scheduled_learning_rate` below). Any other name raises `ValueError` from `__post_init__` at construction. `constant` never touches the optimisers, so a run without a schedule is the run it was before 0.12.0, bit for bit |
| `lr_min` | `0.0` | The floor the `linear` and `cosine` schedules fall to |
| `lr_horizon` | `None` | The horizon of `linear` and `cosine` in epochs; `None` means `epochs`. Progress along it is `min(1, epoch / horizon)`, so past the horizon the rate sits on the floor |
| `lr_lesson_decay` | `0.0` | The `lesson` schedule's decay per epoch since the last curriculum promotion |
| `instrument` | `"off"` | Training diagnostics: `"off"`, `"basic"`, `"full"` or `"mechanism"` (see "Diagnostics" below). Reading only: they never change the update |
| `updates_per_iteration` | `1` | Collect-and-update rounds per iteration (owner-approved option for experiment 6G). Each round plays `episodes_per_epoch` fresh games and takes one update; validation, the record and the curriculum look happen once, after the last round. Must be an `int` of at least 1 (a `bool`, a float or a string raises `ValueError`). The default runs the old loop with the same statements in the same order, so no random draw moves (`tests/test_updates_per_iteration.py` pins three run fingerprints captured before the option existed). It lives in `config.json` through the variant's settings, not as a new column. The 6F analysis scripts assume one update per iteration, so an analysis of a run with 2 reads the option and multiplies |

The reward weights and the discount live in `SimulationConfig.reward` (a `RewardConfig`, see [../config.md](../config.md)) because the reward is a property of the game, not of the learner. `PPOConfig` in [ppo.md](ppo.md) extends this dataclass, `__post_init__` included.

`INSTRUMENT_LEVELS` is `("off", "basic", "full")`, which `__post_init__` also checks. `LR_SCHEDULES`, the module constant `("constant", "linear", "cosine", "lesson")`, is the list `__post_init__` checks against.

### `scheduled_learning_rate(rl, epoch, promotion_epoch=0)`

```python
def scheduled_learning_rate(rl: RLConfig, epoch: int, promotion_epoch: int = 0) -> float:
```

The policy step size for `epoch` under `rl.lr_schedule`. A learning-rate schedule lowers the step size as training goes on: large steps early, when the policy is far from good and any direction helps, small steps late, when the policy is close and a large step would knock it off. The four schedules, with `lr = learning_rate`, `progress = min(1, epoch / horizon)` and `horizon = lr_horizon` or `epochs`:

| Schedule | Rate at `epoch` |
| --- | --- |
| `constant` | `lr` |
| `linear` | `lr_min + (lr - lr_min) * (1 - progress)` |
| `cosine` | `lr_min + 0.5 * (lr - lr_min) * (1 + cos(pi * progress))` |
| `lesson` | `lr * exp(-lr_lesson_decay * t)`, with `t = epoch - promotion_epoch` |

`linear` and `cosine` meet at the midpoint; cosine is flatter at both ends, so it spends longer near the top rate and longer near the floor. `lesson` is the curriculum's schedule: the rate restarts at `lr` whenever the learner is promoted (the trainer sets `promotion_epoch` to the epoch after the promotion, so that epoch has `t = 0`) and decays within a lesson, on the reasoning that a new lesson is a new problem that wants large steps again. Without a curriculum `promotion_epoch` stays 0 and `t` is the epoch itself.

The function is pure: the rate depends only on `(epoch, promotion_epoch, config)`, so there is no scheduler object and no state to checkpoint. The project has no mid-run resume; a future one would have to store `promotion_epoch` alongside `epoch` to reproduce the `lesson` schedule, and nothing else.

### `EpochStats`

```python
@dataclass
class EpochStats:
```

| Field | Meaning |
| --- | --- |
| `epoch` | Which epoch (0 first) |
| `policy_loss` | `-(mean log p(a) * A) - beta * mean H` on the batch, before the update |
| `value_loss` | Mean squared error between value predictions and returns |
| `entropy` | Mean policy entropy at the decisions made (nats) |
| `train_return` | Mean total reward per learner episode during collection |
| `val_return` | Mean total reward per learner episode on the validation seeds, greedy |
| `train_survival` | Mean ticks survived by learners during collection |
| `val_survival` | Mean ticks survived on validation |
| `win_rate` | Fraction of training games won by a learner copy (game-level, from `_outcome_means`) |
| `val_win_rate` | Same, validation games |
| `kill_rate` | Mean kills per learner episode, training |
| `seconds` | Wall-clock seconds this epoch took |
| `cumulative_seconds` | Seconds since training started |
| `genome` | The policy genome after this epoch's update (a copy, `repr=False`) |
| `telemetry` | Merged telemetry of this epoch's training episodes (`repr=False`) |
| `showcase` | A `Recording` of this epoch's first training game, or `None` (`repr=False`) |

The field comments in the source still read "fraction of learner episodes that won". The values stored come from `_outcome_means`, which counts games since version 0.7.0.

#### `to_row()`

```python
def to_row(self) -> dict:
```

Every field except `genome`, `telemetry` and `showcase`, for `history.json` and the method's own plots.

### `opponent_kills(eliminations, learner_ids)`

```python
def opponent_kills(eliminations, learner_ids: list[int]) -> dict[int, int]:
```

How many voting opponents each learner copy killed, read from the game's elimination records. `Player.kills` (what `outcomes["kills"]` reports) counts every tribute a copy killed, other learner copies included, so a lesson judged on kills can be passed by copies fighting each other rather than hunting opponents. This function counts only the eliminations whose killer is a learner and whose victim is not, giving one count per learner id, so a caller who wants the narrower "opponents actually hunted" number can have it. `play_rl_episode` calls this once per game and reports the result as each learner's `opponent_kills`.

### `context_potential(reward, context)`

```python
def context_potential(reward: RewardConfig, context: tuple | None) -> float:
```

The potential of a decision's tactical context: `-potential_hazard` while standing in the closing circle, plus `potential_water_when_thirsty * (1 - water_distance)` while thirsty, plus `potential_grass_when_hungry * (1 - grass_distance)` while hungry. `context` is the five-tuple `(water_distance, grass_distance, thirsty, hungry, in_danger_zone)` that `last_distances` in `play_rl_episode` builds each tick, with distances already scaled to 1.0 when the thing is out of sight; `None` (no decision has happened yet) gives `0.0`. Every weight defaults to `0.0`, so this is `0.0` unless a run deliberately turns contextual shaping on.

### `potential(reward, thirst, hunger, health, weapon)`

```python
def potential(reward: RewardConfig, thirst: float, hunger: float, health: float, weapon: float) -> float:
```

The shaping potential `phi(s)`: `potential_thirst * thirst + potential_hunger * hunger + potential_health * health + potential_weapon * weapon`. Every weight is `0.0` by default, so `potential` is `0.0` unless a run asks for this kind of shaping. `on_tick` calls it on the bars before and after a tick to add `discount * phi(now) - phi(before)` to the reward (see below); because that term telescopes across an episode, turning it on changes how fast a policy is found without changing which policy scores best.

### `play_rl_episode(...)`

```python
def play_rl_episode(config: SimulationConfig, scenario: Scenario | None, genome, learner_ids: list[int], seed: int, greedy: bool, record: bool = False) -> dict:
```

Plays one game with the learner driving `learner_ids` and returns their experience. A top-level function so worker processes can run it.

**The `genome` argument.** It may be a flat neural genome array (the common case) or a `LearnerSpec` of any kind. The function does `spec = genome if isinstance(genome, LearnerSpec) else LearnerSpec("neural", genome, game_config.neural)`. So the imitation trainer passes a plain array, while the REINFORCE, genetic and NEAT trainers and the tournament pass specs.

**Setup.** Copies the config with the episode `seed`, and turns the config's `neural.input_mask` and `neural.action_mask` (set per lesson by the masked lesson curriculum, else `None`) into a 0/1 keep vector and a bool allowed vector; every learner brain gets them through `set_masks`. The brain factory gives each learner slot `build_learner(spec, 0.0 if greedy else 1.0, rng)` and keeps it in `learners` so its `last_index` can be read; every other slot gets `create_brain(config.brain_name, config.chaos, ...)`. A `BehaviorTelemetry` tracks only the learner ids. Three per-learner lists are made (`vectors`, `indices`, `rewards`), plus `previous` (bars, kills and weapon quality per learner), `dead_paid`, `last_distances` and `allowed_rows` (the mask each decision was made under, filled by the decision hook) and `previous_context` (the contextual-potential inputs of each learner's previous decision).

**Decision hook `on_decision(player, perception, action)`.** Ignores non-learners. For a learner:

1. **Approach shaping.** If the learner was thirsty and water was visible both before and after the move, add `reward.approach * (water_before - water_now)` to the *previous* decision's reward; likewise for grass while hungry. This reads `last_distances` from the previous tick, before it is overwritten in the next step.
2. **Update `last_distances[pid]`** to a five-tuple for this tick: `(water_distance, grass_distance, thirsty, hungry, in_danger_zone)`, where `thirsty` is `thirst < 0.5 and not in_water` and `hungry` is `hunger < 0.5 and food_count == 0`, and `in_danger_zone` reads input 35 of the perception vector directly. The first four entries feed the approach term above; all five feed `context_potential` in the tick hook.
3. **Append** the perception vector as the learner saw it (masked inputs replaced with `MASK_NEUTRAL`), the brain's `last_index`, the mask this decision was made under (`getattr(learner, "last_allowed", None)`, appended to `allowed_rows[pid]`; `None` when the legality mask left nothing narrowed this step), and a placeholder `0.0` reward.

**Tick hook `on_tick(current)`.** For every learner, with `alive` the share of the field still alive this tick and `prev = (thirst, hunger, health, kills, weapon_quality)` from the previous tick:

| Term | When | Amount |
| --- | --- | --- |
| `survive_tick` (`0.01`) times `alive ** survive_decay` (`survive_decay` `0.0`) | Alive | `+ survive_tick * alive ** survive_decay` (constant when `survive_decay` is 0, the default; decays as the field thins otherwise) |
| `damage_taken` (`-2.0`) | Alive, health fell | `+ damage_taken * max(0, prev_health - health)` |
| `need_gain` (`0.5`) | Alive, previous thirst below 0.5, thirst rose | `+ need_gain * max(0, thirst - prev_thirst)` |
| `need_gain` (`0.5`) | Alive, previous hunger below 0.5, hunger rose | `+ need_gain * max(0, hunger - prev_hunger)` |
| `death` (`-3.0`) | Not alive and not yet paid | `+ death`, once |
| `kill` (`1.0`) plus `kill_endgame` (`0.0`) times `(1 - alive)` | Any, per kill this tick | `+ (kill + kill_endgame * (1 - alive)) * (kills - prev_kills)` |
| Potential-based shaping | Was alive going into this tick | `+ discount * (potential(now) if alive else 0) - potential(before)`, with `potential()` built from thirst, hunger, health and weapon quality |
| Contextual potential-based shaping | Was alive, and any of `potential_hazard`, `potential_water_when_thirsty`, `potential_grass_when_hungry` is non-zero | `+ discount * (context_potential(now) if alive else 0) - context_potential(before)` |
| `approach` (`0.0`) | Computed in the decision hook | `+ approach * cells closer to water (thirsty) or grass (hungry)` |

`kill_endgame` pays a growing bonus per kill as the field thins (worth its full weight only when one tribute is left), separately from the flat `kill` bonus that always applies. The two potential-based terms use `previous_context[pid]`, set at the end of each tick's processing to that tick's `last_distances[pid]`, as "before"; because the decision hook runs before the tick hook, `last_distances[pid]` already holds the current tick's context by the time `context_potential` is computed for "now". The reward is added to the latest decision, provided the learner has decided at least once.

**Play.** `Recorder(game).record_all()` when `record` is on, then `game.run()` either way (a no-op if the recorder already finished the game). After the game, `opponent_kills(game.eliminations, learner_ids)` gives each learner's non-copy kill count as `hunted`.

**End of game.** Each learner gets `reward.placement * (n - placement) / (n - 1)` (first place earns the full `2.0`), plus `reward.win` (`5.0`) if it is the sole survivor, added to its last decision. Its outcome records `won = 1` in that case, and `opponent_kills = hunted[pid]` (kills of voting opponents only, never of other learner copies).

**Return value.** A dict with:

| Key | Contents |
| --- | --- |
| `learner_won` | `True` when any learner copy's `won` is 1: the game-level win flag |
| `learner_hunted` | `True` when any learner copy's `kills` (copies included) is above 0: the game-level flag the hunting lessons are judged on, so copies fighting each other still counts as learning to hunt |
| `learner_looted` | `True` when any copy took supplies from a stocked cell or used a medkit this game (its `loots` outcome, `Player.pickups + heals`): the flag the recover lesson is judged on. Until 0.10.2 it read the telemetry's pressed `pick_up` and `heal` actions, which a random brain presses often enough to count in every game |
| `game_ticks` | Since 0.12.3. The ticks the whole game lasted (`game.tick` at the end): the environment steps the machine simulated. The game runs on after every learner has died, so this is at least the longest learner survival and usually more |
| `learner_decisions` | Since 0.12.3. The decisions every learner copy made, which is the number of training rows the game contributes (one per entry of `rewards`): the learner interactions |
| `vectors`, `indices`, `rewards` | `{pid: np.ndarray}` per learner |
| `outcomes` | `{pid: {"return", "survival", "won", "kills", "opponent_kills"}}` per learner copy |
| `telemetry` | The telemetry summary |
| `recording` | The `Recording`, or `None` |
| `action_allowed` | The lesson's fixed allowed-actions vector, or `None` |
| `allowed` | `{pid: np.ndarray | None}`, the per-step mask when it varied within the game (the legality mask), else `None` for that learner |

`learner_won` is what every trainer and the tournament use for win rates; `learner_hunted` and `learner_looted` back the `hunt_rate` and `loot_rate` curriculum metrics (see [common.md](common.md)). The per-copy `won` and `kills` flags stay in `outcomes` for anyone who wants the old per-copy counts. `_update` reads `allowed` (falling back to `action_allowed`, tiled to every step, when a learner's per-step mask is absent) so the update masks exactly the logits the game did.

### `_run_episode_job(args)`

```python
def _run_episode_job(args: tuple) -> dict:
```

Unpacks a tuple for the worker pool and calls `play_rl_episode`. The genetic trainer and the method comparison import this directly. `_collect` plays every rollout and validation batch through `run_jobs` in [common.md](common.md), the persistent pool kept for the whole run since 0.12.0 (sequential when `workers` is 1), passing the caller's `on_progress` through.

### `ReinforceTrainer`

```python
class ReinforceTrainer:
```

#### `__init__(config, rl, scenario=None, initial_genome=None, curriculum=None)`

Since 0.10.1 a curriculum passed in is told the trainer's `learners_per_game` and `validation_games` (`curriculum.config.learners`, `games_per_iteration`), which its significance test needs, and a counter of confirmation batches played starts at zero.

```python
def __init__(self, config: SimulationConfig, rl: RLConfig, scenario: Scenario | None = None, initial_genome: np.ndarray | None = None, curriculum: Curriculum | None = None) -> None:
```

Stores `config`, `rl`, `scenario` and `curriculum`; makes `events = EventLog()`, an empty `learning_history` and `best_mean_score = -inf`. Seeds `self.rng` from `rl.seed`. The policy is `NeuralBrain(chaos=1.0, config=config.neural, rng=self.rng).network`, an `MLP` of shape `[50, *hidden_layers, 16]`. If `initial_genome` is given it is loaded with `set_genome`. The value network is `MLP([VECTOR_SIZE, *rl.value_hidden, 1], config.neural.activation, "xavier_uniform", rng=self.rng)` and always starts fresh. Each gets its own `Adam`. Also `history`, `epoch = 0`, `_stop`, `_started`, `best_genome = None`, `best_val_return = -inf`, `best_key = None` (the champion's `(stage, validation win rate, validation return)` key), and `best_neural = config.neural`: the architecture the champion genome belongs to, which changes when `_grow_for_next_lesson` widens the policy after `best_genome` was already recorded at the old width. Since 0.12.0 also `_promotion_epoch = 0`, the clock the `lesson` schedule counts from, and `update_extras = {}`, the dictionary an `_update` may fill with fields for the epoch's record (PPO's `kl`, `update_epochs` and `early_stopped`; REINFORCE leaves it empty).

#### `settings` (property)

```python
@property
def settings(self):
```

Returns `self.rl`.

#### `_learner_ids()`

```python
def _learner_ids(self) -> list[int]:
```

`learner_ids(config.num_players, stage_learners(curriculum, rl.learners_per_game))`; with the default of 1 that is `[0]`; with 6 of 24 and no stage override it would be `[0, 4, 8, 12, 16, 20]`. A hunting lesson with `Stage.learners` set uses that count instead, through `stage_learners` (see [common.md](common.md)).

#### `learner_spec()` and `champion_spec()`

```python
def learner_spec(self) -> LearnerSpec:
def champion_spec(self) -> LearnerSpec:
```

`learner_spec` is `LearnerSpec("neural", policy.genome().copy(), config.neural)`, the current policy at its current architecture. `champion_spec` is `LearnerSpec("neural", champion, best_neural)`, the best genome at *its* architecture, which may be narrower than the current policy's if a promotion has widened the network since the champion was recorded.

#### `_apply_curriculum()`

```python
def _apply_curriculum(self) -> None:
```

With a curriculum, sets `self.config = stage_config(base, curriculum.stage_spec, learners_per_game)`: the roster is the learner copies plus the lesson's opponents, and the lesson's rule overrides are applied to the config the curriculum started from (kept as `_stage_base`, so one lesson's rules do not leak into the next). Called at the start of every epoch.

#### `_episode_config(seed)`

The config of one training episode: `episode_config(self.config, curriculum.stage_spec, seed)`, so a lesson with `variants` (the generalisation lesson) plays each episode under one randomly chosen rule set. `_collect` uses it for training episodes and keeps `self.config` for greedy validation games.

#### `_record_iteration(scores, entropy, mean_length, win_rate, val_score, seconds, extra, telemetry, showcase, val_win_rate=0.0, kills=0.0, hunts=0.0, loots=0.0)`

```python
def _record_iteration(
    self,
    scores: list[float],
    entropy: float,
    mean_length: float,
    win_rate: float,
    val_score: float,
    seconds: float,
    extra: dict,
    telemetry: dict,
    showcase,
    val_win_rate: float = 0.0,
    kills: float = 0.0,
    hunts: float = 0.0,
    loots: float = 0.0,
) -> IterationStats:
```

Appends a unified `IterationStats` with `iteration = len(learning_history)`, the scores and their mean and max, `win_rate` and `val_win_rate` as given, `cumulative_seconds` as the previous record's plus `seconds`, the curriculum's `stage` and `opponents` (or `num_players - 1`), `learner = learner_spec().genome`, and the rest as given. Logs a `"rollout"` event (`iteration I: mean score M, length L ticks, win rate W`) and a `"record"` event when the mean beats `best_mean_score`.

Then the curriculum. `judged_win` is `val_win_rate` when `rl.validation_games > 0`, else the training `win_rate`. It calls `curriculum.observe(mean_score, judged_win, survival, kills, hunts, loots)`, where `survival` is the training games' mean ticks over `config.ticks_per_game` (the share of the game the copies stayed alive, which the survival lessons are judged on), and on promotion logs a `"curriculum"` event with the lesson's description, appending `" (patience ran out)"` when `curriculum.last_promotion_forced` is true (see [common.md](common.md)). A promotion also calls `self._measure_retention(stats)` and `self._grow_for_next_lesson()`, and sets `self._promotion_epoch = self.epoch`: `step_epoch` has already incremented `epoch` by then, so the next epoch is the first of the new lesson and the `lesson` schedule's `t` is 0 there. With the default `CurriculumConfig` that means the policy climbs a stage when it has won at least half of its greedy validation games over the last five epochs. Returns the stats. `PPOTrainer` inherits this method unchanged.

#### `_measure_retention(stats)`

```python
def _measure_retention(self, stats: IterationStats) -> None:
```

Called right after a promotion. Does nothing when `rl.retention_games <= 0` or there is no curriculum (the default). Otherwise it imports `retention_panel` from [retention.md](retention.md) (inside the method, so this module does not import the trainer that in turn imports this module), replays `rl.retention_games` games with the sampled policy (the promotion measure; `greedy=False`, the default since 0.10.0) of the champion on every lesson before the one just entered (`curriculum.stages[:curriculum.stage]`), on the fixed seed `rl.validation_seed + 1000` (past the validation seeds, so rows are comparable across promotions), and keeps the resulting panel as `stats.extra["retention"]`. It then logs a `"retention"` event: `"forgotten: [...]"` naming any lesson whose judged value has fallen below its promotion threshold, or `"every passed lesson still passes"` when none has.

#### `_take_morph_kl()`

```python
def _take_morph_kl(self) -> float:
```

The `KL(before || after)` of the most recent growth event, read once and then reset to `NaN`. `_grow_for_next_lesson` stashes the value in `self._last_morph_kl`; `step_epoch` reads it through this method into the `"morph_kl"` extra, so an epoch that did not just grow the network reports `NaN` there rather than repeating an old value.

#### `_grow_for_next_lesson(reason="promotion")`

```python
def _grow_for_next_lesson(self, reason: str = "promotion") -> None:
```

Widens every hidden layer of the policy by `rl.grow_on_promotion` units, using Net2WiderNet (`widen` and `widen_adam`, see [../brain/grow.md](../brain/grow.md)); the output layer keeps its menu of 16. Does nothing when `grow_on_promotion <= 0` (the default). `reason` is `"promotion"` (called from `_record_iteration` after a curriculum promotion) or `"plateau"` (called from `step_epoch` when validation has stalled for `grow_patience` iterations).

Before widening, it captures the policy's action probabilities on `self._last_states` (the panel of up to 512 recent states `_update` kept, or `None` before any update has run). After widening, `self.config` and, when it exists, `self._stage_base` are rebuilt with the new `hidden_layers` tuple, so workers rebuild the learner at the new width and the next lesson keeps it. Then, if there was a panel, it recomputes the probabilities on the same panel and measures `KL(before || after)`, averaged over the panel; for a correct Net2WiderNet morph this should be close to zero, since the widened network is supposed to compute the same function it did before. The result is kept in `self._last_morph_kl` for `_take_morph_kl` to read, and a `"growth"` event is logged: `"policy widened to {hidden} ({reason}); KL(before||after) on {n} states = {kl:.2e}"`.

#### `step(on_progress=None)`

Since 0.10.1, after the curriculum has observed the iteration, a window that passed leaves `pending_confirmation` set, and the step plays the confirmation batch through `run_confirmation` before deciding whether a promotion happened: the result goes into the row's `extra["confirmation"]` and the event log, and the retention panel and growth hooks run only when the promotion stands.

```python
def step(self, on_progress: Callable[[int, int], None] | None = None) -> IterationStats:
```

Runs `step_epoch` and returns `learning_history[-1]`. The dashboard and the method comparison call this.

#### `play_confirmation(games, seed, metric="win_rate")`

Games won out of `games` fresh games, seeds `seed` onward, by the champion (the current policy for REINFORCE and PPO) played greedily against the config's opponents, as the validation games are played. The score is on `metric`: games won, games with a kill (`hunt_rate`), games with a successful pick-up or heal (`loot_rate`), or the mean survival share (`survival`, a float), through `count_confirmations`. The curriculum's confirmation batch (`run_confirmation` in [common.md](common.md)) and the comparison's criterion call it; a window that passed the significance test must be confirmed on these games before a promotion or the criterion stands (since 0.10.1).

#### `_collect(seeds, greedy, on_progress=None, record_first=False)`

```python
def _collect(self, seeds: list[int], greedy: bool, on_progress: Callable[[int, int], None] | None = None, record_first: bool = False) -> list[dict]:
```

Takes `spec = self.learner_spec()` once, builds one job `(config, scenario, spec, learners, seed, greedy, record)` per seed with `record` only for the first when asked, and runs them through a pool when `workers > 1` and there is more than one job. Returns the episode dicts in seed order.

#### `_returns(rewards)`

```python
def _returns(self, rewards: np.ndarray) -> np.ndarray:
```

Discounted returns, walking backwards with `running = rewards[t] + discount * running`. For `[0, 0, 5]` and discount 0.98: `[4.80, 4.90, 5.0]`.

#### `_update(episodes)`

```python
def _update(self, episodes: list[dict]) -> tuple[float, float, float]:
```

One gradient step on both networks. Returns `(policy_loss, value_loss, entropy)`.

1. Gather every learner trajectory: vectors, indices, `_returns(rewards)`, and one allowed-mask row per state — the episode's per-step `allowed[pid]` when the game recorded one (the legality mask can vary step by step), else `action_allowed` tiled to every step (all-true when the episode had no mask at all). Return `(0.0, 0.0, 0.0)` if empty.
2. Stack into `states`, and keep the first 512 as `self._last_states`, the panel `_grow_for_next_lesson` measures a morph's KL divergence against. `values, value_cache = self.value.forward_cached(states)`. The policy's logits are then masked with the stacked allowed rows before the softmax, so forbidden items stay at probability zero and get no gradient — the same per-step masking the decision hook recorded during play.
3. `advantages = returns - values`, normalised to mean 0 and standard deviation 1.
4. `logits, policy_cache = self.policy.forward_cached(states)`; `probs`, `log_probs`, per-sample `entropy`.
5. The gradient at the logits: `(probs - one_hot) * advantages[:, None] + entropy_bonus * probs * (log_probs + entropy[:, None])`, divided by N. This uses `d log p(a) / d z_j = 1[j = a] - p_j`.
6. Backward, `_clip`, Adam step on the policy.
7. `value_loss = mean((values - returns) ** 2)`; gradient `2 * (values - returns) / N`; backward, clip, Adam step on the value network.
8. `policy_loss = -(log_probs[range(N), actions] * advantages).mean() - entropy_bonus * entropy.mean()`.

PPO overrides this method and adds `_advantages`; see [ppo.md](ppo.md).

#### `_clip(grads, name=None)`

```python
def _clip(self, grads, name: str | None = None) -> list[tuple[np.ndarray, np.ndarray]]:
```

Global-norm clipping: if the combined length of every layer's gradients exceeds `max_grad_norm`, scale them all by `max_grad_norm / norm`. `name` is `"policy"` or `"value"` and only matters to the diagnostics: when `instrument` is not `"off"` and a name is given, `_note_gradient` first logs the length before any scaling. The clipping arithmetic itself is untouched.

#### `_note_gradient(name, grads)`

Diagnostics only. Appends `(global length, [length of each layer])` to `self._grad_log[name]`. It reads the gradient arrays and writes nothing but that log.

#### `_finish_diagnostics(before)`

Called by `step_epoch` right after `_update` when diagnostics are on. `before` holds copies of both networks taken before the update (`network_copy`). It fills `self.diag_extras`: gradient lengths (mean, max, clipped share, per layer), the realised step and its ratio to the weights (whole network and per layer), Adam's root second moment (mean and max) and the learning rate each optimiser held. Nothing here draws a random number or writes a parameter.

#### Module helpers `network_copy(network)` and `explained_variance(predicted, target)`

`network_copy` returns copies of a network's weight and bias arrays. `explained_variance` is `1 - Var(target - predicted) / Var(target)`: 1 for a perfect critic, 0 for one no better than the mean, NaN when the target has no spread.

#### `_outcome_means(episodes)` (static)

```python
@staticmethod
def _outcome_means(episodes: list[dict]) -> tuple[float, float, float, float, float, float]:
```

Six means over the episodes, or zeros if there are no outcomes:

| Position | Value | Averaged over |
| --- | --- | --- |
| 0 | `return` | Every learner outcome (copies times games) |
| 1 | `survival` | Every learner outcome |
| 2 | `learner_won` | Every episode: the game-level win rate |
| 3 | `kills` | Every learner outcome |
| 4 | `learner_hunted` | Every episode: the game-level hunt rate |
| 5 | `learner_looted` | Every episode: the game-level loot rate |

So with the defaults of 24 episodes and one learner the return is a mean of 24 numbers and the win, hunt and loot rates are each a mean of 24 games; with 4 episodes of 6 learners (the 0.9.0 defaults) the return was a mean of 24 and the rates means of 4.

#### `_max_entropy()`

```python
def _max_entropy(self) -> float:
```

The entropy of a uniform choice over the menu items this lesson allows: `log(count)`, where `count` is `MENU_SIZE` (16) without an action mask, or the mask's length with one. Guarded at a small positive floor so a one-item menu does not divide by `log(1) = 0`. Dividing the measured entropy by this gives `normalised_entropy`, a number from 0 to 1 that means the same thing on a four-action lesson and a sixteen-action one; the raw nats value does not, since a masked lesson caps below `ln 16`.

#### `step_epoch(on_progress=None)`

```python
def step_epoch(self, on_progress: Callable[[int, int], None] | None = None) -> EpochStats:
```

1. Start the clocks.
2. `_apply_curriculum()`.
   When `instrument` is on, the epoch's diagnostics are cleared and both networks are copied just before the update (step 4), and `_finish_diagnostics` runs just after it.
   Then the step size: `learning_rate = scheduled_learning_rate(self.rl, self.epoch, self._promotion_epoch)`. When `lr_schedule` is not `"constant"`, `policy_optimizer.learning_rate` is set to it and `value_optimizer.learning_rate` to `value_learning_rate * (learning_rate / rl.learning_rate)`, the same factor. With `"constant"` neither optimiser is touched at all, which is what keeps a default run bit-identical to 0.11.
3. Draw `episodes_per_epoch` seeds and `_collect` them with `greedy=False`, recording the first when `record_showcase` is on.
4. `_update(episodes)`. Steps 3 and 4 (with the diagnostics wrapped round the update) form one **round**; they run `updates_per_iteration` times (once by default), each round with its own seeds from `self.rng`. The learning rate was set once in step 2, so every round uses it. Only the first round records a showcase game. After the last round the rounds are merged (see "Several update rounds" below) and `episodes` is every game of every round in the order played.
5. Training means from `_outcome_means` (over all rounds' games): `train_return`, `train_survival`, `win_rate`, `kill_rate`, `hunt_rate`, `loot_rate`.
6. Validation on this epoch's seeds from `validation_seeds(validation_seed, validation_games, self.epoch, rotate_validation)` (a fresh block per epoch by default, `validation_seed + i` with `rotate_validation=False`) with `greedy=True` and the updated policy. Never recorded. `val_return`, `val_survival` and `val_win_rate` come from the first three of `_outcome_means` of those episodes, or zeros when `validation_games` is 0.
7. `key = champion_key(stage, val_win_rate, val_return)` with the curriculum's current stage (0 without one). If there is no best yet or `key` beats `best_key`, store the key, `val_return`, a copy of the policy as `best_genome`, and `self.config.neural` as `best_neural`. So the champion is the strongest policy at the hardest stage reached, not a high scorer from an easy rung, and it always carries the architecture it was actually recorded at.
8. **Growth on plateau.** `_since_best` counts iterations since the last validation improvement (reset to 0 in step 7 whenever a new best is found). If `grow_patience` is set and `_since_best` has reached it, and `grow_on_promotion > 0`, call `_grow_for_next_lesson(reason="plateau")` and reset `_since_best`.
9. Merge the training telemetry, build `EpochStats` (with `showcase = episodes[0].get("recording")`), append, increment `epoch`.
10. `_record_iteration(scores, entropy, train_survival, win_rate, val_return, seconds, extra, telemetry, showcase, val_win_rate, kill_rate, hunt_rate, loot_rate)` with `scores` = every learner's return in every training episode, and `extra` holding `policy_loss`, `value_loss`, `hidden_layers` (the policy's current hidden widths, as a string, so a grown network shows its growth in `learning.json`), `morph_kl` (from `_take_morph_kl()`), `normalised_entropy` (`entropy / _max_entropy()`), `learning_rate` (the step size this epoch used), since 0.12.3 `game_ticks` (the training games' environment steps, summed), `learner_decisions` (the training games' learner decisions, summed) and `validation_game_ticks` (the validation games' environment steps, summed, kept apart because those games do not train), and every key of `self.update_extras` (PPO's `kl`, `update_epochs`, `early_stopped`; nothing for REINFORCE) followed by every key of `self.diag_extras` (empty when `instrument` is `"off"`, so the record is exactly the earlier record). The three counts are recording only: they draw no random numbers, so every other column of a run is what it was before 0.12.3.

The showcase is the game played by the policy *before* this epoch's update; `genome` is the policy *after* it.

#### `run(on_epoch=None, on_progress=None)`

```python
def run(self, on_epoch: Callable[[EpochStats], None] | None = None, on_progress: Callable[[int, int], None] | None = None) -> list[EpochStats]:
```

Clears `_stop`, loops `step_epoch` while `epoch < rl.epochs` and not stopped, calling `on_epoch(stats)` after each. Returns `history`.

#### `stop()`

```python
def stop(self) -> None:
```

Sets `_stop`; `run()` returns after the current epoch.

#### `champion` (property)

```python
@property
def champion(self) -> np.ndarray | None:
```

`best_genome` if one has been stored, otherwise the current policy genome. `best_genome` is chosen by `champion_key` (stage first, then validation win rate, then validation return); see [common.md](common.md). `best_neural` (read by `champion_spec` and `champion_brain`) is the architecture that genome was recorded at, which may differ from the current policy's after a growth event.

#### `champion_brain(chaos=0.0)`

```python
def champion_brain(self, chaos: float = 0.0) -> NeuralBrain:
```

A `NeuralBrain` with the champion loaded, greedy by default.

#### `save_policy(path)` and `save_champion(path)`

```python
def save_policy(self, path: str | Path) -> None:
def save_champion(self, path: str | Path) -> None:
```

Writes JSON with `brain_name` (`"neural"`), `neural`, `genome`, `value_genome`, `value_hidden`, `fitness` (`best_val_return` if finite, else `0.0`), `epochs` and `method` (`"reinforce"`). `save_champion` is an alias, so every trainer has the same method name. `PPOTrainer` inherits both and therefore also writes `"reinforce"`.

#### `history_rows()`

```python
def history_rows(self) -> list[dict]:
```

`[stats.to_row() for stats in self.history]`.

## How to use it / experiment

**A minimal run.**

```python
from hunger_games.config import SimulationConfig
from hunger_games.training import ReinforceTrainer, RLConfig

config = SimulationConfig(width=80, height=80, max_days=8)
trainer = ReinforceTrainer(config, RLConfig(epochs=10, episodes_per_epoch=4, seed=0))
trainer.run(on_epoch=lambda e: print(e.epoch, round(e.val_return, 2), round(e.val_win_rate, 2)))
print(trainer.events.tail(3))
trainer.save_champion("policy.json")
```

**Warm-start from an imitation champion, with the curriculum.**

```python
from hunger_games.training import Curriculum, CurriculumConfig, ImitationConfig, ImitationTrainer

student = ImitationTrainer(config, ImitationConfig(seed=0))
student.run()
trainer = ReinforceTrainer(
    config, RLConfig(seed=0), initial_genome=student.champion, curriculum=Curriculum(CurriculumConfig())
)
trainer.run()
```

The policy starts as the student; the value network starts fresh. The first stage is a game of 2 tributes (the learner and 1 opponent); with 6 learners it was 7. The policy moves to 3 opponents once it has won at least half of its validation games over five epochs, and so on up the ladder. There is no timeout.

**Score any learner with `play_rl_episode`.**

```python
from hunger_games.training.common import LearnerSpec, learner_ids
from hunger_games.training.reinforce import play_rl_episode

result = play_rl_episode(config, None, trainer.champion_spec(), learner_ids(24, 6), seed=1, greedy=True)
print(result["learner_won"], [o["return"] for o in result["outcomes"].values()])
```

A `LearnerSpec("neat", genome_dict)` or `LearnerSpec("voting", eight_genes)` works the same way.

**What each logged metric means.**

| Metric | Meaning | Healthy trend |
| --- | --- | --- |
| `policy_loss` | Batch mean of `-log p(a) * A - beta * H` with normalised `A` | Hovers near 0; watch only for blow-ups |
| `value_loss` | How wrong the baseline was | Falls over the first epochs, then settles |
| `entropy` | Spread of the policy's choices (max 2.77) | Slowly down |
| `train_return` | Mean total reward per learner episode, sampled policy | Up, but noisy |
| `val_return` | Same on the validation seeds (rotating by default), greedy | Up. Picks the champion |
| `win_rate`, `val_win_rate` | Fraction of games a learner copy won | Up. With 2 validation games the values are 0, 0.5 or 1 per epoch; the curriculum and the comparison average them over a window |
| `extra_normalised_entropy` | `entropy / _max_entropy()`, comparable across lessons with different action masks | Slowly down, from near 1 |
| `extra_hidden_layers` | The policy's current hidden layer widths, as a string | Steps up at each growth event, flat otherwise |
| `extra_morph_kl` | `KL(before||after)` of the most recent growth event, `NaN` when there was none this epoch | Near zero right after a growth event (the morph should preserve behaviour) |
| `extra_learning_rate` | The policy step size the epoch used | Flat at `learning_rate` by default; the schedule's curve otherwise, restarting at every promotion under `lesson` |
| `extra_game_ticks` | Since 0.12.3. Environment steps of the epoch's training games, summed | Proportional to the games per update times the game length; longer on the survival lessons |
| `extra_learner_decisions` | Since 0.12.3. Learner decisions (training rows) of the epoch's training games, summed | Below `extra_game_ticks` (a learner stops deciding when it dies); grows as the learner survives longer |
| `extra_validation_game_ticks` | Since 0.12.3. Environment steps of the epoch's greedy validation games, summed | Six games' worth in experiment 6 configurations; zero with `validation_games` 0 |

**Grow the network as the curriculum climbs.**

```python
trainer = ReinforceTrainer(
    config,
    RLConfig(epochs=5000, seed=0, grow_on_promotion=8, grow_patience=200, retention_games=10),
    curriculum=Curriculum(CurriculumConfig.lessons()),
)
trainer.run()
print(trainer.events.tail(5))
```

Every promotion widens each hidden layer by 8 units (Net2WiderNet: the network keeps computing what it already learned, just with room to grow) and replays 10 sampled games on every lesson passed so far, logging what has slipped below its bar. `grow_patience=200` also widens the network if validation return has not improved for 200 epochs, even without a promotion, so a plateau on a hard lesson can be met with more capacity rather than more epochs alone.

**Lower the step size over the run, or restart it per lesson.**

```python
cosine = RLConfig(epochs=2000, seed=0, lr_schedule="cosine", lr_min=1e-4)
per_lesson = RLConfig(epochs=2000, seed=0, lr_schedule="lesson", lr_lesson_decay=0.005)
trainer = ReinforceTrainer(config, per_lesson, curriculum=Curriculum(CurriculumConfig.lessons()))
trainer.run()
print([round(s.extra["learning_rate"], 6) for s in trainer.learning_history[:5]])
```

`cosine` falls from `1e-3` to `1e-4` over the 2000 epochs; `lesson` halves roughly every 139 epochs (`ln 2 / 0.005`) and jumps back to `1e-3` at each promotion. The update is a small share of an iteration: the update is 0.3 percent of a sixteen-game one-worker iteration under cProfile, measured with `experiments/profile_training.py --breakdown` on the author's Apple M1 laptop for the 0.12.0 release (0.5 percent on the 0.11.1 code; the warm update phase is 0.06 to 0.5 s of iterations that take 1.6 to 30 s) ([../experiments/profile_training.md](../experiments/profile_training.md)), so neither costs or saves wall-clock time; they are levers for how well the policy learns per game, which experiment 6 measures.

**Shape the reward.** `SimulationConfig(reward=RewardConfig(kill=3.0, death=-1.0))` breeds fighters; `RewardConfig(survive_tick=0.05, kill=0.0)` breeds hiders (see the zombie video's lesson in [ppo.md](ppo.md)).

**Continue training.** `run()` resumes; change `trainer.rl.epochs` first if the budget is used up.

## Several update rounds (`updates_per_iteration`)

The problem: experiment 6G asks whether a learner improves because it updates more often per look at validation, or because of something else. To test that, one iteration must be able to take more than one update before the single validation, record and curriculum look, without changing what the default does. `step_epoch` loops `updates_per_iteration` times over "draw seeds, collect, update". With 1 the loop body runs once, in the original order, so nothing moves.

How the row is merged when the value is above 1 (choices made here, because a naive loop would keep only the last round and overwrite `update_extras`):

| Part of the row | Merge |
| --- | --- |
| `scores`, `win_rate`, `train_return`, `train_survival`, `kill_rate`, hunt and loot rates | computed over every game of every round (equal games per round, so a round-weighted mean) |
| `policy_loss`, `value_loss`, `entropy` | mean of the rounds' values (each is already a per-update mean) |
| telemetry | merged over every game of every round |
| `game_ticks`, `learner_decisions` | summed over both rounds (they count steps and decisions) |
| `update_extras` (PPO) | `merge_round_extras`: counts add (`update_epochs` is the total passes), flags are "any" (`early_stopped`), other numbers are the mean, skipping NaN (`kl`) |
| `diag_*` (instrument on) | `merge_round_diagnostics`: the plain name keeps the last round, the state the iteration ends in, and every round also appears as `<name>_r1`, `<name>_r2`, and so on. One round writes no suffix |
| `learning_rate` | the iteration's single value |
| showcase | the first game of the first round |

Gotchas: the games per iteration are `episodes_per_epoch x updates_per_iteration`, and the lesson schedule's clock counts iterations, not rounds. Advantages are normalised per round's batch, and the second round's games come from a policy one update newer than round one's, so "2 rounds" is not "one round with double the games". See `docs/research/program/designs/EXP6G_MECHANISM_DESIGN.md`, section 9.

## Diagnostics (`instrument`)

The question these answer: why does a bigger batch or a different step size make learning faster or slower? Gradient lengths, the realised step per layer and Adam's scale say how large each update really was; clip fraction and KL say how far PPO let the policy move; explained variance says whether the critic is keeping up. They are the measurements the instrumentation plan (`docs/research/program/designs/INSTRUMENTATION_PLAN.md`, tier 1 gradient and update items and tier 3 KL and entropy) asked for, in the plan's `off`, `basic`, `full` levels. A fourth level, `mechanism`, is a superset of `full` for experiment 6G (plan: `docs/research/program/designs/DIAGNOSTICS_EXTENSION_PLAN.md`); it was added as a level because the three older ones already form a ladder, and the older levels run exactly the code they ran.

**Diagnostic columns (`instrument` not `"off"`).** Every column is flat, scalar and prefixed `extra_diag_` in `learning.json`. A run with `"off"` has none of them.

| Column (after `extra_diag_`) | Level | Meaning |
| --- | --- | --- |
| `grad_norm_{policy,value}_mean` / `_max` | basic | Length of the gradient before clipping, over the epoch's minibatches (REINFORCE has one) |
| `grad_clipped_share_{policy,value}` | basic | Share of those gradients longer than `max_grad_norm`, so the ones `_clip` scaled down |
| `grad_norm_{policy,value}_layer<i>` | basic | The mean pre-clip gradient length of layer `i` (weight and bias together) |
| `step_norm_{policy,value}` | basic | Length of the parameter change over the whole update (same as the genome difference for the policy) |
| `step_ratio_{policy,value}` and `_layer<i>` | basic | That change divided by the length of the parameters before the update, whole network and per layer |
| `adam_sqrt_v_mean_{policy,value}` / `_max_` | basic | Mean and maximum of the root of Adam's bias-corrected second moment: the scale each step divides by |
| `lr_{policy,value}` | basic | The learning rate each optimiser held for the update (the schedule's output, value rate included) |
| `explained_variance` | basic | `1 - Var(target - critic) / Var(target)` for the critic before the update (PPO: against the GAE targets; REINFORCE: against the returns). NaN if the target is constant |
| `clip_fraction` (PPO) | basic | Share of rows, over every minibatch of every pass, whose ratio was outside `1 +/- clip_ratio` |
| `approx_kl` (PPO) | basic | Mean k3 estimate `ratio - 1 - log ratio` over those same rows, measured while the policy moves, so it averages the drift over the passes |
| `entropy_before`, `entropy_after` (PPO) | full | Mean entropy of the whole batch under the policy that collected it and under the policy after the last pass |
| `kl_by_pass` (PPO) | full | A list: whole-batch k3 KL after each completed pass |
| `explained_variance_after` (PPO) | full | The critic's explained variance on the same batch after the update |

| `ratio_mean`, `ratio_sd`, `ratio_min`, `ratio_max`, `ratio_q01`, `_q05`, `_q50`, `_q95`, `_q99` (PPO) | mechanism | The importance ratio pi_new / pi_old over every minibatch row of every pass, pooled (the clip fraction is the share outside `1 +/- clip_ratio`). Pooling mixes pass 1 (near 1) with later drift: it describes what the steps saw, so do not use it to compare end-of-update drift between arms with different step counts |
| `ratio_end_mean`, `_sd`, `_min`, `_max`, `_q01` to `_q99`, `ratio_end_ess_fraction` (PPO) | mechanism | The same summaries and effective sample size over the whole batch once, at the final weights of the update: the drift the update ended with, comparable across step counts |
| `ess_fraction`, `ess_fraction_last_pass` (PPO) | mechanism | Kish effective sample size of those ratios as a share of their count, `(sum w)^2 / (n sum w^2)`: 1 when all weights are equal, near 0 when a few rows dominate; pooled, and for the last pass alone |
| `grad_cosine_prev_{policy,value}` | mechanism | Cosine between this update's summed pre-clip gradient (all minibatches added) and the previous update's. NaN (`null` in `learning.json`) for the first update or after the network grew. Computed by `cosine` from `_grad_sum` and `_prev_direction`, filled in `_finish_diagnostics`. Exploratory. With one update per iteration it always compares across iterations. With two, the plain and `_r2` columns compare round 2 with round 1 of the same iteration, while `_r1` compares with round 2 of the previous iteration |
| `round_step_cosine_{policy,value}` | mechanism | Only with `updates_per_iteration` above 1: cosine between round 1's and round 2's weight displacement (`flat_weights` after minus before), written by `step_epoch` after the rounds. Exploratory: it compares Adam weight displacements, not gradients, and Adam's momentum carries over from round 1 into round 2 |
| `adam_steps_{policy,value}` | mechanism | Cumulative Adam steps the run has taken (TD-086) |
| `minibatch_passes_{policy,value}` | mechanism | Optimiser steps (minibatches) in this update (TD-086) |

Every `mechanism` column (ratio, `ratio_end`, ESS, cosine and counter columns) is an exploratory diagnostic: it describes how an update behaved and is never a confirmatory outcome or a basis for a verdict. `grad_cosine_prev_policy` uses the policy's full loss gradient, entropy bonus included, summed over minibatches while the weights move between them.

The recorded values are read from arrays the update already holds, or from extra forward passes in `"full"`. Nothing draws from `self.rng` and nothing the update reads is written, so training is bit for bit the same at every level; `tests/test_instrumentation.py` checks it ([../tests/test_instrumentation.md](../tests/test_instrumentation.md)), and `tests/test_mechanism_diagnostics.py` checks `mechanism` against `full` and each new number against a hand computation ([../tests/test_mechanism_diagnostics.md](../tests/test_mechanism_diagnostics.md)). Not implemented from the plan: phase timers, curriculum clocks, the structured promotion record, the `instrumentation` schema key and the loader; gradient-noise scale estimates (the plan does not specify them).

## Checkpointing (TD-080)

The trainer's whole attribute dictionary, apart from `rl` and `scenario`, is its checkpoint (`training/checkpoint.py`): networks, both Adam states, `rng`, `epoch`, `_promotion_epoch`, the curriculum, champion tracking, histories and the confirmation counter. `scheduled_learning_rate` is a pure function, so the learning-rate schedule needs no stored state beyond those counters. A new attribute is saved automatically; keep every piece of run state on `self` (not in a module global) so it stays that way. See [checkpoint.md](checkpoint.md).

## Gotchas

- **Diagnostics add columns, not behaviour.** `config.json` now lists `instrument` among the settings, so a hash of that file differs from earlier versions even at `"off"`; the learning rows at `"off"` are identical.
- **`validation_games=0` freezes the champion.** `val_return` is then always `0.0`, so `champion` stays the epoch-0 policy. Use `history[-1].genome` for the latest policy in that case. The curriculum then falls back to the training win rate.
- **Validation win rates are coarse.** Two games per epoch give 0, 0.5 or 1. Raise `validation_games` if the curriculum promotes on a lucky pair.
- **Showcases stay in memory.** Set `record_showcase=False` for long runs on big maps.
- The showcase is the epoch's *first* training game, played by the sampling policy before the update. It is not a greedy game and not the champion.
- Advantages are normalised per batch, so `policy_loss` cannot be compared across epochs.
- Rewards are attached to the *latest decision*, so a learner's last decision before dying carries the death penalty, the placement bonus, and possibly a win bonus.
- The approach term only counts when water (or grass) was visible both before and after the move.
- A warm start loads the policy only. The value network is always fresh, so expect `value_loss` to start high.
- The same `spawn` rules as the genetic trainer apply when `workers > 1`. Each job pickles a `LearnerSpec` holding the genome.
- `build_learner` builds neural learners with `NeuralBrain(...)` directly, not `create_brain`, so `config.endgame_instinct` does not apply to learners. It does apply to the opponents.
- Learners always use `config.neural` for their architecture. An `initial_genome` of the wrong size raises `ValueError` from `set_genome`.
- `IterationStats.iteration` is `len(learning_history)` at the time of the record, which equals `epoch - 1` after `step_epoch` increments the counter. They agree as long as every epoch records once.
- Each epoch is one gradient step. Thirty epochs is a smoke test. Real runs need hundreds of epochs, or PPO's several passes per batch, and a warm start.
- **`retention_games > 0` multiplies the cost of every promotion** by `retention_games * (number of lessons already passed)` extra sampled episodes, on top of validation. It is off by default (`0`) for exactly this reason.
- **`grow_on_promotion` and `grow_patience` change `config.neural.hidden_layers` in place**, on `self.config` and `self._stage_base`. A worker process rebuilds the learner from whatever `LearnerSpec.neural` it was handed, so a growth event between collecting a batch and updating on it is not possible within one epoch, but a saved `champion.json` from before a growth event has a different `hidden_layers` than one saved after.
- `_grow_for_next_lesson` widens **every** hidden layer by the same amount; there is no per-layer control.
- `learner_hunted` counts a copy killing another copy, so a hunting lesson can in principle be passed by copies fighting each other rather than fighting a voting opponent; `opponent_kills` is the narrower count for anyone who wants to distinguish the two.
- **A schedule changes the optimiser's `learning_rate` attribute in place** at the start of every epoch. Nothing else reads it, but a caller who set `trainer.policy_optimizer.learning_rate` by hand will see it overwritten unless `lr_schedule` is `"constant"`.
- `lr_horizon` is in epochs of this trainer, not iterations of a comparison. `run_comparison.py` runs every method for its own iteration count, so a `linear` schedule with the default horizon reaches `lr_min` exactly at the last epoch of that run and no sooner.
- Under the `lesson` schedule a promotion forced by the patience cap restarts the clock like an earned one; the schedule reads `_promotion_epoch`, not how the promotion came about.
- The contextual potentials (`potential_hazard`, `potential_water_when_thirsty`, `potential_grass_when_hungry`) are only computed in `on_tick` when at least one of the three weights is non-zero, so leaving all three at their `0.0` default skips that branch entirely rather than adding a term that happens to be zero.
