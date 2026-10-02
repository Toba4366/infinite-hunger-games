# `retention.py`

**Source:** [hunger_games/training/retention.py](../../hunger_games/training/retention.py)
**Depends on:** `concurrent.futures.ProcessPoolExecutor` (standard library); `numpy`; [hunger_games/config.py](../config.md) (`SimulationConfig`); [hunger_games/scenario.py](../scenario.md) (`Scenario`); [training/common.py](common.md) (`LearnerSpec`, `Stage`, `learner_ids`, `stage_config`); [training/reinforce.py](reinforce.md) (`_run_episode_job`, imported inside `retention_panel` so this module does not import the trainer that imports it)
**Used by:** [training/reinforce.py](reinforce.md) (`ReinforceTrainer._measure_retention`); [training/genetic.py](genetic.md) (`GeneticTrainer._record_iteration`); [training/neat.py](neat.md) (`NeatTrainer.step`); `experiments/analyze_retention.py`, which draws the retention matrix from a finished run

## Purpose

A curriculum teaches one lesson at a time: survive, then survive the rules, then beat a growing field of opponents. Nothing in that setup checks whether a network that just learned to beat 7 opponents can still survive the very first lesson. A network that keeps training can lose an earlier skill while gaining a later one, a problem with its own name in the literature, catastrophic forgetting (McCloskey and Cohen 1989; French 1999). The growing-network programme in this project (see the `grow_on_promotion` and `cascade` options in [reinforce.md](reinforce.md) and [neat.md](neat.md)) borrows from progressive columns (Rusu et al. 2016), a design that keeps old capacity frozen so a network cannot forget by construction. Adding that machinery only makes sense once forgetting has actually been measured, and this module is the measurement: `retention_panel` replays the champion on every lesson it has already passed and reports whether it still passes them.

## Concepts you need

**Catastrophic forgetting.** A network trained on task B after task A can lose its skill at A, because gradient steps for B are free to overwrite the weights that made A work. Nothing in an ordinary curriculum prevents this; the curriculum only checks the *current* lesson.

**Retention matrix.** A table built up over a run: one row per promotion, one column per lesson passed so far. Each cell is the judged metric (see below) the champion scores on that lesson at that point in training. Reading down a column shows whether that lesson's score holds steady, drifts, or collapses as training moves on to harder lessons. `experiments/analyze_retention.py` is what turns the rows kept in the run's history into that matrix and its chart.

**Judged metric.** Every `Stage` in a curriculum names one metric it is judged on (`win_rate`, `survival`, `kills`, `hunt_rate`, `loot_rate` or `score`; see [common.md](common.md)). Retention re-uses that same choice: a lesson that was passed on survival is retested on survival, one passed on hunt rate is retested on hunt rate, and so on. That way "forgotten" means the same thing it meant when the lesson was first passed.

**Forgotten.** A lesson counts as forgotten when its judged value, replayed later in training, has fallen below the threshold that earned its promotion in the first place. `ReinforceTrainer._measure_retention` computes this list and logs it as an event (`"forgotten: [...]"` or `"every passed lesson still passes"`).

## Walkthrough

### `retention_panel(base, stages, spec, learners, games, seed, scenario=None, workers=1)`

```python
def retention_panel(
    base: SimulationConfig,
    stages: tuple[Stage, ...] | list[Stage],
    spec: LearnerSpec,
    learners: int,
    games: int,
    seed: int,
    scenario: Scenario | None = None,
    workers: int = 1,
) -> dict[str, dict]:
```

Replays `games` games of the learner described by `spec` on every lesson in `stages`, sampling actions as training does unless `greedy=True`, and returns one row of numbers per lesson, keyed by the lesson's name.

For each `stage`: `stage_config(base, stage, learners)` rebuilds that lesson's roster and rule overrides exactly as training played it (the same function the curriculum itself uses), and `learner_ids(config.num_players, learners)` picks the learner slots on that roster. The jobs are `(config, scenario, spec, ids, seed + i, greedy, False)` for `i` in `range(games)`: sampled play by default since 0.10.0, the policy as its promotion judged it (in experiment 4, five greedy games read below the bar at the very promotion that passed a lesson, because the sampled policy and the greedy one are different policies), greedy play when the caller asks (the evolutionary trainers do, because their genomes were judged greedily), no recording. `seed` is the same starting seed for every lesson and every call, so game `i` of "beat 3" this promotion uses the same seed as game `i` of "beat 3" at the next promotion, and the rows across promotions are directly comparable. Jobs run through a `ProcessPoolExecutor` when `workers > 1` and there is more than one job, else in sequence, using `_run_episode_job` from [reinforce.md](reinforce.md) so the replay is exactly the game every other trainer plays.

Out of the results, every learner copy's outcome across all `games` is pooled to compute five measures common to every lesson: `win_rate` (mean of `learner_won` over the games), `survival` (mean of each copy's `survival` tick count, divided by `config.ticks_per_game`, so it is a 0-to-1 share like the curriculum's own survival metric), `kills` (mean kills per learner copy), `hunt_rate` (share of games in which any copy killed anyone, from the episode's `learner_hunted` flag) and `loot_rate` (share of games in which any copy picked something up or healed, from `learner_looted`). Then `judged` picks out the one of these the lesson is actually scored on, through a lookup table: `{"win_rate": win_rate, "survival": survival, "kills": kills, "hunt_rate": hunt_rate, "loot_rate": loot_rate, "score": win_rate}[stage.metric]`. A lesson judged on `"score"` (the classic un-lessoned ladder, not the `lessons()` curriculum) has no comparable return figure to replay with, so its judged value falls back to the win rate, and the row's `metric` field still says `"score"` so a reader knows what that number stands for.

The row for each lesson: `metric` (the name), `threshold` (the bar that lesson was promoted on), `judged` (the value compared against that bar), `win_rate`, `survival`, `kills`, `hunt_rate`, `loot_rate` (all five, regardless of which one is judged, so a reader can see the whole picture), and `games` (how many games this row is based on).

## How to use it / experiment

**Called automatically.** Every trainer with `retention_games > 0` calls this after every promotion; nothing needs to be done by hand. Turning it on:

```python
from hunger_games.config import SimulationConfig
from hunger_games.training import Curriculum, CurriculumConfig, ReinforceTrainer, RLConfig

config = SimulationConfig(width=60, height=60, max_days=24)
curriculum = Curriculum(CurriculumConfig.lessons())
trainer = ReinforceTrainer(config, RLConfig(epochs=2000, retention_games=10, seed=0), curriculum=curriculum)
trainer.run()
for stats in trainer.learning_history:
    if "retention" in stats.extra:
        print(stats.iteration, stats.extra["retention"])
```

**Call it directly** to check any saved champion against any set of lessons, without training:

```python
from hunger_games.training.common import CurriculumConfig
from hunger_games.training.retention import retention_panel

lessons = CurriculumConfig.lessons()
panel = retention_panel(config, lessons.stages[:3], trainer.champion_spec(), learners=6, games=10, seed=91000)
for name, row in panel.items():
    print(f"{name:20s} judged={row['judged']:.2f} bar={row['threshold']:.2f}")
```

**Read the matrix from a finished run.** `experiments/analyze_retention.py` collects every promotion's `extra["retention"]` from `learning.json` and draws the matrix (see that script's own page once it exists).

## Gotchas

- **`retention_games=0` is the default in every trainer.** Retention costs `games * len(passed lessons)` extra episodes per promotion, on top of training and validation, so it is off unless asked for.
- **`hunt_rate` and `loot_rate` joined the `judged` lookup in 0.9.0.** Before that a hunting or recover lesson passed to `retention_panel` raised `KeyError`, which is why the retention hook could not be used with the combat lessons until this release.
- **The seed is shared across lessons and promotions, not drawn fresh.** Passing the same `seed` on every call is what makes rows comparable across promotions; passing a different seed each time would make a drop in the judged value indistinguishable from unlucky seeds.
- **Replays sample actions by default**, like the training games a promotion is judged on; the evolutionary trainers pass `greedy=True` because their genomes play greedily when judged. A greedy replay of a policy-gradient champion measures a different policy from the one that was promoted, which is what 0.9.0's panels did.
- **`stages` must be the lessons already passed, not the whole curriculum.** Every caller passes `curriculum.stages[:curriculum.stage]`, the lessons before the one just entered; passing the full ladder would replay lessons never yet reached.
- **The import of `_run_episode_job` happens inside the function**, not at module load, specifically so that `training/reinforce.py` (which imports `retention_panel` inside its own method) does not create an import cycle at module level.
