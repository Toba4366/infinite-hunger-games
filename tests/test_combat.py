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


def test_combat_lessons_sit_before_beat_one_and_are_judged_on_the_hunt_rate():
    """With `combat`, two hunting lessons precede beat 1 on a small arena; promotion needs games with a kill."""
    stages = Curriculum(CurriculumConfig.lessons(combat=True)).stages
    names = [s.name for s in stages]
    assert names[2:5] == ["hunt 1 passive", "hunt 1 aggressive", "beat 1"]
    passive, aggressive = stages[2], stages[3]
    assert passive.metric == "hunt_rate" and passive.overrides["voting_genes"][5] == 0.0
    assert aggressive.overrides["voting_genes"][5] == 1.0
    # The chase happens on a small arena; the full arena returns at beat 1.
    assert passive.overrides["width"] == 60 and passive.overrides["height"] == 60
    assert "width" not in stages[4].overrides
    # Promotion on a hunting lesson counts games with a kill by a copy (the hunt rate), not kills per copy.
    curriculum = Curriculum(CurriculumConfig.lessons(combat=True))
    curriculum.stage = 2
    assert not any(curriculum.observe(0.0, win_rate=1.0, survival=1.0, kills=1.0, hunts=0.0) for _ in range(5))
    # Five hunting iterations pass the window and owe a confirmation batch (since 0.10.2); the promotion stands
    # once the batch passes.
    assert [curriculum.observe(0.0, hunts=1.0) for _ in range(5)].count(True) == 0 and curriculum.pending_confirmation
    assert curriculum.confirm(60, 60) and curriculum.stage == 3


def test_hunting_lessons_can_play_fewer_copies():
    """`hunt_learners` sets the copies on the two hunting stages only; the roster and the learner slots follow."""
    from hunger_games.training.common import stage_config, stage_learners

    stages = Curriculum(CurriculumConfig.lessons(combat=True, hunt_learners=2)).stages
    assert [s.learners for s in stages[:5]] == [None, None, 2, 2, None]
    # Two copies and one opponent on the hunting stage; six copies and one opponent at beat 1.
    base = SimulationConfig(seed=0)
    assert stage_config(base, stages[2], 6).num_players == 3
    assert stage_config(base, stages[4], 6).num_players == 7
    # The learner-slot helper reads the stage.
    curriculum = Curriculum(CurriculumConfig.lessons(combat=True, hunt_learners=2))
    assert stage_learners(curriculum, 6) == 6
    curriculum.stage = 2
    assert stage_learners(curriculum, 6) == 2
    assert stage_learners(None, 6) == 6


def test_opponent_kills_ignore_copies_killing_each_other():
    """Only eliminations whose killer is a learner and whose victim is not are credited as hunting."""
    # Two learner copies (ids 0 and 4) among a roster; three eliminations.
    from types import SimpleNamespace

    from hunger_games.training.reinforce import opponent_kills

    records = [
        SimpleNamespace(killer_id=0, victim_id=7),  # a copy killed a voting tribute: counts
        SimpleNamespace(killer_id=0, victim_id=4),  # a copy killed the other copy: does not count
        SimpleNamespace(killer_id=7, victim_id=4),  # a voting tribute killed a copy: does not count
        SimpleNamespace(killer_id=None, victim_id=9),  # thirst: no killer
    ]
    assert opponent_kills(records, [0, 4]) == {0: 1, 4: 0}


def test_episode_outcomes_carry_opponent_kills_and_the_hunted_flag():
    """play_rl_episode reports opponent kills per copy and whether any copy killed anyone, consistent with kills."""
    import numpy as np

    from hunger_games.brain.neural import NeuralBrain
    from hunger_games.config import NeuralConfig
    from hunger_games.training.reinforce import play_rl_episode

    config = SimulationConfig(seed=1, width=40, height=40, num_players=6, max_days=2, neural=NeuralConfig((8,)))
    genome = NeuralBrain(config=config.neural, rng=np.random.default_rng(0)).genome()
    result = play_rl_episode(config, None, genome, [0, 3], seed=2, greedy=True)
    outcomes = result["outcomes"]
    assert all(0 <= o["opponent_kills"] <= o["kills"] for o in outcomes.values())
    assert result["learner_hunted"] == any(o["kills"] > 0 for o in outcomes.values())
    # Without `combat`, the hunting lessons are absent.
    assert "hunt 1 passive" not in [s.name for s in Curriculum(CurriculumConfig.lessons()).stages]


def test_genetic_trainer_records_kills_hunts_and_loots_in_both_opponent_modes():
    """One generation fills the GA's per-generation kill, hunt and loot lists in voting mode and in self mode."""
    # The network settings, the trainer and its settings.
    from hunger_games.config import NeuralConfig
    from hunger_games.training.genetic import GeneticTrainer, TrainingConfig

    # A tiny, fast simulation.
    config = SimulationConfig(seed=1, width=40, height=40, num_players=6, max_days=1, neural=NeuralConfig((8,)))
    # Both ways of scoring a genome: as the learner against voting opponents, and as a whole field of genomes.
    for opponents in ("voting", "self"):
        # A small population, one round, no validation or showcase, so a generation takes a second or two.
        trainer = GeneticTrainer(
            config,
            TrainingConfig(
                brain_name="neural",
                population_size=4,
                generations=1,
                rounds_per_generation=1,
                validation_games=0,
                record_showcase=False,
                opponents=opponents,
                learners_per_game=2,
                seed=0,
            ),
        )
        # One generation.
        trainer.step()
        # Every game left one hunt flag and one loot flag, and every learner copy one kill count, so the
        # curriculum's kills, hunt_rate and loot_rate metrics have something to read (they used to see empty lists).
        assert len(trainer._last_hunts) > 0 and len(trainer._last_loots) > 0 and len(trainer._last_kills) > 0
        # The flags are flags and the kills are counts.
        assert set(trainer._last_hunts) <= {0, 1} and set(trainer._last_loots) <= {0, 1}
        assert all(k >= 0.0 for k in trainer._last_kills)
