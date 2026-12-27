"""training/runs.py - write a training run to a results folder.

Both trainers produce a history and behaviour telemetry. `save_run` turns
that into the same folder layout a research sweep uses:

    results/<name>_<timestamp>/
        config.json    simulation config, trainer config, method
        history.json   one row per generation or epoch
        champion.json  the best genome (or policy) in the champion file format
        plots/         one PNG per chart, plus the growing-curve GIF
        complete.json  written last: the commit, the finish time, and the size and hash of every record file

Every record file is written atomically (see research/artifacts.py), so a kill mid-write leaves the old file or
none, never a truncated one; and `complete.json` is written after the plots, so a folder without it was never
finished.
"""

# JSON.
import json

# Paths.
from pathlib import Path

# The environment version record, written into config.json.
from hunger_games.environment import environment_record

# Atomic writes and the completion marker.
from hunger_games.research.artifacts import atomic_write_text, write_complete_marker

# Run folders and plots.
from hunger_games.research.experiments import make_run_dir
from hunger_games.research.plots import draw_genome, learning_curve_plots, topology_over_training, training_run_plots


def save_run(
    trainer, method: str, name: str, results_dir: str | Path = "results", extra: dict[str, str] | None = None
) -> Path:
    """Write config, history, champion and plots for a GeneticTrainer, ReinforceTrainer or ImitationTrainer.

    `extra` names further text files to write into the folder (`{"verdict.json": text}`), listed in the marker.
    """
    # Folder.
    folder = make_run_dir(results_dir, name)
    # The trainer's own settings dataclass.
    from dataclasses import asdict

    trainer_config = asdict(trainer.settings)
    # Config.
    atomic_write_text(
        folder / "config.json",
        json.dumps(
            {
                "method": method,
                "simulation": trainer.config.to_dict(),
                "trainer": trainer_config,
                # Added for simulator v2: which environment this run played in (the keys above are unchanged).
                "environment": environment_record(trainer.config),
            },
            indent=2,
            default=str,
        ),
    )
    # History.
    rows = trainer.history_rows()
    atomic_write_text(folder / "history.json", json.dumps(rows, indent=2, default=str))
    # The unified learning history every method shares, and the event log.
    learning = [stats.to_row() for stats in getattr(trainer, "learning_history", [])]
    atomic_write_text(folder / "learning.json", json.dumps(learning, indent=2, default=str))
    atomic_write_text(folder / "events.txt", "\n".join(trainer.events.events) if hasattr(trainer, "events") else "")
    # The record files the marker will list, in the order written.
    written = ["config.json", "history.json", "learning.json", "events.txt"]
    # Champion (every trainer writes the same file shape).
    if trainer.champion is not None:
        trainer.save_champion(folder / "champion.json")
        written.append("champion.json")
    # The caller's own files (the comparison's verdict of the variant).
    for filename, text in (extra or {}).items():
        atomic_write_text(folder / filename, text)
        written.append(filename)
    # Telemetry per step.
    summaries = [stats.telemetry for stats in trainer.history if stats.telemetry]
    # Plots: the method's own, plus the shared learning curves.
    training_run_plots(rows, summaries, folder / "plots", method)
    learning_curve_plots(learning, folder / "plots")
    # Topology: how the network grew (NEAT's nodes and connections, or a widened MLP's layer widths), and the
    # champion's graph for NEAT.
    topology_over_training(learning, folder / "plots" / "topology.png")
    if method == "neat" and trainer.champion is not None:
        champion = trainer.champion.to_dict() if hasattr(trainer.champion, "to_dict") else trainer.champion
        draw_genome(champion, folder / "plots" / "champion_topology.png")
    # The marker goes last: its presence says every file above was written to the end.
    write_complete_marker(folder, written)
    # Done.
    return folder
