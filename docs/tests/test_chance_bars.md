# `test_chance_bars.py`

**Source:** [tests/test_chance_bars.py](../../tests/test_chance_bars.py)
**Tests:** [../training/common.md](../training/common.md) (`win_bar`, `CurriculumConfig.learners` and `chance_multiple`, `Curriculum.stages`), [../research/comparison.md](../research/comparison.md) (`ComparisonConfig.chance_multiple`, `MethodComparison.win_bars`, `learners`, the `win_bar` column and the report sentence)

## Purpose

0.10.0 trains one learner per game, and one learner among 23 opponents wins by luck one game in 24. A fixed bar of half the games, six times chance, was never going to be met (the imitation champion measured solo won 1 of 75), so every win bar became the stated share capped at twice chance. These tests pin the arithmetic, the lessons that take it from the learner count, and the comparison that holds each variant to its own bar and says so in its report.

## Concepts you need

**Chance.** With L learner copies among N opponents, a game is won when any copy is the victor, so the chance of winning by luck is L / (N + L): 1 / 24 for one learner against 23, 6 / 29 for six copies.

**A cap, not a replacement.** The bar is `min(threshold, multiple x chance)`. Where chance is high (one or three opponents) the stated 0.5 stands; where it is low the cap takes over.

## Walkthrough

### `test_win_bar_is_the_threshold_capped_at_a_multiple_of_chance()`

One learner up the ladder reads 0.5, 0.5, 0.25, 0.167, 0.083; six copies 0.5 until the full field, then 0.414; `None`, a zero multiple or no opponents leave the threshold alone; a multiple of three asks 0.125 of the full field.

### `test_lessons_and_the_ladder_take_the_chance_bars_from_the_learner_count()`

On the combat lessons with one learner, beat 1 is 0.5, beat 7 is 0.25, beat 23 and generalise are 0.083, while the survival and hunting bars are untouched; with six learners the last bar is 0.414; the opponent ladder ends at 0.083, or at 0.5 with the cap switched off.

### `test_comparison_holds_each_variant_to_its_own_bar(tmp_path)`

One REINFORCE variant on the ladder for one iteration: the comparison records one learner and a bar of 0.083, the table's `win_bar` column carries it, and the report names 8.3%. With `chance_multiple=None` the bar is the stated 0.5.

## Gotchas

- **The bars are rounded to three decimals in the assertions** because 2 / 24 and 12 / 29 are not short decimals.
- **The comparison test trains for one iteration** on a 40-by-40 arena of one day, so it runs in seconds; the bar is set at build time, before any training.
