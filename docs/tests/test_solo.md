# `test_solo.py`

**Source:** [tests/test_solo.py](../../tests/test_solo.py)
**Tests:** [../training/common.md](../training/common.md) (`IterationStats`, `EventLog`, `memory_mb`, `Curriculum.last_judged`), [../research/comparison.md](../research/comparison.md) (`ComparisonConfig`, `MethodComparison.run_tournament`, `progress_line`, `summarise_tournament`), [../training/reinforce.md](../training/reinforce.md), [../training/genetic.md](../training/genetic.md), [../training/neat.md](../training/neat.md), [../training/imitation.md](../training/imitation.md) (the one-learner defaults)

## Purpose

Release 0.10.0 changed what the project measures. One learner per game became the default for every trainer and for the tournament, so a win rate is the learner's own and not a population capture rate; every learning row names the lesson it was played on and what the lesson was judged on; kills are split into kills of opponents and kills of other learner copies; the event log no longer drops its early entries; and the comparison plays two tournaments, the solo benchmark and the six-copy population measure, so results can be compared with the four experiments that came before. These tests pin each of those down, with the smallest arena that still runs a game.

## Concepts you need

**Population capture rate against solo win rate.** With six copies of one policy in a game, a game counts as won when any copy is the last tribute standing: six tickets in one draw. With one copy, the win is the tribute's own. The two rates are not comparable, which is why both tournaments exist and why the solo one is the headline.

**Judged metric.** Each lesson is judged on one number (survival share, hunt rate, win rate and so on) against a bar. The curriculum computes it every iteration; since 0.10.0 it also hands it to the trainer, which writes it on the row, so a log line can say "judged hunt_rate 0.40 / 0.50" instead of leaving the reader to guess from the win rate.

**Peak resident memory.** The operating system's count of the most memory the process has held. A run that is swapping shows it here first.

## Walkthrough

### `test_one_learner_per_game_is_the_default_everywhere()`

Reads the defaults straight from the four trainer settings classes and `ComparisonConfig`: `learners_per_game` is 1 everywhere, `episodes_per_epoch` is 24 (the same 24 trajectories per update that 4 games of 6 copies gave), `validation_games` is 6 for REINFORCE and the genetic algorithm, `tournament_learners` is 1 and `population_tournament_learners` is 6. A changed default fails here first.

### `test_learning_rows_carry_the_lesson_and_its_judgement()`

One REINFORCE epoch on the combat lessons, one game, no validation. The row's `lesson` is `survive`, its `judged_metric` is `survival`, its `judged` value lies in 0 to 1 and its `judged_bar` equals the first stage's threshold; `kills` and `copy_kills` are non-negative and `memory_mb` is positive. `to_row()` keeps the three names, so `learning.json` and the progress line see the same fields.

### `test_to_row_writes_a_nan_extra_as_null()`

A bare `IterationStats` with `extra={"kl": nan, "epochs": 0}`. `to_row()` turns the NaN into `None` and leaves the integer alone, so `json.dumps` writes `"extra_kl": null` (the standard token) rather than `NaN` (the non-standard one Python emits by default and strict readers refuse). Read back through `pd.DataFrame`, the value is missing by `pd.isna`; the check is not `np.isnan`, because a column that is `null` in every row comes back as object dtype holding `None`, which `np.isnan` rejects.

### `test_progress_line_names_the_lesson_and_the_judgement()`

A hand-built row on `hunt 1 passive` renders as `iteration 7: hunt 1 passive (1 opponents, judged hunt_rate 0.40 / 0.50), ...` with the survival share (288 of 576 ticks is 0.50), the kills with the copy share in brackets, and the memory at the end. A row without a curriculum renders `stage 0 (23 opponents),` with no judgement, so runs without lessons keep a readable line.

### `test_tournament_summary_separates_opponent_kills()`

Two hand-made game results: one won with two kills of which one was a copy, one lost with none. The summary averages returns, survival and kills over the two outcomes, the win rate over the two games, and reports `mean_opponent_kills` of 0.5 beside `mean_kills` of 1.0. The rebuild script uses the same function, which is why it is tested here and not there.

### `test_event_log_keeps_every_event_unless_capped()`

Seven hundred events into a default log: all kept, the first still first (0.9.0's cap of 500 lost the early growth events of every long run). Thirty into a log capped at ten: the newest ten. And `memory_mb()` is positive.

### `test_comparison_runs_the_solo_and_population_tournaments(tmp_path)`

The smallest comparison that fights: the imitation teacher and a warm REINFORCE start, one iteration each, two tournament games, one copy in the benchmark and two in the population tournament. Both tournaments ran for both champions; the table has the `tournament_opponent_kills` and `population_*` columns filled; `plots/population_win_rate.png` exists; the report says "1 learner copy per game" and has the "Population tournament (2 copies per game" heading; `summary.json` carries the `population_tournament` key.

### `test_imitation_validates_on_six_solo_games_by_default()`

The imitation trainer built with defaults has one learner and six validation games, and its one learner sits in roster slot 0.

## Gotchas

- **The tiny arena is one day on a 40-by-40 map.** Games end in 24 ticks, which is why one iteration and a two-game tournament fit in a few seconds; nothing here measures learning.
- **The population tournament uses two copies, not six**, to keep the test fast; the default of six is checked by the first test, not exercised.
- **`copy_kills` is zero by construction with one learner**; the split only carries information when a run sets `learners_per_game` above 1, as the population tournament does.
