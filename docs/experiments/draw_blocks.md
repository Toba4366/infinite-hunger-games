# `experiments/draw_blocks.py`

**Source:** [experiments/draw_blocks.py](../../experiments/draw_blocks.py)
**Depends on:** `argparse`, `sys`, `pathlib.Path`; [../brain/blocks.md](../brain/blocks.md) (`PRESETS`, `BlockProgram`, `preset`); [../research/plots.md](../research/plots.md) (`block_diagram`, `rule_diagram`); [../config.md](../config.md), [../game.md](../game.md) and [../perception.md](../perception.md) (`NearbyPlayer`) for the staged perceptions

## Purpose

Draws block programs for the papers: by default as rules (one row per proposal: its conditions, its score, the action), with `--wiring` as every block and wire banded rule by rule, and with `--situation` thinking on a staged perception, with every value shown and the chosen rule framed. The diagrams under [docs/results/block_presets/](../results/block_presets/) are made with it, and a program saved from the dashboard's editor can be drawn the same way.

## Walkthrough

### `situation(name)`

A staged perception: the first tribute's view at the start of a seeded 60 by 60 game, made comfortable (every bar 0.9, nobody in sight), then edited. `calm` leaves it so; `thirsty` sets thirst 0.3 on dry land with water five cells east; `hungry` sets hunger 0.3 with no rations, on sand with grass four cells north; `threatened` arms the tribute (0.8) and puts a tribute of threat 0.5 and health 0.9 two cells east; `hurt` is `threatened` with health 0.2; `fog` stands it in the danger zone with safety to the west. An unknown name stops with the list.

### `main()`

Parses the arguments: zero or more `programs` (preset names or `.blocks.json` files; none means every preset), `--out` (the folder, `docs/results/block_presets` by default), `--wiring` and `--situation`. For each program, a preset is built fresh or a file is loaded, and `rule_diagram` (or `block_diagram` with `--wiring`) writes `<name>[_<situation>][_wiring].png` titled with the block count and the situation.

## How to use it

```bash
python experiments/draw_blocks.py                              # survivor.png, coward.png, brawler.png as rules
python experiments/draw_blocks.py coward --situation threatened # coward_threatened.png: the coward thinking
python experiments/draw_blocks.py survivor --wiring            # survivor_wiring.png: every block and wire
python experiments/draw_blocks.py my_brain.blocks.json --out figures
```

## Gotchas

- **The file's stem names the picture**: `my_brain.blocks.json` becomes `my_brain.png`.
- **The repo root is put on `sys.path`** so the script runs from any folder, like the other experiment scripts.
