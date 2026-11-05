"""Tests for the 0.11.0 criterion rules: the effect-size margin, alpha spending, per-lesson bar overrides, the power
calculation and the runner flags that carry them.
"""

# importlib loads the runner script after its folder is put on the import path (no import after code, so no noqa).
import importlib

# The run folder's config.json.
import json

# The experiments folder must be put on the import path by hand.
import sys

# Paths.
from pathlib import Path

# pytest.raises checks the loud failures.
import pytest

# The simulation settings, the comparison and the curriculum pieces under test.
from hunger_games.config import SimulationConfig
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant
from hunger_games.training.common import (
    Curriculum,
    CurriculumConfig,
    EventLog,
    IterationStats,
    binomial_tail,
    games_for_power,
    run_confirmation,
    significant_wins,
    spent_alpha,
)
from hunger_games.training.reinforce import RLConfig

# `experiments/` is not a package, so import the runner script by folder.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))

# The runner under test (nothing runs at import time; main() is behind a guard).
runner = importlib.import_module("run_comparison")

# A small arena, so the one comparison that really trains finishes in seconds.
TINY = SimulationConfig(seed=0, width=30, height=30, num_players=6, max_days=1)


def _lessons(**fields) -> Curriculum:
    """The lesson curriculum with one learner and six validation games per iteration (30 window games)."""
    # The curriculum, with the fields under test set on its config.
    curriculum = Curriculum(CurriculumConfig.lessons())
    # One learner, six games per iteration.
    curriculum.config.learners, curriculum.config.games_per_iteration = 1, 6
    # The fields under test.
    for name, value in fields.items():
        setattr(curriculum.config, name, value)
    # Done.
    return curriculum


def _stage(curriculum: Curriculum, name: str):
    """A lesson by name."""
    # The first stage with that name.
    return next(stage for stage in curriculum.stages if stage.name == name)


def _variant() -> Variant:
    """One REINFORCE variant on the ladder: one learner, six validation games, chance 1 / 24 at the top."""
    # The ladder, so the criterion's final stage has 23 opponents.
    return Variant("r", "reinforce", RLConfig(epochs=1, episodes_per_epoch=1, validation_games=6), curriculum=True)


def test_margin_zero_reproduces_the_0_10_3_numbers():
    """With no margin the criterion asks 5 of 30 then 8 of 60, and the top win lesson asks the same."""
    # The comparison's criterion for one learner among 23 at alpha 0.01.
    comparison = MethodComparison(TINY, ComparisonConfig(name="t", margin=0.0), [_variant()])
    comparison._build(comparison.variants[0])
    numbers = comparison.criteria["r"]
    assert numbers["needed"] == 5 and numbers["confirmation_needed"] == 8 and numbers["margin"] == 0.0
    assert numbers["chance"] == 1 / 24
    # The curriculum's top win lesson (beat 23, judged by the curriculum; generalise is judged by the criterion).
    curriculum = _lessons(margin=0.0)
    assert curriculum.needed(_stage(curriculum, "beat 23"), 30, 0.01) == 5
    assert curriculum.needed(_stage(curriculum, "beat 23"), 60, 0.01) == 8
    # Every lesson carries a margin of 0.
    assert all(curriculum.margin(stage) == 0.0 for stage in curriculum.stages)


def test_the_default_margin_is_0_03_and_asks_7_of_30_then_10_of_60():
    """Since 0.11.1 the criterion's null rate is chance plus 0.03: one learner among 23 needs 7 of 30, then 10 of 60."""
    # The configs carry the default.
    assert ComparisonConfig(name="t").margin == 0.03 and CurriculumConfig.lessons().margin == 0.03
    # The runner's criterion with the defaults.
    comparison = MethodComparison(TINY, ComparisonConfig(name="t"), [_variant()])
    comparison._build(comparison.variants[0])
    numbers = comparison.criteria["r"]
    assert numbers["margin"] == 0.03 and numbers["needed"] == 7 and numbers["confirmation_needed"] == 10
    # The curriculum's top win lesson asks the same, and beat 1 keeps its 22 of 30.
    curriculum = _lessons()
    assert curriculum.needed(_stage(curriculum, "beat 23"), 30, 0.01) == 7
    assert curriculum.needed(_stage(curriculum, "beat 23"), 60, 0.01) == 10
    assert curriculum.needed(_stage(curriculum, "beat 1"), 30, 0.01) == 22


def test_margin_raises_the_top_win_lesson_and_the_criterion_and_nothing_else():
    """A margin of 0.1 raises the counts of beat 23 and of the criterion; beat 1 to beat 11 keep theirs."""
    # The curriculum with and without the margin.
    plain, strict = _lessons(margin=0.0), _lessons(margin=0.1)
    # The top win lesson asks for more in the window and in the batch.
    assert strict.needed(_stage(strict, "beat 23"), 30, 0.01) > plain.needed(_stage(plain, "beat 23"), 30, 0.01)
    assert strict.needed(_stage(strict, "beat 23"), 60, 0.01) > plain.needed(_stage(plain, "beat 23"), 60, 0.01)
    # Its count is the one chance plus the margin would not reach.
    assert strict.needed(_stage(strict, "beat 23"), 60, 0.01) == significant_wins(60, 1 / 24 + 0.1, 0.01)
    # Every earlier lesson is unchanged, and the final lesson carries no margin (the criterion judges it).
    for stage in plain.stages:
        if stage.name != "beat 23":
            assert strict.needed(stage, 30, 0.01) == plain.needed(stage, 30, 0.01)
            assert strict.margin(stage) == 0.0
    # The window judgement on beat 23 uses the margin: five iterations at 5 of 30 passed before and do not now.
    strict.stage = plain.stage = strict.stages.index(_stage(strict, "beat 23"))
    for _ in range(5):
        plain.observe(0.0, win_rate=5 / 30)
        strict.observe(0.0, win_rate=5 / 30)
    assert plain.pending_confirmation and not strict.pending_confirmation
    # The comparison's criterion carries the margin in its null rate and its counts.
    comparison = MethodComparison(TINY, ComparisonConfig(name="t", margin=0.1), [_variant()])
    comparison._build(comparison.variants[0])
    numbers = comparison.criteria["r"]
    assert numbers["margin"] == 0.1 and numbers["chance"] == 1 / 24 + 0.1
    assert numbers["needed"] == significant_wins(30, 1 / 24 + 0.1, 0.01) > 5
    assert numbers["confirmation_needed"] == significant_wins(60, 1 / 24 + 0.1, 0.01) > 8
    # And it reaches the variant's curriculum.
    assert comparison._make_curriculum(comparison.variants[0], None).config.margin == 0.1


def test_alpha_spending_levels_sum_below_alpha_and_the_counts_do_not_fall():
    """The k-th attempt's level is alpha / (k (k + 1)); five of them sum to under alpha; the count never drops."""
    # The levels for the first five attempts.
    levels = [spent_alpha(0.01, k) for k in range(1, 6)]
    assert levels[0] == 0.005 and levels[1] == 0.01 / 6
    assert sum(levels) < 0.01
    # Each one is smaller than the last.
    assert all(a > b for a, b in zip(levels, levels[1:], strict=False))
    # The count a batch needs is non-decreasing in k.
    counts = [significant_wins(60, 1 / 24, level) for level in levels]
    assert counts == sorted(counts) and counts[0] == 8
    # Without spending every attempt is judged at alpha.
    assert spent_alpha(0.01, 5, spend=False) == 0.01


def test_the_recorded_confirmation_names_its_level():
    """`last_confirmation` and the runner's result carry an "alpha" key with the level used, and the event names it."""
    # The ladder, one learner, six games per iteration: a full window of wins owes a batch.
    curriculum = Curriculum(CurriculumConfig(window=5))
    curriculum.config.games_per_iteration = 6
    for _ in range(5):
        curriculum.observe(0.0, 1.0)
    # The first attempt is judged at alpha / 2.
    assert curriculum.confirm(60, 60) and curriculum.last_confirmation["alpha"] == 0.005
    # The counter resets on promotion: the next lesson's first attempt is at alpha / 2 again.
    assert curriculum.attempts == 0
    # Without spending, the level is alpha itself.
    plain = Curriculum(CurriculumConfig(window=5, spend_alpha=False))
    plain.config.games_per_iteration = 6
    for _ in range(5):
        plain.observe(0.0, 1.0)
    assert not plain.confirm(20, 60) and plain.last_confirmation["alpha"] == 0.01
    # A second attempt without spending is still at alpha, with the count 0.10.3 asked for.
    for _ in range(5):
        plain.observe(0.0, 1.0)
    assert plain.confirm(40, 60) and plain.last_confirmation["needed"] == 40
    # A survival lesson has no level.
    survive = Curriculum(CurriculumConfig.lessons())
    assert not survive.confirm(0.5, 60) and survive.last_confirmation["alpha"] is None
    # The event text names the level.
    events, stats = EventLog(), IterationStats(0, [], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    again = Curriculum(CurriculumConfig(window=5))
    run_confirmation(again, lambda games, seed, metric: 60, stats, events, 1)
    assert "alpha 0.005" in events.events[-1] and stats.extra["confirmation"]["alpha"] == 0.005
    # The runner's own batch: the first attempt at alpha / 2, the second at alpha / 6.
    comparison = MethodComparison(TINY, ComparisonConfig(name="t"), [_variant()])
    variant = comparison.variants[0]
    comparison._build(variant)

    class _Wins:
        """A trainer that wins every confirmation game."""

        def play_confirmation(self, games: int, seed: int) -> int:
            """All of them."""
            # Every game.
            return games

    # The first attempt.
    first = IterationStats(10, [], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert comparison._confirmed(variant, _Wins(), first, 10)
    assert first.extra["criterion_confirmation"]["alpha"] == 0.005
    # The second, a window later, at a smaller level and a higher count.
    second = IterationStats(15, [], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)
    assert comparison._confirmed(variant, _Wins(), second, 15)
    assert second.extra["criterion_confirmation"]["alpha"] == 0.01 / 6
    assert second.extra["criterion_confirmation"]["needed"] >= first.extra["criterion_confirmation"]["needed"]


def test_a_bar_override_replaces_the_counts_of_the_named_lesson_only():
    """`bars` judges the named lesson on a plain rate with no level; other lessons and the criterion are unchanged."""
    # beat 1 at a plain 0.6.
    curriculum = _lessons(bars={"beat 1": 0.6})
    beat_1, beat_3 = _stage(curriculum, "beat 1"), _stage(curriculum, "beat 3")
    # 18 of 30 in the window and 36 of 60 in the batch, in place of 22 and 41.
    assert curriculum.needed(beat_1, 30, 0.01) == 18 and curriculum.needed(beat_1, 60, 0.005) == 36
    # beat 3 keeps the count luck would not reach.
    assert curriculum.needed(beat_3, 30, 0.01) == significant_wins(30, 1 / 4, 0.01)
    # On the lesson itself: five iterations at 18 of 30 pass the window, and 35 of 60 fail the batch where 36 pass.
    curriculum.stage = curriculum.stages.index(beat_1)
    for _ in range(5):
        curriculum.observe(0.0, win_rate=18 / 30)
    assert curriculum.pending_confirmation and round(curriculum.last_judged[2], 3) == 0.6
    assert not curriculum.confirm(35, 60) and curriculum.last_confirmation["alpha"] is None
    # The p-value is still recorded for the ledger.
    assert curriculum.last_confirmation["p"] == binomial_tail(60, 0.5, 35)
    for _ in range(5):
        curriculum.observe(0.0, win_rate=18 / 30)
    assert curriculum.confirm(36, 60) and curriculum.stage_spec is beat_3
    # The override reaches the curriculum through the comparison and is refused when it names no lesson.
    comparison = MethodComparison(
        TINY, ComparisonConfig(name="t", margin=0.0, lesson_bars={"beat 1": 0.6}), [_variant()]
    )
    comparison._build(comparison.variants[0])
    assert comparison._make_curriculum(comparison.variants[0], None).config.bars == {"beat 1": 0.6}
    # The runner's own criterion keeps its counts.
    assert comparison.criteria["r"]["needed"] == 5 and comparison.criteria["r"]["confirmation_needed"] == 8
    # An unknown lesson name fails at start-up and lists the known ones.
    wrong = MethodComparison(TINY, ComparisonConfig(name="t", lesson_bars={"beat 2": 0.6}), [_variant()])
    with pytest.raises(ValueError, match="beat 2.*beat 1"):
        wrong._build(wrong.variants[0])


def test_games_for_power_reaches_the_power_and_falls_with_the_target():
    """The batch size really gives the target learner the power, is the smallest that does, and shrinks as the
    target rises.
    """
    # The null rate of one learner among 23, at alpha 0.01.
    null, alpha = 1 / 24, 0.01
    # Larger targets need no more games.
    sizes = [games_for_power(null, target, alpha) for target in (0.15, 0.2, 0.3, 0.5)]
    assert sizes == sorted(sizes, reverse=True)
    # Each size reaches the power, and the size below it does not.
    for target, games in zip((0.15, 0.2, 0.3, 0.5), sizes, strict=True):
        assert binomial_tail(games, target, significant_wins(games, null, alpha)) >= 0.8
        assert binomial_tail(games - 1, target, significant_wins(games - 1, null, alpha)) < 0.8
    # A target at the null cannot be detected.
    with pytest.raises(ValueError):
        games_for_power(null, null, alpha)


def test_the_flags_parse_and_reach_the_comparison_config():
    """--margin, --target-rate, --no-spend-alpha and --lesson-bar land on ComparisonConfig; the defaults are 0.03,
    None, True and empty.
    """
    # The defaults.
    plain = runner.comparison_config(runner.build_parser().parse_args([]))
    assert plain.margin == 0.03 and plain.target_rate is None and plain.spend_alpha and plain.lesson_bars == {}
    # The flags, with a lesson name that holds a space and two overrides.
    args = runner.build_parser().parse_args(
        [
            "--margin",
            "0.05",
            "--target-rate",
            "0.2",
            "--no-spend-alpha",
            "--lesson-bar",
            "beat 1=0.6",
            "--lesson-bar",
            "beat 3=0.5",
        ]
    )
    config = runner.comparison_config(args)
    assert config.margin == 0.05 and config.target_rate == 0.2 and config.spend_alpha is False
    assert config.lesson_bars == {"beat 1": 0.6, "beat 3": 0.5}
    # A bar without a rate, or outside 0 to 1, stops the script.
    with pytest.raises(SystemExit):
        runner.parse_lesson_bars(["beat 1"])
    with pytest.raises(SystemExit):
        runner.parse_lesson_bars(["beat 1=1.5"])


def test_a_run_records_the_criteria_and_warns_when_the_batch_is_too_small(tmp_path):
    """A real one-iteration run writes the margin into config.json, states the power in the report, and warns at
    start-up when the batch is smaller than the target needs.
    """
    # A target of 0.3 at the full field needs more than 10 games per batch.
    settings = ComparisonConfig(
        name="power",
        iterations=1,
        tournament_games=1,
        confirmation_games=10,
        target_rate=0.3,
        margin=0.05,
        results_dir=tmp_path,
    )
    comparison = MethodComparison(TINY, settings, [_variant()])
    # Every progress line, to find the warning.
    lines: list[str] = []
    comparison.run(on_progress=lambda name, what: lines.append(f"{name}: {what}"))
    # The warning names the games needed and the games played.
    needed = games_for_power(1 / 24 + 0.05, 0.3, 0.01)
    assert any(f"warning: a learner at 30% needs {needed} confirmation games" in line for line in lines)
    assert any("this run plays 10" in line for line in lines)
    # config.json carries the criterion's arithmetic beside the bar.
    setup = json.loads((comparison.run_dir / "config.json").read_text())
    assert setup["criteria"]["r"]["margin"] == 0.05 and setup["criteria"]["r"]["chance"] == 1 / 24 + 0.05
    assert setup["win_bars"]["r"] == setup["criteria"]["r"]["rate"]
    # The report states the null rate, the power and the spending rule.
    report = (comparison.run_dir / "report.md").read_text()
    assert "luck plus a margin of 0.05" in report and f"r {needed}" in report and "alpha / (k (k + 1))" in report
