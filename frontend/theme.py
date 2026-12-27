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


LIGHT_THEME = DashboardTheme(
    mode="light",
    background="#F3EBDD",
    sidebar="#F8F1E5",
    surface="#FFFAF1",
    border="#E7DDCC",
    text="#34475E",
    muted_text="#56697E",
    accent="#527EBB",
    navigation=ColorPair("#E2EAF4", "#355C94"),
    header="#E7EDF4",
    assistant=ColorPair("#7849C9", "#FFFFFF"),
    kpi_colors=(
        ColorPair("#7096D0", "#172B46"),
        ColorPair("#B7447A", "#FFFFFF"),
        ColorPair("#F4BD45", "#573D0D"),
        ColorPair("#7849C9", "#FFFFFF"),
    ),
    chart_colors=(
        "#7096D0",
        "#B7447A",
        "#F4BD45",
        "#7849C9",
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
)


def get_theme(
    mode: str | None = DEFAULT_THEME,
) -> DashboardTheme:
    """Return the selected theme, with a light-theme fallback."""

    if mode == "dark":
        return DARK_THEME

    return LIGHT_THEME
