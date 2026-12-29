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
        "assistant-background": theme.assistant.background,
        "assistant-text": theme.assistant.foreground,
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
        '.st-key-dashboard_navigation',
        '.st-key-navigation_assistant',
        '.st-key-query_builder_panel',
        'data-baseweb="select"',
        'data-testid="stSelectbox"',
        'data-testid="stFileUploaderFile"',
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

def test_navigation_styles_are_scoped_to_menu_containers():
    styles = build_dashboard_styles(LIGHT_THEME)

    assert '.st-key-dashboard_navigation button:disabled' in styles
    assert '.st-key-dashboard_navigation button:not(:disabled):hover' in styles
    assert '.st-key-navigation_assistant button' in styles
    assert 'var(--insight-nav-background)' in styles
    assert 'var(--insight-nav-text)' in styles
    assert 'var(--insight-assistant-background)' in styles
    assert 'var(--insight-assistant-text)' in styles
    assert 'data-testid="stTabs"' not in styles


def test_sidebar_layout_uses_scoped_spacing_and_left_alignment():
    styles = build_dashboard_styles(LIGHT_THEME)

    for selector in (
        '.st-key-sidebar_shell',
        '.st-key-sidebar_brand',
        '.st-key-sidebar_dataset',
        '.st-key-sidebar_preferences',
        '.st-key-page_heading',
        '[class*="st-key-navigation_group_"]',
        '[class*="st-key-navigation_heading_"]',
        '[data-testid="stSidebarUserContent"]',
    ):
        assert selector in styles

    assert 'justify-content: flex-start !important;' in styles
    assert 'text-align: left !important;' in styles
    assert 'margin: 0 !important;' in styles
    assert 'padding-top: 4.25rem;' in styles
    assert 'margin: 0.65rem 0 0.15rem;' not in styles


def test_heading_slots_reserve_vertical_space():
    styles = build_dashboard_styles(LIGHT_THEME)

    assert ':has(h1)' in styles
    assert 'min-height: 3.1rem;' in styles
    assert 'min-height: 2.15rem;' in styles
    assert 'min-height: 1.65rem;' in styles
    assert 'flex-shrink: 0;' in styles
    assert 'gap: 0.35rem !important;' in styles
