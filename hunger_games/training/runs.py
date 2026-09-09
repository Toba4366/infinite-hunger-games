"""training/runs.py - write a training run to a results folder.

Both trainers produce a history and behaviour telemetry. `save_run` turns
that into the same folder layout a research sweep uses:

    results/<name>_<timestamp>/
        config.json    simulation config, trainer config, method
        history.json   one row per generation or epoch
        champion.json  the best genome (or policy) in the champion file format
        plots/         one PNG per chart, plus the growing-curve GIF
"""

# JSON.
import json

# Paths.
from pathlib import Path

# Run folders and plots.
from hunger_games.research.experiments import make_run_dir
from hunger_games.research.plots import draw_genome, learning_curve_plots, topology_over_training, training_run_plots


def save_run(trainer, method: str, name: str, results_dir: str | Path = "results") -> Path:
    """Write config, history, champion and plots for a GeneticTrainer, ReinforceTrainer or ImitationTrainer."""
    # Folder.
    folder = make_run_dir(results_dir, name)
    # The trainer's own settings dataclass.
    from dataclasses import asdict

    trainer_config = asdict(trainer.settings)
    # Config.
    (folder / "config.json").write_text(
        json.dumps(
            {"method": method, "simulation": trainer.config.to_dict(), "trainer": trainer_config}, indent=2, default=str
        )
    )
    # History.
    rows = trainer.history_rows()
    (folder / "history.json").write_text(json.dumps(rows, indent=2, default=str))
    # The unified learning history every method shares, and the event log.
    learning = [stats.to_row() for stats in getattr(trainer, "learning_history", [])]
    (folder / "learning.json").write_text(json.dumps(learning, indent=2, default=str))
    (folder / "events.txt").write_text("\n".join(trainer.events.events) if hasattr(trainer, "events") else "")
    # Champion (every trainer writes the same file shape).
    if trainer.champion is not None:
        trainer.save_champion(folder / "champion.json")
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
    # Done.
    return folder
