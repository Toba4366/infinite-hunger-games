"""Experiment manifests: a YAML file that says which comparison runs an experiment consists of.

A manifest replaces a hand-written launcher such as `experiments/run_experiment5b.sh`. It names the experiment,
gives the flags every run shares (`base`), the groups that vary them (a control and its treatments), the seeds each
group runs at, the dependencies between runs, a time budget, the analysis commands to run afterwards and the
registration metadata. `load_manifest` reads the file, checks it and expands it into one `Cell` per run, each
with the exact `run_comparison.py` argument list, in an order that respects the dependencies. The orchestrator
(`experiments/orchestrate.py`) runs those cells; this module never starts a process.
"""

# Manifests are fingerprinted so a confirmatory one can be frozen.
import hashlib

# Flag strings are split the way a shell would.
import shlex

# Cells and manifests are plain records.
from dataclasses import dataclass, field

# Paths.
from pathlib import Path

# Any value a YAML file can hold.
from typing import Any

# PyYAML reads the file.
import yaml

# The methods' settings classes: a cold_set must name a field one of the chosen methods has.
from hunger_games.research.comparison import METHODS

# The thread variables a budget may pin.
from hunger_games.training.checkpoint import THREAD_VARS

# The fields of `base` that become one flag each, in the order the flag list is written.
SCALAR_FIELDS = (
    # What trains and on what.
    "methods",
    "curriculum",
    # The iteration budgets.
    "iterations",
    "extend_iterations",
    # Tournament games and workers.
    "games",
    "workers",
    # The lesson patience.
    "lesson_patience",
    # The scientific cap; last, so the commands of older manifests keep their word order.
    "max_interactions",
)
# The fields that hold a NAME: VALUE mapping and become one repeated flag per entry.
MAPPING_FIELDS = ("cold_set", "warm_set", "config")
# Everything `base` (and a group or cell overriding it) may contain; `flags` is raw extra words for the runner.
BASE_KEYS = frozenset(SCALAR_FIELDS + MAPPING_FIELDS + ("flags",))
# What a group may contain beyond the base fields.
GROUP_KEYS = BASE_KEYS | {"role", "description", "seeds", "estimated_hours", "depends_on"}
# What an explicit cell may contain beyond the base fields.
CELL_KEYS = BASE_KEYS | {"name", "group", "seed", "description", "estimated_hours", "depends_on"}
# The top-level keys.
MANIFEST_KEYS = frozenset(
    ("name", "description", "base", "groups", "seeds", "cells", "budget", "retry", "analysis", "metadata")
)
# The budget's keys and their defaults (None means no limit; one cell at a time). progress_timeout is the seconds
# of log silence after which the orchestrator treats a cell as stalled: a 64-game iteration with its confirmation
# batch is under 30 s even on a shared machine (COMPUTE_BUDGET.md 6.1: 1.5 to 5.3 s a learning iteration), the final
# report about a minute, and the longest single iteration on record is 449 s under swap thrash (the lessons_methods
# paper), so 900 leaves a two-fold margin over the worst case and a hundred-fold over normal operation.
BUDGET_DEFAULTS = {
    "max_hours": None,
    # Opt-in: refuse a new attempt that would pass max_hours (false: max_hours only warns once a queue is running).
    "enforce_max_hours": False,
    # A warning line under max_hours: crossing it (hours spent, or the forecast at a launch) alerts the lead but stops
    # nothing (the owner's 6G decision of 2026-12-28: 45 h stays the escalation threshold under a 50 h budget).
    "escalate_hours": None,
    # Hold a macOS sleep assertion, `caffeinate -i -s -w <orchestrator pid>`, for the whole queue (the owner's standing
    # requirement of 2026-12-28); the orchestrator checks it stays alive and restarts it if it dies.
    "prevent_sleep": True,
    "max_concurrent": 1,
    "max_hours_per_cell": None,
    "min_free_gb": None,
    "progress_timeout": 900,
    # Thermal management (experiments/orchestrate.py): seconds the queue sleeps after every cell ends before it
    # starts the next one (the owner's 2026-12-26 rule: 210 s, so the machine sheds heat between runs).
    "cooldown_seconds": 210,
    # Whether to read the macOS thermal state after the cooldown and hold the queue while it is not nominal.
    "thermal_gate": True,
    # Seconds between rechecks while the gate is holding, and between samples while a cell runs (null: no sampling).
    "thermal_recheck_seconds": 30,
    "thermal_sample_seconds": 60,
    # Seconds of continuous hold after which the queue pauses and exits with a banner for the lead.
    "thermal_hold_limit_seconds": 1800,
    # What to do with a cell that is running when the thermal state turns critical (TD-080): "flag" logs it and
    # holds new launches (the default, the behaviour before checkpoints existed); "suspend" asks the cell to write a
    # checkpoint at its next iteration and exit, to be resumed once the machine is nominal again.
    "thermal_critical_action": "flag",
    # Seconds a suspended cell has to write its checkpoint and exit before the orchestrator terminates its group.
    "thermal_suspend_grace_seconds": 300,
    # Thread variables set in every cell's environment, e.g. {OMP_NUM_THREADS: 1} (null: inherit, the default).
    "thread_env": None,
}
# The retry policy: whether a failed or a stalled cell is run a second time.
RETRY_DEFAULTS = {"failed": False, "stalled": False}
# The opt-in policy of experiment 6G (design section 8a), written `retry: {policy: once_from_scratch}`: an operational
# or implementation failure is retried exactly once, from scratch; a second one makes the cell missing.
RETRY_ONCE = "once_from_scratch"
# Analysis hooks: commands after each completed cell and after the whole manifest completes.
ANALYSIS_KEYS = frozenset(("after_cell", "after_manifest"))
# Registration metadata.
METADATA_KEYS = frozenset(("experiment", "questions", "hypotheses", "registered", "status"))
# A manifest's status: exploratory runs may change freely, a confirmatory one is frozen once it has started.
STATUSES = ("exploratory", "pilot", "confirmatory")
# A group's role, so a report can tell the control from its treatments.
ROLES = ("control", "treatment")


class ManifestError(ValueError):
    """A manifest that cannot be run: an unknown key, a missing seed, a cycle, a setting no method has."""


@dataclass
class Cell:
    """One comparison run: its name, seed, merged fields and the runner's argument list."""

    # The run's name, which `run_comparison.py --name` receives and the results folder starts with.
    name: str
    # The group it came from (empty for a free-standing cell).
    group: str
    # The seed `--seed` receives.
    seed: int
    # The merged base + group + cell fields the command was built from.
    fields: dict[str, Any]
    # The words after `experiments/run_comparison.py`.
    args: list[str]
    # The hours the author expects the cell to take (None when not given).
    estimated_hours: float | None = None
    # Names of the cells that must complete before this one starts.
    depends_on: list[str] = field(default_factory=list)
    # The group's role, control or treatment (empty when the group gave none).
    role: str = ""


@dataclass
class Manifest:
    """A loaded manifest: its cells in dependency order and the sections the orchestrator reads."""

    # The experiment's name; the ledger and status report are named after it.
    name: str
    # The path the file was read from.
    path: Path
    # The sha256 of the file's bytes.
    sha256: str
    # One line about the experiment.
    description: str
    # The cells, in an order where every dependency comes before the cell that needs it.
    cells: list[Cell]
    # max_hours, max_concurrent, max_hours_per_cell, min_free_gb, progress_timeout.
    budget: dict[str, Any]
    # failed, stalled; with the once_from_scratch policy also policy and thermal_resume_validated.
    retry: dict[str, Any]
    # after_cell, after_manifest: lists of command strings.
    analysis: dict[str, list[str]]
    # experiment, questions, hypotheses, registered, status.
    metadata: dict[str, Any]

    @property
    def status(self) -> str:
        """The manifest's registration status (exploratory when the metadata gives none)."""
        # Default to the loosest status.
        return self.metadata.get("status", "exploratory")


def check_keys(section: Any, allowed: frozenset, where: str) -> None:
    """Refuse a section with a key the format does not know (a typo would otherwise be silently ignored)."""
    # A section must be a mapping to have keys at all.
    if not isinstance(section, dict):
        raise ManifestError(f"{where}: expected a mapping, got {type(section).__name__}")
    # Anything the format does not know.
    unknown = sorted(set(section) - allowed)
    # Name them all at once.
    if unknown:
        raise ManifestError(f"{where}: unknown key(s) {', '.join(unknown)}; allowed: {', '.join(sorted(allowed))}")


def words(flags: Any) -> list[str]:
    """The `flags` field as a list of words: a string is split like a shell line, a list is taken as written."""
    # Nothing given.
    if flags is None:
        return []
    # A string: shell splitting keeps a quoted value such as "beat 1=0.6" as one word.
    if isinstance(flags, str):
        return shlex.split(flags)
    # A list of words.
    return [str(word) for word in flags]


def merge(base: dict, override: dict) -> dict:
    """Base fields with a group's or cell's overrides applied.

    A `null` value removes the field (so a group can drop the base's `warm_set`), two mappings merge key by key,
    `flags` concatenate, and anything else replaces the base value.
    """
    # Start from a copy of the base.
    merged = dict(base)
    # Apply each override.
    for key, value in override.items():
        # Only the runner fields merge; a group's seeds or role are not part of the command.
        if key not in BASE_KEYS:
            continue
        # null drops the field.
        if value is None:
            merged.pop(key, None)
        # Extra flags are appended to the shared ones.
        elif key == "flags":
            merged[key] = words(merged.get(key)) + words(value)
        # A mapping over a mapping: the override's entries win, the rest stay.
        elif isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = {**merged[key], **value}
        # A scalar replaces.
        else:
            merged[key] = value
    # Done.
    return merged


def methods_of(fields: dict) -> list[str]:
    """The method names a cell runs, from its `methods` field (a comma string or a list)."""
    # The field as written.
    raw = fields.get("methods", "")
    # A list or a comma-separated string.
    names = raw if isinstance(raw, list) else str(raw).split(",")
    # Trimmed, empties dropped.
    return [str(name).strip() for name in names if str(name).strip()]


def check_settings(names: list[str], methods: list[str], where: str) -> None:
    """Refuse a cold_set or warm_set entry no chosen method has (the runner's `check_known`, for a manifest).

    The runner would refuse the same command in a second when it starts; this check finds it at load time, before a
    queue of cells is started.
    """
    # Each setting name.
    for name in names:
        # An optional "method." prefix narrows the candidates.
        method, _, setting = name.rpartition(".")
        # A prefixed method must be one of the methods being run.
        if method and method not in methods:
            raise ManifestError(
                f"{where}: {name}: {method!r} is not one of the methods being run ({', '.join(methods)})"
            )
        # The methods the setting could belong to.
        candidates = [method] if method else methods
        # Every method must exist.
        for candidate in candidates:
            if candidate not in METHODS:
                raise ManifestError(f"{where}: {candidate!r} is not a method ({', '.join(METHODS)})")
        # At least one of them must have the field.
        if not any(hasattr(METHODS[m][1](), setting) for m in candidates):
            raise ManifestError(f"{where}: none of {', '.join(candidates)} has a setting called {setting!r}")


def build_args(fields: dict, name: str, seed: int) -> list[str]:
    """The words after `experiments/run_comparison.py` for one cell, always in the same order."""
    # The list being built.
    args: list[str] = []
    # One flag per scalar field, in the fixed order.
    for key in SCALAR_FIELDS:
        # Only fields the manifest set.
        if key in fields and fields[key] is not None:
            # A list of methods becomes the runner's comma string.
            value = ",".join(fields[key]) if isinstance(fields[key], list) else fields[key]
            # `extend_iterations` becomes `--extend-iterations`.
            args += ["--" + key.replace("_", "-"), str(value)]
    # One repeated flag per mapping entry, in the mapping's order.
    for key in MAPPING_FIELDS:
        for setting, value in (fields.get(key) or {}).items():
            args += ["--" + key.replace("_", "-"), f"{setting}={value}"]
    # The raw extra words.
    args += words(fields.get("flags"))
    # The seed and the name last.
    args += ["--seed", str(seed), "--name", name]
    # Done.
    return args


def make_cell(name: str, group: str, seed: Any, fields: dict, extra: dict, role: str) -> Cell:
    """Check one cell's fields and build it."""
    # A cell without a seed cannot be run reproducibly.
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ManifestError(f"cell {name}: seed must be an integer, got {seed!r} (missing seeds?)")
    # The settings must belong to the methods being run (imitation has no trainer settings).
    trainable = [m for m in methods_of(fields) if m != "imitation"]
    # Both sides.
    for key in ("cold_set", "warm_set"):
        check_settings(list((fields.get(key) or {}).keys()), trainable, f"cell {name} {key}")
    # The estimate, when given, is a number of hours.
    hours = extra.get("estimated_hours")
    if hours is not None and not isinstance(hours, int | float):
        raise ManifestError(f"cell {name}: estimated_hours must be a number")
    # Build it.
    return Cell(
        name=name,
        group=group,
        seed=seed,
        fields=fields,
        args=build_args(fields, name, seed),
        estimated_hours=None if hours is None else float(hours),
        depends_on=list(extra.get("depends_on") or []),
        role=role,
    )


def expand_cells(data: dict) -> list[Cell]:
    """Every cell of a manifest: each group crossed with its seeds, then the explicit cells, in file order."""
    # The shared fields.
    base = data.get("base") or {}
    check_keys(base, BASE_KEYS, "base")
    # The groups, each inheriting base.
    groups = data.get("groups") or {}
    check_keys(groups, frozenset(groups), "groups")
    # Per group: its merged fields, for the explicit cells that name it.
    merged_groups: dict[str, dict] = {}
    # The cells in order.
    cells: list[Cell] = []
    # Each group.
    for group_name, group in groups.items():
        # Check the keys.
        check_keys(group, GROUP_KEYS, f"group {group_name}")
        # The role, when given, is control or treatment.
        role = group.get("role", "")
        if role and role not in ROLES:
            raise ManifestError(f"group {group_name}: role must be one of {', '.join(ROLES)}")
        # Inherit and override.
        merged_groups[group_name] = merge(base, group)
        # Its seeds, else the manifest's shared seeds.
        seeds = group.get("seeds", data.get("seeds"))
        # Cells named <group>_s<seed>, carrying the group's estimate and dependencies.
        for seed in seeds or []:
            cells.append(make_cell(f"{group_name}_s{seed}", group_name, seed, merged_groups[group_name], group, role))
    # The explicit cells.
    for index, cell in enumerate(data.get("cells") or []):
        # Check the keys.
        check_keys(cell, CELL_KEYS, f"cells[{index}]")
        # A cell needs a name.
        if "name" not in cell:
            raise ManifestError(f"cells[{index}]: a cell needs a name")
        # Its group, when it names one, must exist.
        group_name = cell.get("group", "")
        if group_name and group_name not in groups:
            raise ManifestError(f"cell {cell['name']}: group {group_name!r} is not defined")
        # The group's merged fields (or base) with the cell's own overrides.
        parent = merged_groups[group_name] if group_name else base
        group = groups.get(group_name, {})
        # The cell's own estimate and dependencies win over the group's.
        extra = {**{k: group[k] for k in ("estimated_hours", "depends_on") if k in group}, **cell}
        # Build it.
        cells.append(
            make_cell(cell["name"], group_name, cell.get("seed"), merge(parent, cell), extra, group.get("role", ""))
        )
    # A group with neither seeds nor explicit cells runs nothing: say so instead of silently doing nothing.
    used = {cell.group for cell in cells}
    for group_name in groups:
        if group_name not in used:
            raise ManifestError(f"group {group_name}: no seeds and no cells name it (missing seeds)")
    # Names must be unique: the results folder and the ledger are keyed by them.
    names = [cell.name for cell in cells]
    for name in names:
        if names.count(name) > 1:
            raise ManifestError(f"cell {name} is defined more than once")
        # `a` and `a_b` would share the folder pattern `a_*`, which neither make_run_dir nor the ledger can keep apart.
        for other in names:
            if other.startswith(f"{name}_"):
                raise ManifestError(
                    f"cell {other} starts with cell {name} plus '_', so their results folders would mix"
                )
    # At least one cell.
    if not cells:
        raise ManifestError("the manifest defines no cells")
    # Done.
    return cells


def order_cells(cells: list[Cell]) -> list[Cell]:
    """Resolve dependencies (a group name means every cell of the group) and sort so dependencies come first.

    The order is stable: among the cells whose dependencies are placed, file order decides. A cycle raises.
    """
    # Cells by name and by group.
    by_name = {cell.name: cell for cell in cells}
    by_group: dict[str, list[str]] = {}
    for cell in cells:
        by_group.setdefault(cell.group, []).append(cell.name)
    # Replace each dependency by the cell names it stands for.
    for cell in cells:
        # The resolved list.
        resolved: list[str] = []
        for dependency in cell.depends_on:
            # A cell name, a group name, or a mistake.
            if dependency in by_name:
                resolved.append(dependency)
            elif dependency in by_group:
                resolved.extend(by_group[dependency])
            else:
                raise ManifestError(f"cell {cell.name}: depends_on {dependency!r} is neither a cell nor a group")
        # Deduplicated, order kept.
        cell.depends_on = list(dict.fromkeys(resolved))
    # Kahn's algorithm, picking the first ready cell in file order each time.
    placed: list[Cell] = []
    done: set[str] = set()
    remaining = list(cells)
    # Until every cell is placed.
    while remaining:
        # The first cell whose dependencies are all placed.
        ready = next((cell for cell in remaining if all(d in done for d in cell.depends_on)), None)
        # None ready: what is left depends on itself somewhere.
        if ready is None:
            raise ManifestError(f"depends_on has a cycle among: {', '.join(cell.name for cell in remaining)}")
        # Place it.
        placed.append(ready)
        done.add(ready.name)
        remaining.remove(ready)
    # Done.
    return placed


def estimate_hours(cell: Cell, seconds_per_iteration: float | None = None) -> float:
    """The cell's cost estimate: from a cost model when one is given, else the manifest's `estimated_hours`.

    The cost model is the profiler's warm median in seconds per PPO iteration; the estimate is that times the
    iterations plus the extension cap, an upper bound because a run that meets the criterion stops early and a
    lower one because the tournaments are not counted.
    """
    # The cost model.
    if seconds_per_iteration is not None:
        # The iterations a cell can spend at most.
        iterations = int(cell.fields.get("iterations") or 0) + int(cell.fields.get("extend_iterations") or 0)
        # Seconds to hours.
        return iterations * seconds_per_iteration / 3600
    # The author's figure, zero when none was given.
    return cell.estimated_hours or 0.0


def file_sha256(path: Path) -> str:
    """The sha256 hex digest of a file's bytes."""
    # Whole file at once; manifests are small.
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifest(path: str | Path) -> Manifest:
    """Read, validate and expand a manifest file."""
    # The file.
    path = Path(path)
    # YAML to Python.
    data = yaml.safe_load(path.read_text())
    # The top level must be a mapping with known keys.
    check_keys(data, MANIFEST_KEYS, path.name)
    # A name is required.
    if not data.get("name"):
        raise ManifestError(f"{path.name}: the manifest needs a name")
    # The budget, with defaults.
    budget = {**BUDGET_DEFAULTS, **(data.get("budget") or {})}
    check_keys(budget, frozenset(BUDGET_DEFAULTS), "budget")
    # At least one cell at a time.
    if not isinstance(budget["max_concurrent"], int) or budget["max_concurrent"] < 1:
        raise ManifestError("budget.max_concurrent must be an integer of at least 1")
    # Enforcement is a real boolean, and needs a positive number of hours to enforce.
    if not isinstance(budget["enforce_max_hours"], bool):
        # Anything else is a typo.
        raise ManifestError("budget.enforce_max_hours must be true or false")
    # A YAML boolean would pass as a number, so it is excluded by name.
    hours = budget["max_hours"]
    if budget["enforce_max_hours"] and not (type(hours) in (int, float) and hours > 0):
        # There would be nothing to enforce.
        raise ManifestError("budget.enforce_max_hours needs a positive budget.max_hours")
    # The progress watchdog's silence limit: a positive number of seconds, or null to turn it off.
    timeout = budget["progress_timeout"]
    # A YAML `yes` would otherwise pass as the integer 1 (bool is a subclass of int) and kill every cell after a minute.
    if timeout is not None and (isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0):
        raise ManifestError("budget.progress_timeout must be a positive number of seconds, or null")
    # The thermal settings: numbers (never YAML booleans, which pass as integers), the gate switch a real boolean.
    for key in (
        "cooldown_seconds",
        "thermal_recheck_seconds",
        "thermal_sample_seconds",
        "thermal_hold_limit_seconds",
        "thermal_suspend_grace_seconds",
    ):
        value = budget[key]
        # Only the sampling interval may be null (no sampling); the cooldown may be 0 (off), the rest must be positive.
        if value is None and key == "thermal_sample_seconds":
            continue
        # A bool or a non-number fails first, so the comparison below only ever sees numbers.
        is_number = isinstance(value, (int, float)) and not isinstance(value, bool)
        low_ok = is_number and (value >= 0 if key == "cooldown_seconds" else value > 0)
        if not low_ok:
            raise ManifestError(f"budget.{key} must be a valid number of seconds (cooldown 0 or more, others positive)")
    if not isinstance(budget["thermal_gate"], bool):
        raise ManifestError("budget.thermal_gate must be true or false")
    # The sleep switch is a real boolean too.
    if not isinstance(budget["prevent_sleep"], bool):
        raise ManifestError("budget.prevent_sleep must be true or false")
    # The escalation line: null, or a positive number of hours (never a YAML boolean).
    escalate = budget["escalate_hours"]
    if escalate is not None and (isinstance(escalate, bool) or not isinstance(escalate, (int, float)) or escalate <= 0):
        raise ManifestError("budget.escalate_hours must be a positive number of hours, or null")
    if budget["thermal_critical_action"] not in ("flag", "suspend"):
        raise ManifestError('budget.thermal_critical_action must be "flag" or "suspend"')
    # Suspend acts on the samples taken while a cell runs; without them it would silently never happen.
    if budget["thermal_critical_action"] == "suspend" and (
        not budget["thermal_gate"] or budget["thermal_sample_seconds"] is None
    ):
        raise ManifestError("budget.thermal_critical_action suspend needs thermal_gate true and thermal_sample_seconds")
    # Thread settings: only the known variables (a typo would silently pin nothing), each a positive whole number.
    threads = budget["thread_env"]
    if threads is not None and not (
        isinstance(threads, dict)
        and set(threads) <= set(THREAD_VARS)
        and all(str(value).isdigit() and int(value) > 0 for value in threads.values())
    ):
        raise ManifestError(f"budget.thread_env must map some of {', '.join(THREAD_VARS)} to positive whole numbers")
    # The retry policy, with defaults; every value must be a real true or false, since a string like "no" is truthy.
    given = data.get("retry") or {}
    retry = {**RETRY_DEFAULTS, **given}
    # The once_from_scratch policy replaces the two per-class switches.
    if "policy" in given:
        # Its own keys only: mixing it with `failed` or `stalled` would leave two rules in force.
        check_keys(given, frozenset(("policy", "thermal_resume_validated")), "retry")
        # There is one policy.
        if given["policy"] != RETRY_ONCE:
            raise ManifestError(f"retry.policy must be {RETRY_ONCE}")
        # Whether resumed-equals-uninterrupted was validated; False unless the author says so.
        retry.setdefault("thermal_resume_validated", False)
        # A real true or false.
        if not isinstance(retry["thermal_resume_validated"], bool):
            raise ManifestError("retry.thermal_resume_validated must be true or false")
        # The suspend action is what leads to a resume, so it needs the validation.
        if budget["thermal_critical_action"] == "suspend" and not retry["thermal_resume_validated"]:
            raise ManifestError("thermal_critical_action suspend needs retry.thermal_resume_validated: true")
    else:
        # The original two switches.
        check_keys(retry, frozenset(RETRY_DEFAULTS), "retry")
        if not all(isinstance(value, bool) for value in retry.values()):
            raise ManifestError("retry values must be true or false")
    # The analysis hooks.
    analysis = data.get("analysis") or {}
    check_keys(analysis, ANALYSIS_KEYS, "analysis")
    # Each hook is a list of command strings.
    analysis = {key: [str(command) for command in (analysis.get(key) or [])] for key in ANALYSIS_KEYS}
    # Every template must format with the three placeholders; a stray brace would otherwise crash a running queue.
    for key, commands in analysis.items():
        for command in commands:
            try:
                command.format(run="", cell="", results="")
            except (KeyError, IndexError, ValueError) as error:
                raise ManifestError(
                    f"analysis.{key}: {command!r} has a bad placeholder ({error}); use {{run}} {{cell}} {{results}}"
                ) from error
    # The metadata and its status.
    metadata = data.get("metadata") or {}
    check_keys(metadata, METADATA_KEYS, "metadata")
    if metadata.get("status", "exploratory") not in STATUSES:
        raise ManifestError(f"metadata.status must be one of {', '.join(STATUSES)}")
    # The cells, expanded and ordered.
    cells = order_cells(expand_cells(data))
    # Done.
    return Manifest(
        name=str(data["name"]),
        path=path,
        sha256=file_sha256(path),
        description=str(data.get("description") or ""),
        cells=cells,
        budget=budget,
        retry=retry,
        analysis=analysis,
        metadata=metadata,
    )
