"""ui/theme.py - the dashboard's design tokens: one palette, one spacing scale, one series palette for charts.

Every colour the dashboard and the research charts use is named here once, so the whole interface changes
together. The palette is the dense dark dashboard system the design database recommends for a data tool
(slate backgrounds, near-white text, a muted grey for notes that still reads at 4.5 to 1), with the project's
own two accents kept: the Capitol's crimson for the one action a tab offers, and gold for what is highlighted
or selected. The series palette is Okabe and Ito's eight colours, which stay distinct to colour-blind readers.
"""

# The charts' series palette (the research package owns it; the UI reads it, never the other way round).
from hunger_games.research.plots import SERIES as PLOT_SERIES

# Backgrounds, from the window out to the frames a widget sits in (slate, darker to lighter).
WINDOW = (15, 23, 42)
PANEL = (27, 35, 54)
FRAME = (39, 47, 66)
FRAME_HOVER = (51, 65, 85)
FRAME_ACTIVE = (71, 85, 105)
BORDER = (51, 65, 85)
# Text: the main colour, and the muted grey for explanations (contrast 7 to 1 on the window, 5 to 1 on a frame).
TEXT = (248, 250, 252)
MUTED = (148, 163, 184)
# The two accents: crimson for the one action, gold for a highlight or a selection.
CRIMSON = (155, 28, 48)
CRIMSON_HOVER = (196, 30, 58)
CRIMSON_ACTIVE = (120, 20, 40)
GOLD = (242, 214, 72)
GOLD_ACTIVE = (255, 230, 100)
# A calm green for "good" status text.
GOOD = (134, 239, 172)
# Chart series, in order: the charts' own colour-blind-safe set, re-exported so every token has one home.
SERIES = PLOT_SERIES
# Spacing in pixels: inside a frame, between items, around a window (a dense dashboard scale).
FRAME_PADDING = (8, 5)
ITEM_SPACING = (8, 6)
WINDOW_PADDING = (10, 10)
# Corner rounding in pixels.
ROUNDING = 6


def luminance(rgb: tuple[int, int, int]) -> float:
    """The relative luminance of a colour, as the contrast standard defines it."""
    # Each channel linearised, then weighted.
    parts = []
    for channel in rgb:
        c = channel / 255.0
        parts.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def contrast(a: tuple[int, int, int], b: tuple[int, int, int]) -> float:
    """The contrast ratio between two colours (4.5 to 1 is the floor for body text)."""
    # Lighter over darker.
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def apply_theme() -> None:
    """Build the dashboard's theme from the tokens and bind it to every widget."""
    # Imported here so the tokens can be read (by the research charts) without loading Dear PyGui.
    import dearpygui.dearpygui as dpg  # noqa: PLC0415

    # The theme.
    with dpg.theme() as theme:
        # Applies to everything.
        with dpg.theme_component(dpg.mvAll):
            # Backgrounds.
            dpg.add_theme_color(dpg.mvThemeCol_WindowBg, WINDOW)
            dpg.add_theme_color(dpg.mvThemeCol_ChildBg, PANEL)
            dpg.add_theme_color(dpg.mvThemeCol_PopupBg, PANEL)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBg, FRAME)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgHovered, FRAME_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_FrameBgActive, FRAME_ACTIVE)
            dpg.add_theme_color(dpg.mvThemeCol_Border, BORDER)
            # The one action: crimson.
            dpg.add_theme_color(dpg.mvThemeCol_Button, CRIMSON)
            dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, CRIMSON_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, CRIMSON_ACTIVE)
            dpg.add_theme_color(dpg.mvThemeCol_TitleBgActive, CRIMSON)
            # Headers and tabs: quiet slate, crimson only when chosen.
            dpg.add_theme_color(dpg.mvThemeCol_Header, FRAME)
            dpg.add_theme_color(dpg.mvThemeCol_HeaderHovered, FRAME_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_HeaderActive, FRAME_ACTIVE)
            dpg.add_theme_color(dpg.mvThemeCol_Tab, FRAME)
            dpg.add_theme_color(dpg.mvThemeCol_TabHovered, CRIMSON_HOVER)
            dpg.add_theme_color(dpg.mvThemeCol_TabActive, CRIMSON)
            # Highlights and selections: gold.
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrab, GOLD)
            dpg.add_theme_color(dpg.mvThemeCol_SliderGrabActive, GOLD_ACTIVE)
            dpg.add_theme_color(dpg.mvThemeCol_CheckMark, GOLD)
            dpg.add_theme_color(dpg.mvThemeCol_PlotHistogram, GOLD)
            # Text.
            dpg.add_theme_color(dpg.mvThemeCol_Text, TEXT)
            dpg.add_theme_color(dpg.mvThemeCol_TextDisabled, MUTED)
            # Shapes and spacing.
            for style in (
                dpg.mvStyleVar_FrameRounding,
                dpg.mvStyleVar_GrabRounding,
                dpg.mvStyleVar_TabRounding,
                dpg.mvStyleVar_ChildRounding,
                dpg.mvStyleVar_WindowRounding,
            ):
                dpg.add_theme_style(style, ROUNDING)
            dpg.add_theme_style(dpg.mvStyleVar_FramePadding, *FRAME_PADDING)
            dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, *ITEM_SPACING)
            dpg.add_theme_style(dpg.mvStyleVar_WindowPadding, *WINDOW_PADDING)
            # Plots sit on the panel colour with the same border, not Dear PyGui's own grey.
            dpg.add_theme_color(dpg.mvPlotCol_PlotBg, WINDOW, category=dpg.mvThemeCat_Plots)
            dpg.add_theme_color(dpg.mvPlotCol_FrameBg, PANEL, category=dpg.mvThemeCat_Plots)
            dpg.add_theme_color(dpg.mvPlotCol_PlotBorder, BORDER, category=dpg.mvThemeCat_Plots)
            dpg.add_theme_color(dpg.mvPlotCol_LegendBg, PANEL, category=dpg.mvThemeCat_Plots)
    # Use it everywhere.
    dpg.bind_theme(theme)
