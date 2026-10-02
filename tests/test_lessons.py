"""Tests for the lesson curriculum: stages with rules, promotion on survival, and per-episode variants."""

from hunger_games.config import SimulationConfig
from hunger_games.training.common import (
    Curriculum,
    CurriculumConfig,
    Stage,
    apply_overrides,
    episode_config,
    stage_config,
)


def test_opponent_ladder_is_unchanged():
    """Without explicit stages the curriculum is the classic ladder, judged on wins."""
    curriculum = Curriculum(CurriculumConfig())
    assert [s.opponents for s in curriculum.stages] == [1, 3, 7, 11, 23]
    assert curriculum.stage_spec.metric == "win_rate" and curriculum.opponents == 1
    # Five winning iterations pass the window's significance test; since 0.10.1 that owes a confirmation batch on
    # fresh seeds, and the promotion stands once the batch passes too.
    assert [curriculum.observe(0.0, 1.0) for _ in range(5)] == [False, False, False, False, False]
    assert curriculum.pending_confirmation and curriculum.opponents == 1
    assert curriculum.confirm(60, 60) and curriculum.opponents == 3


def test_lessons_start_with_survival_and_end_with_generalisation():
    """The lesson curriculum has eight stages: two survival lessons, five win lessons, one generalisation lesson."""
    curriculum = Curriculum(CurriculumConfig.lessons())
    names = [s.name for s in curriculum.stages]
    assert names[:2] == ["survive", "survive the rules"] and names[-1] == "generalise"
    assert [s.opponents for s in curriculum.stages] == [0, 0, 1, 3, 7, 11, 23, 23]
    assert curriculum.stage_spec.metric == "survival"
    # Winning does not promote a survival lesson; five half-game survivals sit below the 0.93 bar.
    assert not any(curriculum.observe(0.0, win_rate=1.0, survival=0.5) for _ in range(5))
    # Surviving the game as the teacher does passes the window, which owes a confirmation batch (since 0.10.3);
    # the promotion stands when the batch's mean survival reaches the bar too.
    promoted = [curriculum.observe(0.0, win_rate=0.0, survival=0.95) for _ in range(5)]
    assert promoted.count(True) == 0 and curriculum.pending_confirmation
    assert curriculum.confirm(0.95, 60) and curriculum.stage == 1
    assert curriculum.describe() == "survive the rules (0 opponents)"
    assert not curriculum.finished


def test_stage_config_applies_opponents_and_rules():
    """The stage config sizes the roster and applies the lesson's rules without touching the base config."""
    base = SimulationConfig(seed=0, width=40, height=40, max_days=2)
    survive = Curriculum(CurriculumConfig.lessons()).stages[0]
    config = stage_config(base, survive, learners=6)
    assert config.num_players == 6 and config.gamemaker_enabled is False and config.sponsors_enabled is False
    assert base.gamemaker_enabled is True
    beat_seven = Curriculum(CurriculumConfig.lessons()).stages[4]
    assert stage_config(base, beat_seven, learners=6).num_players == 13
    # Dotted overrides reach nested settings and enums are given as strings.
    changed = apply_overrides(base, {"neural.hidden_layers": [16], "layout": "cornucopia"})
    assert tuple(changed.neural.hidden_layers) == (16,) and changed.layout.value == "cornucopia"


def test_episode_config_picks_a_variant_by_seed():
    """The generalisation lesson varies the rules per episode, deterministically by seed, covering every variant."""
    base = SimulationConfig(seed=0, width=40, height=40, max_days=2)
    generalise = Curriculum(CurriculumConfig.lessons()).stages[-1]
    config = stage_config(base, generalise, learners=6)
    seen = set()
    for seed in range(60):
        episode = episode_config(config, generalise, seed)
        seen.add((episode.layout.value, episode.shape.value, episode.gamemaker_enabled, episode.sponsors_enabled))
        assert episode_config(config, generalise, seed).layout == episode.layout
    assert len(seen) >= 4
    # A stage without variants returns the stage config itself.
    assert episode_config(config, Stage("beat 1", 1), 7) is config


def test_patience_promotes_and_records_the_failed_lesson():
    """A lesson left on patience alone is promoted and named in `failed`; an earned promotion is not."""
    config = CurriculumConfig.lessons(window=2)
    # Three iterations of patience per lesson.
    config.max_iterations_per_stage = 3
    curriculum = Curriculum(config)
    # "survive" asks for a survival share of 0.93; give it nothing three times: the third observation promotes.
    promoted = [curriculum.observe(0.0, survival=0.0) for _ in range(3)]
    assert promoted == [False, False, True]
    assert curriculum.stage == 1 and curriculum.failed == ["survive"] and curriculum.last_promotion_forced
    # "survive the rules" asks for 0.95; two perfect iterations pass the window and owe a batch, and the promotion
    # the batch earns adds nothing to `failed`.
    assert [curriculum.observe(0.0, survival=1.0) for _ in range(2)] == [False, False]
    assert curriculum.pending_confirmation and curriculum.confirm(1.0, 60)
    assert curriculum.stage == 2 and curriculum.failed == ["survive"] and not curriculum.last_promotion_forced


def test_comparison_applies_the_lesson_patience_to_every_curriculum():
    """The comparison's `lesson_patience` reaches the curriculum of a lessons variant and of a ladder variant."""
    from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

    comparison = MethodComparison(
        SimulationConfig(seed=0, num_players=6, max_days=1),
        ComparisonConfig(name="t", lesson_patience=7),
        [Variant("ladder", "reinforce", curriculum=True), Variant("lessons", "reinforce", curriculum="lessons")],
    )
    for variant in comparison.variants:
        assert comparison._build(variant).curriculum.config.max_iterations_per_stage == 7


def test_comparison_rejects_an_unknown_curriculum_name():
    """A mistyped curriculum name fails loudly instead of silently becoming the opponent ladder."""
    import pytest

    from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

    comparison = MethodComparison(SimulationConfig(seed=0), ComparisonConfig(name="t"), [])
    with pytest.raises(ValueError):
        comparison._build(Variant("x", "reinforce", curriculum="lesson"))


def test_the_fine_lessons_recover_between_feed_and_the_rules():
    """`lessons(fine=True)` has a recover lesson judged on the loot rate, with loot in view and pick up and heal allowed."""
    from hunger_games.training.common import Curriculum, CurriculumConfig

    stages = Curriculum(CurriculumConfig.lessons(masked=True, fine=True, combat=True)).stages
    names = [s.name for s in stages]
    assert names[:4] == ["hydrate", "feed", "recover", "survive the rules"]
    recover = stages[2]
    assert recover.metric == "loot_rate" and recover.opponents == 0 and recover.overrides["sponsors_enabled"]
    assert 22 in recover.overrides["neural.input_mask"] and 8 in recover.overrides["neural.input_mask"]
    assert 4 in recover.overrides["neural.action_mask"] and 5 in recover.overrides["neural.action_mask"]
    # Promotion on the recover lesson counts games with a pick-up or a heal.
    curriculum = Curriculum(CurriculumConfig.lessons(fine=True, combat=True))
    curriculum.stage = 2
    assert not any(curriculum.observe(0.0, survival=1.0, kills=1.0, hunts=1.0) for _ in range(5))
    # Five looting iterations pass the window (judged against the random brain's luck rate since 0.10.2) and owe a
    # confirmation batch; the promotion stands once the batch passes.
    assert [curriculum.observe(0.0, loots=1.0) for _ in range(5)].count(True) == 0 and curriculum.pending_confirmation
    assert curriculum.confirm(60, 60) and curriculum.stage == 3
