"""Shared dashboard color palettes for InsightAI."""

from dataclasses import dataclass
from typing import Literal


ThemeMode = Literal["light", "dark"]

DEFAULT_THEME: ThemeMode = "light"


@dataclass(frozen=True, slots=True)
class ColorPair:
    """A surface color and its readable foreground."""

    background: str
    foreground: str


@dataclass(frozen=True, slots=True)
class DashboardTheme:
    """Immutable design tokens shared across dashboard views."""

    mode: ThemeMode

    background: str
    sidebar: str
    surface: str
    border: str

    text: str
    muted_text: str

    accent: str
    navigation: ColorPair
    header: str
    assistant: ColorPair

    kpi_colors: tuple[ColorPair, ...]
    chart_colors: tuple[str, ...]
    secondary_kpi_colors: tuple[ColorPair, ...] = ()


LIGHT_THEME = DashboardTheme(
    mode="light",
    background="#D8E1ED",
    sidebar="#E0E7F0",
    surface="#E9EFF6",
    border="#C2CFDD",
    text="#293B50",
    muted_text="#516477",
    accent="#42607E",
    navigation=ColorPair("#CEDCEC", "#344F70"),
    header="#D5DFEC",
    assistant=ColorPair("#8657BD", "#FFFFFF"),
    kpi_colors=(
        ColorPair("#55A77F", "#0E3324"),
        ColorPair("#B34A7E", "#FFFFFF"),
        ColorPair("#E8B94E", "#49350D"),
        ColorPair("#8657BD", "#FFFFFF"),
    ),
    chart_colors=(
        "#55A77F",
        "#B34A7E",
        "#E8B94E",
        "#8657BD",
    ),
    # Independent hues avoid suggesting a vertical relationship with sales KPIs.
    secondary_kpi_colors=(
        ColorPair("#E3AE91", "#59331F"),
        ColorPair("#B9D1AB", "#304D29"),
        ColorPair("#C6AFE3", "#442C67"),
        ColorPair("#EED299", "#49350D"),
    ),
)


DARK_THEME = DashboardTheme(
    mode="dark",
    background="#22242C",
    sidebar="#282A34",
    surface="#30333E",
    border="#414450",
    text="#F2EFF7",
    muted_text="#B9BCCA",
    accent="#20BFAE",
    navigation=ColorPair("#2B4143", "#20BFAE"),
    header="#2B363E",
    assistant=ColorPair("#903AF3", "#FFFFFF"),
    kpi_colors=(
        ColorPair("#11BFB1", "#102F30"),
        ColorPair("#903AF3", "#FFFFFF"),
        ColorPair("#EF9447", "#3C2112"),
        ColorPair("#D96697", "#321628"),
    ),
    chart_colors=(
        "#20C9B7",
        "#A15CFF",
        "#EF9447",
        "#DF78A4",
    ),
    # Keep the dark muted hues, but avoid pairing them vertically with sales KPIs.
    secondary_kpi_colors=(
        ColorPair("#604B40", "#F2EFF7"),
        ColorPair("#28565B", "#F2EFF7"),
        ColorPair("#5A4054", "#F2EFF7"),
        ColorPair("#483570", "#F2EFF7"),
    ),
)


def get_theme(
    mode: str | None = DEFAULT_THEME,
) -> DashboardTheme:
    """Return the selected theme, with a light-theme fallback."""

    if mode == "dark":
        return DARK_THEME

    return LIGHT_THEME
