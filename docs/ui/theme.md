# `ui/theme.py`

**Source:** [hunger_games/ui/theme.py](../../hunger_games/ui/theme.py)
**Depends on:** [../research/plots.md](../research/plots.md) (`SERIES`, the charts' own palette, re-exported here); `dearpygui` (imported inside `apply_theme` only, so the tokens load without the GUI)
**Used by:** [app.md](app.md) (`run` calls `apply_theme`; every explanatory line uses `MUTED`, every heading `GOLD`, the status line `GOOD`), [block_editor.md](block_editor.md) (`NOTE` is `MUTED`), [screenshots.md](screenshots.md) (`apply_theme` before the capture), `tests/test_theme.py`

## Purpose

Before 0.11.0 the dashboard's colours lived in one theme method and in thirty-odd literal tuples across the tabs, so a change meant hunting them down. This module names every colour, spacing and rounding once, as *design tokens*: the dashboard, the block editor and the research charts read them from here, and the whole interface changes together. The values follow the dense dark dashboard system the UI/UX design database recommends for a data tool (slate backgrounds, near-white text, a muted grey for notes), with the project's two accents kept: crimson for the one action a tab offers, gold for a highlight or a selection.

## Concepts you need

**Design tokens.** Named values (a colour, a spacing) that code refers to instead of literals. The point is not the names but the single place: one edit, every widget.

**Contrast ratio.** The relative luminance of the lighter colour plus 0.05, over the darker plus 0.05. Body text needs 4.5 to 1 against its background to be read comfortably; `contrast` computes it and the test holds every text colour to it on every background. Here `TEXT` on `WINDOW` is 17 to 1, `MUTED` on a frame 5.2 to 1.

**Colour-blind-safe series.** `SERIES` is Okabe and Ito's eight-colour set, chosen so lines stay distinct for readers with the common colour deficiencies; charts take their colours from it in order.

## Walkthrough

### The tokens

| Token | Value | Where it shows |
| --- | --- | --- |
| `WINDOW`, `PANEL`, `FRAME`, `FRAME_HOVER`, `FRAME_ACTIVE`, `BORDER` | slate, darker to lighter | the window, the three panels, every input frame, borders |
| `TEXT`, `MUTED` | near-white, grey | labels and values; explanations and notes |
| `CRIMSON`, `CRIMSON_HOVER`, `CRIMSON_ACTIVE` | the Capitol's red | buttons, the active tab, the window title |
| `GOLD`, `GOLD_ACTIVE` | gold | sliders, check marks, headings, the learner's star |
| `GOOD` | green | the status line |
| `SERIES` | eight hex colours | chart series, in order; owned by the charts module and re-exported here, so the research package never imports the UI |
| `FRAME_PADDING`, `ITEM_SPACING`, `WINDOW_PADDING`, `ROUNDING` | pixels | the spacing scale |

### `luminance(rgb)`, `contrast(a, b)`

The contrast arithmetic as the accessibility standard defines it.

### `apply_theme()`

Builds one Dear PyGui theme from the tokens (backgrounds, the crimson action, quiet slate headers and tabs with crimson when chosen, gold highlights, text, rounding, spacing, and the plots' background, frame, border and legend on the same slate) and binds it to every widget.

## How to use it

Change a token here and run the dashboard; nothing else needs editing. A new colour in a tab is a new token, not a literal.

## Gotchas

- **Series colours inside the dashboard's own plots are Dear PyGui's defaults.** Per-series colours there need a theme bound to each series item; only the plot backgrounds come from the tokens. The research charts (matplotlib) take `SERIES`.
- **`apply_theme` imports Dear PyGui on call**, so importing the module for its tokens (the charts do) costs nothing.
