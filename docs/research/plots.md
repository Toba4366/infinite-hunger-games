# `plots.py`

**Source:** [hunger_games/research/plots.py](../../hunger_games/research/plots.py)
**Depends on:** `pathlib`; `matplotlib` (with the `Agg` backend forced at import), `matplotlib.animation.FuncAnimation`; `numpy`; `pandas`; `pillow` (GIF writer); [telemetry.md](telemetry.md) (`ALIVE_BIN_LABELS`, `NEED_BIN_LABELS`); `draw_genome` also imports [../brain/neat.md](../brain/neat.md) (`NeatGenome`) inside the function, so a NEAT genome can be drawn without every caller of this module needing a NEAT import
**Used by:** [../training/runs.md](../training/runs.md) (`training_run_plots`, `learning_curve_plots`, `topology_over_training`, `draw_genome`); [comparison.md](comparison.md) (`overlay_curves`, `bars`); [experiments.md](experiments.md) (`curves`, `stacked_area_over_training`, `behaviour_plots`); [../analysis.md](../analysis.md) (`make_report` imports it inside the function and calls `batch_plots` and `behaviour_plots`); [../ui/session.md](../ui/session.md) (`behaviour_plots` for the export button); `tests/test_research.py`; `tests/test_methods.py` and `tests/test_imitation.py` (through `save_run`); `tests/test_topology_plots.py` (`topology_over_training`, `draw_genome`)

## Purpose

One function per chart. Each one draws exactly one figure, saves it to the path you give, closes it, and returns the path. Nothing is combined into a grid, so every chart can be dropped into a paper and cited on its own.

The functions read four kinds of data:

- The CSV tables the runner writes: `eliminations`, `players`, `games` (see [../output.md](../output.md)).
- A telemetry summary dictionary from [telemetry.md](telemetry.md).
- The history rows a trainer keeps (`trainer.history_rows()`), which differ by method.
- The shared learning rows every trainer keeps (`IterationStats.to_row()`), which are the same for every method.

## Concepts you need

**Backends.** `matplotlib.use("Agg")` at the top of this file picks the file-only backend, so plotting works on servers, in worker threads and in the dashboard's background threads.

**Figure and axes.** `fig, ax = plt.subplots()` makes a canvas (`fig`) with one drawing area (`ax`). Bars, lines and images go on `ax`; saving happens on `fig`.

**Stacked bars and stacked areas.** Each series is drawn on top of the previous total, with a running `bottom` array, or with `ax.stackplot`.

**Row shares.** Most behaviour charts divide each row of a table by its row total, so bars show percentages of the decisions made at that level.

**Nats.** Entropy here uses the natural log.

**History row keys.** Each trainer's `to_row()` has its own keys: `train_loss` and `val_accuracy` for imitation, `best_fitness` for the GA, `train_return` for REINFORCE and PPO, and the shared `mean_score` plus `extra_species` for NEAT. `training_run_plots` picks the chart set by the `method` string, so the method must match the rows.

**Learning rows.** `IterationStats.to_row()` from [../training/common.md](../training/common.md): `iteration`, `mean_score`, `best_score`, `entropy`, `mean_length`, `win_rate`, `val_score`, `seconds`, `cumulative_seconds`, `stage`, `opponents` and `extra_*`. `learning_curve_plots` reads these and nothing else.

**Network topology.** "Topology" here means the shape of the neural network: how many hidden units it has and how they connect. A plain MLP (the kind [../brain/mlp.md](../brain/mlp.md) builds) has a fixed topology set by `NeuralConfig.hidden_layers`, unless a trainer grows it during training. NEAT ([../brain/neat.md](../brain/neat.md)) starts with no hidden units at all and adds nodes and connections as generations pass, so its topology is itself a result worth plotting, not just a setting.

**Depth and a layered graph.** A node's depth is one more than the deepest of its enabled input connections; inputs and the bias start at depth 0. Drawing a network by depth, inputs on the left and outputs on the right with hidden nodes in between, turns a genome's list of nodes and connections into a picture that reads left to right the way the signal flows.

## Walkthrough

### `ACTION_COLORS`

Nine colours in `ACTION_NAMES` order: rest grey, move blue, drink bright blue, eat yellow, hunt green, pick_up pink, heal orange, attack red, flee purple. Every action chart uses them.

### The series palette

On import the module sets matplotlib's colour cycle to `SERIES`, Okabe and Ito's colour-blind-safe eight (defined here; the dashboard's [../ui/theme.md](../ui/theme.md) re-exports it), so every chart that does not pick its own colours draws its series in the same order as the rest of the project (since 0.11.0). `ACTION_COLORS` stays its own, one fixed colour per action.

### `_save(fig, path) -> Path`

Calls `fig.tight_layout()`, creates the parent folder, saves at 140 dpi, closes the figure, and returns the path. Every chart ends with it.

### `thin(xs, *series, limit=2000) -> tuple[list, ...]`

Every k-th point of `xs` and each series, so a chart of 16,000 rows draws 2,000 and keeps its shape: k is the smallest step that brings the count under `limit`, and the last point is always kept, so the end of a curve is exact. Below the limit the lists come back unchanged. `curves`, `overlay_curves` and `timing` thin what they draw, and `curve_gif` caps its frames (see each). In experiment 2 a run folder's charts took twenty minutes to draw after a 16,150-row extension, one marker per row, and in experiment 4 the comparison charts were the slowest part of every save; the thinning is where that time went.

### `rule_diagram(program, path, title=None, vector=None) -> Path`

A block program ([../brain/blocks.md](../brain/blocks.md)) as its rules, the compact view for a paper: one row per proposal from `program.rule_parts()`, its conditions as green boxes joined by "and" or "or", the score with its urgency, and the proposal in gold (a `step toward (water dx, water dy)` is shown as `step toward water`); anything the reading could not name is listed after "also". With a perception `vector` every condition box shows its input's value and "yes" or "no", the score text shows the score the proposal reached, the winning row is framed in red and the title names the chosen action. A 180-block preset is twenty rows. `experiments/draw_blocks.py` draws it by default (since 0.10.0).

### `block_diagram(program, path, title=None, vector=None) -> Path`

The same program as every block and wire, laid out by the program's own `layout` with `keep_positions=False` (the editor's saved pixel positions would read as grid columns): one column per depth, one horizontal band per rule with the rule's sentence above it and a faint alternating background, rounded boxes, and an arrow per wire ending with the name of the port it feeds. Sense blocks are green, constants grey, processing blocks blue, proposals gold, and each box carries `program.label`. With a `vector` every box shows its value, a condition that holds gets a green edge and the winning proposal a thick red edge. The figure grows with the program (a preset runs to several thousand pixels tall), so it is the editor's view rather than the paper's; `--wiring` on the drawing script asks for it (since 0.10.0).

### Chapter 3 charts (from the CSV tables)

| Function | Draws | Needs | What a researcher wants to see |
| --- | --- | --- | --- |
| `eliminations_per_day(eliminations, num_games, path)` | Bar of average eliminations per day | `eliminations["day"]` | A bloodbath on day 1, then fewer each day |
| `eliminations_by_method(eliminations, path)` | Bar of the share of `player_vs_player`, `natural_causes`, `gamemaker` | `eliminations["method"]` | Whether fights or the environment do the killing |
| `weapons_used(eliminations, path)` | Bar of weapon names in player-versus-player deaths | `method`, `weapon` | Whether good weapons matter |
| `placement_by_score(players, path)` | Line of mean placing per training score, y axis inverted | `training_score`, `placement` | A rising line: high scorers place better |
| `kills_by_score(players, path)` | Line of mean kills per training score | `training_score`, `kills` | Rising with score |
| `game_lengths(games, path)` | Bar of how many games lasted each number of days | `games["days"]` | Few games hitting the day cutoff |
| `death_heatmap(eliminations, width, height, path, cells=30)` | 2-D density of death positions via `np.histogram2d` | `x`, `y` | Where the danger is |
| `deaths_by_district(eliminations, path)` | Bar of deaths per district | `victim_district` | Careers dying less |

### Heatmaps

#### `heatmap(grid, title, path, cmap="magma") -> Path`

Takes any 2-D array, divides it by its total so colour means share of time, draws it with `origin="upper"`, adds a colour bar, hides the ticks.

#### `armed_vs_unarmed(summary, path) -> Path`

Two panels side by side from `unarmed_heat` and `armed_heat`, each normalised on its own.

### Behaviour charts (from one telemetry summary)

| Function | Draws | Summary keys | Good trend |
| --- | --- | --- | --- |
| `action_distribution(summary, path)` | Bar of the share of each action, entropy in the title | `action_counts`, `action_names`, `entropy` | Not one bar dominating |
| `action_by_need(summary, need, path)` | Stacked bars of actions at each level of `"thirst"`, `"hunger"` or `"health"` | `action_by_<need>` | The matching action grows as the bar empties |
| `need_action_curves(summary, path)` | Lines of P(drink given thirst), P(eat given hunger), P(heal given health) | the three `action_by_*` tables | Steep rise at the low end |
| `consumption_timing(summary, path)` | Three histograms of the bar level at every drink, meal and heal | `thirst_at_drink`, `hunger_at_eat`, `health_at_heal` | Mass at low levels |
| `fight_or_flight(summary, path)` | Stacked bars of attack versus flee by health | `combat_by_health` | Flee at low health, attack at high |
| `proximity_vs_alive(summary, path)` | Line of mean distance to the nearest visible tribute, most alive to final few | `proximity_sum`, `proximity_count` | Distance kept early, closing at the end |
| `action_by_alive(summary, path)` | Stacked bars of actions by tributes remaining | `action_by_alive` | Attack share rising toward the final few |
| `deaths_by_cause(summary, path)` | Bar per cause name | `deaths_by_cause` | Starvation and dehydration shrinking |

### Over-training charts (from a list of summaries or history rows)

#### `curves(xs, series, title, xlabel, ylabel, path) -> Path`

The general multi-line chart. `series` maps a label to a list of y values. A legend appears only with more than one line. Every performance chart is built on it. Each line is thinned with `thin` before drawing (since 0.10.0).

#### `stacked_area_over_training(summaries, path, xlabel="generation") -> Path`

One row per training step from each summary's `action_counts`, as percentages, drawn with `ax.stackplot`. An empty list draws an empty `curves` chart.

#### `death_needs_over_training(summaries, path, xlabel="generation") -> Path`

Three lines from `mean_death_needs`: thirst, hunger and health at death per step.

#### `behaviour_metrics_over_training(summaries, path, xlabel="generation") -> Path`

A 2 by 2 panel: `mean_survival_ticks`, `win_rate`, `kill_rate`, `entropy` per step.

#### `timing(history_rows, path, xlabel="step") -> Path`

Grey bars of `seconds` per step with a red cumulative line on a second y axis. Uses `cumulative_seconds` when present, otherwise a running sum. The x value is `generation` or `epoch`, whichever the row has, else the row index (which is what NEAT's `iteration` rows fall back to). Since 0.10.0 the per-step bars give way to a thinned line above 2,000 rows, and the cumulative line is thinned too (`thin`).

#### `curve_gif(xs, series, title, xlabel, ylabel, path, fps=6, max_frames=200) -> Path`

Animates a chart growing one point per frame. Fixes the axis limits from all the data with 5 percent padding, and `FuncAnimation` plus `animation.save(..., writer="pillow", fps=fps)` writes the GIF. Since 0.10.0 it takes `max_frames` (200): a run of 16,000 iterations draws 80 points per frame rather than one, so the animation renders in seconds; a short series still draws one point per frame.

### Comparison helpers

#### `overlay_curves(series, title, xlabel, ylabel, path) -> Path`

```python
def overlay_curves(series: dict[str, tuple[list, list]], title: str, xlabel: str, ylabel: str, path: str | Path) -> Path:
``` Each line is thinned with `thin` before drawing (since 0.10.0).

Several `(xs, ys)` lines on one chart, one per method or variant. Unlike `curves`, every entry brings its own x values, so runs of different lengths, or runs plotted against wall-clock time, overlay correctly. Entries with empty `xs` are skipped. A legend is drawn whenever `series` is not empty. The method comparison uses it for `score_by_method.png`, `score_by_time.png`, `validation_by_method.png`, `entropy_by_method.png` and `length_by_method.png`.

#### `bars(labels, values, title, ylabel, path) -> Path`

```python
def bars(labels: list[str], values: list[float], title: str, ylabel: str, path: str | Path) -> Path:
```

A simple bar chart, one slate-blue bar per label, x labels rotated 30 degrees. The method comparison uses it for the tournament charts (`tournament_mean_score.png`, `tournament_win_rate.png`, `tournament_mean_survival.png`, `tournament_mean_kills.png`), `lines_of_code.png` and `train_seconds.png`.

### Shared learning curves

#### `learning_curve_plots(learning_rows, folder) -> list[Path]`

```python
def learning_curve_plots(learning_rows: list[dict], folder: str | Path) -> list[Path]:
```

The curves every method shares, from `IterationStats.to_row()` rows. Returns an empty list for no rows. Otherwise, with `xs = iteration`:

| File | Series | Title |
| --- | --- | --- |
| `score.png` | `mean_score`, `best_score`, `val_score` | Score per iteration |
| `entropy_shared.png` | `entropy` | Policy entropy |
| `game_length.png` | `mean_length` | Average game length (learner survival) |
| `win_rate_shared.png` | `win_rate` | Win rate |
| `score_vs_time.png` | `mean_score` against `cumulative_seconds` | Score against wall-clock time |
| `curriculum.png` | `opponents` | Curriculum: opponents per iteration |
| `score.gif` | `mean_score` and `val_score` growing | Score per iteration |

The `_shared` suffixes keep these from overwriting the REINFORCE set's `entropy.png` and the imitation set's `win_rate.png` in the same folder. `save_run` calls this after `training_run_plots`.

### Bundles

#### `training_run_plots(history_rows, summaries, folder, method) -> list[Path]`

Writes every chart a training run should have and returns the paths. With no history rows it returns an empty list.

The x axis key is `"generation"` for `method == "genetic"`, `"iteration"` for `"neat"`, and `"epoch"` otherwise. Then the performance charts depend on `method`:

| Method | Files | Row keys read |
| --- | --- | --- |
| `"neat"` | `neat_structure.png` (species and hidden nodes, titled "NEAT structure"), `fitness.png` (best, mean, validation, titled "Fitness by generation") | `extra_species`, `extra_hidden_nodes` (with `.get`, default 0), `best_score`, `mean_score`, `val_score` |
| `"imitation"` | `losses.png`, `accuracy.png`, `survival.png`, `win_rate.png`, `losses.gif` | `train_loss`, `val_loss`, `train_accuracy`, `val_accuracy`, `val_survival`, `val_win_rate` |
| `"genetic"` | `fitness.png` (best, mean, validation), `fitness.gif` | `best_fitness`, `mean_fitness`, `val_fitness` |
| anything else (REINFORCE, PPO) | `reward.png`, `losses.png`, `entropy.png`, `survival.png`, `win_kill_rate.png`, `reward.gif` | `train_return`, `val_return`, `policy_loss`, `value_loss`, `entropy`, `train_survival`, `val_survival`, `win_rate`, `val_win_rate`, `kill_rate` |

The NEAT branch reads the shared `IterationStats` keys, because `NeatTrainer.history_rows()` returns those rows. It has no GIF of its own; `score.gif` from `learning_curve_plots` covers it.

After that, for every method: `timing.png`, and, when `summaries` is not empty, `action_distribution_over_training.png`, `death_needs_over_training.png`, `behaviour_over_training.png`, then every `behaviour_plots` file for the **last** summary.

#### `behaviour_plots(summary, folder) -> list[Path]`

Every behaviour chart for one summary: `action_distribution.png`, `actions_by_thirst.png`, `actions_by_hunger.png`, `actions_by_health.png`, `instinct_curves.png`, `consumption_timing.png`, `fight_or_flight.png`, `proximity_vs_remaining.png`, `actions_by_remaining.png`, `position_heatmap.png`, `armed_vs_unarmed_heatmaps.png`, `deaths_by_cause.png`.

#### `batch_plots(eliminations, players, games, folder, width=120, height=120) -> list[Path]`

Every chapter 3 chart for a batch, plus `death_heatmap.png` when there was at least one elimination.

### Topology and genome charts

#### `topology_over_training(learning, path) -> Path | None`

```python
def topology_over_training(learning: list[dict], path: str | Path) -> Path | None:
```

How the network's shape changed as training went on, read from the flattened `extra_*` fields every learning row already carries (see `IterationStats.to_row()` in [../training/common.md](../training/common.md)). There are three cases:

1. No rows at all: returns `None`, nothing to draw.
2. A NEAT trainer's rows carry `extra_hidden_nodes` and `extra_connections` every generation. The chart is two lines, hidden node count and enabled connection count, against `generation`, titled "Topology over training".
3. A policy-gradient trainer that grows its hidden layers writes `extra_hidden_layers` as a tuple turned into text, such as `"(16, 24)"` (its own `to_row()` cannot store a tuple directly, since the CSV and JSON writers expect flat values). `_parse_widths` turns that text back into a tuple of integers, and the chart draws one line per hidden layer position, "layer 1 width", "layer 2 width" and so on, against `iteration`. A row whose network has fewer layers than the widest one seen contributes `nan` for the missing layers, so the line for a layer that appeared later starts partway through the chart instead of at zero.

Neither key present (imitation, which does not grow a network, and the genetic algorithm, whose fixed-size individuals have nothing to grow) returns `None` instead of an empty chart. `training/runs.py`'s `save_run` calls this for every method, so `None` has to be a normal, silent outcome rather than an error.

#### `_parse_widths(text) -> tuple[int, ...]`

```python
def _parse_widths(text: str) -> tuple[int, ...]:
```

The inverse of writing a tuple as text: strips the surrounding brackets, splits on commas, and keeps only the parts that are plain digit strings. Text that does not look like a tuple of integers, including the default `"()"`, produces an empty tuple rather than raising, because a row recorded before layer growth was tracked has nothing to parse.

#### `draw_genome(genome, path, active_inputs=None, active_outputs=None) -> Path`

```python
def draw_genome(genome: dict, path: str | Path, active_inputs=None, active_outputs=None) -> Path:
```

A NEAT champion's genome as the layered graph described under "Depth and a layered graph" above: input and bias nodes in column 0, output nodes in the last column, hidden nodes placed by their depth in between (a small vertical offset on alternating columns keeps nodes at the same depth from overlapping). `genome` may be the dictionary under the `"genome"` key of a NEAT champion file (rebuilt into a `NeatGenome` with `NeatGenome.from_dict`) or an already-built `NeatGenome`.

Every enabled connection is drawn as a solid line, blue for a positive weight and red for a negative one, with its line width scaled by how large the weight is relative to the largest weight in the genome; a disabled connection (one NEAT has switched off rather than deleted, keeping its history for possible future mutation) is a dotted grey line, so the picture shows what the network stopped using as well as what it kept. Nodes are filled circles coloured by kind (green input, gold bias, purple hidden, orange output); when `active_inputs` or `active_outputs` is given, a node outside that active set is drawn hollow instead of filled, showing which of the perception or the menu the champion was actually trained to use if the run trained under an input or action mask. The title reports the hidden node count and the enabled connection count directly, the same two numbers `topology_over_training` tracks over time, so a single genome's chart and the growth chart describe the same network in two different views. `training/runs.py`'s `save_run` calls this only for NEAT champions, since only NEAT genomes carry the connection structure this function draws; an MLP's fixed layer-to-layer wiring has nothing comparable to show.

### Which input feeds which chart

| Input | Where it comes from | Charts |
| --- | --- | --- |
| `eliminations`, `players`, `games` tables | `Runner.run()` return values, or `pd.read_csv` on the CSV files | the eight chapter 3 charts, `batch_plots` |
| One telemetry summary | `BehaviorTelemetry.summary()`, `telemetry.json`, `stats.telemetry` on a trainer step | the eight behaviour charts, `heatmap`, `armed_vs_unarmed`, `behaviour_plots` |
| A list of summaries, one per step | `[s.telemetry for s in trainer.history]` or a sweep's `summary.json["telemetry"]` | `stacked_area_over_training`, `death_needs_over_training`, `behaviour_metrics_over_training` |
| History rows | `trainer.history_rows()` or `history.json` | `timing`, and the performance `curves` inside `training_run_plots` |
| Learning rows | `[s.to_row() for s in trainer.learning_history]` or `learning.json` | `learning_curve_plots` |
| Several runs' learning rows | a comparison's `summary.json["learning"]` | `overlay_curves` |
| Labels and values | a comparison's `results.csv` or tournament | `bars` |
| Learning rows | `[s.to_row() for s in trainer.learning_history]` or `learning.json` | `topology_over_training`, in addition to `learning_curve_plots` above |
| A NEAT genome dictionary | `trainer.champion.to_dict()`, or the `"genome"` key of a loaded `champion.json` | `draw_genome` |
| Any `xs` and `series` | anything you like | `curves`, `curve_gif` |

### Reading the figures

- Percent axes are percent of decisions in that row, not of all decisions.
- Heatmaps always show a share of time, so two heatmaps from batches of different sizes are comparable.
- x axes that describe the field run from "most alive" on the left to "final few" on the right.
- Training charts use the step index on x, never wall-clock time, except `score_vs_time.png` and the comparison's `score_by_time.png`. Use `timing.png` to convert.
- A GIF and a PNG with the same stem show the same data; the GIF is for slides.
- `score.png` is the one chart that means the same thing for every method: the learner's episode return. Compare methods there, not on `fitness.png` or `reward.png`.

## How to use it / experiment

From a saved run folder, without rerunning anything:

```python
import json
from hunger_games.research import plots

rows = json.load(open("results/rl_20260902_150000/learning.json"))
plots.curves([r["iteration"] for r in rows], {"entropy": [r["entropy"] for r in rows]},
             "Policy entropy", "iteration", "nats", "paper/entropy.png")
```

Overlay several methods from their `learning.json` files:

```python
series = {}
for name in ("imitation", "genetic", "neat", "reinforce", "ppo"):
    rows = json.load(open(f"results/{name}_20260902/learning.json"))
    series[name] = ([r["iteration"] for r in rows], [r["val_score"] for r in rows])
plots.overlay_curves(series, "Validation score by method", "iteration", "score", "paper/val_by_method.png")
```

Tournament bars from a comparison's `summary.json`:

```python
data = json.load(open("results/comparison_20260902/summary.json"))
names = list(data["tournament"])
plots.bars(names, [data["tournament"][n]["win_rate"] for n in names], "Tournament win rate", "rate", "paper/wins.png")
```

From a sweep's `summary.json`, one behaviour chart per value:

```python
data = json.load(open("results/chaos_20260902_153000/summary.json"))
for row, summary in zip(data["rows"], data["telemetry"]):
    plots.need_action_curves(summary, f"paper/instinct_chaos_{row['value']}.png")
```

A champion's structure, from a saved run:

```python
import json
from hunger_games.research import plots

learning = json.load(open("results/neat_20260902/learning.json"))
plots.topology_over_training(learning, "paper/topology.png")

champion_file = json.load(open("results/neat_20260902/champion.json"))
plots.draw_genome(champion_file["genome"], "paper/champion_topology.png")
```

A chart that does not exist yet, in the house style:

```python
import matplotlib.pyplot as plt
from hunger_games.research.plots import _save

def post_injury(summary, path):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(summary["post_injury_ticks"], bins=20, color="#59a14f")
    ax.set_title("Ticks survived after first dropping below half health")
    ax.set_xlabel("ticks")
    ax.set_ylabel("tributes")
    return _save(fig, path)
```

## Gotchas

- Importing this file switches the whole process to the `Agg` backend. Do not import it in code that wants to open a matplotlib window.
- `curve_gif` needs pillow. Without it `animation.save` raises an error.
- `training_run_plots` trusts `method`. Rows from one trainer with another trainer's method name raise `KeyError` on the first missing key. Only `"imitation"`, `"genetic"` and `"neat"` are matched exactly; every other string gets the REINFORCE set.
- `learning_curve_plots` needs every shared key in every row. Rows from an old `history.json` (which lack `iteration` and `mean_score`) raise `KeyError`; use `learning.json`.
- `overlay_curves` draws nothing and no legend when every series is empty; it still writes a blank figure.
- `bars` with very long labels overlaps them even at a 30-degree rotation. Shorten variant names.
- `training_run_plots` writes the detailed behaviour charts for the last summary only.
- `stacked_area_over_training` uses the row index as x, not `generation` or `epoch`.
- `death_heatmap` bins with `range=[[0, height], [0, width]]`, so pass the real arena size.
- Charts made from a summary with zero decisions come out empty rather than raising.
- `timing` falls back to the row index for NEAT rows, whose step key is `iteration`; the bars still line up because iterations start at 0 and are consecutive.
- `topology_over_training` returns `None`, not a `Path`, when neither key is present. Code that always expects a `Path` back (as `training_run_plots`'s other calls do) needs to check for `None` first; `save_run` in [../training/runs.md](../training/runs.md) does not add the result to its list of written paths when it is `None`.
- `_parse_widths` is silent about malformed text: anything that is not digits and commas inside brackets becomes an empty tuple rather than an error, so a corrupted `extra_hidden_layers` value shows up as a missing layer in the chart, not a crash.
- `draw_genome` imports `NeatGenome` from `hunger_games.brain.neat` inside the function body, not at the top of the file, specifically so importing `plots.py` does not pull in the NEAT module for callers who never draw a genome.
- `draw_genome`'s line widths are relative to the single largest weight in that genome. Two genomes are not visually comparable on absolute weight scale from their pictures alone; read the numbers from the champion file for that.
