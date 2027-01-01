"""Tests for InsightAI's dashboard design tokens."""

from dataclasses import FrozenInstanceError

import pytest

from frontend.theme import (
    DARK_THEME,
    DEFAULT_THEME,
    LIGHT_THEME,
    get_theme,
)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("light", LIGHT_THEME),
        ("dark", DARK_THEME),
        (None, LIGHT_THEME),
        ("unknown", LIGHT_THEME),
        ("", LIGHT_THEME),
    ],
)
def test_get_theme(mode, expected):
    assert get_theme(mode) is expected


def test_default_theme():
    assert DEFAULT_THEME == "light"
    assert get_theme() is LIGHT_THEME


@pytest.mark.parametrize(
    ("theme", "background", "kpis"),
    [
        (
            LIGHT_THEME,
            "#D8E1ED",
            (
                "#55A77F",
                "#B34A7E",
                "#E8B94E",
                "#8657BD",
            ),
        ),
        (
            DARK_THEME,
            "#22242C",
            (
                "#11BFB1",
                "#903AF3",
                "#EF9447",
                "#D96697",
            ),
        ),
    ],
)
def test_approved_palette(theme, background, kpis):
    assert theme.background == background

    assert tuple(
        color.background for color in theme.kpi_colors
    ) == kpis

    assert len(theme.chart_colors) == 4


@pytest.mark.parametrize(
    "theme",
    [LIGHT_THEME, DARK_THEME],
)
def test_theme_is_immutable(theme):
    with pytest.raises(FrozenInstanceError):
        theme.background = "#000000"

    with pytest.raises(FrozenInstanceError):
        theme.kpi_colors[0].background = "#000000"


def relative_luminance(color):
    channels = [
        int(color[index:index + 2], 16) / 255
        for index in (1, 3, 5)
    ]

    linear = [
        value / 12.92
        if value <= 0.04045
        else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    ]

    return sum(
        value * weight
        for value, weight in zip(
            linear,
            (0.2126, 0.7152, 0.0722),
            strict=True,
        )
    )


def contrast_ratio(background, foreground):
    low, high = sorted(
        [
            relative_luminance(background),
            relative_luminance(foreground),
        ]
    )

    return (high + 0.05) / (low + 0.05)


@pytest.mark.parametrize(
    "theme",
    [LIGHT_THEME, DARK_THEME],
)
def test_readable_text_colors(theme):
    for surface in (
        theme.background,
        theme.sidebar,
        theme.surface,
        theme.header,
    ):
        assert contrast_ratio(
            surface,
            theme.text,
        ) >= 4.5

        assert contrast_ratio(
            surface,
            theme.muted_text,
        ) >= 4.5

    for pair in (
        *theme.kpi_colors,
        *theme.secondary_kpi_colors,
        theme.navigation,
        theme.assistant,
    ):
        assert contrast_ratio(
            pair.background,
            pair.foreground,
        ) >= 4.5



def test_approved_light_theme_surfaces_and_secondary_kpis():
    assert (
        LIGHT_THEME.background,
        LIGHT_THEME.sidebar,
        LIGHT_THEME.surface,
        LIGHT_THEME.border,
        LIGHT_THEME.text,
        LIGHT_THEME.muted_text,
        LIGHT_THEME.accent,
        LIGHT_THEME.header,
    ) == (
        "#D8E1ED", "#E0E7F0", "#E9EFF6", "#C2CFDD",
        "#293B50", "#516477", "#42607E", "#D5DFEC",
    )
    assert (
        LIGHT_THEME.navigation.background,
        LIGHT_THEME.navigation.foreground,
    ) == ("#CEDCEC", "#344F70")
    assert tuple(
        (pair.background, pair.foreground)
        for pair in LIGHT_THEME.secondary_kpi_colors
    ) == (
        ("#E3AE91", "#59331F"),
        ("#B9D1AB", "#304D29"),
        ("#C6AFE3", "#442C67"),
        ("#EED299", "#49350D"),
    )
    assert LIGHT_THEME.chart_colors == tuple(
        pair.background for pair in LIGHT_THEME.kpi_colors
    )


def test_dark_theme_palette_stays_unchanged():
    assert (
        DARK_THEME.background, DARK_THEME.sidebar, DARK_THEME.surface,
        DARK_THEME.border, DARK_THEME.text, DARK_THEME.muted_text,
        DARK_THEME.accent, DARK_THEME.header,
    ) == (
        "#22242C", "#282A34", "#30333E", "#414450",
        "#F2EFF7", "#B9BCCA", "#20BFAE", "#2B363E",
    )
    assert (
        DARK_THEME.navigation.background, DARK_THEME.navigation.foreground,
        DARK_THEME.assistant.background, DARK_THEME.assistant.foreground,
    ) == ("#2B4143", "#20BFAE", "#903AF3", "#FFFFFF")
    assert tuple(
        (pair.background, pair.foreground)
        for pair in DARK_THEME.kpi_colors
    ) == (
        ("#11BFB1", "#102F30"),
        ("#903AF3", "#FFFFFF"),
        ("#EF9447", "#3C2112"),
        ("#D96697", "#321628"),
    )
    assert DARK_THEME.chart_colors == (
        "#20C9B7", "#A15CFF", "#EF9447", "#DF78A4",
    )
    assert tuple(
        (pair.background, pair.foreground)
        for pair in DARK_THEME.secondary_kpi_colors
    ) == (
        ("#604B40", "#F2EFF7"),
        ("#28565B", "#F2EFF7"),
        ("#5A4054", "#F2EFF7"),
        ("#483570", "#F2EFF7"),
    )
