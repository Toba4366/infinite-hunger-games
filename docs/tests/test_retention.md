# `test_retention.py`

**Source:** [tests/test_retention.py](../../tests/test_retention.py)
**Tests:** [../training/retention.md](../training/retention.md) (`retention_panel`), [../training/common.md](../training/common.md) (`Curriculum`, `CurriculumConfig`, `LearnerSpec`, `Stage`), [../training/reinforce.md](../training/reinforce.md) (`ReinforceTrainer`, `RLConfig`), [../experiments/analyze_retention.md](../experiments/analyze_retention.md) (`matrix`, `retention_rows`, `analyze`)

## Purpose

A curriculum only checks the lesson a learner is on right now; nothing stops later training from quietly ruining an earlier skill (catastrophic forgetting, see [../training/retention.md](../training/retention.md)). `retention_panel` measures this by replaying the champion on every lesson already passed and reporting whether it still passes them, and `experiments/analyze_retention.py` turns a whole run's worth of these panels into a matrix that shows drift over training. These tests check the panel's numbers are complete and in range, that the trainer actually calls it after every promotion (and not otherwise), and that the analysis script builds the right matrix and flags the right cells as forgotten.

## Concepts you need

**The judged value.** Every `Stage` names one metric it is judged on. `retention_panel` replays the lesson and reports `win_rate`, `survival` and `kills` regardless of which one the lesson actually uses, plus a `judged` field that picks out the one that matters for that lesson, so a reader can see the whole picture next to the number that decided the promotion.

**Forgotten.** A lesson counts as forgotten when its judged value, replayed later, has fallen below the threshold that earned its promotion the first time. `experiments/analyze_retention.py`'s `matrix` function computes this per cell as `judged < threshold`.

**The retention matrix.** One row per promotion (indexed by the iteration at which it happened), one column per lesson passed by then. A cell is `NaN` when that lesson had not yet been passed at that promotion (the script never fabricates a number for an untested lesson).

**`STAGES` in this test file.** Three stages that all promote immediately (`threshold=-1e9`, a bar no score can miss), used so a short, fast run still produces two real promotions to observe.

**Running it.** `python -m pytest tests/test_retention.py -q`. A few seconds; several tiny games are played and one PNG heatmap is written to a temporary folder.

## Walkthrough

### `test_panel_reports_every_passed_lesson_with_its_metric_and_bar()`

A random policy replayed on the first two stages, one game each. The panel has exactly the two lesson names as keys, in order. Every row's `metric`, `threshold` and `games` match what the stage asked for, and `survival`, `win_rate` and `kills` are each in a sensible range (`0.0` to `1.0`, or `>= 0.0` for kills). `STAGES` marks every stage `metric="score"`, and `retention_panel` has no return figure to replay a score against, so it falls back to `win_rate`; the test checks `judged == win_rate` for exactly that reason.

### `test_trainer_measures_retention_after_each_promotion()`

With `retention_games=1`, a two-epoch run that promotes twice stores a retention panel in the record's extras after each promotion: the first covers just the first lesson, the second covers the first two, matching the lessons actually passed by then. The event log records a `"retention"` line every time. A second trainer, run without `retention_games`, has no `"retention"` key in its last record at all — the feature is opt-in and leaves nothing behind when it is off.

### `test_analysis_builds_the_matrix_and_flags_forgetting(tmp_path)`

Three hand-built `learning.json` rows: no retention at iteration 0, lesson `"a"` passing comfortably at iteration 3, then at iteration 9 lesson `"a"` has slipped below its bar while a new lesson `"b"` passes. `matrix` turns this into a table with columns `["a", "b"]` and rows `[3, 9]`; the untested cell (`b` at iteration 3) is `NaN`, and the `forgotten` table is `True` only for `a` at iteration 9. Then the full `analyze(tmp_path)` end-to-end run writes `retention.md` and a `v_1.png` heatmap into the run's `retention/` folder, and the word "Forgotten" appears in the report — the script says plainly when something slipped rather than only showing a chart.

### `test_panel_replays_hunt_and_loot_lessons_on_their_own_rates()`

Two hand-built stages: a hunting lesson with one opponent judged on `hunt_rate`, and a recover lesson with no opponents and sponsors on judged on `loot_rate`. `retention_panel` replays two games of each and returns both rows; each row's `judged` value is its own rate (`hunt_rate` for the hunt row, `loot_rate` for the recover row), and both rates sit between 0 and 1 in every row. Until 0.9.0 the judged lookup did not know these two metrics and raised `KeyError`, which is why retention could not be switched on with the combat lessons; this test pins the fix.

## Gotchas

- **`retention_games=0` is the default everywhere**, so a run has no retention data unless explicitly asked for it; do not expect `extra_retention` to exist on an ordinary run's rows.
- **The matrix's columns follow the order lessons first appear across the rows**, not the curriculum's own stage order, though in practice these usually agree because lessons are passed in order.
- **A cell being `NaN` and a cell being `False`-forgotten mean different things.** `NaN` means the lesson had not yet been tested at that promotion; `False` means it was tested and still passed. Reading a `NaN` as "not forgotten" would overstate how much was actually checked.
- **`analyze` warns rather than raising** when no variant in the run has any retention rows at all — a likely sign the run was played without `retention_games`, not a bug in the script.
