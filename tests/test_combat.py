"""Tests for the combat lessons: configurable opponent genes and promotion on kills."""

# Arrays for the genes.
import numpy as np

# The brain factory and the voting brain's gene names.
from hunger_games.brain import create_brain
from hunger_games.brain.voting import GENE_NAMES

# The config that carries the opponents' genes.
from hunger_games.config import SimulationConfig

# The curriculum with combat lessons.
from hunger_games.training.common import Curriculum, CurriculumConfig


def test_create_brain_applies_the_configured_voting_genes():
    """A voting opponent built with `voting_genes` carries those genes; without them, the defaults."""
    # Passive genes: aggression 0, caution 1.
    passive = (1.0, 1.0, 1.0, 1.5, 0.6, 0.0, 1.0, 2.0)
    brain = create_brain("voting", 0.0, np.random.default_rng(0), voting_genes=passive)
    assert brain.genes[GENE_NAMES.index("aggression")] == 0.0
    assert brain.genes[GENE_NAMES.index("caution")] == 1.0
    # Defaults otherwise.
    default = create_brain("voting", 0.0, np.random.default_rng(0))
    assert default.genes[GENE_NAMES.index("aggression")] == 0.5


def test_voting_genes_round_trip_through_the_config():
    """The genes survive to_dict / from_dict as a tuple, and None stays None."""
    config = SimulationConfig(voting_genes=(1.0, 1.0, 1.0, 1.5, 0.6, 0.0, 1.0, 2.0))
    assert SimulationConfig.from_dict(config.to_dict()).voting_genes == config.voting_genes
    assert SimulationConfig.from_dict(SimulationConfig().to_dict()).voting_genes is None


def test_combat_lessons_sit_before_beat_one_and_are_judged_on_kills():
    """With `combat`, two hunting lessons precede beat 1; the passive one never attacks; promotion needs kills."""
    stages = Curriculum(CurriculumConfig.lessons(combat=True)).stages
    names = [s.name for s in stages]
    assert names[2:5] == ["hunt 1 passive", "hunt 1 aggressive", "beat 1"]
    passive, aggressive = stages[2], stages[3]
    assert passive.metric == "kills" and passive.overrides["voting_genes"][5] == 0.0
    assert aggressive.overrides["voting_genes"][5] == 1.0
    # Promotion on a hunting lesson counts kills, not wins or survival.
    curriculum = Curriculum(CurriculumConfig.lessons(combat=True))
    curriculum.stage = 2
    assert not any(curriculum.observe(0.0, win_rate=1.0, survival=1.0, kills=0.0) for _ in range(5))
    assert [curriculum.observe(0.0, kills=1.0) for _ in range(5)].count(True) == 1
    assert curriculum.stage == 3
    # Without `combat`, the hunting lessons are absent.
    assert "hunt 1 passive" not in [s.name for s in Curriculum(CurriculumConfig.lessons()).stages]
