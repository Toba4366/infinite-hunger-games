"""Train every method under the same budget, then run the champions' tournament.

python experiments/run_comparison.py --iterations 20 --workers 4
python experiments/run_comparison.py --methods imitation,ppo,neat --iterations 30 --games 75
python experiments/run_comparison.py --sizes 16,64x32 --methods ppo        # network size comparison
python experiments/run_comparison.py --initializers xavier_uniform,he_uniform,zeros --methods ppo
python experiments/run_comparison.py <the same flags> --resume results/<run>   # continue a killed run
"""

# Command-line parsing.
import argparse
import ast

# Tracebacks on fatal signals, so a crash leaves a record.
import faulthandler

# The recorded settings of a run being resumed.
import json

# Free disk space before a run starts.
import shutil

# Make the package importable when run from the repo root.
import sys

# The clock stamp on every progress line.
import time
from pathlib import Path

# The repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Settings, the comparison.
from hunger_games.config import SimulationConfig  # noqa: E402
from hunger_games.research.artifacts import RunFolderLockedError, is_complete  # noqa: E402
from hunger_games.research.comparison import METHODS, ComparisonConfig, MethodComparison, Variant  # noqa: E402


def parse_layers(text: str) -> tuple[int, ...]:
    """'64x32' -> (64, 32)."""
    return tuple(int(part) for part in text.split("x") if part)


def parse_settings(specs: list[str]) -> list[tuple[str, object]]:
    """Turn `["learning_rate=1e-3,3e-3", "entropy_bonus=0.01"]` into `[("learning_rate", 0.001), ...]`."""
    # Every (name, value) pair, in the order given.
    pairs: list[tuple[str, object]] = []
    for spec in specs:
        # The field name and its comma-separated values.
        name, _, values = spec.partition("=")
        if not name or not values:
            raise SystemExit(f"--set expects NAME=V1,V2,... (got {spec!r})")
        for raw in values.split(","):
            # Numbers, booleans, tuples and lists parse as Python literals; anything else stays a string.
            try:
                value = ast.literal_eval(raw)
            except (ValueError, SyntaxError):
                value = raw
            pairs.append((name.strip(), value))
    return pairs


def parse_config_overrides(specs: list[str], base: SimulationConfig) -> dict:
    """Turn `["reward.approach=0.5", "neural.hidden_layers=(16,)"]` into a dotted-override dictionary.

    Unlike `--set`, the whole value is one literal (so tuples work), and the dotted path must exist on the config.
    """
    # The config's dictionary form, to check that each dotted path names a real setting.
    tree = base.to_dict()
    # `to_dict` leaves the all-off extension block out; put it back so "extensions.*" names are found.
    tree.setdefault("extensions", base.extensions.to_dict())
    overrides: dict = {}
    for spec in specs:
        name, _, raw = spec.partition("=")
        if not name or not raw:
            raise SystemExit(f"--config expects DOTTED=VALUE (got {spec!r})")
        # Walk the path.
        node = tree
        for part in name.split("."):
            if not isinstance(node, dict) or part not in node:
                raise SystemExit(f"--config {name}: no simulation setting called {name!r}")
            node = node[part]
        # One literal per flag; anything that is not a literal stays a string (enum values are strings).
        try:
            value = ast.literal_eval(raw)
        except (ValueError, SyntaxError):
            value = raw
        overrides[name.strip()] = value
    return overrides


def parse_lesson_bars(specs: list[str]) -> dict[str, float]:
    """Turn `["beat 1=0.6"]` into `{"beat 1": 0.6}`: a plain-rate bar per named lesson (the name may hold spaces)."""
    # One rate per lesson name.
    bars: dict[str, float] = {}
    # Every flag given.
    for spec in specs:
        # The name is everything before the last "=", the rate everything after.
        name, _, raw = spec.rpartition("=")
        # The rate as a number; anything that is not one becomes -1, which the range check below refuses.
        try:
            # A float.
            rate = float(raw)
        # Not a number.
        except ValueError:
            # Out of range on purpose.
            rate = -1.0
        # A name is needed, and the rate must lie between 0 and 1.
        if not name.strip() or not 0.0 <= rate <= 1.0:
            # Stop with the usage.
            raise SystemExit(f"--lesson-bar expects NAME=RATE with a rate from 0 to 1 (got {spec!r})")
        # Keep it.
        bars[name.strip()] = rate
    # Done.
    return bars


def apply_side_config(variants: list[Variant], everyone: dict, cold: dict, warm: dict) -> list[Variant]:
    """Merge simulation overrides into each variant: `everyone` first, then the side's own (imitation gets only `everyone`)."""
    for variant in variants:
        merged = dict(variant.config_overrides or {})
        merged.update(everyone)
        if variant.method != "imitation":
            merged.update(warm if variant.warm_from else cold)
        variant.config_overrides = merged
    return variants


def check_known(specs: list[str], methods: list[str]) -> None:
    """Stop with an error when a setting name matches no chosen method, instead of silently doing nothing."""
    for name, _ in parse_settings(specs):
        # An optional "method." prefix narrows the candidates.
        method, _, field = name.rpartition(".")
        # A prefixed method must be one of the methods being run, or the setting would apply to nothing.
        if method and method not in methods:
            raise SystemExit(f"{name}: {method!r} is not one of the methods being run ({', '.join(methods)})")
        candidates = [method] if method else methods
        if not any(m in METHODS and hasattr(METHODS[m][1](), field) for m in candidates):
            raise SystemExit(f"{name}: none of {', '.join(candidates)} has a setting called {field!r}")


def apply_side_settings(variants: list[Variant], cold_specs: list[str], warm_specs: list[str]) -> list[Variant]:
    """Apply `--cold-set` to variants without a warm start and `--warm-set` to those with one (imitation untouched).

    The sensitivity sweep showed cold starts want different settings (more episodes per update, a smaller entropy
    bonus) from warm starts, so a cold-against-warm comparison must be allowed to give each side its own.
    """
    for variant in variants:
        # Imitation has no warm or cold side.
        if variant.method == "imitation":
            continue
        specs = warm_specs if variant.warm_from else cold_specs
        for name, value in parse_settings(specs):
            # "reinforce.learning_rate" applies to REINFORCE variants only; "learning_rate" to every method that has it.
            method, _, field = name.rpartition(".")
            if method and method != variant.method:
                continue
            if variant.settings is None:
                variant.settings = METHODS[variant.method][1]()
            if hasattr(variant.settings, field):
                setattr(variant.settings, field, value)
    return variants


def free_gigabytes(path: str) -> float:
    """Free space on the disk holding `path`, in gigabytes (the folder is created first so it can be measured)."""
    # The results folder may not exist yet on a first run.
    Path(path).mkdir(parents=True, exist_ok=True)
    # Bytes free, as gigabytes.
    return shutil.disk_usage(path).free / 1e9


def differences(recorded, current, path: str = "") -> list[str]:
    """The dotted paths at which two JSON-shaped values differ (dictionaries by key, lists by index)."""
    # Two dictionaries: every key of either, recursed into.
    if isinstance(recorded, dict) and isinstance(current, dict):
        return [
            where
            for key in sorted(set(recorded) | set(current))
            for where in differences(recorded.get(key), current.get(key), f"{path}.{key}" if path else str(key))
        ]
    # Two lists of the same length: element by element; different lengths are one difference at the list itself.
    if isinstance(recorded, list) and isinstance(current, list) and len(recorded) == len(current):
        return [
            where
            for i, (a, b) in enumerate(zip(recorded, current, strict=True))
            for where in differences(a, b, f"{path}[{i}]")
        ]
    # Two leaves (or a shape mismatch): equal or not.
    return [] if recorded == current else [path]


def resume_differences(
    folder: str | Path, config: SimulationConfig, comparison: ComparisonConfig, variants: list[Variant]
) -> list[str]:
    """Where the current command's settings differ from the ones recorded in a run folder's config.json.

    Both sides pass through JSON first (`default=str`, as the run wrote them), so a tuple and the list it was saved as
    compare equal. An empty list means the resume is safe: the run would be rebuilt exactly as it was launched.
    """
    # The recorded settings.
    recorded = json.loads((Path(folder) / "config.json").read_text())
    # The current ones, in the same shape, through the same JSON round trip.
    from dataclasses import asdict

    current = json.loads(
        json.dumps(
            {
                "base_config": config.to_dict(),
                "comparison": asdict(comparison),
                "variants": [
                    {**asdict(v), "settings": asdict(v.settings) if v.settings is not None else None} for v in variants
                ],
            },
            default=str,
        )
    )
    # A folder from before the cap existed ran without one.
    recorded.get("comparison", {}).setdefault("max_interactions", None)
    # Only the three recorded blocks the command controls; the rest of config.json is the run's own record.
    return differences({key: recorded.get(key) for key in current}, current)


def build_parser() -> argparse.ArgumentParser:
    """The runner's flags (a function of its own so a test can parse a command line the way `main` does)."""
    parser = argparse.ArgumentParser(description="Compare training methods")
    parser.add_argument(
        "--methods", default="imitation,genetic,neat,reinforce,ppo", help="comma-separated method names"
    )
    parser.add_argument("--iterations", type=int, default=20, help="iterations per variant")
    parser.add_argument("--time-budget", type=float, default=None, help="seconds per variant (optional)")
    parser.add_argument("--games", type=int, default=75, help="tournament games per champion")
    parser.add_argument(
        "--until-win",
        type=float,
        default=0.5,
        help="stop a variant once it wins this share of validation games over --window iterations (negative: never)",
    )
    parser.add_argument("--window", type=int, default=5, help="iterations averaged for the win criterion")
    parser.add_argument(
        "--alpha",
        type=float,
        default=0.01,
        help="significance level of every win bar: the wins must be a count luck reaches with at most this probability (0: the bars as written)",
    )
    parser.add_argument(
        "--confirmation-games",
        type=int,
        default=60,
        help="fresh games a passed window must also win significantly before a promotion or the criterion stands (0: the window alone)",
    )
    # The effect-size margin (since 0.11.0): the win criterion and the top win lesson test against chance plus it.
    parser.add_argument(
        # The flag.
        "--margin",
        # A rate.
        type=float,
        # 0.03 above chance since 0.11.1 (the user's decision of 2026-11-05); 0 is the rule to 0.10.3.
        default=0.03,
        # What it does.
        help="effect-size margin of the win criterion and of the top win lesson: the wins are tested against chance "
        "plus this rather than chance (0: chance alone, the rule to 0.10.3)",
    )
    # The win rate the run means to detect, for the power calculation in the report and the start-up warning.
    parser.add_argument(
        # The flag.
        "--target-rate",
        # A rate.
        type=float,
        # None: no power calculation.
        default=None,
        # What it does.
        help="the win rate the run means to detect: the report states the batch size it needs at --alpha and "
        "--margin, and the run warns at start-up when --confirmation-games is below it",
    )
    # Alpha spending is on by default; this flag turns it off.
    parser.add_argument(
        # The flag.
        "--no-spend-alpha",
        # Stored as `spend_alpha`, the config's own name.
        dest="spend_alpha",
        # Giving the flag sets it False.
        action="store_false",
        # What it does.
        help="judge every confirmation attempt at --alpha (the rule to 0.10.3) instead of spending alpha across the "
        "attempts on one lesson (the k-th at alpha / (k (k + 1)))",
    )
    # A plain-rate bar for one lesson, repeatable.
    parser.add_argument(
        # The flag.
        "--lesson-bar",
        # Collected into a list.
        action="append",
        # None by default.
        default=[],
        # Shown in the usage.
        metavar="NAME=RATE",
        # What it does.
        help='judge one lesson on a plain rate with no significance test, e.g. --lesson-bar "beat 1=0.6"; the name '
        "must be a lesson of the chosen curriculum; repeatable",
    )
    parser.add_argument(
        "--extend-iterations",
        type=int,
        default=0,
        help="after every variant has had --iterations, keep training those short of the criterion for up to this many more",
    )
    parser.add_argument(
        "--extend-hours", type=float, default=None, help="wall-clock cap per variant for that extension"
    )
    parser.add_argument(
        "--lesson-patience",
        type=int,
        default=0,
        help="with a curriculum, promote anyway after this many iterations in one lesson and record it as failed "
        "(0: never; the learner must earn every promotion)",
    )
    parser.add_argument(
        "--lesson-window",
        type=int,
        default=5,
        help="with a curriculum, judge every lesson on a rolling window of this many iterations (default 5, what the "
        "lessons build today)",
    )
    parser.add_argument(
        "--hunt-learners",
        type=int,
        default=None,
        help="learner copies on the hunting lessons of lessons_combat / lessons_full (default: the method's "
        "learners_per_game, 1)",
    )
    parser.add_argument(
        "--min-free-gb",
        type=float,
        default=30.0,
        help="refuse to start with less than this many gigabytes free on the results disk (0: no check); a run "
        "saves hundreds of megabytes and a full disk killed experiment 4's evolution block",
    )
    parser.add_argument(
        "--stall-windows",
        type=int,
        default=2,
        help="stop a variant that sits on the final lesson for this many patience windows without the win "
        "criterion (0: never; it runs to its cap)",
    )
    parser.add_argument(
        # The scientific cap of experiment 6G.
        "--max-interactions",
        type=int,
        default=None,
        metavar="N",
        help="stop a variant at the first iteration boundary where its summed learner decisions in training games "
        "reach N (default: no cap; reinforce and ppo only)",
    )
    parser.add_argument(
        "--population-learners",
        type=int,
        default=6,
        help="learner copies per game in the second, population tournament (0: skip it; the main tournament "
        "always plays one copy, the solo benchmark)",
    )
    parser.add_argument(
        "--save-replays-every",
        type=int,
        default=0,
        help="save a replay of every Nth iteration's training game per variant (0 = never)",
    )
    parser.add_argument(
        "--pairs",
        action="store_true",
        help="train a cold and a warm-started variant of every reward or evolution method (requires imitation in --methods)",
    )
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument(
        "--curriculum",
        nargs="?",
        const="opponents",
        default=None,
        choices=["opponents", "lessons", "lessons_masked", "lessons_combat", "lessons_full", "lessons_fine"],
        help="train the reward methods with a curriculum: 'opponents' (1, 3, 7, 11, 23; the default when the flag "
        "is given bare), 'lessons' (survive, survive the rules, beat 1 to 23, generalise) or 'lessons_masked' (the "
        "same, with each lesson hiding the inputs it does not teach and forbidding the actions it does not need), "
        "'lessons_combat' (two hunting lessons against a passive and an aggressive opponent, passed on kills, before "
        "beat 1), 'lessons_full' (masked and combat) or 'lessons_fine' (lessons_full with survive split into hydrate "
        "and feed)",
    )
    parser.add_argument(
        "--warm",
        action="store_true",
        help="warm-start the neural methods from the imitation champion (requires imitation in --methods)",
    )
    parser.add_argument("--sizes", default=None, help="hidden-layer variants to compare, e.g. 16,64x32,128x64")
    parser.add_argument(
        "--initializers", default=None, help="initializer variants to compare, e.g. xavier_uniform,he_uniform,zeros"
    )
    parser.add_argument(
        "--set",
        action="append",
        default=[],
        metavar="NAME=V1,V2,...",
        help="sweep one trainer setting: one variant per value for every method whose settings have that field "
        "(imitation keeps a single plain variant so the others can warm-start from it); repeatable",
    )
    parser.add_argument(
        "--cold-set",
        action="append",
        default=[],
        metavar="[METHOD.]NAME=VALUE",
        help="set one trainer setting on every cold-started variant (no warm start; imitation excluded), optionally "
        "for one method only, e.g. --cold-set episodes_per_epoch=16 --cold-set reinforce.learning_rate=3e-3; repeatable",
    )
    parser.add_argument(
        "--warm-set",
        action="append",
        default=[],
        metavar="[METHOD.]NAME=VALUE",
        help="the same for every warm-started variant; repeatable",
    )
    parser.add_argument(
        "--config",
        action="append",
        default=[],
        metavar="DOTTED=VALUE",
        help="override one simulation setting on every variant, e.g. --config reward.approach=0.5 or "
        "--config neural.hidden_layers=(16,); the whole value is one Python literal; repeatable",
    )
    parser.add_argument(
        "--cold-config",
        action="append",
        default=[],
        metavar="DOTTED=VALUE",
        help="the same, on cold-started variants only (imitation excluded); repeatable",
    )
    parser.add_argument(
        "--warm-config",
        action="append",
        default=[],
        metavar="DOTTED=VALUE",
        help="the same, on warm-started variants only; repeatable",
    )
    parser.add_argument("--size", type=int, default=120, help="arena size")
    parser.add_argument("--days", type=int, default=SimulationConfig.max_days)
    parser.add_argument("--name", default="comparison")
    parser.add_argument("--results", default="results")
    # Continue a killed run (since 0.12.1): the same flags plus the folder.
    parser.add_argument(
        "--resume",
        default=None,
        metavar="RUN_FOLDER",
        help="continue the killed run in this folder with the same flags: variants whose runs/ folder is complete are "
        "loaded, not retrained; the rest train; then the tournament and the report cover every variant. Refused when "
        "any other flag differs from the run's config.json; a complete folder is left alone",
    )
    # Checkpoint and suspend (TD-080), all off by default; none of them is recorded in config.json.
    parser.add_argument(
        "--checkpoint-every",
        type=int,
        default=0,
        metavar="N",
        help="write a resumable checkpoint of each PPO or REINFORCE variant every N iterations (0: only when a "
        "suspend is requested); a later --resume continues from it with byte-identical results",
    )
    parser.add_argument(
        "--suspend-file",
        default=None,
        metavar="PATH",
        help="when this file exists at an iteration boundary, write a checkpoint and exit with code 75; the "
        "orchestrator creates it under a critical thermal state (budget.thermal_critical_action: suspend)",
    )
    parser.add_argument(
        "--checkpoint-allow-code-change",
        action="store_true",
        help="resume a checkpoint written by different code (the result is then a new experiment)",
    )
    parser.add_argument(
        "--resume-from",
        choices=("latest", "previous"),
        default="latest",
        help="previous: with --resume, recover a variant whose latest checkpoint is damaged or missing from the one "
        "before it, and record that in recovery.jsonl (never done unasked)",
    )
    # A start-up check, off by default and not recorded in config.json (the numerics it reads already are).
    parser.add_argument(
        # The flag: an expected count; absent means no check.
        "--require-blas-threads",
        type=int,
        default=None,
        metavar="N",
        help="refuse to start unless every loaded BLAS library reports N effective threads (needs threadpoolctl)",
    )
    # Done.
    return parser


def comparison_config(args: argparse.Namespace) -> ComparisonConfig:
    """The comparison's settings from the parsed flags (the part of `main` a test can check flag by flag)."""
    # Every flag that reaches the comparison, in the config's own field names.
    return ComparisonConfig(
        name=args.name,
        iterations=args.iterations,
        time_budget=args.time_budget,
        # A negative --until-win means no criterion.
        until_win_rate=None if args.until_win < 0 else args.until_win,
        win_window=args.window,
        # --alpha 0 means the bars as written.
        alpha=None if args.alpha <= 0 else args.alpha,
        confirmation_games=args.confirmation_games,
        # The 0.11.0 rules: the margin, the target rate, alpha spending and the per-lesson overrides.
        margin=args.margin,
        target_rate=args.target_rate,
        spend_alpha=args.spend_alpha,
        lesson_bars=parse_lesson_bars(args.lesson_bar),
        extended_iterations=args.extend_iterations,
        # Hours to seconds.
        extended_time_budget=None if args.extend_hours is None else args.extend_hours * 3600,
        lesson_patience=args.lesson_patience,
        lesson_window=args.lesson_window,
        hunt_learners=args.hunt_learners,
        stall_windows=args.stall_windows,
        # None (the default) is no cap.
        max_interactions=args.max_interactions,
        save_replays_every=args.save_replays_every,
        population_tournament_learners=args.population_learners,
        tournament_games=args.games,
        workers=args.workers,
        seed=args.seed,
        results_dir=args.results,
    )


def main() -> None:
    """Parse arguments, compare, save."""
    # A fatal signal (a crash in a worker, an out-of-memory kill) then prints every thread's traceback instead of
    # dying silently: experiment 4's evolution block died with a one-line log and no record of why.
    faulthandler.enable()
    # The flags.
    args = build_parser().parse_args()
    # Base config.
    config = SimulationConfig(width=args.size, height=args.size, max_days=args.days)
    # Variants: methods, crossed with sizes or initializers when asked.
    methods = [m.strip() for m in args.methods.split(",") if m.strip()]
    variants = []
    # A --set field no method's settings have would otherwise create no variants and fail silently.
    check_known(args.set, methods)
    check_known(args.cold_set, [m for m in methods if m != "imitation"])
    check_known(args.warm_set, [m for m in methods if m != "imitation"])
    # Imitation variants must come first so the others can warm-start from them.
    ordered = sorted(methods, key=lambda m: m != "imitation")
    for method in ordered:
        curriculum = args.curriculum if method in ("reinforce", "ppo", "genetic", "neat") else False
        curriculum = curriculum or False
        # A warm start comes from the imitation variant with the same size or initializer suffix.
        can_warm = args.warm and method not in ("imitation", "neat") and "imitation" in methods
        if args.set:
            # One variant per (setting, value) for the methods whose settings dataclass has that field.
            if method == "imitation":
                variants.append(Variant(method, method, curriculum=curriculum))
            for name, value in parse_settings(args.set):
                settings = METHODS[method][1]()
                if not hasattr(settings, name):
                    continue
                setattr(settings, name, value)
                variants.append(
                    Variant(
                        f"{method}_{name}_{value}",
                        method,
                        settings,
                        curriculum=curriculum,
                        warm_from="imitation" if can_warm else None,
                    )
                )
        elif args.sizes:
            for size in args.sizes.split(","):
                variants.append(
                    Variant(
                        f"{method}_{size}",
                        method,
                        config_overrides={"neural.hidden_layers": parse_layers(size)},
                        curriculum=curriculum,
                        warm_from=f"imitation_{size}" if can_warm else None,
                    )
                )
        elif args.initializers:
            for init in args.initializers.split(","):
                variants.append(
                    Variant(
                        f"{method}_{init}",
                        method,
                        config_overrides={"neural.initializer": init},
                        curriculum=curriculum,
                        warm_from=f"imitation_{init}" if can_warm else None,
                    )
                )
        elif args.pairs and method not in ("imitation", "neat") and "imitation" in methods:
            variants.append(Variant(f"{method}_cold", method, curriculum=curriculum))
            variants.append(Variant(f"{method}_warm", method, curriculum=curriculum, warm_from="imitation"))
        else:
            variants.append(Variant(method, method, curriculum=curriculum, warm_from="imitation" if can_warm else None))
    # Each side of a cold-against-warm comparison may need its own settings.
    apply_side_settings(variants, args.cold_set, args.warm_set)
    # And its own simulation overrides (reward shaping, network shape, rules).
    apply_side_config(
        variants,
        parse_config_overrides(args.config, config),
        parse_config_overrides(args.cold_config, config),
        parse_config_overrides(args.warm_config, config),
    )
    # The opt-in thread check, before any training is spent: the thread count changes the results.
    if args.require_blas_threads is not None:
        # Imported here because the module-level imports wait on the sys.path line.
        from hunger_games.training.checkpoint import numerics, thread_refusal

        # The same record config.json will carry.
        refusal = thread_refusal(args.require_blas_threads, numerics())
        # A reason means this environment is not the declared one.
        if refusal is not None:
            # Exit with the reason, which the orchestrator reads from the log.
            raise SystemExit(refusal)
    # The disk check, before any training is spent.
    if args.min_free_gb > 0:
        free = free_gigabytes(args.results)
        if free < args.min_free_gb:
            raise SystemExit(
                f"only {free:.1f} GB free on the disk holding {args.results!r}; this run needs {args.min_free_gb:g} GB "
                "(pass --min-free-gb 0 to run anyway)"
            )
    # A resume must rebuild the run exactly as it was launched: refuse when any setting differs, naming them.
    if args.resume is not None:
        differing = resume_differences(args.resume, config, comparison_config(args), variants)
        if differing:
            raise SystemExit(
                f"resume refused: --resume {args.resume}: the current flags differ from the run's config.json at "
                f"{', '.join(differing)}; pass the same flags the run was launched with"
            )
        # A finished run has nothing left to do.
        if is_complete(args.resume):
            print(f"{args.resume} is complete: nothing to do")
            return
    # Run.
    comparison = MethodComparison(config, comparison_config(args), variants)
    # Every progress line opens with the local wall-clock time, so a cell log says when a slowdown or a stall began;
    # flush=True pushes each line to the log at once, because the orchestrator's progress watchdog reads the log's
    # modification time as the heartbeat and a block-buffered runner (one started without python -u) would look silent.
    # Imported here, with its use, because the module-level imports above wait on the sys.path line.
    from hunger_games.training.checkpoint import (
        EXIT_FOLDER_LOCKED,
        EXIT_SUSPENDED,
        RESUME_REFUSED,
        CheckpointError,
        SuspendRequestedError,
    )

    comparison.checkpoint_every = args.checkpoint_every
    comparison.suspend_file = Path(args.suspend_file) if args.suspend_file else None
    comparison.allow_code_change = args.checkpoint_allow_code_change
    comparison.resume_previous = args.resume_from == "previous"
    try:
        folder = comparison.run(
            on_progress=lambda name, what: print(f"{time.strftime('%H:%M:%S')} {name}: {what}", flush=True),
            resume_from=args.resume,
        )
    except SuspendRequestedError as suspended:
        # A checkpoint was written because a suspend was requested: say so and exit with the "try again later" code,
        # which the orchestrator records as a thermal suspension (not a failure).
        print(f"suspended: {suspended}; continue with --resume {comparison.run_dir}", flush=True)
        raise SystemExit(EXIT_SUSPENDED) from None
    except RunFolderLockedError as error:
        print(error, flush=True)
        raise SystemExit(EXIT_FOLDER_LOCKED) from None
    except CheckpointError as error:
        # A checkpoint that cannot be used stops the run; it is never replaced by a fresh start.
        raise SystemExit(f"{RESUME_REFUSED}: {error}") from None
    print(comparison.table().to_string(index=False))
    print(f"saved to {folder}")


# Needed for multiprocessing on macOS.
if __name__ == "__main__":
    main()
