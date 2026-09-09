# `test_behaviour.py`

**Source:** [tests/test_behaviour.py](../../tests/test_behaviour.py)
**Tests:** [../experiments/analyze_behaviour.md](../experiments/analyze_behaviour.md) (`play`, `evaluation_vector`, `analyze`)

## Purpose

The behaviour report is the evidence the reward experiments are judged on, so its numbers must be in range, its unmeasured states must stay unmeasured, and its files must land where the results pages expect them. These tests run the script end to end on a fake run folder with one random champion.

## Concepts you need

**Importing the script.** `experiments/` is not a package, so the test inserts that folder into `sys.path` and imports `analyze_behaviour` by name.

**A fake run folder.** `config.json` with the default base config and one variant, and `runs/tiny_<stamp>/champion.json` holding a random 8-unit network in the shared champion shape.

**Running it.** `python -m pytest tests/test_behaviour.py -q`. A few seconds: it plays four tiny games (eight tributes, two days).

## Walkthrough

### `test_evaluation_vector_has_every_measure_in_range(tmp_path)`

Two games on a 40 by 40 arena. The vector counts two games and some decisions; every share is either in `[0, 1]` or `nan`; a share cannot be reported without decisions behind it (`combat_decisions_hurt` above zero or the hurt share unmeasured); the causes of death are a JSON dictionary.

### `test_analyze_writes_the_report_and_charts(tmp_path)`

The end-to-end run writes `behaviour.md`, `behaviour.csv`, `attack_by_field.png` and `fight_or_flight.png`, and the report names the variant.

### `test_a_folder_without_champions_fails_loudly(tmp_path)`

A folder with a config but no run folders raises `FileNotFoundError` mentioning `champion.json` instead of writing an empty report.

### `test_first_attack_and_resource_numbers_are_in_range(tmp_path)`

Checks five vector entries added after the first three tests were written: `attacked_share` (the fraction of tracked copies that ever attacked) is in `[0, 1]` or unmeasured; `first_attack_decisions` (mean decisions made before that first attack, over the copies that attacked) is a non-negative count, or unmeasured; `mean_placement` is between `1` and `num_players`; `mean_thirst_at_drink` (how low the thirst bar was, on average, at the moment of drinking) and `need_death_share` (the share of deaths caused by thirst or hunger) are each in `[0, 1]` or unmeasured. It also checks the telemetry `first_attack` list directly: with two games and the tournament's usual six tracked copies, `BehaviorTelemetry.merge` produces exactly `12` entries, one per copy per game, confirming the raw list behind `attacked_share` and `first_attack_decisions` has the count the vector's averages assume.

## Gotchas

- **Real games are played**, so the tiny config matters for speed.
- **The charts are real PNGs** drawn on the Agg backend; a matplotlib problem shows here first.
- **`first_attack` uses `-1` as "never attacked", not `nan`.** `evaluation_vector` filters these out (`n >= 0`) before averaging into `first_attack_decisions`; a copy that never attacked contributes to `attacked_share`'s denominator but not to `first_attack_decisions`'s mean.
