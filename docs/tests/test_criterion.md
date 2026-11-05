# `test_criterion.py`

**Source:** [tests/test_criterion.py](../../tests/test_criterion.py)
**Tests:** [../training/common.md](../training/common.md) (`CurriculumConfig.margin`, `spend_alpha`, `bars`; `Curriculum.margin`, `needed`, `bar`, `confirm`, `attempts`; `spent_alpha`, `games_for_power`, `run_confirmation`), [../research/comparison.md](../research/comparison.md) (`ComparisonConfig.margin`, `target_rate`, `spend_alpha`, `lesson_bars`; `MethodComparison._criterion_for`, `_confirmed`, `_make_curriculum`, `run`, `report`), [../experiments/run_comparison.md](../experiments/run_comparison.md) (`build_parser`, `comparison_config`, `parse_lesson_bars`)

## Purpose

Release 0.11.0 changed how a promotion and the win criterion are judged, in three ways experiment 5's write-up asked for ([../results/frontier/paper.md](../results/frontier/paper.md), section 5): the wins can be tested against chance plus a margin, so passing means beating luck by a stated amount; the significance level is spent across the confirmation attempts on one lesson, so a learner retried often enough cannot pass a batch by luck; and one lesson can be judged on a plain rate for an ablation. Each of those changes a number a reader of a run must be able to trust, and each has an "off" setting that must reproduce the 0.10.3 numbers exactly. These tests pin the numbers at both settings, and check that the three runner flags that carry the rules really reach the comparison.

## Concepts you need

**The 0.10.3 numbers.** One learner among 23 opponents wins a game by luck with probability 1 / 24. At alpha 0.01 the window of 30 validation games needs 5 wins and the confirmation batch of 60 needs 8. Those two counts are the reference every "off" setting must reproduce.

**Margin.** With `margin` 0.1 the null rate is 1 / 24 + 0.1, and `significant_wins` asks for more: the top win lesson (`beat 23`) and the runner's criterion move; `beat 1` to `beat 11` do not.

**Alpha spending.** The k-th confirmation attempt on a lesson is judged at `alpha / (k (k + 1))`: 0.005, 0.00167, 0.00083, ... whose sum stays below alpha. The count a batch needs then never falls from one attempt to the next.

**Power.** `games_for_power(null, target, alpha)` is the smallest batch at which a learner at the target rate passes the test eight times in ten. A larger target needs no more games than a smaller one.

**Importing the runner.** `experiments/` is not a package, so the test inserts the folder into `sys.path` and imports `run_comparison`; nothing runs at import time.

**Running it.** `MPLBACKEND=Agg python -m pytest tests/test_criterion.py -q`. About five seconds; the last test trains one REINFORCE iteration on a 30-cell arena and plays one tournament game.

## Walkthrough

### `_lessons(**fields)`, `_stage(curriculum, name)`, `_variant()`

Helpers: the lesson curriculum with one learner and six validation games per iteration (30 window games) and any config fields set; a lesson looked up by name; one REINFORCE variant on the opponent ladder with six validation games, so the criterion's numbers are the reference ones.

### `test_margin_zero_reproduces_the_0_10_3_numbers()`

With the margin set to 0 the criterion dictionary says 5 of 30, 8 of 60, margin 0 and chance 1 / 24; the curriculum's `needed` for `beat 23` says 5 of 30 and 8 of 60; every lesson's `margin` is 0.

### `test_the_default_margin_is_0_03_and_asks_7_of_30_then_10_of_60()`

The 0.11.1 default: both configs carry 0.03, the runner's criterion for one learner among 23 asks 7 of 30 then 10 of 60, the curriculum's `beat 23` asks the same, and `beat 1` keeps its 22 of 30.

### `test_margin_raises_the_top_win_lesson_and_the_criterion_and_nothing_else()`

Two lesson curricula, one with `margin` 0.1. `beat 23` needs more in the window and the batch, and exactly `significant_wins(60, 1 / 24 + 0.1, 0.01)`; every other lesson's `needed` and `margin` are unchanged. On `beat 23` itself five iterations at 5 of 30 leave the plain curriculum owing a batch and the strict one not. The comparison's criterion carries `margin` 0.1 in `chance`, `needed` and `confirmation_needed`, and `_make_curriculum` passes it on.

### `test_alpha_spending_levels_sum_below_alpha_and_the_counts_do_not_fall()`

The first five levels are alpha / 2, alpha / 6, ... and sum to under alpha; each is smaller than the last; the counts they ask for at 60 games are non-decreasing from 8; `spend=False` gives alpha.

### `test_the_recorded_confirmation_names_its_level()`

On the ladder a passed batch records `alpha` 0.005 and resets `attempts`; with `spend_alpha` off a failed first attempt records 0.01 and a second attempt still needs 40 of 60 (the 0.10.3 count against one opponent); a survival lesson records `None`. `run_confirmation` writes `alpha 0.005` into the event line and the learning row. The runner's `_confirmed` judges the first attempt at 0.005 and the second at alpha / 6, with a count that does not fall.

### `test_a_bar_override_replaces_the_counts_of_the_named_lesson_only()`

`bars={"beat 1": 0.6}`: `beat 1` needs 18 of 30 and 36 of 60 in place of 22 and 41, `beat 3` keeps its significance count. On the lesson, five iterations at 18 of 30 pass the window with a judged bar of 0.6; 35 of 60 fail the batch and 36 pass, with `alpha` `None` and the p-value still recorded. Through the comparison the override reaches the curriculum, the runner's criterion keeps 5 and 8, and `lesson_bars={"beat 2": 0.6}` raises `ValueError` naming `beat 1` among the known lessons.

### `test_games_for_power_reaches_the_power_and_falls_with_the_target()`

For targets 0.15, 0.2, 0.3 and 0.5 at the full field the sizes are non-increasing; each reaches power 0.8 by `binomial_tail` and the size one below it does not; a target equal to the null raises `ValueError`.

### `test_the_flags_parse_and_reach_the_comparison_config()`

`comparison_config(build_parser().parse_args([]))` has margin 0, no target rate, spending on and no overrides. With `--margin 0.05 --target-rate 0.2 --no-spend-alpha --lesson-bar "beat 1=0.6" --lesson-bar "beat 3=0.5"` the config carries all four. `parse_lesson_bars` refuses a spec without a rate and a rate above 1.

### `test_a_run_records_the_criteria_and_warns_when_the_batch_is_too_small(tmp_path)`

A real one-iteration run with `confirmation_games` 10, `target_rate` 0.3 and `margin` 0.05: the progress lines carry the warning with the batch size `games_for_power` gives and the 10 the run plays; `config.json` has `criteria` with the margin and the null rate beside `win_bars`; the report names "luck plus a margin of 0.05", the power sentence and the spending rule.

## Gotchas

- The reference count of 40 (one opponent, 60 games, alpha 0.01) appears only under `spend_alpha=False`; with spending on, the same batch on a second attempt needs 42. `tests/test_significance.py` was updated at 0.11.0 for exactly this.
- The last test writes a run folder under `tmp_path`; it is the only slow test in the file.
- `games_for_power` is capped at 1,000 games, so a target very close to the null raises rather than returning a huge batch; the test keeps its targets well above 1 / 24.
