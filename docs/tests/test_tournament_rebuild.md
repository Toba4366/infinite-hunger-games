# `test_tournament_rebuild.py`

**Source:** [tests/test_tournament_rebuild.py](../../tests/test_tournament_rebuild.py)
**Tests:** [../experiments/tournament_from_champions.md](../experiments/tournament_from_champions.md) (`criterion`, `final_stage`, `rebuild`), read back through [../experiments/analyze_comparison.md](../experiments/analyze_comparison.md) (`load_run`) and compared with [../research/comparison.md](../research/comparison.md) (`MethodComparison.table`)

## Purpose

`tournament_from_champions.py` stands in for the end of a comparison that died. These tests pin down the two things it must get right: the win criterion judged exactly as the comparison judges it, and output files in the shape the analysis script reads.

## Concepts you need

**Importing the scripts.** `experiments/` is not a package, so the test inserts that folder into `sys.path` and imports both scripts by name.

**A fake run folder.** `config.json` with a tiny base config (six tributes, one day, an 8-unit network), two variants, and champion and learning files under `runs/` and `runs_first_budget/`.

**Running it.** `python -m pytest tests/test_tournament_rebuild.py -q`. A few seconds; it plays four tiny games.

## Walkthrough

### `test_criterion_needs_a_full_window_at_the_final_stage()`

Six rows, promoted from stage 0 to stage 1 at the third row, with validation win rates 1, 1, 0, 0.5, 1, 0.5. With a window of 2 and final stage 1 the criterion is met at iteration 5 (the window 1.0 and 0.5 sits entirely on stage 1; the two earlier wins were played at stage 0 and do not count), at 50 seconds. With final stage 2 it is never met; with no criterion it returns `(None, None)`.

### `test_rebuild_writes_the_comparison_shape_the_analysis_reads(tmp_path)`

The variant `done` has a final folder of four rows and a first-budget snapshot of two; `cut` has only a first-budget folder. After `rebuild(tmp_path, workers=1)`:

- `analysis.load_run` reads the folder back: `done` has two extended iterations, `cut` none.
- `done`'s final folder carries a `verdict.json` with `failed_lessons: ["hunt"]` and `stalled: 3`, and its row shows `failed_lessons` `hunt` and `stopped_on_final_lesson` 3; `cut` has no verdict (as a run older than 0.12.1 would) and keeps the empty defaults.
- `summary.json`'s `champion_from` says `done` came from `runs` and `cut` from `runs_first_budget` (since 0.12.2 the provenance lives there, not in a column of its own).
- The rebuilt `results.csv` has exactly the columns, in the same order, that a live `MethodComparison(base, ComparisonConfig(), [Variant("done", "reinforce")]).table()` writes; the comparison object costs nothing to build, since `table()` reads only its dictionaries.
- Both champions have two tournament games and a win rate in range.
- `results.csv` and `REBUILT.md` exist, and `done` keeps its four learning rows.

### `test_final_stage_follows_every_lesson_curriculum_kind()`

`final_stage(False)` is `None` and `final_stage("opponents")` is 4. For each of the five lesson names the comparison accepts (`lessons`, `lessons_masked`, `lessons_combat`, `lessons_full`, `lessons_fine`) the result equals the last index of the curriculum built with the same flags, and the fine curriculum's index is above the full one's, because hydrate, feed and recover replace the single survive lesson. Until 0.9.0 the script knew only the first three names, so a `lessons_fine` run rebuilt after a crash would have been judged at the wrong final lesson.

## Gotchas

- **Real games are played**, so the tiny config matters: a bigger one would make the test slow.
- **Column names are shared with the comparison's `table()`** through `result_row`, so a column added there appears in a rebuilt table too; the column-order assertion is what catches a rebuild that stopped using the shared builder.
