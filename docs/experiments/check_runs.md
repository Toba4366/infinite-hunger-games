# `check_runs.py`

**Source:** [experiments/check_runs.py](../../experiments/check_runs.py)
**Depends on:** `argparse`, `json`, `sys`, `pathlib` (standard library); [research/artifacts.py](../research/artifacts.md) (`is_complete`, `read_complete_marker`)
**Used by:** nobody imports it except `tests/test_artifacts.py` ([test_artifacts.md](../tests/test_artifacts.md)). It is run from the command line.

## Purpose

After a crash, a kernel kill or a disk running out, the question is which run folders under `results/` can be trusted. Since 0.12.1 every finished comparison ends with a `complete.json` marker listing its record files with their sizes and hashes, and so does each variant folder under `runs/`. This script reads the markers back and sorts every run folder into three classes, prints a table and the counts, and writes nothing into the folders it reads.

| Class | Meaning |
| --- | --- |
| `complete` | The marker is there, every file it lists exists at the recorded size, and every listed JSON file parses. |
| `incomplete` | No marker: the run was killed before its report, or it was written before 0.12.1. The detail says which of the five record files exist and how many variant folders under `runs/` are complete, which is what `--resume` would reuse. |
| `corrupt` | A listed file's size differs from the marker, a variant folder's files differ from its own marker, or a JSON record (`config.json`, `summary.json`, or any listed `.json`) does not parse: a write that was cut short. |

## Concepts you need

**The marker's standard.** `complete.json` is written after the last record file. A folder without it was never finished, whatever files it holds. Folders written before 0.12.1 never had one, so by this standard every one of them is incomplete.

**The legacy standard.** Until 0.12.1 the launchers (`run_experiment5.sh`, `run_experiment5b.sh`) took `results.csv` as the sign of a finished cell. `--legacy` judges a folder without a marker the way those launchers did, tightened a little: `results.csv`, `summary.json` and a `learning.json` in every `runs/*/` folder make it complete. Every finished experiment-5 and 5b folder is judged this way; say so when quoting its counts.

**A results folder against a run folder.** A folder holding `config.json` or `runs/` is a run; any other folder named on the command line is taken as a folder of runs, and every child that looks like a run is checked. Log files and loose files are skipped.

## Walkthrough

### `EXPECTED`

The five record files a finished comparison writes at the top of its folder: `config.json`, `results.csv`, `summary.json`, `results_table.tex`, `report.md`.

### `parses(path) -> bool`

True when a JSON file reads and parses. A truncated file does not.

### `run_folders(targets) -> list[Path]`

The run folders the command line names, in order: each target that is a run itself, otherwise each child of the target that is one.

### `classify(folder, legacy=False) -> tuple[str, str]`

The class and a one-line detail. In order:

1. Read the marker. One that does not parse is `corrupt` on its own.
2. List the variant folders under `runs/` and count the complete ones. A variant folder with a marker that no longer matches its files makes the run `corrupt` (`variant folder <name> differs from its marker`).
3. With a marker: every listed file must exist at the recorded size (`<name> is missing`, `<name> is not the size the marker recorded`) and every listed `.json` must parse. Then `complete`, with the file count, the variant count and the commit in the detail.
4. Without one: a `config.json` or `summary.json` that exists but does not parse is `corrupt`. Otherwise the detail lists the record files present and the variant count. With `--legacy`, `results.csv` and `summary.json` present plus a `learning.json` in every variant folder is `complete`; everything else is `incomplete`.

### `main(argv=None) -> int`

Parses `targets` (one or more paths), `--legacy` and `--strict`, classifies every folder, prints one line per folder (status, path, detail) and a counts line (`171 folders: 161 complete, 10 incomplete, 0 corrupt`), and returns `1` when `--strict` is given and any folder is incomplete or corrupt, else `0`. The function takes its arguments as a list so a test can call it.

## How to use it / experiment

```bash
python experiments/check_runs.py results                       # every run under results/
python experiments/check_runs.py results/frontier_no_damage_s22_*   # one run
python experiments/check_runs.py results --legacy --strict     # a health gate: exit 1 on any problem
```

**What it said about the project's own `results/` on 2026-12-07**, read-only, 5.4 seconds: 171 run folders. Plain: 0 complete, 171 incomplete, 0 corrupt, because every folder predates the marker. With `--legacy`: 161 complete, 10 incomplete, 0 corrupt. All 75 experiment-5 and 5b cell folders (`baseline_s*`, `rewards2_*`, `batch_e*`, `frontier_*`, `legal_*`, `archetype_*`, `bar_beat1_*`, `batch64_*`) are complete by the legacy rule. The ten incomplete folders are the two `chaos_*` sweep folders (sweeps have no `runs/`, so the rule does not apply to them), `_stopped_batch_e8_*` and the seven `superseded*_methods` folders of killed September runs.

**Before resuming.** Run it on the folder first: an `incomplete` run whose detail says `2/3 variants complete` is what `run_comparison.py --resume` is for; a `corrupt` one needs a look at the file named before anything is reused.

## Gotchas

- **Plain sweeps are never complete by the legacy rule.** `run_sweep.py` folders have `results.csv` but no `runs/`, and the rule asks for at least one variant folder. They predate the marker too, so they stay `incomplete` until a sweep writes a marker (not in 0.12.1).
- **A plain training run folder** (`run_rl.py`, `run_ga.py`, written by `save_run` directly) is judged by its marker only: `complete` when it has one, `incomplete` without; the legacy rule does not apply.
- **The detail names the first problem found**, not all of them. Fix it and run again.
- **The script parses every `summary.json` it meets** when there is no marker, because a truncated one is the realistic damage. On a results folder with many large summaries that is where the seconds go.
- **It never writes.** The marker is written only by the run that finished; there is no flag to add one after the fact, on purpose.
