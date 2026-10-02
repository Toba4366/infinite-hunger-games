"""tournament_from_champions.py - the tournament and results table of a comparison whose process died.

A comparison writes results.csv and summary.json only after every variant has trained and the tournament has
been played. The lesson run of 2026-09-03 was killed by the kernel for memory after 60 hours, with six variants'
final champions on disk and nothing else. This script rebuilds what was lost from the run folder: it replays the
same seeded tournament (75 games from seed 50000, six copies of each champion, the run's own base config) for
every champion it finds, recomputes the criterion columns from each variant's learning rows exactly as the
comparison judges them, and writes results.csv and summary.json in the comparison's shape, so
analyze_comparison.py, render_champions.py and the paper tooling work unchanged. A variant with no final folder
is taken from runs_first_budget and marked as such; a variant with no champion at all is listed with empty
tournament numbers rather than dropped.

    python experiments/tournament_from_champions.py results/<run> --workers 6
"""

# Command line.
import argparse

# The run's files.
import json

# The sibling script with the champion loader.
import sys

# Parallel play.
from concurrent.futures import ProcessPoolExecutor

# Paths.
from pathlib import Path

# Arrays and the table.
import numpy as np
import pandas as pd

# The package and the sibling script.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

# The champion loader the GIF script already has (a sibling script, so it sorts before the package).
from render_champions import load_spec  # noqa: E402

# Settings, the curriculum (to know the final stage of each variant), the line counter and learner slots.
from hunger_games.config import SimulationConfig  # noqa: E402
from hunger_games.research.comparison import count_lines, summarise_tournament  # noqa: E402
from hunger_games.training.common import Curriculum, CurriculumConfig, learner_ids  # noqa: E402
from hunger_games.training.reinforce import _run_episode_job  # noqa: E402

# The comparison's first tournament seed.
TOURNAMENT_SEED = 50000


def final_stage(curriculum: bool | str) -> int | None:
    """The index of a variant's last curriculum stage (None: no curriculum, the criterion applies anywhere)."""
    # No curriculum.
    if not curriculum:
        return None
    # The lesson curricula (any lessons_* name) and the opponent ladder, built the way the comparison builds them.
    if isinstance(curriculum, str) and curriculum.startswith("lessons"):
        kinds = {
            "lessons": {},
            "lessons_masked": {"masked": True},
            "lessons_combat": {"combat": True},
            "lessons_full": {"masked": True, "combat": True},
            "lessons_fine": {"masked": True, "combat": True, "fine": True},
        }
        # An unknown lessons_* name gets the full ladder (the comparison itself would have refused it at launch).
        stages = Curriculum(CurriculumConfig.lessons(**kinds.get(curriculum, {"masked": True, "combat": True}))).stages
    else:
        stages = Curriculum(CurriculumConfig()).stages
    return len(stages) - 1


def criterion(
    rows: list[dict], until: float | None, window: int, last_stage: int | None, confirmed: bool = False
) -> tuple[int | None, float | None]:
    """The (iterations, seconds) at which the rows first met the win criterion, judged as the comparison judges it.

    With `confirmed` (a run with a significance level, since 0.10.1) the criterion was met at the first row whose
    confirmation batch passed, which the comparison wrote into the row as `extra_criterion_confirmation`; the
    window test alone never counts. Without it, the rule before 0.10.1: the window's mean win rate against `until`.
    """
    # No criterion.
    if until is None:
        return None, None
    # A confirmed criterion: the first passed batch.
    if confirmed:
        for index, row in enumerate(rows, start=1):
            result = row.get("extra_criterion_confirmation")
            if isinstance(result, dict) and result.get("passed"):
                return index, float(row["cumulative_seconds"])
        return None, None
    # Slide the window.
    for end in range(window, len(rows) + 1):
        recent = rows[end - window : end]
        # Every record in the window at the final stage (the stage each was played at).
        at_final = last_stage is None or all(r["stage"] == last_stage for r in recent)
        if at_final and float(np.mean([r["val_win_rate"] for r in recent])) >= until:
            return end, float(recent[-1]["cumulative_seconds"])
    return None, None


def variant_folders(run: Path, name: str) -> tuple[Path | None, Path | None]:
    """The final and the first-budget folder of a variant (either may be missing)."""
    # Names are single path components, as the comparison writes them.
    stem = Path(str(name)).name
    final = sorted((run / "runs").glob(f"{stem}_*/champion.json")) if (run / "runs").exists() else []
    first = (
        sorted((run / "runs_first_budget").glob(f"{stem}_*/champion.json"))
        if (run / "runs_first_budget").exists()
        else []
    )
    return (final[-1].parent if final else None), (first[-1].parent if first else None)


def play_tournament(spec, config: SimulationConfig, games: int, learners: int, workers: int) -> dict:
    """The comparison's tournament numbers for one champion."""
    # The same jobs the comparison builds.
    ids = learner_ids(config.num_players, learners)
    jobs = [(config, None, spec, ids, TOURNAMENT_SEED + i, True, False) for i in range(games)]
    if workers > 1 and games > 1:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_run_episode_job, jobs))
    else:
        results = [_run_episode_job(job) for job in jobs]
    # The comparison's own summary, so the rebuilt numbers are the same numbers.
    return summarise_tournament(results)


def rebuild(run_folder: str | Path, workers: int = 1, games: int | None = None) -> Path:
    """Replay the tournament for every champion and write results.csv and summary.json; returns results.csv."""
    # The run's configuration.
    run = Path(run_folder)
    setup = json.loads((run / "config.json").read_text())
    comparison = setup["comparison"]
    base = SimulationConfig.from_dict(setup["base_config"])
    config = SimulationConfig(**{**base.to_dict_raw(), "seed": comparison["seed"]})
    games = comparison["tournament_games"] if games is None else games
    # Each variant.
    rows, tournament, population, learning = [], {}, {}, {}
    for variant in setup["variants"]:
        name = variant["name"]
        final, first = variant_folders(run, name)
        source = final or first
        # Which rows the variant has (the final folder holds both phases).
        rows_final = json.loads((final / "learning.json").read_text()) if final else []
        rows_first = json.loads((first / "learning.json").read_text()) if first else []
        history = rows_final or rows_first
        learning[name] = history
        # Criterion, judged on the rows as the comparison does: against the variant's own bar (`until_win_rate` capped
        # at the chance multiple, written into config.json since 0.10.0; older runs had no cap).
        bar = setup.get("win_bars", {}).get(name, comparison["until_win_rate"])
        reached = criterion(
            history,
            bar,
            comparison["win_window"],
            final_stage(variant["curriculum"]),
            confirmed=comparison.get("alpha") is not None,
        )
        # The tournament, when there is a champion.
        if source is not None:
            spec = load_spec(source / "champion.json")
            tournament[name] = play_tournament(spec, config, games, comparison["tournament_learners"], workers)
            # The population tournament, when the run asked for one (runs before 0.10.0 did not know it).
            copies = comparison.get("population_tournament_learners", 0)
            if copies > 0 and copies != comparison["tournament_learners"]:
                population[name] = play_tournament(spec, config, games, copies, workers)
            print(
                f"{name}: {tournament[name]['win_rate']:.2f} win rate over {games} games"
                + ("" if final else " (first-budget champion: the extension never ran)")
            )
        else:
            print(f"{name}: no champion on disk")
        rows.append(
            {
                "variant": name,
                "method": variant["method"],
                "iterations": len(history),
                "train_seconds": round(float(history[-1]["cumulative_seconds"]), 1) if history else float("nan"),
                "final_mean_score": history[-1]["mean_score"] if history else float("nan"),
                "best_val_score": max((r["val_score"] for r in history), default=float("nan")),
                "reached_criterion": reached[0] is not None,
                "iterations_to_criterion": reached[0],
                "seconds_to_criterion": reached[1],
                "extended_iterations": max(0, len(rows_final) - len(rows_first)) if rows_final and rows_first else 0,
                "final_val_win_rate": history[-1]["val_win_rate"] if history else float("nan"),
                "win_bar": bar,
                "tournament_score": tournament.get(name, {}).get("mean_score", float("nan")),
                "tournament_win_rate": tournament.get(name, {}).get("win_rate", float("nan")),
                "tournament_survival": tournament.get(name, {}).get("mean_survival", float("nan")),
                "tournament_kills": tournament.get(name, {}).get("mean_kills", float("nan")),
                "tournament_opponent_kills": tournament.get(name, {}).get("mean_opponent_kills", float("nan")),
                "population_win_rate": population.get(name, {}).get("win_rate", float("nan")),
                "population_survival": population.get(name, {}).get("mean_survival", float("nan")),
                "population_kills": population.get(name, {}).get("mean_kills", float("nan")),
                "population_opponent_kills": population.get(name, {}).get("mean_opponent_kills", float("nan")),
                "lines_of_code": count_lines(variant["method"]),
                # Honest provenance: which folder the champion came from.
                "champion_from": "runs" if final else ("runs_first_budget" if first else "none"),
            }
        )
    # Write in the comparison's shape.
    table = pd.DataFrame(rows)
    table.to_csv(run / "results.csv", index=False)
    (run / "summary.json").write_text(
        json.dumps(
            {
                "table": table.to_dict(orient="records"),
                "tournament": tournament,
                "population_tournament": population,
                "learning": learning,
            },
            indent=2,
            default=str,
        )
    )
    (run / "REBUILT.md").write_text(
        "results.csv and summary.json were rebuilt by experiments/tournament_from_champions.py after the comparison's "
        "process was killed before its tournament. Variants whose champion_from is runs_first_budget never had their "
        "extension phase; their train_seconds count only the first budget.\n"
    )
    return run / "results.csv"


def main() -> None:
    """Command-line entry point."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", help="a comparison run folder with runs/*/champion.json")
    parser.add_argument("--workers", type=int, default=1, help="CPU workers for the tournament")
    parser.add_argument("--games", type=int, default=None, help="games per champion (default: the run's setting)")
    args = parser.parse_args()
    print(f"written: {rebuild(args.run, args.workers, args.games)}")


# Run as a script.
if __name__ == "__main__":
    main()
