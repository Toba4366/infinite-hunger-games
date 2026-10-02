# `test_hygiene.py`

**Source:** [tests/test_hygiene.py](../../tests/test_hygiene.py)
**Tests:** [../research/plots.md](../research/plots.md) (`thin`, `overlay_curves`, `timing`, `curve_gif`), [../research/comparison.md](../research/comparison.md) (`ComparisonConfig.stall_windows`, `MethodComparison._stalled_on_final_lesson`, the `stopped_on_final_lesson` column), [../experiments/run_comparison.md](../experiments/run_comparison.md) (`free_gigabytes`, `--min-free-gb`)

## Purpose

Experiment 4 lost a block to a full disk, spent 7,066 iterations of an 8,000-iteration extension on a final lesson a learner was never going to pass, and drew charts with 16,000 markers per line. These tests pin the four pieces of run hygiene 0.10.0 added for that: charts that thin to 2,000 points, an animation capped at 200 frames, a stall rule that ends a variant stuck on its final lesson, and a disk check that refuses to start a run without room for it.

## Concepts you need

**Thinning.** A line of 16,000 points and a line of every eighth point look the same at any screen size, and the second draws eight times faster. `thin` keeps every k-th point and always the last one, so the end of the curve, the number a reader looks for, is exact.

**The stall rule.** The curriculum's patience ends a lesson that is not being passed by forcing the promotion, but there is nothing to promote to after the final lesson. The rule counts the trailing learning rows played on the final lesson and stops the variant once there are `stall_windows` patience windows of them without the win criterion.

**The opponent ladder.** `Variant(curriculum=True)` trains on the five-stage ladder (beat 1, 3, 7, 11, 23 opponents). With a patience of one iteration a learner is pushed up a stage every iteration, which makes the ladder a fast way to reach a final lesson in a test.

## Walkthrough

### `test_thin_keeps_the_shape_and_the_last_point()`

Short lists pass through untouched. Twenty thousand points at the default limit thin to a step of 10, so 2,001 points: the first at 0, the second at 10, and the last at 19,999. A series passed alongside is thinned by the same indices, and several series at once each come back thinned the same way.

### `test_long_charts_draw_quickly_and_the_animation_is_capped(tmp_path)`

A 20,000-row overlay chart and a 20,000-row timing chart write their files. A 1,000-point `curve_gif` has at most 200 frames, read back through Pillow's `n_frames`; a three-point one still has three frames, one point per frame.

### `test_stall_rule_stops_a_variant_on_its_final_lesson(tmp_path)`

One REINFORCE variant on the opponent ladder, one episode per iteration on a 40-by-40 arena of one day, a win criterion of 1.0 that cannot be met, a patience of one iteration and `stall_windows=1`, ten iterations allowed and an extension of five. The learner is forced up a stage per iteration, reaches the fifth stage after four, and the rule stops it on the fifth: `stopped_on_final_lesson` and `iterations` both read 5 in the table, and the report names the rule and shows the iteration. The variant is not extended (`extended_iterations` reads 0 and no first-budget folder exists), because the rule had already judged it stuck.

### `test_stall_rule_is_off_without_patience_or_windows(tmp_path)`

The same ladder with `lesson_patience=0`: the rule never fires, three iterations run, and the column reads `None`.

### `test_disk_check_refuses_to_start_on_a_full_disk(monkeypatch, tmp_path)`

Imports the runner by path (the experiments folder is not a package), replaces `free_gigabytes` with one that reports a single gigabyte, and runs `main()` asking for thirty: it stops with `SystemExit` whose message names the free space, before any training. Then the real `free_gigabytes` is read on the temporary folder and is a positive number.

## Gotchas

- **The stall test counts stages, not a literal.** It reads the ladder's length from `Curriculum(CurriculumConfig()).stages`, so a change to the ladder moves the expected iteration with it.
- **`Variant.curriculum` takes `True`, `False`, `"opponents"` or a lesson-set name**, not a `CurriculumConfig`; the first draft of the stall test passed a two-stage config and failed on an unhashable type in `_make_trainer`.
- **The frame cap is read with Pillow**, which the simulator already depends on for GIFs; no new dependency.
