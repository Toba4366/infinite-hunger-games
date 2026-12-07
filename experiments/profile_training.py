"""profile_training.py - the benchmark instrument: how long one PPO iteration takes, and where the time goes.

Every speed claim in the project is judged with this script. It builds a PPO trainer on the default arena, runs a
few iterations per cell of (games per epoch x worker processes), and records per iteration the seconds spent
collecting games (rollout), validating, updating, and in total; the games and environment steps per second; the
parent's peak memory; and how many CPUs were actually busy. The first iteration of every repeat is reported as
"cold" (pools spawn, caches fill), the rest as "warm". With --breakdown it also runs one in-process iteration under
cProfile and splits the simulation's time into arena construction, perception, opponent decisions, learner
inference, the update and the rest.

    python experiments/profile_training.py --out results/profile            # the default grid, 3 reps
    python experiments/profile_training.py --quick --out /tmp/p             # one small cell, for the test
    python experiments/profile_training.py --games 32 --workers 4 --breakdown --out results/profile_32x4

Methodology (see docs/experiments/profile_training.md): run it alone on the machine, repeat, and read the medians
with their min-max spread rather than any single number. The script imports only what exists on the baseline code
too, so the same command measures both trees of a release.
"""

# Command-line flags.
import argparse

# The in-process profiler and its tables.
import cProfile

# CPU clocks and the core count.
import os

# The machine and interpreter versions.
import platform

# Reading the profiler's table.
import pstats

# Peak memory of this process.
import resource

# The repo root on the path, and the platform name.
import sys

# Wall-clock timing.
import time

# A fresh pool, for timing a spawn when the training code has no pool helper of its own.
from concurrent.futures import ProcessPoolExecutor

# Folder paths.
from pathlib import Path

# numpy's version goes in every row; pandas writes the tables.
import numpy as np
import pandas as pd

# Make the package importable when run from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# The game and its settings.
from hunger_games.config import SimulationConfig  # noqa: E402
from hunger_games.game import Game  # noqa: E402

# The training modules, as modules, so their job function can be swapped and a pool helper detected.
from hunger_games.training import common, reinforce  # noqa: E402
from hunger_games.training.ppo import PPOConfig, PPOTrainer  # noqa: E402

# Environment steps counted in this process: one per living tribute per tick. A list so the wrapper can mutate it.
_ENV_STEPS = [0]
# The real `Game.step`, kept for the wrapper to call.
_ORIGINAL_STEP = Game.step


def _counting_step(self: Game) -> None:
    """`Game.step` plus a count of the tributes about to act: the per-tick alive count the steps/second needs."""
    # `run` only steps a game that is not over, but count the same way whoever calls.
    if not self.is_over:
        _ENV_STEPS[0] += len(self.alive_players)
    # The real tick.
    _ORIGINAL_STEP(self)


# Installed at import, so the worker processes (which re-import this file under spawn) count their games too.
Game.step = _counting_step


def _counting_job(args: tuple) -> dict:
    """Play one episode like `reinforce._run_episode_job`, and add the environment steps it took to the result."""
    # Fresh count for this game.
    _ENV_STEPS[0] = 0
    # The real episode.
    result = reinforce.play_rl_episode(*args)
    # The count rides back to the parent with the experience.
    result["env_steps"] = _ENV_STEPS[0]
    return result


def _noop_job(_args) -> None:
    """A job that does nothing, so a pool's start-up can be timed on its own."""
    # Nothing.
    return None


def pool_startup_seconds(workers: int) -> tuple[float, str]:
    """Seconds to bring `workers` processes up and run one no-op each, and which pool did it.

    With lane A's `run_jobs` helper in the tree its first call is timed (that is the pool the trainer uses);
    otherwise a fresh `ProcessPoolExecutor` is spawned and joined, which is what every `_collect` call pays here.
    """
    # One worker never starts a pool.
    if workers <= 1:
        return 0.0, "none"
    # The helper, when the training code has one.
    start = time.perf_counter()
    if hasattr(common, "run_jobs"):
        # The trainers' own helper (training/common.py, since 0.12.0): run_jobs(function, jobs, workers); a tree
        # without it (the baseline this instrument is also run on) falls through to the executor timing below.
        try:
            common.run_jobs(_noop_job, [() for _ in range(workers)], workers)
            return time.perf_counter() - start, "run_jobs"
        except TypeError:
            start = time.perf_counter()
    # A fresh pool: spawn, one no-op per worker, shut down.
    with ProcessPoolExecutor(max_workers=workers) as pool:
        list(pool.map(_noop_job, range(workers)))
    return time.perf_counter() - start, "executor"


def instrument(trainer: PPOTrainer) -> dict:
    """Wrap the trainer's collect and update so each phase's seconds and the environment steps are accumulated."""
    # The running totals the wrappers fill; `step_epoch` calls collect twice (rollout, then greedy validation).
    phases = {"rollout_s": 0.0, "validation_s": 0.0, "update_s": 0.0, "env_steps": 0, "counted": True}
    # The real methods.
    collect, update = trainer._collect, trainer._update

    def timed_collect(seeds, greedy, *args, **kwargs):
        """`_collect`, timed into the rollout or validation bucket by its `greedy` flag."""
        # Play.
        start = time.perf_counter()
        results = collect(seeds, greedy, *args, **kwargs)
        # Validation is the greedy call.
        phases["validation_s" if greedy else "rollout_s"] += time.perf_counter() - start
        # Steps: the exact per-tick count when the counting job ran, else ticks x players as a stated estimate.
        for result in results:
            if "env_steps" in result:
                phases["env_steps"] += result["env_steps"]
            else:
                phases["counted"] = False
                phases["env_steps"] += trainer.config.ticks_per_game * trainer.config.num_players
        return results

    def timed_update(episodes):
        """`_update`, timed."""
        # Step.
        start = time.perf_counter()
        out = update(episodes)
        phases["update_s"] += time.perf_counter() - start
        return out

    # Install.
    trainer._collect = timed_collect
    trainer._update = timed_update
    return phases


def peak_rss_mb() -> float:
    """The parent's peak resident memory in MB (macOS reports bytes, Linux kilobytes)."""
    # The raw figure.
    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # Scaled by platform.
    return raw / (1024**2 if sys.platform == "darwin" else 1024)


def profile_cell(games: int, workers: int, iterations: int, validation_games: int, seed: int, rep: int) -> list[dict]:
    """Run `iterations` PPO iterations at one cell and return one row per iteration."""
    # The trainer on the default arena; only the batch, the pool and the validation count vary.
    config = SimulationConfig(seed=seed)
    rl = PPOConfig(episodes_per_epoch=games, workers=workers, validation_games=validation_games, seed=seed)
    trainer = PPOTrainer(config, rl)
    # The timing wrappers.
    phases = instrument(trainer)
    # The pool's own start-up, measured once before the cold iteration.
    pool_init, pool_timer = pool_startup_seconds(workers)
    # The rows.
    rows = []
    for iteration in range(iterations):
        # Reset the phase totals.
        phases.update(rollout_s=0.0, validation_s=0.0, update_s=0.0, env_steps=0, counted=True)
        # CPU clocks of the parent and its finished children, and the wall clock, before.
        before = os.times()
        start = time.perf_counter()
        # One iteration: rollout, update, validation, record.
        trainer.step_epoch()
        # After.
        total = time.perf_counter() - start
        after = os.times()
        # Busy CPU time (user and system, parent and reaped children) over the iteration.
        busy = sum(after[:4]) - sum(before[:4])
        # The row.
        rows.append(
            {
                # The cell.
                "games": games,
                "workers": workers,
                "rep": rep,
                "iteration": iteration,
                "phase": "cold" if iteration == 0 else "warm",
                # The pool's start-up, charged to the cold iteration.
                "pool_init_s": pool_init if iteration == 0 else 0.0,
                "pool_timer": pool_timer,
                # The phases and the whole.
                "rollout_s": phases["rollout_s"],
                "validation_s": phases["validation_s"],
                "update_s": phases["update_s"],
                "total_s": total,
                # Throughput: training plus validation games, and tribute-ticks.
                "games_per_s": (games + validation_games) / total,
                "env_steps": phases["env_steps"],
                "env_steps_per_s": phases["env_steps"] / total,
                "steps_method": "ticks x alive tributes" if phases["counted"] else "ticks x players (estimate)",
                # Resources: memory, and cores busy (1.0 is one core fully used).
                "peak_rss_mb": peak_rss_mb(),
                "cpu_util": busy / max(1e-9, after[4] - before[4]),
                # The machine.
                "machine": platform.machine(),
                "cpus": os.cpu_count(),
                "python": platform.python_version(),
                "numpy": np.__version__,
            }
        )
    return rows


# Where the simulation's time is charged in the breakdown: category -> (source file, function name).
CATEGORIES = {
    "arena construction": ("arena.py", "__init__"),
    "perception": ("player.py", "perceive"),
    "opponent decisions": ("voting.py", "decide"),
    "learner inference": ("neural.py", "decide"),
    "update": ("ppo.py", "_update"),
}


def cumulative_seconds(stats: pstats.Stats, filename: str, function: str) -> float:
    """The cumulative seconds cProfile charged to `function` in `filename` (0 when it never ran)."""
    # Keys are (file, line, name); the cumulative time is the fourth value.
    return sum(
        values[3]
        for (file, _line, name), values in stats.stats.items()
        if os.path.basename(file) == filename and name == function
    )


def breakdown(games: int, validation_games: int, seed: int) -> dict:
    """One in-process iteration (workers=1) under cProfile, split into the categories above, in seconds."""
    # A fresh trainer, in this process so the profiler sees the games.
    trainer = PPOTrainer(
        SimulationConfig(seed=seed),
        PPOConfig(episodes_per_epoch=games, workers=1, validation_games=validation_games, seed=seed),
    )
    # Profile one iteration.
    profiler = cProfile.Profile()
    profiler.enable()
    trainer.step_epoch()
    profiler.disable()
    # Its table.
    stats = pstats.Stats(profiler)
    # The named categories.
    seconds = {name: cumulative_seconds(stats, *where) for name, where in CATEGORIES.items()}
    # The simulation's ticks, less the parts named above that happen inside a tick.
    step = cumulative_seconds(stats, "game.py", "step")
    inside = ("perception", "opponent decisions", "learner inference")
    seconds["other simulation"] = step - sum(seconds[k] for k in inside)
    # Everything the iteration did, so the categories can be read as shares.
    seconds["iteration total"] = stats.total_tt
    return seconds


def summarise(frame: pd.DataFrame) -> pd.DataFrame:
    """Per cell: the count, and the median with min-max of the figures a reader compares."""
    # The columns a reader compares across cells.
    columns = ["total_s", "rollout_s", "validation_s", "update_s", "games_per_s", "env_steps_per_s", "cpu_util"]
    # Median and spread per cell.
    grouped = frame.groupby(["games", "workers"])
    table = grouped.size().rename("n").to_frame()
    for column in columns:
        # The median, then the range as text.
        table[column] = grouped[column].median()
        table[column + "_range"] = grouped[column].agg(lambda s: f"{s.min():.3g}-{s.max():.3g}")
    # Memory is a peak, so its maximum is the figure.
    table["peak_rss_mb"] = grouped["peak_rss_mb"].max()
    return table.reset_index()


def markdown_table(table: pd.DataFrame) -> str:
    """A DataFrame as a Markdown table, three significant figures."""
    # Header and rule.
    lines = ["| " + " | ".join(table.columns) + " |", "|" + " --- |" * len(table.columns)]
    # One line per row.
    for _, row in table.iterrows():
        lines.append("| " + " | ".join(f"{v:.3g}" if isinstance(v, float) else str(v) for v in row) + " |")
    return "\n".join(lines)


def write_report(frame: pd.DataFrame, breakdowns: dict[int, dict], out: Path, args: argparse.Namespace) -> str:
    """Write profile.csv and profile.md into `out`, and return the one-line summary."""
    # The folder and the raw rows.
    out.mkdir(parents=True, exist_ok=True)
    frame.to_csv(out / "profile.csv", index=False)
    # The machine, from the first row; the warm and cold halves.
    first = frame.iloc[0]
    warm = frame[frame["phase"] == "warm"]
    cold = frame[frame["phase"] == "cold"]
    # The pool start-up per cell, from the cold rows that carry it.
    pools = cold.groupby(["games", "workers"])["pool_init_s"].median().reset_index().assign(timer=first["pool_timer"])
    # The page.
    parts = [
        "# Training profile",
        "",
        f"Machine: {first['machine']}, {first['cpus']} CPUs, Python {first['python']}, numpy {first['numpy']}. "
        f"PPO on the default arena, {args.validation_games} validation games, seed {args.seed}, "
        f"{args.reps} rep(s) x {args.iterations} iteration(s) per cell. Environment steps: {first['steps_method']}.",
        "",
        "Medians over the warm iterations (every iteration but the first of each rep), with the min-max range. "
        "`games_per_s` counts training and validation games; `cpu_util` is busy CPU time of the parent and its "
        "finished children over wall time (1.0 is one core).",
        "",
        "## Warm iterations",
        "",
        markdown_table(summarise(warm)) if len(warm) else "(no warm iterations: run with --iterations 2 or more)",
        "",
        "## Cold iterations (the first of each rep)",
        "",
        markdown_table(summarise(cold)),
        "",
        "## Pool start-up",
        "",
        markdown_table(pools),
    ]
    # The cProfile split, when asked for.
    for games, seconds in breakdowns.items():
        total = seconds["iteration total"]
        parts += ["", f"## Breakdown, {games} games, 1 worker, in-process (cProfile)", ""]
        parts += ["| category | seconds | share |", "| --- | --- | --- |"]
        parts += [f"| {k} | {v:.2f} | {v / max(total, 1e-9):.1%} |" for k, v in seconds.items()]
    # Write.
    (out / "profile.md").write_text("\n".join(parts) + "\n")
    # One line: the biggest cell's warm medians, or the cold ones when there was only one iteration.
    source = warm if len(warm) else cold
    cell = source[source["games"] == source["games"].max()]
    cell = cell[cell["workers"] == cell["workers"].max()]
    return (
        f"profile: {int(cell['games'].iloc[0])} games x {int(cell['workers'].iloc[0])} workers, "
        f"{'warm' if len(warm) else 'cold'} median {cell['total_s'].median():.1f} s/iteration, "
        f"{cell['games_per_s'].median():.2f} games/s, {cell['env_steps_per_s'].median():.0f} env steps/s, "
        f"cpu {cell['cpu_util'].median():.2f}, peak RSS {frame['peak_rss_mb'].max():.0f} MB -> {out}"
    )


def main() -> None:
    """Parse the flags, run every cell, write the report, print the summary line."""
    # The flags.
    parser = argparse.ArgumentParser(description="Profile PPO training iterations")
    # The grid.
    parser.add_argument("--games", type=int, nargs="+", default=[16, 32, 64, 128], help="games per epoch, per cell")
    parser.add_argument("--workers", type=int, nargs="+", default=[1, 2, 4, 6], help="worker processes, per cell")
    # How often.
    parser.add_argument("--reps", type=int, default=3, help="repeats of every cell, each with a fresh trainer")
    parser.add_argument("--iterations", type=int, default=3, help="iterations per rep; the first is cold")
    # The trainer.
    parser.add_argument("--validation-games", type=int, default=6, help="greedy validation games per iteration")
    parser.add_argument("--seed", type=int, default=16)
    # Output and extras.
    parser.add_argument("--out", required=True, help="folder for profile.csv and profile.md")
    parser.add_argument("--breakdown", action="store_true", help="add an in-process cProfile split per games value")
    parser.add_argument("--quick", action="store_true", help="16 games, 2 workers, 1 rep, 2 iterations")
    args = parser.parse_args()
    # The quick shape, for the test and a smoke run.
    if args.quick:
        args.games, args.workers, args.reps, args.iterations = [16], [2], 1, 2
    # Every cell, every rep.
    rows = []
    for games in args.games:
        for workers in args.workers:
            for rep in range(args.reps):
                # The cell's iterations, then a progress line.
                rows += profile_cell(games, workers, args.iterations, args.validation_games, args.seed, rep)
                print(f"  {games} games x {workers} workers, rep {rep}: {rows[-1]['total_s']:.1f} s last iteration")
    # The cProfile split, one per games value.
    splits = (
        {games: breakdown(games, args.validation_games, args.seed) for games in args.games} if args.breakdown else {}
    )
    # Write and say.
    print(write_report(pd.DataFrame(rows), splits, Path(args.out), args))


# Spawned workers import this file too; only the parent runs the profile.
if __name__ == "__main__":
    # Route every episode through the counting job (the pool pickles the function by name, so workers get it too).
    reinforce._run_episode_job = _counting_job
    main()
