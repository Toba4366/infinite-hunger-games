# `run_comparison.py`

**Source:** [experiments/run_comparison.py](../../experiments/run_comparison.py)
**Depends on:** `argparse`, `ast`, `faulthandler`, `json`, `shutil`, `sys`, `pathlib` (standard library); [hunger_games/config.py](../config.md) (`SimulationConfig`); [research/artifacts.py](../research/artifacts.md) (`is_complete`); [research/comparison.py](../research/comparison.md) (`ComparisonConfig`, `MethodComparison`, `Variant`)
**Used by:** nobody imports it. It is run from the command line.

## Purpose

A command-line wrapper around [research/comparison.md](../research/comparison.md). It turns flags into a list of `Variant`s (methods, optionally crossed with network sizes or initializers, optionally warm-started, paired cold and warm, and trained with the curriculum), runs the comparison to the win criterion and the tournament, prints the results table, and says where the run folder is.

```
python experiments/run_comparison.py --iterations 20 --workers 4
python experiments/run_comparison.py --methods imitation,ppo,neat --iterations 30 --games 75
python experiments/run_comparison.py --sizes 16,64x32 --methods ppo
python experiments/run_comparison.py --initializers xavier_uniform,he_uniform,zeros --methods ppo
```

## Concepts you need

**Variant.** One thing to compare: a method plus its settings and any tweak to the simulation config. See [../research/comparison.md](../research/comparison.md). This script builds variants from flags; it never edits a method's settings dataclass, so every trainer runs with its defaults apart from `workers` and `seed`.

**Iterations.** One `step()` of a trainer: an epoch for imitation, REINFORCE and PPO, a generation for the genetic algorithm and NEAT. `--iterations` is the most a variant will train.

**Win criterion.** A variant stops early once its validation win rate over the last `--window` iterations reaches `--until-win`, with every one of those iterations played at the final curriculum stage (the wins that earned the last promotion do not count). A win is game-level: a game is won when any learner copy was the victor. The iterations and seconds it took are recorded in the results table.

**Extension.** With `--extend-iterations`, a variant that has not met the criterion by `--iterations` is not cut off for good: once every variant has had its first budget, the slow ones keep training (same population or weights) for up to that many more iterations, or `--extend-hours` each. Quick variants finish first, slow ones are measured for how long they really need, and every final network enters the tournament.

**Warm start.** Starting a trainer from an existing network instead of random weights. Here it means starting from the imitation champion.

**Cold and warm pairs.** With `--pairs`, every reward or evolution method (other than NEAT) gets two variants: `<method>_cold` from random weights and `<method>_warm` from the imitation champion. The report compares each pair.

**Curriculum.** The opponent ladder from [../training/common.md](../training/common.md): 1, 3, 7, 11, then 23 voting opponents, promoted when the learner has won at least half of its validation games over the last five iterations. With `--lesson-patience` set above `0`, a lesson that never earns promotion is forced through anyway after that many iterations, and recorded as failed; the default of `0` keeps the old behaviour of no timeout.

**`--set` sweeps; `--cold-set` and `--warm-set` apply.** These three flags all edit a trainer's settings dataclass, but they do different jobs and are not interchangeable. `--set NAME=V1,V2,...` creates one new variant per value, for every method whose settings have that field, so `--set learning_rate=1e-3,3e-3` on two methods makes four variants. `--cold-set` and `--warm-set` create no variants at all: each sets one value on every variant that already exists on its side (no warm start, or a warm start, respectively), so `--cold-set episodes_per_epoch=16` changes every cold-started variant's `episodes_per_epoch` to `16` without adding a row to the comparison. `experiments/run_growth.sh`, the launcher for the fourth experiment, relies on exactly this difference: it needs one setting value applied consistently to the cold side and a different one (or none) to the warm side of an already-fixed set of variants, which is what `--cold-set` and `--warm-set` are for; using `--set` there would multiply the variant count instead of narrowing a value to one side.

**`sys.path` and the `__main__` guard.** Same as in [run_ga.md](run_ga.md): the script puts the repo root first on `sys.path` so `import hunger_games` works from anywhere, and `main()` is guarded so that `spawn`-started worker processes on macOS import the file without starting a second comparison.

## Walkthrough

### `free_gigabytes(path) -> float`

Free space on the disk holding `path`, in gigabytes, from `shutil.disk_usage`; the folder is created first so a first run can be measured. `main()` calls it before any training when `--min-free-gb` is above zero and stops with `SystemExit` naming the shortfall. `main()` also calls `faulthandler.enable()` first thing, so a fatal signal (a worker crash, an out-of-memory kill) prints every thread's traceback to stderr instead of dying silently, which is what experiment 4's evolution block did.

### Path setup

```python
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
```

Then the three package imports with `# noqa: E402`, because they must come after the path change (redundant since the
`experiments/*` per-file ignore, TD-073; left for a later cleanup).

### `parse_layers(text: str) -> tuple[int, ...]`

`"64x32"` becomes `(64, 32)`; `"16"` becomes `(16,)`. Splits on `x` and skips empty parts, so `"64x"` is `(64,)`.

### `parse_lesson_bars(specs: list[str]) -> dict[str, float]`

`["beat 1=0.6"]` becomes `{"beat 1": 0.6}`. The name is everything before the last `=` (so it may hold a space), the rate everything after; a spec with no name, a rate that is not a number, or a rate outside 0 to 1 stops the script with `SystemExit` and the usage. `comparison_config` calls it on `--lesson-bar`.

### `build_parser() -> argparse.ArgumentParser` and `comparison_config(args) -> ComparisonConfig`

Since 0.11.0 the parser and the `ComparisonConfig` construction are functions of their own, so a test can run a command line through exactly the path `main` uses (`runner.comparison_config(runner.build_parser().parse_args([...]))`; see [../tests/test_criterion.md](../tests/test_criterion.md)). `build_parser` declares every flag in the table below; `comparison_config` maps the parsed flags onto the config's fields: a negative `--until-win` becomes `None`, `--alpha 0` becomes `None`, `--extend-hours` becomes seconds, `--lesson-bar` goes through `parse_lesson_bars`, and `--margin`, `--target-rate` and `--no-spend-alpha` land on `margin`, `target_rate` and `spend_alpha`.

### `differences(recorded, current, path="") -> list[str]`

The dotted paths at which two JSON-shaped values differ (since 0.12.1). Two dictionaries are compared key by key (the union of both key sets, so a key present on one side only is a difference), two lists of the same length element by element with `[i]` in the path, and anything else as a leaf: equal, or one difference at `path`. Lists of different lengths are one difference at the list itself.

### `resume_differences(folder, config, comparison, variants) -> list[str]`

Where the current command's settings differ from the ones recorded in a run folder's `config.json` (since 0.12.1). The current `base_config`, `comparison` and `variants` are put into the same shape the run wrote them in and passed through a JSON round trip (`default=str`, as `MethodComparison.run` writes them), so a tuple compares equal to the list it was saved as. Only those three blocks are compared; `code`, `win_bars`, `criteria` and the resume fields are the run's own record. An empty list means the run would be rebuilt exactly as it was launched. `tests/test_artifacts.py` checks both answers on a real killed run.

### `main() -> None`

**Flags** (declared in `build_parser`).

| Flag | Default | Goes to | Meaning |
| --- | --- | --- | --- |
| `--methods` | `imitation,genetic,neat,reinforce,ppo` | one or two `Variant`s per name | Comma-separated method names |
| `--iterations` | `20` | `ComparisonConfig.iterations` | Most iterations per variant |
| `--time-budget` | `None` | `ComparisonConfig.time_budget` | Seconds per variant; stops a variant early once reached |
| `--games` | `75` | `ComparisonConfig.tournament_games` | Tournament games per champion |
| `--until-win` | `0.5` | `ComparisonConfig.until_win_rate` | Stop a variant once it wins this share of validation games over `--window` iterations; a negative value means never (`None`) |
| `--window` | `5` | `ComparisonConfig.win_window` | Iterations averaged for the win criterion |
| `--alpha` | `0.01` | `ComparisonConfig.alpha` | The significance level of every win bar (the criterion and the win-rate lessons): the wins must be a count luck reaches with at most this probability; `0` means the bars as written (since 0.10.1) |
| `--confirmation-games` | `60` | `ComparisonConfig.confirmation_games` | Fresh games a passed window must also win significantly before a promotion or the criterion stands; `0` trusts the window alone (since 0.10.1) |
| `--margin` | `0.03` | `ComparisonConfig.margin` | Effect-size margin of the win criterion and of the top win lesson of every curriculum: the wins are tested against chance plus this rather than chance; `0` is chance alone, the rule to 0.10.3; 0.03 since 0.11.1, which makes one learner among 23 need 7 of 30 window games and 10 of 60 fresh ones |
| `--target-rate` | `None` | `ComparisonConfig.target_rate` | The win rate the run means to detect: the report states the batch size it needs at `--alpha` and `--margin`, and the run prints a warning line at start-up when `--confirmation-games` is below it (since 0.11.0) |
| `--no-spend-alpha` | off (`spend_alpha` `True`) | `ComparisonConfig.spend_alpha` | Judge every confirmation attempt at `--alpha` (the rule to 0.10.3) instead of spending alpha across the attempts on one lesson, the k-th at `alpha / (k (k + 1))` (since 0.11.0) |
| `--lesson-bar NAME=RATE` | none (repeatable) | `ComparisonConfig.lesson_bars` | Judge one lesson on a plain rate with no significance test, e.g. `--lesson-bar "beat 1=0.6"` (quote the name: it holds a space); the name must be a lesson of the chosen curriculum or the run stops at the first curriculum variant with the known names listed (since 0.11.0) |
| `--extend-iterations` | `0` | `ComparisonConfig.extended_iterations` | After every variant has had `--iterations`, keep training those short of the criterion for up to this many more; `0` never extends |
| `--extend-hours` | `None` | `ComparisonConfig.extended_time_budget` (hours times 3600) | Wall-clock cap per variant for that extension |
| `--lesson-window` | `5` | `ComparisonConfig.lesson_window` | With a curriculum, judge every lesson on a rolling window of this many iterations. `5` is what every curriculum builds already, so omitting the flag changes nothing; below 1 raises `ValueError` |
| `--lesson-patience` | `0` | `ComparisonConfig.lesson_patience` | With a curriculum, promote out of a lesson anyway after this many iterations stuck in it, and record the lesson as failed; `0` means the learner must earn every promotion, with no timeout |
| `--hunt-learners` | `None` | `ComparisonConfig.hunt_learners` | Learner copies on the two hunting lessons of `lessons_combat`, `lessons_full` and `lessons_fine`; `None` uses the method's usual `learners_per_game` (1) |
| `--stall-windows` | `2` | `ComparisonConfig.stall_windows` | Stop a variant that sits on the final lesson for this many patience windows without the win criterion; `0` lets it run to its cap |
| `--max-interactions` | none | `ComparisonConfig.max_interactions` | Scientific cap: stop a variant at the first iteration boundary where its summed learner decisions in training games reach N. REINFORCE and PPO only |
| `--min-free-gb` | `30` | the disk check in `main()` | Refuse to start with less than this many gigabytes free on the disk holding `--results`; `0` skips the check. A run saves hundreds of megabytes, and a full disk killed experiment 4's evolution block |
| `--population-learners` | `6` | `ComparisonConfig.population_tournament_learners` | Learner copies per game in the second, population tournament (`0` skips it); the main tournament always plays one copy, the solo benchmark |
| `--pairs` | off | two `Variant`s per method | Train a cold and a warm-started variant of every reward or evolution method; needs `imitation` in `--methods` |
| `--workers` | `1` | `ComparisonConfig.workers` | CPU workers for trainers and the tournament |
| `--seed` | `0` | `ComparisonConfig.seed` | Seed for the config and every trainer |
| `--curriculum [opponents\|lessons]` | off | `Variant.curriculum` | Train `reinforce`, `ppo`, `genetic` and `neat` with a curriculum: the bare flag (or `opponents`) is the 1, 3, 7, 11, 23 ladder; `lessons` is survive, survive the rules, beat 1 to 23, generalise; `lessons_masked` is the same with each lesson hiding the inputs it does not teach and forbidding the actions it does not need; `lessons_combat` adds two hunting lessons (a passive, then an aggressive opponent, passed on kills) before beat 1; `lessons_full` is masked and combat together; `lessons_fine` is `lessons_full` with "survive" split into "hydrate" (a thousand-day hunger clock, so only thirst matters) and "feed" (hunger back on), one need at a time |
| `--warm` | off | `Variant.warm_from` | Warm-start every method except `imitation` and `neat` from the imitation champion; needs `imitation` in `--methods` |
| `--sizes` | `None` | `neural.hidden_layers` override | Hidden-layer variants, e.g. `16,64x32,128x64` |
| `--initializers` | `None` | `neural.initializer` override | Initializer variants, e.g. `xavier_uniform,he_uniform,zeros` |
| `--set NAME=V1,V2,...` | none (repeatable) | `Variant.settings` | Sweep one trainer setting: one variant per value, named `<method>_<name>_<value>`, for every method whose settings dataclass has that field; imitation keeps one plain variant so the others can warm-start from it |
| `--cold-set [METHOD.]NAME=VALUE` | none (repeatable) | `Variant.settings` of cold variants | Set one trainer setting on every variant without a warm start (imitation excluded); a `method.` prefix limits it to that method |
| `--warm-set [METHOD.]NAME=VALUE` | none (repeatable) | `Variant.settings` of warm variants | The same for every warm-started variant |
| `--config DOTTED=VALUE` | none (repeatable) | `Variant.config_overrides` of every variant | Override one simulation setting, e.g. `reward.discount=0.995` or `neural.hidden_layers=(16,)`; the whole value is one Python literal and the dotted path must exist on `SimulationConfig` |
| `--cold-config DOTTED=VALUE` | none (repeatable) | `Variant.config_overrides` of cold variants | The same on cold-started variants only (imitation excluded) |
| `--warm-config DOTTED=VALUE` | none (repeatable) | `Variant.config_overrides` of warm variants | The same on warm-started variants only |
| `--size` | `120` | `SimulationConfig.width` and `height` | Arena size |
| `--days` | `24` (`SimulationConfig.max_days`) | `SimulationConfig.max_days` | Day cutoff |
| `--name` | `comparison` | `ComparisonConfig.name` | Run folder prefix |
| `--results` | `results` | `ComparisonConfig.results_dir` | Where the folder goes |
| `--resume RUN_FOLDER` | `None` | `MethodComparison.run(resume_from=...)` | Continue the killed run in this folder with the same flags: every variant whose `runs/` folder is complete is loaded, not retrained; the rest train; then the tournament and the report cover every variant. Refused when any other flag differs from the run's `config.json`, naming the keys; a complete folder is left alone (since 0.12.1) |

**Base config.** `SimulationConfig(width=size, height=size, max_days=days)`. Everything else is the default: 24 tributes, the voting brain as opponents at chaos 0.5, a 64 by 32 tanh network with the Xavier uniform initializer.

**Variants.** The method names are sorted so that `imitation` comes first (the others keep their order), because the warm starts need its champion. Then for each method:

- `curriculum` is true when `--curriculum` is set and the method is one of `reinforce`, `ppo`, `genetic`, `neat`.
- `can_warm` is true when `--warm` is set, the method is not `imitation` or `neat`, and `imitation` is in the list.
- With `--sizes`, one variant per size named `<method>_<size>` with `config_overrides={"neural.hidden_layers": parse_layers(size)}`, warm-started from `imitation_<size>` when `can_warm`.
- Else with `--initializers`, one variant per name, `<method>_<initializer>`, with `config_overrides={"neural.initializer": name}`, warm-started from `imitation_<initializer>` when `can_warm`.
- Else with `--pairs`, when the method is not `imitation` or `neat` and `imitation` is in the list: two variants, `<method>_cold` with no warm start and `<method>_warm` with `warm_from="imitation"`. `--warm` is not needed for the warm twin.
- Else one variant named after the method, warm-started from `imitation` when `can_warm`.

`--sizes` wins over `--initializers`, and both win over `--pairs`. Under `--pairs`, `imitation` and `neat` still get one plain variant each.

**Run.** `MethodComparison(config, comparison_config(args), variants).run(on_progress=...)`. `until_win_rate` is `None` when `--until-win` is negative, else the given value. `--lesson-patience`, `--lesson-window` and `--hunt-learners` pass straight through to `ComparisonConfig.lesson_patience`, `.lesson_window` and `.hunt_learners`. (`RLConfig.updates_per_iteration` has no flag of its own; set it with `--set` or `--cold-set updates_per_iteration=2`.) With `--target-rate` the first lines printed may be a warning per variant that `--confirmation-games` is below the batch size the target needs. The callback prints one line per event, opened by the local wall-clock time as `HH:MM:SS` (since 0.12.2, so a cell log read after a stall says when the slowdown began, not only which iteration was last). Training lines carry the curriculum stage, the number of voting opponents at that stage, the validation win rate, the survival share (mean ticks the learner's copies lived over the game's tick budget, the metric the survival lessons are judged on), the mean score and the seconds the iteration took, so a log tail shows at a glance whether a variant is still winning and climbing the ladder:

```
14:02:11 imitation: iteration 1: stage 0 (23 opponents), validation win rate 0.00, survival share 0.17, mean score -1.56, 16.2s
14:02:27 imitation: iteration 2: stage 0 (23 opponents), validation win rate 0.00, survival share 0.19, mean score -1.41, 15.9s
...
14:31:05 genetic_warm: iteration 12: stage 2 (4 opponents), validation win rate 1.00, survival share 0.41, mean score 0.83, 9.7s
14:31:53 genetic_warm: iteration 17: reached the win criterion
...
15:10:40 ppo: tournament 5/5
```

**Print.** `comparison.table().to_string(index=False)`, then `saved to results/comparison_<timestamp>`.

**Resume** (since 0.12.1). With `--resume <folder>`, after the variants are built and before anything runs: `resume_differences` compares the current settings with the folder's `config.json` and the script stops with `--resume <folder>: the current flags differ from the run's config.json at comparison.iterations, variants[1].settings.learning_rate; pass the same flags the run was launched with` when anything differs. A folder that `is_complete` prints `<folder> is complete: nothing to do` and the script returns. Otherwise `MethodComparison.run(..., resume_from=folder)` loads every complete variant (one `restored from its complete run folder: not trained again` line each), trains the missing ones, plays the tournaments for all and writes the report; the run's `config.json` then carries `resumed_from` and `resumed_variants`. The disk check runs on a resume too. What each stage of a kill loses and what the resume recovers is tabled in [../research/comparison.md](../research/comparison.md).

### The guard

```python
if __name__ == "__main__":
    main()
```

"Needed for multiprocessing on macOS", as the source comment says.

## Checkpoint and suspend flags (TD-080)

Three flags, all off by default and none recorded in `config.json`: `--checkpoint-every N` writes a resumable checkpoint of each PPO or REINFORCE variant every N iterations (0: only on a suspend); `--suspend-file PATH` makes the run write a checkpoint and exit with code 75 when that file exists at an iteration boundary (the orchestrator creates it under a critical thermal state); `--checkpoint-allow-code-change` lets `--resume` continue on changed code, committed or not (without it every such resume is refused; each use is recorded in `code_changes.jsonl`, and the result is then a new experiment). `main()` catches `SuspendRequestedError`, prints how to continue and exits 75. The run folder holds `.run.lock` while a runner writes it; a second runner on the same folder exits 77 without writing. `--resume-from previous` (default `latest`) recovers a damaged or missing latest checkpoint from the one before it and records it in `recovery.jsonl`; without it such a resume is refused. `config.json` also carries `numerics`: the numpy version, the BLAS build and the five thread variables (null when unset); a resume under different ones warns. Details and limits: [../training/checkpoint.md](../training/checkpoint.md).

## Thread check

`--require-blas-threads N` is off by default and not recorded in `config.json`. When given, `main()` reads the same `numerics()` record that `config.json` carries and refuses before any training unless every loaded BLAS library reports N effective threads. An unobservable count (threadpoolctl not installed) is also refused. The message starts `thread check refused`. OpenMP pools are not checked. Experiment 6G passes 8 through its manifest's `flags`.

## How to use it / experiment

**The headline experiment: five methods to the win criterion, then the tournament.**

```bash
python experiments/run_comparison.py --iterations 20 --games 75 --workers 4
```

Each variant stops as soon as it has won at least half of its validation games over five iterations. `--iterations` is the ceiling.

**Warm against cold, with the curriculum.** Imitation first, then a cold and a warm variant of REINFORCE, PPO and the genetic algorithm, all against a growing field.

```bash
python experiments/run_comparison.py --methods imitation,genetic,reinforce,ppo --pairs --curriculum --iterations 200 --workers 4
```

Read the "Warm start against cold start" table in `report.md`.

**Let the cold starts finish.** The full experiment in `experiments/run_full.sh`: 150 iterations each first, then up to 1000 more iterations or two hours for any variant still short of the criterion.

```bash
python experiments/run_comparison.py --methods imitation,genetic,neat,reinforce,ppo --pairs --curriculum \
  --iterations 150 --until-win 0.5 --window 5 --extend-iterations 1000 --extend-hours 2 --games 75 --workers 6
```

The criterion table then shows how many iterations and seconds each slow starter needed (the `extended` column counts the extra iterations), and the tournament shows whether its final network beats the warm one that finished sooner.

**A fixed budget with no early stop.**

```bash
python experiments/run_comparison.py --iterations 30 --until-win -1 --workers 4
```

**A stricter criterion.** `--until-win 0.75 --window 10 --iterations 300` asks for three wins in four over ten iterations.

**Warm starts and the curriculum, single variants.** Imitation first, then PPO and REINFORCE from its champion.

```bash
python experiments/run_comparison.py --methods imitation,reinforce,ppo --warm --curriculum --iterations 30 --workers 4
```

**A settings sweep.** Which learning rate, entropy bonus or batch size a cold start needs. `--set` takes precedence over `--sizes`, `--initializers` and `--pairs`; values are parsed as Python literals (`1e-3` is a float, `16` an int, `False` a boolean), anything else stays a string; commas separate values, so a tuple cannot be given this way (use `--sizes` for layer shapes).

```bash
python experiments/run_comparison.py --methods reinforce,ppo --curriculum --iterations 150 \
  --set learning_rate=1e-3,3e-3,1e-2 --set entropy_bonus=0.01,0.001 --set episodes_per_epoch=4,16 --workers 6
```

That makes seven variants per method (three learning rates, two entropy bonuses, two batch sizes; each variant changes one field from the defaults). `experiments/run_sensitivity.sh` ([scripts.md](scripts.md)) is exactly this command. `parse_settings` turns the flag values into `(name, value)` pairs; a method whose settings lack the field is skipped for that pair, and `check_known` stops the script when a field matches no chosen method, or when a `method.` prefix names a method that is not being run, rather than silently doing nothing.

**Different settings for cold and warm starts.** The sensitivity sweep ([../results/sensitivity/README.md](../results/sensitivity/README.md)) showed that a cold start wants more episodes per update and a smaller entropy bonus than a warm start. `apply_side_settings` gives each side its own: `--cold-set` applies to variants without a `warm_from` (imitation is never touched), `--warm-set` to variants with one, and a `method.` prefix narrows a setting to one method. Variant names do not change; the settings are recorded in the run's `config.json`.

**Simulation overrides per side.** `--config`, `--cold-config` and `--warm-config` do for the simulation config what the setting flags do for trainer settings: `parse_config_overrides` turns `reward.discount=0.995` into a dotted override after checking the path exists on `SimulationConfig` (a typo stops the script), reading the whole value as one Python literal so tuples such as `neural.hidden_layers=(16,)` work; `apply_side_config` merges the shared overrides into every variant and the side's own into cold or warm variants (imitation gets only the shared ones). This is how the third experiment tests reward shapes and the evolution block's smaller network.

```bash
python experiments/run_comparison.py --methods imitation,reinforce,ppo --pairs --curriculum lessons \
  --cold-set episodes_per_epoch=16 --cold-set entropy_bonus=0.001 --cold-set reinforce.learning_rate=3e-3
```

**Network sizes.** Three PPO variants that differ only in hidden layers.

```bash
python experiments/run_comparison.py --methods ppo --sizes 16,64x32,128x64 --iterations 30 --workers 4
```

**Initializers.**

```bash
python experiments/run_comparison.py --methods ppo --initializers xavier_uniform,he_uniform,zeros --iterations 30
```

**Sizes across two methods.** `--methods genetic,ppo --sizes 16,64x32` gives four variants: `genetic_16`, `genetic_64x32`, `ppo_16`, `ppo_64x32`. The genetic algorithm's weakness with weight count shows up as the gap between its two rows.

**A fair time budget.** `--iterations 1000 --time-budget 600` gives each variant ten minutes; read `plots/score_by_time.png` and `plots/win_rate_by_time.png`.

**A quick smoke test.** `--iterations 2 --games 4 --size 60 --days 4` finishes in a few minutes on one core and writes every file.

**One need at a time, with a patience cap on stuck lessons.** `lessons_fine` splits "survive" into "hydrate" and "feed"; `--lesson-patience` keeps a run from stalling for its whole budget on a lesson it cannot pass, and `--hunt-learners` controls how many learner copies play the two hunting lessons that `lessons_fine` includes.

```bash
python experiments/run_comparison.py --methods reinforce,ppo --curriculum lessons_fine \
  --lesson-patience 500 --hunt-learners 2 --iterations 2000 --workers 4
```

Check the `failed_lessons` column of `results.csv` afterwards: a name there means that lesson was promoted by the patience cap, not earned, and any comparison against a run with `--lesson-patience 0` should account for that before reading the two as equally trained.

**A stricter criterion, stated as an effect size, with the power to detect it.** Experiment 5's write-up asked for a criterion that means more than "not luck": `--margin` tests the wins against chance plus a margin, `--target-rate` says what win rate the run is meant to detect and warns when the batch is too small for it, and alpha spending (on by default) keeps a learner that retries a lesson many times from passing one batch by luck.

```bash
python experiments/run_comparison.py --methods imitation,ppo --curriculum lessons_full \
  --margin 0.05 --target-rate 0.3 --confirmation-games 60 --iterations 2000 --workers 4
```

**One lesson on a plain rate.** The beat-1 ablation of the 0.11.0 plan judges `beat 1` on a stated rate rather than the significance count (22 of 30 against one opponent), to see what the top of the ladder does with learners that cleared it more easily. `--lesson-bar` takes a name and a rate; the name holds a space, so quote it. Every other lesson and the criterion itself are unchanged, and `--no-spend-alpha` brings back one level per attempt when a comparison against a 0.10 run needs it.

```bash
python experiments/run_comparison.py --methods imitation,ppo --curriculum lessons_full \
  --lesson-bar "beat 1=0.6" --iterations 2000 --workers 4
```

### The results folder

`results/<name>_<timestamp>/`:

| Path | Contents |
| --- | --- |
| `config.json` | The base config, the comparison settings (including `until_win_rate`, `win_window`, `margin`, `spend_alpha` and `lesson_bars`), `win_bars` (each variant's window bar as a rate), `criteria` (each variant's criterion with its null rate and margin, since 0.11.0), every variant and its settings; since 0.12.1 also `resumed_from` (the folder continued, or null), `resumed_variants` and `finished_at` (null until the report is written) |
| `results.csv` | One row per variant: `variant`, `method`, `iterations`, `train_seconds`, `final_mean_score`, `best_val_score`, `reached_criterion`, `iterations_to_criterion`, `seconds_to_criterion`, `extended_iterations`, `failed_lessons`, `final_val_win_rate`, `tournament_score`, `tournament_win_rate`, `tournament_survival`, `tournament_kills`, `lines_of_code` |
| `summary.json` | The table rows, the tournament dictionary, and every learning curve row |
| `results_table.tex` | The same table for a paper |
| `report.md` | The generated ranking (by tournament win rate, then score), the best, simplest and fastest, the criterion table, the warm-versus-cold table when there are pairs, the method notes, the chart list |
| `complete.json` | Written last (since 0.12.1): the commit, the finish time, and the size and SHA-256 of the five record files above. Its absence means the run never finished; `experiments/check_runs.py` reads it |
| `plots/score_by_method.png` | Mean score per iteration, one line per variant |
| `plots/score_by_time.png` | Mean score against training seconds |
| `plots/validation_by_method.png` | Validation score per iteration |
| `plots/entropy_by_method.png` | Policy entropy per iteration |
| `plots/win_rate_by_method.png` | Validation win rate per iteration (games won by the learner) |
| `plots/win_rate_by_time.png` | Validation win rate against training seconds |
| `plots/curriculum_by_method.png` | Opponents per iteration: the curriculum ladder each variant climbed |
| `plots/length_by_method.png` | Average game length per iteration |
| `plots/tournament_mean_score.png`, `tournament_win_rate.png`, `tournament_mean_survival.png`, `tournament_mean_kills.png` | Tournament bars |
| `plots/lines_of_code.png`, `plots/train_seconds.png` | Implementation size and training time bars |
| `runs/<variant>_<timestamp>/` | Each variant's own `save_run` folder: `config.json`, `history.json`, `learning.json`, `events.txt`, `champion.json`, `plots/`, and since 0.12.1 `verdict.json` (the comparison's judgement of the variant: criterion, seconds, extension, failed lessons, stall, confirmation batches, learners) and `complete.json` (the variant's own marker, which `--resume` requires before reusing the folder) |

## Gotchas
- `--save-replays-every N` writes a `.replay` of every Nth iteration's training game per variant under `results/<run>/replays/<variant>/`, so a run can be watched afterwards in the dashboard (Play tab, Load replay). Off by default because a 120-cell game is a few megabytes per replay.
- **`--resume` needs every other flag repeated.** The settings are compared, not restored: `--resume results/x` alone is refused because the defaults differ from the recorded flags, and the message names the keys. Copy the command from the launcher or the log and append `--resume`.
- **`--resume` reuses `runs/` folders only.** A variant killed in its extension has a `runs_first_budget/` snapshot and no `runs/` folder, so it trains again from the start; the tournament is replayed for every variant, restored or not, because its numbers are not saved before the report.
- **Folders written before 0.12.1 cannot be resumed**: their variant folders have no `complete.json` and no `verdict.json`, so every variant would train again. `experiments/tournament_from_champions.py` remains the tool for those.

- **The default stops early.** `--until-win 0.5` is on unless you pass a negative value, so the `iterations` column differs between rows and `--iterations` is only a ceiling. Pass `--until-win -1` for the old fixed-budget behaviour.
- **`--pairs` needs `imitation` in `--methods`.** Without it every method falls through to a single plain variant and the report has no pair table.
- **`--pairs` is ignored with `--sizes` or `--initializers`.** Those branches come first in the code.
- **`--warm` needs `imitation` in `--methods`.** The script moves the imitation variants to the front of the list itself, and with `--sizes` or `--initializers` each variant warm-starts from the imitation variant with the same suffix (`ppo_64x32` from `imitation_64x32`). Without imitation in `--methods`, `--warm` does nothing.
- **NEAT is never warm-started** from imitation and never paired, because an imitation champion is a fixed-shape network and NEAT needs a NEAT genome.
- **`--curriculum` has no effect on imitation**, which never plays training games.
- **`--curriculum` applies to genetic, neat, reinforce and ppo.** Each judges promotion on the validation win rate (or training-game wins when `validation_games` is 0), so every one of them can climb the ladder; imitation ignores the curriculum.
- **The tournament always uses the base config.** `--sizes` and `--initializers` shape training; in the tournament every champion plays the same 24-tribute arena with its own network.
- **Runtime adds up.** Five methods at 20 iterations plus 75 games each is hours on one core, and a high `--until-win` with a large `--iterations` can be much longer. Use `--workers` and start with a smoke test.
- **The unknown method name error is a `KeyError`** from `METHODS`, raised when the first variant is built, after the run folder has already been created.
- **`--lesson-patience` applies to every curriculum kind alike**, including the plain opponent ladder from the bare `--curriculum` flag, not only the lesson curricula. It is one comparison-wide setting, not something chosen per lesson.
- **`--hunt-learners` only matters for `lessons_combat`, `lessons_full` and `lessons_fine`.** It is silently unused with `--curriculum opponents` or `--curriculum lessons`/`lessons_masked`, which have no hunting lessons.
- **`--lesson-bar` names must match a lesson exactly**, spaces included and quoted (`"beat 1=0.6"`); `beat1=0.6` stops the run with the known names listed, but only when the first curriculum variant is built, after the run folder exists. It never touches the runner's own criterion.
- **`--target-rate` warns and reports; it does not refuse.** A run with `--confirmation-games` below the batch size the target needs still trains; read the warning line and the report's criterion sentence.
- **`--set` and `--cold-set`/`--warm-set` answer different questions and do not compose the way their names might suggest.** `--set` cannot be limited to one side of a warm/cold pair; `--cold-set` and `--warm-set` cannot sweep more than one value. Reach for `--set` when you want more variants, and `--cold-set`/`--warm-set` when you want to fix a value on variants you already have.
