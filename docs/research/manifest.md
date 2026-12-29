# `manifest.py`

**Source:** [hunger_games/research/manifest.py](../../hunger_games/research/manifest.py)
**Depends on:** `hashlib`, `shlex`, `dataclasses`, `pathlib` (standard library); `yaml` (PyYAML); [comparison.md](comparison.md) (`METHODS`, for the settings check)
**Used by:** [../experiments/orchestrate.md](../experiments/orchestrate.md); `tests/test_orchestrator.py`; the manifests under `experiments/manifests/`

## Purpose

An experiment in this project is a list of `run_comparison.py` commands. Until 0.12.1 that list lived in a shell launcher (`run_experiment5.sh`, `run_experiment5b.sh`): a `BASE` string of shared flags, a few `for` loops over seeds, a `saved` guard per cell. A launcher is honest but hard to read back: which cell is the control, what does a cell cost, what did the author intend to vary. A manifest states those things as data. It is a YAML file with the shared flags once (`base`), the groups that vary them (each inherits `base` and overrides a few fields), the seeds, the dependencies, a budget, the analysis to run afterwards and the registration metadata. This module loads the file, checks it and expands it into one `Cell` per run with the exact argument list the runner will receive. It never starts a process; [../experiments/orchestrate.md](../experiments/orchestrate.md) does that.

`experiments/manifests/experiment5b.yaml` is the proof that the format loses nothing: `tests/test_orchestrator.py` expands it and checks that its nineteen commands equal the launcher's, flag for flag.

## Concepts you need

**A cell.** One `run_comparison.py` invocation: one name, one seed, one results folder. The runner compares several variants inside a cell (imitation, cold and warm PPO with `--pairs`), but the orchestrator's unit is the cell.

**Inheritance.** `base` holds what every cell shares. A group repeats only what it changes. The merge rule is small: a scalar replaces, two mappings merge key by key (so `cold_set: {episodes_per_epoch: 64}` keeps the base's other cold settings), `flags` concatenate, and `null` removes a field (so `warm_set: null` drops the base's warm settings, which is how the 64-game block of experiment 5b differs from the others).

**Groups x seeds.** A group with `seeds: [16, 19]` becomes cells `<group>_s16` and `<group>_s19`. A manifest-level `seeds` is the default for groups that give none. Cells whose names carry something other than a seed (experiment 5b's `bar_beat1_0.60`) are written in `cells:` by hand, each naming its group and its own overrides.

**Control and treatment.** A group's `role` is `control` or `treatment`. The loader does nothing with it except carry it to the dry run and the report; it exists so a reader can tell which arm the others are compared against.

**Dependencies.** `depends_on` lists cell or group names (a group means all of its cells). The orchestrator starts a cell only when every dependency is complete. The loader sorts the cells so dependencies come first and refuses a cycle.

**Status.** `metadata.status` is `exploratory`, `pilot` or `confirmatory`. The first two may be edited between runs. A confirmatory manifest is frozen: the orchestrator records the file's sha256 in the ledger on the first run and refuses to run a file whose digest has changed since. Re-registering is a new manifest under a new name.

## The format

```yaml
name: exp6_pilot                 # the ledger and report are named after it
description: >                   # free text; state the cost arithmetic here
  ...
base:                            # what every cell shares; each key is one runner flag
  methods: ppo                   # --methods (a comma string or a list)
  curriculum: lessons_combat     # --curriculum
  iterations: 150                # --iterations
  extend_iterations: 300         # --extend-iterations
  games: 75                      # --games
  workers: 6                     # --workers
  lesson_patience: 1000          # --lesson-patience
  cold_set: {episodes_per_epoch: 64, entropy_bonus: 0.001}   # one --cold-set NAME=VALUE per entry
  warm_set: {retention_games: 5}                              # one --warm-set per entry
  config: {reward.discount: 0.995}                            # one --config DOTTED=VALUE per entry
  flags: --until-win 0.5 --window 5 --min-free-gb 5          # any other runner words, a string or a list
seeds: [16]                      # the default seeds of every group
groups:
  control: {role: control, estimated_hours: 0.48}
  target_kl:
    role: treatment
    cold_set: {target_kl: 0.02}  # merged over base's cold_set
    estimated_hours: 0.48
    depends_on: [control]        # optional; cell or group names
cells:                           # optional explicit cells
  - {name: bar_beat1_0.60, group: bar_rates, seed: 16, flags: ['--lesson-bar', 'beat 1=0.60']}
budget:
  max_hours: 2.0                 # the dry run and the run refuse when the estimate exceeds it
  max_concurrent: 1              # cells at once
  max_hours_per_cell: 1.0        # the outer watchdog: a cell past it is terminated and classed "stalled"
  progress_timeout: 900          # seconds of log silence before a cell is classed stalled (default 900; null turns it off)
  min_free_gb: 5                 # the orchestrator refuses to start a cell under this (the runner checks too)
  cooldown_seconds: 210          # sleep this long after every cell ends before the next starts (default 210; 0 turns it off; 30 allowed for engineering benchmarks under 10 min; stretched to 210 when the gate is on and the state cannot be read)
  thermal_gate: true             # after the cooldown, read the macOS thermal state and hold while it is not nominal
  thermal_recheck_seconds: 30    # between rechecks during a hold (default 30)
  thermal_sample_seconds: 60     # between samples while a cell runs (default 60; null turns sampling off)
  thermal_hold_limit_seconds: 1800   # a hold this long pauses the queue (default 1800)
retry: {failed: true, stalled: false}   # one second attempt for these classes
# or, instead: {policy: once_from_scratch, thermal_resume_validated: true} (see experiments/orchestrate.md)
analysis:
  after_cell: ["python3 experiments/analyze_promotions.py {run}"]   # {run}, {cell}, {results} are filled in
  after_manifest: []
metadata:
  experiment: 6-pilot
  questions: [ppo-levers]        # research question ids
  hypotheses: [H6-1, H6-2, H6-3]
  registered: 2026-12-07
  status: pilot                  # exploratory | pilot | confirmatory
```

Every key above is the whole vocabulary; anything else is refused with the list of allowed keys. Values are written the way the runner should see them: YAML reads `0.60` as the number 0.6, so a rate that must stay `0.60` in a name or a flag is quoted.

The argument list of a cell is always in the same order: the scalar fields in the order of `SCALAR_FIELDS`, then `--cold-set`, `--warm-set` and `--config` entries in mapping order, then `flags`, then `--seed` and `--name`. Two loads of the same file give the same lists, which is what lets the ledger compare a cell's command with what ran before.

The scalar field `max_interactions` becomes `--max-interactions`, the scientific cap.

## Walkthrough

### Constants

`enforce_max_hours` (default `false`) makes the orchestrator refuse new attempts that would pass `max_hours`; it needs a positive `max_hours` ([../experiments/orchestrate.md](../experiments/orchestrate.md)). `BUDGET_DEFAULTS` gained two keys with TD-080: `thermal_critical_action` (`"flag"`, the default and the old behaviour, or `"suspend"`: ask a running cell to checkpoint and exit when the thermal state is critical) and `thermal_suspend_grace_seconds` (300, the time the cell has to exit before its process group is terminated). `thread_env` (null by default: change nothing) maps some of `OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` and `NUMEXPR_NUM_THREADS` to positive whole numbers; the orchestrator sets them in every cell's environment. Thread counts change floating-point results (a diagnostics review found different golden PPO genomes with the OpenMP and vecLib variables at 1), so an experiment that compares arms against references should pin them. `load_manifest` rejects any other action, and `suspend` with `thermal_gate: false` or `thermal_sample_seconds: null`, which could never act. A frozen manifest that omits them gets the defaults, so its behaviour and its sha256 are unchanged.

`escalate_hours` (default null) is an alert line under `max_hours`: crossing it, by hours spent or by a launch's forecast, is recorded once and stops nothing. `prevent_sleep` (default true) makes the orchestrator hold `caffeinate -i -s -w <its pid>` for the whole queue and restart it if it dies (macOS only; the owner's standing requirement of 2026-12-28).

`SCALAR_FIELDS` and `MAPPING_FIELDS` are the base fields and the order their flags are written in; `BASE_KEYS` adds `flags`. `GROUP_KEYS`, `CELL_KEYS`, `MANIFEST_KEYS`, `ANALYSIS_KEYS` and `METADATA_KEYS` are the allowed keys of each section. `BUDGET_DEFAULTS` (`max_hours` None, `max_concurrent` 1, `max_hours_per_cell` None, `min_free_gb` None, `progress_timeout` 900, `cooldown_seconds` 210, `thermal_gate` True, `thermal_recheck_seconds` 30, `thermal_sample_seconds` 60, `thermal_hold_limit_seconds` 1800; the last five are read by the orchestrator's thermal policy, see [orchestrate.md](../experiments/orchestrate.md)) and `RETRY_DEFAULTS` (both False) fill what a manifest leaves out. `STATUSES` and `ROLES` are the closed vocabularies.

### `ManifestError`

A `ValueError` for every refusal: an unknown key, a missing or non-integer seed, a group nobody uses, a duplicate name, a name that is another cell's plus `_...`, a cycle, a setting no method has, a bad status or role.

### `Cell`

`name`, `group`, `seed`, `fields` (the merged mapping the command was built from), `args` (the words after `experiments/run_comparison.py`), `estimated_hours`, `depends_on` (cell names after resolution) and `role`.

### `Manifest`

`name`, `path`, `sha256`, `description`, `cells` (in dependency order), `budget`, `retry`, `analysis`, `metadata`; `status` reads the metadata with `exploratory` as the default.

### `check_keys(section, allowed, where)`

Refuses a non-mapping section or one with keys outside `allowed`, naming them and the allowed set.

### `words(flags)`

The `flags` field as a word list: a string is split with `shlex` (so `--lesson-bar "beat 1=0.6"` stays two words), a list is taken as written, `None` is empty.

### `merge(base, override)`

The inheritance rule described above. Keys outside `BASE_KEYS` (a group's `seeds`, `role`, `estimated_hours`) are not part of the command and are skipped.

### `methods_of(fields)`

The method names of a cell from its `methods` field, a comma string or a list.

### `check_settings(names, methods, where)`

The runner's `check_known` for a manifest: each `cold_set` or `warm_set` name, with an optional `method.` prefix, must name a field of a settings class of one of the methods being run (imitation excluded, as the runner excludes it). The runner would refuse the same command a second after starting; this check finds the mistake at load time, before a queue of nineteen cells is started. The check is written here rather than imported from `experiments/run_comparison.py` because package code does not import scripts.

### `build_args(fields, name, seed)`

The argument list in the fixed order.

### `make_cell(name, group, seed, fields, extra, role)`

Checks the seed is an integer, runs `check_settings` on both sides, checks `estimated_hours` is a number, builds the `Cell`.

### `expand_cells(data)`

Checks `base` and each group, merges each group over `base`, makes one cell per seed of each group (`<group>_s<seed>`), then the explicit `cells` (each merged over its group, or over `base` when it names none; a cell's own `estimated_hours` and `depends_on` win over its group's). Refuses a group no cell comes from, a duplicate name, a name that is another cell's name plus `_...` (such as `a` and `a_b`: both would match the results folder pattern `a_*`, which neither `make_run_dir` nor the orchestrator could keep apart) and an empty manifest.

### `order_cells(cells)`

Resolves each `depends_on` entry to cell names (a group name expands to its cells), then places cells one at a time, always the first in file order whose dependencies are placed. When none is, the rest form a cycle and the error names them.

### `estimate_hours(cell, seconds_per_iteration=None)`

With a cost model, `(iterations + extend_iterations) x seconds / 3600`: an upper bound on training (a run that meets the criterion stops early) that omits the tournaments. Without one, the manifest's `estimated_hours`, or 0.

### `file_sha256(path)`

The digest the ledger records and the confirmatory check compares.

### `load_manifest(path)`

Reads the YAML, checks the top level, the budget (`max_concurrent` an integer of at least 1; `progress_timeout` a positive number of seconds or null, never a boolean, since YAML's `yes` would read as the integer 1), the thermal settings (`cooldown_seconds` a number of 0 or more, the recheck and hold-limit seconds positive numbers, the sample interval a positive number or null, none of them a boolean; `thermal_gate` a real true or false), the retry policy (every value a real true or false; a string like `"no"` is refused rather than treated as truthy), the retry policy, the analysis hooks and the metadata, expands and orders the cells, returns the `Manifest`. Each hook template is dry-formatted with empty `run`, `cell` and `results` values, so a stray brace or a placeholder with another name is a `ManifestError` at load time rather than a crash in the middle of a running queue.

## Writing a manifest for a new experiment

1. Copy `experiments/manifests/exp6_pilot.yaml` and rename it. Put the flags every arm shares in `base`, exactly as the launcher would have written them (the runner's defaults stay the runner's: do not restate them).
2. One group per arm. Give the control `role: control`. Override only the field the arm changes.
3. Choose the seeds. One seed is a pilot; the frontier used four (16, 19, 20, 21) and a fifth (22).
4. Put `estimated_hours` on each group from the profiler's table in `CHANGELOG.md` (0.12.0) or a pilot cell, and write the arithmetic in `description`. Set `budget.max_hours` to what you are prepared to spend; the dry run refuses an estimate above it.
5. Leave `progress_timeout` at its default unless the cells have a legitimate silence longer than fifteen minutes; set `max_hours_per_cell` to about twice the estimate as the outer bound, and `retry.failed: true` so a crash gets one more attempt.
6. `python3 experiments/orchestrate.py <file> --dry-run` and read every command. Then run.

## Gotchas

- A budget key a manifest omits takes its default from `BUDGET_DEFAULTS`, and the manifest's sha256 is the hash of the file's bytes, so adding a default never changes a frozen manifest's fingerprint. The frozen experiment-6 manifests therefore pick up the 210-second cooldown, the thermal gate and the sleep assertion (`prevent_sleep`) when they are next run; the orchestrator prints the values in use at the start of every run.

- `flags` concatenate rather than override. A flag that an arm must change (not add) belongs in a group's own `flags` with the base's copy removed, or in a scalar field when there is one.
- The launchers end commands with `2>&1`; a manifest does not, because the orchestrator captures both streams into the cell's log itself.
- YAML booleans: YAML reads `true`, `True`, `yes` and `on` all as a boolean, which `build_args` formats as `True`, so `neural.legal_mask: true` reaches the runner as `neural.legal_mask=True` and `--config` parses the Python literal. A value that must stay the literal string `yes` or `on` has to be quoted.
- A manifest-level `seeds` with a group that also lists `seeds`: the group's list wins, it is not a union.
- Group names make cell names: a group `control` at seed 1 is `control_s1`, so a group called `control_s1` would be refused by the prefix rule.
- The settings check knows the trainers' settings classes, not the simulation config: a wrong `config` key is caught by the runner when the cell starts, not at load time.
