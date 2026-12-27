# `comparison.py`

**Source:** [hunger_games/research/comparison.py](../../hunger_games/research/comparison.py)
**Depends on:** `copy`, `json`, `re`, `time`, `warnings`, `dataclasses`, `pathlib`, `typing` (standard library); `numpy`; `pandas`; [config.py](../config.md) (`NeuralConfig`, `SimulationConfig`); [research/plots.py](plots.md) (`overlay_curves`, `bars`); [research/artifacts.py](artifacts.md) (`atomic_to_csv`, `atomic_write_text`, `is_complete`, `write_complete_marker`); [research/experiments.py](experiments.md) (`make_run_dir`); [training/common.py](../training/common.md) (`Curriculum`, `CurriculumConfig`, `IterationStats`, `LearnerSpec`, `binomial_tail`, `games_for_power`, `learner_ids`, `luck_chance`, `significant_wins`, `spent_alpha`); [training/genetic.py](../training/genetic.md) (`GeneticTrainer`, `TrainingConfig`); [training/imitation.py](../training/imitation.md) (`ImitationConfig`, `ImitationTrainer`); [training/neat.py](../training/neat.md) (`NeatTrainer`, `NeatTrainerConfig`); [training/ppo.py](../training/ppo.md) (`PPOConfig`, `PPOTrainer`); [training/reinforce.py](../training/reinforce.md) (`ReinforceTrainer`, `RLConfig`, `_run_episode_job`); [training/runs.py](../training/runs.md) (`save_run`)
**Used by:** [experiments/run_comparison.py](../experiments/run_comparison.md); [experiments/tournament_from_champions.py](../experiments/tournament_from_champions.md) and [experiments/render_champions.py](../experiments/render_champions.md) (`result_row`, `load_champion_spec`, `summarise_tournament`); `tests/test_comparison.py` ([test_comparison.md](../tests/test_comparison.md)); `tests/test_artifacts.py` ([test_artifacts.md](../tests/test_artifacts.md), the resume and `load_champion_spec`)

## Purpose

The project exists to answer one question: which way of training a brain makes the most sense for the Hunger Games? This module is the experiment that answers it. It takes a list of *variants* (a method plus its settings, and optionally a network size or an initializer to compare), trains each one until it meets a win criterion or runs out of iterations or time, keeps the shared learning curves, and then runs a *tournament*: every champion plays the same seeded games as the learner against voting opponents. It writes one run folder with a results table (CSV and LaTeX), one PNG per chart, a `summary.json`, and a generated `report.md` that ranks the methods, reports how long each took to reach the win criterion, compares warm and cold starts, and explains the trade-offs.

Nothing here knows how a method learns. That is the point. Every trainer exposes the same `step()`, `learning_history`, `champion_spec()`, `curriculum` and `settings`, so this module can treat imitation, a genetic algorithm, NEAT, REINFORCE and PPO alike.

## Concepts you need

**Method versus variant.** A method is one of the five trainers. A variant is one thing to compare: a method, its settings, and any tweak to the simulation it trains in. Comparing `ppo` with a 16-unit hidden layer against `ppo` with 64 by 32 is two variants of one method.

**Budget.** Every variant gets the same `iterations` (epochs for imitation, REINFORCE and PPO; generations for the genetic algorithm and NEAT) and, optionally, the same `time_budget` in seconds. That is what makes the learning curves comparable.

**Win criterion.** A variant can stop before its budget is spent. Once its validation win rate, averaged over the last `win_window` iterations all played at the final curriculum stage (if there is one), reaches `until_win_rate`, training stops and the iteration count and the seconds it took are recorded. This turns "how good after N iterations" into "how long to get good", which is the fairer question when the methods cost different amounts per iteration.

**Game-level win rate.** A learner plays several copies of itself in one game (6 by default), and one game has one victor. A game counts as won when any learner copy was the victor. Every win rate here, in training rows and in the tournament, is a fraction of games, not of learner copies. So the tournament's `win_rate` can reach 1.0, and 0.5 means the learner won half of the 75 games.

**Champion.** Each trainer keeps its best learner: the lowest validation loss for imitation, the best validation return for REINFORCE and PPO, the best fitness for the genetic algorithm and NEAT. `champion_spec()` returns it as a `LearnerSpec` (its kind, its genome, and its neural architecture) that a worker process can rebuild.

**Seeded games.** `play_rl_episode` builds a config copy with a given seed, so two champions given the same seed play the same arena, the same roster and the same dice. The tournament uses seeds `50000 + i` for game `i`, for every champion.

**Dotted overrides.** `{"neural.hidden_layers": (16,)}` means "set `config.neural.hidden_layers` to `(16,)`". `set_overrides` walks the dots.

**Warm start.** A trainer's `initial_genome` starts it from an existing learner. Here the genome comes from an earlier variant's champion, named by `warm_from`.

**Warm versus cold pairs.** Two variants of one method that differ only in the start: `<method>_cold` from random weights and `<method>_warm` from the imitation champion. The report pairs them by name and says which one won more tournament games. `run_comparison.py --pairs` builds them.

**Curriculum.** `Curriculum(CurriculumConfig())` grows the number of voting opponents from 1 to 23 as the learner wins. With the defaults a stage is cleared by winning at least half of the validation games over five iterations, with no timeout. See [../training/common.md](../training/common.md).

**Lines of code.** A rough measure of how much there is to implement. `count_lines` sums the lines of the files a method needs.

## Walkthrough

### Imports

Standard library first (`re` since 0.12.1, to match a variant's folder name exactly), then `numpy` and `pandas`, then the project: `NeuralConfig` and `SimulationConfig`, the `plots` module, the atomic writers and the marker from `research/artifacts.py`, `make_run_dir`, the shared training pieces, the five trainer classes with their settings classes, `_run_episode_job` (the tournament's game player), and `save_run`.

### `METHODS`

```python
METHODS: dict[str, tuple[type, Callable[[], Any]]]
```

The trainer class and the default settings factory for every method name.

| Name | Trainer | Default settings |
| --- | --- | --- |
| `"imitation"` | `ImitationTrainer` | `ImitationConfig` |
| `"genetic"` | `GeneticTrainer` | `TrainingConfig` |
| `"neat"` | `NeatTrainer` | `NeatTrainerConfig` |
| `"reinforce"` | `ReinforceTrainer` | `RLConfig` |
| `"ppo"` | `PPOTrainer` | `PPOConfig` |

Any other method name raises `KeyError` in `_build`.

### `METHOD_NOTES`

One line per method, printed in the report's "Why the methods differ" section.

| Method | Note |
| --- | --- |
| imitation | Supervised learning: copies the voting brain. Needs a teacher; cannot exceed it. |
| genetic | Evolves weights only. No gradients; simple; scales poorly with weight count. |
| neat | Evolves weights and structure with species. More machinery; small networks; slow per generation. |
| reinforce | Policy gradient with a value baseline. One pass per batch; high variance. |
| ppo | Clipped policy gradient with GAE and several passes per batch. Most stable of the reward methods. |

### `Variant`

```python
@dataclass
class Variant:
```

| Field | Type | Default | Meaning |
| --- | --- | --- | --- |
| `name` | `str` | required | Label in tables, plots and the `runs/` folder |
| `method` | `str` | required | A key of `METHODS` |
| `settings` | `Any` | `None` | The method's settings dataclass; `None` means the defaults |
| `config_overrides` | `dict` | `{}` | Dotted overrides on the simulation config, e.g. `{"neural.hidden_layers": (16,)}` |
| `curriculum` | `bool \| str` | `False` | `True` or `"opponents"`: the 1, 3, 7, 11, 23 ladder; `"lessons"`: survive, survive the rules, beat 1 to 23, generalise |
| `warm_from` | `str \| None` | `None` | Name of an earlier variant whose champion seeds this one |

A name ending in `_cold` with a twin ending in `_warm` makes a pair for the report. Nothing else reads the name.

### `ComparisonConfig`

```python
@dataclass
class ComparisonConfig:
```

| Field | Default | Meaning |
| --- | --- | --- |
| `name` | `"comparison"` | Run folder label |
| `iterations` | `20` | Iterations per variant (epochs or generations), the most a variant will train |
| `time_budget` | `None` | Optional seconds per variant; training stops early once reached |
| `until_win_rate` | `0.5` | Stop a variant early once its validation win rate over `win_window` iterations reaches this; with `alpha` set the window and the confirmation batch are judged by the significance test instead and this is only the fallback; `None` never stops early |
| `alpha` | `0.01` | The significance level of the win criterion and of every win-rate lesson: the window's wins must be a count luck alone reaches with probability at most this (`significant_wins` in [../training/common.md](../training/common.md): one learner among 23 opponents must win 5 of 30 window games), and so must the confirmation batch. `None` judges by `until_win_rate` as written, the rule before 0.10.1, which luck could pass (since 0.10.1) |
| `confirmation_games` | `60` | Fresh games, on new seeds, the trainer plays when a window passes; the criterion is met only when they pass the same test (8 of 60 for one learner among 23). The lessons use the same batch. `0` trusts the window alone (since 0.10.1) |
| `margin` | `0.03` | The effect-size margin of the win criterion: the window and the batch are tested against chance plus this rather than chance, so meeting the criterion means winning more than luck by a stated amount. It reaches the top win lesson of every curriculum too (`CurriculumConfig.margin`). `0` is the rule to 0.10.3; 0.03 since 0.11.1 (the null rate 0.072 for one learner among 23: 7 of 30 window games, then 10 of 60) |
| `target_rate` | `None` | The win rate the run means to detect: when set, the report states the batch size `games_for_power` gives for it at `alpha` and `margin`, and `run` warns at start-up when `confirmation_games` is below it (since 0.11.0) |
| `spend_alpha` | `True` | Spend `alpha` across a variant's confirmation attempts (`spent_alpha`: the k-th at `alpha / (k (k + 1))`), on the criterion and on every lesson. `False` judges every attempt at `alpha`, the rule to 0.10.3 (since 0.11.0) |
| `lesson_bars` | `{}` | Plain-rate bars by lesson name (`{"beat 1": 0.6}`), passed to every curriculum as `CurriculumConfig.bars`; `_make_curriculum` raises `ValueError` for a name no lesson of that curriculum has. The criterion itself is never overridden (since 0.11.0) |
| `win_window` | `5` | Iterations averaged for the criterion |
| `extended_iterations` | `0` | After every variant has had `iterations`, those still short of the criterion keep training for up to this many more iterations; `0` never extends |
| `extended_time_budget` | `None` | Wall-clock cap in seconds for that extension, per variant; `None` leaves only the iteration cap |
| `lesson_window` | `5` | Iterations in every lesson's rolling window, set on `curriculum.config.window` in `_make_curriculum` for every curriculum kind. `5` is what `CurriculumConfig()` and `CurriculumConfig.lessons()` already build, so the default changes nothing; a `bool`, a non-integer or a value below 1 raises `ValueError` when the curriculum is built (`tests/test_updates_per_iteration.py`) |
| `lesson_patience` | `0` | The patience of every lesson in a curriculum: after this many iterations stuck in one stage, promote anyway and record the stage as failed; `0` means the learner must earn every promotion, with no timeout |
| `hunt_learners` | `None` | Learner copies played on the two hunting lessons of the `lessons_combat`, `lessons_full` and `lessons_fine` curricula; `None` uses the trainer's usual `learners_per_game` |
| `stall_windows` | `2` | Stop a variant that has sat on the final lesson for this many patience windows (`lesson_patience` iterations each) without meeting the win criterion; `0` never stops it. Experiment 4's warm PPO spent 7,066 of its 8,000 extension iterations on the final lesson with a rising entropy; this would have ended it after 2,000 |
| `max_interactions` | `None` | Scientific cap on a variant's learner interactions (summed `learner_decisions` of its training games, over both phases); `None` is off. Zero or less, or a method other than REINFORCE and PPO, raises `ValueError` |
| `tournament_games` | `75` | Games each champion plays in the tournament |
| `tournament_learners` | `1` | Learner copies per tournament game. One since 0.10.0: the tournament is then the solo benchmark, one champion tribute against the full field, and its win rate is the champion's own |
| `population_tournament_learners` | `6` | Learner copies in a second tournament, reported as the `population_*` columns; `0` skips it. Six keeps the measure every run before 0.10.0 reported (a game counts as won when any copy wins) beside the solo one, for comparison |
| `workers` | `1` | CPU workers for the trainers and the tournament |
| `seed` | `0` | Seed for the simulation config and every trainer |
| `results_dir` | `"results"` | Where run folders go |

With the defaults a variant trains until it has won a majority of its validation games over five iterations, or for 20 iterations, whichever comes first. With `extended_iterations` set, a variant that hits the 20 without meeting the criterion gets a second chance after every other variant has had its first budget: it keeps training, with the same population or weights, until it meets the criterion or runs out of the extension. That answers "how long does a slow starter really need" instead of cutting it off, and its final network still enters the tournament, so the report can say whether the wait was worth it.

`lesson_patience` answers a different stuck-variant question, one stage at a time: with a curriculum on, a lesson that a variant cannot pass (its win rate or survival rate never clears the stage's threshold) would otherwise hold the variant at that stage for its whole budget. Setting `lesson_patience` to a positive number of iterations promotes the variant out of a stage it has sat in that long, whether or not it earned the promotion, and records the stage's name in `failed_lessons` so the report can show which lesson gave up. This is separate from `extended_iterations`, which extends the whole run; `lesson_patience` unblocks one lesson inside it. It is set on every curriculum kind `_build` builds, including the plain opponent ladder.

### `rolling_mean(values: list[float], window: int) -> list[float]`

Each value averaged with the ones before it, up to `window` values (the first entries average fewer). Used for the two win-rate charts, because raw validation win rates are 0, 0.5 or 1 and unreadable as a line; the window is `ComparisonConfig.win_window`, the same window the criterion uses.

### `set_overrides(config: SimulationConfig, overrides: dict) -> SimulationConfig`

Deep-copies the config, then for each `"a.b.c": value` walks `getattr` through `a` and `b` and calls `setattr` on the last part. The original is untouched. A key with no dot sets a top-level field, e.g. `{"chaos": 0.0}`. An `extensions.*` value must be true or false (the text form is read by `parse_flag`), and the flags are validated after all overrides are applied.

### `summarise_tournament(results: list[dict]) -> dict`

The tournament numbers for one champion from its episode results: `mean_score` (mean return over every learner outcome), `win_rate` (mean of the game-level `learner_won` flags), `mean_survival` and `mean_kills` (over every learner outcome), `mean_opponent_kills` (the same, counting only kills of voting opponents, so with several copies the kills of other copies are left out; an outcome without the key counts all its kills) and `games`. The rebuild script in `experiments/tournament_from_champions.py` uses the same function, so rebuilt numbers are the same numbers.

### `progress_line(stats: IterationStats, ticks_per_game: int) -> str`

One printed line per iteration, built from the record alone (see the example under `run`). The lesson is `stats.lesson` when there is one, else `stage N`; the judgement `judged <metric> <value> / <bar>` appears only when the curriculum judged this iteration; the survival share divides `mean_length` by `ticks_per_game`; kills show per copy with the copy-on-copy share in brackets; the line ends with `memory_mb` rounded to whole megabytes.

### `load_champion_spec(champion_file) -> LearnerSpec`

Reads a `champion.json` back into the `LearnerSpec` the episode player expects (since 0.12.1). A genome that is a dictionary is a NEAT genome, `LearnerSpec("neat", genome)`; otherwise the genome is a flat list of weights and the file's `neural` block (hidden layers as a tuple) is its architecture, `LearnerSpec("neural", array, NeuralConfig)`; a file without a `neural` block gets the default architecture. It is the same reading `experiments/render_champions.py` does for the GIFs and `tournament_from_champions.py` for a rebuilt tournament, now inside the package so the resume can use it. `tests/test_artifacts.py` checks that a champion saved by `save_run` and read back plays a seeded game action for action as the trainer's own spec.

### `count_lines(method: str) -> int`

Sums `len(read_text().splitlines())` over the files a method needs, relative to `hunger_games/training/`.

| Method | Files counted | Lines at the time of writing |
| --- | --- | --- |
| imitation | `imitation.py` | 525 |
| genetic | `genetic.py` | 783 |
| neat | `neat.py`, `../brain/neat.py` | 514 + 489 = 1003 |
| reinforce | `reinforce.py` | 774 |
| ppo | `reinforce.py`, `ppo.py` | 774 + 141 = 915 |

PPO inherits from REINFORCE, so it counts both files. NEAT needs its own genome module, so it counts that too. The numbers change whenever the files do; the table above is a snapshot (the 2026-09-03 experiment recorded 525, 759, 981, 753 and 894, before the lesson curriculum and stage-aware champions were added).

### `result_row(name, method, learning, tournament, population, train_seconds=0.0, criterion=(None, None), extended=0, failed_lessons=None, stalled=None, win_bar=None) -> dict`

One row of `results.csv` for a variant, as a dictionary whose keys are the table's columns in order (since 0.12.2). `MethodComparison.table` builds every row through it, and so does `experiments/tournament_from_champions.py` when it rebuilds the table of a run that died before its tournament, so the two files have the same columns by construction rather than by two copies kept in step; experiment 7's cross-tournament analysis joins run folders on those columns. The arguments are the per-variant values the comparison keeps in its dictionaries: the learning rows, the two tournament summaries (empty dictionaries when not played, which gives `NaN` in those columns), the training seconds, the criterion's `(iterations, seconds)`, the extension length, the lessons left on patience, the stall iteration and the win bar. The rebuild reads `failed_lessons` and `stalled` from the variant's `verdict.json` (written by `_finish_variant` since 0.12.1) and leaves them at their empty defaults for older runs that have no verdict. The column table under `table` below lists every key.

### `MethodComparison`

```python
class MethodComparison:
    def __init__(self, base_config: SimulationConfig, comparison: ComparisonConfig, variants: list[Variant]) -> None:
```

Stores the three inputs and empty result stores:

| Attribute | Filled by | Contents |
| --- | --- | --- |
| `learning: dict[str, list[dict]]` | `train_all` | Per variant, one `IterationStats.to_row()` per iteration |
| `champions: dict[str, LearnerSpec]` | `train_all` | Per variant, the champion |
| `train_seconds: dict[str, float]` | `train_all` | Wall-clock seconds of training |
| `tournament: dict[str, dict]` | `run_tournament` | Per variant, the tournament numbers |
| `criterion: dict[str, tuple[int \| None, float \| None]]` | `train_all` | Per variant, `(iterations, seconds)` at which the win criterion was first met, or `(None, None)` |
| `extended: dict[str, int]` | `train_all` | Per extended variant, the iterations trained in the extension phase |
| `learners: dict[str, int]` | `_build` | Per variant, its learner copies per game (since 0.10.0) |
| `win_bars: dict[str, float]` | `_build` | Per variant, the window bar as a rate: the significant win count over the window's games, or `until_win_rate` without a significance level (since 0.10.0) |
| `criteria: dict[str, dict]` | `_build` | Per variant, the criterion's numbers from `_criterion_for`: `chance` (the null rate: luck plus the margin), `margin`, `games`, `needed`, `confirmation_needed`, `rate` (since 0.10.1; `margin` since 0.11.0) |
| `confirmations: dict[str, list[dict]]` | `_confirmed` | Per variant, every confirmation batch played for the criterion: iteration, wins, games, needed, p, alpha (the spent level the attempt was judged at, since 0.11.0), passed (since 0.10.1) |
| `last_attempt: dict[str, int]` | `_confirmed` | Per variant, the iteration of the last batch, so a fresh window must pass before another (since 0.10.1) |
| `stalled: dict[str, int \| None]` | `_train_steps` | Per variant, the iteration at which the stall rule stopped it on its final lesson; `None` when it did not (since 0.10.0) |
| `failed_lessons: dict[str, list[str]]` | `train_all` (via `_finish_variant`) | Per variant, the names of the curriculum stages it left on `lesson_patience` rather than earning; empty for a variant with no curriculum |
| `_pending: dict[str, Any]` | `train_all` | Trainers waiting for the extension phase (emptied as they run) |
| `run_dir: Path \| None` | `run` | The run folder (`None` until `run` is called) |
| `_stop` | `stop` | Stop flag |
| `_restored: set[str]` | `_restore_variants` | Names of the variants loaded from a complete `runs/` folder on resume; `train_all` skips them (since 0.12.1) |
| `_setup: dict` | `run` | The content of the run's `config.json`, kept so `write` can stamp `finished_at` into it (since 0.12.1) |

#### `_build(self, variant: Variant) -> Any`

Constructs the trainer for one variant.

1. Looks up the trainer class and default settings in `METHODS`. Uses `variant.settings` if given, else the defaults.
2. Copies the shared knobs onto the settings: `workers` and `seed` from `ComparisonConfig`, but only if the settings object has that attribute (all five do).
   Then `record_showcase` is set to `save_replays_every > 0`: a showcase recording is about 8 MB and every trainer keeps one per iteration in its history, so a comparison that saves no replays asks for none (the lesson run of 2026-09-03 was killed for memory at iteration 7,296 of an extension before this rule existed).
3. Applies `variant.config_overrides` to a copy of `base_config`, then sets `config.seed = comparison.seed`.
4. Builds the curriculum: a string other than `"opponents"`, `"lessons"`, `"lessons_masked"`, `"lessons_combat"`, `"lessons_full"` or `"lessons_fine"` raises `ValueError`; the lesson names build `Curriculum(CurriculumConfig.lessons(...))` with `masked`, `combat` and/or `fine` set (a typo must not silently become the ladder). `"lessons_combat"`, `"lessons_full"` and `"lessons_fine"` also pass `hunt_learners` from `ComparisonConfig` through to `CurriculumConfig.lessons`, so the same comparison-level setting controls how many learner copies play the two hunting lessons under every curriculum that has them. Otherwise: `Curriculum(CurriculumConfig.lessons())` when `variant.curriculum == "lessons"`, `Curriculum(CurriculumConfig())` (the opponent ladder, promotion on a majority of validation wins, no timeout) when it is `True` or `"opponents"`, else `None`.
5. If a curriculum was built, `curriculum.config.max_iterations_per_stage` is set to `comparison.lesson_patience`, and (since 0.11.0) `margin`, `spend_alpha` and `bars` are copied from the comparison's `margin`, `spend_alpha` and `lesson_bars`; a `lesson_bars` name no lesson of that curriculum has raises `ValueError` naming the known lessons. This applies to every curriculum kind alike, the plain opponent ladder included, so these are comparison-wide dials rather than something set per lesson.
6. Warm start: if `warm_from` names a variant that has already trained, takes its champion spec. The genome is passed only when the kinds match: a NEAT champion goes to a NEAT trainer, a neural champion goes to a non-NEAT trainer. Otherwise `initial_genome` is `None` and the trainer starts fresh.
7. Returns `trainer_class(config, settings, initial_genome=initial, curriculum=curriculum)`.

#### `_train_steps(self, variant, trainer, iterations, started, deadline, on_progress) -> tuple[int | None, float | None]`

Runs up to `iterations` steps of one trainer and returns `(iterations completed, seconds since started)` the moment the win criterion is met, or `(None, None)` when the steps or the deadline run out first. Both training phases use it. Each pass:

1. Stops if `_stop` is set.
2. `stats = trainer.step()`, then `done = len(trainer.learning_history)`: the iterations this trainer has completed over both phases, because every trainer numbers its records from 0 and keeps counting. `on_progress(variant.name, done, stats)` lets the caller show the stage, opponents and win rate of the iteration just finished.
3. If `save_replays_every` is set and this iteration number divides by it, the showcase recording is saved to `<run>/replays/<variant>/iteration_NNNN.replay` (the variant name reduced to a single path component, as `make_run_dir` does).
4. **The win criterion.** `recent` is the last `win_window` entries of `trainer.learning_history`. `at_final_stage` is true when the trainer has no curriculum or its curriculum is `finished`. `played_at_final` is true when there is no curriculum or every entry in `recent` records the curriculum's current (final) stage: each `IterationStats` carries the stage its games were played at, and promotion happens after the record, so the wins that earned the last promotion cannot double as wins against the full field. If `until_win_rate` is not `None`, the variant is at the final stage, every window entry was played there, `recent` has `win_window` entries, and `_window_passes` (the window's wins, read back from the mean `val_win_rate`, reach the significant count; or the mean reaches `until_win_rate` without a significance level) and `_confirmed` (the confirmation batch passes), `on_progress(variant.name, done, "reached the win criterion")` is called (the third argument is a string this time) and `(done, time.time() - started)` is returned.
5. Otherwise, if `deadline` (an absolute time, or `None`) has passed, the loop breaks.

The criterion is tested before the deadline, so a variant that meets both in the same step is recorded as having reached the criterion.

**The scientific cap** (`max_interactions`). After the criterion and the stall rule, and before the deadline and the checkpoint, the learner decisions of the whole learning history are summed; at or above the cap, `capped[name]` records the iteration and the phase ends. The iteration that crosses the cap can still meet the criterion or stall. The history travels in the checkpoint, so a resumed run stops at the same iteration. A capped variant is not extended, and its `verdict.json` carries `"capped": <iteration>`; the key is absent otherwise, so uncapped runs write the file they always did. `results.csv` has no new column. An unset cap is left out of the checkpoint's settings hash, so a run without one hashes as before.

#### `_make_curriculum(self, variant, settings) -> Curriculum | None`

The variant's curriculum: the named lesson set (`lessons`, `lessons_masked`, `lessons_combat`, `lessons_full`, `lessons_fine`, a mistyped name raises `ValueError`), the opponent ladder for `True` or `"opponents"`, or `None`; with the comparison's `lesson_patience`, `alpha`, `confirmation_games`, `margin`, `spend_alpha` and `lesson_bars` set on its config (the trainer sets the learner count and the games per iteration), so every lesson is judged by the same significance test, margin and alpha spending as the criterion. An entry of `lesson_bars` whose name is not a lesson of the curriculum raises `ValueError` listing the known names, so a mistyped `--lesson-bar` fails at start-up rather than changing nothing. `_build` calls it, and so does `_criterion_for` (since 0.10.0).

#### `_criterion_for(self, variant, settings, config) -> dict`, `_variant_settings(self, variant)`

The variant's criterion in numbers: `chance`, the null rate (`luck_chance` of the last lesson's opponents, or `num_players` minus the learners without a curriculum, plus `margin`, which is recorded beside it), the window's games (`win_window x validation_games`) and the wins that rate would not reach in them (`significant_wins` at `alpha`), the same for the confirmation batch at the nominal `alpha` (each attempt's own spent level is applied in `_confirmed`), and the window bar as a rate; without a significance level `needed` is `None` and the rate is `until_win_rate`. `_build` records it in `criteria` and the rate in `win_bars`; `run` writes the rate for every variant into `config.json` under `win_bars` and the whole dictionary under `criteria` before training, using `_variant_settings` (the variant's own settings or the method's defaults) (since 0.10.1; `margin` and `criteria` since 0.11.0).

#### `_window_passes(self, name, recent) -> bool`, `_confirmed(self, variant, trainer, stats, done) -> bool`

The two halves of the criterion since 0.10.1. `_window_passes` reads the window's wins back from its mean validation win rate and compares them with the significant count (the point bar without a significance level). `_confirmed` plays the confirmation batch a passed window owes, once per fresh window (`last_attempt`; the rolling check would otherwise retest the same lucky games every iteration): the trainer's `play_confirmation(games, seed)` on seeds from 900,000 upward, a new block per attempt. Since 0.11.0 the k-th attempt on a variant (`k = len(confirmations[name]) + 1`) is judged at `spent_alpha(alpha, k, spend_alpha)`, and the count it needs is `significant_wins(games, chance, level)` against the criterion's null rate (luck plus the margin): 8 of 60 on the first attempt for one learner among 23, 9 on the second. The result (iteration, wins, games, needed, p, alpha, passed) goes into `confirmations` and into the learning row as `extra["criterion_confirmation"]`, which the rebuild script reads. Without a significance level or a batch the window alone decides.

#### `_stalled_on_final_lesson(self, trainer) -> bool`

The stall rule (since 0.10.0). False without a curriculum, a `lesson_patience` or a `stall_windows`; false until the curriculum is `finished` (on its final lesson); otherwise counts the trailing learning records played on that final stage and returns true once there are at least `stall_windows * lesson_patience` of them. `_train_steps` checks it after the criterion every iteration: when it fires, `stalled[name]` records the iteration, the callback gets `"stopped: N patience windows on the final lesson without the win criterion"`, and the phase ends for that variant as if its budget had run out. `train_all` does not extend a stalled variant, whatever `extended_iterations` says: the rule has already judged it stuck, and an extension would run until the rule fired again. Lessons before the final one need no such rule, because the patience itself ends them.

#### `_finish_variant(self, variant, trainer, reached, started, subdir) -> None`

Records one variant's results: `criterion[name] = reached`, `train_seconds[name] = time.time() - started`, `_finished_at[name] = time.time()`, `learning[name]` (every `IterationStats` as a row) and the champion. Also `failed_lessons[name] = list(trainer.curriculum.failed)` when the trainer has a curriculum, else an empty list; `Curriculum.failed` is the list the curriculum itself appends to whenever `lesson_patience` forces a promotion, so this call just copies it out into the comparison's own bookkeeping at the point the variant's results are frozen. If `run_dir` is set, `save_run(trainer, variant.method, variant.name, run_dir / subdir, extra={"verdict.json": ...})` writes the variant's own run folder under `runs/` or `runs_first_budget/`. The extra file, `verdict.json` (since 0.12.1), is the comparison's own judgement of the variant, everything `_finish_variant` and `_train_steps` recorded that is not in the trainer's files: `criterion` (the pair, as a list), `train_seconds`, `extended`, `failed_lessons`, `stalled`, `confirmations` (every batch) and `learners`. A resume reads it back so the restored variant stands in the table and the report exactly as it did. `save_run` writes every file atomically and ends the folder with `complete.json`.

#### `_restore_variants(self, criteria: dict) -> list[str]`

The resume's loader (since 0.12.1), called by `run` when `resume_from` is given. For every variant, in order: find its final folders under `runs/`, matching the name exactly as `make_run_dir` wrote it (`<name>_<8 digits>_<6 digits>`, through a regular expression, so `ppo` never claims `ppo_cold`'s folder), keep the ones that are complete by `is_complete` and hold a `verdict.json`, and take the latest. Then load `learning[name]` from `learning.json`, `champions[name]` through `load_champion_spec` (when the folder has a `champion.json`; a GA with no generations has none), and from the verdict `criterion`, `train_seconds`, `extended`, `failed_lessons`, `stalled`, `confirmations` and `learners`; `criteria[name]` and `win_bars[name]` come from the `criteria` dictionary `run` computed, as `_build` would have set them. The name goes into `_restored` and into the returned list.

A variant with only a `runs_first_budget/` folder (killed during its extension) is not restored from that folder. Since TD-080 a REINFORCE or PPO variant in that position, or with a folder that has saved rows but no marker, continues from its checkpoint and is refused without a usable one; GA, NEAT and imitation train again from the start.

#### `train_all(self, on_progress: Callable[[str, int, Any], None] | None = None) -> None`

Two phases.

**Phase one: the first budget.** Every variant in list order (so a warm start can use an earlier champion), skipping the ones `_restore_variants` loaded from disk: build the trainer, note the start time, compute the deadline from `time_budget` (or `None`), and call `_train_steps` with `iterations`. Then `_finish_variant`. If extension is on (`extended_iterations > 0` and `until_win_rate` is not `None`), the variant missed the criterion, and no stop was requested, the results go under `runs_first_budget/` and the trainer is kept in `_pending`; otherwise they go under `runs/`.

**Phase two: the extension.** Again in list order, every pending trainer keeps training from where it stopped, same population or weights. The callback first gets `(name, iterations so far, "extending: the win criterion was not met within the first budget")`. `started` is set to `time.time() - train_seconds[name]`, so the clock continues from the variant's first iteration and `seconds_to_criterion` stays comparable with variants that finished in phase one (idle time waiting for the other variants is not counted). The trainer's own clock (the `cumulative_seconds` in its records, which the time charts use) also ran during the wait, so its `_started` is moved forward by `time.time() - _finished_at[name]`; every trainer keeps that attribute. The deadline is `now + extended_time_budget`, or `None`. `_train_steps` runs with `extended_iterations`; `extended[name]` records how many iterations that added; `_finish_variant` writes the final state under `runs/`, replacing the recorded champion, learning rows, criterion and seconds.

So `runs/` always holds the final state of every variant, and `runs_first_budget/` the snapshot of the extended ones at the end of phase one. The `_stop` flag is checked before each variant and each step in both phases.

#### `_play_tournament(self, spec: LearnerSpec, learners: int) -> dict`

One champion's numbers over the seeded tournament games with `learners` copies in each: the jobs below, run through `_run_episode_job` (a process pool when `workers > 1`), summarised by `summarise_tournament`.

#### `run_tournament(self, on_progress: Callable[[str, int, int], None] | None = None) -> None`

Every champion plays the same seeded games as the learner against voting opponents, twice: the benchmark with `tournament_learners` copies (one by default, stored in `self.tournament`), then, when `population_tournament_learners` is above zero and differs, the population tournament with that many copies (stored in `self.population_tournament`). The callback is called once per champion after both.

- The game config is `base_config` with `seed = comparison.seed`. No variant overrides apply: everyone fights on the same arena settings. A champion still plays with its own architecture, because its `LearnerSpec` carries its `NeuralConfig` (or its NEAT genome).
- `ids = learner_ids(config.num_players, learners)`: with 24 players and one learner, slot 0; with 6 learners, slots 0, 4, 8, 12, 16, 20.
- One job per game: `(config, None, spec, learners, 50000 + i, True, False)`. That is no scenario, seed `50000 + i`, greedy play (chaos 0, argmax), no recording. The seeds are the same for every champion.
- Runs the jobs through `_run_episode_job` via `run_jobs` in [training/common.md](../training/common.md), the persistent worker pool, when `workers > 1`, else in sequence.
- Stores, per variant:

| Key | Value | Averaged over |
| --- | --- | --- |
| `mean_score` | Mean episode return under `RewardConfig` | Every learner outcome: 75 games times the learner count (75 learner episodes solo, 450 with six copies) |
| `win_rate` | Mean of `learner_won`: the fraction of games any learner copy won | The 75 games |
| `mean_survival` | Mean ticks survived | Every learner outcome |
| `mean_kills` | Mean kills | Every learner outcome |
| `games` | Number of games played | |

`on_progress(name, done, total)` is called after each champion.

#### `run(self, on_progress=None, resume_from=None) -> Path`

Train, fight, write. Clears the stop flag. With `resume_from` (since 0.12.1) and a folder that `is_complete`, it sets `run_dir`, sends the callback `("run", "<folder> is complete: nothing to do")` and returns without touching a file. Otherwise the run folder is `resume_from` itself, or a fresh one from `make_run_dir(results_dir, name)` (a resumed folder gets its `plots/` subfolder made if the kill came before it). It computes every variant's criterion (`_criterion_for`), on resume calls `_restore_variants` and sends `(name, "restored from its complete run folder: not trained again")` for each variant loaded, and, with a `target_rate`, sends the callback a warning line for each variant whose `games_for_power` batch size exceeds `confirmation_games` (`warning: a learner at 30% needs 18 confirmation games to pass with power 0.8 at alpha 0.01 and margin 0; this run plays 10`), writes `config.json` (the base config, the comparison settings including `until_win_rate` and `win_window`, `code` with the git commit and `git describe --tags --dirty` of the running tree so the run can be tied to a tag, `win_bars` with each variant's window bar as a rate, `criteria` with each variant's full criterion dictionary including the margin, each variant with its settings as a dictionary, and since 0.12.1 `resumed_from` (the folder continued, or null), `resumed_variants` (the names loaded from disk) and `finished_at` (null until `write` fills it); the dictionary is kept in `_setup`), then calls `train_all`, `run_tournament` and `write`. The progress callback receives `(name, progress_line(stats, ticks_per_game))` during training, a line such as `iteration 3: hunt 1 passive (1 opponents, judged hunt_rate 0.40 / 0.50), validation win rate 0.50, survival share 0.35, kills 0.25 (0.00 on copies), mean score 0.12, 9.8s, 512 MB` (the lesson by name, what it was judged on against its bar, the survival share as `mean_length` over the base config's `ticks_per_game`, kills per copy with the share on other copies, and the process's peak memory; without a curriculum the stage number stands in for the lesson and the judgement is left out), or the criterion message passed through unchanged and `(name, "tournament 2/5")` during the tournament. Returns the run folder.

#### `stop(self) -> None`

Sets `_stop`, so training stops after the current step and the tournament after the current champion.

#### `table(self) -> pd.DataFrame`

One row per variant, in variant order, each built by `result_row` from the comparison's own dictionaries (`learning`, `tournament`, `population_tournament`, `train_seconds`, `criterion`, `extended`, `failed_lessons`, `stalled`, `win_bars`):

| Column | Source |
| --- | --- |
| `variant` | `Variant.name` |
| `method` | `Variant.method` |
| `iterations` | Number of learning rows actually completed |
| `train_seconds` | Training time, rounded to one decimal |
| `final_mean_score` | `mean_score` of the last iteration |
| `best_val_score` | The highest `val_score` over the run |
| `reached_criterion` | `True` when `criterion[name]` has an iteration count |
| `iterations_to_criterion` | The iteration count from `criterion`, or `None` |
| `seconds_to_criterion` | The seconds from `criterion`, or `None` |
| `extended_iterations` | Iterations trained in the extension phase (`0` when not extended) |
| `failed_lessons` | The stage names in `failed_lessons[name]`, space-separated (empty string when none) |
| `final_val_win_rate` | `val_win_rate` of the last iteration |
| `stopped_on_final_lesson` | The iteration at which the stall rule stopped the variant, `None` when it did not (since 0.10.0) |
| `win_bar` | The window bar the variant's criterion asked for, as a rate (since 0.10.0) |
| `tournament_score` | `mean_score` from the tournament |
| `tournament_win_rate` | `win_rate` from the tournament |
| `tournament_survival` | `mean_survival` from the tournament |
| `tournament_kills` | `mean_kills` from the tournament |
| `tournament_opponent_kills` | `mean_opponent_kills` from the tournament: kills of voting opponents only (since 0.10.0) |
| `population_win_rate`, `population_survival`, `population_kills`, `population_opponent_kills` | The same from the population tournament, when it ran (since 0.10.0) |
| `lines_of_code` | `count_lines(method)` |

A variant that has not trained or fought gets `NaN` in the missing columns. A variant that never met the criterion has `reached_criterion` false and `None` in the two criterion columns.

#### `write(self) -> None`

Does nothing without a `run_dir`. Otherwise writes:

| File | Contents |
| --- | --- |
| `results.csv` | The table |
| `summary.json` | `{"table": rows, "tournament": self.tournament, "population_tournament": self.population_tournament, "learning": self.learning}` |
| `results_table.tex` | `table.to_latex(index=False, float_format="%.2f")`, with pandas' `FutureWarning` silenced |
| `plots/score_by_method.png` | `mean_score` against `iteration`, one line per variant |
| `plots/score_by_time.png` | `mean_score` against `cumulative_seconds` |
| `plots/validation_by_method.png` | `val_score` against `iteration` |
| `plots/entropy_by_method.png` | `entropy` (nats) against `iteration` |
| `plots/win_rate_by_method.png` | `val_win_rate` against `iteration` (titled "games won by the learner") |
| `plots/win_rate_by_time.png` | `val_win_rate` against `cumulative_seconds` |
| `plots/curriculum_by_method.png` | `opponents` against `iteration`: the curriculum ladder each variant climbed |
| `plots/length_by_method.png` | `mean_length` (ticks) against `iteration` |
| `plots/tournament_mean_score.png`, `tournament_win_rate.png`, `tournament_mean_survival.png`, `tournament_mean_kills.png` | Bar charts, only if the tournament ran |
| `plots/population_win_rate.png` | The population tournament's win rate, only if it ran |
| `plots/lines_of_code.png` | Bar chart of `lines_of_code` |
| `plots/train_seconds.png` | Bar chart of `train_seconds` |
| `report.md` | `self.report(table)` |
| `config.json` | Rewritten with `finished_at` set to the time the report was on disk (since 0.12.1) |
| `complete.json` | The marker, last: the commit, the finish time, and the size and SHA-256 of `config.json`, `results.csv`, `summary.json`, `results_table.tex` and `report.md` (since 0.12.1). Not written when `stop()` ended the run: a stopped run wrote what it had, but it did not finish |

Every text file goes through `atomic_write_text` or `atomic_to_csv` from [artifacts.md](artifacts.md), so a kill during `write` leaves the previous version of a file or none, never a truncated one. The overlay charts come from `plots.overlay_curves`, the bars from `plots.bars`. A variant without a curriculum draws a flat line at `num_players - 1` on the curriculum chart.

#### `report(self, table: pd.DataFrame) -> str`

A generated Markdown write-up:

1. `# Method comparison: <name>` and one sentence stating the budget (`iterations`, the time budget if any, the extension if `extended_iterations` is set, and `tournament_games`). The sentence says "up to" the iteration count, because the win criterion can stop a variant early.
2. If the tournament ran, `## Ranking by tournament score`: a table sorted by `tournament_win_rate` first and `tournament_score` second, both descending, with columns rank, variant, method, tournament score, tournament win rate, survival, iterations, train seconds, lines of code. The heading still says "score"; the sort key is the win rate. Then three bold lines: **Best in the tournament** (top row, with its score and win rate), **Simplest to implement** (the method with the fewest lines), **Fastest to train under this budget** (the variant with the fewest `train_seconds`).
3. If `until_win_rate` is not `None`, `## Training to the win criterion (...)` with the threshold as a percentage, the window and "at the final curriculum stage" in the heading, then, with a significance level, a sentence naming the null rate ("luck alone", or "luck plus a margin of 0.05"), giving each variant's window count and confirmation count and how many batches it played and passed, with a `target_rate` the batch size each variant's target needs for power 0.8 against the batch the run plays, and with `spend_alpha` the spending rule (the k-th attempt at `alpha / (k (k + 1))`). When `extended_iterations` is set, a paragraph first explains the two phases and their caps. One row per variant: reached (`yes` or `no`), iterations to criterion, seconds to criterion (a dash when never reached; pandas stores the column as floats with NaN once any variant missed, so both `None` and NaN are tested), iterations trained, iterations added by the extension, and the final validation win rate.
4. If any `_cold` variant has a `_warm` twin and the tournament ran, `## Warm start against cold start`: one row per pair with the method name (the `_cold` suffix stripped), the cold and warm tournament win rates, the cold and warm iterations to criterion, and the cold and warm seconds to criterion (a dash when never reached). Then one sentence naming the variant with the higher tournament win rate in each pair. On a tie the cold variant is named.
5. `## Why the methods differ`: one bullet per distinct method with its `METHOD_NOTES` line.
6. `## Charts`: a fixed list of PNG names (`score_by_method`, `score_by_time`, `validation_by_method`, `entropy_by_method`, `length_by_method`, `tournament_*`, `lines_of_code`, `train_seconds`) and a note that each variant's own run folder is under `runs/`. The three win-rate and curriculum charts are written but not named in this list. The two win-rate charts plot `rolling_mean` over `win_window` iterations, with the window in the title.

## How to use it / experiment

**All five methods, defaults.**

```python
from hunger_games.config import SimulationConfig
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

config = SimulationConfig(width=120, height=120)
variants = [Variant(m, m) for m in ("imitation", "genetic", "neat", "reinforce", "ppo")]
folder = MethodComparison(config, ComparisonConfig(iterations=20, workers=4), variants).run(print)
```

Each variant stops as soon as it has won at least half of its validation games over five iterations, so the `iterations` column of the table can differ between rows.

**Train for a fixed budget instead.** `ComparisonConfig(iterations=20, until_win_rate=None)` turns the criterion off; every variant then runs the full 20 iterations (or the time budget).

**A stricter criterion.** `ComparisonConfig(iterations=200, until_win_rate=0.75, win_window=10)` asks for three wins in four over ten iterations, with room to get there.

**Network sizes.** Use `config_overrides` on `neural.hidden_layers`. The tournament runs on the base config, but each champion keeps its own layer sizes through its `LearnerSpec`.

```python
variants = [
    Variant("ppo_16", "ppo", config_overrides={"neural.hidden_layers": (16,)}),
    Variant("ppo_64x32", "ppo", config_overrides={"neural.hidden_layers": (64, 32)}),
    Variant("ppo_128x64", "ppo", config_overrides={"neural.hidden_layers": (128, 64)}),
]
```

**Initializers.** Same idea with `neural.initializer`, any name from [../brain/initializers.md](../brain/initializers.md).

```python
variants = [Variant(f"ppo_{i}", "ppo", config_overrides={"neural.initializer": i}) for i in ("xavier_uniform", "he_uniform", "zeros")]
```

**Warm versus cold pairs with the curriculum.** Put the imitation variant first, name it in `warm_from`, and use the `_cold` and `_warm` suffixes so the report pairs them.

```python
variants = [
    Variant("imitation", "imitation"),
    Variant("ppo_cold", "ppo", curriculum=True),
    Variant("ppo_warm", "ppo", warm_from="imitation", curriculum=True),
]
```

The report then has a "Warm start against cold start" table with both tournament win rates and both iteration and second counts to the criterion.

**Let slow starters finish.** `ComparisonConfig(iterations=150, extended_iterations=1000, extended_time_budget=2 * 3600)`: every variant gets 150 iterations first; those still short of the criterion then continue for up to 1000 more iterations or two hours each, after the quick ones are done. The criterion table shows how many iterations the slow ones needed, and the tournament shows whether their final networks compete.

**A time budget instead of an iteration count.** `ComparisonConfig(iterations=1000, time_budget=600)` gives every variant ten minutes; `score_by_time.png` and `win_rate_by_time.png` are then the fair charts, because a NEAT generation and an imitation epoch take very different times.

**Custom settings.** Pass the method's settings dataclass: `Variant("ppo_big_batch", "ppo", PPOConfig(episodes_per_epoch=8, update_epochs=8))`. `workers` and `seed` on it are overwritten by the comparison's values.

**Reading the result.** Open `report.md` first for the ranking, the criterion table and the pair table. `results.csv` has every number; `summary.json` adds the full learning curves. `runs/<variant>_<timestamp>/` holds each variant's own charts (`score.png`, `entropy_shared.png`, `game_length.png`, `curriculum.png` and the method's own plots); with extension on, `runs_first_budget/` holds the extended variants as they stood after the first budget.

## Checkpoints inside a variant (TD-080)

`MethodComparison` has three plain attributes, off by default and not part of `ComparisonConfig` (so `config.json` and `--resume`'s flag comparison are unchanged): `checkpoint_every` (iterations between checkpoints, 0: none), `suspend_file` (a path whose existence asks for a checkpoint and a stop) and `allow_code_change`. `_train_steps` ends every iteration that did not end its phase with `_checkpoint_boundary`, the one consistent place: it writes `<run>/checkpoints/<variant>.ckpt` through `training/checkpoint.py` (the trainer's whole state plus this class's per-variant state: the phase, the iterations before the extension, the elapsed time, `confirmations`, `last_attempt`, `stalled`) when one is due, and raises `SuspendRequestedError` after writing one if the suspend file exists. Only `ReinforceTrainer` subclasses (REINFORCE, PPO) are checkpointed. `train_all` computes the settings hash, and for each variant `_load_checkpoint` validates the file (schema, SHA-256, settings, code hashes), rebuilds the trainer with `_build` and restores it; a first-budget checkpoint continues the remaining iterations, an extension checkpoint goes straight to the extension, and a finished variant's checkpoint is deleted. A damaged or mismatched checkpoint stops the run with `CheckpointError` rather than silently restarting. On a resume, `_preflight_resume` (through `_usable_checkpoint`, which writes nothing) validates every checkpoint before the folder is written to; `_hash_settings` builds the settings hash; a `checkpoints/<variant>.started` marker makes a resume without a checkpoint refuse, and `<variant>.saved` (written after each checkpoint, removed with it on completion) lets the orchestrator see a lost one; `_check_code_change` refuses changed code unless `allow_code_change`, and records each use of it; `run` writes `fresh_restart.jsonl` into a new folder when the orchestrator sets `HG_FRESH_RESTART`. The wall-clock caps restart from the elapsed seconds (first budget) or in full (extension), so a time-budgeted run is not byte-identical, as it never was.

## What a kill loses, and what `--resume` recovers

Since TD-080 a REINFORCE or PPO variant that left saved rows but no usable checkpoint is refused rather than retrained (see [../training/checkpoint.md](../training/checkpoint.md)); this replaces the retraining described below.

A comparison is one process for hours or days, and the kernel, a full disk or a user can end it at any point. Since 0.12.1 the folder says where that happened, and `experiments/run_comparison.py --resume <folder>` (which calls `run(resume_from=folder)` with the same settings) continues it. Stage by stage:

| Killed during | Lost | Left on disk | What `--resume` does |
| --- | --- | --- | --- |
| A variant's training (phase one or the extension) | Every iteration of that variant since its last `save_run`: the whole first budget for a phase-one variant, the extension so far for an extended one. Also any confirmation batches it played | `config.json` of the run; the complete `runs/` folders of the variants finished before it; for an extended variant, its `runs_first_budget/` snapshot | Loads every complete `runs/` variant, trains the killed one from the start (its warm start comes from the restored champion), trains the rest, plays the tournaments for all, writes the report |
| `save_run` of a variant | Nothing of the training; the folder being written has no marker | A `runs/<variant>_*` folder with some files and no `complete.json` | Treats that variant as not done and trains it again; the half folder stays beside the new one (the timestamps differ) |
| The tournament | The tournament games played so far (they are not saved per champion) | Every variant complete under `runs/` | Loads every variant, trains none, plays both tournaments again from seed 50000, writes the report |
| `write` (results, summary, LaTeX, plots, report) | Nothing: the files are written atomically, so each is whole or absent | Every variant, and whichever record files were finished | The same as above: the tournament is replayed (its numbers are not stored before `write`), then the files are written |
| After `complete.json` | Nothing | Everything | Says the folder is complete and does nothing |

The tournament is the one stage whose work is repeated on resume although it was done: it is seeded and deterministic for a given champion, so the replay gives the same numbers, at the cost of the games (75 solo and 75 population games per champion by default).

**Not in 0.12.1: checkpointing a variant mid-training.** Resuming inside a variant, rather than at its boundary, would need the trainer's whole state on disk every few iterations: the policy and value weights (not only the champion), the optimizer's moments (Adam's running mean and variance per weight), the random generator state of the trainer and of every worker's per-game seeds, the curriculum's state (stage, iterations in the lesson, the failed list, the rotating validation seeds), the comparison's bookkeeping (`last_attempt`, the confirmation count, which fix the next batch's seed and alpha share), and the trainer's clock (`_started`), plus the pool-independent seeds so a resumed run and an uninterrupted one play the same games. That is the debt the variant-level resume leaves open.

## Gotchas
- `ComparisonConfig.save_replays_every` (default 0) saves the showcase recording of every Nth iteration per variant to `<run>/replays/<variant>/iteration_NNNN.replay`, which the dashboard's Play tab can load; with 0 nothing is saved. Replays are pickle files of the app's own recordings.

- **The criterion needs the final curriculum stage.** With `curriculum=True` a variant is only tested once `curriculum.finished` is true. A learner that never climbs the ladder is never tested and runs its full budget, however well it wins on stage 0.
- **A variant that never wins never reaches the final stage.** With `lesson_patience` at its default of `0`, a learner that cannot win half of its validation games at a stage stays there for the whole budget; `reached_criterion` is then false and `curriculum_by_method.png` shows where it stalled. That is a result to report, not an error. Setting `lesson_patience` above `0` avoids this by forcing a promotion after that many iterations, but the forced lesson is then recorded in `failed_lessons`, so a comparison between variants with and without patience should read that column before trusting `reached_criterion` alone: a variant that "reached the criterion" after being pushed through a failed lesson learned less than one that earned every stage.
- **Validation win rates are coarse.** REINFORCE, PPO, the GA and NEAT play 2 validation games per iteration by default and imitation plays 1, so each iteration's `val_win_rate` is 0, 0.5 or 1 (imitation: 0 or 1). Averaged over `win_window=5` that is a mean of ten (or five) coin-flip-like results. Raise the trainer's `validation_games` through `Variant.settings` before trusting a criterion crossing.
- **Order matters for warm starts.** `warm_from` only works if the named variant appears earlier in the list. If it does not, or the name is misspelled, the trainer silently starts fresh. Check the first iteration's score against the imitation variant's if you doubt it.
- **Kinds must match.** A neural champion cannot seed NEAT and a NEAT champion cannot seed a neural method; those combinations start fresh. A genetic variant with `TrainingConfig(brain_name="voting")` has kind `"voting"`, which the rule treats like neural, so do not warm a neural method from a voting-brain champion.
- **Pairs are matched by name only.** `ppo_cold` and `ppo_warm` are paired whether or not `ppo_warm` actually has a `warm_from`. Name variants carefully.
- **Settings are mutated.** `_build` sets `workers`, `seed` and `record_showcase` on the settings object you pass in. Make a new object per variant, and do not expect a comparison's trainers to carry showcase recordings unless `save_replays_every` is set.
- **The time budget is checked after each step.** The last step can overrun it. A NEAT generation with a large population can take minutes.
- **The tournament ignores config overrides.** By design, every champion plays the same base arena, roster size and opponent brain. An override such as `chaos` or `num_players` shapes training only.
- **Imitation's curriculum flag does nothing.** `ImitationTrainer` stores the curriculum but never resizes its roster and never calls `observe`, so its curriculum is never `finished` and an imitation variant with `curriculum=True` can never meet the criterion. `run_comparison.py` only enables the curriculum for the four reward methods.
- **Score, survival and kills are means of learner episodes; the win rate is a mean of games.** With one learner per game (the default since 0.10.0) all four average 75 numbers; with 6 learners the first three average 450 and the win rate 75.
- **The ranking heading says score but sorts by win rate.** Two variants with equal win rates are ordered by score. The "best in the tournament" line follows the same order.
- **NaN rows.** If `stop()` interrupts the run, later variants have no learning rows and no tournament entry; the table shows `NaN` and the report's ranking sorts them last.
- **`count_lines` reads files by path.** Moving or renaming a training module breaks it with `FileNotFoundError`.
- **`criteria[name]["confirmation_needed"]` is the nominal count.** With `spend_alpha` on, the count an actual batch needed is in that batch's own record (`needed`, with the level under `alpha`), and it rises with every retry; the report's "then 8 of 60 fresh games" is the first attempt's.
- **`win_bars` in `config.json` stays a plain rate** so `tournament_from_champions.py` and older readers keep working; the margin is in the `criteria` block beside it.
- **`lesson_bars` is checked per variant at `_build`**, so a run with an imitation variant first (no curriculum) creates its folder before a mistyped name is refused on the first curriculum variant.
- **`target_rate` only warns.** A batch too small for the target still runs; the warning is one progress line at start-up and a sentence in the report, not a refusal.
- **A resume restores `runs/` folders only, never `runs_first_budget/`.** A REINFORCE or PPO variant killed in its extension continues from its checkpoint, or is refused without one.
- **A resume overwrites the run's `config.json`** with the current launch's settings plus `resumed_from`, `resumed_variants` and `finished_at`; the runner refuses the resume beforehand if any setting differs, so the content is the same apart from those three keys and `code`.
- **The tournament runs again on resume** even for restored variants, because its numbers live only in memory until `write`. The seeds are fixed, so the numbers are the same; the time is spent again.
- **`stop()` leaves a folder without a marker.** `write` still runs, so `results.csv` and `report.md` exist, but `is_complete` is false and `check_runs.py` says incomplete; by the marker's standard that is right, a stopped run did not finish.
