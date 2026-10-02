# `test_lessons.py`

**Source:** [tests/test_lessons.py](../../tests/test_lessons.py)
**Tests:** [../training/common.md](../training/common.md) (`Stage`, `CurriculumConfig.lessons`, `Curriculum.stages`, `stage_spec`, `describe`, `observe`, `apply_overrides`, `stage_config`, `episode_config`), with [../config.md](../config.md) (`SimulationConfig`)

## Purpose

The lesson curriculum changes what a stage is: not just a number of opponents but a set of rules and a promotion metric of its own, with per-episode variation in the last lesson. These tests pin down four things: the old ladder still behaves exactly as before, the lessons are the eight the research guide describes and are judged on the right metric, a stage's config has the right roster and rules without touching the base config, and the generalisation lesson varies the rules by seed and reproducibly.

## Concepts you need

**Stage.** `Stage(name, opponents, overrides, variants, metric, threshold)`. `overrides` apply to every game of the stage; `variants` are alternative override sets, one of which is picked per training episode.

**Promotion metrics.** `"win_rate"` (share of validation games won), `"survival"` (share of the game the learner's copies stayed alive, 0 to 1), `"score"` (mean return).

**Running it.** `python -m pytest tests/test_lessons.py -q`. Under a second; no games are played.

## Walkthrough

### `test_opponent_ladder_is_unchanged()`

`Curriculum(CurriculumConfig())` has stages with 1, 3, 7, 11 and 23 opponents judged on wins, starts against one, and is promoted on the fifth majority-win iteration, exactly as before the lessons existed.

### `test_lessons_start_with_survival_and_end_with_generalisation()`

`CurriculumConfig.lessons()` gives `survive`, `survive the rules`, five `beat N` lessons and `generalise`, with 0, 0, 1, 3, 7, 11, 23 and 23 opponents. The first lesson is judged on survival: five iterations with a perfect win rate but half-game survival do not promote (the bar is the voting brain's 0.93 since 0.10.3); five with 95 percent survival pass the window and owe a confirmation batch, and `confirm(0.95, 60)` promotes. `describe()` then reads `survive the rules (0 opponents)`, and the curriculum is not finished.

### `test_stage_config_applies_opponents_and_rules()`

The `survive` stage on a 40 by 40 base config with six learners gives a 6-player game with the circle and sponsors off, while the base config still has them on. `beat 7` gives 13 players. `apply_overrides` reaches a nested setting (`neural.hidden_layers`) and accepts an enum as its string value (`layout: "cornucopia"`).

### `test_episode_config_picks_a_variant_by_seed()`

Sixty seeds through the `generalise` stage produce at least four distinct rule sets, the same seed always gives the same rules, and a stage without variants returns the stage config object itself.

### `test_patience_promotes_and_records_the_failed_lesson()`

`CurriculumConfig.lessons(window=2)` with `max_iterations_per_stage` set to `3`: a lesson stuck at `0.0` survival for three iterations in a row is promoted on the third anyway (`[False, False, True]`), because patience ran out rather than because the bar was met. That lesson's name (`"survive"`) is added to `curriculum.failed`, and `last_promotion_forced` is `True`. The next lesson (`"survive the rules"`, bar `0.95` since 0.10.3) is then earned properly: two perfect iterations pass the window (`[False, False]`, because a passed window owes a confirmation batch since 0.10.3), `confirm(1.0, 60)` promotes, nothing new is added to `failed`, and `last_promotion_forced` is `False`. `failed` accumulates across the whole run, so it still shows `["survive"]` after the second, honestly-earned promotion.

### `test_comparison_applies_the_lesson_patience_to_every_curriculum()`

`ComparisonConfig.lesson_patience` reaches `max_iterations_per_stage` on the curriculum `MethodComparison._build` constructs, whether the variant asks for the classic opponent ladder (`curriculum=True`) or the named lessons curriculum (`curriculum="lessons"`). Both variants' built curricula report `config.max_iterations_per_stage == 7` when the comparison is given `lesson_patience=7`, confirming the setting is not silently lost for one curriculum kind.

### `test_comparison_rejects_an_unknown_curriculum_name()`

`MethodComparison._build` on a `Variant` with `curriculum="lesson"` (a typo for `"lessons"`) raises `ValueError`. Without the guard the string would be truthy and silently select the opponent ladder.

### `test_the_fine_lessons_recover_between_feed_and_the_rules()`

`lessons(masked=True, fine=True, combat=True)` inserts a third fine-grained lesson, `"recover"`, between `"feed"` and `"survive the rules"` (stage names now start `["hydrate", "feed", "recover", "survive the rules"]`). `recover` is judged on `metric="loot_rate"` against no opponents, with sponsors switched on (so parachutes drop loot to find). Its input mask includes loot-here (index 22) and medkits-carried (index 8); its action mask includes pick-up (index 4) and heal (index 5). On the `recover` stage, five iterations of perfect survival, kills and hunts do not promote (none of those is the lesson's metric), while five iterations with `loots=1.0` pass the window (judged against the random brain's luck rate of 0.42 since 0.10.2) and owe a confirmation batch instead of promoting; `confirm(60, 60)` then moves the curriculum from stage 2 to stage 3.

## Gotchas

- **Survival is a share, not ticks.** Trainers divide the mean ticks survived by `config.ticks_per_game` before calling `observe`.
- **Validation games are not varied.** Only training episodes go through `episode_config`; validation plays the stage's base rules on fixed seeds so the win rate stays comparable across iterations.
- **A patience-forced promotion and an earned one look the same to `curriculum.stage`.** Only `last_promotion_forced` and the accumulating `failed` list distinguish "the bar was met" from "time ran out"; a reader of `stage` alone cannot tell which happened.
- **`loots`, `hunts` and `kills` are all optional keyword arguments to `observe`**, defaulting to `0.0`; a caller that judges a lesson on `loot_rate` but forgets to pass `loots` will find the lesson can never be promoted on merit, only by patience.
