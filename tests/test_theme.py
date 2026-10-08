"""Tests for the dashboard's design tokens (ui/theme.py): the contrast floor and the theme building headless."""

# The tokens and the contrast arithmetic.
from hunger_games.ui import theme


def test_every_text_colour_clears_the_contrast_floor_on_every_background():
    """Body text and the muted notes read at 4.5 to 1 or better on the window, the panel and a frame."""
    # The backgrounds text sits on.
    for background in (theme.WINDOW, theme.PANEL, theme.FRAME):
        # Main text, notes, highlights and status text.
        for colour in (theme.TEXT, theme.MUTED, theme.GOLD, theme.GOOD):
            assert theme.contrast(colour, background) >= 4.5, (colour, background)
    # Button labels on crimson.
    assert theme.contrast(theme.TEXT, theme.CRIMSON) >= 4.5
    # The arithmetic itself: black on white is 21, a colour on itself is 1.
    assert round(theme.contrast((0, 0, 0), (255, 255, 255))) == 21 and theme.contrast(theme.GOLD, theme.GOLD) == 1.0


def test_the_series_palette_has_eight_distinct_colours():
    """Eight hex colours, all different, for the charts' series cycle."""
    # Shape and distinctness.
    assert len(theme.SERIES) == 8 and len(set(theme.SERIES)) == 8
    assert all(colour.startswith("#") and len(colour) == 7 for colour in theme.SERIES)


def test_the_theme_builds_and_binds_without_a_window():
    """`apply_theme` makes the theme inside a bare context, so the dashboard's build keeps working headless."""
    # Dear PyGui builds widgets without a viewport.
    import dearpygui.dearpygui as dpg

    dpg.create_context()
    try:
        theme.apply_theme()
    finally:
        dpg.destroy_context()
