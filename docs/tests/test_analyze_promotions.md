# `test_analyze_promotions.py`

**Source:** [tests/test_analyze_promotions.py](../../tests/test_analyze_promotions.py)
**Tests:** [../experiments/analyze_promotions.md](../experiments/analyze_promotions.md) (`lesson_chance`, `ledger`, `analyze`)

## Purpose

The promotion ledger is read by people deciding whether a learner earned its lessons, so its counts must be exact. These tests build learning rows by hand, with batches placed where a run would place them, and check every column.

## Walkthrough

### `test_lesson_chance_comes_from_the_roster_or_the_lesson()`

Wins use the roster (0.5 against one, 1 / 24 against 23, 6 / 29 for six copies), the hunting and loot lessons their measured rates (0.03, 0.42), the survival lessons none.

### `test_ledger_counts_attempts_confirmations_lucky_passes_and_the_exit()`

Three lessons in one history: beat 1 with a failed batch at iteration 4 and a passed one at 9 (two attempts, one confirmed, merit, first candidate 4, an expected lucky count of two chance tails at 40 of 60, skill at exit 0.8 against 22 of 30); beat 3 left on patience with no attempts and a skill of 0.2; beat 7 still being trained after three iterations.

### `test_analyze_writes_the_ledger_and_a_chart_for_a_fake_run(tmp_path)`

A fake run folder with one variant gets `promotions.csv`, `promotions.md` and a chart; the table lists beat 1 as merit and beat 3 as still there, and the report states the totals.

## Gotchas

- **Rows carry `lesson` and `opponents` since 0.10.0**; the ledger reads the lesson's luck rate from those, so a row without them reads as a win lesson with no opponents and no luck rate.
