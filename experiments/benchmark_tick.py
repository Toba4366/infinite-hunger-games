"""benchmark_tick.py - does one checkout play games more slowly than another? The 2 percent gate of simulator v2.

Simulator v2 must not slow the all-flags-off path by more than 2 percent (owner decision B-15). A laptop's speed
drifts by more than that, so the two checkouts ("trees") are measured in pairs: each round starts one process for
tree A and one for tree B, both play the same seeds, and the next round starts them in the other order. For every
seed the script divides B's seconds per tick by A's. The result is the geometric mean of those ratios and its one-sided
95 percent upper bound; the gate passes if the upper bound is below 1.02 after at least 20 rounds. Any seed whose tick
count differs between the trees is a FAIL. A tree with uncommitted changes gets no verdict unless --allow-dirty is given.

    # A/A first: the same tree twice. A ratio near 1 with an upper bound below 1.02 shows the machine is quiet enough.
    python experiments/benchmark_tick.py --out aa.json
    # Then main against this branch.
    python experiments/benchmark_tick.py --tree-a /path/to/main --tree-b /path/to/branch --out ab.json

The script itself runs from any checkout: the games are played with whatever `hunger_games` each tree holds, and only
settings that every tree has are used. Before the first game it waits `--cooldown` seconds (default 210, the project's
cooldown between benchmark runs) and then until the machine's thermal state is below "serious".
"""

# Command-line parsing.
import argparse

# The report, and what a worker process prints, are JSON.
import json

# Asking a tree for its git commit, and starting one process per tree and round.
import subprocess

# The interpreter running this script, and the import path of a worker.
import sys

# Timing games.
import time

# Paths.
from pathlib import Path

# numpy for the statistics.
import numpy as np

# The checkout this script sits in: the default for both trees.
ROOT = Path(__file__).resolve().parent.parent
# How long to wait for a serious or critical thermal state to clear, in seconds, before giving up and saying so.
THERMAL_PATIENCE_SECONDS = 600.0
# Seconds between thermal polls.
THERMAL_POLL_SECONDS = 10.0
# The least cooldown allowed when the thermal state cannot be read (the owner's policy of 2026-12-27).
CONSERVATIVE_COOLDOWN_SECONDS = 210.0
# The gate: the upper bound of the time ratio B / A must be below this.
GATE = 1.02
# Fewer paired rounds than this is a smoke run, which gets no verdict.
GATE_ROUNDS = 20


def thermal_module():
    """This checkout's thermal reader, imported late so a worker process only ever imports its own tree's package."""
    # The script is run by path, so the checkout has to be put on the import path first.
    sys.path.insert(0, str(ROOT))
    from hunger_games.research import thermal

    return thermal


def cool_down(cooldown: float, sleep=time.sleep) -> dict:
    """Wait `cooldown` seconds, then until the thermal state is below serious; report what happened."""
    thermal = thermal_module()
    # The fixed wait first.
    sleep(cooldown)
    # Then the thermal check.
    waited = 0.0
    state = thermal.read_state()
    # The owner's policy (2026-12-27): with no reading, a cooldown shorter than 210 s is topped up to 210 s.
    if state == thermal.UNAVAILABLE and cooldown < CONSERVATIVE_COOLDOWN_SECONDS:
        # Wait the rest of the conservative minimum, and count it as thermal waiting.
        sleep(CONSERVATIVE_COOLDOWN_SECONDS - cooldown)
        waited += CONSERVATIVE_COOLDOWN_SECONDS - cooldown
    while thermal.severity(state) >= thermal.severity("serious") and waited < THERMAL_PATIENCE_SECONDS:
        sleep(THERMAL_POLL_SECONDS)
        waited += THERMAL_POLL_SECONDS
        state = thermal.read_state()
    return {"cooldown_seconds": cooldown, "extra_thermal_wait_seconds": waited, "state_after": state}


def worker(tree: str, seeds: list[int], size: int, players: int, max_days: int) -> dict:
    """Run inside a child process: play one timed game per seed with the `hunger_games` package of `tree`."""
    # The tree goes first on the import path, so its package is the one imported.
    sys.path.insert(0, tree)
    import hunger_games
    from hunger_games.config import SimulationConfig
    from hunger_games.game import Game

    # Measuring the wrong code would look like a pass, so check where the package came from.
    if Path(tree).resolve() not in Path(hunger_games.__file__).resolve().parents:
        raise RuntimeError(f"imported {hunger_games.__file__}, which is not inside {tree}")
    samples = []
    for seed in seeds:
        # Only settings that exist in every checkout.
        config = SimulationConfig(width=size, height=size, num_players=players, max_days=max_days, seed=seed)
        started = time.perf_counter()
        game = Game(config, 0)
        built = time.perf_counter()
        result = game.run()
        finished = time.perf_counter()
        samples.append(
            {"seed": seed, "build_s": built - started, "run_s": finished - built, "ticks": int(result.ticks)}
        )
    # A tree from before simulator v2 has no environment module; then there is no id to record.
    try:
        from hunger_games.environment import environment_version_id

        environment = environment_version_id(SimulationConfig(width=size, height=size, num_players=players))
    except ImportError:
        environment = None
    return {"samples": samples, "environment": environment}


def run_tree(tree: str, seeds: list[int], size: int, players: int, max_days: int) -> dict:
    """Start a fresh process that plays `seeds` with the code of `tree`, and return what it measured."""
    job = json.dumps({"tree": tree, "seeds": seeds, "size": size, "players": players, "max_days": max_days})
    # This same script, in worker mode.
    done = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--worker", job], capture_output=True, text=True, check=False
    )
    if done.returncode != 0:
        raise RuntimeError(f"benchmark worker for {tree} failed:\n{done.stderr}")
    # The result is the last line, whatever the tree printed before it.
    return json.loads(done.stdout.strip().splitlines()[-1])


def git_commit(tree: str) -> str | None:
    """The commit of a tree, or None when git cannot say."""
    done = subprocess.run(["git", "rev-parse", "HEAD"], cwd=tree, capture_output=True, text=True, check=False)
    return done.stdout.strip() or None


def git_dirty(tree: str) -> bool | None:
    """Whether a tree has uncommitted changes (untracked files count), or None when git cannot say."""
    done = subprocess.run(["git", "status", "--porcelain"], cwd=tree, capture_output=True, text=True, check=False)
    return bool(done.stdout.strip()) if done.returncode == 0 else None


def paired_ratio(rounds_a: list[list[dict]], rounds_b: list[list[dict]], draws: int = 10000) -> dict:
    """Geometric mean of the per-seed ratios B / A of seconds per tick, with its one-sided 95 percent upper bound."""
    # One row per round, one log ratio per seed; logs make "twice as slow" and "twice as fast" symmetrical.
    logs = np.array(
        [
            [np.log((b["run_s"] / b["ticks"]) / (a["run_s"] / a["ticks"])) for a, b in zip(row_a, row_b, strict=True)]
            for row_a, row_b in zip(rounds_a, rounds_b, strict=True)
        ]
    )
    # Bootstrap whole rounds, because games of one round share the machine's mood. A fixed seed: same data, same bound.
    rng = np.random.default_rng(0)
    means = logs[rng.integers(len(logs), size=(draws, len(logs)))].mean(axis=(1, 2))
    return {"ratio": float(np.exp(logs.mean())), "upper95": float(np.exp(np.percentile(means, 95)))}


def main(argv: list[str] | None = None) -> int:
    """Parse the options, wait out the cooldown, run the paired rounds, print and write the report."""
    parser = argparse.ArgumentParser(description="Paired, interleaved tick-cost benchmark of two checkouts.")
    parser.add_argument("--tree-a", default=str(ROOT), help="baseline checkout (default: this one)")
    parser.add_argument("--tree-b", default=str(ROOT), help="candidate checkout (default: this one, which is A/A)")
    parser.add_argument("--rounds", type=int, default=GATE_ROUNDS, help="paired rounds (the gate needs 20 or more)")
    parser.add_argument("--games", type=int, default=2, help="games per tree per round")
    parser.add_argument("--seed", type=int, default=100, help="first game seed")
    parser.add_argument("--size", type=int, default=120, help="arena width and height in cells")
    parser.add_argument("--players", type=int, default=24, help="number of tributes")
    parser.add_argument("--max-days", type=int, default=24, help="game length cutoff in days")
    parser.add_argument("--cooldown", type=float, default=210.0, help="seconds to wait before the first game")
    parser.add_argument("--out", default="benchmark_tick.json", help="where to write the JSON report")
    parser.add_argument("--allow-dirty", action="store_true", help="give a verdict although a tree is not clean")
    parser.add_argument("--worker", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    # Child mode: measure, print one JSON line, stop.
    if args.worker:
        print(json.dumps(worker(**json.loads(args.worker))))
        return 0
    trees = {"a": str(Path(args.tree_a).resolve()), "b": str(Path(args.tree_b).resolve())}
    # Read the git state before anything is written, so the report file cannot make a tree look dirty.
    git = {side: {"commit": git_commit(path), "dirty": git_dirty(path)} for side, path in trees.items()}
    # Cooldown before the first measurement.
    cooling = cool_down(args.cooldown)
    started = time.time()
    rounds: dict[str, list] = {"a": [], "b": []}
    environments: dict[str, str | None] = {}
    states = []
    for index in range(args.rounds):
        # Both trees play the same seeds; each round has new ones (100 to 139 with the defaults).
        seeds = [args.seed + index * args.games + game for game in range(args.games)]
        states.append(thermal_module().read_state())
        # Alternate who goes first, so a slow drift does not always favour one tree.
        for side in ("a", "b") if index % 2 == 0 else ("b", "a"):
            measured = run_tree(trees[side], seeds, args.size, args.players, args.max_days)
            rounds[side].append(measured["samples"])
            environments[side] = measured["environment"]
    result = paired_ratio(rounds["a"], rounds["b"])
    # Different tick counts for one seed mean the two trees did not play the same game.
    mismatches = sum(
        a["ticks"] != b["ticks"]
        for row_a, row_b in zip(rounds["a"], rounds["b"], strict=True)
        for a, b in zip(row_a, row_b, strict=True)
    )
    # A tree that is dirty, or that git cannot vouch for, is not a known version of the code.
    unclean = any(state["dirty"] is not False for state in git.values())
    # Mismatches always fail; otherwise a verdict needs enough rounds and known code (or the explicit override).
    if mismatches:
        passed, verdict = False, f"FAIL ({mismatches} seeds with different tick counts)"
    elif args.rounds < GATE_ROUNDS:
        passed, verdict = None, f"no verdict (fewer than {GATE_ROUNDS} rounds)"
    elif unclean and not args.allow_dirty:
        passed, verdict = None, "no verdict (a tree is dirty or not in git; see --allow-dirty)"
    else:
        passed = result["upper95"] < GATE
        verdict = "PASS" if passed else "FAIL"
    # Say in the output that the override was used.
    if unclean and args.allow_dirty:
        verdict += " [--allow-dirty: a tree is dirty or not in git]"
    report = {
        **result,
        "gate": GATE,
        "passed": passed,
        "verdict": verdict,
        "a_a": trees["a"] == trees["b"],
        "tick_mismatches": mismatches,
        "allow_dirty": args.allow_dirty,
        # Only the folder name of each tree: a full path would put the user's home folder into a report that may be shared.
        "trees": {s: {"path": Path(trees[s]).name, **git[s], "environment": environments[s]} for s in trees},
        "samples": rounds,
        "thermal_state_at_round_start": states,
        # The settings, minus the output path and the two tree paths (full paths name the user's home folder).
        "settings": {k: v for k, v in vars(args).items() if k not in ("out", "worker", "tree_a", "tree_b")},
        "cooldown": cooling,
        "wall_seconds": round(time.time() - started, 1),
    }
    Path(args.out).write_text(json.dumps(report, indent=1))
    # A short human summary.
    print(
        f"B / A seconds per tick: {result['ratio']:.4f}, one-sided 95% upper bound {result['upper95']:.4f} "
        f"({args.rounds} paired rounds of {args.games} games): {verdict}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
