"""analyze_behaviour.py - how each champion of a finished run behaves, not just how often it wins.

A tournament win rate says who won; it does not say how. The reward-engineering brief argues that two policies
can share a kill rate and behave completely differently: one hides until the circle forces a fight, the other
charges the cornucopia. This script replays every champion of a run on the same seeded games and reports what
the telemetry sees: how often it attacks when the field is full against when it is nearly empty (early
avoidance, late convergence), whether it attacks or flees when hurt against when healthy (injury response), how
close it stays to the nearest tribute as the field thins, how often it is alive at the cutoff without winning
(a draw), and what it dies of. Each number comes with the count of decisions behind it, and a state the policy
never reached is reported as unmeasured rather than as zero.

    python experiments/analyze_behaviour.py results/<run>                 # writes <run>/behaviour/
    python experiments/analyze_behaviour.py results/<run> --games 30 --workers 6
"""

# Command-line parsing.
import argparse

# The run's config.json.
import json

# The experiments folder is not a package; the champion loaders live in render_champions.py next to this file.
import sys

# Parallel replay.
from concurrent.futures import ProcessPoolExecutor

# Paths.
from pathlib import Path

# Charts, headless.
import matplotlib

# The Agg backend draws to files without a display.
matplotlib.use("Agg")
# The plotting API.
import matplotlib.pyplot as plt  # noqa: E402

# Arrays and tables.
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

# The package and the sibling script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

# The champion loaders the GIF script already has (a sibling script, so it sorts before the package).
from render_champions import champions_of, load_spec  # noqa: E402

# The simulation settings.
from hunger_games.config import SimulationConfig  # noqa: E402

# The telemetry's bin labels, action names and merge.
from hunger_games.research.telemetry import (  # noqa: E402
    ACTION_NAMES,
    ALIVE_BIN_LABELS,
    NEED_BIN_LABELS,
    BehaviorTelemetry,
)

# Learner slots and the episode job.
from hunger_games.training.common import LearnerSpec, learner_ids  # noqa: E402
from hunger_games.training.reinforce import _run_episode_job  # noqa: E402

# Column of "attack" and "flee" in the telemetry's action tables.
ATTACK = ACTION_NAMES.index("attack")
FLEE = ACTION_NAMES.index("flee")
# The first tournament seed the comparison used, so the replays are the tournament's own games.
TOURNAMENT_SEED = 50000


def run_config(run_folder: Path) -> SimulationConfig:
    """The simulation config the run trained and fought in, from its config.json."""
    # Parse.
    data = json.loads((run_folder / "config.json").read_text())
    # The comparison writes it under "base_config"; anything else is not a run folder this script understands.
    if "base_config" not in data:
        raise KeyError(f"{run_folder / 'config.json'} has no 'base_config'; keys present: {sorted(data)}")
    # Rebuild.
    return SimulationConfig.from_dict(data["base_config"])


def play(spec: LearnerSpec, config: SimulationConfig, games: int, seed: int, workers: int) -> list[dict]:
    """Replay `games` seeded greedy games with six copies of the champion, as the tournament does."""
    # The learner slots.
    learners = learner_ids(config.num_players, 6)
    # One job per game: config, no scenario, the spec, the slots, the seed, greedy, no recording.
    jobs = [(config, None, spec, learners, seed + i, True, False) for i in range(games)]
    # Parallel when asked.
    if workers > 1 and games > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            return list(pool.map(_run_episode_job, jobs))
    # Sequential.
    return [_run_episode_job(job) for job in jobs]


def share(counts: np.ndarray) -> np.ndarray:
    """Row-normalise a table of counts into shares; a row with no counts becomes NaN (unmeasured, not zero)."""
    # Row totals.
    totals = counts.sum(axis=1, keepdims=True)
    # Divide where there is something to divide by.
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(totals > 0, counts / np.where(totals > 0, totals, 1), np.nan)


def evaluation_vector(results: list[dict], ticks_per_game: int) -> dict:
    """The behavioural numbers of one champion from its replayed games."""
    # Merge the telemetry of every game.
    merged = BehaviorTelemetry.merge([r["telemetry"] for r in results])
    # Every learner copy's outcome.
    outcomes = [o for r in results for o in r["outcomes"].values()]
    # Action shares by alive bin (rows: final few ... most alive).
    by_alive = share(np.asarray(merged["action_by_alive"], dtype=float))
    # Attack-or-flee counts by health bin, with someone in sight.
    combat = np.asarray(merged["combat_by_health"], dtype=float)
    # Hurt: the two lowest health bins; healthy: the two highest.
    hurt = combat[:2].sum(axis=0)
    healthy = combat[3:].sum(axis=0)
    # Mean distance kept from the nearest tribute, by alive bin.
    counts = np.asarray(merged["proximity_count"], dtype=float)
    proximity = np.where(counts > 0, np.asarray(merged["proximity_sum"]) / np.where(counts > 0, counts, 1), np.nan)
    # A draw: alive at the cutoff without being the sole survivor.
    draws = [1 if o["survival"] >= ticks_per_game and not o["won"] else 0 for o in outcomes]
    # The first attack: decisions before it per copy per game (-1 never), split into those that attacked.
    first = list(merged.get("first_attack", []))
    attacked = [n for n in first if n >= 0]
    # Thirst at drink: the histogram's ten bins are thirst levels 0.05, 0.15, ..., 0.95.
    drinks = np.asarray(merged["thirst_at_drink"], dtype=float)
    thirst_at_drink = float((drinks * (np.arange(10) + 0.5) / 10).sum() / drinks.sum()) if drinks.sum() else np.nan
    # Deaths from the needs, among all deaths of the copies.
    causes = merged["deaths_by_cause"]
    deaths = sum(causes.values())
    need_deaths = sum(
        count for cause, count in causes.items() if cause in ("thirst", "hunger", "dehydration", "starvation")
    )
    # The vector.
    return {
        "games": len(results),
        "decisions": int(np.asarray(merged["action_counts"]).sum()),
        "win_rate": float(np.mean([r["learner_won"] for r in results])),
        "draw_rate": float(np.mean(draws)),
        "mean_survival": float(np.mean([o["survival"] for o in outcomes])),
        "kill_rate": float(np.mean([o["kills"] for o in outcomes])),
        # Early avoidance and late convergence: the attack share with most alive, and in the final few.
        "attack_share_most_alive": float(by_alive[4, ATTACK]),
        "attack_share_final_few": float(by_alive[0, ATTACK]),
        "flee_share_most_alive": float(by_alive[4, FLEE]),
        "flee_share_final_few": float(by_alive[0, FLEE]),
        # Injury response: attack as a share of attack-or-flee, hurt against healthy, with the counts behind them.
        "attack_vs_flee_hurt": float(hurt[0] / hurt.sum()) if hurt.sum() else float("nan"),
        "attack_vs_flee_healthy": float(healthy[0] / healthy.sum()) if healthy.sum() else float("nan"),
        "combat_decisions_hurt": int(hurt.sum()),
        "combat_decisions_healthy": int(healthy.sum()),
        # Distance kept from the nearest tribute, early and late.
        "proximity_most_alive": float(proximity[4]),
        "proximity_final_few": float(proximity[0]),
        # Time of first attack: decisions made before it, over the copies that attacked, and the share that did.
        "first_attack_decisions": float(np.mean(attacked)) if attacked else float("nan"),
        "attacked_share": float(len(attacked) / len(first)) if first else float("nan"),
        # Placement (1 is the victor; survivors at the cutoff share the number of survivors).
        "mean_placement": float(np.mean(merged["placements"])) if merged["placements"] else float("nan"),
        # Resource competence: how low the thirst bar was at drinks, and deaths from thirst or hunger among deaths.
        "mean_thirst_at_drink": float(thirst_at_drink) if np.isfinite(thirst_at_drink) else float("nan"),
        "need_death_share": float(need_deaths / deaths) if deaths else float("nan"),
        # What it dies of.
        "deaths_by_cause": json.dumps(merged["deaths_by_cause"], sort_keys=True),
        # The full tables, for the charts.
        "_attack_by_alive": by_alive[:, ATTACK].tolist(),
        "_attack_vs_flee_by_health": share(combat)[:, 0].tolist(),
    }


def draw_charts(rows: dict[str, dict], folder: Path) -> list[Path]:
    """Two charts: the attack share by field size, and attack-against-flee by health, one line per champion."""
    # Output paths.
    paths = []
    # Attack share by alive bin, from most alive (left) to the final few (right): late convergence rises to the right.
    order = list(range(len(ALIVE_BIN_LABELS) - 1, -1, -1))
    fig, ax = plt.subplots(figsize=(7, 4))
    for name, row in rows.items():
        ax.plot(
            [ALIVE_BIN_LABELS[i] for i in order], [row["_attack_by_alive"][i] for i in order], marker="o", label=name
        )
    ax.set_ylabel("share of decisions that attack")
    ax.set_xlabel("tributes still alive")
    ax.set_title("Attack share by field size")
    ax.legend(fontsize=7)
    fig.tight_layout()
    paths.append(folder / "attack_by_field.png")
    fig.savefig(paths[-1], dpi=120)
    plt.close(fig)
    # Attack as a share of attack-or-flee, by health bin.
    fig, ax = plt.subplots(figsize=(7, 4))
    for name, row in rows.items():
        ax.plot(NEED_BIN_LABELS, row["_attack_vs_flee_by_health"], marker="o", label=name)
    ax.set_ylabel("attack / (attack + flee)")
    ax.set_xlabel("health at the decision")
    ax.set_title("Fight or flight by health")
    ax.legend(fontsize=7)
    fig.tight_layout()
    paths.append(folder / "fight_or_flight.png")
    fig.savefig(paths[-1], dpi=120)
    plt.close(fig)
    # Done.
    return paths


def write_report(rows: dict[str, dict], folder: Path, games: int) -> Path:
    """behaviour.csv and behaviour.md: one row per champion, unmeasured states shown as such."""
    # The public columns (the underscored tables feed the charts only).
    table = pd.DataFrame([{k: v for k, v in row.items() if not k.startswith("_")} for row in rows.values()])
    table.insert(0, "variant", list(rows))
    # CSV.
    table.to_csv(folder / "behaviour.csv", index=False)
    # Markdown, with NaN spelled out.
    lines = [
        "# Behaviour of every champion",
        "",
        f"Each champion replayed {games} tournament games (seeds from {TOURNAMENT_SEED}), six copies per game.",
        "A share is of the decisions made in that state; 'unmeasured' means the policy never reached the state.",
        "",
        table.to_markdown(index=False, floatfmt=".3f").replace("nan", "unmeasured"),
        "",
        "Columns: attack_share_* is the share of all decisions that attack with most of the field alive and in",
        "the final few (early avoidance, late convergence); attack_vs_flee_* is attack as a share of attack-or-flee",
        "decisions when hurt (health under 40%) and healthy (over 60%); proximity_* is the mean distance to the",
        "nearest visible tribute; draw_rate is the share of copies alive at the cutoff without winning.",
    ]
    (folder / "behaviour.md").write_text("\n".join(lines))
    # Done.
    return folder / "behaviour.md"


def analyze(
    run_folder: str | Path,
    games: int = 30,
    workers: int = 1,
    out: str = "behaviour",
    config: SimulationConfig | None = None,
) -> Path:
    """Replay every champion of the run and write the behaviour folder; returns it."""
    # The run.
    folder = Path(run_folder)
    # Its simulation config (a test may pass a smaller one).
    config = config if config is not None else run_config(folder)
    # Where the outputs go.
    target = folder / out
    target.mkdir(parents=True, exist_ok=True)
    # Every champion.
    rows: dict[str, dict] = {}
    for name, champion_file in champions_of(folder):
        results = play(load_spec(champion_file), config, games, TOURNAMENT_SEED, workers)
        rows[name] = evaluation_vector(results, config.ticks_per_game)
    # Nothing found is a wrong folder, not an empty report.
    if not rows:
        raise FileNotFoundError(f"no champion.json under {folder / 'runs'}; is {folder} a comparison run?")
    # Charts and the report.
    draw_charts(rows, target)
    write_report(rows, target, games)
    # Done.
    return target


def main() -> None:
    """Command-line entry point."""
    # Flags.
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", help="a comparison run folder (results/<name>_<stamp>)")
    parser.add_argument("--games", type=int, default=30, help="tournament games to replay per champion")
    parser.add_argument("--workers", type=int, default=1, help="CPU workers")
    parser.add_argument("--out", default="behaviour", help="output folder name inside the run")
    args = parser.parse_args()
    # Run and say where it went.
    print(f"behaviour written to {analyze(args.run, args.games, args.workers, args.out)}")


# Run as a script.
if __name__ == "__main__":
    main()
