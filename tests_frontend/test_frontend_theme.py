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
            "#F3EBDD",
            (
                "#7096D0",
                "#B7447A",
                "#F4BD45",
                "#7849C9",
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
        theme.navigation,
        theme.assistant,
    ):
        assert contrast_ratio(
            pair.background,
            pair.foreground,
        ) >= 4.5
