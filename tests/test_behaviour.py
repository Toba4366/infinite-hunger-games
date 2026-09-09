"""Tests for experiments/analyze_behaviour.py: the evaluation vector of a champion and the report it writes."""

# The champion file.
import json

# The experiments folder is not a package; import the script by path.
import sys

# Dataclass to dictionary for the champion's architecture.
from dataclasses import asdict

# Paths.
from pathlib import Path

# Arrays.
import numpy as np

# Where the script lives.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))

# The script under test.
import analyze_behaviour as behaviour  # noqa: E402

# A brain to make a champion from, and the settings.
from hunger_games.brain.neural import NeuralBrain  # noqa: E402
from hunger_games.config import NeuralConfig, SimulationConfig  # noqa: E402


def _tiny_run(tmp_path: Path) -> Path:
    """A fake comparison run folder with one neural champion."""
    # The run's config names its variants; the base config is what the run played in.
    (tmp_path / "config.json").write_text(
        json.dumps({"base_config": SimulationConfig().to_dict(), "variants": [{"name": "tiny"}]})
    )
    # The champion: a random small network in the shared champion file shape.
    neural = NeuralConfig(hidden_layers=(8,))
    brain = NeuralBrain(chaos=1.0, config=neural, rng=np.random.default_rng(0))
    folder = tmp_path / "runs" / "tiny_20260101_000000"
    folder.mkdir(parents=True)
    (folder / "champion.json").write_text(
        json.dumps({"brain_name": "neural", "neural": asdict(neural), "genome": brain.genome().tolist()})
    )
    return tmp_path


def test_evaluation_vector_has_every_measure_in_range(tmp_path: Path):
    """Two small games give a vector whose shares lie in [0, 1] (or are unmeasured) and whose counts add up."""
    # A small, fast config.
    config = SimulationConfig(seed=0, width=40, height=40, num_players=8, max_days=2, neural=NeuralConfig((8,)))
    # Replay.
    run = _tiny_run(tmp_path)
    spec = behaviour.load_spec(run / "runs" / "tiny_20260101_000000" / "champion.json")
    results = behaviour.play(spec, config, games=2, seed=1, workers=1)
    vector = behaviour.evaluation_vector(results, config.ticks_per_game)
    # Two games, some decisions.
    assert vector["games"] == 2 and vector["decisions"] > 0
    # Shares are in range or unmeasured.
    for key in ("win_rate", "draw_rate", "attack_share_most_alive", "attack_share_final_few", "attack_vs_flee_hurt"):
        assert np.isnan(vector[key]) or 0.0 <= vector[key] <= 1.0
    # A share cannot be measured without decisions behind it.
    assert vector["combat_decisions_hurt"] > 0 or np.isnan(vector["attack_vs_flee_hurt"])
    # Causes of death are a JSON dictionary.
    assert isinstance(json.loads(vector["deaths_by_cause"]), dict)


def test_analyze_writes_the_report_and_charts(tmp_path: Path):
    """The end-to-end run writes behaviour.md, behaviour.csv and the two charts into the run folder."""
    # A small config so the test is quick.
    config = SimulationConfig(seed=0, width=40, height=40, num_players=8, max_days=2, neural=NeuralConfig((8,)))
    # Run.
    target = behaviour.analyze(_tiny_run(tmp_path), games=2, workers=1, config=config)
    # Files.
    assert (target / "behaviour.md").exists() and (target / "behaviour.csv").exists()
    assert (target / "attack_by_field.png").exists() and (target / "fight_or_flight.png").exists()
    # The report names the variant.
    assert "tiny" in (target / "behaviour.md").read_text()


def test_a_folder_without_champions_fails_loudly(tmp_path: Path):
    """A folder that is not a run raises instead of writing an empty report."""
    # A config but no runs.
    (tmp_path / "config.json").write_text(json.dumps({"base_config": SimulationConfig().to_dict(), "variants": []}))
    try:
        behaviour.analyze(tmp_path, games=1)
    except FileNotFoundError as error:
        assert "champion.json" in str(error)
    else:
        raise AssertionError("analyze should refuse a folder with no champions")


def test_first_attack_and_resource_numbers_are_in_range(tmp_path):
    """The new entries of the vector: first attack as decisions, placement, thirst at drink and need deaths."""
    import numpy as np

    from hunger_games.brain.neural import NeuralBrain
    from hunger_games.config import NeuralConfig, SimulationConfig
    from hunger_games.training.common import LearnerSpec

    config = SimulationConfig(seed=5, width=40, height=40, num_players=8, max_days=2, neural=NeuralConfig((8,)))
    genome = NeuralBrain(config=config.neural, rng=np.random.default_rng(0)).genome()
    spec = LearnerSpec("neural", genome, config.neural)
    results = behaviour.play(spec, config, games=2, seed=7, workers=1)
    vector = behaviour.evaluation_vector(results, config.ticks_per_game)
    assert np.isnan(vector["attacked_share"]) or 0.0 <= vector["attacked_share"] <= 1.0
    assert np.isnan(vector["first_attack_decisions"]) or vector["first_attack_decisions"] >= 0
    assert 1.0 <= vector["mean_placement"] <= config.num_players
    assert np.isnan(vector["mean_thirst_at_drink"]) or 0.0 <= vector["mean_thirst_at_drink"] <= 1.0
    assert np.isnan(vector["need_death_share"]) or 0.0 <= vector["need_death_share"] <= 1.0
    # The telemetry's own list has one entry per tracked copy per game (the tournament's six copies, two games).
    merged = behaviour.BehaviorTelemetry.merge([r["telemetry"] for r in results])
    assert len(merged["first_attack"]) == 6 * 2
