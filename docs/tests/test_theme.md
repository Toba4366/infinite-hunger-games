# `test_theme.py`

**Source:** [tests/test_theme.py](../../tests/test_theme.py)
**Tests:** [../ui/theme.md](../ui/theme.md) (`contrast`, the tokens, `SERIES`, `apply_theme`)

## Purpose

The tokens are the one place the dashboard's colours live, so the one thing worth testing is the rule they must obey: every text colour reads at 4.5 to 1 or better on every background it sits on, and the theme still builds without a window.

## Walkthrough

### `test_every_text_colour_clears_the_contrast_floor_on_every_background()`

`TEXT`, `MUTED`, `GOLD` and `GOOD` against `WINDOW`, `PANEL` and `FRAME`, and `TEXT` on `CRIMSON`, all at least 4.5; black on white rounds to 21 and a colour on itself is 1.

### `test_the_series_palette_has_eight_distinct_colours()`

Eight different hex colours.

### `test_the_theme_builds_and_binds_without_a_window()`

`apply_theme` inside a bare Dear PyGui context, torn down in a `finally`.

## Gotchas

- **Changing a token below the floor fails this test**, which is the point: a new grey for notes must still read on a frame.
