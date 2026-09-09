# `analyze_retention.py`

**Source:** [experiments/analyze_retention.py](../../experiments/analyze_retention.py)
**Depends on:** `argparse`, `json`, `pathlib` (standard library); `matplotlib`, `pandas`
**Used by:** the results pages of runs trained with `retention_games` above 0 (the `growth_*` and reward-sweep runs from [experiments/run_growth.sh](../../experiments/run_growth.sh)) under [../results/README.md](../results/README.md); `tests/test_retention.py`

## Purpose

[hunger_games/training/retention.py](../training/retention.md) measures catastrophic forgetting: after every curriculum promotion it replays a few games of the champion on each lesson already passed and records how well it still does. Those rows pile up in each variant's `learning.json`, one entry per promotion, but nobody reads a JSON file to see a trend. This script gathers them into one matrix per variant, rows for promotions and columns for lessons, and draws it as a heatmap with the cells that slipped below their bar outlined, so a run can be judged on whether growing the network or training longer costs it something it already learned.

## Concepts you need

**The retention matrix.** One row per promotion (labelled by the training iteration it happened at), one column per lesson the curriculum has passed by then. Reading down a column shows whether that lesson's score holds, drifts or falls apart as training moves on to harder lessons; reading across a row shows everything the champion could do at that one point in training.

**Judged value and threshold.** Every lesson is judged on a metric named in the curriculum: win rate, survival share, kills, or a stand-in called `score` (also the win rate, used when a lesson does not fit the other three). `retention_panel` reports that one number per lesson as `judged`, next to the `threshold` the lesson demanded to be passed in the first place. A cell is "forgotten" when its judged value has fallen back below that threshold: the champion could no longer pass a lesson it already graduated from.

**Fail loudly.** A variant that never promoted, or trained with `retention_games` at 0, has no retention rows at all. The report says so by name for that variant instead of leaving it out, matching the project's rule that a missing measurement should read as missing, not as a silent zero.

## Walkthrough

### `retention_rows(learning)`

Filters a variant's `learning.json` rows down to the ones that carry a panel: `learning.json` flattens each iteration's `extra` dict into `extra_<key>` columns, so a promotion that measured retention has a truthy `extra_retention`. Returns a list of `(iteration, panel)` pairs, in the file's own order.

### `matrix(rows)`

Builds two tables indexed by promotion iteration. `lessons` collects every lesson name in the order it first appears across the rows, which is the curriculum's real order for that run. `values` holds the judged number per `(promotion, lesson)`, left as `NaN` for a lesson the curriculum had not reached yet at an earlier promotion. `forgotten` holds `True` or `False` for whether that cell's judged value fell below its lesson's threshold, computed straight from the panel's `judged` and `threshold` fields.

### `draw(values, forgotten, title, path)`

One heatmap, sized to fit its columns and rows so a wide curriculum does not squeeze its labels unreadably. `imshow` draws the values with the `viridis` colour map, fixed to a 0-to-1 scale, with a colour bar labelled "judged value (the lesson's own metric)". A second pass over every cell draws an unfilled red rectangle on top of the ones `forgotten` marks `True`, so a slip stands out against the colour underneath it rather than needing the reader to cross-reference a separate table.

### `analyze(run_folder, out="retention")`

Walks every `runs/*/learning.json` under the run folder, sorted by variant name. A variant with no retention rows gets a `## <name>` section that says so and moves on. A variant with rows gets its matrix, its heatmap (`<name>.png`), a markdown table of the values, a line naming every `(iteration, lesson)` pair that was forgotten (or saying none were), and the chart embedded by its file name. Everything is written to `retention.md` in the `out` folder (default `retention`) inside the run. If not one variant anywhere had retention rows, it prints a warning to stdout guessing that `retention_games` was 0 for this run, since a report with nothing in it is more likely a wrong invocation than a real result. Returns the output folder.

### `main()`

Command-line entry point. One positional argument, the run folder; `--out` to change the output folder's name. Prints where the report went.

## How to use it / experiment

```bash
python experiments/analyze_retention.py results/growth_fixed_<stamp>
```

This is only informative on a run trained with `retention_games` above 0; `experiments/run_growth.sh` sets `--cold-set retention_games=5 --warm-set retention_games=5` on every block, so its `growth_*` and later reward-sweep folders all qualify. Open `<run>/retention/retention.md` and look first at whether any cell is outlined before reading the numbers: a run with nothing outlined answers "no measured forgetting" without needing the table read closely.

## Gotchas

- **The colour scale is fixed to 0 through 1.** That is correct for a lesson judged on win rate, survival share or `score`, but a lesson judged on raw `kills` is not bounded by 1, so its column can appear saturated at the top of the scale even though the printed table still shows the real, larger number.
- **A variant with no rows is listed, not omitted.** Before concluding a run shows no forgetting, check that its variants actually have a `## <name>` section with a table under it and not just the "no retention rows" line.
- **The column order follows what a run actually measured**, not a fixed list of lesson names, so two variants that took different curriculum paths will not necessarily line up column for column when compared side by side.
- **Only `runs/*/learning.json` is read.** A run whose process died before it finished (`results.csv` and `summary.json` missing) still has this to draw from, but a run's `results.csv` or `summary.json` alone is not enough; the retention rows only ever live in `learning.json`.
