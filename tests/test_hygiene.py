"""Tests for the 0.10.0 run hygiene: thinned charts, a capped animation, the stall rule and the disk check."""

# Reading the frame count of a GIF.
from PIL import Image

# A tiny simulation.
from hunger_games.config import NeuralConfig, SimulationConfig

# The comparison and its variant record.
from hunger_games.research.comparison import ComparisonConfig, MethodComparison, Variant

# The chart helpers under test.
from hunger_games.research.plots import curve_gif, overlay_curves, thin, timing

# The REINFORCE settings.
from hunger_games.training import RLConfig

# The opponent ladder's settings, to count its stages.
from hunger_games.training.common import Curriculum, CurriculumConfig

# A small, fast arena.
TINY = SimulationConfig(seed=0, width=40, height=40, max_days=1, neural=NeuralConfig(hidden_layers=(8,)))


def test_thin_keeps_the_shape_and_the_last_point():
    """Below the limit nothing changes; above it every k-th point survives and the last point is always kept."""
    # Short lists pass through untouched.
    assert thin([1, 2, 3], [4, 5, 6]) == ([1, 2, 3], [4, 5, 6])
    # Twenty thousand points thinned to a limit of 2,000: a step of 10, the last point kept.
    xs = list(range(20000))
    ys = [x * 2 for x in xs]
    thin_x, thin_y = thin(xs, ys)
    # Under the limit plus the final point, in order, ending at the last row.
    assert len(thin_x) == 2001 and thin_x[0] == 0 and thin_x[1] == 10 and thin_x[-1] == 19999
    # The series is thinned by the same indices.
    assert thin_y == [x * 2 for x in thin_x]
    # Several series at once.
    a, b, c = thin(xs, ys, xs)
    assert a == thin_x and b == thin_y and c == thin_x


def test_long_charts_draw_quickly_and_the_animation_is_capped(tmp_path):
    """A 20,000-row overlay chart and timing chart write their files; a 1,000-point animation has at most 200 frames."""
    # Twenty thousand rows, two series.
    xs = list(range(20000))
    series = {"a": (xs, [x % 7 for x in xs]), "b": (xs, [x % 11 for x in xs])}
    # The overlay chart.
    assert overlay_curves(series, "t", "x", "y", tmp_path / "overlay.png").exists()
    # The timing chart, with a line instead of 20,000 bars.
    rows = [{"epoch": x, "seconds": 1.0, "cumulative_seconds": float(x)} for x in xs]
    assert timing(rows, tmp_path / "timing.png").exists()
    # The animation: 1,000 points, at most 200 frames.
    gif = curve_gif(
        list(range(1000)), {"loss": [1.0 / (x + 1) for x in range(1000)]}, "t", "x", "y", tmp_path / "c.gif"
    )
    with Image.open(gif) as image:
        assert image.n_frames <= 200
    # A short series still draws one point per frame.
    short = curve_gif([0, 1, 2], {"loss": [3.0, 2.0, 1.0]}, "t", "x", "y", tmp_path / "s.gif")
    with Image.open(short) as image:
        assert image.n_frames == 3


def test_stall_rule_stops_a_variant_on_its_final_lesson(tmp_path):
    """A variant that sits on the final lesson for the allowed patience windows stops, and the table says where."""
    # The opponent ladder (beat 1, 3, 7, 11, 23): five stages, so with a patience of one iteration the final one
    # is reached after four iterations and the rule fires on the fifth.
    ladder = len(Curriculum(CurriculumConfig()).stages)
    # One cheap REINFORCE variant on that ladder.
    variants = [
        Variant(
            "reinforce",
            "reinforce",
            RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False),
            curriculum=True,
        )
    ]
    # Ten iterations allowed plus an extension, a criterion that cannot be met, one patience window of one
    # iteration. The extension is on so the test can show a stalled variant is not extended.
    comparison = MethodComparison(
        TINY,
        ComparisonConfig(
            name="stall",
            iterations=10,
            extended_iterations=5,
            until_win_rate=1.0,
            win_window=1,
            lesson_patience=1,
            stall_windows=1,
            tournament_games=1,
            population_tournament_learners=0,
            results_dir=tmp_path,
        ),
        variants,
    )
    # Train, fight, write.
    comparison.run()
    # The variant was pushed up the ladder one stage per iteration and stopped one iteration after the top.
    table = comparison.table()
    assert table["stopped_on_final_lesson"].iloc[0] == ladder and table["iterations"].iloc[0] == ladder
    # The stalled variant was not extended: the rule had already judged it stuck.
    assert table["extended_iterations"].iloc[0] == 0 and not (comparison.run_dir / "runs_first_budget").exists()
    # The report explains the rule and shows the iteration.
    report = (comparison.run_dir / "report.md").read_text()
    assert "patience windows" in report and f"| {ladder} |" in report


def test_stall_rule_is_off_without_patience_or_windows(tmp_path):
    """With no lesson patience the rule never fires, and the variant trains its whole budget."""
    # The same ladder, no patience.
    variants = [
        Variant(
            "reinforce",
            "reinforce",
            RLConfig(epochs=1, episodes_per_epoch=1, validation_games=0, record_showcase=False),
            curriculum=True,
        )
    ]
    # Three iterations, no patience, a window count that cannot apply.
    comparison = MethodComparison(
        TINY,
        ComparisonConfig(
            name="nostall",
            iterations=3,
            until_win_rate=1.0,
            win_window=1,
            lesson_patience=0,
            stall_windows=2,
            tournament_games=1,
            population_tournament_learners=0,
            results_dir=tmp_path,
        ),
        variants,
    )
    comparison.run()
    # All three iterations ran and nothing was stopped.
    table = comparison.table()
    assert table["iterations"].iloc[0] == 3 and table["stopped_on_final_lesson"].iloc[0] is None


def test_disk_check_refuses_to_start_on_a_full_disk(monkeypatch, tmp_path):
    """The runner stops with a message when the results disk has less free space than asked for."""
    # The experiments folder is not a package; import the runner by path.
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "experiments"))
    import run_comparison as runner

    # Pretend the disk has one gigabyte free.
    monkeypatch.setattr(runner, "free_gigabytes", lambda path: 1.0)
    # Ask for thirty and the runner refuses before training anything.
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "run_comparison.py",
            "--methods",
            "reinforce",
            "--iterations",
            "1",
            "--results",
            str(tmp_path),
            "--min-free-gb",
            "30",
        ],
    )
    try:
        runner.main()
    except SystemExit as stop:
        assert "GB free" in str(stop)
    else:
        raise AssertionError("the runner started on a full disk")
    # The real measurement is a positive number of gigabytes.
    monkeypatch.undo()
    assert runner.free_gigabytes(str(tmp_path)) > 0.0
