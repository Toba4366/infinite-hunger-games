# `tournament_from_champions.py`

**Source:** [experiments/tournament_from_champions.py](../../experiments/tournament_from_champions.py)
**Depends on:** `argparse`, `json`, `sys`, `pathlib`, `concurrent.futures` (standard library); `numpy`, `pandas`; [../config.md](../config.md) (`SimulationConfig`); [../research/comparison.md](../research/comparison.md) (`load_champion_spec`, `result_row`, `summarise_tournament`); [../training/common.md](../training/common.md) (`Curriculum`, `CurriculumConfig`, `learner_ids`, `run_jobs`); [../training/reinforce.md](../training/reinforce.md) (`_run_episode_job`)
**Used by:** the results pages under [../results/README.md](../results/README.md) when a run died before its tournament

## Purpose

A comparison writes `results.csv` and `summary.json` only at the very end, after every variant has trained and the tournament has been played. If the process dies before that, everything it trained is still on disk (each variant's `runs/<name>_<stamp>/` folder holds `learning.json` and `champion.json`) but the numbers the papers are built from are not. The lesson run of 2026-09-03 died that way: the kernel killed it for memory after 60 hours, with six final champions saved and the PPO extensions and the tournament never played. This script rebuilds the two missing files from what was saved, so `analyze_comparison.py`, `render_champions.py` and the paper tooling work on the run unchanged.

## Concepts you need

**The tournament.** Every champion plays the same seeded games (seed 50000 upward, 75 of them by default) with six copies of itself in the learner slots against voting opponents, greedily, on the run's own base config. The script replays exactly those games, so its numbers are the ones the comparison would have written.

**The win criterion.** A variant met the criterion at the first iteration where the last `win_window` validation win rates average at least the variant's bar (`win_bars` in `config.json`; a run without the key, from before 0.10.0, is judged at `until_win_rate` as it was) and every record in that window was played at the final curriculum stage. The script judges each variant's `learning.json` rows by that rule, so `iterations_to_criterion` means the same thing as in a run that finished.

**Two folders per extended variant.** A variant that missed the criterion in its first budget has a `runs_first_budget/` snapshot and, if its extension ran, a later `runs/` folder with the whole history. The script prefers `runs/` and falls back to `runs_first_budget/`, and says which it used.

## Walkthrough

### `final_stage(curriculum)`

The index of a variant's last curriculum stage: `None` without a curriculum, 4 for the opponent ladder, the last lesson for any `lessons*` name (`lessons`, `lessons_masked`, `lessons_combat`, `lessons_full` and `lessons_fine`, each built through `CurriculumConfig.lessons` with the flags the comparison uses for that name, so the index follows the code rather than a hand-typed number; a name it does not know gets the full ladder, since the comparison would have refused it at launch).

### `criterion(rows, until, window, last_stage, confirmed=False)`

With `confirmed` (a run whose `comparison` settings carry a significance level, since 0.10.1) the criterion was met at the first row whose `extra_criterion_confirmation` passed, the confirmation batch the comparison played and wrote into the row; the window test alone never counts, because the comparison never let it. Without it, the rule before 0.10.1 below.

Slides a window of `window` rows over the learning history and returns `(iterations, seconds)` at the first window that meets the rule above, or `(None, None)`. Seconds are the last row's `cumulative_seconds`.

### `variant_folders(run, name)`

The final folder and the first-budget folder of a variant, either of which may be missing. Names are reduced to a single path component, as the comparison writes them.

### `play_tournament(spec, config, games, learners, workers)`

The comparison's `_play_tournament` for one champion: the same job tuples, the same seeds, and the same numbers through the comparison's own `summarise_tournament` (`mean_score`, `win_rate`, `mean_survival`, `mean_kills`, `mean_opponent_kills`, `games`), played through `run_jobs` in [training/common.md](../training/common.md) (the persistent worker pool) when `workers` is above 1, in sequence otherwise. `rebuild` calls it twice per champion when the run's `config.json` has a `population_tournament_learners` above zero: once with `tournament_learners` copies for the headline columns and once with the population count for the `population_*` columns; a run from before 0.10.0 has no such key and gets the one tournament it always had.

### `rebuild(run_folder, workers=1, games=None)`

1. Reads `config.json` for the base config, the comparison settings and the variant list.
2. For each variant: its rows (final folder first), the criterion judged on them against the variant's bar (written to the `win_bar` column), the extension length (final rows minus first-budget rows), and the tournament if there is a champion (read through the comparison's own `load_champion_spec`, since 0.12.2). A variant with no champion is listed with empty tournament numbers, not dropped. The row itself comes from the comparison's `result_row`, so the columns are exactly the ones a live `MethodComparison.table()` writes, in the same order; `failed_lessons` and `stopped_on_final_lesson` come from the comparison's `verdict.json` beside the champion (written since 0.12.1), and take the builder's empty defaults for older runs that have no verdict.
3. Writes `results.csv` with the comparison's columns and nothing else (until 0.12.2 it added a `champion_from` column, which experiment 7's cross-run join would have tripped on), `summary.json` with `table`, `tournament`, `population_tournament`, `learning` and `champion_from` (per variant: `runs`, `runs_first_budget` or `none`), and a `REBUILT.md` note saying the files were rebuilt and listing where each champion came from.

### `main()`

Flags: the run folder, `--workers`, `--games` (default: the run's own setting).

## How to use it / experiment

```bash
python experiments/tournament_from_champions.py results/lessons_methods_20260903_201917 --workers 6
python experiments/analyze_comparison.py results/lessons_methods_20260903_201917
```

- Eight champions at 75 games each take a couple of minutes on six workers.
- `train_seconds` for a `runs_first_budget` variant counts only its first budget; the paper must say so, which is why `summary.json`'s `champion_from` and the `REBUILT.md` note exist.

## Gotchas

- **It does not resume training.** A variant whose extension never ran is reported from its first-budget champion; rerunning the variant is a separate decision (see `experiments/run_lessons_completion.sh`).
- **Same seeds, same rules, but a different process.** The games are reproducible, so the numbers match what the comparison would have produced, but the run's `report.md` and plots are not rebuilt; use the analysis script's outputs instead.
- **A run folder without `config.json`** cannot be rebuilt, because the base config and the variant list live there.
