# `common.py`

**Source:** [hunger_games/training/common.py](../../hunger_games/training/common.py)
**Depends on:** `atexit`, `faulthandler`, `json`, `os`, `signal`, `sys`, `threading`, `time`, `collections.abc.Callable`, `concurrent.futures` (`FIRST_COMPLETED`, `ProcessPoolExecutor`, `wait`, `process.BrokenProcessPool`), `dataclasses`, `pathlib.Path`, `typing.Any` (standard library); `numpy`; [brain/base.py](../brain/base.md) (`Brain`); [brain/neural.py](../brain/neural.md) (`MENU_NAMES`, `NeuralBrain`); [hunger_games/config.py](../config.md) (`NeuralConfig`, `SimulationConfig`); [hunger_games/perception.py](../perception.md) (`VECTOR_NAMES`, the input names `inputs_named` resolves); [hunger_games/recorder.py](../recorder.md) (`Recording`); [brain/neat.py](../brain/neat.md), [brain/voting.py](../brain/voting.md) and [brain/blocks.py](../brain/blocks.md) (imported inside `build_learner` to avoid an import cycle); `psutil` (imported inside `SystemMonitor.__init__`, with a fallback when it is missing). `psutil>=5` is listed in `requirements.txt` and in the `dependencies` of `pyproject.toml`, so a normal `pip install` brings it in.
**Used by:** [training/genetic.py](genetic.md), [training/imitation.py](imitation.md), [training/neat.py](neat.md), [training/reinforce.py](reinforce.md) and through it [training/ppo.py](ppo.md) (every trainer fills `IterationStats`, keeps an `EventLog`, accepts a `Curriculum`, builds `LearnerSpec`s and calls `learner_ids`, `validation_seeds`, `stage_learners`, `stage_config`, `episode_config`); [training/retention.py](retention.md) (`LearnerSpec`, `Stage`, `learner_ids`, `stage_config`); [training/runs.py](runs.md) (`learning_history` rows and `events.events`); [training/__init__.py](init.md) (re-exports `Curriculum`, `CurriculumConfig`, `EventLog`, `IterationStats`, `LearnerSpec`, `SystemMonitor`); [research/comparison.py](../research/comparison.md) (`Curriculum`, `CurriculumConfig`, `LearnerSpec`, `learner_ids`); [ui/session.py](../ui/session.md) (`Curriculum`, `CurriculumConfig`, `SystemMonitor`, `events.tail`, `learning_history`); [ui/app.py](../ui/app.md) (`CurriculumConfig` backs the curriculum settings); every site that plays a batch of games calls `run_jobs`: the four trainers, [training/retention.py](retention.md), [hunger_games/runner.py](../runner.md), [research/comparison.py](../research/comparison.md), [experiments/analyze_behaviour.py](../experiments/analyze_behaviour.md) and [experiments/tournament_from_champions.py](../experiments/tournament_from_champions.md); `tests/test_methods.py`, `tests/test_worker_pool.py`

## Purpose

Five training methods live in this package: imitation, the genetic algorithm, NEAT, REINFORCE and PPO. They change the learner in different ways. They do not differ in how an iteration is scored or reported. This file holds the pieces they share:

- `IterationStats`, the one record every method fills in after each iteration. The dashboard's graphs, `learning.json` and the shared learning-curve plots all read this shape.
- `EventLog`, the timestamped one-line messages behind the dashboard's event monitor.
- `CurriculumConfig` and `Curriculum`, which grow the number of opponents as the learner improves. This is modelled on the zombie video's ladder, where the agent faced 1, then 2, 4, 8 and 16 zombies. Since version 0.7.0 a stage is cleared by winning games, not by scoring points, and there is no timeout by default.
- `SystemMonitor`, CPU and memory readings for the dashboard.
- `LearnerSpec` and `build_learner`, a small description of a learner brain that a worker process can rebuild.
- `learner_ids`, the rule for which tribute slots the learner takes.

Every method here trains one learner network against opponents that use the voting brain from the video. The shared pieces are what let the dashboard, `save_run` and the method comparison treat all five trainers the same way.

## Concepts you need

**Iteration.** One round of a trainer: an epoch for imitation, REINFORCE and PPO, a generation for the genetic algorithm and NEAT. Every trainer's `step()` runs one iteration and returns an `IterationStats`.

**Score and episode return.** Every trainer scores the learner by its episode return, the total reward it collected in one game under `RewardConfig` (see [../config.md](../config.md)). That is what `scores`, `mean_score`, `best_score` and `val_score` hold. The genetic algorithm in `"self"` mode is the one exception; there the scores are placement fitness.

**Entropy.** `H = -sum p(a) log p(a)` in nats. High means the learner is still exploring, low means it is confident. A uniform choice over the 16-item menu has `H = ln 16 = 2.77`.

**Win rate, game-level.** Since 0.10.0 the learner plays one tribute per game by default, so a win is the learner's own and `win_rate` is the plain fraction of games it won. With several copies per game (`learners_per_game` above 1, the 0.9.0 default of 6), a game has one victor, so at most one copy can win it, and a game counts as won when any copy was the victor: a population capture rate, which the four papers before 0.10.0 report. The two are not comparable, which is why the comparison keeps a six-copy population tournament beside the solo one.

**Curriculum.** Start easy and get harder. Here "easy" means few opponents. By default the learner is promoted when it has won at least half of its recent validation games. It can instead be judged on mean score. A timeout can be added, but there is none by default: the learner has to earn each stage.

**Worker processes.** With `workers > 1` the trainers play games in separate processes. A process cannot receive a live `Brain` object cheaply, so it receives a `LearnerSpec` (a kind plus a genome) and rebuilds the brain with `build_learner`.

**Genome shapes.** A neural learner's genome is a flat numpy array. A NEAT learner's genome is a dictionary from `NeatGenome.to_dict()`. A voting learner's genome is its eight genes. `LearnerSpec.kind` says which.

## Walkthrough

### `IterationStats`

```python
@dataclass
class IterationStats:
```

One iteration of any method, in the same shape for every method.

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `iteration` | `int` | required | Which iteration (0 first) |
| `scores` | `list[float]` | required | The score of every learner episode this iteration (a return under the reward function) |
| `mean_score` | `float` | required | Their mean |
| `best_score` | `float` | required | The best of them |
| `entropy` | `float` | required | Policy entropy in nats |
| `mean_length` | `float` | required | Mean ticks the learner survived this iteration |
| `win_rate` | `float` | required | Fraction of training games a learner copy won (game-level: one victor per game) |
| `val_score` | `float` | required | Mean score in the greedy validation games on fixed seeds |
| `seconds` | `float` | required | Seconds this iteration took |
| `cumulative_seconds` | `float` | required | Seconds since training started |
| `val_win_rate` | `float` | `0.0` | Fraction of validation games a learner copy won (game-level) |
| `stage` | `int` | `0` | Curriculum stage index |
| `opponents` | `int` | `23` | Opponents faced |
| `lesson` | `str` | `""` | The lesson this iteration was played on, by name (empty without a curriculum), so a log line and a row name it |
| `kills` | `float` | `0.0` | Kills per learner copy per game in the training games |
| `copy_kills` | `float` | `0.0` | Of those, kills of other learner copies (zero with one learner per game, the default since 0.10.0) |
| `hunt_rate` | `float` | `0.0` | Share of training games in which the learner killed anyone |
| `loot_rate` | `float` | `0.0` | Share of training games in which the learner picked up loot or healed |
| `judged_metric` | `str` | `""` | What the lesson was judged on this iteration (`win_rate`, `survival`, `kills`, `hunt_rate`, `loot_rate` or `score`) |
| `judged` | `float \| None` | `None` | The value of that metric this iteration, as the curriculum saw it |
| `judged_bar` | `float \| None` | `None` | The bar the lesson must reach |
| `memory_mb` | `float` | `0.0` | The training process's peak resident memory in megabytes, from `memory_mb()`, so a run that is swapping says so in its log |
| `extra` | `dict` | `{}` | Method-specific numbers (losses, species counts, accuracy, and so on) |
| `learner` | `Any` | `None` (`repr=False`) | The learner after this iteration: a genome array for neural brains, a NEAT genome dictionary for NEAT |
| `telemetry` | `dict` | `{}` (`repr=False`) | Behaviour telemetry summary of the learner's episodes |
| `showcase` | `Recording | None` | `None` (`repr=False`) | A recording of one real episode from this iteration (the dashboard's training feed) |

`val_win_rate` has a default so older code that builds the record by position still works. Every trainer fills it.

What goes in `extra` depends on the trainer:

| Trainer | `extra` keys |
| --- | --- |
| `GeneticTrainer` | `worst_fitness` |
| `ImitationTrainer` | `train_loss`, `val_loss`, `train_accuracy`, `val_accuracy` |
| `NeatTrainer` | `species`, `hidden_nodes`, `connections`, `threshold` |
| `ReinforceTrainer`, `PPOTrainer` | `policy_loss`, `value_loss` |

#### `to_row()`

```python
def to_row(self) -> dict:
```

A JSON-friendly dictionary without the big arrays. It walks `self.__dict__` and skips `learner`, `telemetry`, `showcase`, `scores` and `extra`. Then it flattens the extras in with an `extra_` prefix, so a NEAT row has `extra_species` and `extra_hidden_nodes`, and an RL row has `extra_policy_loss`. A NaN extra (PPO's `kl` before its first update) becomes `None` (since 0.12.2), so `json.dumps` writes the standard `null` instead of the non-standard `NaN` token; pandas reads either as missing. `val_win_rate` is a plain field, so it is in every row. `save_run` writes these rows to `learning.json`, `learning_curve_plots` reads them, and the method comparison reads `val_win_rate` from them for its win criterion and its win-rate charts.

### `memory_mb() -> float`

The peak resident memory of this process in megabytes, read from `resource.getrusage` (which reports bytes on macOS and kilobytes on Linux, so the division differs by platform). Every trainer stamps it on each `IterationStats`, and the comparison prints it at the end of every progress line: a run whose memory keeps climbing is the memory failure of the second experiment coming back, and a machine that is swapping shows it here before it shows it anywhere else.

### `EventLog`

```python
class EventLog:
```

Timestamped one-line messages about what training is doing. The dashboard's event monitor shows the tail of it.

#### `__init__(capacity=None)`

```python
def __init__(self, capacity: int | None = None) -> None:
```

Starts with an empty `events` list (newest last), remembers `capacity` (`None`, the default since 0.10.0, keeps every event; 0.9.0's cap of 500 lost the early growth events of every long run, so the cap is now opt-in), and records `started = time.time()` so stamps are relative to when the log was made. Every trainer makes its log in its constructor, so stamps count from the trainer's creation, not from the first `step()`.

#### `add(kind, message)`

```python
def add(self, kind: str, message: str) -> None:
```

Appends one line of the form `[{stamp:7.1f}s] {kind:<10} {message}`, where `stamp` is seconds since the log started. The kind is padded to ten characters so the messages line up. The kinds the trainers use are `"rollout"`, `"evolution"`, `"curriculum"`, `"record"` and `"info"`. When a `capacity` was given and the list grows past it, the oldest entries are dropped.

Example line: `[   12.4s] curriculum promoted to stage 1: 3 opponents`.

#### `tail(count=20)`

```python
def tail(self, count: int = 20) -> list[str]:
```

The most recent `count` events. `Session.training_events` calls this with 14 for the dashboard.

### `Stage`

```python
@dataclass
class Stage:
```

One lesson of a curriculum.

| Field | Default | Meaning |
| --- | --- | --- |
| `name` | required | A label for events and charts (`"survive"`, `"beat 3"`, `"generalise"`) |
| `opponents` | required | Voting opponents in every game of the stage; the learner's copies are added on top |
| `overrides` | `{}` | Dotted `SimulationConfig` overrides applied to every game of the stage, e.g. `{"gamemaker_enabled": False}` |
| `variants` | `()` | Override sets one of which is picked at random per training episode (the generalisation lesson) |
| `metric` | `"win_rate"` | What promotion is judged on: `"win_rate"`, `"survival"` (share of the game the copies stayed alive), `"kills"` (per learner copy per game, copies included), `"hunt_rate"` (share of games in which a copy killed anyone, copies included), `"loot_rate"` (share of games in which a copy picked up loot or healed) or `"score"` |
| `threshold` | `0.5` | Promote when the last `window` iterations of that metric average at least this |
| `learners` | `None` | Learner copies in every game of this stage; `None` keeps the trainer's own `learners_per_game`. The hunting lessons set this lower, so a kill made by one copy is not diluted across six copies competing for it |
| `chance` | `None` | The share of games a brain that is not trying reaches by luck on this lesson's metric, for the significance test: `None` computes it from the roster for `win_rate` and leaves the other metrics on their point bar; the hunting lessons carry `hunt_chance` (0.03) and the loot lesson `loot_chance` (`LOOT_CHANCE`) (since 0.10.2) |

### `stage_learners(curriculum, default)`

```python
def stage_learners(curriculum, default: int) -> int:
```

How many learner copies the current stage plays: the current lesson's own `learners` when it sets one, else `default` (the trainer's `learners_per_game`). Without a curriculum at all, `default`. Every trainer's `_learner_ids()` calls this instead of reading `learners_per_game` directly, so a hunting lesson with `learners=1` plays one learner copy per game even though the trainer's own setting is 6.

### `inputs_named(*names)` and `actions_named(*names)`

```python
def inputs_named(*names: str) -> tuple[int, ...]:
def actions_named(*names: str) -> tuple[int, ...]:
```

Turn perception input names or menu action names into the index tuples `Stage.overrides` needs for `neural.input_mask` and `neural.action_mask`. `inputs_named("thirst", "hunger")` is `tuple(VECTOR_NAMES.index(name) for name in names)`; `actions_named` does the same lookup against `MENU_NAMES`. `list.index` raises `ValueError` on a name that is not in the vector or the menu, so a typo in a lesson definition fails immediately and loudly, at the point the lesson is built, rather than silently masking the wrong input. `CurriculumConfig.lessons()` uses both to name its masks in words (`"thirst"`, `"hunt"`) instead of bare numbers, so a change to the perception vector's layout cannot silently shift what a lesson hides.

### `apply_overrides(config, overrides)`, `stage_config(base, stage, learners)`, `episode_config(config, stage, seed)`

`apply_overrides` copies a config with dotted overrides applied through its dictionary form (`to_dict`, set the keys, `from_dict`; the all-off `extensions` block that `to_dict` leaves out is added back first, so `extensions.*` works), so nested settings (`neural.hidden_layers`) and enums given as strings (`layout: "cornucopia"`, `shape: "round"`) both work. `stage_config` is the config every game of a stage is played on: `num_players = min(learners if stage.learners is None else stage.learners, 24) + stage.opponents`, then the stage's overrides. The stage's own `learners` (when it sets one) takes over from the `learners` argument the caller passed in, which is how a hunting lesson can shrink the roster to fewer learner copies than the trainer's default. `episode_config` is the config of one training episode: the stage config with one of the stage's `variants` chosen by `np.random.default_rng(seed)`, so the same seed always gives the same rules; a stage without variants returns the config itself. Validation games never go through `episode_config`.

### `CurriculumConfig`

```python
@dataclass
class CurriculumConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `enabled` | `True` | Whether the curriculum is on |
| `opponents` | `(1, 3, 7, 11, 23)` | Opponents per stage (the learner's own copies are added on top) |
| `stages` | `None` | Explicit lessons; when given they replace the `opponents` ladder |
| `promote_on` | `"win_rate"` | What promotion is judged on: `"win_rate"` (the learner must actually win games) or `"score"` |
| `win_threshold` | `0.5` | With `promote_on="win_rate"`, promote when the last `window` win rates average at least this (a majority of games) |
| `threshold` | `3.0` | With `promote_on="score"`, promote when the last `window` mean scores average at least this |
| `window` | `5` | Iterations averaged for the promotion test |
| `learners` | `1` | Learner copies per game, for the chance of winning by luck; every trainer sets it from its `learners_per_game`, and a lesson's own `learners` wins when it sets one (since 0.10.0) |
| `games_per_iteration` | `6` | Validation games per iteration, so a window of win rates reads back as a win count; every trainer sets it from its `validation_games` (since 0.10.1) |
| `alpha` | `0.01` | The significance level of every win-rate lesson: the window's wins must be a count luck alone reaches with probability at most this (`significant_wins`), and so must the confirmation batch. `None` judges by `win_threshold` as written, the rule before 0.10.1, which luck could pass (since 0.10.1) |
| `confirmation_games` | `60` | Fresh games, on new seeds, played by the trainer when a window passes; the promotion stands only when they pass the same test. `0` promotes on the window alone (since 0.10.1) |
| `max_iterations_per_stage` | `0` | The lesson's patience: promote anyway after this many iterations in a stage, and record the lesson as failed; `0` means never (the learner must earn every promotion). The runner's `--lesson-patience` flag sets it |
| `margin` | `0.03` | The effect-size margin of the last win lesson the curriculum judges (`beat 23` under the lesson curricula, `beat 11` on the plain ladder, where `beat 23` is the final stage the win criterion judges): its window and its batch are tested against chance plus this rather than chance, so the top of the ladder asks what the win criterion asks. Every other lesson is unchanged; `0` is the rule to 0.10.3. The runner's `--margin` sets it (since 0.11.0) |
| `spend_alpha` | `True` | Alpha spending: the k-th confirmation attempt since the lesson was entered is judged at `alpha / (k (k + 1))` (`spent_alpha`), so any number of attempts together stays below `alpha`. `False` judges every attempt at `alpha`, the rule to 0.10.3. The runner's `--no-spend-alpha` turns it off (since 0.11.0) |
| `bars` | `{}` | Plain-rate bars by lesson name, e.g. `{"beat 1": 0.6}`: the named lesson needs `ceil(rate x games)` counted games in its window and in its batch, with no significance test (the p-value is still recorded for the ledger); on a survival lesson the rate replaces the bar. The runner's `--lesson-bar` sets it (since 0.11.0) |

#### `luck_chance(opponents, learners=1)`, `binomial_tail(games, chance, wins)`, `significant_wins(games, chance, alpha)` (module functions)

The arithmetic behind every counted bar since 0.10.1. `luck_chance` is the chance of winning one game by luck alone: with L learner copies among N opponents, L / (N + L), because a game is won when any copy is the victor (1 / 24 for one learner against 23). `binomial_tail` is the probability of at least `wins` wins in `games` games at that chance, summed exactly from the binomial coefficients. `significant_wins` is the fewest wins in `games` games that luck reaches with probability at most `alpha`: at one percent, one learner among 23 must win 5 of 30 window games and 8 of 60 confirmation games; against 7 opponents 9 of 30; against one, 22 of 30. When no count is significant (too few games) it returns `games + 1`, unreachable by design.

Two more since 0.11.0. `spent_alpha(alpha, attempt, spend=True)` is the level the `attempt`-th confirmation batch on one lesson is judged at: `alpha / (k (k + 1))`, so the first attempt gets `alpha / 2`, the second `alpha / 6`, the third `alpha / 12`, and the shares sum to `alpha` however many attempts there are (1/2 + 1/6 + 1/12 + ... = 1). Experiment 5's write-up ([../results/frontier/paper.md](../results/frontier/paper.md), section 5) found that a per-batch level alone let a lesson retried for thousands of iterations be passed by luck eventually, which is what this closes; with `spend=False` every attempt is judged at `alpha`. At one learner among 23 the batch needs 8 of 60 on the first attempt, 9 on the second and third, 10 on the fourth and fifth. `games_for_power(null_rate, target_rate, alpha, power=0.8)` is the power calculation behind the runner's `--target-rate`: the smallest batch size `n` at which a learner whose true rate is `target_rate` wins `significant_wins(n, null_rate, alpha)` of `n` games with probability at least `power` (checked with `binomial_tail`). It searches upward from one game and stops at 1,000, because the exact binomial overflows a float past that; a target at or below the null rate, or one no batch of a thousand games can detect, raises `ValueError`.

Why: 0.10.0 trains one learner per game, and a fixed bar of half the games was a coin flip against one opponent and six times chance against the full field (the imitation champion measured solo won 1 of 75). The 0.10.0 cap at twice chance was no better: a learner at chance passed 13 percent of the windows it was checked on, and the window is checked every iteration, so it would have graduated every lesson by luck within a thousand iterations. The significance test with a confirmation batch makes passing by luck about one chance in a hundred per attempt, and an attempt costs a fresh window.

#### `CONFIRMATION_FLAGS`, `count_confirmations(results, metric)`, `run_confirmation(curriculum, play, stats, events, seed) -> bool` (module functions)

`CONFIRMATION_FLAGS` maps a lesson metric to the per-game flag an episode result carries (`learner_won`, `learner_hunted`, `learner_looted`) and `count_confirmations(results, metric, ticks_per_game)` scores a batch: the results that carry the flag, or for `survival` the mean share of the game the learner copies survived; every trainer's `play_confirmation` uses it. `run_confirmation` is the step every trainer takes when `observe` leaves `pending_confirmation` set: play `confirmation_games` fresh games through the trainer's own `play(games, seed, metric)` (greedy, on seeds past the validation ones, counted on the lesson's metric), judge them with `confirm`, write the result into the learning row as `extra["confirmation"]` and into the event log (`confirmation on beat 7: 11 of 60 games won (needed 9, p = 0.000381, alpha 0.005): promotion stands`; the `alpha` is the level the attempt was judged at (since 0.11.0), left out on a survival lesson or under a plain-rate override), and return whether the promotion stands.

#### `VOTING_BASELINE` (module constant)

The voting brain's own level on every non-win lesson, and since 0.10.3 that lesson's bar (the user's decision: the teacher is the baseline), measured with one learner per game over 100 seeded games (seeds 16 to 115): `survive` 0.93 and `survive the rules` 0.95 (the mean survival share alone; every death dehydration; a random brain 0.22 and 0.29), `recover` 1.0 (alone with sponsors it picks up loot or heals in every game; a random brain in 0.42), `hunt 1 passive` 0.44 and `hunt 1 aggressive` 0.25 (the share of games with a kill against one such voter on the 60-by-60 arena; the old bar of 0.5 asked more of a learner than the teacher does, and twice as much against the aggressive one). The measurement script is not in the repository; the numbers are reproduced by one tribute of each brain on each lesson's config over those seeds.

#### `lessons(win_threshold=0.5, survival_threshold=0.93, rules_survival_threshold=0.95, window=5, masked=False, combat=False, hunt_threshold=0.44, hunt_aggressive_threshold=0.25, hunt_arena=60, hunt_learners=None, loot_threshold=1.0, fine=False, hunt_chance=0.03, loot_chance=LOOT_CHANCE)` (classmethod)

The non-win bars default to `VOTING_BASELINE`; `hunt_threshold` is the passive hunting lesson's and `hunt_aggressive_threshold` the aggressive one's (since 0.10.3; one bar of 0.5 served both before). Until 0.10.2 the survival bars were 0.6 and 0.3, measured on six copies that fought each other once the circle drove them together. `hunt_chance` and `loot_chance` are the shares of games a random brain reaches by luck on the hunting and loot lessons, set on those stages as `chance` so their windows are judged against luck like the win lessons: a random brain killed the passive opponent in 0 of 100 games (0.03 is the most it could be at 95 percent confidence), and its successful loot rate alone with sponsors is `LOOT_CHANCE` = 0.42 (42 of 100 games, seeds 16 to 115: parachutes land beside a lone tribute and a random pick-up on a stocked cell works), so the loot window asks about 20 of 30 games rather than the floor of 15.

The lesson curriculum: survive first, then the arena rules, then win against a growing field, then generalise. With the defaults that is eight `Stage`s: `survive` (0 opponents, circle and sponsors off, promoted on a survival share of at least 0.93, the voting brain's own), `survive the rules` (0 opponents, circle and sponsors on, survival share of at least 0.95), `beat 1`, `beat 3`, `beat 7`, `beat 11`, `beat 23` (wins), and `generalise` (23 opponents with one of five variants per episode: cornucopia layout, ring layout, round arena, circle off, sponsors off; wins). The reason is in [../research/README.md](../research/README.md): every cold start of the first full experiment died of thirst before it met its single opponent. The two survival bars are measured, not chosen (`VOTING_BASELINE`): the voting brain alone survives 0.93 and 0.95 of a game, so the bars ask a learner to survive as long as the teacher does. Until 0.10.2 they were 0.6 and 0.3, measured on six copies that fought each other once the circle drove them together.

With `masked=True` every lesson except `generalise` also carries `neural.input_mask` and `neural.action_mask` overrides, a feature curriculum: the network starts by seeing only needs, terrain, water and grass, and choosing only rest, drink, eat, hunt and the moves; `survive the rules` adds the arena inputs (the circle and the day); the `beat` and hunting lessons add the body, loot, threat and field inputs and allow every action; `generalise` removes the masks. The input and action groups are built by name (`inputs_named("thirst", "hunger", "health")` and the like, resolved against `VECTOR_NAMES` and `MENU_NAMES`; see above), not by index range, so a change to the perception vector's layout cannot silently shift what a lesson hides. Hidden inputs are constant (their neutral value), so their weights stop mattering to the fitness and evolution searches a far smaller space on the early lessons.

With `fine=True`, the single `survive` lesson splits into three narrower ones instead: `hydrate` (a thousand-day hunger clock switches hunger off, so the only lesson is finding water; judged on survival at `survival_threshold`), `feed` (hunger is back, and eat and hunt join the menu and the view; judged on survival at `survival_threshold`), and `recover` (loot, medkits, weapon and reach join the view, pick up and heal join the menu, and sponsors drop parachutes; judged on `loot_rate`, the share of games in which a copy picked something up or used a medkit, against `loot_threshold`). Each lesson, with `masked=True`, sees and can act on only what it is being taught; `recover`'s legality mask (see [../config.md](../config.md)) means picking up or healing is only ever offered when it can succeed, so a positive `loot_rate` is a measure of the network finding and using loot, not of it mashing a button that happens to work sometimes.

With `combat=True`, two hunting lessons sit between `survive the rules` and `beat 1`: `hunt 1 passive` (one voting opponent with aggression 0 and caution 1, so it flees and never attacks) and `hunt 1 aggressive` (aggression 1, caution 0). Both are played on a `hunt_arena` by `hunt_arena` arena (default 60 by 60, much smaller than the 120 by 120 default map), so the lesson is a lesson in fighting rather than in searching a huge map for one tribute that runs away, and both are judged on `hunt_rate` against `hunt_threshold`, not on kills per copy: `hunt_rate` is the share of games in which any learner copy killed anyone, copies included, since copies fighting each other is still learning to hunt. Kills per copy cannot reliably clear a bar of 0.5 against one opponent shared by six copies (0.17 at most if only the opponent may be killed), which is why the first combat run's learners sat on this lesson for 3,000 iterations before the metric changed to `hunt_rate`. The opponents' genes travel as the `voting_genes` config override; `opponent_kills` (see [reinforce.md](reinforce.md)) keeps the count of voting opponents killed separately, for anyone who wants that narrower number. `hunt_learners`, when set, becomes the hunting lessons' `Stage.learners`, so fewer learner copies compete for the same kill; `None` keeps the trainer's own `learners_per_game`.

Design reasoning: the zombie video's ladder was 1, 2, 4, 8, 16 zombies. This arena has 24 tributes by default, and the learner keeps 6 copies of itself in every game, so the ladder here is 1, 3, 7, 11 and 23 opponents. The last stage is the full default roster of 23 opponents. Judging on wins rather than score means a stage is cleared only when the learner beats that field, not when it collects points while losing. The default of no timeout means a learner that never wins stays on stage 0; that is a result, not a failure of the curriculum.

### `Curriculum`

```python
class Curriculum:
```

Tracks the current stage and decides when to promote.

#### `__init__(config)`

```python
def __init__(self, config: CurriculumConfig) -> None:
```

Starts at `stage = 0` with `iterations_in_stage = 0` and an empty `recent` list. `recent` holds the judged metric of the recent iterations in this stage: whatever the current `Stage.metric` names. Also starts `failed = []`, the names of lessons that were promoted past on patience alone rather than earned, `last_promotion_forced = False`, which the trainer's event text reads right after a call to `observe` to say whether a promotion was earned or forced, and `attempts = 0`, the confirmation batches played since the current lesson was entered, which alpha spending counts (since 0.11.0; it is reset by every promotion, and only by a promotion, so a test that sets `stage` by hand keeps the count).

#### `stages` (property), `stage_spec` (property), `describe()`

`stages` is the tuple of lessons: `config.stages` when given, else one `Stage("beat N", N)` per entry of `config.opponents`, judged on wins with `win_threshold` (or on score with `threshold` when `promote_on="score"`). A stage's `threshold` is the bar only for the non-win metrics and for win-rate stages without a significance level; with `alpha` set, a win-rate stage's bar is the significant count (`chance(stage)`, `significant_wins`). `stage_spec` is the current lesson, the last one when the curriculum is off, clamped at the end. `describe()` is `"beat 7 (7 opponents)"` for events.

#### `opponents` (property)

```python
@property
def opponents(self) -> int:
```

Opponents in the current stage: `stage_spec.opponents`. When the curriculum is off that is the last lesson's count (the hardest stage), and a stage index past the end still reads the last lesson.

#### `finished` (property)

```python
@property
def finished(self) -> bool:
```

`True` when the curriculum is off or `stage` is the last index of `stages`. A finished curriculum never promotes again. The method comparison reads this to decide whether a variant is at the final stage before it tests the win criterion.

#### `chance(stage=None)`, `margin(stage)`, `bar(stage)`, `needed(stage, games, alpha)`, `confirm(wins, games)`

`chance` is the share of games a lesson's metric reaches by luck: the stage's own `chance` when it carries one (the hunting and loot lessons), else for `win_rate` the learner copies against the stage's opponents (`luck_chance`), else `None`, which leaves the lesson on its point bar (the survival lessons). Three small helpers since 0.11.0 keep the window and the batch on the same arithmetic. `margin(stage)` is the margin a lesson's null rate carries: `config.margin` on the last win lesson with opponents among the stages the curriculum judges (every stage but the final one, which the win criterion judges), `0` everywhere else. `bar(stage)` is the plain bar of a lesson judged on a mean: its entry in `config.bars` by name, else its `threshold`. `needed(stage, games, alpha)` is the count a counted lesson must reach in `games` games: `ceil(rate x games)` when the lesson has an override in `config.bars`, else `significant_wins(games, chance + margin, alpha)` raised to the lesson's floor (`ceil(threshold x games)`) on the hunt and loot lessons; `alpha` `None` asks for nothing beyond the floor.

`confirm(value, games)` judges a confirmation batch. It first adds one to `attempts`. On a counted lesson the level is `spent_alpha(alpha, attempts, spend_alpha)` (`None` under an override or without a significance level), the count is `needed(stage, games, level)`, the promotion stands when `value` (the games that counted) reaches it, and the p-value is `binomial_tail` against the null rate the test used (luck plus the margin where it applies); on a survival lesson the promotion stands when `value` (the batch's mean survival share) reaches `bar(stage)` (since 0.10.3), with no level and no p-value. Either way `pending_confirmation` is cleared and `last_confirmation` records the stage, the metric, the value, the games, what was needed, the p-value (`None` for survival), `alpha` (the level used, `None` for survival and under an override) and whether it passed. A promotion resets `attempts`. Returns `True` when promoted.

#### `observe(mean_score, win_rate=0.0, survival=0.0, kills=0.0, hunts=0.0, loots=0.0)`

```python
def observe(
    self,
    mean_score: float,
    win_rate: float = 0.0,
    survival: float = 0.0,
    kills: float = 0.0,
    hunts: float = 0.0,
    loots: float = 0.0,
) -> bool:
```

Records one iteration's mean score, win rate, survival share (ticks survived divided by `ticks_per_game`, 0 to 1), kills per learner copy, hunt rate and loot rate. Returns `True` when the learner is promoted. Since 0.10.1 a win-rate lesson with a significance level is judged on the window's win count: the window's games are `window x games_per_iteration`, the chance is `chance(stage)`, the wins are read back from the window's mean win rate, and the window passes when they reach `significant_wins`. A passed window does not promote by itself when `confirmation_games` is set: it sets `pending_confirmation`, clears the window (it is spent either way) and returns `False`; the trainer then plays the batch and calls `confirm`. The patience still forces a promotion on its own. The rule for the other metrics and for `alpha=None`: Since 0.10.0 it also stores `last_judged = (metric, value, bar)`, the lesson's metric name, this iteration's value of it and the bar, which the trainers copy onto the `IterationStats` as `judged_metric`, `judged` and `judged_bar`; before the first observation, and on the final lesson (judged by the win criterion, not here), it is `("", None, None)`.

1. If `finished`, return `False` without counting anything.
2. Add one to `iterations_in_stage`. Look up the current lesson's `judged` value from `{"win_rate": win_rate, "survival": survival, "kills": kills, "hunt_rate": hunts, "loot_rate": loots, "score": mean_score}[stage.metric]`, append it to `recent`, and keep only the last `window` entries.
3. On a counted lesson (one with a luck rate, `chance(stage)` not `None`: wins, and the hunting and loot lessons, with `alpha` set; or, since 0.11.0, any non-survival lesson with an override in `bars`), `good_enough` is true when `recent` is full and its count, read back as `round(mean x entries x games_per_iteration)`, reaches `needed(stage, window x games_per_iteration, alpha)`: the override's `ceil(rate x games)`, or `significant_wins` against chance plus the margin (the margin only on the last win lesson the curriculum judges), raised to the lesson's own bar as a floor for the hunting and loot lessons; the judged bar is that count as a rate. Otherwise `good_enough` is true when `recent` has at least `window` entries and their mean is at least `bar(stage)` (the lesson's `threshold`, or its override by name; for the classic ladder that is `win_threshold`, or `threshold` when judging on score).
4. `timed_out` is true when `max_iterations_per_stage` is greater than 0 and `iterations_in_stage` has reached it. With the default `0` it is never true.
5. `last_promotion_forced` is set to `timed_out and not good_enough`: a promotion that would not have happened on the metric alone. When it is true, the lesson's name is appended to `failed`.
6. On a tested lesson (a counted one, or a survival lesson since 0.10.3) with `confirmation_games` set, a `good_enough` window does not promote here: `pending_confirmation` is set, `recent` is cleared (the window is spent either way), and `False` is returned; the trainer plays the batch and `confirm` decides. If the patience ran out in the same iteration the batch is still played, and a failed batch then promotes as forced (a promotion is never marked earned without a confirmation).
7. Otherwise, if `good_enough` or `timed_out`, add one to `stage`, reset `iterations_in_stage` to 0, `recent` to empty and `attempts` to 0, and return `True`.

The metrics that are not being judged are ignored: passing `hunts` and `loots` on every call costs nothing on a lesson judged on wins, because the lookup only ever reads the one key `stage.metric` names. With the default ladder, `mean_score`, `survival`, `hunts` and `loots` play no part in promotion; in a survival lesson, wins play no part; and so on for every lesson and every metric it does not use.

Worked example with `opponents=(1, 3, 7)`, `win_threshold=0.5`, `window=2`, `max_iterations_per_stage=4` (the settings `tests/test_methods.py` uses):

| Call | `recent` after | `iterations_in_stage` | Result |
| --- | --- | --- | --- |
| `observe(0.0, win_rate=0.0)` | `[0.0]` | 1 | `False` (only one entry in the window) |
| `observe(0.0, win_rate=1.0)` | `[0.0, 1.0]`, mean 0.5 | 2 | `True`, now 3 opponents |
| `observe(9.0, win_rate=0.0)` three times | `[0.0, 0.0]` | 3 | `False` each time; the high score is ignored |
| `observe(9.0, win_rate=0.0)` | `[0.0, 0.0]` | 4 | `True` by timeout, now 7 opponents, `finished`, `last_promotion_forced = True`, `"beat 1"` appended to `failed` |

Two more cases from the same test. With `max_iterations_per_stage=0`, fifty calls of `observe(0.0, win_rate=0.0)` never promote. With `promote_on="score"`, `threshold=1.0` and `window=1`, one call of `observe(2.0, win_rate=0.0)` promotes at once (`last_promotion_forced` stays `False`, since it was earned).

Who passes what:

| Trainer | Call after each iteration |
| --- | --- |
| `ReinforceTrainer`, `PPOTrainer` | `observe(mean_score, val_win_rate, survival, kills, hunts, loots)` when `validation_games > 0`, else with `win_rate` in place of `val_win_rate`; `survival` is the training games' mean ticks over `ticks_per_game` |
| `NeatTrainer` | The same rule with its own `validation_games` |
| `GeneticTrainer` | The same rule with its own `validation_games` |
| `ImitationTrainer` | Never calls `observe` |

Every caller logs a `"curriculum"` event with `describe()` when `observe` returns `True`, appending `" (patience ran out)"` when `last_promotion_forced` is true, so the run's `events.txt` distinguishes an earned promotion from one the patience cap forced through. Right after a forced promotion, `curriculum.failed` holds the name of every lesson left this way so far in the run; a trainer that never sets `max_iterations_per_stage` above 0 never populates it. Every caller also rebuilds its config with `stage_config` at the start of the next iteration. Note that the thresholds are compared directly with the mean of the window; there is no per-stage scaling in the code.

### `SystemMonitor`

```python
class SystemMonitor:
```

CPU, memory and GPU readings for the dashboard.

#### `__init__()`

```python
def __init__(self) -> None:
```

Tries to import `psutil` once. If it is there, it is kept as `self.psutil` and `psutil.cpu_percent(interval=None)` is called once to prime the counter, because the first call always returns 0. If the import fails, `self.psutil` is `None`.

#### `read()`

```python
def read(self) -> dict:
```

The current readings, always with the same four keys:

| Key | With psutil | Without psutil |
| --- | --- | --- |
| `cpu_percent` | `psutil.cpu_percent(interval=None)` as a float | `0.0` |
| `memory_mb` | This process's resident memory in megabytes | `0.0` |
| `memory_percent` | System memory in use, percent | `0.0` |
| `gpu` | `"not used (numpy on the CPU)"` | the same |

The `gpu` value is a fixed string. Everything in this project runs in numpy on the CPU.

### `champion_key(stage, val_win_rate, val_score)`

```python
def champion_key(stage: int, val_win_rate: float, val_score: float) -> tuple[int, float, float]:
```

The order in which every trainer compares candidate champions: the tuple `(stage, val_win_rate, val_score)`. Python compares tuples element by element, so the curriculum stage decides first, then the validation win rate, then the validation score. A validation score against one opponent is not comparable with one against seven, which is why the stage comes first: a policy from an easier rung can never displace one that played at a harder rung. REINFORCE and PPO, the genetic algorithm and NEAT all pick their champion with this key; imitation has no curriculum and keeps its lowest-validation-loss epoch.

### `LearnerSpec`

```python
@dataclass
class LearnerSpec:
```

How to rebuild a learner brain in a worker process: its kind and its genome.

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `kind` | `str` | required | `"neural"` (a `NeuralBrain` genome array), `"neat"` (a NEAT genome dictionary), `"voting"` (eight genes) or `"blocks"` (a block program dictionary, since 0.10.0) |
| `genome` | `Any` | required | The genome: a flat array for neural, a dict for NEAT and blocks, eight genes for voting |
| `neural` | `NeuralConfig | None` | `None` | The neural architecture (neural only) |

Every trainer has `learner_spec()` (the current learner) and `champion_spec()` (the best so far), both returning one of these. The method comparison keeps `champion_spec()` of every variant for its tournament.

### `build_learner(spec, chaos, rng)`

```python
def build_learner(spec: LearnerSpec, chaos: float, rng: np.random.Generator) -> Brain:
```

Builds the brain a spec describes:

- `kind == "neat"`: `NeatBrain(NeatGenome.from_dict(spec.genome), chaos=chaos)`.
- `kind == "voting"`: `VotingBrain(chaos=chaos, genome=np.asarray(spec.genome, dtype=float))`.
- anything else: `NeuralBrain(chaos=chaos, config=spec.neural, rng=rng)` with `set_genome(spec.genome)`.

The NEAT and voting imports happen inside the function to avoid an import cycle. `play_rl_episode` in [reinforce.md](reinforce.md) calls this for every learner slot, with chaos 1.0 while training and 0.0 while validating.

### `learner_ids(num_players, learners)`

```python
def learner_ids(num_players: int, learners: int) -> list[int]:
```

Evenly spreads learner slots across the roster, so learners are not all neighbours on the starting podiums. `count = max(1, min(learners, num_players))`, and slot `i` is `int(i * num_players / count)`.

| `num_players` | `learners` | Result |
| --- | --- | --- |
| 24 | 6 | `[0, 4, 8, 12, 16, 20]` |
| 7 | 6 | `[0, 1, 2, 3, 4, 5]` |
| 24 | 1 | `[0]` |
| 4 | 6 | `[0, 1, 2, 3]` |

Every trainer's `_learner_ids()` calls this with its own `learners_per_game`. The tournament in `research/comparison.py` calls it directly.

### `validation_seeds(base, games, iteration, rotate)`

```python
def validation_seeds(base: int, games: int, iteration: int, rotate: bool) -> list[int]:
```

The seeds of one iteration's validation games. With `rotate=False` they are the fixed seeds of the 0.10 rules, `base + i` for `i < games`, the same every iteration. With `rotate=True` (every trainer's default since 0.11.0) each iteration gets its own block: `base + 10_000_000 + iteration * games + i`.

**Why it exists.** Experiment 5's baseline (docs/results/frontier/paper.md, section 5) passed 53 windows on the fixed validation seeds while the confirmation batches, played on fresh seeds, kept failing: the learner had learned those six games rather than the game. Rotating the seeds makes the validation window itself a measurement on games the learner has not seen.

**Why that offset.** Three seed ranges hang off `validation_seed`: the retention panel replays `base + 1000` onward, the confirmation batches start at `base + 100_000` and step by `1000` per batch (times the learner count in REINFORCE), and a rotated range starting at `base` would reach both within a few hundred iterations. `base + 10_000_000` sits above two hundred batches of ten learners (`base + 2_100_000`), so no validation seed is ever replayed as a retention or confirmation game; `tests/test_validation_seeds.py` checks that for 20,000 iterations of up to ten games.

| `base` | `games` | `iteration` | `rotate` | Result |
| --- | --- | --- | --- | --- |
| 90000 | 6 | 0 | `False` | `[90000, ..., 90005]` |
| 90000 | 6 | 7 | `False` | `[90000, ..., 90005]` |
| 90000 | 6 | 0 | `True` | `[10090000, ..., 10090005]` |
| 90000 | 6 | 1 | `True` | `[10090006, ..., 10090011]` |

Every trainer calls it with its own `validation_seed`, `validation_games`, iteration counter (`epoch` or `generation`) and `rotate_validation` switch: `ReinforceTrainer.step_epoch` (and so PPO), `ImitationTrainer._validate`, `GeneticTrainer.validate_with_wins` in both modes, and `NeatTrainer.validate`. The retention and confirmation seeds do not go through it.
### `run_jobs(function, jobs, workers, on_progress=None, stall_seconds=STALL_SECONDS) -> list`

```python
def run_jobs(function, jobs, workers, on_progress=None, stall_seconds=STALL_SECONDS) -> list:
```

Every batch of games in the project goes through this one function: the trainers' rollouts and validation games, the runner's spreadsheets, the retention panel, the method comparison's tournament and the two replay scripts. It calls `function(job)` for every job and returns the results in job order.

**The problem it solves.** Until 0.12.0 every one of those sites opened its own `ProcessPoolExecutor`, used it for one batch and closed it. With `spawn` (the start method on macOS and Windows) a new worker is a fresh Python interpreter that has to import numpy and the whole package before it can play, so starting six workers cost about 1.5 to 1.9 seconds, and a training iteration did it twice (rollout, then validation) out of about 5.7 seconds. Measured on this machine with the package imported: 1.50 s per fresh pool before, under a millisecond per `run_jobs` call after the first (0.5 to 0.9 ms for six trivial jobs on six workers, median of 20 calls, in both 0.12.0 and 0.12.1).

**The design.** A module table `_POOLS` holds one `ProcessPoolExecutor` per worker count, made on first use by `_pool(workers)` and kept for the life of the process. `workers <= 1` or a single job is a plain loop in the calling process. Otherwise every job is submitted as its own future (`pool.submit`), and `_collect` waits on the set of futures with `concurrent.futures.wait(..., return_when=FIRST_COMPLETED, timeout=stall_seconds)`: each time the wait returns, the finished futures are checked with `result()` (which is where a job's own exception, or a dead worker's `BrokenProcessPool`, surfaces) and `on_progress(done, total)` is called once per finished job. The results are read back from the futures in submission order, so a job that finished first still lands in its own slot. A different worker count gets its own pool and the old one stays until shutdown; a process uses at most a handful of counts, so that is at most a handful of pools. `shutdown_pools` runs when the interpreter exits, through `threading._register_atexit` rather than `atexit.register`: CPython runs `threading._shutdown` before the `atexit` handlers, and `concurrent.futures` has its own hook there that joins every pool's manager thread, which waits for every in-flight job to return. An `atexit` handler would therefore run only after a hung job had finished, and never for a worker stuck in C code. The threading hooks run in reverse registration order and `concurrent.futures.process` registered its hook when it was imported, so ours runs first and terminates the workers before that join. The reviewer's probe showed the difference: a warm two-worker pool with two 25 s jobs and `sys.exit(0)` took 26 s to exit with `atexit`, 1 s with the threading hook (the lane's own probe, the test's child with two 30 s jobs: 32 s against 11 s, one run each); `tests/test_worker_pool.py` now runs that child with two 30 s jobs and the default ten-second wait, and requires it gone in under 16 s.

**Thread safety.** `_pool`, `_discard` and `_record_workers` hold a module lock (`_LOCK`) while they look in the table and change it, or read it to write the registry. `_discard(workers, pool, wait_seconds)` takes the pool it is discarding and removes it from the table only while it is still the entry: when thread A has already discarded the shared pool and made a fresh one for its retry, thread B's later failure on the old pool (its futures come back `BrokenProcessPool` once A terminated the workers) must not pop A's fresh pool and shut it down under A's retry, which was observed in review before this check (A's one retry ran on a pool B was closing, and B's `_close` sat ten seconds in `join` on A's workers). Two tests cover it: a direct one that discards a stale pool twice and checks the current one is untouched, and a two-thread one in which thread A stalls twice (`stall_seconds=2`) while thread B runs short batches on the same pool; A gets `StalledBatch`, both of A's attempts stalled on a pool that was still the table's entry, and every batch B completed is correct. The dashboard runs training on one thread and can start a sweep on another; two threads asking for six workers at the same moment now share one pool instead of starting two (`tests/test_worker_pool.py` fires eight threads at once and checks one pool object comes back to all of them). One interaction is left as it is: when two threads share a pool and thread A's batch stalls or loses a worker, A's `_close` cancels thread B's queued futures too, so B's `future.result()` raises `concurrent.futures.CancelledError`, an ordinary exception that propagates to B without a retry. Likewise, if A discards the pool in the instant between B's `_pool` and B's first `submit`, B gets the executor's `RuntimeError` ("cannot schedule new futures after shutdown"). Both need a stall or a death while both threads have batches in flight. In the two-thread test B's killed batches came back as `BrokenProcessPool` (retried) or one of these two (not retried); a `CancelledError` branch that retries once without discarding, when the table's pool is no longer the one the batch ran on, is the next step if it is ever seen in practice.

**Why a long-lived worker is safe here.** A worker holds no state between jobs: every job tuple carries its own config, scenario, genome or `LearnerSpec`, learner slots, seed and flags (see `_run_episode_job` in [reinforce.md](reinforce.md)), and the game code has no module-level caches. So a policy updated between two batches is what the second batch plays, and the results of a batch do not depend on how many workers ran it or which worker took which job; `tests/test_worker_pool.py` checks both on real games.

**The failure rules.** None of them waits forever and none of them loops.

- *A dead worker.* When a worker dies (`concurrent.futures.process.BrokenProcessPool`: a crash, a kill, an `os._exit`), the pool is unusable, so it is discarded and the whole batch is run again once on a fresh pool. This covers a worker that died while idle between batches as well: the executor notices and the next `pool.submit` raises `BrokenProcessPool` before any job runs, which is why `_pool`, the submissions and `_record_workers` sit inside the `try` with the wait loop (`tests/test_worker_pool.py` kills one idle worker by pid and checks the next batch comes back right from a new pool). Results leave the function only when a whole batch has succeeded, so nothing is duplicated or dropped. A second death raises `BrokenProcessPool` to the caller with a message naming the batch size.
- *A stall.* When no job has finished for `stall_seconds` the batch is stalled. `STALL_SECONDS` is 600: a game takes seconds, and a 128-game batch on one worker takes under a minute per game, so ten minutes with nothing finishing is not a slow game but a worker that will never answer. On a stall `_stall_report` writes `results/diagnostics/stall_<timestamp>.txt` with the batch size, the worker count, the indices of the jobs that never came back, the worker pids, and every worker's Python traceback (see diagnostics below); then the workers are terminated through the executor's own process table, the pool is discarded, and the whole batch is retried once on a fresh pool. A second stall raises `StalledBatch` (a `RuntimeError`; the class is spelled `StalledBatchError` for the linter and `StalledBatch` is the same object) naming the report. `stall_seconds=None` switches the check off, and the sequential path never checks.
- *An ordinary exception.* A `ValueError` raised inside a job propagates unchanged the first time, with no retry, and the batch's futures are cancelled first, so the jobs still queued behind the failed one do not run on. The two or three jobs the executor had already handed to workers finish in the background; the pool stays healthy for the next batch.

**Diagnostics in the workers.** Every pool's workers run `_worker_setup` once at start (the executor's `initializer`). It registers `faulthandler` on `SIGUSR1` writing to `results/diagnostics/worker_<pid>.txt`, so `kill -USR1 <pid>` from a terminal, or the stall report from the parent, gets that worker's Python traceback even when it is stuck inside C code (numpy, a lock), which a Python-level signal handler could not do. A worker that exits cleanly removes its own empty file; a killed or stuck one leaves it. The parent registers the same handler to stderr at import, so `kill -USR1 <launcher pid>` shows where the launcher itself is; where stderr has no file descriptor (pythonw, some embedded or captured environments) that register fails, and the import swallows the error rather than fail the whole training package. In `_stall_report` a worker that dies between the `is_alive` check and the signal raises `ProcessLookupError` from `os.kill`; that is caught, since a dead worker has no traceback to give and the report must still be written. This is the tool for the stall the 0.12.0 benchmark saw and could not explain (six workers idle, the parent at 97 percent CPU inside `Generator.choice`): the stall check cannot see a parent stuck in its own code, because the parent is the one doing the checking, but SIGUSR1 to the parent now shows the traceback instead of a native stack.

**Parent death.** The same initializer starts a daemon thread (`_watch_parent`) that checks `os.getppid()` every half second and calls `os._exit(0)` the moment the parent is gone. A launcher killed by SIGTERM or SIGKILL skips `atexit`, so before 0.12.1 its workers were orphaned (fourteen of them in the benchmark); now they leave within about half a second. The parent's pid is passed through `initargs` rather than read in the worker, because a worker still importing the package when its parent dies has already been reparented by the time its initializer runs, and would otherwise guard the wrong pid forever (the test for this found exactly that case). Confirmed under `spawn`: `tests/test_worker_pool.py` runs a child launcher that opens a pool and `os._exit(1)`s, and polls its recorded worker pids until they are gone.

**The worker registry and `cleanup_workers.py`.** After every submission `_record_workers` writes the parent pid and every pool's live worker pids to `results/.workers/<parent pid>.json` (only when the set changed, so it is one small write per pool change, not per batch), and removes the file when the last pool is gone. [experiments/cleanup_workers.py](../experiments/cleanup_workers.md) reads that folder after a crash, terminates only the recorded pids whose parent is dead and whose command line still says `multiprocessing`, and removes the empty `worker_<pid>.txt` traceback files those workers left (a worker that exits through `_watch_parent`'s `os._exit` skips `atexit`, so it cannot tidy its own). Killing workers by name (`pkill -f python`, `pkill -f multiprocessing.spawn`) is forbidden in this project: it takes down every other Python process on the machine.

**Memory.** With workers that live for a whole run, anything a job left behind in its process would pile up. Nothing does: measured twice on a two-worker pool with six small jobs per batch, one worker's RSS went 121.1 MB to 121.1 MB over 200 batches in the first run and 113.0 MB to 112.4 MB (200 batches) to 108.8 MB (800 batches) in the second; the parent went 47.8 MB to 56.4 MB over 200 batches, and 46.2 MB to 55.6 MB (200) to 53.2 MB (800). The parent's first 9 MB is the interpreter's own warm-up and does not continue. The test asserts the pool count stays at one over 200 batches and that the same two worker processes ran every job.

### `shutdown_pools(wait_seconds=10)`

Closes every pool and empties the table. For each pool `_close` snapshots the worker processes, calls `shutdown(wait=False, cancel_futures=True)` so nothing new starts and queued jobs are dropped, waits at most `wait_seconds` in total for the running jobs to finish and the workers to exit on their own, and terminates whatever is still alive. So a hung job can hold a shutdown for `wait_seconds` and no longer, on an explicit call and on the interpreter-exit path alike: it is registered through `threading._register_atexit` (with the default ten seconds), which runs before `concurrent.futures` joins its manager threads (see the design paragraph above for why `atexit.register` would not have bounded the exit). Each pool is passed to `_discard` with its table key, so a pool another thread replaced in the meantime is still closed. Tests call it to start from a clean slate. The registry file under `results/.workers/` is removed once the last pool is gone.

### `STALL_SECONDS`, `RESULTS_DIR`, `StalledBatch`

`STALL_SECONDS` (600.0) is the default stall window, justified above. `RESULTS_DIR` (`Path("results")`, relative to the folder the launcher runs from) is where `diagnostics/` and `.workers/` are made; tests point it at a temporary folder. `StalledBatch` is the exception a batch that stalled twice raises; its message names the diagnostics file.

## How to use it / experiment

**Read the shared history of any trainer.**

```python
from hunger_games.config import SimulationConfig
from hunger_games.training import PPOConfig, PPOTrainer

trainer = PPOTrainer(SimulationConfig(width=60, height=60, max_days=4), PPOConfig(epochs=3, seed=0))
for _ in range(3):
    stats = trainer.step()
    print(stats.iteration, round(stats.mean_score, 2), round(stats.val_win_rate, 2), stats.opponents)
print(trainer.events.tail(5))
```

The same loop works for `ImitationTrainer`, `GeneticTrainer`, `NeatTrainer` and `ReinforceTrainer`, because `step()` returns the same `IterationStats`.

**Turn on the curriculum.**

```python
from hunger_games.training import Curriculum, CurriculumConfig, ReinforceTrainer, RLConfig

curriculum = Curriculum(CurriculumConfig(opponents=(1, 3, 7, 11, 23), win_threshold=0.5, window=5))
trainer = ReinforceTrainer(config, RLConfig(epochs=100, seed=0), curriculum=curriculum)
trainer.run()
print([s.opponents for s in trainer.learning_history])
```

Each trainer's `_apply_curriculum` resizes the roster before every iteration to `min(learners_per_game, 24) + curriculum.opponents` players. With one learner (the default since 0.10.0) the stages are games of 2, 4, 8, 12 and 24 tributes, the last being the real game; with the 0.9.0 default of 6 copies they were 7, 9, 13, 17 and 29. The `curriculum.png` chart in a run folder shows the ladder.

**Tune the promotion rule.** A lower `win_threshold` or a shorter `window` promotes sooner. `promote_on="score"` with `threshold` brings back the old score-based rule. `max_iterations_per_stage` is the lesson's patience, an optional safety net: set it above 0 and a stuck learner still moves on after that many iterations, with the lesson's name recorded in `curriculum.failed` and the promotion event marked `"(patience ran out)"`. Leave it at 0 when the point of the experiment is whether the learner can earn each stage.

**Use the lesson curriculum, masked and with combat.**

```python
from hunger_games.training import Curriculum, CurriculumConfig, ReinforceTrainer, RLConfig

lessons = CurriculumConfig.lessons(masked=True, combat=True, hunt_arena=60, hunt_learners=2, fine=True)
curriculum = Curriculum(lessons)
trainer = ReinforceTrainer(config, RLConfig(epochs=5000, retention_games=10, seed=0), curriculum=curriculum)
trainer.run()
print(curriculum.failed)
```

With `fine=True` the learner meets thirst before hunger before loot; with `masked=True` each of those lessons also hides every input it is not being taught, so early lessons search a far smaller weight space; with `combat=True` two hunting lessons on a small 60 by 60 arena sit before "beat 1", each played with `hunt_learners=2` learner copies instead of the trainer's default 6. `curriculum.failed` after the run lists any lesson that was only passed because its patience ran out.

**Rebuild a learner by hand.**

```python
import numpy as np
from hunger_games.training.common import build_learner

brain = build_learner(trainer.champion_spec(), chaos=0.0, rng=np.random.default_rng(0))
print(brain.describe())
```

**Watch the machine.** `SystemMonitor().read()` once a second gives the numbers the dashboard shows. `psutil` is a declared dependency (`psutil>=5` in `requirements.txt` and `pyproject.toml`), so after `pip install -r requirements.txt` the readings are real. The zeros in the "without psutil" column only appear in a stripped-down environment that skipped it; the dashboard keeps working either way.

## Gotchas

- `to_row()` drops `scores` and `extra` as fields but adds the extras back as `extra_*` keys. The per-episode scores are only in memory; `learning.json` has their mean and best.
- An `extra_*` column that is `null` in every row of `learning.json` comes back from pandas as object dtype holding `None`, not as floats; test it with `pd.isna`, not `np.isnan`. A mixed column (PPO's `extra_kl`: `null` on the first row, numbers after) is floats with NaN as before.
- Every trainer that applies the curriculum (genetic, neat, reinforce, ppo) passes the validation win rate to `observe` when it plays validation games, so all of them can be promoted by winning; with `validation_games=0` the training-game win rate is used instead.
- With the default `max_iterations_per_stage=0` there is no timeout at all. A learner that never wins half of its validation games stays on stage 0 for the whole run, and `finished` stays `False`. The method comparison's win criterion is only tested at the final stage, so such a variant runs its full iteration budget.
- The judged win rate comes from validation games when the trainer has any (`validation_games > 0`), else from training games. With `validation_games=2` a single win moves the window's mean by 0.1 (one of two games, averaged over five iterations), so the win rate is coarse. Raise `validation_games` for a steadier signal.
- The curriculum only counts when `finished` is false. With `enabled=False`, `opponents` is the last stage and `observe` always returns `False`.
- A curriculum object holds state. Make a fresh `Curriculum` for every trainer; sharing one between two trainers would let one promote the other.
- `IterationStats.opponents` defaults to 23, but the trainers always pass a value: the curriculum's `opponents`, or `num_players - 1` without a curriculum. `ImitationTrainer` always records `stage=0` and `num_players - 1` opponents, because it does not apply the curriculum to its roster.
- `learner_ids` never returns more slots than `num_players`. With a curriculum stage of 1 opponent and 6 learners the roster is 7 tributes, and all 6 learners play.
- `build_learner` builds neural learners with `NeuralBrain(...)` directly, not `create_brain`, so `config.endgame_instinct` does not apply to learners. Voting learners are built without the endgame flag too.
- `LearnerSpec.kind` is not validated. A typo such as `"nueral"` falls through to the neural branch, and a NEAT dictionary there raises inside `np.asarray` or `set_genome`.
- `EventLog` stamps are relative to when the log was created, which is when the trainer was created. A trainer that sits idle before `run()` has a gap at the start.
- `SystemMonitor.read()` measures `cpu_percent` since the previous call. Two calls in quick succession give a near-zero reading.
- `inputs_named` and `actions_named` raise `ValueError`, not a project-specific exception, when a name is missing; the message names the bad value but not which lesson called it, so a typo can take a moment to trace back through `lessons()`.
- `stage_config`'s `learners` argument is only a fallback. A `Stage` with `learners=2` always plays 2 learner copies for that lesson, however many the trainer's `learners_per_game` says, which is easy to forget when reading a run's `curriculum.png` (the opponent count is charted, not the learner count).
- `retention_panel` (see [retention.md](retention.md)) cannot replay a lesson whose `metric` is `"hunt_rate"` or `"loot_rate"`, because its judged-value lookup only covers `win_rate`, `survival`, `kills` and `score`; it raises `KeyError` if asked to.
- `CurriculumConfig.lessons(fine=True)`'s `"hydrate"` lesson sets `hunger_days=1000.0` to switch hunger off; that is a very long clock, not literally infinite, so an extremely long run could in principle still starve there.
- **The margin reaches one lesson.** `CurriculumConfig.margin` applies to the last win lesson with opponents among the stages the curriculum judges, which is `beat 23` under the lesson curricula but `beat 11` on the plain ladder (there `beat 23` is the final stage, judged by the comparison's criterion, which carries its own margin). `beat 1` to `beat 11` under the lessons keep the plain chance.
- **Alpha spending makes a retry cost more.** With `spend_alpha` on, a learner that fails its first batch needs 9 of 60 on the second attempt where the first needed 8 (one learner among 23), and the `needed` recorded in `last_confirmation` differs from attempt to attempt. Compare attempts by their recorded `alpha`, not by assuming one count per lesson.
- **`bars` matches lesson names exactly**, spaces included (`"beat 1"`, not `"beat1"`). The curriculum itself accepts any name silently; it is `MethodComparison._make_curriculum` that refuses a name no lesson has.
- **`games_for_power` stops at 1,000 games.** The exact binomial in `binomial_tail` overflows a float past about a thousand games, so a target just above the null rate raises `ValueError` rather than returning a very large batch.
- `run_jobs` keeps its worker processes alive until the interpreter exits or `shutdown_pools()` is called. A script that plays one batch and then does something memory-hungry still has those workers (about 120 MB each) in the background; call `shutdown_pools()` to let them go. The function passed in must be importable by name in a fresh process (a top-level function, not a lambda or a method), as it always had to be for `ProcessPoolExecutor`.
- A `BrokenProcessPool` means the batch was already tried twice. The second attempt replays every job, so a job that kills its worker deterministically (an `os._exit`, an out-of-memory kill) fails both times; a retry only helps with a one-off death. The same holds for `StalledBatch`: a job that never returns stalls both attempts, and the second report names the same job index as the first.
- The stall check watches the workers, not the parent. A launcher stuck in its own code (the 0.12.0 benchmark saw one inside `Generator.choice`) never reaches the wait loop, so no report is written; `kill -USR1 <launcher pid>` prints its Python traceback to stderr, which is the way to see where it is.
- `STALL_SECONDS` is 600. A single job that legitimately takes longer than ten minutes (a very large arena with a long `max_days` on one busy machine) would be reported as a stall and killed twice; pass `stall_seconds` explicitly, or `None`, from a site that plays such games.
- `RESULTS_DIR` is relative to the folder the launcher runs from. `results/.workers/` and `results/diagnostics/` are therefore made under the current folder, and `experiments/cleanup_workers.py` must run from the same place.
- A job's own exception cancels the batch's queued futures, but the two or three jobs the executor had already handed to workers run to completion in the background. The next `run_jobs` on that pool queues behind them.
- Never kill workers by name (`pkill -f python`, `pkill -f multiprocessing.spawn`): it hits every Python process on the machine. Use `experiments/cleanup_workers.py`, or `kill <pid>` on a pid from `results/.workers/`.
- After a stall the workers' `worker_<pid>.txt` files stay under `results/diagnostics/` beside the `stall_*.txt` report that already quotes them. They are small, the folder is git-ignored, and deleting them by hand is safe.
