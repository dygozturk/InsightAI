"""Tests for the InsightAI dashboard stylesheet."""

import pytest

from frontend.styles import build_dashboard_styles
from frontend.theme import DARK_THEME, LIGHT_THEME


@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_dashboard_styles_use_selected_theme_tokens(theme):
    styles = build_dashboard_styles(theme)

    tokens = {
        "background": theme.background,
        "sidebar": theme.sidebar,
        "surface": theme.surface,
        "border": theme.border,
        "text": theme.text,
        "muted": theme.muted_text,
        "accent": theme.accent,
        "header": theme.header,
        "nav-background": theme.navigation.background,
        "nav-text": theme.navigation.foreground,
        "primary-background": theme.kpi_colors[0].background,
        "primary-text": theme.kpi_colors[0].foreground,
    }

    for name, value in tokens.items():
        assert f"--insight-{name}: {value};" in styles

    assert f"color-scheme: {theme.mode};" in styles


def test_dashboard_styles_target_core_surfaces():
    styles = build_dashboard_styles(LIGHT_THEME)

    assert styles.startswith("<style>")
    assert styles.endswith("</style>")

    for selector in (
        'data-testid="stApp"',
        'data-testid="stHeader"',
        'data-testid="stSidebar"',
        'data-testid="stMainBlockContainer"',
        'data-testid="stMetric"',
        'data-testid="stForm"',
        'data-testid="stFileUploaderDropzone"',
        'data-testid="stTabs"',
        'data-baseweb="select"',
        'data-testid="stSelectbox"',
        'data-testid="stFileUploaderFile"',
        'data-baseweb="tab-highlight"',
        ':focus-visible',
        '@media (max-width: 768px)',
    ):
        assert selector in styles

    assert "<script" not in styles.lower()
    assert "@import" not in styles.lower()
    assert "url(" not in styles.lower()



@pytest.mark.parametrize("theme", [LIGHT_THEME, DARK_THEME])
def test_sales_kpi_styles_use_four_scoped_color_pairs(theme):
    styles = build_dashboard_styles(theme)

    for index, pair in enumerate(theme.kpi_colors, start=1):
        assert (
            f"--insight-kpi-{index}-background: {pair.background};"
            in styles
        )
        assert f"--insight-kpi-{index}-text: {pair.foreground};" in styles
        assert f":nth-child({index})" in styles
        assert (
            f"--insight-card-background: var(--insight-kpi-{index}-background);"
            in styles
        )
        assert (
            f"--insight-card-text: var(--insight-kpi-{index}-text);"
            in styles
        )

    assert '.st-key-sales_kpis [data-testid="stMetric"]' in styles
    assert '.st-key-sales_kpis [data-testid="stMetricLabel"] p' in styles
    assert '.st-key-sales_kpis [data-testid="stMetricValue"]' in styles
